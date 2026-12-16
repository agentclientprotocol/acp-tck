#!/usr/bin/env python3
"""Non-conforming fixture: `session/rewind` rewinds the history and responds, and only then sends
`session_rewound` (the agent MUST send it before it responds). It otherwise behaves like a
conforming cursor-announcing agent (`_cursors.py`). Violates ACP-REWIND-002 only: ACP-REWIND-004 reads
from the update on, wherever it arrives, and finds nothing after it.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class RewindNoUpdateBeforeResponseAgent(CursorsMixin, ConformingAgent):
    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        session = self._sessions.get(session_id)
        if session is None or self._rewind_rejected(session_id, cursor_id):
            super()._handle_rewind(msg_id, params)
            return
        self._rewind_history(session_id, session, cursor_id)
        self._reply(msg_id, {})
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": cursor_id}},
        )


def main() -> None:
    RewindNoUpdateBeforeResponseAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-rewind-no-update-before-response"
    ).run()


if __name__ == "__main__":
    main()
