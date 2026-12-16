#!/usr/bin/env python3
"""Non-conforming fixture: after `session_rewound`, and before it responds, `session/rewind` sends the
update of the first entity the rewind removed once more (the agent MUST NOT send an update for a removed
entity). It otherwise behaves like a conforming cursor-announcing agent (`_cursors.py`). Violates
ACP-REWIND-004 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class RewindUpdatesRemovedEntityAgent(CursorsMixin, ConformingAgent):
    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        if session_id not in self._sessions or self._rewind_rejected(session_id, cursor_id):
            super()._handle_rewind(msg_id, params)
            return
        removed = dict(self._entries(session_id)[self._cursor_state[session_id][cursor_id]["entity"]])
        self._rewind_history(session_id, cursor_id)
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": cursor_id}},
        )
        self._notify("session/update", {"sessionId": session_id, "update": removed})
        self._reply(msg_id, {})


def main() -> None:
    RewindUpdatesRemovedEntityAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-rewind-updates-removed-entity"
    ).run()


if __name__ == "__main__":
    main()
