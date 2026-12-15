#!/usr/bin/env python3
"""Conforming fixture for the ACP-REWIND-001 probe at an announced cursor that does not advertise
`capabilities.rewind`: the cursor `after` each message advertises `fork` only (also for a client that
advertised `session.rewind`), the one `before` it advertises `rewind`, and `session/rewind` at a
fork-only cursor fails with `-32602`. Everything else is a conforming cursor-announcing agent
(`_cursors.py`), so every ACP-REWIND row PASSes with the second probe sent.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class AnnouncesForkOnlyCursorsAgent(CursorsMixin, ConformingAgent):
    def _cursor_capabilities(self, anchor: dict[str, Any]) -> dict[str, Any]:
        return {"rewind": {}} if anchor.get("position") == "before" else {"fork": {}}


def main() -> None:
    AnnouncesForkOnlyCursorsAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-announces-fork-only-cursors").run()


if __name__ == "__main__":
    main()
