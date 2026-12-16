#!/usr/bin/env python3
"""Defect fixture for ACP-AUTH-010 (ADVISORY): requires authentication, advertises `auth.status` and
sends the `auth/status_update` for a successful `auth/login` twice, with the same snapshot. Agents
SHOULD only send an update when the reported status differs from the last one sent. Only trips the
row with `--auth-method tck`; ACP-AUTH-009 still PASSes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]
CAPABILITIES = {"session": {}, "auth": {"status": {}}}


class AuthStatusDuplicateUpdatesAgent(ConformingAgent):
    def _send_auth_status_update(self) -> None:
        super()._send_auth_status_update()
        if self._auth_capability("status") is not None:
            self._notify("auth/status_update", self._auth_status_snapshot())


def main() -> None:
    AuthStatusDuplicateUpdatesAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-status-duplicate-updates",
        auth_methods=AUTH_METHODS,
        require_auth=True,
    ).run()


if __name__ == "__main__":
    main()
