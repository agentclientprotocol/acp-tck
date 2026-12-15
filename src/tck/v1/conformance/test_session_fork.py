"""`session/fork` (ACP-FORK-001..004, 006, 007; ACP-FORK-005 is judged in `test_cursors.py`).

The probes of `ACP-FORK-001..004` fork an idle session the TCK created on the same connection, with the
source's own `cwd`, `mcpServers: []` and no optional fields, so none of the grounds an agent may reject a fork on
(`docs/protocol/v1/draft/session-fork.mdx:123,129-130`) applies. `ACP-FORK-001` and `ACP-FORK-002` fork
after one completed prompt turn. Every test is gated on `agentCapabilities.sessionCapabilities.fork`
with `@pytest.mark.capability(...)`, ADVISORY `ACP-FORK-003`/`004` included (a client MUST NOT call
`session/fork` otherwise, `docs/protocol/v1/draft/session-fork.mdx:57`).

A `-32000` answer (authentication required) SKIPs. For the CAPABILITY rows the SKIP carries
`AUTH-GATED:` when `skip_if_auth_required` does; for the ADVISORY `ACP-FORK-003` it never does, since an
ADVISORY row must not block the verdict.

`ACP-FORK-006` and `ACP-FORK-007` replay a session with `session/load` and judge the text of the user
messages it replays: the TCK sends prompts with text of its own, so a replay is compared by that text
(message IDs may differ in a fork, `docs/protocol/v1/draft/session-fork.mdx:99`). The agent need not
report a prompt as a session update (`docs/protocol/v1/draft/prompt-turn.mdx:659`), so a replay that
lacks the prompt it is compared against SKIPs instead of failing. Both are CAPABILITY rows gated on
`fork`, and SKIP without `loadSession`. A `-32000` answer SKIPs with `AUTH-GATED:` for them, as for
the other CAPABILITY rows. `ACP-FORK-007` forks at a cursor announced to a client that advertised
`clientCapabilities.session.cursors`.

A fork at a fabricated `cursorId` belongs to the cursor rows (`ACP-CURSOR-003`).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest

from tck.common.plugin import capability_is_supported
from tck.v1.protocol import AUTHENTICATION_REQUIRED, RESOURCE_NOT_FOUND, STOP_REASONS
from tck.v1.validation import validate_agent_response

from ._helpers import (
    Reply,
    announced_cursors,
    connected_agent,
    fork_session,
    new_session,
    replay_user_text,
    request_reply,
    run_prompt,
    skip_if_auth_required,
    skip_if_version_mismatch,
)
from .test_cursors import end_cursors

_UNKNOWN_SOURCE_ID = "tck-never-created-session"


async def _completed_turn(agent: Any, session_id: str, text: str, *, timeout: float) -> int:
    """Run one prompt turn with `text` and return the transcript index of its response. SKIPs when the
    turn does not end with a result: the prompt rows judge that."""
    turn = await run_prompt(agent, session_id, [{"type": "text", "text": text}], timeout=timeout)
    skip_if_auth_required(turn.response_entry, "session/prompt")
    message = turn.response_entry.parsed
    if not (isinstance(message, dict) and isinstance(message.get("result"), dict)):
        pytest.skip(
            f"prerequisite not met: the prompt turn on session {session_id!r} did not succeed "
            f"(see ACP-PROMPT-001): {turn.response_entry.text!r}"
        )
    return _index_of(agent.transcript, turn.response_entry)


def _index_of(transcript: list, entry: Any) -> int:
    return next(index for index, candidate in enumerate(transcript) if candidate is entry)


async def _source_after_one_turn(agent: Any, cwd: Path, *, timeout: float) -> str:
    """A session of this connection that has completed one prompt turn, idle again."""
    session_id = await new_session(agent, cwd, timeout=timeout)
    await _completed_turn(agent, session_id, "hello", timeout=timeout)
    return session_id


def _forked_session_id(reply: Reply, label: str) -> str:
    """The `sessionId` of a successful `session/fork` reply, else an `AssertionError` that names
    what was wrong."""
    message = reply.entry.parsed
    error = reply.error
    assert reply.result is not None, (
        f"session/fork without a cursorId ({label}) must succeed (an agent MUST NOT reject it only "
        f"because it has no cursorId), but got "
        + (f"error {error.get('code')!r}: " if error is not None else "no result: ")
        + f"{reply.entry.text!r}"
    )
    issues = validate_agent_response("session/fork", message)
    assert not issues, f"session/fork response ({label}) failed schema validation: {issues!r}"
    forked = reply.result.get("sessionId")
    assert isinstance(forked, str) and forked, f"session/fork response ({label}) has no sessionId: {reply.result!r}"
    return forked


# --- ACP-FORK-001, ACP-FORK-002: the fork succeeds and is active ---


@pytest.mark.requirement("ACP-FORK-001")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_fork_without_cursor_id_succeeds(agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-001. A fork of the idle source session, with `cursorId` omitted and then with an explicit
    `null`, answers a schema-valid result whose `sessionId` is a new, non-empty string. Any error
    FAILs; `-32000` SKIPs."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        source = await _source_after_one_turn(agent, tmp_path, timeout=timeout)
        seen = {source}
        for label, kwargs in (("cursorId omitted", {}), ("cursorId null", {"cursor_id": None})):
            reply = await fork_session(agent, source, tmp_path, timeout=timeout, **kwargs)
            skip_if_auth_required(reply.entry, "session/fork")
            forked = _forked_session_id(reply, label)
            assert forked not in seen, (
                f"session/fork ({label}) returned sessionId {forked!r}, which the agent already issued "
                f"(the source or an earlier fork): a fork is a new session"
            )
            seen.add(forked)


@pytest.mark.requirement("ACP-FORK-002")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_forked_session_is_active_and_can_be_prompted(agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-002. The forked session takes a `session/prompt` at once, with no `session/load` or
    `session/resume` first: the turn ends with a schema-valid `StopReason`, not `-32002` (nor any other
    error). SKIPs when the fork does not succeed (ACP-FORK-001 judges that)."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        source = await _source_after_one_turn(agent, tmp_path, timeout=timeout)
        reply = await fork_session(agent, source, tmp_path, timeout=timeout)
        skip_if_auth_required(reply.entry, "session/fork")
        forked = reply.result.get("sessionId") if reply.result is not None else None
        if not isinstance(forked, str) or not forked:
            pytest.skip(f"prerequisite not met: session/fork did not succeed (see ACP-FORK-001): {reply.entry.text!r}")
        turn = await run_prompt(agent, forked, [{"type": "text", "text": "hello"}], timeout=timeout)
        skip_if_auth_required(turn.response_entry, "session/prompt")
        message = turn.response_entry.parsed
        reply_error = message.get("error") if isinstance(message, dict) else None
        if isinstance(reply_error, dict):
            raise AssertionError(
                f"session/prompt on the forked session {forked!r} failed with code {reply_error.get('code')!r}"
                + (" (the fork is not active)" if reply_error.get("code") == RESOURCE_NOT_FOUND else "")
                + f", but a session is active once session/fork responds: {turn.response_entry.text!r}"
            )
        assert isinstance(message, dict) and isinstance(message.get("result"), dict), (
            f"session/prompt on the forked session {forked!r} did not return a result: {turn.response_entry.text!r}"
        )
        stop_reason = message["result"].get("stopReason")
        assert stop_reason in STOP_REASONS, f"invalid stopReason on the forked session: {stop_reason!r}"
        issues = validate_agent_response("session/prompt", message)
        assert not issues, f"session/prompt response on the forked session failed schema validation: {issues!r}"


# --- ACP-FORK-003: unknown source ---


@pytest.mark.requirement("ACP-FORK-003")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_fork_of_unknown_session_gets_resource_not_found(agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-003 (ADVISORY). A `session/fork` of a `sessionId` the agent never issued gets `-32002` with
    `data.sessionId` set to that id. The code and the data are reported together. No session is created
    first: the source is fabricated either way."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    async with connected_agent(agent_launch) as agent:
        reply = await fork_session(agent, _UNKNOWN_SOURCE_ID, tmp_path, timeout=agent_launch.default_timeout)
        if reply.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("session/fork returned -32000 (authentication required)")
        error = reply.error
        assert error is not None, (
            f"session/fork of an unknown session should fail with -32002 and "
            f"data.sessionId={_UNKNOWN_SOURCE_ID!r}, but did not return an error: {reply.entry.text!r}"
        )
        problems = []
        if error.get("code") != RESOURCE_NOT_FOUND:
            problems.append(f"expected code -32002, got {error.get('code')!r}")
        data = reply.error_data
        if not isinstance(data, dict):
            problems.append(f"expected error.data to be an object with sessionId, got {data!r}")
        elif data.get("sessionId") != _UNKNOWN_SOURCE_ID:
            problems.append(f"expected data.sessionId={_UNKNOWN_SOURCE_ID!r}, got {data.get('sessionId')!r}")
        assert not problems, f"session/fork of an unknown session: {'; '.join(problems)} ({reply.entry.text!r})"


# --- ACP-FORK-004: loadSession alongside fork ---


@pytest.mark.requirement("ACP-FORK-004")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
def test_fork_comes_with_load_session(agent_initialize_result):
    """ACP-FORK-004 (ADVISORY). An agent that advertises `sessionCapabilities.fork` also advertises
    `loadSession: true`: `session/resume` does not replay the copied history, so `session/load` is the
    only way a client can show it. Judged on the cached `initialize` result."""
    init_result = agent_initialize_result.result
    assert init_result is not None
    skip_if_version_mismatch(init_result)
    assert capability_is_supported(init_result, "agentCapabilities.loadSession", boolean=True), (
        "the agent advertises sessionCapabilities.fork but not loadSession: true, so a client cannot "
        "replay the forked session's copied history (session/resume does not replay it)"
    )


# --- ACP-FORK-006, ACP-FORK-007: what a fork leaves unchanged and what it copies ---


def _skip_without_load_session(init_result: dict[str, Any] | None) -> None:
    if init_result is None or not capability_is_supported(init_result, "agentCapabilities.loadSession", boolean=True):
        pytest.skip("agentCapabilities.loadSession is not advertised: the history cannot be replayed to compare")


def _unique_text(label: str) -> str:
    return f"tck fork probe {label} {uuid.uuid4().hex[:12]}"


def _forked_or_skip(reply: Reply) -> str:
    """The `sessionId` of a successful `session/fork` reply, else SKIP (ACP-FORK-001 judges a failing fork)."""
    skip_if_auth_required(reply.entry, "session/fork")
    forked = reply.result.get("sessionId") if reply.result is not None else None
    if not isinstance(forked, str) or not forked:
        pytest.skip(f"prerequisite not met: session/fork did not succeed (see ACP-FORK-001): {reply.entry.text!r}")
    return forked


async def _replayed_user_text(agent: Any, session_id: str, cwd: Path, *, timeout: float) -> list[str]:
    """`session/load` of `session_id`, answered by a result, and the text of each user message it replayed.
    SKIPs when the load does not succeed (ACP-LOAD-001 judges that)."""
    start = len(agent.transcript)
    reply = await request_reply(
        agent, "session/load", {"sessionId": session_id, "cwd": str(cwd), "mcpServers": []}, timeout=timeout
    )
    skip_if_auth_required(reply.entry, "session/load")
    if reply.result is None:
        pytest.skip(
            f"prerequisite not met: session/load of {session_id!r} did not succeed (see ACP-LOAD-001): "
            f"{reply.entry.text!r}"
        )
    return replay_user_text(agent.transcript, (start, _index_of(agent.transcript, reply.entry)), session_id)


@pytest.mark.requirement("ACP-FORK-006")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_fork_leaves_the_source_session_unchanged(agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-006. After one turn on the source (text A), a fork without a cursor takes a prompt of its
    own (text B); a full `session/load` of the source then replays A and not B. SKIPs without `loadSession`,
    when the fork, its prompt turn or the load does not succeed, and when the replay lacks A (the agent need
    not report a prompt, so there is no control that a replay shows prompts)."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    _skip_without_load_session(init_result)
    timeout = agent_launch.default_timeout
    source_text, fork_text = _unique_text("source"), _unique_text("fork")
    async with connected_agent(agent_launch) as agent:
        source = await new_session(agent, tmp_path, timeout=timeout)
        await _completed_turn(agent, source, source_text, timeout=timeout)
        forked = _forked_or_skip(await fork_session(agent, source, tmp_path, timeout=timeout))
        await _completed_turn(agent, forked, fork_text, timeout=timeout)
        replayed = await _replayed_user_text(agent, source, tmp_path, timeout=timeout)
        if not any(source_text in text for text in replayed):
            pytest.skip(
                "the source's replay does not contain its own prompt (the agent need not report a prompt "
                f"as a session update): nothing to compare, replayed user messages {replayed!r}"
            )
        assert not any(fork_text in text for text in replayed), (
            f"the prompt {fork_text!r} was sent to the fork {forked!r} only, but the replay of the source "
            f"session {source!r} contains it: session/fork changed the source session "
            f"(replayed user messages {replayed!r})"
        )


@pytest.mark.requirement("ACP-FORK-007")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_fork_at_a_cursor_keeps_its_fork_point(agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-007. Two turns on the source (texts A and B), on a connection that advertised
    `session.cursors`: a fork at the cursor announced at the end of turn 1 (`end_cursors`) replays A and
    not B. SKIPs without `loadSession`, without a fork-capable end cursor after turn 1 (or one that no
    longer advertises `fork` when used), when the fork or the load does not succeed, and when the replay
    lacks A (the agent need not report a prompt)."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    _skip_without_load_session(init_result)
    timeout = agent_launch.default_timeout
    first_text, second_text = _unique_text("first"), _unique_text("second")
    async with connected_agent(agent_launch, client_capabilities={"session": {"cursors": {}}}) as agent:
        source = await new_session(agent, tmp_path, timeout=timeout)
        first_end = await _completed_turn(agent, source, first_text, timeout=timeout)
        cursors = end_cursors(agent.transcript, source, (0, first_end))
        if not cursors:
            pytest.skip(
                "the agent announced no fork-capable cursor `after` the last entity before the first turn's response"
            )
        await _completed_turn(agent, source, second_text, timeout=timeout)
        cursor = cursors[0]
        current = {known.cursor_id: known for known in announced_cursors(agent.transcript, source)}
        if not current[cursor.cursor_id].can_fork:
            pytest.skip(f"cursor {cursor.cursor_id!r} no longer advertises `capabilities.fork`")
        forked = _forked_or_skip(
            await fork_session(agent, source, tmp_path, timeout=timeout, cursor_id=cursor.cursor_id)
        )
        replayed = await _replayed_user_text(agent, forked, tmp_path, timeout=timeout)
        if not any(first_text in text for text in replayed):
            pytest.skip(
                "the fork's replay does not contain the first prompt (the agent need not report a prompt "
                f"as a session update): nothing to compare, replayed user messages {replayed!r}"
            )
        assert not any(second_text in text for text in replayed), (
            f"the fork {forked!r} was made at cursor {cursor.cursor_id!r}, announced at the end of the first "
            f"turn, but its replay contains the second turn's prompt {second_text!r}: the fork point moved "
            f"(replayed user messages {replayed!r})"
        )
