#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: like `set_title_asks_permission.py`, but the rename ends
the held turn with `stopReason: "cancelled"` whatever the permission answer was. Trips only
ACP-TITLE-007, even though the turn asked for permission.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import PermissionTitleTurnAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleCancelsTurnAskingPermissionAgent(PermissionTitleTurnAgent):
    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        self._reply(prompt_id, {"stopReason": "cancelled"})


def main() -> None:
    SetTitleCancelsTurnAskingPermissionAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-cancels-turn-asking-permission"
    ).run()


if __name__ == "__main__":
    main()
