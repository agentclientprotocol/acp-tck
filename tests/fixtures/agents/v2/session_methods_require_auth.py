#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises one `authMethods` entry and lets `session/new`
through, but answers every `session/list` and `session/close` with `-32000` (authentication
required), which authentication.mdx:197 allows for any request except `initialize` and the `auth/*`
ones.

A full run without `--auth-method` has no FAIL. Each CAPABILITY row that needs one of the two
methods (`ACP-LIST-001`/`002`/`003`/`203`/`204`/`205`, `ACP-CLOSE-001`/`002`/`203`, ...) SKIPs with the
`AUTH-GATED:` marker and each ADVISORY row (`ACP-LIST-207`/`210`, `ACP-CLOSE-003`) SKIPs without it,
naming the method. The marked SKIPs set `blocked_by_auth`, so the verdict is still NOT CONFORMANT
("blocked by authentication"), as for `gated_by_auth.py`; that verdict reflects the SKIPs, not a defect.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class SessionMethodsRequireAuthAgent(ConformingAgent):
    def _handle_list_sessions(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")

    def _handle_close_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    SessionMethodsRequireAuthAgent(
        capabilities={"session": {}},
        agent_name="tck-fixture-session-methods-require-auth",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
