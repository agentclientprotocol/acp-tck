#!/usr/bin/env python3
"""Non-conforming fixture: advertises `auth.status` and answers `auth/status` normally until the
connection holds a session, then rejects it with `-32000` (authentication required). `auth/status`
MUST be accepted at any time after `initialize`. Violates ACP-AUTH-007 only (its probe after
`session/new`); the probe right after `initialize` still passes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"auth": {"status": {}}}


class AuthStatusRejectsAfterSessionAgent(ConformingAgent):
    def _handle_auth_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._sessions:
            self._error(msg_id, -32000, "Authentication required")
            return
        super()._handle_auth_status(msg_id, params)


def main() -> None:
    AuthStatusRejectsAfterSessionAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-auth-status-rejects-after-session"
    ).run()


if __name__ == "__main__":
    main()
