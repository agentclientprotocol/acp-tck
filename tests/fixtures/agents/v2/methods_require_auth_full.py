#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: `conforming_full.py`, except that every request whose method
is named in the `TCK_FIXTURE_GATED_METHODS` environment variable (comma-separated, e.g.
`session/delete,session/archive`) is answered with `-32000` (authentication required), which
authentication.mdx:197 allows for any request except `initialize` and the `auth/*` ones. `session/new`
is never gated, so a run reaches the gated method. A test sets the variable for the one group of methods
it probes; without it the fixture is `conforming_full.py`.

Each row that needs a gated method SKIPs instead of FAILing (CAPABILITY rows with `AUTH-GATED:`,
ADVISORY rows without), so a run has no FAIL; the marked SKIPs set `blocked_by_auth`.
"""

import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

import conforming_full  # noqa: E402

GATED_METHODS = {m for m in os.environ.get("TCK_FIXTURE_GATED_METHODS", "").split(",") if m}


class MethodsRequireAuthFullAgent(conforming_full.ConformingFullAgent):
    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method in GATED_METHODS:
            self._error(msg_id, -32000, "Authentication required")
            return
        super()._handle_request(method, msg_id, params)


def main() -> None:
    conforming_full.ConformingFullAgent = MethodsRequireAuthFullAgent
    conforming_full.main()


if __name__ == "__main__":
    main()
