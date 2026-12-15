#!/usr/bin/env python3
"""Non-conforming fixture: `replays_subagent_history.py`, except a live `notice` for the replayed
child is sent before the child's own `replay_complete` instead of after it (session-setup.mdx:416;
subagents.mdx:468). Violates `ACP-RESUME-223` only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from replays_subagent_history import ReplaysSubagentHistoryAgent  # noqa: E402


class ChildNoticeBeforeChildMarkerAgent(ReplaysSubagentHistoryAgent):
    def _send_child_replay_complete(self, child_id: str) -> None:
        self._notify(
            "session/update",
            {
                "sessionId": child_id,
                "update": {"sessionUpdate": "notice", "severity": "info", "title": "Child resumed"},
            },
        )
        super()._send_child_replay_complete(child_id)


def main() -> None:
    ChildNoticeBeforeChildMarkerAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
