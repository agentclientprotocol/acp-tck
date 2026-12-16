#!/usr/bin/env python3
"""Non-conforming fixture: `configOptions` lists the `debug_mode` option twice
(session-config-options.mdx:96-97: each `configId` MUST be unique within `configOptions`). Every entry is
schema-valid and every select value is unique. FAILs exactly `ACP-CONFIG-214`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _config_turn import config_options  # noqa: E402


def main() -> None:
    options = config_options()
    ConformingAgent(
        capabilities={"session": {}},
        config_options=[*options, {**options[1], "name": "Debug mode (again)"}],
        agent_name="tck-fixture-config-duplicate-config-id",
    ).run()


if __name__ == "__main__":
    main()
