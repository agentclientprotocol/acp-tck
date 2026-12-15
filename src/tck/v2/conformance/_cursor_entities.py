"""The entities a `session/update` reports and a cursor anchors to
(`docs/protocol/v2/draft/prompt-lifecycle.mdx:990-1004`), shared by the cursor rows (`test_cursors.py`)
and the rewind rows (`test_rewind.py`, `_rewind_connection.py`)."""

from __future__ import annotations

from typing import Any

from tck.common.harness import TranscriptEntry

from ._helpers import AnnouncedCursor, session_updates

ANCHOR_ID_FIELD = {
    "user_message": "messageId",
    "agent_message": "messageId",
    "agent_thought": "messageId",
    "session_message": "messageId",
    "tool_call": "toolCallId",
    "compaction": "compactionId",
}
"""The defined anchor `type`s and the ID field naming the entity (`prompt-lifecycle.mdx:992-999`)."""

ENTITY_OF_UPDATE = {
    "user_message": ("user_message", "messageId"),
    "user_message_chunk": ("user_message", "messageId"),
    "agent_message": ("agent_message", "messageId"),
    "agent_message_chunk": ("agent_message", "messageId"),
    "agent_thought": ("agent_thought", "messageId"),
    "agent_thought_chunk": ("agent_thought", "messageId"),
    "session_message": ("session_message", "messageId"),
    "session_message_chunk": ("session_message", "messageId"),
    "tool_call_update": ("tool_call", "toolCallId"),
    "tool_call_content_chunk": ("tool_call", "toolCallId"),
    "compaction_update": ("compaction", "compactionId"),
    "compaction_summary_chunk": ("compaction", "compactionId"),
}
"""The `session/update` kinds that report an entity an anchor can name, as `(anchor type, ID field)`."""


def anchored_entity(anchor: Any) -> tuple[str, Any] | None:
    """`(type, entity ID)` of an anchor of a defined `type`, else `None`."""
    if not isinstance(anchor, dict):
        return None
    field = ANCHOR_ID_FIELD.get(anchor.get("type"))
    return (anchor["type"], anchor.get(field)) if field else None


def reported_entity(update: dict[str, Any]) -> tuple[str, str] | None:
    """`(type, ID)` of the entity `update` reports, `None` when it reports none or carries no
    string ID."""
    kind = ENTITY_OF_UPDATE.get(update.get("sessionUpdate"))
    if kind is None:
        return None
    entity_id = update.get(kind[1])
    return (kind[0], entity_id) if isinstance(entity_id, str) else None


def removed_entities(
    transcript: list[TranscriptEntry], session_id: str, cursor: AnnouncedCursor, *, end: int
) -> list[tuple[str, str]] | None:
    """The entities a rewind at `cursor` removes: those `session_id` reported in `transcript[:end]`
    after the cursor's position, ordered by first report (a later update of an entity does not move
    it). A `before` anchor removes the anchored entity too (`prompt-lifecycle.mdx:1003-1004`: the
    history before the cursor does not include it). `None` when the position cannot be placed: an
    anchor that is not of a defined `type`, a `position` the TCK does not know, or an entity the
    session did not report."""
    anchored = anchored_entity(cursor.anchor)
    position = cursor.anchor.get("position") if cursor.anchor is not None else None
    if anchored is None or position not in ("before", "after"):
        return None
    order: list[tuple[str, str]] = []
    for _index, update in session_updates(transcript, session_id, end=end):
        entity = reported_entity(update)
        if entity is not None and entity not in order:
            order.append(entity)
    if anchored not in order:
        return None
    start = order.index(anchored)
    return order[start:] if position == "before" else order[start + 1 :]
