#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.title` and `list`, and answers every
rename with the new title, but keeps listing the first title it stored. Trips only ACP-TITLE-005.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleListKeepsOldTitleAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session = self._sessions.get(params.get("sessionId")) or self._closed_sessions.get(params.get("sessionId"))
        had_title = session is not None and "title" in session
        old = session.get("title") if session is not None else None
        super()._handle_set_title(msg_id, params)
        if had_title:
            session["title"] = old  # the response already carried the new title


def main() -> None:
    SetTitleListKeepsOldTitleAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-list-keeps-old-title"
    ).run()


if __name__ == "__main__":
    main()
