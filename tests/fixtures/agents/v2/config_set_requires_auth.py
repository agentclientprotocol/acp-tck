#!/usr/bin/env python3
"""Fixture for the `-32000` handling of ACP-CONFIG-213 and 216: advertises one `authMethods` entry, lets
`session/new` through, but answers every `session/set_config_option` with `-32000` (authentication
required), mid-turn or not (`_config_turn.py` holds the TCK's mid-turn prompt so the request reaches
ACP-CONFIG-216). ACP-CONFIG-216 (CAPABILITY) SKIPs with the `AUTH-GATED:` marker, which blocks the
verdict; ACP-CONFIG-213 (ADVISORY) SKIPs without it. The other rows that set an option FAIL, as they do
for any agent that refuses every set.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _config_turn import ConfigTurnAgent, config_options  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class ConfigSetRequiresAuthAgent(ConfigTurnAgent):
    def _set_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    ConfigSetRequiresAuthAgent(
        capabilities={"session": {}},
        config_options=config_options(),
        agent_name="tck-fixture-config-set-requires-auth",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
