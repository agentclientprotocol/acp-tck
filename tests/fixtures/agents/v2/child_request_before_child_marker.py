#!/usr/bin/env python3
"""Non-conforming fixture: `replays_subagent_history.py`, except a replayed child's
`session/request_permission` is sent before the child's own `replay_complete` instead of after it
(session-setup.mdx:416; subagents.mdx:492). The request is not answered by the TCK and nothing
waits for it. Violates `ACP-RESUME-222` (ADVISORY) only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from replays_subagent_history import ReplaysSubagentHistoryAgent  # noqa: E402


class ChildRequestBeforeChildMarkerAgent(ReplaysSubagentHistoryAgent):
    def _send_child_replay_complete(self, child_id: str) -> None:
        self._write(
            {
                "jsonrpc": "2.0",
                "id": f"perm-{child_id}",
                "method": "session/request_permission",
                "params": {
                    "sessionId": child_id,
                    "title": "Allow this action?",
                    "options": [{"optionId": "allow", "name": "Allow", "kind": "allow_once"}],
                },
            }
        )
        super()._send_child_replay_complete(child_id)


def main() -> None:
    ChildRequestBeforeChildMarkerAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
