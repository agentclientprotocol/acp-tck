#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `capabilities.session.title` and one `authMethods`
entry, lets `session/new` through, but answers every `session/set_title` with `-32000` (authentication
required). Every title row SKIPs: the CAPABILITY rows (ACP-TITLE-001, 003..005) with the `AUTH-GATED:`
marker, which blocks the verdict, the ADVISORY rows (ACP-TITLE-002, 006, 007, 201) without it.
`_titles.py` holds the mid-turn prompt so the rename reaches ACP-TITLE-006/007, then ends it.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class SetTitleRequiresAuthAgent(TitleTurnAgent):
    def _rename(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    SetTitleRequiresAuthAgent(
        capabilities={"session": {"title": {}}},
        agent_name="tck-fixture-set-title-requires-auth",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
