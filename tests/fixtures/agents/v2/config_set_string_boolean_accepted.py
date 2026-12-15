#!/usr/bin/env python3
"""Non-conforming fixture: `session/set_config_option` coerces a string `boolean` value (`"true"`/`"false"`)
and succeeds instead of rejecting it with `-32602` (session-config-options.mdx:290: a `boolean` option's
value MUST be a boolean). Every other invalid value is rejected as usual. FAILs exactly `ACP-CONFIG-208`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _config_turn import config_options  # noqa: E402


class ConfigSetStringBooleanAcceptedAgent(ConformingAgent):
    def _handle_set_config_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("type") == "boolean" and params.get("value") in ("true", "false"):
            params = {**params, "value": params["value"] == "true"}
        super()._handle_set_config_option(msg_id, params)


def main() -> None:
    ConfigSetStringBooleanAcceptedAgent(
        capabilities={"session": {}},
        config_options=config_options(),
        agent_name="tck-fixture-config-set-string-boolean-accepted",
    ).run()


if __name__ == "__main__":
    main()
