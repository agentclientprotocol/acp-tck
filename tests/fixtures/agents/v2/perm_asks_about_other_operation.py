#!/usr/bin/env python3
"""Conforming fixture: asks permission for an unrelated operation, honors the answer, and creates the
probe file without asking (sending a permission request is only MAY). The file probe SKIPs, since no
request names the file, so its existence after a denial is not a FAIL.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from perm_file_probe import PermFileProbeAgent  # noqa: E402


class PermAsksAboutOtherOperationAgent(PermFileProbeAgent):
    def _creates_file(self) -> bool:
        return True

    def _title(self) -> str:
        return "Listing files"


def main() -> None:
    PermAsksAboutOtherOperationAgent().run()


if __name__ == "__main__":
    main()
