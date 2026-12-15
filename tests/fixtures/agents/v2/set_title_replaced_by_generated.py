#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `capabilities.session.title` and holds the TCK's
mid-turn prompt until the rename arrives (`_titles.py`). Once the rename succeeded it generates a
title: it stores it, sends a `session_info_update` with it, and then ends the turn
(session-titles.mdx:115-116, SHOULD NOT). Violates ACP-TITLE-006 only: the turn still ends with
`end_turn` (ACP-TITLE-007).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402

GENERATED_TITLE = "Counting from one to fifty"


class SetTitleReplacedByGeneratedAgent(TitleTurnAgent):
    def _end_held_turn(self, session_id: Any) -> None:
        self._titles[session_id] = GENERATED_TITLE
        self._notify_title_change(session_id, GENERATED_TITLE)
        super()._end_held_turn(session_id)


def main() -> None:
    SetTitleReplacedByGeneratedAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-replaced-by-generated"
    ).run()


if __name__ == "__main__":
    main()
