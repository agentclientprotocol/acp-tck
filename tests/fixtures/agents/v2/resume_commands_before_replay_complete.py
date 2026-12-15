#!/usr/bin/env python3
"""Non-conforming fixture: sends an `available_commands_update` before `replay_complete` on a
`session/resume` with `replayFrom: start` of a session with retained history, instead of holding it
until after (session-setup.mdx:383 names it among the updates the agent holds). Such an update is a
replayed historical one (a SHOULD NOT, session-setup.mdx:235) or a current one, so a client cannot
tell it from history. An empty replay is correct, so `ACP-RESUME-218` is unaffected. Violates
`ACP-RESUME-220` only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ResumeCommandsBeforeReplayCompleteAgent(ConformingAgent):
    def _send_replay_complete(self, session_id: Any) -> None:
        if self._history.get(session_id):
            self._notify(
                "session/update",
                {
                    "sessionId": session_id,
                    "update": {
                        "sessionUpdate": "available_commands_update",
                        "availableCommands": [{"type": "command", "name": "help", "description": "Show help"}],
                    },
                },
            )
        super()._send_replay_complete(session_id)


def main() -> None:
    ResumeCommandsBeforeReplayCompleteAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
