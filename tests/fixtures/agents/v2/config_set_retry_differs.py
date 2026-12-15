#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: a `session/set_config_option` repeated right after itself
with the same parameters is not idempotent: the repeat also flips the boolean option, so its complete
list reports other `(configId, currentValue)` pairs than the first call's (overview.mdx:273,289: a retry
sets the same value and returns the current options). Violates ACP-CONFIG-213 only; requests that differ
(the probes of ACP-CONFIG-207..209) never count as a repeat.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _config_turn import config_options  # noqa: E402


class ConfigSetRetryDiffersAgent(ConformingAgent):
    _last_set: str | None = None

    def _handle_set_config_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        request = repr(sorted(params.items()))
        if request == self._last_set:
            for option in self._config_options:
                if option.get("type") == "boolean":
                    option["currentValue"] = not option["currentValue"]
        self._last_set = request
        super()._handle_set_config_option(msg_id, params)


def main() -> None:
    ConfigSetRetryDiffersAgent(
        capabilities={"session": {}}, config_options=config_options(), agent_name="tck-fixture-config-set-retry-differs"
    ).run()


if __name__ == "__main__":
    main()
