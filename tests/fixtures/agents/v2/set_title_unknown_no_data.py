#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title`, but answers `session/set_title` for an
unknown session with `-32002` without `data.sessionId` (error.mdx:56, MUST). Violates ACP-TITLE-001
(CAPABILITY) only: the other title rows never name an unknown session.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleUnknownNoDataAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id not in self._sessions and session_id not in self._closed_sessions:
            self._error(msg_id, -32002, "Resource not found")
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleUnknownNoDataAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-unknown-no-data"
    ).run()


if __name__ == "__main__":
    main()
