#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: advertises `sessionCapabilities.title` and `list`, and
withholds the response to the TCK's mid-turn prompt until the rename arrives (`_titles.py`). Once the
rename succeeded it generates a title: it sends a `session_info_update` with it, stores it, and then
ends the turn. Trips only ACP-TITLE-006 (an update and the listed title both differ from the stored
one); the turn still completes (ACP-TITLE-007).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _titles import TitleTurnAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}
GENERATED_TITLE = "Counting from one to fifty"


class SetTitleGeneratedTitleReplacesAgent(TitleTurnAgent):
    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        self._sessions[session_id]["title"] = GENERATED_TITLE
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_info_update", "title": GENERATED_TITLE}},
        )
        super()._finish_turn(prompt_id, session_id)


def main() -> None:
    SetTitleGeneratedTitleReplacesAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-generated-title-replaces"
    ).run()


if __name__ == "__main__":
    main()
