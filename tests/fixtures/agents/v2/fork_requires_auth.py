#!/usr/bin/env python3
"""Fixture for the `-32000` handling of ACP-FORK-001: advertises one `authMethods` entry, lets
`session/new` through, but answers every `session/fork` with `-32000` (authentication required).
ACP-FORK-001 (CAPABILITY) SKIPs with the `AUTH-GATED:` marker, which blocks the verdict.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class ForkRequiresAuthAgent(ConformingAgent):
    def _handle_fork_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    ForkRequiresAuthAgent(
        capabilities={"session": {"fork": {}}},
        agent_name="tck-fixture-fork-requires-auth",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
