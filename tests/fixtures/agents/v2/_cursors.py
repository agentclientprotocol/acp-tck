"""Shared mixin for fixtures that announce session cursors (ACP-CURSOR-001..004, ACP-FORK-*).

v2 has no client capability for cursors, so every connection sees them. Each prompt turn announces
a cursor `before` the turn's `user_message` that accepts `session/fork`, and, when foreground work
ends, an end cursor `after` the last message the history holds, sent before the `idle`
`state_update` and accepting forks (session-fork.mdx:122). The cursors go into the session's
history right after their entity, so a full `session/resume` replay delivers them with the same
`cursorId`s and ends with the end cursor: one is added to a history that lacks it (a fork's, a
restored session's) before it is replayed, once, so a later replay has the same id.

`session/fork` (advertise `session.fork` to use it; the base rejects an unissued `cursorId`, or one
that does not accept forks, with `-32602`) forks the history up to the cursor's position, a missing
or `null` one the whole history (a fork inherits no cursors). The fork is a session of its own: it
can be prompted at once and its turns never reach the source.

A client that advertised `session.rewind` gets `capabilities.rewind` on every cursor and, before
each agent message, one more cursor that accepts `session/rewind` only. Without the capability
`session/rewind` is `-32601`. A rewind to a cursor (a running `__hang__` turn is cancelled first)
cuts the history at the cursor's position, sends `session_rewound` naming the cursor and then
responds: the cursor and every cursor anchored to a removed entity stop being accepted (a retry
gets `-32602`, like any cursor that was not issued or does not accept rewinds).

A fixture that announces no cursor sets `_announce_cursors = False`. A defect fixture overrides one
of the hooks `_new_cursor_id`, `_anchor_for`, `_replay_history`, `_cursor_rejected` or
`_rewind_rejected`.
"""

from __future__ import annotations

from typing import Any

_ANCHOR_TYPE = {
    "user_message": "user_message",
    "user_message_chunk": "user_message",
    "agent_message": "agent_message",
    "agent_message_chunk": "agent_message",
    "agent_thought": "agent_thought",
    "agent_thought_chunk": "agent_thought",
}
"""The history entries a cursor can be anchored to, and the anchor `type` of each."""


class CursorsMixin:
    _announce_cursors = True
    """Whether the agent announces cursors at all."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._cursor_state: dict[Any, dict[str, dict[str, Any]]] = {}
        """Per session: each issued `cursorId` with `cut` (how many history entries, cursors aside,
        lie before its position), `entity` (the index among them of the first entry of the entity
        it is anchored to) and `capabilities` (as announced)."""
        self._cursor_count: dict[Any, int] = {}  # per session: cursors ever issued, for fresh ids
        self._rewind_anchored: dict[Any, set[str]] = {}  # per session: agent messages with a rewind cursor

    @staticmethod
    def _is_cursor(update: dict[str, Any]) -> bool:
        return update.get("sessionUpdate") == "cursor_update"

    def _rewind_advertised(self) -> bool:
        session_caps = self._client_capabilities.get("session")
        return isinstance(session_caps, dict) and session_caps.get("rewind") is not None

    def _new_cursor_id(self, session_id: Any) -> str:
        return f"cur-{session_id}-{self._cursor_count.get(session_id, 0) + 1}"

    def _anchor_for(self, message_id: str) -> dict[str, Any]:
        return {"type": "user_message", "messageId": message_id, "position": "before"}

    def _accepts(self, session_id: Any, cursor_id: Any, method: str) -> bool:
        cursor = self._cursor_state.get(session_id, {}).get(cursor_id) if isinstance(cursor_id, str) else None
        return cursor is not None and cursor["capabilities"].get(method) is not None

    def _cursor_rejected(self, session_id: Any, cursor_id: Any) -> bool:
        """Whether `session/fork` must reject `cursor_id`: not issued for the session, or not
        accepting forks."""
        return not self._accepts(session_id, cursor_id, "fork")

    def _rewind_rejected(self, session_id: Any, cursor_id: Any) -> bool:
        """Whether `session/rewind` must reject `cursor_id`: not issued for the session (or
        invalidated by a rewind), or not accepting rewinds."""
        return not self._accepts(session_id, cursor_id, "rewind")

    def _fork_capabilities(self) -> dict[str, Any]:
        """What a cursor that forks accepts: forks and, for a rewind client, rewinds."""
        return {"fork": {}, "rewind": {}} if self._rewind_advertised() else {"fork": {}}

    def _entries(self, session_id: Any) -> list[dict[str, Any]]:
        """The session's history without its cursor updates."""
        return [entry for entry in self._history.get(session_id, []) if not self._is_cursor(entry)]

    def _announce(
        self,
        session_id: Any,
        anchor: dict[str, Any],
        capabilities: dict[str, Any],
        *,
        cut: int,
        entity: int,
        notify: bool = True,
    ) -> None:
        """Issue a cursor at `anchor` and record its `cursor_update` in the history, right after the
        entity it names; send it too unless `notify` is off (a replay delivers it)."""
        cursor_id = self._new_cursor_id(session_id)
        self._cursor_count[session_id] = self._cursor_count.get(session_id, 0) + 1
        update = {"sessionUpdate": "cursor_update", "cursorId": cursor_id, "capabilities": capabilities, "anchor": anchor}
        self._cursor_state.setdefault(session_id, {})[cursor_id] = {
            "cut": cut,
            "entity": entity,
            "capabilities": capabilities,
        }
        self._history.setdefault(session_id, []).append(update)
        if notify:
            self._notify("session/update", {"sessionId": session_id, "update": update})

    def _send_user_message_update(self, session_id: Any, message_id: str, prompt: Any) -> None:
        super()._send_user_message_update(session_id, message_id, prompt)
        if not self._announce_cursors:
            return
        index = len(self._entries(session_id)) - 1  # the message just recorded; the cursor is before it
        self._announce(session_id, self._anchor_for(message_id), self._fork_capabilities(), cut=index, entity=index)

    def _send_update(self, session_id: Any, update: dict[str, Any]) -> None:
        before = len(self._entries(session_id))
        super()._send_update(session_id, update)
        message_id = update.get("messageId")
        if (
            self._announce_cursors
            and self._rewind_advertised()
            and _ANCHOR_TYPE.get(update.get("sessionUpdate")) == "agent_message"
            and isinstance(message_id, str)
            and message_id not in self._rewind_anchored.setdefault(session_id, set())
        ):
            # A cursor only `session/rewind` accepts, before each agent message: the update just
            # recorded is its first (the primer of a chunked message comes with it).
            self._rewind_anchored[session_id].add(message_id)
            anchor = {"type": "agent_message", "messageId": message_id, "position": "before"}
            self._announce(session_id, anchor, {"rewind": {}}, cut=before, entity=before)

    def _end_anchor(self, session_id: Any) -> tuple[dict[str, Any], int, int] | None:
        """`(anchor, cut, entity)` of the end of the session: `after` the last message the history
        holds, or `None` when it holds none. Only history entries are named, so a replay reports the
        entity before the cursor anchored to it."""
        entries = self._entries(session_id)
        if not entries:
            return None
        message_id = entries[-1].get("messageId")
        entity = next(index for index, entry in enumerate(entries) if entry.get("messageId") == message_id)
        anchor = {"type": _ANCHOR_TYPE[entries[-1]["sessionUpdate"]], "messageId": message_id, "position": "after"}
        return anchor, len(entries), entity

    def _announce_end_cursor(self, session_id: Any, *, notify: bool = True) -> None:
        """The end-of-session cursor (session-fork.mdx:122): `after` the last entity, accepting
        forks. One per position: a history that already holds a cursor there keeps it."""
        end = self._end_anchor(session_id) if self._announce_cursors else None
        if end is None:
            return
        anchor, cut, entity = end
        if any(self._is_cursor(entry) and entry.get("anchor") == anchor for entry in self._history[session_id]):
            return
        self._announce(session_id, anchor, self._fork_capabilities(), cut=cut, entity=entity, notify=notify)

    def _send_idle_update(self, session_id: Any, stop_reason: str | None) -> None:
        self._announce_end_cursor(session_id)  # foreground work ends: the cursor comes before the idle
        super()._send_idle_update(session_id, stop_reason)

    def _replay_history(self, session_id: Any) -> None:
        self._announce_end_cursor(session_id, notify=False)  # the replay ends with it
        super()._replay_history(session_id)

    def _reprime(self, session_id: Any) -> None:
        """Forget the chunked messages the history no longer holds."""
        self._primed_message_ids[session_id] = {
            entry.get("messageId")
            for entry in self._history.get(session_id, [])
            if entry.get("sessionUpdate") in self._CHUNK_MESSAGE_KINDS
        }

    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "session/rewind" and self._rewind_advertised():  # no agent capability: the client's decides
            self._handle_rewind(msg_id, params)
        else:
            super()._handle_request(method, msg_id, params)

    def _handle_fork_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        source_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        before = self._session_count
        super()._handle_fork_session(msg_id, params)
        if self._session_count == before:
            return
        new_id = f"sess-{self._session_count:04d}"
        entries = self._entries(new_id)
        cursor = self._cursor_state.get(source_id, {}).get(cursor_id) if isinstance(cursor_id, str) else None
        self._history[new_id] = entries if cursor is None else entries[: cursor["cut"]]
        self._reprime(new_id)

    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        if self._rewind_rejected(session_id, cursor_id):
            self._error(msg_id, -32602, f"Invalid params: unknown cursorId {cursor_id!r}")
            return
        self._cancel_held_prompts(session_id)
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id, "cancelled")  # running work is cancelled before the rewind
        self._rewind_history(session_id, cursor_id)
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": cursor_id}},
        )
        self._reply(msg_id, {})

    def _rewind_history(self, session_id: Any, cursor_id: str) -> None:
        """Cut the history at the cursor's position and forget the cursor and every cursor anchored
        to an entity after it. The updates of the cursors that stay are kept."""
        cursors = self._cursor_state[session_id]
        cut = cursors[cursor_id]["cut"]
        survivors = {other: state for other, state in cursors.items() if other != cursor_id and state["entity"] < cut}
        kept: list[dict[str, Any]] = []
        position = 0
        for entry in self._history.get(session_id, []):
            if self._is_cursor(entry):
                if entry.get("cursorId") in survivors:
                    kept.append(entry)
                continue
            if position < cut:
                kept.append(entry)
            position += 1
        self._history[session_id] = kept
        self._cursor_state[session_id] = survivors
        self._reprime(session_id)
        self._save_session_state(session_id)
