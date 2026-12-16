#!/usr/bin/env python3
"""Defect fixture for ACP-AUTH-212 (ADVISORY): advertises `auth.status` and answers a repeated
`auth/login` with a result, but each login adds an account, so the `auth/status` snapshot changes
although `auth/login` is idempotent (it leads to the same authenticated state). Only trips the row
with `--auth-method tck`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]
CAPABILITIES = {"session": {}, "auth": {"status": {}}}


class AuthLoginRepeatChangesStatusAgent(ConformingAgent):
    _logins = 0

    def _handle_login(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._logins += 1
        super()._handle_login(msg_id, params)

    def _auth_status_snapshot(self) -> dict[str, Any]:
        if self._authenticated:
            accounts = [{"label": f"TCK {n}", "active": n == self._logins} for n in range(1, self._logins + 1)]
            return {"state": "authenticated", "accounts": accounts}
        return super()._auth_status_snapshot()


def main() -> None:
    AuthLoginRepeatChangesStatusAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-login-repeat-changes-status",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
