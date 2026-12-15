#!/usr/bin/env python3
"""Non-conforming fixture: `session/fork` of a `sessionId` the agent never issued succeeds and creates an
empty session instead of answering `-32002`. Everything else behaves like a conforming forking agent.
Violates ACP-FORK-003 only (ADVISORY).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class ForkUnknownSourceSucceedsAgent(CursorsMixin, ConformingAgent):
    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._sessions:
            super()._handle_fork(msg_id, params)
            return
        self._session_count += 1
        new_id = f"sess-{self._session_count:04d}"
        self._sessions[new_id] = {"cwd": params.get("cwd"), "history": []}
        self._persist(new_id)
        self._reply(msg_id, {"sessionId": new_id})


def main() -> None:
    ForkUnknownSourceSucceedsAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-fork-unknown-source-succeeds"
    ).run()


if __name__ == "__main__":
    main()
