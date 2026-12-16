#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `sessionCapabilities.additionalDirectories`
but not `list`. ACP-ADDDIRS-001 PASSes; ACP-LIST-005 needs `list` as well and SKIPs.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"additionalDirectories": {}}}


def main() -> None:
    ConformingAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-additional-directories-without-list").run()


if __name__ == "__main__":
    main()
