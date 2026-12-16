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
        self._rename_landed(params.get("sessionId"))

    def _rename_landed(self, session_id: Any) -> None:
        """Hook: the rename was answered; ends the held turn."""
        pending = self._pending_prompt
        if pending is not None and pending["session_id"] == session_id:
            self._pending_prompt = None
            self._finish_turn(pending["id"], session_id)

    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        self._reply(prompt_id, {"stopReason": "end_turn"})


class PermissionTitleTurnAgent(TitleTurnAgent):
    """`TitleTurnAgent` that, once the rename is answered, asks for permission (allow and reject
    options) before ending the held turn: `end_turn` for a selected option, `cancelled` when the
    client answered the request `cancelled`. The request always follows the rename, so a client
    that cancels it because of its own rename ends the turn `cancelled`."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._permission_id: str | None = None
        self._permission_outcome: str | None = None

    def _handle(self, message: dict[str, Any]) -> None:
        if message.get("method") is None:
            pending = self._pending_prompt
            if message.get("id") == self._permission_id and pending is not None:
                self._permission_id = None
                result = message.get("result") or {}
                self._permission_outcome = (result.get("outcome") or {}).get("outcome")
                self._pending_prompt = None
                self._finish_turn(pending["id"], pending["session_id"])
            return
        super()._handle(message)

    def _rename_landed(self, session_id: Any) -> None:
        pending = self._pending_prompt
        if pending is None or pending["session_id"] != session_id:
            return
        self._permission_id = "perm-title-1"
        self._write(
            {
                "jsonrpc": "2.0",
                "id": self._permission_id,
                "method": "session/request_permission",
                "params": {
                    "sessionId": session_id,
                    "toolCall": {"toolCallId": "tool-1"},
                    "options": [
                        {"optionId": "allow-once", "name": "Allow", "kind": "allow_once"},
                        {"optionId": "reject-once", "name": "Reject", "kind": "reject_once"},
                    ],
                },
            }
        )

    def _finish_turn(self, prompt_id: Any, session_id: Any) -> None:
        stop_reason = "cancelled" if self._permission_outcome == "cancelled" else "end_turn"
        self._reply(prompt_id, {"stopReason": stop_reason})
