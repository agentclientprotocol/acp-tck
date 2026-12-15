#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.options` and accepts an initial
`configOptions` entry of `type: "boolean"` whose `value` is a string, instead of failing the request
with `-32602`. Every other malformed entry still fails with `-32602`. Violates ACP-OPTIONS-004 only,
through its `boolean`-entry probe.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _options_config import CAPABILITIES, config_options  # noqa: E402


class OptionsAcceptsBooleanStringAgent(ConformingAgent):
    def _initial_config_error(self, entries: Any) -> str | None:
        if isinstance(entries, list):
            entries = [e for e in entries if not (isinstance(e, dict) and e.get("type") == "boolean")]
        return super()._initial_config_error(entries)


def main() -> None:
    OptionsAcceptsBooleanStringAgent(
        capabilities=CAPABILITIES, config_options=config_options(), agent_name="tck-fixture-options-accepts-boolean-string"
    ).run()


if __name__ == "__main__":
    main()
