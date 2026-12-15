#!/usr/bin/env python3
"""Non-conforming fixture: `session/fork` rejects a request without a `cursorId` (omitted or `null`)
with `-32602`, though an agent MUST NOT reject a fork only because it has no cursor. A valid cursor
still forks, and a cursor it did not issue is rejected like in a conforming agent. Violates
ACP-FORK-001 only; ACP-FORK-002 SKIPs (the fork it needs failed).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class ForkRequiresCursorAgent(CursorsMixin, ConformingAgent):
    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._sessions and params.get("cursorId") is None:
            self._error(msg_id, -32602, "Invalid params: cursorId is required")
            return
        super()._handle_fork(msg_id, params)


def main() -> None:
    ForkRequiresCursorAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-fork-requires-cursor").run()


if __name__ == "__main__":
    main()
