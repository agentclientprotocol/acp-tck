#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title` and stores the title, but answers
`session/set_title` with `{"title": ""}`: a title empty after normalization always gets an error
(session-titles.mdx:110), and the response carries the stored title (session-titles.mdx:97-99).
Violates ACP-TITLE-004 (CAPABILITY) only: the rows that need a stored title SKIP.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleReturnsEmptyAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        title = params.get("title")
        if session_id in self._sessions and isinstance(title, str) and title.strip():
            self._titles[session_id] = title.strip()
            self._reply(msg_id, {"title": ""})
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleReturnsEmptyAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-returns-empty"
    ).run()


if __name__ == "__main__":
    main()
