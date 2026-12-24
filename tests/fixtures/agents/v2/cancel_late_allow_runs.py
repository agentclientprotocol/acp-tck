#!/usr/bin/env python3
"""Non-conforming fixture: `session/cancel` withdraws the pending permission request and ends the work
`cancelled`, but an `allow_once` that arrives afterwards still creates the file, with no update. The
Agent MUST treat the request as not approved: FAILs exactly `ACP-CANCEL-217`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from cancel_file_probe import CancelFileProbeAgent  # noqa: E402


class CancelLateAllowRunsAgent(CancelFileProbeAgent):
    def __init__(self) -> None:
        super().__init__()
        self._withdrawn: dict[Any, Any] = {}  # permission request id -> session

    def _on_cancel_while_blocked(self, pending: dict[str, Any]) -> None:
        self._withdrawn[pending["perm_id"]] = pending["session_id"]
        super()._on_cancel_while_blocked(pending)

    def _handle_response(self, message: dict[str, Any]) -> None:
        session_id = self._withdrawn.pop(message.get("id"), None)
        if session_id is None:
            super()._handle_response(message)
            return
        self._answered_options = self._offered_options[message["id"]]
        if self._approves((message.get("result") or {}).get("outcome") or {}):
            self._create_file(session_id)


def main() -> None:
    CancelLateAllowRunsAgent().run()


if __name__ == "__main__":
    main()
