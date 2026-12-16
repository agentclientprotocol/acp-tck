#!/usr/bin/env python3
"""Conforming fixture (apart from the ADVISORY `ACP-FORK-005` WARN, it announces no fork end cursor):
it titles sessions asynchronously from their first prompt, so a `session_info_update` addressed to a
fork, carrying the fork's prompt text, lands on the wire while the source is being resumed.
`ACP-FORK-006` scans only updates for the source session, so it still PASSes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ForkTitleUpdateLandsLateAgent(ConformingAgent):
    def _send_resume_session_info(self, session_id: Any) -> None:
        for other_id, history in self._history.items():
            if other_id == session_id:
                continue
            for update in history:
                if update.get("sessionUpdate") != "user_message":
                    continue
                text = "".join(block.get("text", "") for block in update["content"] if isinstance(block, dict))
                self._notify(
                    "session/update",
                    {"sessionId": other_id, "update": {"sessionUpdate": "session_info_update", "title": text}},
                )
        super()._send_resume_session_info(session_id)


def main() -> None:
    ForkTitleUpdateLandsLateAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-fork-title-update-lands-late"
    ).run()


if __name__ == "__main__":
    main()
