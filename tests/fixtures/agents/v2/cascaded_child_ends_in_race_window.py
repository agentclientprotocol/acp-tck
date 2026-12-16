#!/usr/bin/env python3
"""Conforming fixture: `cancellable_subagent.py`, except that cancelling the parent finds the
foreground child it waits on already ended: it reports `idle`/`end_turn` at once, within the race
window, as work that ended on its own as the cancel arrived (a cancellation that arrives after the
work ended does not change its outcome, `subagents.mdx:406`). Nothing is judged, so
`ACP-SUBAGENT-202` SKIPs and no row FAILs. Within the `-k` scope of the `test_subagent_controls.py`
module, with `--cancel-prompt __hang__`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from cancellable_subagent import CancellableSubagentAgent  # noqa: E402


class CascadedChildEndsInRaceWindowAgent(CancellableSubagentAgent):
    def _cascade_cancel(self, session_id: Any) -> None:
        for child_id in list(self._running_children.get(session_id, [])):
            self._stop_child(session_id, child_id, "end_turn")


def main() -> None:
    CascadedChildEndsInRaceWindowAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
