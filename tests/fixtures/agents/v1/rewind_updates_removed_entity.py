#!/usr/bin/env python3
"""Non-conforming fixture: after `session_rewound`, and before it responds, `session/rewind` sends one
more `agent_message_chunk` for the message the rewind removed (the agent MUST NOT send an update for a
removed entity). It otherwise behaves like a conforming cursor-announcing agent (`_cursors.py`).
Violates ACP-REWIND-004 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class RewindUpdatesRemovedEntityAgent(CursorsMixin, ConformingAgent):
    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        session = self._sessions.get(session_id)
        if session is None or self._rewind_rejected(session_id, cursor_id):
            super()._handle_rewind(msg_id, params)
            return
        removed = session["history"][self._cursor_state[session_id][cursor_id]["entity"]]["update"]
        self._rewind_history(session_id, session, cursor_id)
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": cursor_id}},
        )
        late = {
            "sessionUpdate": "agent_message_chunk",
            "content": {"type": "text", "text": "(late chunk)"},
            "messageId": removed["messageId"],
        }
        self._notify("session/update", {"sessionId": session_id, "update": late})
        self._reply(msg_id, {})


def main() -> None:
    RewindUpdatesRemovedEntityAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-rewind-updates-removed-entity"
    ).run()


if __name__ == "__main__":
    main()
