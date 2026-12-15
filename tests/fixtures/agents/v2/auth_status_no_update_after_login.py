#!/usr/bin/env python3
"""Defect fixture for ACP-AUTH-009 (ADVISORY): requires authentication, advertises `auth.status` and
reports `unauthenticated` until `auth/login`, after which `auth/status` reports `authenticated`, but
it never sends an `auth/status_update`. Agents SHOULD send one when their status changes, including
after `auth/login`. Only trips the row with `--auth-method tck`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]
CAPABILITIES = {"session": {}, "auth": {"status": {}}}


class AuthStatusNoUpdateAfterLoginAgent(ConformingAgent):
    def _send_auth_status_update(self) -> None:
        return


def main() -> None:
    AuthStatusNoUpdateAfterLoginAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-status-no-update-after-login",
        auth_methods=AUTH_METHODS,
        require_auth=True,
    ).run()


if __name__ == "__main__":
    main()
