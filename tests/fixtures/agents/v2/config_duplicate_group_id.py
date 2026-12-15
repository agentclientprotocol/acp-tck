#!/usr/bin/env python3
"""Non-conforming fixture: a grouped `select` uses the `groupId` `levels` for two groups
(session-config-options.mdx:155: each `groupId` MUST be unique within the option). The values are all
different and `currentValue` is declared, so `ACP-CONFIG-001`/`210` still PASS. FAILs exactly
`ACP-CONFIG-214`; the shape is schema-valid.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

_VERBOSITY_OPTION = {
    "configId": "verbosity",
    "name": "Verbosity",
    "type": "select",
    "currentValue": "normal",
    "options": [
        {
            "groupId": "levels",
            "name": "Low",
            "options": [{"value": "quiet", "name": "Quiet"}, {"value": "normal", "name": "Normal"}],
        },
        {
            "groupId": "levels",
            "name": "High",
            "options": [{"value": "loud", "name": "Loud"}, {"value": "verbose", "name": "Verbose"}],
        },
    ],
}


def main() -> None:
    ConformingAgent(
        capabilities={"session": {}},
        config_options=[dict(_VERBOSITY_OPTION)],
        agent_name="tck-fixture-config-duplicate-group-id",
    ).run()


if __name__ == "__main__":
    main()
