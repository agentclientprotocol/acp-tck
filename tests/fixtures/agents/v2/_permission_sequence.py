"""Shared base for fixtures that ask permission twice in one turn, one request after the other,
each for its own tool call with per-request option ids (ACP-PERM-002's `stale_option` probe).

The second request goes out only after the first is answered and settled, so the first tool call
is granted or denied on its own and the second request's option ids differ from the first's. A
`cancelled` outcome ends the turn without the second request.
"""

from __future__ import annotations

from typing import Any

from _base import AsksPermissionAgent


class AsksPermissionSequenceAgent(AsksPermissionAgent):
    """Conforming: honors only an `allow_*` option offered in the request being answered."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(permission_tool_call=True, per_request_option_ids=True, **kwargs)
        self._asked_in_turn = 0

    def _mid_turn_action(self, session_id: Any) -> bool:
        self._asked_in_turn = 1
        return super()._mid_turn_action(session_id)

    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        if self._asked_in_turn == 1 and outcome != "cancelled":
            self._asked_in_turn = 2
            self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})
            self._settle_permission_tool_call(session_id, outcome)
            super()._mid_turn_action(session_id)  # the second request, for a new tool call
            return
        super()._after_permission(session_id, outcome)
