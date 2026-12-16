#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.status` and answers `session/status` for an
unknown session with `-32602` instead of `-32002` with `data.sessionId` (error.mdx:71). FAILs exactly
`ACP-STATUS-001` (CAPABILITY); every other method still answers an unknown session correctly.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"session": {"status": {}}}


class StatusUnknownSessionWrongCodeAgent(ConformingAgent):
    def _handle_session_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id in self._sessions or session_id in self._closed_sessions:
            super()._handle_session_status(msg_id, params)
        else:
            self._error(msg_id, -32602, "Invalid params")


def main() -> None:
    StatusUnknownSessionWrongCodeAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-status-unknown-session-wrong-code"
    ).run()


if __name__ == "__main__":
    main()
