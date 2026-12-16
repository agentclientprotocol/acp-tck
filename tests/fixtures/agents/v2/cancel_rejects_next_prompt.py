#!/usr/bin/env python3
"""Non-conforming fixture, for `--cancel-prompt __hang__`: after a `session/cancel` that ends a
hanging turn, the next `session/prompt` for that session is answered `-32800`, as if the cancel
still covered it. A prompt received after `session/cancel` is not cancelled by it, and the Agent
MUST NOT reject it because cancellation is in progress (prompt-lifecycle.mdx:1471,1487): FAILs
exactly `ACP-CANCEL-216` within its `-k` scope. `ACP-CANCEL-215` SKIPs (the prompt was not
accepted).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class CancelRejectsNextPromptAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._cancelling: set[Any] = set()  # sessions whose hang a cancel ended

    def _handle_cancel(self, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._hanging_sessions:
            self._cancelling.add(params.get("sessionId"))
        super()._handle_cancel(params)

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id in self._cancelling:
            self._cancelling.discard(session_id)
            self._error(msg_id, -32800, "Request cancelled: cancellation in progress")
            return
        super()._handle_prompt(msg_id, params)


def main() -> None:
    CancelRejectsNextPromptAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
