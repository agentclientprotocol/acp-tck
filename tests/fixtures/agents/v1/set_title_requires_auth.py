#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `sessionCapabilities.title` and one
`authMethods` entry, lets `session/new` through, but answers every `session/set_title` with `-32000`
(authentication required). Every title row SKIPs: the CAPABILITY rows (ACP-TITLE-003..005) with the
`AUTH-GATED:` marker, which blocks the verdict, the ADVISORY rows (ACP-TITLE-001/002/006/007) without it.
`_titles.py` holds the mid-turn prompt so the rename reaches ACP-TITLE-006/007.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}
AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]


class SetTitleRequiresAuthAgent(TitleTurnAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")
        pending = self._pending_prompt
        if pending is not None and pending["session_id"] == params.get("sessionId"):
            self._pending_prompt = None
            self._finish_turn(pending["id"], params.get("sessionId"))


def main() -> None:
    SetTitleRequiresAuthAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-requires-auth", auth_methods=AUTH_METHODS
    ).run()


if __name__ == "__main__":
    main()
