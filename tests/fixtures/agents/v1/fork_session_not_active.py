#!/usr/bin/env python3
"""Non-conforming fixture: `session/fork` succeeds, but the new session is not active on the connection:
a `session/prompt` on it gets `-32002` until the client loads it (a fork is only usable after
`session/load`). Violates ACP-FORK-002 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class ForkSessionNotActiveAgent(CursorsMixin, ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._inactive: set[str] = set()

    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        before = set(self._sessions)
        super()._handle_fork(msg_id, params)
        self._inactive |= set(self._sessions) - before

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._inactive:
            self._unknown_session(msg_id, params.get("sessionId"))
            return
        super()._handle_prompt(msg_id, params)


def main() -> None:
    ForkSessionNotActiveAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-fork-session-not-active").run()


if __name__ == "__main__":
    main()
