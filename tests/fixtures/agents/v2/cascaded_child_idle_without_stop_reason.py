#!/usr/bin/env python3
"""Non-conforming fixture: `cancellable_subagent.py`, except that cancelling the parent stops the
foreground child it waits on about 1 s later with an `idle` that carries no `stopReason`, though
the Agent MUST use `cancelled` when it confirms foreground cancellation (`subagents.mdx:404`,
prompt-lifecycle.mdx:1375,1485). FAILs exactly `ACP-SUBAGENT-202`. Within the `-k` scope of the
`test_subagent_controls.py` module, with `--cancel-prompt __hang__` and `--timeout 4`.
"""

import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from cancellable_subagent import CancellableSubagentAgent  # noqa: E402


class CascadedChildIdleWithoutStopReasonAgent(CancellableSubagentAgent):
    def _cascade_cancel(self, session_id: Any) -> None:
        for child_id in list(self._running_children.get(session_id, [])):
            time.sleep(1.0)
            self._stop_child(session_id, child_id, None)


def main() -> None:
    CascadedChildIdleWithoutStopReasonAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
