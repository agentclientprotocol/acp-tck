"""`python_v2_agent.py` reports the session `idle` only when its last turn ends."""

from __future__ import annotations

import json
import queue
import subprocess
import sys
import threading
from pathlib import Path

AGENT = Path(__file__).resolve().parent.parent / "python_v2_agent.py"


class _Client:
    def __init__(self) -> None:
        self.proc = subprocess.Popen(
            [sys.executable, str(AGENT)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )
        self.lines: queue.Queue[dict] = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            self.lines.put(json.loads(line))

    def send(self, message: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        self.proc.stdin.flush()

    def until_response(self, request_id: int) -> list[dict]:
        """Every message up to and including the response to `request_id`."""
        seen = []
        while True:
            message = self.lines.get(timeout=10)
            seen.append(message)
            if message.get("id") == request_id and "method" not in message:
                return seen

    def quiet(self, seconds: float = 1.0) -> list[dict]:
        seen = []
        while True:
            try:
                seen.append(self.lines.get(timeout=seconds))
            except queue.Empty:
                return seen


def _states(messages: list[dict]) -> list[tuple[str, str | None]]:
    updates = [m["params"]["update"] for m in messages if m.get("method") == "session/update"]
    return [(u["state"], u.get("stopReason")) for u in updates if u["sessionUpdate"] == "state_update"]


def test_a_prompt_sent_mid_turn_does_not_idle_the_session_while_the_first_turn_waits():
    client = _Client()
    try:
        client.send({"id": 1, "method": "initialize", "params": {"protocolVersion": 2, "info": {"name": "t", "version": "0"}}})
        client.until_response(1)
        client.send({"id": 2, "method": "session/new", "params": {"cwd": "/tmp"}})
        session_id = client.until_response(2)[-1]["result"]["sessionId"]

        client.send({"id": 3, "method": "session/prompt", "params": {"sessionId": session_id, "prompt": [{"type": "text", "text": "wait_for_cancel"}]}})
        client.until_response(3)
        client.send({"id": 4, "method": "session/prompt", "params": {"sessionId": session_id, "prompt": [{"type": "text", "text": "hello"}]}})
        before_cancel = client.until_response(4) + client.quiet()
        assert ("idle", "end_turn") not in _states(before_cancel), before_cancel

        client.send({"method": "session/cancel", "params": {"sessionId": session_id}})
        after_cancel = client.quiet()
        assert [state for state in _states(after_cancel) if state[0] == "idle"] == [("idle", "cancelled")], after_cancel
    finally:
        client.proc.kill()


def test_a_turn_alone_still_ends_idle():
    client = _Client()
    try:
        client.send({"id": 1, "method": "initialize", "params": {"protocolVersion": 2, "info": {"name": "t", "version": "0"}}})
        client.until_response(1)
        client.send({"id": 2, "method": "session/new", "params": {"cwd": "/tmp"}})
        session_id = client.until_response(2)[-1]["result"]["sessionId"]
        client.send({"id": 3, "method": "session/prompt", "params": {"sessionId": session_id, "prompt": [{"type": "text", "text": "hello"}]}})
        messages = client.until_response(3) + client.quiet()
        assert _states(messages) == [("running", None), ("idle", "end_turn")], messages
    finally:
        client.proc.kill()
