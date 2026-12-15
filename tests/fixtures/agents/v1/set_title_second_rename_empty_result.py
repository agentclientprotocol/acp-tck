#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.title` and stores every title, but answers
a session's second `session/set_title` with `{}` instead of a result carrying the stored `title`. The
`session/list` entry holds the second title. ACP-TITLE-005 SKIPs (the second response reports no stored
title, so the expected title is unknown) instead of blaming the list; ACP-TITLE-004 judges a
single rename per connection and still PASSes. The fixture holds no turn, so ACP-TITLE-006/007 SKIP.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleSecondRenameEmptyResultAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._renames: dict[Any, int] = {}
        self._in_second_rename = False

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        self._renames[session_id] = self._renames.get(session_id, 0) + 1
        self._in_second_rename = self._renames[session_id] == 2
        try:
            super()._handle_set_title(msg_id, params)
        finally:
            self._in_second_rename = False

    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        super()._reply(msg_id, {} if self._in_second_rename else result)


def main() -> None:
    SetTitleSecondRenameEmptyResultAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-second-rename-empty-result"
    ).run()


if __name__ == "__main__":
    main()
