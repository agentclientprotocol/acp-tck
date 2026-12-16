"""The entities a `session/update` reports and a cursor anchors to
(`docs/protocol/v1/draft/prompt-turn.mdx:636-645`), shared by the cursor rows (`test_cursors.py`) and
the rewind rows (`test_rewind.py`, `_rewind_connection.py`)."""

from __future__ import annotations

from typing import Any

from tck.common.harness import Direction, TranscriptEntry

from ._helpers import AnnouncedCursor, session_update_kind

ANCHOR_ID_FIELD = {
    "user_message": "messageId",
    "agent_message": "messageId",
    "agent_thought": "messageId",
    "session_message": "messageId",
    "tool_call": "toolCallId",
    "compaction": "compactionId",
}
"""The defined anchor `type`s and the ID field naming the entity
(`docs/protocol/v1/draft/prompt-turn.mdx:636-645`)."""

ENTITY_OF_UPDATE = {
    "user_message_chunk": ("user_message", "messageId"),
    "agent_message_chunk": ("agent_message", "messageId"),
    "agent_thought_chunk": ("agent_thought", "messageId"),
    "session_message": ("session_message", "messageId"),
    "session_message_chunk": ("session_message", "messageId"),
    "tool_call": ("tool_call", "toolCallId"),
    "tool_call_update": ("tool_call", "toolCallId"),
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
    it). A `before` anchor removes the anchored entity too
    (`docs/protocol/v1/draft/prompt-turn.mdx:643-645`). `None` when the position cannot be placed: an
    anchor that is not of a defined `type`, a `position` the TCK does not know, or an entity the
    session did not report."""
    anchored = anchored_entity(cursor.anchor)
    position = cursor.anchor.get("position") if cursor.anchor is not None else None
    if anchored is None or position not in ("before", "after"):
        return None
    order: list[tuple[str, str]] = []
    for entry in transcript[:end]:
        if entry.direction is not Direction.RECEIVED or session_update_kind(entry, session_id) is None:
            continue
        entity = reported_entity(entry.parsed["params"]["update"])
        if entity is not None and entity not in order:
            order.append(entity)
    if anchored not in order:
        return None
    start = order.index(anchored)
    return order[start:] if position == "before" else order[start + 1 :]
