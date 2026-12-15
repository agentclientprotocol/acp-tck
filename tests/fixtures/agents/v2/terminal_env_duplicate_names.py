#!/usr/bin/env python3
"""A defect fixture for ACP-AUTH-213 (ADVISORY): advertises a `type: "terminal"` auth method
whose `env` array has two entries sharing the same `name` -- names SHOULD be unique, otherwise the
last one wins (`docs/protocol/v2/draft/authentication.mdx:208-209`). The run WARNs and stays
CONFORMANT; the shape row ACP-AUTH-006 passes. v1's `env` is a string map, so the duplicate-name
defect has no v1 counterpart.

The terminal method is advertised *only* when the connecting client itself advertised
`capabilities.auth.terminal: {}` -- otherwise this fixture would also (correctly) trip
ACP-AUTH-002 on every other connection, muddying the "exactly ACP-AUTH-213" self-test. This
mirrors how ACP-AUTH-002/006/213 are tested against two different connections in
`test_authentication.py`: the default connection (no terminal capability) sees no `authMethods`
at all from this fixture and is unaffected; the dedicated second connection that does advertise
`capabilities.auth.terminal` is the only one that ever sees the duplicate-name descriptor.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

TERMINAL_METHOD = {
    "methodId": "term",
    "type": "terminal",
    "name": "Terminal",
    "env": [
        {"name": "DUP", "value": "1"},
        {"name": "DUP", "value": "2"},
    ],
}


class ConditionalTerminalAgent(ConformingAgent):
    def _initialize_result(self, params: dict[str, Any]) -> dict[str, Any]:
        result = super()._initialize_result(params)
        client_capabilities = params.get("capabilities")
        # The INIT-214/ERROR-006 probes send a non-object `capabilities`.
        auth_capabilities = client_capabilities.get("auth") if isinstance(client_capabilities, dict) else None
        terminal_advertised = isinstance(auth_capabilities, dict) and isinstance(
            auth_capabilities.get("terminal"), dict
        )
        if terminal_advertised:
            result["authMethods"] = [TERMINAL_METHOD]
        return result


def main() -> None:
    ConditionalTerminalAgent(
        capabilities={"session": {}}, agent_name="tck-fixture-terminal-env-duplicate-names"
    ).run()


if __name__ == "__main__":
    main()
