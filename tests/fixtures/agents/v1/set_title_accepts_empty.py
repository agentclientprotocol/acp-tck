#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `sessionCapabilities.title`, but accepts
`title: ""` and stores it instead of answering `-32602`. Trips only ACP-TITLE-002: a valid rename
still succeeds and is listed.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleAcceptsEmptyAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session = self._sessions.get(params.get("sessionId")) or self._closed_sessions.get(params.get("sessionId"))
        title = params.get("title")
        if session is not None and isinstance(title, str) and not title.strip():
            session["title"] = ""
            self._reply(msg_id, {"title": ""})
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleAcceptsEmptyAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-accepts-empty").run()


if __name__ == "__main__":
    main()
