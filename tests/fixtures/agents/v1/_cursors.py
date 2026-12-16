"""Shared mixin for fixtures that announce session cursors (ACP-CURSOR-001..004, ACP-FORK-*).

Only to a client that advertised `clientCapabilities.session.cursors`, so ACP-CLIENTCAP-009's
`clientCapabilities: {}` connection stays clean. Each prompt turn then reports its agent message
with a `messageId` and announces a cursor `after` it that accepts `session/fork`: the last
`session/update` of the turn, so a replay also ends with it. Both go into the session's history,
so `session/load` replays each cursor right after its message with the same `cursorId`.
`session/fork` (advertise `sessionCapabilities.fork` to use it) rejects with `-32602` a `cursorId`
the session did not issue or one that does not accept forks; a valid one forks the history up to
and including the anchored message, a missing or `null` one the whole history. The fork is a
session of its own (it can be prompted at once, and its turns never reach the source) and
inherits no cursors. Initial `configOptions` on `session/fork` are handled like on `session/new`
(`_base.py`).

A client that also advertised `session.rewind` gets `capabilities.rewind` on that cursor and a
second one, anchored `before` the agent message, that accepts `session/rewind` only. Without it
`session/rewind` is `-32601`. A rewind to a cursor sends `session_rewound` naming it, then
responds: the history is cut at the cursor's position, and the cursor and every cursor anchored
to a removed entity stop being accepted (a retry gets `-32602`, like any cursor that was not
issued or does not accept rewinds). A rewind that leaves a message with no `after` cursor
(the one it was named for) records a fresh one, unannounced, so a later `session/load` replay
still ends with a cursor `after` the last message (`session-fork.mdx:115`).

A defect fixture overrides one of the hooks `_new_cursor_id`, `_anchor_for`, `_cursor_update`,
`_cursor_capabilities`, `_cursor_rejected` or `_rewind_rejected`.
"""

from __future__ import annotations

from typing import Any


class CursorsMixin:
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._message_count = 0
        self._cursors_issued: dict[Any, int] = {}
        self._cursor_state: dict[Any, dict[str, dict[str, Any]]] = {}
        """Per session: each issued `cursorId` with `entity` (the history index of its anchored
        message), `cut` (the history length at its position) and `capabilities` (as announced)."""

    def _cursors_advertised(self) -> bool:
        session_caps = self._client_capabilities.get("session")
        return isinstance(session_caps, dict) and session_caps.get("cursors") is not None

    def _rewind_advertised(self) -> bool:
        session_caps = self._client_capabilities.get("session")
        return isinstance(session_caps, dict) and session_caps.get("rewind") is not None

    def _method_advertised(self, method: str) -> bool:
        if method == "session/fork":
            return (self._capabilities.get("sessionCapabilities") or {}).get("fork") is not None
        if method == "session/rewind":
            return self._rewind_advertised()  # no agent capability: the client's decides
        return super()._method_advertised(method)

    def _new_cursor_id(self, session_id: Any) -> str:
        """A new id every time, also after a rewind forgot cursors: an invalidated id is never reused."""
        self._cursors_issued[session_id] = self._cursors_issued.get(session_id, 0) + 1
        return f"cur-{session_id}-{self._cursors_issued[session_id]}"

    def _anchor_for(self, message_id: str) -> dict[str, Any]:
        return {"type": "agent_message", "messageId": message_id, "position": "after"}

    def _cursor_capabilities(self, anchor: dict[str, Any]) -> dict[str, Any]:
        """What accepts the cursor at `anchor`: a `before` cursor only rewinds, an `after` one
        forks and, for a rewind client, rewinds."""
        if anchor.get("position") == "before":
            return {"rewind": {}}
        return {"fork": {}, "rewind": {}} if self._rewind_advertised() else {"fork": {}}

    def _cursor_update(self, cursor_id: str, anchor: dict[str, Any]) -> dict[str, Any]:
        return {
            "sessionUpdate": "cursor_update",
            "cursorId": cursor_id,
            "capabilities": self._cursor_capabilities(anchor),
            "anchor": anchor,
        }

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

    def _send_update(self, session_id: str, text: str) -> None:
        session = self._sessions.get(session_id)
        if session is None or not self._cursors_advertised():
            super()._send_update(session_id, text)
            return
        self._message_count += 1
        message_id = f"msg-{self._message_count:04d}"
        message = {
            "sessionUpdate": "agent_message_chunk",
            "content": {"type": "text", "text": text},
            "messageId": message_id,
        }
        message_index = len(session["history"])
        self._record_and_notify(session_id, message)
        if self._rewind_advertised():
            self._announce_cursor(session_id, message_id, message_index, position="before")
        self._announce_cursor(session_id, message_id, message_index, position="after")

    def _announce_cursor(
        self, session_id: str, message_id: str, message_index: int, *, position: str, notify: bool = True
    ) -> None:
        anchor = self._anchor_for(message_id)
        if position == "before":
            anchor = dict(anchor, position="before")
        cursor_id = self._new_cursor_id(session_id)
        update = self._cursor_update(cursor_id, anchor)
        self._cursor_state.setdefault(session_id, {})[cursor_id] = {
            "entity": message_index,
            "cut": message_index + (1 if position == "after" else 0),
            "capabilities": update.get("capabilities") or {},
        }
        self._record_and_notify(session_id, update, notify=notify)

    def _record_and_notify(self, session_id: str, update: dict[str, Any], *, notify: bool = True) -> None:
        params = {"sessionId": session_id, "update": update}
        self._sessions[session_id]["history"].append(params)
        self._persist(session_id)
        if notify:
            self._notify("session/update", params)

    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "session/fork":
            self._handle_fork(msg_id, params)
        elif method == "session/rewind":
            self._handle_rewind(msg_id, params)
        else:
            super()._handle_request(method, msg_id, params)

    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        source_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        source = self._sessions.get(source_id)
        if source is None:
            self._unknown_session(msg_id, source_id)
            return
        if not isinstance(params.get("cwd"), str):
            self._error(msg_id, -32602, "Invalid params: missing 'cwd'")
            return
        if cursor_id is not None and self._cursor_rejected(source_id, cursor_id):
            self._error(msg_id, -32602, f"Invalid params: unknown cursorId {cursor_id!r}")
            return
        if self._refuses_initial_config(msg_id, params):
            return
        cursor = self._cursor_state.get(source_id, {}).get(cursor_id) if isinstance(cursor_id, str) else None
        history = [
            entry
            for entry in (source["history"] if cursor is None else source["history"][: cursor["cut"]])
            if entry["update"].get("sessionUpdate") != "cursor_update"
        ]
        self._session_count += 1
        new_id = f"sess-{self._session_count:04d}"
        self._sessions[new_id] = {"cwd": params["cwd"], "history": [dict(e, sessionId=new_id) for e in history]}
        self._persist(new_id)
        self._apply_initial_config(params)
        result: dict[str, Any] = {"sessionId": new_id}
        if self._modes is not None:
            result["modes"] = self._modes
        visible_config = self._visible_config_options()
        if visible_config is not None:
            result["configOptions"] = visible_config
        self._reply(msg_id, result)

    def _handle_rewind(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id, cursor_id = params.get("sessionId"), params.get("cursorId")
        session = self._sessions.get(session_id)
        if session is None:
            self._unknown_session(msg_id, session_id)
            return
        if self._rewind_rejected(session_id, cursor_id):
            self._error(msg_id, -32602, f"Invalid params: unknown cursorId {cursor_id!r}")
            return
        self._rewind_history(session_id, session, cursor_id)
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_rewound", "cursorId": cursor_id}},
        )
        self._reply(msg_id, {})

    def _rewind_history(self, session_id: str, session: dict[str, Any], cursor_id: str) -> None:
        """Cut the history at the cursor's position and forget the cursor and every cursor
        anchored to an entity after it. The updates of the cursors that stay are kept, even
        those announced after the position (the `before` cursor of the last kept message)."""
        cursors = self._cursor_state[session_id]
        cut = cursors[cursor_id]["cut"]
        survivors = {
            other: state for other, state in cursors.items() if other != cursor_id and state["entity"] < cut
        }
        session["history"] = [
            entry
            for index, entry in enumerate(session["history"])
            if index < cut
            or (
                entry["update"].get("sessionUpdate") == "cursor_update"
                and entry["update"].get("cursorId") in survivors
            )
        ]
        self._cursor_state[session_id] = survivors
        self._restore_end_cursor(session_id, session)
        self._persist(session_id)

    def _restore_end_cursor(self, session_id: str, session: dict[str, Any]) -> None:
        """Keep a cursor `after` the last message of a rewound history: the rewind invalidates the
        one named, and a replay must still end with one (`session-fork.mdx:115`). Recorded for the
        replay only; nothing is sent now."""
        history = session["history"]
        last = next(
            (
                index
                for index in range(len(history) - 1, -1, -1)
                if history[index]["update"].get("sessionUpdate") != "cursor_update"
            ),
            None,
        )
        if last is None:
            return
        update = history[last]["update"]
        message_id = update.get("messageId")
        if update.get("sessionUpdate") != "agent_message_chunk" or not isinstance(message_id, str):
            return
        if any(
            entry["update"].get("sessionUpdate") == "cursor_update"
            and entry["update"].get("anchor") == self._anchor_for(message_id)
            for entry in history
        ):
            return
        self._announce_cursor(session_id, message_id, last, position="after", notify=False)
