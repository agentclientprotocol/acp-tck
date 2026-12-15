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


class PermissionTitleTurnAgent(TitleTurnAgent):
    """`TitleTurnAgent` that, once the rename is answered, asks for permission (allow and reject
    options) before ending the held turn: `end_turn` for a selected option, `cancelled` when the
    client answered the request `cancelled`. The request always follows the rename, so a client
    that cancels it because of its own rename ends the turn `cancelled`."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._permission_ids: dict[str, Any] = {}  # request id -> sessionId

    def _end_held_turn(self, session_id: Any) -> None:
        request_id = f"perm-title-{len(self._permission_ids) + 1}"
        self._permission_ids[request_id] = session_id
        self._hanging_sessions[session_id] = True  # still held until the request is answered
        self._write(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": "session/request_permission",
                "params": {
                    "sessionId": session_id,
                    "title": "Allow this action?",
                    "options": [
                        {"optionId": "allow-once", "name": "Allow", "kind": "allow_once"},
                        {"optionId": "reject-once", "name": "Reject", "kind": "reject_once"},
                    ],
                },
            }
        )

    def _handle_response(self, message: dict[str, Any]) -> None:
        session_id = self._permission_ids.pop(message.get("id"), None)
        if session_id is None or self._hanging_sessions.pop(session_id, None) is None:
            return
        result = message.get("result") or {}
        outcome = result.get("outcome") if isinstance(result.get("outcome"), dict) else {}
        self._after_permission(session_id, outcome.get("outcome"))

    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        """Hook: the request was answered with `outcome`; ends the turn."""
        self._finish_turn(session_id, "cancelled" if outcome == "cancelled" else "end_turn")
