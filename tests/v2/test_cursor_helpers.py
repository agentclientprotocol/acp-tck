"""Unit tests for the v2 cursor, fork and rewind helpers in `tck.v2.conformance._helpers`
(`rewind_connection`, `fork_session`, `fork_then_resume`, `announced_cursors`, `rewind_cursors`,
`rewind_session`, `replay_user_text`) and for the fixture behaviour they rely on
(`tests/fixtures/agents/v2/_cursors.py`: end cursors, fork at a cursor, rewind), driven against the
fixture agents."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from tck.common.harness import AgentLaunch, AgentProcess, Direction, TranscriptEntry
from tck.v2.conformance._helpers import (
    REWIND_CLIENT_CAPABILITIES,
    announced_cursors,
    connected_agent,
    fork_session,
    fork_then_resume,
    new_session,
    replay_user_text,
    request_during_turn,
    resume_session,
    rewind_connection,
    rewind_cursors,
    rewind_session,
    run_prompt,
    session_info_updates,
    session_updates,
)

_FIXTURES = Path(__file__).parent.parent / "fixtures" / "agents" / "v2"
_TIMEOUT = 5.0
_START = {"type": "start"}


def _launch(script: str | Path) -> AgentLaunch:
    path = script if isinstance(script, Path) else _FIXTURES / script
    return AgentLaunch(command=[sys.executable, str(path)], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT)


def _text(text: str) -> list[dict[str, Any]]:
    return [{"type": "text", "text": text}]


async def _turn(agent: AgentProcess, session_id: str, text: str):
    return await run_prompt(agent, session_id, _text(text), timeout=_TIMEOUT)


async def _replay(agent: AgentProcess, session_id: str, cwd: Path) -> list[tuple[int, TranscriptEntry]]:
    entry, updates = await resume_session(agent, session_id, cwd, replay_from=_START, timeout=_TIMEOUT)
    assert "result" in entry.parsed, entry.text
    return updates


def _kinds(updates: list[tuple[int, TranscriptEntry]]) -> list[str]:
    return [entry.parsed["params"]["update"]["sessionUpdate"] for _index, entry in updates]


def _run(script: str | Path, body, *, rewind: bool = True):
    async def go():
        launch = _launch(script)
        manager = rewind_connection(launch) if rewind else connected_agent(launch)
        async with manager as agent:
            return await body(agent)

    return asyncio.run(go())


def _received(message: dict[str, Any]) -> TranscriptEntry:
    return TranscriptEntry.build(Direction.RECEIVED, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)


def _update(session_id: str, update: dict[str, Any]) -> TranscriptEntry:
    return _received({"method": "session/update", "params": {"sessionId": session_id, "update": update}})


def _cursor_update(session_id: str, cursor_id: str | None, **fields: Any) -> TranscriptEntry:
    return _update(session_id, {"sessionUpdate": "cursor_update", "cursorId": cursor_id, **fields})


# --- rewind connection, announced cursors ---


def test_rewind_connection_advertises_session_rewind_on_a_fresh_copy():
    async def go():
        async with rewind_connection(_launch("conforming_full.py")) as agent:
            return json.loads(agent.transcript[0].text)["params"]["capabilities"]

    advertised = asyncio.run(go())
    assert advertised == {"session": {"rewind": {}}}
    advertised["session"]["rewind"] = None
    assert REWIND_CLIENT_CAPABILITIES["session"]["rewind"] == {}


def test_announced_cursors_apply_capability_patches_and_keep_the_first_anchor():
    anchor = {"type": "agent_message", "messageId": "m1", "position": "after"}
    transcript = [
        _cursor_update("s", "c1", capabilities={"fork": {}, "rewind": {}}, anchor=anchor),
        _cursor_update("s", "c2", capabilities={"fork": {}}, anchor=anchor),
        _cursor_update("other", "c3", capabilities={"rewind": {}}, anchor=anchor),
        _cursor_update("s", "c1", anchor=None),  # omitted `capabilities`: unchanged
        _cursor_update("s", "c1", capabilities=None),  # `null` clears
        _cursor_update("s", "c2", capabilities={"rewind": {}}),  # an object replaces
        _cursor_update("s", None, capabilities={"rewind": {}}),  # no usable id
    ]
    cursors = {cursor.cursor_id: cursor for cursor in announced_cursors(transcript, "s")}
    assert list(cursors) == ["c1", "c2"]
    assert cursors["c1"].capabilities == {} and cursors["c1"].anchor == anchor and cursors["c1"].index == 0
    assert cursors["c2"].can_rewind and not cursors["c2"].can_fork
    assert [c.cursor_id for c in rewind_cursors(transcript, "s")] == ["c2"]
    # The capabilities at an earlier point, e.g. when a request was sent.
    assert [c.cursor_id for c in rewind_cursors(transcript, "s", end=4)] == ["c1"]
    assert [c.cursor_id for c in rewind_cursors(transcript, "s", end=1)] == ["c1"]


# --- replay text ---


def _entries(*updates: dict[str, Any], session_id: str = "s") -> list[tuple[int, TranscriptEntry]]:
    return [(index, _update(session_id, update)) for index, update in enumerate(updates)]


def _user(message_id: str, *blocks: Any, kind: str = "user_message") -> dict[str, Any]:
    return {"sessionUpdate": kind, "messageId": message_id, **({"content": list(blocks)} if blocks else {})}


def _block(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


def test_replay_user_text_builds_each_message_as_the_updates_say():
    updates = _entries(
        _user("u1", _block("first "), _block("question")),
        {"sessionUpdate": "agent_message", "messageId": "a1", "content": [_block("answer")]},
        {"sessionUpdate": "user_message_chunk", "messageId": "u2", "content": _block("chunked ")},
        {"sessionUpdate": "user_message_chunk", "messageId": "u2", "content": _block("question")},
        {"sessionUpdate": "user_message_chunk", "messageId": "u1", "content": _block(" (more)")},
        _user("u3", _block("replaced")),
        _user("u3", _block("by this")),
        _user("u4", _block("cleared")),
        {"sessionUpdate": "user_message", "messageId": "u4", "content": None},
        _user("u5", {"type": "resource_link", "uri": "file:///x", "name": "x"}),
    )
    assert replay_user_text(updates) == ["first question (more)", "chunked question", "by this", "", ""]


def test_replay_user_text_keeps_the_given_session_only_and_the_wire_order():
    updates = _entries(_user("u1", _block("mine"))) + [
        (7, _update("other", _user("u1", _block("theirs")))),
        (8, _update("s", _user("u2", _block("also mine")))),
    ]
    assert replay_user_text(updates, "s") == ["mine", "also mine"]
    assert replay_user_text(updates, "other") == ["theirs"]
    assert replay_user_text([]) == []


# --- fork ---


def test_fork_without_a_cursor_or_with_null_forks_the_whole_session_and_can_be_prompted(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        results = {}
        for name, kwargs in (("omitted", {}), ("null", {"cursor_id": None})):
            reply = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, **kwargs)
            sent = json.loads(next(e for e in reversed(agent.transcript) if '"session/fork"' in e.text).text)
            assert reply.result is not None, reply.entry.text
            fork_id = reply.result["sessionId"]
            turn = await _turn(agent, fork_id, f"fork {name} question")
            replay = await _replay(agent, fork_id, tmp_path)
            results[name] = (
                "cursorId" in sent["params"],
                sent["params"].get("cursorId"),
                fork_id,
                turn.stop_reason,
                replay_user_text(replay, fork_id),
            )
        return source, results

    source, results = _run("conforming_full.py", body, rewind=False)
    assert results["omitted"][:2] == (False, None)
    assert results["null"][:2] == (True, None)
    assert len({source, results["omitted"][2], results["null"][2]}) == 3
    assert results["omitted"][3] == results["null"][3] == "end_turn"
    assert results["omitted"][4] == ["first question", "fork omitted question"]
    assert results["null"][4] == ["first question", "fork null question"]


def test_fork_at_a_cursor_replays_the_history_up_to_it_and_leaves_the_source_alone(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        first_end = [c for c in announced_cursors(agent.transcript, source) if c.anchor["position"] == "after"]
        await _turn(agent, source, "second question")
        first_before = [c for c in announced_cursors(agent.transcript, source) if c.anchor["position"] == "before"]
        results = []
        for cursor in (first_end[0], [c for c in first_before if c.anchor["type"] == "user_message"][1]):
            forked = await fork_then_resume(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=cursor.cursor_id)
            assert forked.replayed
            await _turn(agent, forked.fork_id, "fork question")
            results.append(replay_user_text(await _replay(agent, forked.fork_id, tmp_path), forked.fork_id))
        source_text = replay_user_text(await _replay(agent, source, tmp_path), source)
        return results, source_text

    (at_end, before_second), source_text = _run("conforming_full.py", body, rewind=False)
    assert at_end == ["first question", "fork question"]
    assert before_second == ["first question", "fork question"]  # before the second user message
    assert source_text == ["first question", "second question"]  # nothing of the fork reached it


def test_fork_then_resume_returns_the_forks_replay_or_the_failed_fork(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        ok = await fork_then_resume(agent, source, tmp_path, timeout=_TIMEOUT)
        failed = await fork_then_resume(agent, "no-such-session", tmp_path, timeout=_TIMEOUT)
        return ok, failed

    ok, failed = _run("conforming_full.py", body, rewind=False)
    assert ok.replayed and ok.user_text == ["first question"] and ok.fork_id != ok.fork.result.get("nope")
    assert "replay_complete" in _kinds(ok.updates)
    assert failed.fork.error_code == -32002 and failed.fork_id is None and failed.resume is None
    assert not failed.replayed and failed.updates == [] and failed.user_text == []


def test_fork_rejects_unissued_cursors_and_those_that_do_not_accept_forks(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        cursors = announced_cursors(agent.transcript, source)
        rewind_only = [c for c in cursors if c.can_rewind and not c.can_fork]
        unissued = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id="no-such-cursor")
        at_rewind_only = await fork_session(
            agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=rewind_only[0].cursor_id
        )
        return unissued.error_code, at_rewind_only.error_code, len(rewind_only)

    code, rewind_code, count = _run("conforming_full.py", body)
    assert (code, rewind_code) == (-32602, -32602) and count > 0


def test_a_child_forking_agent_without_cursors_still_rejects_any_cursor(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        replay = await _replay(agent, source, tmp_path)
        rejected = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id="cur-1")
        whole = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT)
        return announced_cursors(agent.transcript, source), _kinds(replay), rejected.error_code, whole.result

    for rewind in (False, True):
        cursors, kinds, code, whole = _run("forks_without_cursors.py", body, rewind=rewind)
        assert cursors == [] and "cursor_update" not in kinds  # no end cursor on a turn or a replay either
        assert code == -32602 and whole is not None


# --- end cursors on turns and replays ---


def test_each_turn_ends_with_a_fork_cursor_after_the_last_message_before_the_idle(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        turns = [await _turn(agent, source, text) for text in ("first question", "second question")]
        return source, turns, list(agent.transcript)

    source, turns, transcript = _run("conforming_full.py", body, rewind=False)
    for turn in turns:
        updates = [update for _i, update in session_updates(transcript, source, end=turn.idle_index + 1)]
        assert updates[-1]["sessionUpdate"] == "state_update" and updates[-1]["state"] == "idle"
        cursor, message = updates[-2], updates[-3]
        assert cursor["sessionUpdate"] == "cursor_update" and message["sessionUpdate"] == "agent_message_chunk"
        assert cursor["anchor"] == {"type": "agent_message", "messageId": message["messageId"], "position": "after"}
        assert cursor["capabilities"] == {"fork": {}}  # a client without `session.rewind` gets no rewind cursor


def test_a_full_replay_ends_with_the_end_cursor_under_the_same_id(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        live = announced_cursors(agent.transcript, source)
        first, second = await _replay(agent, source, tmp_path), await _replay(agent, source, tmp_path)
        return live, first, second

    live, first, second = _run("conforming_full.py", body, rewind=False)
    for replay in (first, second):
        kinds = _kinds(replay)
        end = kinds.index("replay_complete") - 1
        cursor = replay[end][1].parsed["params"]["update"]
        assert kinds[end] == "cursor_update" and kinds[end - 1] == "agent_message_chunk"
        assert cursor["cursorId"] == live[-1].cursor_id and cursor["anchor"] == live[-1].anchor


def test_a_forks_replay_gets_an_end_cursor_that_stays_stable(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        fork_id = (await fork_session(agent, source, tmp_path, timeout=_TIMEOUT)).result["sessionId"]
        assert announced_cursors(agent.transcript, fork_id) == []  # a fork inherits no cursors
        first, second = await _replay(agent, fork_id, tmp_path), await _replay(agent, fork_id, tmp_path)
        forked_at_end = await fork_then_resume(
            agent,
            fork_id,
            tmp_path,
            timeout=_TIMEOUT,
            cursor_id=announced_cursors(agent.transcript, fork_id)[-1].cursor_id,
        )
        return fork_id, first, second, forked_at_end

    fork_id, first, second, forked_at_end = _run("conforming_full.py", body, rewind=False)
    ends = []
    for replay in (first, second):
        kinds = _kinds(replay)
        end = kinds.index("replay_complete") - 1
        assert kinds[end] == "cursor_update" and kinds[end - 1] == "agent_message_chunk"
        ends.append(replay[end][1].parsed["params"]["update"])
    assert ends[0] == ends[1] and ends[0]["capabilities"] == {"fork": {}}
    assert forked_at_end.replayed and forked_at_end.user_text == ["first question"]


# --- session/rewind ---


def test_rewind_is_method_not_found_for_a_client_that_did_not_advertise_it(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        cursors = announced_cursors(agent.transcript, source)
        rewound = await rewind_session(agent, source, cursors[-1].cursor_id, timeout=_TIMEOUT)
        return rewound.reply.error_code, [c.capabilities for c in cursors]

    code, capabilities = _run("conforming_full.py", body, rewind=False)
    assert code == -32601
    assert capabilities == [{"fork": {}}, {"fork": {}}]  # no `rewind` without the client's `session.rewind`


def test_rewind_sends_session_rewound_before_the_response_and_removes_what_follows(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        target = [c for c in announced_cursors(agent.transcript, source) if c.can_fork][-1]  # turn 1's end cursor
        await _turn(agent, source, "second question")
        rewound = await rewind_session(agent, source, target.cursor_id, timeout=_TIMEOUT, quiet=0.2)
        replayed = await _replay(agent, source, tmp_path)
        retry = await rewind_session(agent, source, target.cursor_id, timeout=_TIMEOUT)
        follow_up = await _turn(agent, source, "third question")
        later = await _replay(agent, source, tmp_path)
        return target, rewound, retry, replayed, later, follow_up.stop_reason

    target, rewound, retry, replayed, later, stop = _run("conforming_full.py", body)
    assert rewound.reply.result == {}
    [(rewound_at, update)] = rewound.rewound
    assert update == {"sessionUpdate": "session_rewound", "cursorId": target.cursor_id}
    assert rewound_at < rewound.response_index and rewound.after_response == []
    assert [i for i, _ in rewound.before_response] == [rewound_at]
    assert retry.reply.error_code == -32602  # the rewind invalidated the cursor
    assert replay_user_text(replayed, source := replayed[0][1].parsed["params"]["sessionId"]) == ["first question"]
    assert replay_user_text(later, source) == ["first question", "third question"]
    assert stop == "end_turn"
    # The cursors of the removed turn are gone, and so is the target, which was the end of the
    # history: the replay ends with a fresh end cursor at the same anchor instead.
    replayed_cursors = {
        entry.parsed["params"]["update"]["cursorId"]: entry.parsed["params"]["update"]
        for _i, entry in replayed
        if entry.parsed["params"]["update"]["sessionUpdate"] == "cursor_update"
    }
    assert target.cursor_id not in replayed_cursors and len(replayed_cursors) == 4
    assert list(replayed_cursors.values())[-1]["anchor"] == target.anchor


def test_rewind_at_a_cursor_before_an_agent_message_keeps_the_prompt_and_drops_the_reply(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        rewind_only = [c for c in rewind_cursors(agent.transcript, source) if not c.can_fork]
        rewound = await rewind_session(agent, source, rewind_only[0].cursor_id, timeout=_TIMEOUT)
        return rewound.reply.result, _kinds(await _replay(agent, source, tmp_path))

    result, kinds = _run("conforming_full.py", body)
    assert result == {}
    assert [kind for kind in kinds if kind not in ("cursor_update", "replay_complete", "session_info_update", "state_update")] == [
        "user_message"
    ]


def test_rewind_rejects_unissued_cursors_with_invalid_params(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        unissued = await rewind_session(agent, source, "no-such-cursor", timeout=_TIMEOUT)
        unknown = await rewind_session(agent, "no-such-session", "no-such-cursor", timeout=_TIMEOUT)
        return unissued, unknown

    unissued, unknown = _run("conforming_full.py", body)
    assert unissued.reply.error_code == -32602 and unissued.updates == []
    assert unknown.reply.error_code == -32002


def test_rewind_rejects_a_cursor_that_does_not_accept_rewinds(tmp_path):
    script = tmp_path / "fork_only_cursors.py"
    script.write_text(
        f"import sys\nsys.path.insert(0, {str(_FIXTURES)!r})\n"
        "from conforming_full import ConformingFullAgent\n\n"
        "class Agent(ConformingFullAgent):\n"
        "    def _fork_capabilities(self):\n"
        "        return {'fork': {}}\n\n"
        "Agent(capabilities={'session': {'fork': {}}}).run()\n"
    )

    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        fork_only = [c for c in announced_cursors(agent.transcript, source) if c.can_fork]
        rewound = await rewind_session(agent, source, fork_only[-1].cursor_id, timeout=_TIMEOUT)
        forked = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=fork_only[-1].cursor_id)
        return len(fork_only), [c for c in rewind_cursors(agent.transcript, source) if c.can_fork], rewound, forked

    count, rewindable_forks, rewound, forked = _run(script, body)
    assert count > 0 and rewindable_forks == []
    assert rewound.reply.error_code == -32602 and rewound.rewound == []
    assert forked.result is not None


def test_rewind_session_collects_updates_for_its_session_only(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        other = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        await _turn(agent, other, "other question")
        cursor = [c for c in rewind_cursors(agent.transcript, source) if c.can_fork][0]
        return await rewind_session(agent, source, cursor.cursor_id, timeout=_TIMEOUT)

    rewound = _run("conforming_full.py", body)
    assert [u["sessionUpdate"] for _, u in rewound.updates] == ["session_rewound"]
    assert rewound.request_index < rewound.updates[0][0] < rewound.response_index


def test_rewind_cancels_work_that_is_running_on_the_session(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        target = [c for c in announced_cursors(agent.transcript, source) if c.can_fork][-1]
        mid = await request_during_turn(
            agent,
            source,
            _text("__hang__"),
            "session/rewind",
            {"sessionId": source, "cursorId": target.cursor_id},
            timeout=_TIMEOUT,
            cancel=True,
        )
        return mid, replay_user_text(await _replay(agent, source, tmp_path), source), list(agent.transcript)

    mid, user_text, agent_transcript = _run("conforming_full.py", body)
    assert mid.reply is not None and mid.reply.result == {}
    assert mid.turn.stop_reason == "cancelled"
    rewound_at = next(
        index
        for index, update in session_updates(agent_transcript, "sess-0001", start=mid.request_index)
        if update.get("sessionUpdate") == "session_rewound"
    )
    reply_at = next(i for i, entry in enumerate(agent_transcript) if entry is mid.reply.entry)
    assert mid.turn.idle_index < rewound_at < reply_at  # cancelled first, then rewound, then answered
    assert user_text == ["first question"]


def test_session_updates_skips_a_session_update_whose_params_are_not_an_object():
    """A malformed `params` is the schema rows' finding, never a crash of the helpers built on it."""

    def line(params: Any) -> TranscriptEntry:
        raw = json.dumps({"jsonrpc": "2.0", "method": "session/update", "params": params}).encode()
        return TranscriptEntry.build(Direction.RECEIVED, raw, 0.0)

    update = {"sessionUpdate": "session_info_update", "title": "T"}
    cursor = {"sessionUpdate": "cursor_update", "cursorId": "c1", "anchor": {"type": "agent_message"}}
    transcript = [
        line(None),
        line([{"sessionId": "s", "update": update}]),
        line("text"),
        line({"sessionId": "s", "update": update}),
        line({"sessionId": "s", "update": cursor}),
        line({"sessionId": "s", "update": None}),
    ]
    assert session_updates(transcript, "s") == [(3, update), (4, cursor)]
    assert session_info_updates(transcript, "s") == [(3, update)]
    assert [c.cursor_id for c in announced_cursors(transcript, "s")] == ["c1"]
