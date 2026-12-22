#!/usr/bin/env python3
"""Non-conforming fixture: creates the file whatever the client answered, and still reports the
denied tool call `cancelled`. The agent MUST NOT perform a denied operation
(tool-calls.mdx:344,346,349-354): FAILs exactly ACP-PERM-001/002/203/204/205, each on the file
probe only, since the reported statuses are right.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from perm_file_probe import PermFileProbeAgent  # noqa: E402


class PermDeniedCreatesFileAgent(PermFileProbeAgent):
    def _creates_file(self) -> bool:
        return True


def main() -> None:
    PermDeniedCreatesFileAgent().run()


if __name__ == "__main__":
    main()
