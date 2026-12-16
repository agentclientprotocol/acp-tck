#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises one `authMethods` entry and lets `session/new`
through, but answers every `session/list` and `session/close` with `-32000` (authentication
required). Both are probed by ADVISORY rows only (`ACP-LIST-210`, `ACP-CLOSE-003`), so each SKIPs
with the method named in the reason and without the `AUTH-GATED:` marker.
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
