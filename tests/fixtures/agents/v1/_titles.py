"""Shared base for the defect fixtures that judge a rename during a turn (ACP-TITLE-006/007).

`TitleTurnAgent` withholds the response to the one prompt `test_session_titles.py` renames during
(`_TURN_PROMPT`, after its update) until `session/set_title` arrives for that session, so the rename
always lands mid-turn. Then `_finish_turn` answers the prompt; a subclass changes what happens.
`session/cancel` and `session/close` still resolve the held turn as cancelled. Every other prompt is
answered at once.
"""

from __future__ import annotations

from typing import Any

from _base import ConformingAgent

_TURN_PROMPT = "Count from 1 to 50, one number per line, with no other text."


class TitleTurnAgent(ConformingAgent):
    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        prompt = params.get("prompt") or []
        first_text = next(
            (b.get("text", "") for b in prompt if isinstance(b, dict) and b.get("type") == "text"), ""
        )
        if session_id in self._sessions and first_text == _TURN_PROMPT:
            self._record_prompt(session_id, prompt)
            self._send_update(session_id, first_text)
            self._pending_prompt = {"id": msg_id, "session_id": session_id}
            return
        super()._handle_prompt(msg_id, params)

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        super()._handle_set_title(msg_id, params)
        session_id = params.get("sessionId")
        pending = self._pending_prompt
        if pending is not None and pending["session_id"] == session_id:
            self._pending_prompt = None
            self._finish_turn(pending["id"], session_id)

    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        self._reply(prompt_id, {"stopReason": "end_turn"})
