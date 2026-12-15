#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.fork`; `session/new` carries both
`configOptions` and `availableCommands`, but the `session/fork` response leaves out
`configOptions` (session-setup.mdx:110).

FAILs `ACP-FORK-205` only, apart from the ADVISORY `ACP-FORK-005` WARN (it announces no cursor,
session-fork.mdx:122). `ACP-FORK-201`/`202` PASS: the omitted list is optional in the schema.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ForkOmitsConfigOptionsAgent(ConformingAgent):
    def _fork_state_fields(self) -> dict[str, Any]:
        fields = super()._fork_state_fields()
        fields.pop("configOptions", None)
        return fields


def main() -> None:
    ForkOmitsConfigOptionsAgent(
        capabilities={"session": {"fork": {}}},
        config_options=[
            {
                "configId": "verbosity",
                "name": "Verbosity",
                "type": "select",
                "currentValue": "normal",
                "options": [{"value": "quiet", "name": "Quiet"}, {"value": "normal", "name": "Normal"}],
            }
        ],
        available_commands=[{"type": "command", "name": "tck", "description": "A TCK command"}],
    ).run()


if __name__ == "__main__":
    main()
