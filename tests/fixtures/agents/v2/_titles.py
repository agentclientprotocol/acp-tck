"""Shared base for the title fixtures that judge a rename during a turn (ACP-TITLE-006/007).

`TitleTurnAgent` holds the one prompt `test_session_titles.py` renames during (`_TURN_PROMPT`) as a
hanging turn: after its `running` update the turn waits, so the TCK's `session/set_title`, sent at
the turn's first active state, always lands mid-turn. Once the rename is answered the turn ends
(`_end_held_turn`); a subclass changes what happens then. `session/cancel` and `session/close` still
resolve the held turn as cancelled. Every other prompt is answered at once.
"""

from __future__ import annotations

from typing import Any

from _base import ConformingAgent

_TURN_PROMPT = "Count from 1 to 50, one number per line, with no other text."


class TitleTurnAgent(ConformingAgent):
    @staticmethod
    def _is_hang_prompt(prompt: list[Any]) -> bool:
        return any(
            isinstance(block, dict) and block.get("type") == "text" and block.get("text") == _TURN_PROMPT
            for block in prompt
        )

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._rename(msg_id, params)
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._end_held_turn(session_id)

    def _rename(self, msg_id: Any, params: dict[str, Any]) -> None:
        """Hook: answer the `session/set_title` request."""
        super()._handle_set_title(msg_id, params)

    def _end_held_turn(self, session_id: Any) -> None:
        """Hook: the rename was answered while the held turn was waiting."""
        self._finish_turn(session_id)
