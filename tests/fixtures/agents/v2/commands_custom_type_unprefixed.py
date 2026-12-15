#!/usr/bin/env python3
"""Non-conforming fixture: advertises a command whose `type` is a custom value that does not begin
with `_` (`"macro"`; slash-commands.mdx:113: custom command types MUST begin with `_`). The schema's
`AvailableCommand` `other` branch accepts any string `type` with a `name` and `description`, so the
entry validates.

FAILs `ACP-COMMANDS-201` only: the entry is listed in `session/new`'s result, which `ACP-ENUM-201`
(it reads `available_commands_update`) does not scan.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


def main() -> None:
    ConformingAgent(
        capabilities={"session": {}},
        available_commands=[{"type": "macro", "name": "tck", "description": "A custom-type command"}],
    ).run()


if __name__ == "__main__":
    main()
