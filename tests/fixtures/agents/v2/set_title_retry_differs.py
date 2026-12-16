#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title`, but a `session/set_title` repeated
with the title the previous one set stores and returns a different title (a suffix is added), though
the method is idempotent (overview.mdx:273,293). Violates ACP-TITLE-201 (ADVISORY) only: a rename to
a different title is answered as usual.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleRetryDiffersAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._last_title: dict[Any, Any] = {}

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        title = params.get("title")
        if isinstance(title, str) and title.strip() and self._last_title.get(session_id) == title:
            params = {**params, "title": f"{title.strip()} (again)"}
        else:
            self._last_title[session_id] = title
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleRetryDiffersAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-retry-differs"
    ).run()


if __name__ == "__main__":
    main()
