#!/usr/bin/env python3
"""Non-conforming fixture: advertises `auth.status` and one `authMethods` entry, reports
`not_required` from `auth/status`, but answers `session/new` with `-32000` (authentication
required) until `authenticate`. `not_required` means no authentication is needed. Violates
ACP-AUTH-011 (ADVISORY) only. Its `-32000` makes the session-dependent tests SKIP with
`AUTH-GATED:` (the run is blocked by authentication), so the CLI test asserts within `-k
authentication` only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]
CAPABILITIES = {"auth": {"status": {}}}


class AuthNotRequiredButGatedAgent(ConformingAgent):
    def _auth_status_snapshot(self) -> dict[str, Any]:
        return {"state": "not_required"}


def main() -> None:
    AuthNotRequiredButGatedAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-not-required-but-gated",
        auth_methods=AUTH_METHODS,
        require_auth=True,
    ).run()


if __name__ == "__main__":
    main()
