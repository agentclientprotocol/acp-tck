#!/usr/bin/env python3
"""Positive control: a `session/update` notification carries well-formed W3C trace context
(`traceparent`, `tracestate`, `baggage`) in its `_meta`, so ACP-META-002 PASSes rather than SKIPs.
A `traceparent` nested inside a custom key is not a root key, so it is not judged.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class EmitsW3cMetaAgent(ConformingAgent):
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
                    "_meta": {
                        "traceparent": "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01",
                        "tracestate": "congo=t61rcWkgMzE",
                        "baggage": "userId=alice",
                        "com.example/tck": {"traceparent": "custom, not judged"},
                    },
                },
            )
        super()._handle_prompt(msg_id, params)


def main() -> None:
    EmitsW3cMetaAgent(agent_name="tck-fixture-emits-w3c-meta").run()


if __name__ == "__main__":
    main()
