#!/usr/bin/env python3
"""Fixture: every ordinary turn ends with an idle carrying `stopReason: "error"` and its `error`
object (prompt-lifecycle.mdx:1249-1268). The positive control for `ACP-STATE-211`, which PASSes
within its `-k` scope.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ErrorIdleWithErrorAgent(ConformingAgent):
    def _stop_reason(self) -> str:
        return "error"

    def _send_idle_update(self, session_id: Any, stop_reason: str | None) -> None:
        if stop_reason != "error":
            super()._send_idle_update(session_id, stop_reason)
            return
        self._send_update(
            session_id,
            {
                "sessionUpdate": "state_update",
                "state": "idle",
                "stopReason": "error",
                "error": {"code": -32603, "message": "Internal error"},
            },
        )


def main() -> None:
    ErrorIdleWithErrorAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
