#!/usr/bin/env python3
"""Non-conforming fixture: reuses one `cursorId` for every cursor it announces, so the second
`cursor_update` for it carries a different anchor than the first (a cursor never moves). It
otherwise behaves like a conforming cursor-announcing agent. Violates ACP-CURSOR-001, and as a cascade the
ADVISORY ACP-FORK-005: no cursor is anchored `after` the last entity. On a rewind client the shared
`cursorId` also names a valid cursor again after a rewind (the one it recorded for the replay), so a
repeated `session/rewind` is accepted: ACP-REWIND-003 FAILs too.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class CursorAnchorMovesAgent(CursorsMixin, ConformingAgent):
    def _new_cursor_id(self, session_id: Any) -> str:
        return "cur-shared"


def main() -> None:
    CursorAnchorMovesAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-cursor-anchor-moves").run()


if __name__ == "__main__":
    main()
