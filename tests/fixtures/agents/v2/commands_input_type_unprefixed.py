#!/usr/bin/env python3
"""Non-conforming fixture: advertises a `command` whose `input` has a custom `type` that does not
begin with `_` (`"voice"`; slash-commands.mdx:124: custom input types MUST begin with `_`). The
schema's `AvailableCommandInput` `other` branch accepts any string `type`, so the entry validates.

FAILs `ACP-COMMANDS-201` only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


def main() -> None:
    ConformingAgent(
        capabilities={"session": {}},
        available_commands=[
            {
                "type": "command",
                "name": "tck",
                "description": "A command with a custom input type",
                "input": {"type": "voice", "hint": "say it"},
            }
        ],
    ).run()


if __name__ == "__main__":
    main()
