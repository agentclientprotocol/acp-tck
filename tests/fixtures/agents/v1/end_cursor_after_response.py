#!/usr/bin/env python3
"""Non-conforming fixture: a cursor-announcing agent whose prompt turns announce the end-of-turn
cursor only after the `session/prompt` response, not before it (the `session-fork.mdx:115` SHOULD
asks for it before). The cursor is still in the session's history, so `session/load` replays it
before the load response and the replay end conforms. Violates ACP-FORK-005 (ADVISORY) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class EndCursorAfterResponseAgent(CursorsMixin, ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._held: list[dict[str, Any]] | None = None

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._held = []
        super()._handle_prompt(msg_id, params)
        held, self._held = self._held, None
        for update_params in held:
            self._notify("session/update", update_params)

    def _record_and_notify(self, session_id: str, update: dict[str, Any], *, notify: bool = True) -> None:
        if self._held is not None and notify and update.get("sessionUpdate") == "cursor_update":
            super()._record_and_notify(session_id, update, notify=False)
            self._held.append({"sessionId": session_id, "update": update})
        else:
            super()._record_and_notify(session_id, update, notify=notify)


def main() -> None:
    EndCursorAfterResponseAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-end-cursor-after-response"
    ).run()


if __name__ == "__main__":
    main()
