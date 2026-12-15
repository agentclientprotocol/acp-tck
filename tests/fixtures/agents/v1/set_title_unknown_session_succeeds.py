#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `sessionCapabilities.title`, but answers
`session/set_title` for a session it never issued with a result instead of `-32002`. Trips only
ACP-TITLE-001; the empty-title rejection (ACP-TITLE-002) and ACP-TITLE-003..005 still PASS, and
ACP-TITLE-006/007 SKIP (the fixture holds no turn to rename during).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleUnknownSessionSucceedsAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        title = params.get("title")
        if session_id not in self._sessions and session_id not in self._closed_sessions and isinstance(title, str):
            self._reply(msg_id, {"title": title.strip()})
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleUnknownSessionSucceedsAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-unknown-session-succeeds"
    ).run()


if __name__ == "__main__":
    main()
