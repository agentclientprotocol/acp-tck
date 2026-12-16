#!/usr/bin/env python3
"""Non-conforming fixture: reports a new session as `running` with a `state_update` before the
`session/new` response, then never sends a `state_update` for it after the response
(session-setup.mdx:105). The session carries no `configOptions` or `availableCommands`.

FAILs exactly `ACP-SESSION-210`; `ACP-SESSION-207` (lists notified before the response) PASSes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class NewSessionRunningNoUpdateAfterAgent(ConformingAgent):
    def _before_new_response(self, session_id: str) -> None:
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})


def main() -> None:
    NewSessionRunningNoUpdateAfterAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
