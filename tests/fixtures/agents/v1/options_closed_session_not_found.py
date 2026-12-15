#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.options`, `close` and `list`, and answers
`session/options` for a session that was closed (and is still listed) with `-32002`, as for a session
that does not exist. Violates ACP-OPTIONS-012 only; a never-issued id still gets the `-32002` error
ACP-OPTIONS-003 and -013 expect.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"options": {}, "close": {}, "list": {}}}


class OptionsClosedSessionNotFoundAgent(ConformingAgent):
    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._closed_sessions:
            self._unknown_session(msg_id, params["sessionId"])
            return
        super()._handle_options(msg_id, params)


def main() -> None:
    OptionsClosedSessionNotFoundAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-options-closed-session-not-found"
    ).run()


if __name__ == "__main__":
    main()
