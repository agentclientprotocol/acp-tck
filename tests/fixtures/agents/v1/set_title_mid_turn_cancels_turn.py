#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `sessionCapabilities.title` and `list`, and
withholds the response to the TCK's mid-turn prompt until the rename arrives (`_titles.py`). It then
ends that turn with `stopReason: "cancelled"`, as if the rename cancelled it. Trips only ACP-TITLE-007:
the stored title is kept (ACP-TITLE-006).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleMidTurnCancelsTurnAgent(TitleTurnAgent):
    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        self._reply(prompt_id, {"stopReason": "cancelled"})


def main() -> None:
    SetTitleMidTurnCancelsTurnAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-mid-turn-cancels-turn"
    ).run()


if __name__ == "__main__":
    main()
