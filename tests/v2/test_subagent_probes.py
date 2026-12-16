"""Unit tests for the v2 subagent probe phase (`_probe_children`), on a scripted agent."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from tck.common.harness import AgentTimeout, Direction, TranscriptEntry
from tck.v2.conformance.test_subagents import ChildProbes, _probe_children


def _entry(raw: str) -> TranscriptEntry:
    return TranscriptEntry.build(Direction.RECEIVED, raw.encode(), 0.0)


_ANNOUNCE = _entry(
    json.dumps(
        {
            "jsonrpc": "2.0",
            "method": "session/update",
            "params": {"sessionId": "p", "update": {"sessionUpdate": "subagent_update", "sessionId": "c"}},
        }
    )
)
_ERROR = {"error": {"code": -32602, "message": "x"}}


class _ScriptedAgent:
    """Answers each request with the next of `replies` (`None`: never answers)."""

    transcript: list[TranscriptEntry] = []

    def __init__(self, *replies: dict[str, Any] | None) -> None:
        self.replies = list(replies)
        self.sent: list[str] = []
        self._last_id = 0

    def stderr_text(self) -> str:
        return ""

    async def send_request(self, method: str, params: dict[str, Any]) -> int:
        self.sent.append(method)
        self._last_id = len(self.sent)
        return self._last_id

    async def read_line(self, timeout: float | None = None) -> TranscriptEntry:
        reply = self.replies.pop(0) if self.replies else None
        if reply is None:
            raise AgentTimeout("no answer", [])
        return _entry(json.dumps({"jsonrpc": "2.0", "id": self._last_id, **reply}))


def _probe(agent: _ScriptedAgent, capabilities: dict[str, Any], tmp_path) -> ChildProbes:
    init = {"protocolVersion": 2, "capabilities": capabilities}
    return asyncio.run(_probe_children(agent, init, tmp_path, 0.1, [_ANNOUNCE], "p"))


def test_probe_phase_sends_close_and_delete_after_an_unanswered_fork(tmp_path):
    """`session/list` and `session/new` unanswered, then an unanswered `session/fork`: the
    `session/delete` and `session/close` probes are still sent and recorded."""
    agent = _ScriptedAgent(None, None, _ERROR, None, _ERROR, _ERROR)
    probes = _probe(agent, {"session": {"fork": {}, "delete": {}}}, tmp_path)
    assert agent.sent == [
        "session/list",
        "session/new",
        "session/resume",
        "session/fork",
        "session/delete",
        "session/close",
    ]
    assert [(probe.method, probe.response is not None) for probe in probes.probes] == [
        ("session/resume", True),
        ("session/fork", False),
        ("session/delete", True),
        ("session/close", True),
    ]
