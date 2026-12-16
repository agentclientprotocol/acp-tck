#!/usr/bin/env python3
"""Conforming fixture for `ACP-SESSION-210`: reports a new session as `running` before the
`session/new` response, then sends the session's `idle` `state_update` about 2 s after the
response, longer than the TCK's quiet period but well inside a 4 s timeout
(session-setup.mdx:105 sets no deadline).

`ACP-SESSION-210` PASSes when the run's timeout exceeds that delay.
"""

import sys
import threading
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

LATE_UPDATE_DELAY = 2.0


class NewSessionRunningThenLateUpdateAgent(ConformingAgent):
    def _before_new_response(self, session_id: str) -> None:
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})

    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        before = self._session_count
        super()._handle_new_session(msg_id, params)
        if self._session_count != before:
            session_id = f"sess-{self._session_count:04d}"
            update = {"sessionUpdate": "state_update", "state": "idle"}
            timer = threading.Timer(LATE_UPDATE_DELAY, self._send_update, args=(session_id, update))
            timer.daemon = True
            timer.start()


def main() -> None:
    NewSessionRunningThenLateUpdateAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
