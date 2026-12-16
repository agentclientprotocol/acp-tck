#!/usr/bin/env python3
"""Non-conforming (ADVISORY-only) fixture: a `session/update` notification carries
`_meta: {"traceparent": "not-a-trace-id"}`, which is not W3C Trace Context format
(`extensibility.mdx:37-41` reserves the key for it). Trips only ACP-META-002.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

_TRACE_META: dict[str, Any] = {"traceparent": "not-a-trace-id"}


class EmitsBadTraceparentAgent(ConformingAgent):
    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id in self._sessions:
            self._notify(
                "session/update",
                {
                    "sessionId": session_id,
                    "update": {
                        "sessionUpdate": "agent_message_chunk",
                        "content": {"type": "text", "text": "traced"},
                    },
                    "_meta": dict(_TRACE_META),
                },
            )
        super()._handle_prompt(msg_id, params)


def main() -> None:
    EmitsBadTraceparentAgent(agent_name="tck-fixture-emits-bad-traceparent").run()


if __name__ == "__main__":
    main()
