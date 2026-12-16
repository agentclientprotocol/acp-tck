#!/usr/bin/env python3
"""Conforming fixture: advertises `sessionCapabilities.title` and `list`, and holds the TCK's mid-turn
prompt (`_titles.py`) and, once the rename is answered, asks for permission. The turn ends `end_turn`
once the request was answered with an option, and `cancelled` only if the mock client answered it
`cancelled`. So ACP-TITLE-007 PASSes only while the mock client grants the request instead of
cancelling it for the rename (a rename cancels nothing, `session-titles.mdx:112`).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _titles import PermissionTitleTurnAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


def main() -> None:
    PermissionTitleTurnAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-asks-permission").run()


if __name__ == "__main__":
    main()
