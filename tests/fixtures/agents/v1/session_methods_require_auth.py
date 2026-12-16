#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises one `authMethods` entry and lets `session/new`
through, but answers every `session/list`, `session/close`, `session/load` and `session/resume` with
`-32000` (authentication required), the code `error.mdx:34` defines for a request that needs
authentication first. It advertises `loadSession` and the `list`, `close` and `resume` session
capabilities, so the rows that probe those methods run.

A full run without `--auth-method` has no FAIL: each CAPABILITY row that needs one of the gated
methods SKIPs with the `AUTH-GATED:` marker, each ADVISORY one SKIPs without it. The marked SKIPs
set `blocked_by_auth`, so the verdict is still NOT CONFORMANT ("blocked by authentication"), as for
`gated_by_auth.py`; that verdict reflects the SKIPs, not a defect.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]


class SessionMethodsRequireAuthAgent(ConformingAgent):
    def _handle_list(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")

    def _handle_close(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")

    def _handle_load(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")

    def _handle_resume(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._error(msg_id, -32000, "Authentication required")


def main() -> None:
    SessionMethodsRequireAuthAgent(
        capabilities={
            "loadSession": True,
            "sessionCapabilities": {"list": {}, "close": {}, "resume": {}},
        },
        agent_name="tck-fixture-session-methods-require-auth",
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
