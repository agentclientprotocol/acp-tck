#!/usr/bin/env python3
"""Non-conforming fixture: sends a `session_rewound` update on every prompt turn although the client
never advertised `clientCapabilities.session.rewind`. Violates ACP-CLIENTCAP-010 only (the agent
announces no cursor, so every ACP-REWIND row SKIPs).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _emits_update import EmitsUpdateAgent  # noqa: E402


class EmitsSessionRewoundAgent(EmitsUpdateAgent):
    _update = {"sessionUpdate": "session_rewound", "cursorId": "cur-1"}


def main() -> None:
    EmitsSessionRewoundAgent(agent_name="tck-fixture-emits-session-rewound-unadvertised").run()


if __name__ == "__main__":
    main()
