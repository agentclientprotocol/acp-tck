#!/usr/bin/env python3
"""Non-conforming fixture: besides a valid `select`, `configOptions` carries an option of the type
`slider`, which neither the schema defines nor begins with `_` (session-config-options.mdx:244: a custom
option type MUST begin with `_`). The schema's open `other` branch accepts it, so `ACP-CONFIG-201` PASSes.
FAILs exactly `ACP-CONFIG-215`.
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
    "options": [{"value": "quiet", "name": "Quiet"}, {"value": "normal", "name": "Normal"}],
}
_SLIDER_OPTION = {"configId": "volume", "name": "Volume", "type": "slider", "currentValue": 5}


def main() -> None:
    ConformingAgent(
        capabilities={"session": {}},
        config_options=[dict(_VERBOSITY_OPTION), dict(_SLIDER_OPTION)],
        agent_name="tck-fixture-config-custom-type-unprefixed",
    ).run()


if __name__ == "__main__":
    main()
