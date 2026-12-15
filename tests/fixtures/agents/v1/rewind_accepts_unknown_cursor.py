#!/usr/bin/env python3
"""Non-conforming fixture: `session/rewind` with a `cursorId` it never issued for the session succeeds
(rewinding nothing) instead of failing with `-32602`. A cursor it did issue rewinds correctly, and
an issued cursor that a rewind invalidated is still rejected. It otherwise behaves like a conforming
cursor-announcing agent (`_cursors.py`). Violates ACP-REWIND-001 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class RewindAcceptsUnknownCursorAgent(CursorsMixin, ConformingAgent):
    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        if session_id in self._sessions and not str(cursor_id).startswith(f"cur-{session_id}-"):
            self._reply(msg_id, {})
            return
        super()._handle_rewind(msg_id, params)


def main() -> None:
    RewindAcceptsUnknownCursorAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-rewind-accepts-unknown-cursor"
    ).run()


if __name__ == "__main__":
    main()
