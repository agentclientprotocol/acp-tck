#!/usr/bin/env python3
"""Non-conforming fixture, for `--cancel-prompt __hang__`: a `session/cancel` that lands on a
hanging turn sends nothing yet. The next `session/prompt` for that session runs its whole turn,
ending `end_turn`, and only then does the cancelled idle follow. The Agent MUST send the cancelled
idle before starting new foreground work (prompt-lifecycle.mdx:1487; cancellation.mdx:53-54):
FAILs exactly `ACP-CANCEL-215` within its `-k` scope; `ACP-CANCEL-216` PASSes (the prompt is
accepted). Without a prompt after the cancel, the cancelled idle never comes, so the scope
leaves out the other cancel rows.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class CancelIdleAfterNextTurnAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._deferred_cancels: set[Any] = set()

    def _handle_cancel(self, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._deferred_cancels.add(session_id)

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        super()._handle_prompt(msg_id, params)
        if session_id in self._deferred_cancels:
            self._deferred_cancels.discard(session_id)
            self._send_idle_update(session_id, "cancelled")


def main() -> None:
    CancelIdleAfterNextTurnAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
