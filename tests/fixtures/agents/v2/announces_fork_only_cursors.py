#!/usr/bin/env python3
"""Conforming fixture for the ACP-REWIND-001 probe at an announced cursor that does not advertise
`capabilities.rewind`: the cursors that accept forks advertise `fork` only (also for a client that
advertised `session.rewind`), the one before each agent message advertises `rewind` only, and
`session/rewind` at a fork-only cursor fails with `-32602`. Everything else is a conforming
cursor-announcing agent (`_cursors.py`), so every ACP-REWIND row PASSes with the second probe sent.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class AnnouncesForkOnlyCursorsAgent(CursorsMixin, ConformingAgent):
    def _fork_capabilities(self) -> dict[str, Any]:
        return {"fork": {}}


def main() -> None:
    AnnouncesForkOnlyCursorsAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-announces-fork-only-cursors"
    ).run()


if __name__ == "__main__":
    main()
