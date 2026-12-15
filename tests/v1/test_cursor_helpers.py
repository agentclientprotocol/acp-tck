"""Unit tests for the v1 cursor, fork and rewind helpers in `tck.v1.conformance._helpers`
(`rewind_connection`, `fork_session`, `announced_cursors`, `rewind_cursors`, `send_rewind`,
`replay_user_text`) and for the fixture behaviour they rely on (`tests/fixtures/agents/v1/_base.py`
prompt history, `_cursors.py` fork and rewind), driven against the fixture agents."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from tck.common.harness import AgentLaunch, AgentProcess, Direction, TranscriptEntry
from tck.v1.conformance._helpers import (
    REWIND_CLIENT_CAPABILITIES,
    announced_cursors,
    connected_agent,
    fork_session,
    new_session,
    replay_user_text,
    request_reply,
    rewind_connection,
    rewind_cursors,
    run_prompt,
    send_rewind,
)

_FIXTURES = Path(__file__).parent.parent / "fixtures" / "agents" / "v1"
_TIMEOUT = 5.0
_CURSORS_ONLY = {"session": {"cursors": {}}}


def _launch(script: str | Path) -> AgentLaunch:
    path = script if isinstance(script, Path) else _FIXTURES / script
    return AgentLaunch(command=[sys.executable, str(path)], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT)


def _text(text: str) -> list[dict[str, Any]]:
    return [{"type": "text", "text": text}]


class _Turn(NamedTuple):
    stop_reason: Any
    response_index: int


async def _turn(agent: AgentProcess, session_id: str, text: str) -> _Turn:
    turn = await run_prompt(agent, session_id, _text(text), timeout=_TIMEOUT)
    index = next(i for i, entry in enumerate(agent.transcript) if entry is turn.response_entry)
    return _Turn(turn.response_entry.parsed["result"]["stopReason"], index)


async def _load(agent: AgentProcess, session_id: str, cwd: Path) -> tuple[int, int]:
    """`session/load`; the `[start, end)` transcript window of the exchange."""
    start = len(agent.transcript)
    reply = await request_reply(
        agent, "session/load", {"sessionId": session_id, "cwd": str(cwd), "mcpServers": []}, timeout=_TIMEOUT
    )
    assert reply.result is not None, reply.entry.text
    return start, len(agent.transcript)


def _run(script: str | Path, body, *, capabilities: dict[str, Any] = REWIND_CLIENT_CAPABILITIES):
    async def go():
        async with connected_agent(_launch(script), client_capabilities=capabilities) as agent:
            return await body(agent)

    return asyncio.run(go())


def _received(message: dict[str, Any]) -> TranscriptEntry:
    return TranscriptEntry.build(Direction.RECEIVED, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)


def _cursor_update(session_id: str, cursor_id: str, **fields: Any) -> TranscriptEntry:
    update = {"sessionUpdate": "cursor_update", "cursorId": cursor_id, **fields}
    return _received({"method": "session/update", "params": {"sessionId": session_id, "update": update}})


# --- rewind connection, announced cursors ---


def test_rewind_connection_advertises_cursors_and_rewind_on_a_fresh_copy():
    async def go():
        async with rewind_connection(_launch("conforming_full.py")) as agent:
            return json.loads(agent.transcript[0].text)["params"]["clientCapabilities"]

    advertised = asyncio.run(go())
    assert advertised == {"session": {"cursors": {}, "rewind": {}}}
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


# --- prompt history, replay text ---


def test_prompts_are_replayed_as_user_messages_but_never_sent_live(tmp_path):
    async def body(agent):
        session_id = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, session_id, "first question")
        await _turn(agent, session_id, "second question")
        live = [e for e in agent.transcript if "user_message_chunk" in e.text]
        window = await _load(agent, session_id, tmp_path)
        return live, replay_user_text(agent.transcript, window, session_id), replay_user_text(
            agent.transcript, window, "other-session"
        )

    live, replayed, other = _run("conforming_full.py", body, capabilities=_CURSORS_ONLY)
    assert live == []
    assert replayed == ["first question", "second question"]
    assert other == []


def _chunk(content: dict[str, Any], message_id: str | None = None, kind: str = "user_message_chunk") -> TranscriptEntry:
    update = {"sessionUpdate": kind, "content": content}
    if message_id is not None:
        update["messageId"] = message_id
    return _received({"method": "session/update", "params": {"sessionId": "s", "update": update}})


def _chunk_text(text: str, message_id: str | None = None, kind: str = "user_message_chunk") -> TranscriptEntry:
    return _chunk({"type": "text", "text": text}, message_id, kind)


def test_replay_user_text_counts_only_text_blocks_inside_the_window():
    transcript = [
        _chunk_text("before", "m0"),
        _chunk_text("in", "m1"),
        _chunk({"type": "image", "data": "", "mimeType": "image/png"}, "m2"),
        _chunk({"type": "text", "text": 5}, "m3"),
        _chunk_text("after", "m4"),
    ]
    assert replay_user_text(transcript, (1, 4)) == ["in", "", ""]
    assert replay_user_text(transcript, (0, 5), "s") == ["before", "in", "", "", "after"]


def test_replay_user_text_joins_the_chunks_of_one_message():
    """Chunks with one `messageId` are one message (prompt-turn.mdx:277), wherever they sit; a
    changed `messageId` starts another."""
    transcript = [
        _chunk_text("The leaked ", "m1"),
        _chunk_text("nonce", "m1"),
        _chunk_text("second", "m2"),
        _chunk_text(" part", "m1"),
        _chunk_text("third", "m3"),
    ]
    assert replay_user_text(transcript, (0, 5)) == ["The leaked nonce part", "second", "third"]


def test_replay_user_text_joins_consecutive_chunks_without_a_message_id_until_another_update():
    transcript = [
        _chunk_text("one "),
        _chunk_text("message"),
        _chunk_text("agent answer", kind="agent_message_chunk"),
        _chunk_text("next"),
        _chunk_text("with id", "m9"),
        _chunk_text("anonymous again"),
    ]
    assert replay_user_text(transcript, (0, 6)) == ["one message", "next", "with id", "anonymous again"]


def test_replay_user_text_other_sessions_chunks_do_not_end_a_message():
    other = _received(
        {
            "method": "session/update",
            "params": {
                "sessionId": "other",
                "update": {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}},
            },
        }
    )
    transcript = [_chunk_text("a "), other, _chunk_text("b")]
    assert replay_user_text(transcript, (0, 3), "s") == ["a b"]


# --- session/fork ---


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
            window = await _load(agent, fork_id, tmp_path)
            results[name] = (
                "cursorId" in sent["params"],
                sent["params"].get("cursorId"),
                fork_id,
                turn.stop_reason,
                replay_user_text(agent.transcript, window, fork_id),
            )
        return source, results

    source, results = _run("conforming_full.py", body, capabilities=_CURSORS_ONLY)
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
        first_end = rewind_cursors(agent.transcript, source) or announced_cursors(agent.transcript, source)
        await _turn(agent, source, "second question")
        reply = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=first_end[-1].cursor_id)
        fork_id = reply.result["sessionId"]
        await _turn(agent, fork_id, "fork question")
        fork_window = await _load(agent, fork_id, tmp_path)
        source_window = await _load(agent, source, tmp_path)
        return (
            replay_user_text(agent.transcript, fork_window, fork_id),
            replay_user_text(agent.transcript, source_window, source),
        )

    fork_text, source_text = _run("conforming_full.py", body, capabilities=_CURSORS_ONLY)
    assert fork_text == ["first question", "fork question"]
    assert source_text == ["first question", "second question"]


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

    assert _run("conforming_full.py", body) == (-32602, -32602, 1)


# --- turn-end and replay-end cursors (ACP-FORK-005) ---


def test_each_turn_and_each_replay_ends_with_a_fork_cursor_after_the_last_message(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        turns = []
        for text in ("first question", "second question"):
            turn = await _turn(agent, source, text)
            turns.append(turn)
        window = await _load(agent, source, tmp_path)
        return source, turns, window, list(agent.transcript)

    source, turns, window, transcript = _run("conforming_full.py", body, capabilities=_CURSORS_ONLY)

    def last_cursor_before(end: int, start: int = 0) -> dict[str, Any]:
        updates = [
            e.parsed["params"]["update"]
            for e in transcript[start:end]
            if e.direction is Direction.RECEIVED and "session/update" in e.text
        ]
        assert updates[-1]["sessionUpdate"] == "cursor_update"
        assert updates[-2]["sessionUpdate"] == "agent_message_chunk"
        assert updates[-1]["anchor"] == {"type": "agent_message", "messageId": updates[-2]["messageId"], "position": "after"}
        return updates[-1]

    for turn in turns:
        cursor = last_cursor_before(turn.response_index)
        assert cursor["capabilities"] == {"fork": {}}
    replayed = last_cursor_before(window[1] - 1, window[0])
    assert replayed["cursorId"] == announced_cursors(transcript, source)[-1].cursor_id


# --- session/rewind ---


def test_rewind_is_method_not_found_for_a_client_that_did_not_advertise_it(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        cursors = announced_cursors(agent.transcript, source)
        rewound = await send_rewind(agent, source, cursors[-1].cursor_id, timeout=_TIMEOUT)
        return rewound.reply.error_code, [c.capabilities for c in cursors]

    code, capabilities = _run("conforming_full.py", body, capabilities=_CURSORS_ONLY)
    assert code == -32601
    assert capabilities == [{"fork": {}}]  # no `rewind` cursor without the client's `session.rewind`


def test_rewind_sends_session_rewound_before_the_response_and_removes_what_follows(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        first = rewind_cursors(agent.transcript, source)
        await _turn(agent, source, "second question")
        target = max(
            (c for c in first if c.can_fork), key=lambda c: c.index
        )  # turn 1's end cursor, `after` its message
        rewound = await send_rewind(agent, source, target.cursor_id, timeout=_TIMEOUT, quiet=0.2)
        window = await _load(agent, source, tmp_path)
        retry = await send_rewind(agent, source, target.cursor_id, timeout=_TIMEOUT)
        follow_up = await _turn(agent, source, "third question")
        later = await _load(agent, source, tmp_path)
        return (
            target,
            rewound,
            retry,
            replay_user_text(agent.transcript, window, source),
            replay_user_text(agent.transcript, later, source),
            follow_up.stop_reason,
            announced_cursors(agent.transcript[window[0] : window[1]], source),
        )

    target, rewound, retry, replayed, later, stop, replayed_cursors = _run("conforming_full.py", body)
    assert rewound.reply.result == {}
    [(rewound_at, update)] = rewound.rewound
    assert update == {"sessionUpdate": "session_rewound", "cursorId": target.cursor_id}
    assert rewound_at < rewound.response_index and rewound.after_response == []
    assert [i for i, _ in rewound.before_response] == [rewound_at]
    assert retry.reply.error_code == -32602  # the rewind invalidated the cursor
    assert replayed == ["first question"]
    assert later == ["first question", "third question"]
    assert stop == "end_turn"
    # The rewind invalidated the cursor and those of the removed turn, but the `before` cursor of
    # the kept message survives, and is still replayed. The replay still ends with a fork cursor
    # `after` the last message (session-fork.mdx:115): a fresh one, as the named one is invalid.
    assert [(c.anchor["position"], c.can_fork) for c in replayed_cursors] == [("before", False), ("after", True)]
    assert target.cursor_id not in [c.cursor_id for c in replayed_cursors]
    assert replayed_cursors[-1].anchor == target.anchor


def test_a_replay_after_a_rewind_still_ends_with_a_fork_cursor_that_works(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        target = max((c for c in rewind_cursors(agent.transcript, source) if c.can_fork), key=lambda c: c.index)
        await _turn(agent, source, "second question")
        await send_rewind(agent, source, target.cursor_id, timeout=_TIMEOUT)
        window = await _load(agent, source, tmp_path)
        replay = agent.transcript[window[0] : window[1]]
        last_update = [e.parsed["params"]["update"] for e in replay if "session/update" in (e.text or "")][-1]
        end = announced_cursors(replay, source)[-1]
        forked = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=end.cursor_id)
        fork_window = await _load(agent, forked.result["sessionId"], tmp_path)
        return last_update, end, replay_user_text(agent.transcript, fork_window, forked.result["sessionId"])

    last_update, end, fork_text = _run("conforming_full.py", body)
    assert last_update["sessionUpdate"] == "cursor_update" and last_update["cursorId"] == end.cursor_id
    assert end.can_fork and end.anchor["position"] == "after"
    assert fork_text == ["first question"]


def test_rewind_at_a_before_cursor_keeps_the_prompt_and_drops_the_reply(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        before = [c for c in rewind_cursors(agent.transcript, source) if not c.can_fork]
        rewound = await send_rewind(agent, source, before[0].cursor_id, timeout=_TIMEOUT)
        window = await _load(agent, source, tmp_path)
        replay = [e for e in agent.transcript[window[0] : window[1]] if "session/update" in e.text]
        return rewound.reply.result, [e.parsed["params"]["update"]["sessionUpdate"] for e in replay]

    result, kinds = _run("conforming_full.py", body)
    assert result == {}
    assert kinds == ["user_message_chunk"]


def test_rewind_rejects_unissued_cursors_with_invalid_params(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        unissued = await send_rewind(agent, source, "no-such-cursor", timeout=_TIMEOUT)
        unknown = await send_rewind(agent, "no-such-session", "no-such-cursor", timeout=_TIMEOUT)
        return unissued, unknown

    unissued, unknown = _run("conforming_full.py", body)
    assert unissued.reply.error_code == -32602 and unissued.updates == []
    assert unknown.reply.error_code == -32002


def test_rewind_rejects_a_cursor_that_does_not_accept_rewinds(tmp_path):
    script = tmp_path / "fork_only_cursors.py"
    script.write_text(
        f"import sys\nsys.path.insert(0, {str(_FIXTURES)!r})\n"
        "from _base import ConformingAgent\nfrom _cursors import CursorsMixin\n\n"
        "class Agent(CursorsMixin, ConformingAgent):\n"
        "    def _cursor_capabilities(self, anchor):\n"
        "        return {'fork': {}}\n\n"
        "Agent(capabilities={'loadSession': True, 'sessionCapabilities': {'fork': {}}}).run()\n"
    )

    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        cursors = announced_cursors(agent.transcript, source)
        rewound = await send_rewind(agent, source, cursors[-1].cursor_id, timeout=_TIMEOUT)
        forked = await fork_session(agent, source, tmp_path, timeout=_TIMEOUT, cursor_id=cursors[-1].cursor_id)
        return rewind_cursors(agent.transcript, source), rewound, forked

    rewindable, rewound, forked = _run(script, body)
    assert rewindable == []
    assert rewound.reply.error_code == -32602 and rewound.rewound == []
    assert forked.result is not None


def test_send_rewind_collects_updates_for_its_session_only(tmp_path):
    async def body(agent):
        source = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await _turn(agent, source, "first question")
        cursor = [c for c in rewind_cursors(agent.transcript, source) if c.can_fork][0]
        return await send_rewind(agent, source, cursor.cursor_id, timeout=_TIMEOUT)

    rewound = _run("conforming_full.py", body)
    assert [u["sessionUpdate"] for _, u in rewound.updates] == ["session_rewound"]
    assert rewound.request_index < rewound.updates[0][0] < rewound.response_index
