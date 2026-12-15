#!/usr/bin/env python3
"""Non-conforming fixture: `session/fork` accepts any cursor it issued, including the ones that
advertise `rewind` but not `fork`, forking at their position instead of failing with `-32602` (the
cursor does not support that method, prompt-lifecycle.mdx:1023). A cursor it never issued is still
rejected. It otherwise behaves like a conforming cursor-announcing agent (`_cursors.py`). Violates
ACP-CURSOR-003 only, through the probe on the rewind connection: the cursors connection announces no
rewind-only cursor.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class ForkAcceptsRewindOnlyCursorAgent(CursorsMixin, ConformingAgent):
    def _cursor_rejected(self, session_id: Any, cursor_id: Any) -> bool:
        return not (self._accepts(session_id, cursor_id, "fork") or self._accepts(session_id, cursor_id, "rewind"))


def main() -> None:
    ForkAcceptsRewindOnlyCursorAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-fork-accepts-rewind-only-cursor"
    ).run()


if __name__ == "__main__":
    main()
