#!/usr/bin/env python3
"""Non-conforming fixture: `cancellable_subagent.py`, except that cancelling the parent stops the
foreground child it waits on about 1 s later with `idle`/`end_turn` instead of `cancelled`, well
after the race window in which an already-ended child could excuse that (`subagents.mdx:404,406`,
prompt-lifecycle.mdx:1485). FAILs exactly `ACP-SUBAGENT-202`. Within the `-k` scope of the
`test_subagent_controls.py` module, with `--cancel-prompt __hang__` and `--timeout 4` (so the
1 s is inside the wait but past the race window).
"""

import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from cancellable_subagent import CancellableSubagentAgent  # noqa: E402


class CascadedChildEndsEndTurnAgent(CancellableSubagentAgent):
    def _cascade_cancel(self, session_id: Any) -> None:
        for child_id in list(self._running_children.get(session_id, [])):
            time.sleep(1.0)
            self._stop_child(session_id, child_id, "end_turn")


def main() -> None:
    CascadedChildEndsEndTurnAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
