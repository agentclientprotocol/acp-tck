#!/usr/bin/env python3
"""Defect fixture for ACP-AUTH-007: advertises `auth.status` and answers `auth/status` normally
until `auth/login` has succeeded on the connection, then rejects it with `-32000`. `auth/status`
MUST be accepted at any time after `initialize`. Only the probe after `auth/login` (run with
`--auth-method tck`) fails; the probe right after `initialize` passes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [
    {"methodId": "tck", "type": "agent", "name": "TCK"},
]
CAPABILITIES = {"session": {}, "auth": {"status": {}}}


class AuthStatusErrorsAfterLoginAgent(ConformingAgent):
    def _handle_auth_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._authenticated:
            self._error(msg_id, -32000, "Authentication required")
            return
        super()._handle_auth_status(msg_id, params)


def main() -> None:
    AuthStatusErrorsAfterLoginAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-status-errors-after-login",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
