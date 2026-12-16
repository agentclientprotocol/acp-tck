#!/usr/bin/env python3
"""Near-conforming fixture: advertises `session.fork` but never announces a cursor, and `session/fork`
rejects any `cursorId` with `-32602` since none was issued. ACP-CURSOR-003 probes it all the same
(literal reading of the rule) and PASSes; ACP-CURSOR-001, -002 and -004 SKIP. A prompt turn ends
and no fork-capable `after` cursor was announced at all, so the ADVISORY ACP-FORK-005 FAILs (a WARN:
the verdict stays CONFORMANT). ACP-FORK-007 SKIPs (no cursor to fork at); ACP-FORK-006 PASSes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class ForksWithoutCursorsAgent(CursorsMixin, ConformingAgent):
    _announce_cursors = False  # no before cursor, no end cursor, no rewind cursor


def main() -> None:
    ForksWithoutCursorsAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-forks-without-cursors"
    ).run()


if __name__ == "__main__":
    main()
