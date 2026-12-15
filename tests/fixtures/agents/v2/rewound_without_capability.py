#!/usr/bin/env python3
"""Non-conforming fixture: sends a `session_rewound` update on every prompt turn although the client
never advertised `capabilities.session.rewind` (initialization.mdx:272-277). It announces no cursor,
so every ACP-REWIND row SKIPs. Violates ACP-CLIENTCAP-010 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class RewoundWithoutCapabilityAgent(ConformingAgent):
    def _send_idle_update(self, session_id: Any, stop_reason: str | None) -> None:
        super()._send_idle_update(session_id, stop_reason)
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": "cur-1"}},
        )


def main() -> None:
    RewoundWithoutCapabilityAgent(
        capabilities={"session": {}}, agent_name="tck-fixture-rewound-without-capability"
    ).run()


if __name__ == "__main__":
    main()
