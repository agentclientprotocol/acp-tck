#!/usr/bin/env python3
"""Non-conforming fixture: a rewind does not invalidate its cursor, so the same `session/rewind`
repeated after it succeeded is accepted again instead of failing with `-32602` (overview.mdx:296). It
otherwise behaves like a conforming cursor-announcing agent (`_cursors.py`). Violates ACP-REWIND-003
only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class RewindRetryAcceptedAgent(CursorsMixin, ConformingAgent):
    def _rewind_history(self, session_id: str, cursor_id: str) -> None:
        state = dict(self._cursor_state[session_id][cursor_id])
        super()._rewind_history(session_id, cursor_id)
        self._cursor_state[session_id][cursor_id] = state  # the cursor stays valid


def main() -> None:
    RewindRetryAcceptedAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-rewind-retry-accepted"
    ).run()


if __name__ == "__main__":
    main()
