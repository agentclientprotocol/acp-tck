#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: requires authentication, advertises `auth.status` and
sends an `auth/status_update` with its `unauthenticated` snapshot right after `initialize`, then
another with the `authenticated` snapshot after a successful `auth/login`. Two distinct updates, so
ACP-AUTH-010 PASSes (with `--auth-method tck`) instead of SKIPping for want of a pair to compare.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]
CAPABILITIES = {"session": {}, "auth": {"status": {}}}


class AuthStatusUpdatesDistinctAgent(ConformingAgent):
    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        super()._handle_request(method, msg_id, params)
        if method == "initialize":
            self._send_auth_status_update()


def main() -> None:
    AuthStatusUpdatesDistinctAgent(
        capabilities=CAPABILITIES,
        agent_name="tck-fixture-auth-status-updates-distinct",
        auth_methods=AUTH_METHODS,
        require_auth=True,
    ).run()


if __name__ == "__main__":
    main()
