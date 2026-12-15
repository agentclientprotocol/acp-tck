"""Unit tests for the v1 ACP-CURSOR-001/002/004 and ACP-FORK-005 judging over a synthetic transcript."""

from __future__ import annotations

import json
from typing import Any

from tck.common.harness import Direction, TranscriptEntry
from tck.v1.conformance.test_cursors import (
    CursorsConnection,
    _replayed_cursor_ids,
    anchor_problems,
    compared_loads,
    end_cursor_findings,
    end_cursors,
    last_entity,
    missing_fork_end_cursor,
    unreported_anchor_problems,
)

_SESSION = "s1"


def _update(update: dict[str, Any]) -> tuple[Direction, dict[str, Any]]:
    return Direction.RECEIVED, {"method": "session/update", "params": {"sessionId": _SESSION, "update": update}}


def _cursor(cursor_id: str, anchor: dict[str, Any] | None = None, **fields: Any) -> tuple[Direction, dict[str, Any]]:
    update: dict[str, Any] = {"sessionUpdate": "cursor_update", "cursorId": cursor_id, **fields}
    if anchor is not None:
        update["anchor"] = anchor
    return _update(update)


def _load(request_id: int) -> tuple[Direction, dict[str, Any]]:
    return Direction.SENT, {"id": request_id, "method": "session/load", "params": {"sessionId": _SESSION}}


def _reply(request_id: int, *, ok: bool = True) -> tuple[Direction, dict[str, Any]]:
    body = {"result": {}} if ok else {"error": {"code": -32603, "message": "load failed"}}
    return Direction.RECEIVED, {"id": request_id, **body}


_TOOL = _update({"sessionUpdate": "tool_call", "toolCallId": "t1", "title": "Read"})
_TOOL_ANCHOR = {"type": "tool_call", "toolCallId": "t1", "position": "after"}
_COMPACTION = _update({"sessionUpdate": "compaction_update", "compactionId": "k1", "status": "completed"})
_COMPACTION_ANCHOR = {"type": "compaction", "compactionId": "k1", "position": "before"}
_SESSION_MESSAGE = _update({"sessionUpdate": "session_message", "messageId": "sm1"})
_SESSION_MESSAGE_ANCHOR = {"type": "session_message", "messageId": "sm1", "position": "_tck_custom"}


def _connection(*lines: tuple[Direction, dict[str, Any]]) -> CursorsConnection:
    transcript = [
        TranscriptEntry.build(direction, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)
        for direction, message in lines
    ]
    starts = [index for index, (direction, message) in enumerate(lines) if message.get("method") == "session/load"]
    ends = [*starts[1:], len(transcript)]
    return CursorsConnection(transcript, _SESSION, tuple(zip(starts, ends)), None)


def test_tool_call_compaction_and_session_message_anchors_are_conforming():
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _COMPACTION,
        _cursor("c2", _COMPACTION_ANCHOR),
        _SESSION_MESSAGE,
        _cursor("c3", _SESSION_MESSAGE_ANCHOR),
        _cursor("c1", capabilities=None),  # a later update may omit the anchor
        _cursor("c2", {**_COMPACTION_ANCHOR, "_meta": {"x": 1}}),  # or repeat it, `_meta` aside
    )
    assert anchor_problems(connection) == []
    assert unreported_anchor_problems(connection) == []


def test_anchor_to_an_unreported_entity_of_each_kind_is_a_problem():
    connection = _connection(
        _cursor("c1", _TOOL_ANCHOR),
        _cursor("c2", _COMPACTION_ANCHOR),
        _cursor("c3", _SESSION_MESSAGE_ANCHOR),
    )
    problems = unreported_anchor_problems(connection)
    assert [problem.split(" is anchored to ")[1].split(",")[0] for problem in problems] == [
        "tool_call 't1'",
        "compaction 'k1'",
        "session_message 'sm1'",
    ]


def test_missing_first_anchor_and_a_moved_anchor_are_problems():
    connection = _connection(
        _TOOL,
        _cursor("c1", capabilities={}),
        _cursor("c2", _TOOL_ANCHOR),
        _cursor("c2", {**_TOOL_ANCHOR, "position": "before"}),
    )
    problems = anchor_problems(connection)
    assert len(problems) == 2
    assert problems[0].startswith("first update for cursor 'c1' has no `anchor`")
    assert problems[1].startswith("cursor 'c2' moved from")


def test_replayed_cursor_needs_its_anchor_inside_the_load():
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _load(5),
        _TOOL,
        _cursor("c1", capabilities={}),
        _reply(5),
    )
    assert anchor_problems(connection) == ["first update for cursor 'c1' has no `anchor` (got None)"]


def test_cursor_cleared_after_the_load_without_its_anchor_is_not_judged():
    """A cursor the load left out (no longer accepted) gets its `capabilities` cleared after the
    response, without an anchor: not a first update."""
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _load(5),
        _reply(5),
        _cursor("c1", capabilities=None),
        _cursor("c9", capabilities={}),  # never anchored anywhere: still a first update
    )
    assert anchor_problems(connection) == ["first update for cursor 'c9' has no `anchor` (got None)"]


def test_entities_are_forgotten_at_a_successful_load_only():
    replayed_late = _connection(
        _COMPACTION,
        _load(5),
        _cursor("c2", _COMPACTION_ANCHOR),  # before the replay re-reported the compaction
        _COMPACTION,
        _reply(5),
    )
    assert len(unreported_anchor_problems(replayed_late)) == 1
    failed_load = _connection(_COMPACTION, _load(5), _reply(5, ok=False), _cursor("c2", _COMPACTION_ANCHOR))
    assert unreported_anchor_problems(failed_load) == []


def test_two_loads_are_compared_only_when_both_succeeded():
    both = _connection(_load(5), _reply(5), _load(6), _reply(6))
    assert compared_loads(both) == ((0, 2), (2, 4))
    second_failed = _connection(_load(5), _reply(5), _load(6), _reply(6, ok=False))
    assert compared_loads(second_failed) is None
    unanswered = _connection(_load(5), _reply(5), _load(6))
    assert compared_loads(unanswered) is None


def test_replayed_cursors_are_keyed_by_type_position_and_ordinal():
    connection = _connection(
        _load(5),
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _COMPACTION,
        _cursor("c2", _COMPACTION_ANCHOR),
        _SESSION_MESSAGE,
        _cursor("c3", _SESSION_MESSAGE_ANCHOR),
        _reply(5),
    )
    assert _replayed_cursor_ids(connection, connection.loads[0]) == {
        ("tool_call", "after", 0): ("c1",),
        ("compaction", "before", 0): ("c2",),
        ("session_message", "_tck_custom", 0): ("c3",),
    }


# --- ACP-FORK-005: the end cursor of each turn and replay ---

_MESSAGE = _update({"sessionUpdate": "agent_message_chunk", "messageId": "m1", "content": {"type": "text", "text": "x"}})
_MESSAGE_AFTER = {"type": "agent_message", "messageId": "m1", "position": "after"}


def _prompt(request_id: int) -> tuple[Direction, dict[str, Any]]:
    return Direction.SENT, {"id": request_id, "method": "session/prompt", "params": {"sessionId": _SESSION}}


def test_end_cursor_before_the_prompt_response_conforms():
    connection = _connection(_prompt(1), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}), _reply(1))
    assert end_cursor_findings(connection) == (1, [])


def test_end_cursor_after_the_response_or_without_fork_or_before_the_entity_is_a_finding():
    late = _connection(_prompt(1), _MESSAGE, _reply(1), _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}))
    judged, problems = end_cursor_findings(late)
    assert judged == 1 and len(problems) == 1 and "prompt turn 1" in problems[0] and "agent_message 'm1'" in problems[0]
    no_fork = _connection(_prompt(1), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"rewind": {}}), _reply(1))
    assert end_cursor_findings(no_fork)[0] == 1 and len(end_cursor_findings(no_fork)[1]) == 1
    cleared = _connection(
        _prompt(1),
        _MESSAGE,
        _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}),
        _cursor("c1", capabilities=None),
        _reply(1),
    )
    assert len(end_cursor_findings(cleared)[1]) == 1
    before = _connection(
        _prompt(1),
        _MESSAGE,
        _cursor("c1", {**_MESSAGE_AFTER, "position": "before"}, capabilities={"fork": {}}),
        _reply(1),
    )
    assert len(end_cursor_findings(before)[1]) == 1


def test_the_last_entity_is_the_one_reported_last_by_first_report():
    """A later update of an entity already reported does not make it the last one; a tool call
    reported after the message is."""
    update = _update({"sessionUpdate": "tool_call_update", "toolCallId": "t1"})
    connection = _connection(_prompt(1), _TOOL, _MESSAGE, update, _reply(1))
    assert last_entity(connection.transcript, _SESSION, (0, 4)) == ("agent_message", "m1")
    after_tool = _connection(_prompt(1), _MESSAGE, _TOOL, _cursor("c1", _TOOL_ANCHOR, capabilities={"fork": {}}), _reply(1))
    assert last_entity(after_tool.transcript, _SESSION, (0, 4)) == ("tool_call", "t1")
    assert end_cursor_findings(after_tool) == (1, [])
    anchored_to_the_message = _connection(
        _prompt(1), _MESSAGE, _TOOL, _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}), _reply(1)
    )
    assert len(end_cursor_findings(anchored_to_the_message)[1]) == 1


def test_a_window_whose_last_entity_has_no_id_or_no_entity_is_not_judged():
    anonymous = _update({"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}})
    for lines in (
        (_prompt(1), anonymous, _reply(1)),
        (_prompt(1), _MESSAGE, anonymous, _reply(1)),
        (_prompt(1), _reply(1)),
    ):
        assert end_cursor_findings(_connection(*lines)) == (0, [])
    assert end_cursors(_connection(_prompt(1), anonymous, _reply(1)).transcript, _SESSION, (0, 2)) is None


def test_a_prompt_that_got_an_error_is_not_judged():
    connection = _connection(_prompt(1), _MESSAGE, _reply(1, ok=False))
    assert end_cursor_findings(connection) == (0, [])


def test_replay_end_needs_the_cursor_inside_the_load_and_a_failed_load_is_not_judged():
    replayed = _connection(_load(5), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}), _reply(5))
    assert end_cursor_findings(replayed) == (1, [])
    missing = _connection(_load(5), _MESSAGE, _reply(5), _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}))
    judged, problems = end_cursor_findings(missing)
    assert judged == 1 and "session/load replay 1" in problems[0]
    earlier_cursor_only = _connection(
        _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}), _load(5), _MESSAGE, _reply(5)
    )
    assert len(end_cursor_findings(earlier_cursor_only)[1]) == 1  # the replay must announce it again
    failed = _connection(_load(5), _MESSAGE, _reply(5, ok=False))
    assert end_cursor_findings(failed) == (0, [])


def test_a_turn_with_no_fork_cursor_after_an_entity_announced_at_all_is_a_finding():
    """ACP-FORK-005's outright finding: no cursor, or none that forks `after`, whether or not the turn
    reported an entity ID."""
    anonymous = _update({"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}})
    for lines in (
        (_prompt(1), _MESSAGE, _reply(1)),
        (_prompt(1), anonymous, _reply(1)),
        (_prompt(1), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"rewind": {}}), _reply(1)),
        (_prompt(1), _MESSAGE, _cursor("c1", {**_MESSAGE_AFTER, "position": "before"}, capabilities={"fork": {}}), _reply(1)),
    ):
        assert missing_fork_end_cursor(_connection(*lines)) is not None, lines
    assert "no cursor_update at all" in missing_fork_end_cursor(_connection(_prompt(1), _MESSAGE, _reply(1)))


def test_no_finding_when_a_fork_cursor_was_announced_or_no_turn_ended_with_a_result():
    announced = _connection(_prompt(1), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"fork": {}}), _reply(1))
    assert missing_fork_end_cursor(announced) is None
    errored = _connection(_prompt(1), _MESSAGE, _reply(1, ok=False))
    assert missing_fork_end_cursor(errored) is None
    assert missing_fork_end_cursor(_connection(_load(5), _MESSAGE, _reply(5))) is None  # a replay is not a turn
