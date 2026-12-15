"""Unit tests for the v1 session-surface helpers in `tck.v1.conformance._helpers` (`set_title`,
`session_status`, `quota_status`, `auth_status_updates`, `request_during_turn`, `read_answering`)
and for the fixture base behaviour they rely on (`tests/fixtures/agents/v1/_base.py`), driven
against the fixture agents and a small scripted agent."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from tck.common.harness import AgentLaunch, AgentProcess, Direction
from tck.v1.conformance._helpers import (
    auth_status_updates,
    quota_status,
    read_answering,
    request_during_turn,
    request_reply,
    run_prompt,
    session_info_updates,
    session_status,
    set_title,
)
from tck.v1.conformance._subagents_connection import _run

_FIXTURES = Path(__file__).parent.parent / "fixtures" / "agents" / "v1"
_TEXT = [{"type": "text", "text": "hi"}]
_TIMEOUT = 5.0


def _launch(script: str) -> AgentLaunch:
    return AgentLaunch(
        command=[sys.executable, str(_FIXTURES / script)], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT
    )


async def _initialize(agent: AgentProcess, **client_capabilities: Any) -> dict[str, Any]:
    request_id = await agent.send_request(
        "initialize", {"protocolVersion": 1, "clientCapabilities": client_capabilities}
    )
    return (await agent.wait_for_response(request_id, timeout=_TIMEOUT)).parsed["result"]


async def _new_session(agent: AgentProcess, tmp_path: Path, **extra: Any) -> str:
    reply = await request_reply(
        agent, "session/new", {"cwd": str(tmp_path), "mcpServers": [], **extra}, timeout=_TIMEOUT
    )
    assert reply.result is not None, reply.entry.text
    return reply.result["sessionId"]


def _with_agent(script: str, body):
    async def go():
        async with AgentProcess(_launch(script)) as agent:
            await _initialize(agent)
            return await body(agent)

    return asyncio.run(go())


# --- session/set_title ---


def test_set_title_stores_and_echoes_the_trimmed_title_and_lists_it(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        titled = await set_title(agent, session_id, "  My title  ", timeout=_TIMEOUT, quiet=0.2)
        listed = await request_reply(agent, "session/list", {}, timeout=_TIMEOUT)
        return session_id, titled, listed

    session_id, titled, listed = _with_agent("conforming_full.py", body)
    assert titled.stored == "My title"
    assert titled.updates == []  # the fixture never sends a session_info_update, nor generates a title
    assert [s.get("title") for s in listed.result["sessions"] if s["sessionId"] == session_id] == ["My title"]


def test_set_title_unknown_session_is_32002_with_the_session_id(tmp_path):
    async def body(agent):
        return await set_title(agent, "no-such-session", "Title", timeout=_TIMEOUT)

    titled = _with_agent("conforming_full.py", body)
    assert titled.stored is None
    assert titled.reply.error_code == -32002
    assert titled.reply.error_data == {"sessionId": "no-such-session"}


@pytest.mark.parametrize("title", ["", "   \t "])
def test_set_title_empty_after_trimming_is_32602(tmp_path, title):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        return await set_title(agent, session_id, title, timeout=_TIMEOUT)

    titled = _with_agent("conforming_full.py", body)
    assert titled.stored is None
    assert titled.reply.error_code == -32602


def test_set_title_unadvertised_is_32601(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        return await set_title(agent, session_id, "Title", timeout=_TIMEOUT)

    assert _with_agent("conforming.py", body).reply.error_code == -32601


def test_session_info_updates_collects_only_the_sessions_updates():
    from tck.common.harness import TranscriptEntry

    def received(message: dict[str, Any]) -> TranscriptEntry:
        return TranscriptEntry.build(Direction.RECEIVED, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)

    def info(session_id: str, title: str) -> dict[str, Any]:
        update = {"sessionUpdate": "session_info_update", "title": title}
        return {"method": "session/update", "params": {"sessionId": session_id, "update": update}}

    transcript = [received(info("a", "one")), received(info("b", "other")), received(info("a", "two"))]
    assert [(i, u["title"]) for i, u in session_info_updates(transcript, "a")] == [(0, "one"), (2, "two")]
    assert [(i, u["title"]) for i, u in session_info_updates(transcript, "a", start=1)] == [(2, "two")]


# --- closed sessions ---


def test_closed_session_stays_listed_titled_and_saved_but_is_not_promptable(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        closed = await request_reply(agent, "session/close", {"sessionId": session_id}, timeout=_TIMEOUT)
        titled = await set_title(agent, session_id, "Renamed", timeout=_TIMEOUT)
        status = await session_status(agent, session_id, timeout=_TIMEOUT)
        listed = await request_reply(agent, "session/list", {}, timeout=_TIMEOUT)
        prompt = await request_reply(
            agent, "session/prompt", {"sessionId": session_id, "prompt": _TEXT}, timeout=_TIMEOUT
        )
        options = await request_reply(
            agent, "session/options", {"cwd": str(tmp_path), "sessionId": session_id}, timeout=_TIMEOUT
        )
        deleted = await request_reply(agent, "session/delete", {"sessionId": session_id}, timeout=_TIMEOUT)
        relisted = await request_reply(agent, "session/list", {}, timeout=_TIMEOUT)
        return session_id, closed, titled, status, listed, prompt, options, deleted, relisted

    session_id, closed, titled, status, listed, prompt, options, deleted, relisted = _with_agent(
        "conforming_full.py", body
    )
    assert closed.result == {}
    assert titled.stored == "Renamed"
    assert status.result == {"status": "saved"}
    assert [(s["sessionId"], s.get("title")) for s in listed.result["sessions"]] == [(session_id, "Renamed")]
    assert prompt.error_code == -32002 and prompt.error_data == {"sessionId": session_id}
    assert options.result is not None
    assert deleted.result == {}
    assert relisted.result["sessions"] == []


def test_load_reopens_a_closed_session(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        await request_reply(agent, "session/close", {"sessionId": session_id}, timeout=_TIMEOUT)
        loaded = await request_reply(
            agent,
            "session/load",
            {"sessionId": session_id, "cwd": str(tmp_path), "mcpServers": []},
            timeout=_TIMEOUT,
        )
        status = await session_status(agent, session_id, timeout=_TIMEOUT)
        return loaded, status

    loaded, status = _with_agent("conforming_full.py", body)
    assert loaded.result == {}
    assert status.result == {"status": "open"}


# --- session/status and quota/status ---


def test_session_status_open_and_unknown(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        return (
            await session_status(agent, session_id, timeout=_TIMEOUT),
            await session_status(agent, "no-such-session", timeout=_TIMEOUT),
        )

    opened, unknown = _with_agent("conforming_full.py", body)
    assert opened.result == {"status": "open"}
    assert unknown.error_code == -32002
    assert unknown.error_data == {"sessionId": "no-such-session"}


def test_quota_status_answers_an_empty_snapshot():
    async def body(agent):
        return await quota_status(agent, timeout=_TIMEOUT)

    assert _with_agent("conforming_full.py", body).result == {"pools": []}


def test_status_and_quota_are_32601_when_unadvertised(tmp_path):
    async def body(agent):
        session_id = await _new_session(agent, tmp_path)
        return (
            await session_status(agent, session_id, timeout=_TIMEOUT),
            await quota_status(agent, timeout=_TIMEOUT),
        )

    status, quota = _with_agent("conforming.py", body)
    assert (status.error_code, quota.error_code) == (-32601, -32601)


# --- session/list additionalDirectories ---


def test_list_reports_absolute_additional_directories_only(tmp_path):
    extra = tmp_path / "extra"

    async def body(agent):
        session_id = await _new_session(agent, tmp_path, additionalDirectories=[str(extra), "relative/dir"])
        listed = await request_reply(agent, "session/list", {}, timeout=_TIMEOUT)
        return session_id, listed

    session_id, listed = _with_agent("conforming_full.py", body)
    (info,) = [s for s in listed.result["sessions"] if s["sessionId"] == session_id]
    assert info["additionalDirectories"] == [str(extra)]


# --- auth/status_update ---


def _auth_agent(*, require_auth: bool, advertise_status: bool) -> AgentLaunch:
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_FIXTURES)!r})\n"
        "from _base import ConformingAgent\n"
        "ConformingAgent(\n"
        f"    capabilities={({'auth': {'logout': {}, 'status': {}}} if advertise_status else {})!r},\n"
        "    auth_methods=[{'id': 'tck', 'name': 'TCK', 'description': None}],\n"
        f"    require_auth={require_auth},\n"
        ").run()\n"
    )
    return AgentLaunch(command=[sys.executable, "-c", script], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT)


def _auth_session(launch: AgentLaunch):
    async def go():
        async with AgentProcess(launch) as agent:
            await _initialize(agent)
            for method, params in (
                ("authenticate", {"methodId": "tck"}),
                ("authenticate", {"methodId": "tck"}),  # no change: no update
                ("auth/status", {}),
                ("logout", {}),
                ("authenticate", {"methodId": "tck"}),
            ):
                await request_reply(agent, method, params, timeout=_TIMEOUT)
            await read_answering(agent, 0.3, since=0)
            return auth_status_updates(agent.transcript)

    return asyncio.run(go())


def test_auth_status_update_follows_each_change_and_never_repeats():
    updates = _auth_session(_auth_agent(require_auth=True, advertise_status=True))
    assert [u.params["state"] for u in updates] == ["authenticated", "unauthenticated", "authenticated"]
    assert updates[0].params["accounts"] == [{"label": "TCK", "active": True}]
    assert all(a.snapshot != b.snapshot for a, b in zip(updates, updates[1:]))


def test_auth_status_update_is_not_sent_without_the_capability():
    assert _auth_session(_auth_agent(require_auth=True, advertise_status=False)) == []


# --- request_during_turn and read_answering, against a scripted agent ---

_SCRIPT = r"""
import json, sys, time
def out(m):
    sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
mode = sys.argv[1]
for line in sys.stdin:
    m = json.loads(line)
    method, mid = m.get("method"), m.get("id")
    if method == "initialize":
        out({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": 1, "agentCapabilities": {"loadSession": True}}})
    elif method == "session/new":
        out({"jsonrpc": "2.0", "id": mid, "result": {"sessionId": "s1"}})
    elif method == "session/prompt":
        update = {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "x"}}
        out({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s1", "update": update}})
        if mode == "slow_prompt":  # the TCK's request arrives, and is answered, before the turn ends
            asked = json.loads(sys.stdin.readline())
            out({"jsonrpc": "2.0", "id": asked["id"], "result": {"title": asked["params"]["title"]}})
        out({"jsonrpc": "2.0", "id": mid, "result": {"stopReason": "end_turn"}})
        if mode == "ask_after_turn":
            out({"jsonrpc": "2.0", "id": "perm-1", "method": "session/request_permission",
                 "params": {"sessionId": "s1", "toolCall": {"toolCallId": "t"},
                            "options": [{"optionId": "ok", "name": "ok", "kind": "allow_once"}]}})
    elif method == "session/set_title":
        ask = {"jsonrpc": "2.0", "id": 99, "method": "session/request_permission",
               "params": {"sessionId": "s1", "toolCall": {"toolCallId": "t"},
                          "options": [{"optionId": "ok", "name": "ok", "kind": "allow_once"}]}}
        if mode == "ask_before_title_reply":
            out(ask)
        out({"jsonrpc": "2.0", "id": mid, "result": {"title": m["params"]["title"]}})
        if mode == "ask_after_title_reply":
            out(ask)
    elif method == "session/load":
        out({"jsonrpc": "2.0", "id": "perm-2", "method": "session/request_permission",
             "params": {"sessionId": "s1", "toolCall": {"toolCallId": "t"},
                        "options": [{"optionId": "ok", "name": "ok", "kind": "allow_once"}]}})
        for reply in sys.stdin:  # the load only answers once the permission was
            r = json.loads(reply)
            if r.get("id") == "perm-2" and "method" not in r:
                out({"jsonrpc": "2.0", "id": mid, "result": {}})
                break
"""


def _scripted(mode: str) -> AgentLaunch:
    return AgentLaunch(
        command=[sys.executable, "-c", _SCRIPT, mode], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT
    )


def _mid_turn(mode: str):
    async def go():
        async with AgentProcess(_scripted(mode)) as agent:
            await _initialize(agent)
            session_id = await _new_session(agent, Path("/tmp"))
            result = await request_during_turn(
                agent,
                session_id,
                _TEXT,
                "session/set_title",
                {"sessionId": session_id, "title": "Mid turn"},
                timeout=_TIMEOUT,
                quiet=0.2,
            )
            return agent, result

    return asyncio.run(go())


def test_request_during_turn_reports_a_request_answered_before_the_turn_ended():
    _agent, result = _mid_turn("slow_prompt")
    assert result.request_index is not None
    assert result.reply is not None and result.reply.result == {"title": "Mid turn"}
    assert result.landed_mid_turn
    assert result.turn.response_entry.parsed["result"] == {"stopReason": "end_turn"}


def test_request_during_turn_keeps_answering_agent_requests_in_the_drain():
    agent, result = _mid_turn("ask_after_turn")
    answered = [
        e.parsed
        for e in agent.transcript
        if e.direction is Direction.SENT and isinstance(e.parsed, dict) and e.parsed.get("id") == "perm-1"
    ]
    assert answered == [{"jsonrpc": "2.0", "id": "perm-1", "result": {"outcome": {"outcome": "selected", "optionId": "ok"}}}]
    assert result.request_index is None and result.reply is None  # the turn ended before the trigger


def test_read_answering_stops_at_the_wanted_line_and_answers_requests_on_the_way(tmp_path):
    async def go():
        async with AgentProcess(_scripted("plain")) as agent:
            await _initialize(agent)
            await _new_session(agent, tmp_path)
            load_id = await agent.send_request("session/load", {"sessionId": "s1", "cwd": str(tmp_path), "mcpServers": []})
            found = await read_answering(
                agent, _TIMEOUT, since=0, until=lambda entry: entry.matches_id(load_id)
            )
            return found

    found = asyncio.run(go())
    assert found is not None and found.parsed["result"] == {}


def _answers_to(agent: AgentProcess, request_id: Any) -> list[dict[str, Any]]:
    return [
        e.parsed
        for e in agent.transcript
        if e.direction is Direction.SENT
        and isinstance(e.parsed, dict)
        and "method" not in e.parsed
        and e.parsed.get("id") == request_id
    ]


def test_run_prompt_does_not_answer_again_a_request_read_answering_answered(tmp_path):
    """The request stays in `agent.pending()`; the next turn must neither answer it twice nor count
    it among its own client requests."""

    async def go():
        async with AgentProcess(_scripted("ask_after_title_reply")) as agent:
            await _initialize(agent)
            session_id = await _new_session(agent, tmp_path)
            await set_title(agent, session_id, "Title", timeout=_TIMEOUT, quiet=0.3)
            turn = await run_prompt(agent, session_id, _TEXT, timeout=_TIMEOUT)
            return _answers_to(agent, 99), turn

    answers, turn = asyncio.run(go())
    assert answers == [{"jsonrpc": "2.0", "id": 99, "result": {"outcome": {"outcome": "selected", "optionId": "ok"}}}]
    assert turn.client_requests_seen == []


def test_run_prompt_still_answers_a_pending_request_nobody_answered(tmp_path):
    async def go():
        async with AgentProcess(_scripted("ask_before_title_reply")) as agent:
            await _initialize(agent)
            session_id = await _new_session(agent, tmp_path)
            await request_reply(  # a passive wait: the request it skips stays unanswered in `pending()`
                agent, "session/set_title", {"sessionId": session_id, "title": "Title"}, timeout=_TIMEOUT
            )
            turn = await run_prompt(agent, session_id, _TEXT, timeout=_TIMEOUT)
            return _answers_to(agent, 99), turn

    answers, turn = asyncio.run(go())
    assert len(answers) == 1
    assert [e.parsed["id"] for e in turn.client_requests_seen] == [99]


def test_subagents_connection_answers_agent_requests_during_session_load(tmp_path):
    """Q3: an agent that asks for permission during `session/load` and waits for the answer must
    get it, or the load never completes and its replay range is cut short."""

    async def go():
        async with AgentProcess(_scripted("plain")) as agent:
            init_result = await _initialize(agent)
            cache: dict[str, Any] = {}
            await _run(agent, _scripted("plain"), init_result, tmp_path, "hello", cache)
            return cache

    cache = asyncio.run(go())
    start, end = cache["replay"]
    transcript = cache["transcript"]
    assert transcript[start].parsed["method"] == "session/load"
    assert transcript[end - 1].parsed.get("result") == {}  # the load's own response ends the range
