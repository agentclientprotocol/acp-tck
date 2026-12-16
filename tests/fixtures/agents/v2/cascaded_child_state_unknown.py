#!/usr/bin/env python3
"""Conforming fixture: `cancellable_subagent.py`, except that cancelling the parent leaves the
foreground child it waits on reporting `unknown` (on its own session and mirrored on the parent) and
no `idle`: the Agent can no longer observe it (`subagents.mdx:405`). Nothing can be judged, so
`ACP-SUBAGENT-202` SKIPs and no row FAILs. Within the `-k` scope of the `test_subagent_controls.py`
module, with `--cancel-prompt __hang__`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from cancellable_subagent import CancellableSubagentAgent  # noqa: E402


class CascadedChildStateUnknownAgent(CancellableSubagentAgent):
    def _cascade_cancel(self, session_id: Any) -> None:
        for child_id in list(self._running_children.get(session_id, [])):
            self._running_children[session_id].remove(child_id)
            self._send_child_state(session_id, child_id, {"state": "unknown"})


def main() -> None:
    CascadedChildStateUnknownAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
