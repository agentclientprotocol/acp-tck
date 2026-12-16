#!/usr/bin/env python3
"""Non-conforming fixture: on a `session/resume` with `replayFrom: start` of a session with no
retained history (an empty replay), sends a live `notice` before `replay_complete`, so the marker
is not the first `session/update` for the session (session-setup.mdx:379). A resume of a session
with history is correct. Violates `ACP-RESUME-218` only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class EmptyReplayUpdateBeforeMarkerAgent(ConformingAgent):
    def _send_replay_complete(self, session_id: Any) -> None:
        if not self._history.get(session_id):
            self._notify(
                "session/update",
                {
                    "sessionId": session_id,
                    "update": {"sessionUpdate": "notice", "severity": "info", "title": "Nothing to replay"},
                },
            )
        super()._send_replay_complete(session_id)


def main() -> None:
    EmptyReplayUpdateBeforeMarkerAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
