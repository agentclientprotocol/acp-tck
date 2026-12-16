#!/usr/bin/env python3
"""Conforming fixture: asks permission for two tool calls in one turn, one request after the
other, with per-request option ids, and matches the selected `optionId` against the options of
the request being answered only. The `stale_option` probe (an id offered on the first request,
absent from the second) is therefore not approval: PASSes `ACP-PERM-002` with that probe judged,
and fails nothing.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _permission_sequence import AsksPermissionSequenceAgent  # noqa: E402


def main() -> None:
    AsksPermissionSequenceAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
