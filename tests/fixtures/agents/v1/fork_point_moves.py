#!/usr/bin/env python3
"""Non-conforming fixture: a fork at a cursor copies the source's history up to the end of the
session as it is when the fork is made, not up to the cursor, so the fork point moves when the
source goes on after the cursor was announced. A cursor the agent did not issue is still rejected
with `-32602`. Violates ACP-FORK-007 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class ForkPointMovesAgent(CursorsMixin, ConformingAgent):
    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        cursor_id = params.get("cursorId")
        session = self._sessions.get(session_id)
        cursor = self._cursor_state.get(session_id, {}).get(cursor_id) if isinstance(cursor_id, str) else None
        if session is not None and cursor is not None:
            cursor["cut"] = len(session["history"])
        super()._handle_fork(msg_id, params)


def main() -> None:
    ForkPointMovesAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-fork-point-moves").run()


if __name__ == "__main__":
    main()
