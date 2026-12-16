#!/usr/bin/env python3
"""Defect fixture for ACP-AUTH-212 (ADVISORY): advertises one `authMethods` entry and answers a
second `auth/login` on a connection that is already authenticated with `-32603`, although
`auth/login` is idempotent. Only trips the row with `--auth-method tck`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class AuthLoginRepeatFailsAgent(ConformingAgent):
    def _handle_login(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._authenticated:
            self._error(msg_id, -32603, "Already authenticated")
            return
        super()._handle_login(msg_id, params)


def main() -> None:
    AuthLoginRepeatFailsAgent(
        capabilities={"session": {}},
        agent_name="tck-fixture-auth-login-repeat-fails",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
