#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `capabilities.session.title` and holds the TCK's
mid-turn prompt until the rename arrives (`_titles.py`). It stores the title but treats the rename as
an interruption: the held turn ends with an idle `state_update` whose `stopReason` is `cancelled` right
after the rename response (session-titles.mdx:118). Violates ACP-TITLE-007 only: the stored title is
kept (ACP-TITLE-006).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402


class SetTitleCancelsWorkAgent(TitleTurnAgent):
    def _end_held_turn(self, session_id: Any) -> None:
        self._finish_turn(session_id, "cancelled")


def main() -> None:
    SetTitleCancelsWorkAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-cancels-work"
    ).run()


if __name__ == "__main__":
    main()
