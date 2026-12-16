"""Unit tests for the v2 ACP-REWIND-001..004 judging, ACP-CURSOR-003's rewind-only probe and the
rewind target choice over a synthetic transcript."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tck.common.harness import Direction, TranscriptEntry
from tck.v2.conformance._cursor_entities import reported_entity, removed_entities
from tck.v2.conformance._helpers import Reply, Rewind, announced_cursors
from tck.v2.conformance._rewind_connection import RewindExchange, rewind_target
from tck.v2.conformance.test_cursors import rewind_only_fork_finding
from tck.v2.conformance.test_rewind import (
    _require,
    probe_findings,
    readvertised_rewind,
    rejection_finding,
    removed_entity_updates,
    rewound_finding,
)

_SESSION = "s1"


def _entry(direction: Direction, message: dict[str, Any]) -> TranscriptEntry:
    return TranscriptEntry.build(direction, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)


def _update(update: dict[str, Any]) -> TranscriptEntry:
    return _entry(Direction.RECEIVED, {"method": "session/update", "params": {"sessionId": _SESSION, "update": update}})


def _message(message_id: str) -> TranscriptEntry:
    return _update(
        {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}, "messageId": message_id}
    )


def _cursor(cursor_id: str, message_id: str, position: str, **capabilities: Any) -> TranscriptEntry:
    return _update(
        {
            "sessionUpdate": "cursor_update",
            "cursorId": cursor_id,
            "capabilities": capabilities,
            "anchor": {"type": "agent_message", "messageId": message_id, "position": position},
        }
    )


def _rewound(cursor_id: str) -> TranscriptEntry:
    return _update({"sessionUpdate": "session_rewound", "cursorId": cursor_id})


def _reply(request_id: int, *, error: int | None = None) -> TranscriptEntry:
    body = {"result": {}} if error is None else {"error": {"code": error, "message": "no"}}
    return _entry(Direction.RECEIVED, {"id": request_id, **body})


def _request(request_id: int, method: str = "session/rewind") -> TranscriptEntry:
    return _entry(Direction.SENT, {"id": request_id, "method": method, "params": {"sessionId": _SESSION}})


# Two turns: m1 (cursors c1 before, c2 after), m2 (c3 before, c4 after).
_TURNS = [
    _message("m1"),
    _cursor("c1", "m1", "before", rewind={}),
    _cursor("c2", "m1", "after", fork={}, rewind={}),
    _message("m2"),
    _cursor("c3", "m2", "before", rewind={}),
    _cursor("c4", "m2", "after", fork={}, rewind={}),
]


def _rewind(transcript: list[TranscriptEntry], *lines: TranscriptEntry, error: int | None = None) -> Rewind:
    """A rewind exchange appended to `transcript`: the request, `lines` (updates), then the response."""
    request_index = len(transcript)
    transcript.append(_request(1))
    transcript.extend(lines)
    response_index = len(transcript)
    transcript.append(_reply(1, error=error))
    updates = [
        (index, entry.parsed["params"]["update"])
        for index, entry in enumerate(transcript[request_index:], request_index)
        if entry.parsed.get("method") == "session/update"
    ]
    return Rewind(Reply(transcript[response_index]), request_index, response_index, updates)


def _connection(
    transcript: list[TranscriptEntry],
    *,
    rewind: Rewind | None = None,
    unissued: Rewind | None = None,
    lacking: tuple = (),
    removed: tuple = (("agent_message", "m2"),),
    target_id: str = "c3",
    **fields: Any,
) -> RewindExchange:
    cursors = {c.cursor_id: c for c in announced_cursors(transcript, _SESSION)}
    return RewindExchange(
        transcript,
        _SESSION,
        tuple(c for c in cursors.values() if c.can_rewind),
        fields.get("fork_probe"),
        cursors[target_id],
        removed,
        rewind,
        fields.get("repeat"),
        unissued,
        lacking,
        fields.get("unanswered"),
    )


def test_target_is_the_latest_cursor_that_removes_something():
    transcript = list(_TURNS)
    target, removed = rewind_target(transcript, _SESSION, end=len(transcript))
    # c4 sits after the last entity, so it removes nothing; c3 is the latest one that does.
    assert (target.cursor_id, removed) == ("c3", (("agent_message", "m2"),))


def test_target_falls_back_to_the_latest_cursor_and_to_none():
    transcript = [_message("m1"), _cursor("c1", "m1", "after", rewind={})]
    target, removed = rewind_target(transcript, _SESSION, end=len(transcript))
    assert (target.cursor_id, removed) == ("c1", ())
    assert rewind_target([_message("m1"), _cursor("c1", "m1", "after", fork={})], _SESSION, end=2) is None
    unplaced = [_cursor("c1", "unreported", "after", rewind={})]
    target, removed = rewind_target(unplaced, _SESSION, end=1)
    assert (target.cursor_id, removed) == ("c1", None)


def test_removed_entities_by_position_and_unplaceable_anchors():
    cursors = {c.cursor_id: c for c in announced_cursors(_TURNS, _SESSION)}
    removed = lambda cursor_id: removed_entities(_TURNS, _SESSION, cursors[cursor_id], end=len(_TURNS))  # noqa: E731
    assert removed("c1") == [("agent_message", "m1"), ("agent_message", "m2")]
    assert removed("c2") == [("agent_message", "m2")]
    assert removed("c4") == []
    odd = announced_cursors([_cursor("c", "m1", "_tck_sideways", rewind={})], _SESSION)[0]
    assert removed_entities(_TURNS, _SESSION, odd, end=len(_TURNS)) is None
    assert reported_entity({"sessionUpdate": "tool_call_update", "toolCallId": "t"}) == ("tool_call", "t")
    assert reported_entity({"sessionUpdate": "tool_call_content_chunk", "toolCallId": "t"}) == ("tool_call", "t")
    assert reported_entity({"sessionUpdate": "user_message", "messageId": "u"}) == ("user_message", "u")
    assert reported_entity({"sessionUpdate": "agent_message_chunk"}) is None
    assert reported_entity({"sessionUpdate": "cursor_update", "cursorId": "c"}) is None


def test_rejection_finding_accepts_only_invalid_params():
    transcript: list[TranscriptEntry] = []
    assert rejection_finding("x", _rewind(transcript, error=-32602)) is None
    assert "succeeded instead of failing" in rejection_finding("x", _rewind(transcript))
    assert "-32601 although the agent announced" in rejection_finding("x", _rewind(transcript, error=-32601))
    assert "-32603" in rejection_finding("x", _rewind(transcript, error=-32603))


def test_session_rewound_must_name_the_cursor_and_precede_the_response():
    transcript = list(_TURNS)
    ok = _connection(transcript, rewind=_rewind(transcript, _rewound("c3")))
    assert rewound_finding(ok) is None
    transcript = list(_TURNS)
    assert "no `session_rewound`" in rewound_finding(_connection(transcript, rewind=_rewind(transcript)))
    transcript = list(_TURNS)
    other = _connection(transcript, rewind=_rewind(transcript, _rewound("c9")))
    assert "named ['c9'] instead of the rewound cursor 'c3'" in rewound_finding(other)
    transcript = list(_TURNS)
    rewind = _rewind(transcript)
    transcript.append(_rewound("c3"))  # after the response
    trailing = [(len(transcript) - 1, transcript[-1].parsed["params"]["update"])]
    late = Rewind(rewind.reply, rewind.request_index, rewind.response_index, trailing)
    assert "only after the `session/rewind` response" in rewound_finding(_connection(transcript, rewind=late))


def test_updates_for_removed_entities_after_session_rewound_are_findings():
    transcript = list(_TURNS)
    clean = _rewind(transcript, _rewound("c3"), _message("m3"))
    assert removed_entity_updates(_connection(transcript, rewind=clean)) == []
    transcript = list(_TURNS)
    dirty = _rewind(transcript, _message("m2"), _rewound("c3"), _message("m1"), _message("m2"))
    findings = removed_entity_updates(_connection(transcript, rewind=dirty, removed=(("agent_message", "m2"),)))
    # The `m2` before `session_rewound` is the entity still present; only the one after counts, and
    # `m1` is not removed.
    assert [(entity_type, entity_id) for _, entity_type, entity_id in findings] == [("agent_message", "m2")]
    transcript = list(_TURNS)
    unplaced = _rewind(transcript, _rewound("c3"), _message("m2"))
    assert removed_entity_updates(_connection(transcript, rewind=unplaced, removed=None)) == []


def test_probe_findings_judge_the_fabricated_id_and_cursors_that_still_lack_rewind():
    transcript = [*_TURNS, _cursor("f1", "m1", "after", fork={}), _cursor("f2", "m2", "after", fork={})]
    cursors = {c.cursor_id: c for c in announced_cursors(transcript, _SESSION)}
    unissued = _rewind(transcript, error=-32602)
    good = _rewind(transcript, error=-32602)
    accepted = _rewind(transcript)
    connection = _connection(transcript, unissued=unissued, lacking=((cursors["f1"], good), (cursors["f2"], accepted)))
    findings = probe_findings(connection)
    assert len(findings) == 1 and "'f2'" in findings[0] and "does not advertise `rewind`" in findings[0]
    # A later `cursor_update` that gave `f2` the capability takes it out of the judgement.
    transcript.append(_cursor("f2", "m2", "after", fork={}, rewind={}))
    assert probe_findings(_connection(transcript, unissued=unissued, lacking=((cursors["f2"], accepted),))) == []
    bad_unissued = _connection(transcript, unissued=_rewind(transcript))
    assert "did not issue" in probe_findings(bad_unissued)[0]


def test_require_fails_for_the_unanswered_step_and_skips_the_rest():
    connection = _connection(list(_TURNS), unanswered="repeat")
    with pytest.raises(pytest.fail.Exception, match="ACP-REWIND-003: the repeated session/rewind got no response"):
        _require(connection, None, "repeat", "ACP-REWIND-003", "the repeated session/rewind")
    with pytest.raises(pytest.skip.Exception, match="was not sent"):
        _require(connection, None, "unissued", "ACP-REWIND-001", "session/rewind with an unissued `cursorId`")
    assert _require(connection, "outcome", "repeat", "ACP-REWIND-003", "x") == "outcome"


def test_rewind_only_fork_probe_must_get_invalid_params():
    transcript = list(_TURNS)
    cursors = {c.cursor_id: c for c in announced_cursors(transcript, _SESSION)}

    def probe(error: int | None) -> RewindExchange:
        reply = Reply(_reply(2, error=error))
        return _connection(transcript, fork_probe=(cursors["c3"], reply))

    assert rewind_only_fork_finding(probe(-32602)) is None
    assert "succeeded (the agent forked anyway)" in rewind_only_fork_finding(probe(None))
    assert "code -32603" in rewind_only_fork_finding(probe(-32603))
    assert rewind_only_fork_finding(_connection(transcript)) is None  # not sent: nothing to judge
    assert "got no response" in rewind_only_fork_finding(_connection(transcript, unanswered="fork"))


def test_a_target_cursor_that_gets_rewind_again_marks_the_repeat_as_not_judged():
    """REWIND-003 SKIPs when a `cursor_update` re-advertised `rewind` on the target after the first rewind."""
    transcript = list(_TURNS)
    first = _rewind(transcript, _rewound("c3"))
    readvertise = _cursor("c3", "m2", "after", rewind={})
    transcript.append(readvertise)
    repeat = _rewind(transcript, error=-32602)
    assert readvertised_rewind(_connection(transcript, rewind=first, repeat=repeat), first, repeat)
    # Another cursor, a capabilities object without `rewind`, or an update before the first rewind: no.
    for other in (_cursor("c1", "m1", "after", rewind={}), _cursor("c3", "m2", "after", fork={})):
        transcript = list(_TURNS)
        first = _rewind(transcript, _rewound("c3"))
        transcript.append(other)
        repeat = _rewind(transcript, error=-32602)
        assert not readvertised_rewind(_connection(transcript, rewind=first, repeat=repeat), first, repeat)
    transcript = list(_TURNS)
    transcript.append(_cursor("c3", "m2", "after", rewind={}))
    first = _rewind(transcript, _rewound("c3"))
    repeat = _rewind(transcript, error=-32602)
    assert not readvertised_rewind(_connection(transcript, rewind=first, repeat=repeat), first, repeat)
