#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `sessionCapabilities.options` (with `loadSession`,
`close` and `list`) and one `authMethods` entry, lets `session/new` through, but answers every
`session/options` with `-32000` (authentication required). Every `session/options` row SKIPs: the
CAPABILITY rows (ACP-OPTIONS-001..003, -012) with the `AUTH-GATED:` marker, which blocks the verdict,
the ADVISORY ACP-OPTIONS-013 without it.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"options": {}, "close": {}, "list": {}}}
AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]


class OptionsRequiresAuthAgent(ConformingAgent):
    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    OptionsRequiresAuthAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-options-requires-auth", auth_methods=AUTH_METHODS
    ).run()


if __name__ == "__main__":
    main()
