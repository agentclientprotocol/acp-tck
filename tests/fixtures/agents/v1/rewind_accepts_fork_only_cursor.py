#!/usr/bin/env python3
"""Non-conforming fixture: the cursor `after` each message advertises `fork` only, and `session/rewind`
at it succeeds all the same, rewinding to its position instead of failing with `-32602` (the cursor
does not support that method). A `session/rewind` with a cursor it never issued is still rejected. It
otherwise behaves like `announces_fork_only_cursors.py`. Violates ACP-REWIND-001 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class RewindAcceptsForkOnlyCursorAgent(CursorsMixin, ConformingAgent):
    def _cursor_capabilities(self, anchor: dict[str, Any]) -> dict[str, Any]:
        return {"rewind": {}} if anchor.get("position") == "before" else {"fork": {}}

    def _rewind_rejected(self, session_id: Any, cursor_id: Any) -> bool:
        return not (self._accepts(session_id, cursor_id, "rewind") or self._accepts(session_id, cursor_id, "fork"))


def main() -> None:
    RewindAcceptsForkOnlyCursorAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-rewind-accepts-fork-only-cursor"
    ).run()


if __name__ == "__main__":
    main()
