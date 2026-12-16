#!/usr/bin/env python3
"""Conforming fixture, the positive control for `ACP-SESSION-210`: reports a new session as
`running` with a `state_update` before the `session/new` response, then sends the session's
`state_update` (`idle`, the work it started is done) after the response (session-setup.mdx:105).

`ACP-SESSION-210` PASSes (the conforming fixtures SKIP it).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class NewSessionRunningThenUpdateAgent(ConformingAgent):
    def _before_new_response(self, session_id: str) -> None:
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})

    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        before = self._session_count
        super()._handle_new_session(msg_id, params)
        if self._session_count != before:
            self._send_update(
                f"sess-{self._session_count:04d}",
                {"sessionUpdate": "state_update", "state": "idle"},
            )


def main() -> None:
    NewSessionRunningThenUpdateAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
