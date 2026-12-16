#!/usr/bin/env python3
"""Non-conforming fixture: advertises `auth.status` and reports `state: "authenticated"` with an
empty `accounts` list on a fresh connection. `authenticated` means credentials are configured, and
agents SHOULD list the accounts they have configured and mark the ones in use `active: true`.
Violates ACP-AUTH-012 (ADVISORY) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"auth": {"status": {}}}


class AuthAuthenticatedNoAccountsAgent(ConformingAgent):
    def _auth_status_snapshot(self) -> dict[str, Any]:
        return {"state": "authenticated", "accounts": []}


def main() -> None:
    AuthAuthenticatedNoAccountsAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-auth-authenticated-no-accounts"
    ).run()


if __name__ == "__main__":
    main()
