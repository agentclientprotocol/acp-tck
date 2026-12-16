"""Unit tests for the v2 ACP-CURSOR-001/002/004 and ACP-FORK-005 judging over a synthetic transcript."""

from __future__ import annotations

import json
from typing import Any

from tck.common.harness import Direction, TranscriptEntry
from tck.v2.conformance.test_cursors import (
    CursorsConnection,
    _replayed_cursors,
    anchor_problems,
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


def _resume(request_id: int) -> tuple[Direction, dict[str, Any]]:
    params = {"sessionId": _SESSION, "replayFrom": {"type": "start"}}
    return Direction.SENT, {"id": request_id, "method": "session/resume", "params": params}


def _reply(request_id: int, *, ok: bool = True) -> tuple[Direction, dict[str, Any]]:
    body = {"result": {}} if ok else {"error": {"code": -32603, "message": "resume failed"}}
    return Direction.RECEIVED, {"id": request_id, **body}


_REPLAY_COMPLETE = _update({"sessionUpdate": "replay_complete"})
_IDLE = _update({"sessionUpdate": "state_update", "state": "idle", "stopReason": "end_turn"})
_TOOL = _update({"sessionUpdate": "tool_call_update", "toolCallId": "t1", "title": "Read"})
_TOOL_ANCHOR = {"type": "tool_call", "toolCallId": "t1", "position": "after"}
_COMPACTION = _update({"sessionUpdate": "compaction_update", "compactionId": "k1", "status": "completed"})
_COMPACTION_ANCHOR = {"type": "compaction", "compactionId": "k1", "position": "before"}
_SESSION_MESSAGE = _update({"sessionUpdate": "session_message", "messageId": "sm1"})
_SESSION_MESSAGE_ANCHOR = {"type": "session_message", "messageId": "sm1", "position": "_tck_custom"}


def _connection(*lines: tuple[Direction, dict[str, Any]]) -> CursorsConnection:
    """A connection over `lines`; each resume counts as succeeded when its reply is a result."""
    transcript = [
        TranscriptEntry.build(direction, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)
        for direction, message in lines
    ]
    starts = [index for index, (_d, message) in enumerate(lines) if message.get("method") == "session/resume"]
    ends = [*starts[1:], len(transcript)]
    resumes = []
    for start, end in zip(starts, ends):
        request_id = lines[start][1]["id"]
        ok = any(message.get("id") == request_id and "result" in message for _d, message in lines[start + 1 : end])
        resumes.append((start, end, ok))
    turn_ends = tuple(index for index, (_d, message) in enumerate(lines) if message == _IDLE[1])
    return CursorsConnection(transcript, _SESSION, tuple(resumes), None, turn_ends)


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


def test_replayed_cursor_needs_its_anchor_inside_the_replay():
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _resume(5),
        _TOOL,
        _cursor("c1", capabilities={}),
        _REPLAY_COMPLETE,
        _reply(5),
    )
    assert anchor_problems(connection) == ["first update for cursor 'c1' has no `anchor` (got None)"]


def test_cursor_cleared_after_replay_complete_without_its_anchor_is_not_judged():
    """A cursor the replay left out (no longer accepted) gets its `capabilities` cleared after
    `replay_complete` (current-state synchronization) or after the response, without an anchor:
    not a first update."""
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _cursor("c2", _TOOL_ANCHOR),
        _resume(5),
        _REPLAY_COMPLETE,
        _cursor("c1", capabilities=None),
        _reply(5),
        _cursor("c2", capabilities=None),
        _cursor("c9", capabilities={}),  # never anchored anywhere: still a first update
    )
    assert anchor_problems(connection) == ["first update for cursor 'c9' has no `anchor` (got None)"]


def test_without_replay_complete_the_replay_ends_at_the_response():
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _cursor("c2", _TOOL_ANCHOR),
        _resume(5),
        _cursor("c1", capabilities=None),
        _reply(5),
        _cursor("c2", capabilities=None),
    )
    assert anchor_problems(connection) == ["first update for cursor 'c1' has no `anchor` (got None)"]


def test_entities_are_forgotten_at_a_successful_resume_only():
    replayed_late = _connection(
        _COMPACTION,
        _resume(5),
        _cursor("c2", _COMPACTION_ANCHOR),  # before the replay re-reported the compaction
        _COMPACTION,
        _REPLAY_COMPLETE,
        _reply(5),
    )
    assert len(unreported_anchor_problems(replayed_late)) == 1
    failed = _connection(_COMPACTION, _resume(5), _reply(5, ok=False), _cursor("c2", _COMPACTION_ANCHOR))
    assert unreported_anchor_problems(failed) == []


def test_replayed_cursors_are_keyed_by_the_whole_anchor():
    connection = _connection(
        _resume(5),
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _COMPACTION,
        _cursor("c2", _COMPACTION_ANCHOR),
        _SESSION_MESSAGE,
        _cursor("c3", {**_SESSION_MESSAGE_ANCHOR, "_meta": {"x": 1}}),
        _REPLAY_COMPLETE,
        _reply(5),
    )
    replayed = _replayed_cursors(connection, connection.resumes[0][:2])
    assert sorted(replayed.values()) == [("c1",), ("c2",), ("c3",)]
    assert repr(sorted(_SESSION_MESSAGE_ANCHOR.items())) in replayed


def test_a_malformed_update_inside_a_replay_is_ignored():
    """A `session/update` without object `params` inside a resume's replay is skipped, as the
    walker skips it elsewhere, rather than crashing the judging."""
    connection = _connection(
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _resume(5),
        (Direction.RECEIVED, {"method": "session/update"}),
        (Direction.RECEIVED, {"method": "session/update", "params": ["not", "an", "object"]}),
        _TOOL,
        _cursor("c1", _TOOL_ANCHOR),
        _REPLAY_COMPLETE,
        _reply(5),
    )
    assert anchor_problems(connection) == []
    assert unreported_anchor_problems(connection) == []


# --- ACP-FORK-005: the end cursor of each turn and replay ---

_MESSAGE = _update({"sessionUpdate": "agent_message_chunk", "messageId": "m1", "content": {"type": "text", "text": "x"}})
_MESSAGE_AFTER = {"type": "agent_message", "messageId": "m1", "position": "after"}
_FORK = {"fork": {}}


def test_end_cursor_before_the_idle_conforms():
    connection = _connection(_MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _IDLE)
    assert end_cursor_findings(connection) == (1, [])
    assert missing_fork_end_cursor(connection) is None


def test_end_cursor_after_the_idle_or_without_fork_or_before_the_entity_is_a_finding():
    late = _connection(_MESSAGE, _IDLE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK))
    judged, problems = end_cursor_findings(late)
    assert judged == 1 and len(problems) == 1 and "prompt turn 1" in problems[0] and "agent_message 'm1'" in problems[0]
    assert missing_fork_end_cursor(late) is None  # a fork cursor `after` an entity was announced, just late
    no_fork = _connection(_MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"rewind": {}}), _IDLE)
    assert end_cursor_findings(no_fork)[0] == 1 and len(end_cursor_findings(no_fork)[1]) == 1
    cleared = _connection(
        _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _cursor("c1", capabilities=None), _IDLE
    )
    assert len(end_cursor_findings(cleared)[1]) == 1
    before = _connection(_MESSAGE, _cursor("c1", {**_MESSAGE_AFTER, "position": "before"}, capabilities=_FORK), _IDLE)
    assert len(end_cursor_findings(before)[1]) == 1


def test_the_last_entity_is_the_one_reported_last_by_first_report():
    """A later update of an entity already reported does not make it the last one; a tool call
    reported after the message is."""
    update = _update({"sessionUpdate": "tool_call_update", "toolCallId": "t1"})
    connection = _connection(_TOOL, _MESSAGE, update, _IDLE)
    assert last_entity(connection.transcript, _SESSION, (0, 3)) == ("agent_message", "m1")
    after_tool = _connection(_MESSAGE, _TOOL, _cursor("c1", _TOOL_ANCHOR, capabilities=_FORK), _IDLE)
    assert last_entity(after_tool.transcript, _SESSION, (0, 3)) == ("tool_call", "t1")
    assert end_cursor_findings(after_tool) == (1, [])
    anchored_to_the_message = _connection(
        _MESSAGE, _TOOL, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _IDLE
    )
    assert len(end_cursor_findings(anchored_to_the_message)[1]) == 1


def test_a_window_whose_last_entity_has_no_id_or_no_entity_is_not_judged():
    anonymous = _update({"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}})
    for lines in ((anonymous, _IDLE), (_MESSAGE, anonymous, _IDLE), (_IDLE,)):
        assert end_cursor_findings(_connection(*lines)) == (0, [])
    assert end_cursors(_connection(anonymous, _IDLE).transcript, _SESSION, (0, 1)) is None


def test_replay_end_needs_the_cursor_inside_the_replay_and_a_failed_resume_is_not_judged():
    replayed = _connection(_resume(5), _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _REPLAY_COMPLETE, _reply(5))
    assert end_cursor_findings(replayed) == (1, [])
    missing = _connection(_resume(5), _MESSAGE, _REPLAY_COMPLETE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _reply(5))
    judged, problems = end_cursor_findings(missing)
    assert judged == 1 and "session/resume replay 1" in problems[0]
    earlier_cursor_only = _connection(
        _MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities=_FORK), _resume(5), _MESSAGE, _REPLAY_COMPLETE, _reply(5)
    )
    assert len(end_cursor_findings(earlier_cursor_only)[1]) == 1  # the replay must announce it again
    failed = _connection(_resume(5), _MESSAGE, _reply(5, ok=False))
    assert end_cursor_findings(failed) == (0, [])


def test_a_turn_with_no_fork_cursor_after_an_entity_announced_at_all_is_a_finding():
    """The outright finding: no cursor, or none that forks `after`, whether or not the turn reported
    an entity ID."""
    anonymous = _update({"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}})
    for lines in (
        (_MESSAGE, _IDLE),
        (anonymous, _IDLE),
        (_MESSAGE, _cursor("c1", _MESSAGE_AFTER, capabilities={"rewind": {}}), _IDLE),
        (_MESSAGE, _cursor("c1", {**_MESSAGE_AFTER, "position": "before"}, capabilities=_FORK), _IDLE),
    ):
        assert missing_fork_end_cursor(_connection(*lines)) is not None, lines
    assert "no cursor_update at all" in missing_fork_end_cursor(_connection(_MESSAGE, _IDLE))


def test_no_outright_finding_without_an_ended_turn():
    assert missing_fork_end_cursor(_connection(_MESSAGE)) is None
    assert missing_fork_end_cursor(_connection(_resume(5), _MESSAGE, _reply(5))) is None  # a replay is not a turn
