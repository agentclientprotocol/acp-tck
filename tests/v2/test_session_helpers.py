"""Unit tests for the v2 session-surface helpers in `tck.v2.conformance._helpers` (`set_title`,
`session_status`, `quota_status`, `auth_status_updates`, `request_during_turn`) and for the fixture
base behaviour they rely on (`tests/fixtures/agents/v2/_base.py`): the JSON-RPC null id, MCP
`command` rejection, titles, `session/list` order, auth updates and the child-fork rejection. Driven
against the fixture agents and a small scripted agent."""

from __future__ import annotations

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from tck.common.harness import AgentLaunch, AgentProcess, Direction
from tck.v2.conformance._helpers import (
    assert_unknown_session_error,
    auth_status_updates,
    close_session,
    connected_agent,
    drain_quiet,
    list_sessions,
    new_session,
    quota_status,
    request_during_turn,
    request_reply,
    resume_session,
    run_prompt,
    session_info_updates,
    session_status,
    set_title,
    set_title_on_fresh_session,
    stdio_mcp_server,
)
from tck.v2.validation import validate_agent_response

_FIXTURES = Path(__file__).parent.parent / "fixtures" / "agents" / "v2"
_TEXT = [{"type": "text", "text": "hi"}]
_TIMEOUT = 5.0


def _launch(script: str) -> AgentLaunch:
    return AgentLaunch(
        command=[sys.executable, str(_FIXTURES / script)], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT
    )


def _inline(body: str) -> AgentLaunch:
    """An agent made of fixture-base code: `body` runs with `ConformingAgent` imported."""
    script = f"import sys\nsys.path.insert(0, {str(_FIXTURES)!r})\nfrom _base import ConformingAgent\n{body}"
    return AgentLaunch(command=[sys.executable, "-c", script], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT)


def _with_agent(launch: AgentLaunch, body):
    async def go():
        async with connected_agent(launch) as agent:
            return await body(agent)

    return asyncio.run(go())


# --- JSON-RPC null id ---


def test_a_request_with_a_null_id_is_invalid_and_not_dispatched():
    async def body(agent):
        await agent.send_raw('{"jsonrpc":"2.0","id":null,"method":"session/new","params":{"cwd":"/tmp"}}')
        reply = await agent.read_line(timeout=_TIMEOUT)
        late = await drain_quiet(agent, 0.3)
        return reply.parsed, [e for e in late if e.direction is Direction.RECEIVED]

    reply, late = _with_agent(_launch("conforming.py"), body)
    assert reply == {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": reply["error"]["message"]}}
    assert late == []  # no session was created, no second reply


def test_a_null_id_close_is_not_run_and_is_not_a_notification():
    async def body(agent):
        session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        await agent.send_raw(
            json.dumps({"jsonrpc": "2.0", "id": None, "method": "session/close", "params": {"sessionId": session_id}})
        )
        reply = await agent.read_line(timeout=_TIMEOUT)
        turn = await run_prompt(agent, session_id, _TEXT, timeout=_TIMEOUT)  # the session is still live
        return reply.parsed, turn

    reply, turn = _with_agent(_launch("conforming.py"), body)
    assert reply["id"] is None and reply["error"]["code"] == -32600
    assert turn.terminated_by == "idle" and "error" not in turn.response_entry.parsed


# --- MCP stdio command ---


def _new(agent, params: dict[str, Any]):
    return request_reply(agent, "session/new", {"cwd": "/tmp", **params}, timeout=_TIMEOUT)


def test_a_relative_stdio_command_is_invalid_params_and_a_dead_absolute_one_is_accepted(tmp_path):
    advertised = _inline(
        "ConformingAgent(capabilities={'session': {'mcp': {'stdio': {}}}}).run()\n"
    )
    server = stdio_mcp_server(tmp_path / "marker")

    async def body(agent):
        relative = await _new(agent, {"mcpServers": [{**server, "command": "python3"}]})
        dead = await _new(agent, {"mcpServers": [{**server, "command": str(tmp_path / "no-such-server")}]})
        live = await _new(agent, {"mcpServers": [server]})
        return relative, dead, live

    relative, dead, live = _with_agent(advertised, body)
    assert relative.error_code == -32602 and relative.result is None
    assert dead.result is not None and live.result is not None


# --- titles ---


def test_set_title_stores_the_trimmed_title_and_lists_it_with_the_updated_at():
    async def body(agent):
        session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        titled = await set_title(agent, session_id, "  My title  ", timeout=_TIMEOUT, quiet=0.2)
        listed = await list_sessions(agent, timeout=_TIMEOUT)
        return session_id, titled, listed.parsed["result"]["sessions"]

    session_id, titled, sessions = _with_agent(_launch("conforming_full.py"), body)
    assert titled.stored == "My title"
    assert [update["title"] for _index, update in titled.before_response] == ["My title"]
    assert titled.after_response == []
    assert sessions[0]["title"] == "My title" and sessions[0]["sessionId"] == session_id


def test_set_title_unknown_session_is_32002_with_the_session_id():
    async def body(agent):
        return await set_title(agent, "no-such-session", "T", timeout=_TIMEOUT)

    titled = _with_agent(_launch("conforming_full.py"), body)
    assert titled.stored is None
    assert_unknown_session_error(titled.reply.entry, "session/set_title", "no-such-session")


@pytest.mark.parametrize("title", ["", "   ", 5, None])
def test_set_title_empty_after_trimming_or_not_a_string_is_32602(title):
    async def body(agent):
        session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        return await set_title(agent, session_id, title, timeout=_TIMEOUT)

    assert _with_agent(_launch("conforming_full.py"), body).reply.error_code == -32602


def test_set_title_unadvertised_is_32601():
    async def body(agent):
        session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        return await set_title(agent, session_id, "T", timeout=_TIMEOUT)

    assert _with_agent(_launch("conforming.py"), body).reply.error_code == -32601


def test_session_info_updates_collects_only_the_sessions_updates():
    async def body(agent):
        first = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        second = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        await set_title(agent, first, "One", timeout=_TIMEOUT)
        await set_title(agent, second, "Two", timeout=_TIMEOUT)
        return (
            [u["title"] for _i, u in session_info_updates(agent.transcript, first)],
            [u["title"] for _i, u in session_info_updates(agent.transcript, second)],
            session_info_updates(agent.transcript, first, start=len(agent.transcript)),
        )

    assert _with_agent(_launch("conforming_full.py"), body) == (["One"], ["Two"], [])


def test_title_of_a_closed_session_is_kept_listed_and_sent_on_resume(tmp_path):
    async def body(agent):
        session_id = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await close_session(agent, session_id, timeout=_TIMEOUT)
        titled = await set_title(agent, session_id, "Closed", timeout=_TIMEOUT, quiet=0.2)
        listed = (await list_sessions(agent, timeout=_TIMEOUT)).parsed["result"]["sessions"]
        _entry, updates = await resume_session(agent, session_id, tmp_path, timeout=_TIMEOUT)
        return titled, listed, [u.parsed["params"]["update"] for _i, u in updates]

    titled, listed, updates = _with_agent(_launch("conforming_full.py"), body)
    assert titled.stored == "Closed"
    assert titled.updates == []  # nothing is live for a closed session
    assert listed[0]["title"] == "Closed"
    assert [u["title"] for u in updates if u["sessionUpdate"] == "session_info_update"] == ["Closed"]


def test_set_title_on_fresh_session_returns_the_stored_title_and_its_updates():
    async def go():
        return await set_title_on_fresh_session(_launch("conforming_full.py"), Path("/tmp"))

    stored, early, late = asyncio.run(go())
    assert stored.startswith("TCK title ")
    assert [update["title"] for update in early] == [stored] and late == []


# --- session/list order ---


def test_session_list_reports_updated_at_most_recent_activity_first(tmp_path):
    async def body(agent):
        ids = [await new_session(agent, tmp_path, timeout=_TIMEOUT) for _ in range(3)]
        await run_prompt(agent, ids[0], _TEXT, timeout=_TIMEOUT)  # the oldest session is now the newest
        sessions = (await list_sessions(agent, timeout=_TIMEOUT)).parsed["result"]["sessions"]
        return ids, sessions

    ids, sessions = _with_agent(_launch("conforming_full.py"), body)
    assert [s["sessionId"] for s in sessions] == [ids[0], ids[2], ids[1]]
    stamps = [datetime.fromisoformat(s["updatedAt"].replace("Z", "+00:00")) for s in sessions]
    assert stamps == sorted(stamps, reverse=True) and len(set(stamps)) == 3


# --- session/status and quota/status ---


def test_session_status_is_open_saved_or_not_found_without_side_effects(tmp_path):
    async def body(agent):
        session_id = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        live = await session_status(agent, session_id, timeout=_TIMEOUT)
        await close_session(agent, session_id, timeout=_TIMEOUT)
        saved = await session_status(agent, session_id, timeout=_TIMEOUT)
        unknown = await session_status(agent, "no-such-session", timeout=_TIMEOUT)
        again = await session_status(agent, session_id, timeout=_TIMEOUT)  # status did not reopen it
        return live, saved, unknown, again

    live, saved, unknown, again = _with_agent(_launch("conforming_full.py"), body)
    assert live.result == {"status": "open", "state": {"state": "idle"}}
    assert saved.result == {"status": "saved"} and again.result == {"status": "saved"}
    assert validate_agent_response("session/status", live.entry.parsed) == []
    assert validate_agent_response("session/status", saved.entry.parsed) == []
    assert_unknown_session_error(unknown.entry, "session/status", "no-such-session")


def test_status_and_quota_are_32601_when_unadvertised():
    async def body(agent):
        return (
            await session_status(agent, "s", timeout=_TIMEOUT),
            await quota_status(agent, timeout=_TIMEOUT),
        )

    status, quota = _with_agent(_launch("conforming.py"), body)
    assert status.error_code == quota.error_code == -32601


def test_quota_status_answers_a_valid_snapshot():
    async def body(agent):
        return await quota_status(agent, timeout=_TIMEOUT)

    reply = _with_agent(_launch("conforming_full.py"), body)
    assert reply.result is not None and reply.result["pools"]
    assert validate_agent_response("quota/status", reply.entry.parsed) == []


# --- auth/status_update ---


def _auth_agent(*, require_auth: bool, advertise_status: bool) -> AgentLaunch:
    capabilities = {"auth": {"status": {}}} if advertise_status else {}
    return _inline(
        "ConformingAgent(\n"
        f"    capabilities={capabilities!r},\n"
        "    auth_methods=[{'methodId': 'tck', 'type': 'agent', 'name': 'TCK'}],\n"
        f"    require_auth={require_auth},\n"
        ").run()\n"
    )


def _auth_session(launch: AgentLaunch):
    async def body(agent):
        for method, params in (
            ("auth/login", {"methodId": "tck"}),
            ("auth/login", {"methodId": "tck"}),  # no change: no update
            ("auth/status", {}),
            ("auth/logout", {}),
            ("auth/login", {"methodId": "tck"}),
        ):
            await request_reply(agent, method, params, timeout=_TIMEOUT)
        await drain_quiet(agent, 0.3)
        return auth_status_updates(agent.transcript)

    return _with_agent(launch, body)


def test_auth_status_update_follows_each_change_and_never_repeats():
    updates = _auth_session(_auth_agent(require_auth=True, advertise_status=True))
    assert [u.params["state"] for u in updates] == ["authenticated", "unauthenticated", "authenticated"]
    assert updates[0].params["accounts"] == [{"label": "TCK", "active": True}]
    assert all(a.snapshot != b.snapshot for a, b in zip(updates, updates[1:]))


def test_auth_status_update_is_not_sent_without_the_capability():
    assert _auth_session(_auth_agent(require_auth=True, advertise_status=False)) == []


def test_auth_status_updates_skip_requests_and_other_methods_and_honour_start():
    async def body(agent):
        await request_reply(agent, "auth/login", {"methodId": "tck"}, timeout=_TIMEOUT)
        await drain_quiet(agent, 0.2)
        return auth_status_updates(agent.transcript), auth_status_updates(agent.transcript, start=len(agent.transcript))

    everything, later = _with_agent(_auth_agent(require_auth=False, advertise_status=True), body)
    assert [u.params["state"] for u in everything] == ["authenticated"] and later == []


# --- child sessions are never forked ---


def test_a_child_session_cannot_be_forked_but_an_ordinary_one_can(tmp_path):
    launch = _inline(
        "from cancellable_subagent import CancellableSubagentAgent\n"
        "CancellableSubagentAgent(capabilities={'session': {'fork': {}}}).run()\n"
    )

    async def body(agent):
        session_id = await new_session(agent, tmp_path, timeout=_TIMEOUT)
        await run_prompt(agent, session_id, [{"type": "text", "text": "__hang__"}], on_cancel=True, timeout=_TIMEOUT)
        child = f"{session_id}-child-a"
        child_fork = await request_reply(
            agent, "session/fork", {"sessionId": child, "cwd": str(tmp_path)}, timeout=_TIMEOUT
        )
        ordinary = await request_reply(
            agent, "session/fork", {"sessionId": session_id, "cwd": str(tmp_path)}, timeout=_TIMEOUT
        )
        return child_fork, ordinary

    child_fork, ordinary = _with_agent(launch, body)
    assert child_fork.error_code == -32602
    assert ordinary.result is not None


# --- request_during_turn, against a scripted agent ---

_SCRIPT = r"""
import json, sys
def out(m):
    sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
def update(u):
    out({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s1", "update": u}})
mode = sys.argv[1]
for line in sys.stdin:
    m = json.loads(line)
    method, mid = m.get("method"), m.get("id")
    if method == "initialize":
        out({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": 2, "capabilities": {"session": {"title": {}}}}})
    elif method == "session/new":
        out({"jsonrpc": "2.0", "id": mid, "result": {"sessionId": "s1"}})
    elif method == "session/prompt":
        out({"jsonrpc": "2.0", "id": mid, "result": {"messageId": "m1"}})
        update({"sessionUpdate": "state_update", "state": "running"})
        if mode == "slow_turn":  # the request arrives, and is answered, before the turn ends
            asked = json.loads(sys.stdin.readline())
            out({"jsonrpc": "2.0", "id": asked["id"], "result": {"title": asked["params"]["title"]}})
        if mode == "hang":  # ends only on session/cancel, the request is answered meanwhile
            asked = json.loads(sys.stdin.readline())
            out({"jsonrpc": "2.0", "id": asked["id"], "result": {"title": asked["params"]["title"]}})
            for line in sys.stdin:
                if json.loads(line).get("method") == "session/cancel":
                    break
        update({"sessionUpdate": "state_update", "state": "idle", "stopReason": "cancelled" if mode == "hang" else "end_turn"})
        if mode == "ask_after_turn":
            out({"jsonrpc": "2.0", "id": "perm-1", "method": "session/request_permission",
                 "params": {"sessionId": "s1", "title": "t",
                            "options": [{"optionId": "ok", "name": "ok", "kind": "allow_once"}]}})
"""


def _scripted(mode: str) -> AgentLaunch:
    return AgentLaunch(
        command=[sys.executable, "-c", _SCRIPT, mode], startup_timeout=_TIMEOUT, default_timeout=_TIMEOUT
    )


def _mid_turn(mode: str, **kwargs: Any):
    async def go():
        async with connected_agent(_scripted(mode)) as agent:
            session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
            result = await request_during_turn(
                agent,
                session_id,
                _TEXT,
                "session/set_title",
                {"sessionId": session_id, "title": "Mid turn"},
                timeout=_TIMEOUT,
                quiet=0.2,
                **kwargs,
            )
            return agent, result

    return asyncio.run(go())


def test_request_during_turn_reports_a_request_answered_before_the_turn_ended():
    _agent, result = _mid_turn("slow_turn")
    assert result.request_index is not None
    assert result.reply is not None and result.reply.result == {"title": "Mid turn"}
    assert result.landed_mid_turn
    assert result.turn.stop_reason == "end_turn"


def test_request_during_turn_with_cancel_lands_in_a_turn_that_only_cancel_ends():
    _agent, result = _mid_turn("hang", cancel=True)
    assert result.reply is not None and result.reply.result == {"title": "Mid turn"}
    assert result.landed_mid_turn
    assert result.turn.stop_reason == "cancelled" and result.turn.cancelled_at_index is not None


def test_request_during_turn_keeps_answering_agent_requests_in_the_drain():
    agent, result = _mid_turn("ask_after_turn")
    answered = [
        e.parsed
        for e in agent.transcript
        if e.direction is Direction.SENT and isinstance(e.parsed, dict) and e.parsed.get("id") == "perm-1"
    ]
    assert len(answered) == 1 and answered[0]["result"]["outcome"] == {"outcome": "selected", "optionId": "ok"}
    assert result.request_index is None and result.reply is None  # the turn ended before the trigger
    assert not result.landed_mid_turn


def test_request_during_turn_on_a_fixture_that_ends_at_once_reports_the_request_not_landed():
    async def body(agent):
        session_id = await new_session(agent, "/tmp", timeout=_TIMEOUT)
        return await request_during_turn(
            agent,
            session_id,
            _TEXT,
            "session/set_title",
            {"sessionId": session_id, "title": "T"},
            timeout=_TIMEOUT,
        )

    result = _with_agent(_launch("conforming_full.py"), body)
    # A short fixture turn either ends before the trigger or answers the request inside it;
    # either way the helper reports a consistent outcome.
    assert (result.request_index is None) == (result.reply is None)
    if result.reply is not None:
        assert result.reply.result == {"title": "T"}


def test_item_cancels_name_an_announced_child_without_items_as_a_known_session():
    """error.mdx:62: a child announced with `subagent_update` is not an unknown session, so an item
    id the agent does not hold is `-32602`, while a session it never heard of is `-32002`."""
    launch = _inline("agent = ConformingAgent(cancellable_work=True)\nagent._child_sessions.add('child-1')\nagent.run()\n")

    async def body(agent):
        return {
            (method, session): (await request_reply(agent, method, {"sessionId": session, id_field: "nope"}, timeout=_TIMEOUT)).error_code
            for method, id_field in (("tool_call/cancel", "toolCallId"), ("terminal/cancel", "terminalId"))
            for session in ("child-1", "never-heard-of")
        }

    codes = _with_agent(launch, body)
    assert codes == {
        ("tool_call/cancel", "child-1"): -32602,
        ("tool_call/cancel", "never-heard-of"): -32002,
        ("terminal/cancel", "child-1"): -32602,
        ("terminal/cancel", "never-heard-of"): -32002,
    }
