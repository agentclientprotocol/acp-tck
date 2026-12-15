#!/usr/bin/env python3
"""Conforming fixture: `replays_subagent_history.py`, and a replayed child's
`session/request_permission` is sent after the child's own `replay_complete`, as the agent holds
child requests until then (session-setup.mdx:416; subagents.mdx:492). The request is not answered
by the TCK and nothing waits for it. Must PASS everything `replays_subagent_history.py` does, and
`ACP-RESUME-222` non-vacuously.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from replays_subagent_history import ReplaysSubagentHistoryAgent  # noqa: E402


class ChildRequestAfterChildMarkerAgent(ReplaysSubagentHistoryAgent):
    def _send_child_replay_complete(self, child_id: str) -> None:
        super()._send_child_replay_complete(child_id)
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


def main() -> None:
    ChildRequestAfterChildMarkerAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
