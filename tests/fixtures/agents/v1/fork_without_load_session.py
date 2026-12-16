#!/usr/bin/env python3
"""Fixture: advertises `sessionCapabilities.fork` but not `loadSession`, so a client cannot replay the
forked session's copied history (`session/resume` does not replay it). Everything else behaves like a
conforming forking agent. Violates ACP-FORK-004 only (ADVISORY).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"fork": {}}}


class ForkWithoutLoadSessionAgent(CursorsMixin, ConformingAgent):
    pass


def main() -> None:
    ForkWithoutLoadSessionAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-fork-without-load-session").run()


if __name__ == "__main__":
    main()
