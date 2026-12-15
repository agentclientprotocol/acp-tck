"""Shared base for the fixtures that send one agent-authored content block of their own
(`ACP-ENUM-201`, `ACP-CONTENT-201/202`).

`ContentBlockAgent` sends each of `content_blocks` as an `agent_message_chunk` right after the turn's
`running` update, before the closing `ok` chunk. Everything else is `ConformingAgent`'s.
"""

from __future__ import annotations

from typing import Any

from _base import ConformingAgent


class ContentBlockAgent(ConformingAgent):
    def __init__(self, *, content_blocks: list[dict[str, Any]], **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._content_blocks = content_blocks

    def _mid_turn_action(self, session_id: Any) -> bool:
        for block in self._content_blocks:
            self._message_count += 1
            self._send_update(
                session_id,
                {
                    "sessionUpdate": "agent_message_chunk",
                    "messageId": f"msg-{self._message_count:04d}",
                    "content": block,
                },
            )
        return False  # fire-and-forget: finish the turn immediately, in the same call
