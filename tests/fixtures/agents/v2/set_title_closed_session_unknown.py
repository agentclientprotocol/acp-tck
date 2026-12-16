#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title`, but answers `session/set_title` for a
closed session that `session/list` still returns with `-32002`, as if it needed an active session
(session-titles.mdx:75-77, error.mdx:60). Violates ACP-TITLE-003 (CAPABILITY) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleClosedSessionUnknownAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleClosedSessionUnknownAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-closed-session-unknown"
    ).run()


if __name__ == "__main__":
    main()
