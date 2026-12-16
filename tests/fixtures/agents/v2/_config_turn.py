"""Shared base for the fixtures that judge `session/set_config_option` sent during a turn
(ACP-CONFIG-216).

`ConfigTurnAgent` holds the one prompt `test_session_config.py` changes an option during
(`_TURN_PROMPT`) as a hanging turn: after its `running` update the turn waits, so the TCK's request,
sent at the turn's first active state, always lands mid-turn. Once the request is answered the turn
ends. `session/cancel` and `session/close` still resolve the held turn as cancelled. Every other prompt
is answered at once. A subclass changes how the request is answered (`_set_option`).
"""

from __future__ import annotations

from typing import Any

from _base import ConformingAgent

_TURN_PROMPT = "Count from 1 to 50, one number per line, with no other text."


def config_options() -> list[dict[str, Any]]:
    """One select and one boolean option; the TCK sets the first."""
    return [
        {
            "configId": "verbosity",
            "name": "Verbosity",
            "type": "select",
            "currentValue": "normal",
            "options": [
                {"value": "quiet", "name": "Quiet"},
                {"value": "normal", "name": "Normal"},
                {"value": "verbose", "name": "Verbose"},
            ],
        },
        {"configId": "debug_mode", "name": "Debug mode", "type": "boolean", "currentValue": False},
    ]


class ConfigTurnAgent(ConformingAgent):
    @staticmethod
    def _is_hang_prompt(prompt: list[Any]) -> bool:
        return any(
            isinstance(block, dict) and block.get("type") == "text" and block.get("text") == _TURN_PROMPT
            for block in prompt
        )

    def _handle_set_config_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._set_option(msg_id, params)
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id)

    def _set_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        """Hook: answer the `session/set_config_option` request (a held turn is still in flight
        when `params["sessionId"]` is in `_hanging_sessions`)."""
        super()._handle_set_config_option(msg_id, params)
