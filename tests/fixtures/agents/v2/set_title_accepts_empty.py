#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title`, but accepts `session/set_title` with
an empty `title` instead of rejecting it with `-32602` (session-titles.mdx:110). It stores nothing for
it and answers `{"title": "Untitled"}`. Violates ACP-TITLE-002 (ADVISORY) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleAcceptsEmptyAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("title") == "" and params.get("sessionId") in self._sessions:
            self._reply(msg_id, {"title": "Untitled"})
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleAcceptsEmptyAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-accepts-empty"
    ).run()


if __name__ == "__main__":
    main()
