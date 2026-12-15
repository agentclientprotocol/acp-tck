#!/usr/bin/env python3
"""Near-conforming fixture: a cursor-announcing agent whose prompt turns announce the end-of-turn
cursor only after the idle `state_update`, not before it (the session-fork.mdx:122 SHOULD asks for
it before). The cursor is still in the session's history, so a full `session/resume` replays it
before `replay_complete` and the replay end conforms. Violates `ACP-FORK-005` (ADVISORY, a WARN: the
verdict stays CONFORMANT) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class EndCursorAfterIdleAgent(CursorsMixin, ConformingAgent):
    def _send_idle_update(self, session_id: Any, stop_reason: str | None) -> None:
        super(CursorsMixin, self)._send_idle_update(session_id, stop_reason)  # the idle first
        self._announce_end_cursor(session_id)


def main() -> None:
    EndCursorAfterIdleAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-end-cursor-after-idle"
    ).run()


if __name__ == "__main__":
    main()
