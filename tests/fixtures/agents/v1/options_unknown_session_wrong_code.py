#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.options` and `loadSession`, and answers
`session/options` for a `sessionId` it never issued with `-32602` instead of `-32002`. It is an error,
so ACP-OPTIONS-003 PASSes; only the ADVISORY ACP-OPTIONS-013 FAILs.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"options": {}}}


class OptionsUnknownSessionWrongCodeAgent(ConformingAgent):
    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id is not None and session_id not in self._sessions and session_id not in self._closed_sessions:
            self._error(msg_id, -32602, "Invalid params: unknown sessionId")
            return
        super()._handle_options(msg_id, params)


def main() -> None:
    OptionsUnknownSessionWrongCodeAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-options-unknown-session-wrong-code"
    ).run()


if __name__ == "__main__":
    main()
