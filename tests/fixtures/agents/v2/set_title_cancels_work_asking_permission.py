#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: like `set_title_asks_permission.py`, but the rename ends
the held turn with an idle `stopReason` of `cancelled` whatever the permission answer was
(session-titles.mdx:118). Trips only ACP-TITLE-007, even though the turn asked for permission.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import PermissionTitleTurnAgent  # noqa: E402


class SetTitleCancelsWorkAskingPermissionAgent(PermissionTitleTurnAgent):
    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        self._finish_turn(session_id, "cancelled")


def main() -> None:
    SetTitleCancelsWorkAskingPermissionAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-cancels-work-asking-permission"
    ).run()


if __name__ == "__main__":
    main()
