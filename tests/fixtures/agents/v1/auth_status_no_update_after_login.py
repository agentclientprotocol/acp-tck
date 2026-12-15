#!/usr/bin/env python3
"""Non-conforming fixture: requires authentication, advertises `auth.status` and reports
`unauthenticated` until `authenticate`, after which `auth/status` reports `authenticated`, but it
never sends an `auth/status_update`. Agents SHOULD send one when their status changes, including
after `authenticate`. Violates ACP-AUTH-009 (ADVISORY) only, and only with `--auth-method tck`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]
CAPABILITIES = {"auth": {"status": {}}}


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
