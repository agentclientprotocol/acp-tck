"""Shared helpers for the v2 conformance suite.

`connected_agent()`/`new_session()`/`skip_if_version_mismatch()` are the basic connection/session
helpers. `run_prompt()`/`PromptTurn`/`cancel_race_peek()` are the v2 mock-client prompt driver,
the v2 counterpart of `tck.v1.conformance._helpers`'s same-named machinery -- deliberately a
separate, non-shared implementation, because the v2 turn-end contract is fundamentally
different: v1's `session/prompt` response *is* the turn result (carries `stopReason`); v2's
response is only an acceptance receipt (`{messageId}`) sent at insertion time, and the turn's
end is learned solely from a `session/update` `state_update {state: "idle"}` notification.

`skip_if_auth_gated()` is the v2 twin of v1's same-named helper, wired into `new_session()`.

The session-management wire helpers (`resume_session`, `list_sessions`, `close_session`,
`delete_session`, `set_config_option`) and `obtain_resumable_session` address a hard problem:
there is no spec-guaranteed way for a black-box client to obtain a session id it is entitled to
`session/resume`. It tries, in order: (1) resuming the session just created on
this connection; (3) `session/list` then resuming its first entry; (2) `session/close` then
resume -- recording every route's error -- and raises `pytest.skip.Exception` with all three
recorded errors if none succeeds, *unless* `session/resume` itself answered `-32601` (Method not
found) on any attempt, which is instead surfaced as a hard failure (the method is
baseline-mandatory once `capabilities.session` is advertised at all, so `-32601` is
unambiguously non-conformant, never just "this particular id didn't work").
"""

from __future__ import annotations

import asyncio
import contextlib
import copy
import json
import re
import sys
import uuid
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, AsyncIterator, Awaitable, Callable, Iterator, Literal

import pytest

from tck.common.harness import (
    AgentExited,
    AgentLaunch,
    AgentProcess,
    AgentTimeout,
    Direction,
    TranscriptEntry,
)
from tck.common.plugin import (
    auth_skip,
    current_auth_method_id,
    current_initialize_auth_methods,
    record_test_property,
    register_active_process,
    skip_if_login_times_out,
)

from .. import SPEC
from ..protocol import (
    AUTHENTICATION_REQUIRED,
    INTERNAL_ERROR,
    INVALID_PARAMS,
    METHOD_NOT_FOUND,
    PROTOCOL_VERSION,
    RESOURCE_NOT_FOUND,
    STOP_REASONS,
    is_valid_open_enum_value,
)


_MCP_STUB = Path(__file__).with_name("_mcp_stub.py")


def stdio_mcp_server(marker: Path, env: list[dict] | None = None) -> dict[str, Any]:
    """A stdio `McpServer` entry for the TCK's stub server (`_mcp_stub.py`), which writes `marker`
    when an agent connects to it. `command` must be an absolute path, which `sys.executable` is."""
    return {
        "type": "stdio",
        "name": "acp-tck-stub",
        "command": sys.executable,
        "args": [str(_MCP_STUB), str(marker)],
        "env": env or [],
    }


@contextlib.asynccontextmanager
async def connected_agent(
    launch: AgentLaunch,
    *,
    handshake: bool = True,
    capabilities: dict[str, Any] | None = None,
) -> AsyncIterator[AgentProcess]:
    """Spawn a fresh `AgentProcess` for `launch`, optionally perform an `initialize` handshake,
    yield it, and always close it. Mirrors `tck.v1.conformance._helpers.connected_agent`.

    Registers the process with the plugin's failure-diagnostics tracker (`tck.common.plugin`) so
    a test failure attaches its transcript and stderr to the pytest report.

    When `handshake` is true and `--tck-auth-method` was given (`current_auth_method_id()`), an
    `auth/login` call for that method id is sent right after `initialize` -- v2's renamed
    counterpart of v1's `authenticate` (same `{"methodId": ...}` params shape,
    `schema/v2/schema.unstable.json#/$defs/LoginAuthRequest`). As in v1, a failing `auth/login` here is
    not itself a conformance assertion -- it means the TCK cannot exercise anything
    session-dependent against this agent with the given `--auth-method`, so the test SKIPs with
    a clear reason instead of raising. A login that never answers (it may be interactive and
    pending) SKIPs with `AUTH-GATED:` too, see `skip_if_login_times_out`.
    """
    async with AgentProcess(launch) as agent:
        register_active_process(agent)
        if handshake:
            params = SPEC.initialize_params()
            if capabilities is not None:
                params = {**params, "capabilities": capabilities}
            req_id = await agent.send_request("initialize", params)
            await agent.wait_for_response(req_id, timeout=launch.startup_timeout)
            await login_if_needed(agent, timeout=launch.startup_timeout)
        yield agent


def validate_login_method_id(auth_methods: list[Any], method_id: str) -> dict[str, Any]:
    """Return the `authMethods` entry matching `method_id`, or `pytest.skip(...)` with an
    `AUTH-GATED:` reason if the id is not among `auth_methods` at all, or names a
    `type: "terminal"` entry -- two client MUST NOTs the TCK holds itself to just as strictly as
    it holds the agent under test to its own: sending `auth/login` with a `terminal` `methodId`,
    or with a `methodId` the agent did not advertise, are both client MUST-NOTs (V13). Callers
    that already know `auth_methods` is non-empty (see `login_if_needed`'s own empty-list no-op,
    must-NOT #7) call this right before actually sending `auth/login`.
    """
    matching = next(
        (m for m in auth_methods if isinstance(m, dict) and m.get("methodId") == method_id),
        None,
    )
    if matching is None:
        advertised = [m.get("methodId") for m in auth_methods if isinstance(m, dict)]
        auth_skip(
            f"--auth-method {method_id!r} is not among this agent's advertised "
            f"authMethods {advertised!r} -- the TCK will not send auth/login with an "
            "unadvertised methodId (client MUST NOT, V13)"
        )
    if matching.get("type") == "terminal":
        auth_skip(
            f"--auth-method {method_id!r} names a type: 'terminal' authMethods "
            "entry -- the TCK will not send auth/login for it (client MUST NOT, V13); terminal "
            "auth is an out-of-band, client-side relaunch flow the TCK cannot drive"
        )
    return matching


async def login_if_needed(agent: AgentProcess, *, timeout: float | None = None) -> None:
    """Send `auth/login` for `current_auth_method_id()` (`--auth-method`) if one was configured,
    on a connection that is past its own `initialize` response.

    `connected_agent(..., handshake=True)` (the default) already calls this right after its own
    `initialize`; this standalone entry point exists for the several tests that instead perform a
    *manual* `initialize` on a `handshake=False` connection -- e.g. to control
    `skip_if_version_mismatch` themselves (`test_transport.py`, `test_batch.py`,
    `test_session_config.py`, `test_initialize.py`'s ACP-SCHEMA-001 full-exchange test) -- and
    then go on to call `session/new`: without an explicit login step on *that* connection, an
    agent gated behind authentication (e.g. `gated_by_auth.py`) still answers `session/new` with
    `-32000` even though a valid `--auth-method` was given, and `skip_if_auth_gated`'s excuse for
    `-32000` only applies when `current_auth_method_id() is None` -- so the test would fail for
    real instead of either succeeding or SKIPping with a clear reason.

    No-op when no `--auth-method` was given (`current_auth_method_id() is None`), and also when
    the agent's own `initialize` advertised no `authMethods` at all -- the TCK must not send
    `auth/login` in that situation regardless of what `--auth-method` says (must-NOT #7).
    SKIPs -- with an `AUTH-GATED:` reason, via `validate_login_method_id`
    -- if the configured id is not among the advertised `authMethods`, or names a `type:
    "terminal"` entry (must-NOT #12/#13); also SKIPs -- not fails -- if `auth/login` itself does
    not succeed, mirroring `connected_agent`'s own embedded login: a failing login means the TCK
    cannot exercise anything session-dependent against this agent with the given `--auth-method`,
    not that the caller's own requirement failed.
    """
    method_id = current_auth_method_id()
    if method_id is None:
        return
    auth_methods = current_initialize_auth_methods()
    if not auth_methods:
        # V9/must-NOT #7: the client MUST NOT call `auth/login` (or `auth/logout`) at all when
        # `authMethods` is empty -- the agent's response to a call the spec forbids is undefined.
        # Proceed unauthenticated rather than violate that MUST NOT just because a
        # (now-irrelevant) `--auth-method` id was supplied on the command line.
        return
    validate_login_method_id(auth_methods, method_id)
    auth_id = await agent.send_request("auth/login", {"methodId": method_id})
    with skip_if_login_times_out("auth/login", method_id, timeout):
        auth_entry = await agent.wait_for_response(auth_id, timeout=timeout)
    auth_msg = auth_entry.parsed
    if not (isinstance(auth_msg, dict) and isinstance(auth_msg.get("result"), dict)):
        detail = (auth_msg.get("error") if isinstance(auth_msg, dict) else None) or auth_entry.text
        auth_skip(
            f"auth/login with methodId={method_id!r} failed: {detail!r} "
            "-- check --tck-auth-method"
        )


def skip_if_auth_gated_msg(msg: Any, method: str = "session/new") -> None:
    """Message-shaped core of `skip_if_auth_gated()` below -- operates on an already-parsed
    JSON-RPC response object (`{"error": {...}}` or `{"result": {...}}`) rather than a
    `TranscriptEntry`, so a caller that pulls a `session/new` reply out of something other than a
    single top-level response can still route it through the same auth-gate check
    `new_session()` uses.

    Skips the current test, with a message pointing at `--auth-method`, if `msg` is the
    `AUTHENTICATION_REQUIRED` (`-32000`) error. v2 twin of
    `tck.v1.conformance._helpers.skip_if_auth_gated`.

    v2 never requires an agent to gate `session/new` behind authentication (`-32000` there is
    still only a MAY, same as v1), so this is not itself a conformance failure; but it does mean
    the TCK cannot exercise session-dependent
    requirements against this agent unless the harness operator supplies a valid
    `--auth-method <id>`. The message is prefixed with the literal marker string `AUTH-GATED:`
    so `tck.common.plugin` can detect this specific reason (as opposed to an ordinary
    capability-not-advertised skip) and set `Verdict.blocked_by_auth`. A test that binds only
    ADVISORY rows gets the same reason without the marker (`auth_gate_prefix`).

    Only excuses the `-32000` when the cached `initialize` result actually advertised at least
    one `authMethods` entry (the `ACP-AUTH-005` rule) -- an agent
    that advertises none and still returns `-32000` has no defined remedy; this is left as an
    ordinary, un-excused failure of whatever the caller was asserting, not something the TCK can
    route around.
    """
    if not (
        isinstance(msg, dict)
        and isinstance(msg.get("error"), dict)
        and msg["error"].get("code") == AUTHENTICATION_REQUIRED
        and current_auth_method_id() is None
    ):
        return
    if not current_initialize_auth_methods():
        return  # no advertised authMethods -- not excusable, let the caller's own assert fail
    auth_skip(
        f"{method} returned -32000 (authentication required) and no "
        "--auth-method was given; pass --auth-method <id> (one of the ids advertised in "
        "initialize's authMethods) to test session-dependent requirements against this agent"
    )


def skip_if_auth_gated(entry: TranscriptEntry, method: str = "session/new") -> None:
    """Skip the current test, with a message pointing at `--auth-method`, if `entry` (a
    `session/new` response, or the answer to `method`) is the `AUTHENTICATION_REQUIRED` (`-32000`) error. See
    `skip_if_auth_gated_msg()` above for the full rationale; this is a thin `TranscriptEntry`
    adapter over it for the common single-response case."""
    skip_if_auth_gated_msg(entry.parsed, method)


def skip_if_auth_required_msg(msg: Any, method: str) -> None:
    """Message-shaped core of `skip_if_auth_required()` below, for a response already parsed out of
    its `TranscriptEntry`."""
    error = msg.get("error") if isinstance(msg, dict) else None
    if isinstance(error, dict) and error.get("code") == AUTHENTICATION_REQUIRED:
        skip_if_auth_gated_msg(msg, method)
        pytest.skip(f"{method} returned -32000 (authentication required)")


def skip_if_auth_required(entry: TranscriptEntry, method: str) -> None:
    """SKIP when `entry` (the answer to `method`) is the `-32000` (authentication required) error:
    nothing was judged. Marks the SKIP `AUTH-GATED:` when `skip_if_auth_gated` does (see
    `auth_gate_prefix`)."""
    skip_if_auth_required_msg(entry.parsed, method)


async def new_session_result(
    agent: AgentProcess, cwd: Any, *, timeout: float | None = None
) -> dict[str, Any]:
    """Send `session/new` for `cwd` and return the whole result object (`sessionId` plus any
    `configOptions`/`availableCommands`).

    Unlike v1's `new_session`, `mcpServers` is omitted entirely rather than sent as an empty
    list -- v2's `session/new` params require only `cwd` (`schema/v2/schema.unstable.json#/$defs/NewSessionRequest/required`,
    `mcpServers` optional), and omitting it avoids the MCP-capability check.

    SKIPs (via `skip_if_auth_gated`) rather than failing when the agent requires authentication
    and no `--auth-method` was configured.
    """
    req_id = await agent.send_request("session/new", {"cwd": str(cwd)})
    entry = await agent.wait_for_response(req_id, timeout=timeout)
    skip_if_auth_gated(entry)
    msg = entry.parsed
    assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
        f"session/new did not return a result object: {entry.text!r}"
    )
    session_id = msg["result"].get("sessionId")
    assert isinstance(session_id, str) and session_id, (
        f"session/new result.sessionId must be a non-empty string, got {session_id!r}"
    )
    return msg["result"]


async def new_session(agent: AgentProcess, cwd: Any, *, timeout: float | None = None) -> str:
    """`new_session_result`'s `sessionId`."""
    return (await new_session_result(agent, cwd, timeout=timeout))["sessionId"]


# `resume_session(replay_from=JSON_NULL)` sends an explicit `"replayFrom": null`; `None` omits it.
JSON_NULL: Any = object()


async def resume_session(
    agent: AgentProcess,
    session_id: str,
    cwd: Any,
    *,
    replay_from: Any = None,
    additional_directories: list[str] | None = None,
    mcp_servers: list[dict[str, Any]] | None = None,
    system_prompt: dict[str, Any] | None = None,
    timeout: float | None = None,
    skip_on_auth: bool = True,
) -> tuple[TranscriptEntry, list[tuple[int, TranscriptEntry]]]:
    """Send `session/resume` and collect every `session/update` notification observed on the
    wire before its response arrives, in wire order -- this *is* the replay stream
    `ACP-RESUME-002/202/204..209` need to inspect. `session/resume`'s response is not an acceptance
    receipt (unlike `session/prompt`'s): it carries the actual result directly, so unlike
    `run_prompt` there is no separate turn-end predicate to wait for, just the matching response.

    `replay_from` is sent verbatim -- even a malformed value, which `ACP-RESUME-208` probes on
    purpose -- and omitted when `None`; `JSON_NULL` sends an explicit `null`. A `-32000` response
    SKIPs (`skip_if_auth_required`) unless `skip_on_auth` is false (see `list_sessions`).

    Returns `(response_entry, updates)`. Any agent -> client request arriving meanwhile (none is
    expected during `session/resume`) is simply left unanswered in the transcript for the caller
    to notice -- answering it here would risk masking a genuine defect with an invented outcome.
    """
    params: dict[str, Any] = {"sessionId": session_id, "cwd": str(cwd)}
    if replay_from is JSON_NULL:
        params["replayFrom"] = None
    elif replay_from is not None:
        params["replayFrom"] = replay_from
    if additional_directories is not None:
        params["additionalDirectories"] = additional_directories
    if mcp_servers is not None:
        params["mcpServers"] = mcp_servers
    if system_prompt is not None:
        params["systemPrompt"] = system_prompt
    req_id = await agent.send_request("session/resume", params)

    updates: list[tuple[int, TranscriptEntry]] = []
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout if timeout is not None else None
    while True:
        remaining = (deadline - loop.time()) if deadline is not None else None
        if remaining is not None and remaining <= 0:
            raise AgentTimeout(
                f"session/resume {req_id!r} for session {session_id!r} did not respond within "
                f"{timeout}s",
                agent.transcript,
                stderr=agent.stderr_text(),
            )
        entry = await agent.read_line(timeout=remaining)
        line_index = agent.transcript.index(entry)
        for msg in iter_messages(entry):
            if "method" not in msg and msg.get("id") == req_id:
                if skip_on_auth:
                    skip_if_auth_required(entry, "session/resume")
                return entry, updates
            if msg.get("method") == "session/update":
                updates.append((line_index, entry))
        # Anything else observed on the wire while waiting (an unrelated notification, a
        # malformed line) is not this helper's concern; keep waiting for the response.


def exchange_received(agent: AgentProcess, response_entry: TranscriptEntry) -> list[dict[str, Any]]:
    """Every message the agent sent between the request `response_entry` answers and that
    response, in wire order (array-carried ones included). Unlike `resume_session`'s `updates`
    it also holds agent requests and unrelated traffic. Empty when the request is not found."""
    transcript = agent.transcript
    end = transcript.index(response_entry)
    response = response_entry.parsed
    request_id = response.get("id") if isinstance(response, dict) else None
    for start in range(end - 1, -1, -1):
        entry = transcript[start]
        if entry.direction is Direction.SENT and any(
            "method" in msg and msg.get("id") == request_id for msg in iter_messages(entry)
        ):
            return [
                msg
                for between in transcript[start + 1 : end]
                if between.direction is Direction.RECEIVED
                for msg in iter_messages(between)
            ]
    return []


async def drain_quiet(
    agent: AgentProcess, quiet: float, *, answer_requests: bool = False
) -> list[TranscriptEntry]:
    """Read whatever the agent sends for up to `quiet` seconds and return everything observed
    (`session/update` notifications and anything else alike) -- the generic "nothing more is
    coming" drain `ACP-RESUME-202` uses to confirm no replay update trails the response.

    With `answer_requests`, an agent -> client request read meanwhile is answered as
    `answer_post_turn_requests` does, for a caller that drains while background work (a
    subagent's) can still ask and the agent may be waiting for the answer."""
    collected: list[TranscriptEntry] = []
    loop = asyncio.get_running_loop()
    since = len(agent.transcript)
    deadline = loop.time() + quiet
    while True:
        remaining = deadline - loop.time()
        if remaining <= 0:
            break
        try:
            entry = await agent.read_line(timeout=remaining)
        except AgentTimeout:
            break
        collected.append(entry)
        if answer_requests:
            await answer_post_turn_requests(agent, entry, since=since)
    return collected


async def wait_for_response_answering(agent: AgentProcess, request_id: Any, *, timeout: float) -> TranscriptEntry:
    """`agent.wait_for_response` that also answers the agent -> client requests read while
    waiting, as `answer_post_turn_requests` does: a request sent while a child session can still
    ask may be what the agent waits on before it answers `request_id`. Raises `AgentTimeout` when
    no response arrives within `timeout`. Unlike `wait_for_response` it leaves the response in
    `agent.pending()`."""
    loop = asyncio.get_running_loop()
    since = len(agent.transcript)
    deadline = loop.time() + timeout
    while True:
        remaining = deadline - loop.time()
        if remaining <= 0:
            raise AgentTimeout(
                f"no response to {request_id!r} within {timeout}s", agent.transcript, stderr=agent.stderr_text()
            )
        entry = await agent.read_line(timeout=remaining)
        if entry.matches_id(request_id):
            return entry
        await answer_post_turn_requests(agent, entry, since=since)


async def list_sessions(
    agent: AgentProcess,
    *,
    cwd: Any = None,
    cursor: str | None = None,
    archived: Any = None,
    timeout: float | None = None,
    skip_on_auth: bool = True,
) -> TranscriptEntry:
    """Send `session/list` and return its response entry (the caller inspects `.parsed` itself --
    unlike `new_session`, several tests need to see a raw error response too, e.g. a cursor round
    trip is out of scope but an empty-list-vs-error check is not). `archived` is the unstable
    archive filter; omitted from the request when `None`. A `-32000` reply SKIPs
    (`skip_if_auth_required`), as for the other session-method helpers below, unless
    `skip_on_auth` is false: a caller that judges the rest of its row without this reply."""
    params: dict[str, Any] = {}
    if cwd is not None:
        params["cwd"] = str(cwd)
    if archived is not None:
        params["archived"] = archived
    if cursor is not None:
        params["cursor"] = cursor
    req_id = await agent.send_request("session/list", params)
    entry = await agent.wait_for_response(req_id, timeout=timeout)
    if skip_on_auth:
        skip_if_auth_required(entry, "session/list")
    return entry


async def close_session(
    agent: AgentProcess, session_id: str, *, timeout: float | None = None, skip_on_auth: bool = True
) -> TranscriptEntry:
    """Send `session/close` for `session_id` and return its response entry. A `-32000` reply SKIPs
    unless `skip_on_auth` is false (see `list_sessions`)."""
    req_id = await agent.send_request("session/close", {"sessionId": session_id})
    entry = await agent.wait_for_response(req_id, timeout=timeout)
    if skip_on_auth:
        skip_if_auth_required(entry, "session/close")
    return entry


async def delete_session(
    agent: AgentProcess, session_id: str, *, timeout: float | None = None
) -> TranscriptEntry:
    """Send `session/delete` for `session_id` and return its response entry. A `-32000` reply SKIPs."""
    req_id = await agent.send_request("session/delete", {"sessionId": session_id})
    entry = await agent.wait_for_response(req_id, timeout=timeout)
    skip_if_auth_required(entry, "session/delete")
    return entry


async def set_config_option(
    agent: AgentProcess,
    session_id: str,
    config_id: str,
    *,
    type: str,
    value: Any,
    timeout: float | None = None,
) -> TranscriptEntry:
    """Send `session/set_config_option` (
    `schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest`:
    `sessionId`+`configId` plus a `type`/`value` pair, e.g. `type="boolean", value=True` or
    `type="id", value=<SessionConfigValueId>`) and return its response entry. A `-32000` reply SKIPs."""
    params = {"sessionId": session_id, "configId": config_id, "type": type, "value": value}
    req_id = await agent.send_request("session/set_config_option", params)
    entry = await agent.wait_for_response(req_id, timeout=timeout)
    skip_if_auth_required(entry, "session/set_config_option")
    return entry


def assert_unknown_session_error(entry: TranscriptEntry, method: str, session_id: str) -> None:
    """Assert `entry` is the `error.mdx:56-58` answer to a session-scoped request naming a
    session that is not active: error `-32002` with `data.sessionId` equal to `session_id`. A
    success, a wrong code and a missing or wrong `data.sessionId` are reported together. Shared
    by `ACP-ERROR-003` and `ACP-ERROR-004`; the schema's `Other` error-data branch accepts any
    `data`, so the shape is checked here."""
    msg = entry.parsed
    error = msg.get("error") if isinstance(msg, dict) else None
    assert isinstance(error, dict), (
        f"{method} for session {session_id!r}, which is not active, should fail with -32002 and "
        f"data.sessionId={session_id!r}, but did not return an error: {entry.text!r}"
    )
    problems = []
    if error.get("code") != RESOURCE_NOT_FOUND:
        problems.append(f"expected code -32002, got {error.get('code')!r}")
    data = error.get("data")
    if not isinstance(data, dict):
        problems.append(f"expected error.data to be an object with sessionId, got {data!r}")
    elif data.get("sessionId") != session_id:
        problems.append(f"expected data.sessionId={session_id!r}, got {data.get('sessionId')!r}")
    assert not problems, f"{method} for an inactive session: {'; '.join(problems)} ({entry.text!r})"


async def _route_just_created(
    agent: AgentProcess, cwd: Any, timeout: float | None
) -> str:
    """Route (1): the session `session/new` just created on this same fresh connection."""
    return await new_session(agent, cwd, timeout=timeout)


async def _route_after_close(
    agent: AgentProcess, cwd: Any, timeout: float | None
) -> str:
    """Route (2): create a session, `session/close` it, then attempt to resume the closed id."""
    session_id = await new_session(agent, cwd, timeout=timeout)
    await close_session(agent, session_id, timeout=timeout)
    return session_id


_LIST_ROUTE_MAX_PAGES = 5


def same_dir(listed: Any, cwd: Any) -> bool:
    """True if `listed` is an absolute path naming the same directory as `cwd` (resolved, so
    e.g. macOS `/var` vs `/private/var` compare equal)."""
    if not isinstance(listed, str) or not Path(listed).is_absolute():
        return False
    return Path(listed).resolve() == Path(cwd).resolve()


async def _route_from_list(
    agent: AgentProcess, cwd: Any, timeout: float | None
) -> str:
    """Route (3), tried last: a `session/list` entry whose `cwd` is the TCK's own `cwd`, resumed
    with that same `cwd` (resume is only defined when the request `cwd` matches the session's,
    session-setup.mdx:527).

    Safety: `cwd` is a per-test temporary directory, so a session listed under it was created by
    the TCK. Entries with any other `cwd` -- possibly the operator's own saved sessions -- are
    skipped, never resumed or prompted into. The request carries the `cwd` filter, but the
    entries are re-checked client-side because an agent may ignore the filter. Follows
    `nextCursor` for a few pages, then gives up.

    A fresh connection has no session of its own, so this only succeeds against an agent that
    persists sessions across connections -- the ones routes (1)/(2) created earlier in the same
    test. Raises if no matching entry is found."""
    cursor: str | None = None
    for _ in range(_LIST_ROUTE_MAX_PAGES):
        entry = await list_sessions(agent, cwd=cwd, cursor=cursor, timeout=timeout)
        msg = entry.parsed
        result = msg.get("result") if isinstance(msg, dict) else None
        sessions = result.get("sessions") if isinstance(result, dict) else None
        if not isinstance(sessions, list):
            raise RuntimeError(f"session/list returned no usable sessions array: {entry.text!r}")
        for listed in sessions:
            if not isinstance(listed, dict) or not same_dir(listed.get("cwd"), cwd):
                continue
            session_id = listed.get("sessionId")
            if isinstance(session_id, str) and session_id:
                return session_id
        # Only an omitted or `null` `nextCursor` ends the results; `""` is a valid cursor
        # (session-list.mdx:156).
        cursor = result.get("nextCursor")
        if not isinstance(cursor, str):
            break
    raise RuntimeError(f"session/list has no session created in the TCK's own cwd {str(cwd)!r}")


async def _attempt_resumable_route(
    launch: AgentLaunch,
    cwd: Any,
    timeout: float | None,
    errors: list[str],
    route_setup: Callable[[AgentProcess, Any, float | None], Awaitable[str]],
) -> tuple[AgentProcess, str, TranscriptEntry, contextlib.AsyncExitStack] | None:
    """Try one route of `obtain_resumable_session` on its own fresh connection. Returns
    `(agent, session_id, resume_response_entry, stack)` -- with the connection
    detached from local cleanup via `stack.pop_all()` -- on success, so the caller can keep it
    open; `None` on any failure, with the connection already closed and the failure appended to
    `errors`.

    A `-32601` from `session/resume` itself is not a route failure to record and move past:
    `session/resume` is part of the baseline once `capabilities.session` is advertised at all
    (session-setup.mdx:146-147), so this is unconditionally a conformance failure and is
    raised via `pytest.fail(...)` immediately, regardless of which route surfaced it.
    """
    attempt_stack = contextlib.AsyncExitStack()
    try:
        agent = await attempt_stack.enter_async_context(connected_agent(launch))
        session_id = await route_setup(agent, cwd, timeout)
        req_id = await agent.send_request(
            "session/resume", {"sessionId": session_id, "cwd": str(cwd)}
        )
        entry = await agent.wait_for_response(req_id, timeout=timeout)
    except pytest.skip.Exception:
        await attempt_stack.aclose()
        raise
    except Exception as exc:  # noqa: BLE001 -- record and let the next route try
        errors.append(repr(exc))
        await attempt_stack.aclose()
        return None

    msg = entry.parsed
    if isinstance(msg, dict) and isinstance(msg.get("result"), dict):
        return agent, session_id, entry, attempt_stack.pop_all()

    if isinstance(msg, dict) and isinstance(msg.get("error"), dict):
        code = msg["error"].get("code")
        await attempt_stack.aclose()
        skip_if_auth_required(entry, "session/resume")
        if code == METHOD_NOT_FOUND:
            pytest.fail(
                "session/resume answered -32601 Method not found -- session/resume is "
                "part of the baseline once capabilities.session is advertised at all, so "
                "this is a hard failure of ACP-RESUME-001, not a route-specific SKIP"
            )
        errors.append(f"session/resume error: {msg['error']!r}")
        return None

    await attempt_stack.aclose()
    errors.append(f"malformed session/resume response: {entry.text!r}")
    return None


@contextlib.asynccontextmanager
async def obtain_resumable_session(
    launch: AgentLaunch, cwd: Any, *, timeout: float | None = None
) -> AsyncIterator[tuple[AgentProcess, str, TranscriptEntry, Any]]:
    """Yield `(agent, session_id, resume_response_entry, resume_cwd)` for a connected,
    initialized agent, a session id this helper found `session/resume` accepts, the response
    entry from the successful probe call that proved it (`ACP-RESUME-001` uses this directly
    rather than issuing a second, redundant `session/resume` for the same id), and the `cwd`
    that probe used -- always `cwd` itself, since resume requires the session's own `cwd` and
    every route only ever resumes a session the TCK created in `cwd`.

    No route for obtaining a legally resumable session id is spec-guaranteed. Tries, in order,
    each on its own fresh connection: (1) resuming the session `session/new` just created on this
    same connection; (2) creating a session, `session/close`-ing it, then resuming it; (3) a
    `session/list` entry created in `cwd` (see `_route_from_list` -- last, and only matching
    `cwd`, so the operator's own saved sessions are never touched; it only succeeds against an
    agent that persists sessions across connections, such as the ones routes (1)/(2) created
    earlier in this same call). `pytest.skip(...)`s with all three routes' recorded errors if none
    succeeds -- *unless* `session/resume` itself ever answered `-32601`, which is instead a hard
    `pytest.fail(...)` (see `_attempt_resumable_route`).

    The yielded connection is whichever attempt succeeded; a caller that needs a *second*
    `session/resume` call with different params (e.g. a specific `replayFrom`) is free to issue
    one against the same session/connection.
    """
    errors: list[str] = []
    result = None
    for route_setup in (_route_just_created, _route_after_close, _route_from_list):
        result = await _attempt_resumable_route(launch, cwd, timeout, errors, route_setup)
        if result is not None:
            break
    if result is None:
        pytest.skip(
            "no resumable session obtainable via any of the three routes (create-then-resume, "
            "close-then-resume, list-then-resume): " + "; ".join(errors)
        )
    agent, session_id, entry, stack = result
    try:
        yield agent, session_id, entry, cwd
    finally:
        await stack.aclose()


@contextlib.asynccontextmanager
async def v2_only_agent(
    agent_launch: AgentLaunch,
    *,
    capabilities: dict[str, Any] | None = None,
    yield_result: bool = False,
    require_session: bool = False,
) -> AsyncIterator[Any]:
    """Shared "fresh connection, manual `initialize` routed through `SPEC.initialize_params()`,
    `VERSION-MISMATCH:` skip unless the agent actually negotiated v2, then `login_if_needed`"
    pattern used by every module that must control its own `initialize`/
    `skip_if_version_mismatch` call instead of `connected_agent`'s default v2-negotiating
    handshake -- `test_batch.py`, `test_session_config.py`, `test_authentication.py`,
    `test_transport.py`.

    Yields the connected `AgentProcess`, or `(agent, init_result)` when `yield_result=True` (for
    callers that need to inspect the negotiated result, e.g. a capabilities marker).
    `require_session=True` SKIPs like the capability gate unless `capabilities.session` is
    advertised, for callers that use `session/*` without a capability marker."""
    async with connected_agent(agent_launch, handshake=False) as agent:
        params = SPEC.initialize_params()
        if capabilities is not None:
            params = {**params, "capabilities": capabilities}
        req_id = await agent.send_request("initialize", params)
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.startup_timeout)
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"initialize did not return a result object: {entry.text!r}"
        )
        skip_if_version_mismatch(msg["result"])
        if require_session and not advertises_session(msg["result"]):
            pytest.skip("capability 'capabilities.session' not advertised by the agent under test")
        await login_if_needed(agent, timeout=agent_launch.startup_timeout)
        if yield_result:
            yield agent, msg["result"]
        else:
            yield agent


def iter_messages(entry: TranscriptEntry) -> list[dict[str, Any]]:
    """Flatten one transcript entry into the list of dict-shaped JSON-RPC messages it carries:
    `[entry.parsed]` for an ordinary object line, every dict element of an array line, or `[]`
    for anything else (a parse failure, a bare scalar line, ...).

    ACP v2 has no batches, so an array line is itself non-conformant -- `ACP-TRANSPORT-001`
    judges that. It is flattened here only so every other row can still read what it carries
    (an agent that batches fails the TRANSPORT row, not every prompt row). A non-dict element
    is dropped: there is nothing meaningful to dispatch."""
    parsed = entry.parsed
    if isinstance(parsed, dict):
        return [parsed]
    if isinstance(parsed, list):
        return [item for item in parsed if isinstance(item, dict)]
    return []


def agent_requests(transcript: list[TranscriptEntry]) -> list[dict[str, Any]]:
    """Every request the agent sent (a received object with `method` and `id`), in wire order.
    An `id: null` or non-scalar id still counts as a request, so the caller can judge it."""
    return [
        msg
        for entry in transcript
        if entry.direction is Direction.RECEIVED
        for msg in iter_messages(entry)
        if "method" in msg and "id" in msg
    ]


def _wire_messages(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> Iterator[tuple[dict[str, Any], str, dict[str, Any], set[str]]]:
    """Walk the agent's requests and notifications in wire order, tracking which sessions are
    known (`subagents.mdx:68,70`; `SubagentUpdate`): the client's own, plus every child a
    `subagent_update` sent on an already-known session announces. Yields `(msg, method, params,
    known)` per message with a `method`; `known` is the set *before* the message, and the message's
    own announcement is applied once the consumer resumes. Responses are skipped."""
    known = set(client_sessions)
    for entry in transcript:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            method = msg.get("method")
            if not isinstance(method, str):
                continue
            params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
            yield msg, method, params, known
            update = params.get("update") if method == "session/update" else None
            if (
                isinstance(update, dict)
                and update.get("sessionUpdate") == "subagent_update"
                and isinstance(update.get("sessionId"), str)
                and isinstance(params.get("sessionId"), str)
                and params["sessionId"] in known
            ):
                known.add(update["sessionId"])


def child_session_traffic(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> tuple[set[str], list[str]]:
    """Replay the agent's traffic in wire order and judge the subagent announcement rule
    (`subagents.mdx:70`; `SubagentUpdate`): a child's announcing `subagent_update`, sent on a
    known session, precedes every live request or notification bearing the child's session ID.

    `client_sessions` are the sessions the client created; they start out known. Returns
    `(children, problems)`: every session ID on the wire the client did not create (announced
    or not) and one message per violation. A session ID counts as carried when it is the
    `params.sessionId` of any agent message with a `method` (a `session/update` notification, a
    `session/request_permission` or `elicitation/create` request, ...) or a live `session_message`
    update's `senderSessionId`/`recipientSessionId`. A `subagent_update` announces its own
    `sessionId` only when it is itself sent on a known session. A `session` tool-call content
    reference is judged by `session_content_references`, not here, so one defect never FAILs both rows.
    Responses are not judged."""
    children: set[str] = set()
    problems: list[str] = []

    def carry(session_id: Any, what: str, known: set[str]) -> None:
        if not isinstance(session_id, str):
            return
        if session_id not in client_sessions:
            children.add(session_id)
        if session_id not in known:
            problems.append(
                f"{what} carries session ID {session_id!r}, which no earlier `subagent_update` "
                f"on a known session announced (known: {sorted(known)!r})"
            )

    for msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        update = update if isinstance(update, dict) else {}
        kind = update.get("sessionUpdate")
        what = f"{method} {kind}" if kind else method
        if "id" in msg:
            what = f"request {what} (id {msg['id']!r})"

        carry(params.get("sessionId"), what, known)
        if kind == "subagent_update":
            if isinstance(update.get("sessionId"), str) and update["sessionId"] not in client_sessions:
                children.add(update["sessionId"])
        elif kind == "session_message":
            carry(update.get("senderSessionId"), f"{what} senderSessionId", known)
            carry(update.get("recipientSessionId"), f"{what} recipientSessionId", known)
    return children, problems


def session_content_references(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> tuple[list[str], list[str]]:
    """Replay the agent's traffic in wire order and judge the `session` content rule
    (`docs/protocol/v2/draft/tool-calls.mdx` `SessionReference`; `subagents.mdx:74`): a
    `session` `ToolCallContent` item names a session already known, through ordinary session
    setup (`client_sessions`) or a `subagent_update` announcement on a known session.

    Returns `(references, problems)`: the `sessionId` of every `session` item seen, in wire
    order, and one message per reference to a session not yet known. Items are read from a
    `tool_call` / `tool_call_update` `content` array, a `tool_call_content_chunk`'s single
    `content` item and a `session/request_permission` request's `subject.toolCall.content` array
    (only a `tool_call` subject carries a tool call; a `command` subject holds just its ID)."""
    references: list[str] = []
    problems: list[str] = []
    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        update = update if isinstance(update, dict) else {}
        kind = update.get("sessionUpdate")
        items: Any = None
        where = ""
        if method == "session/request_permission":
            subject = params.get("subject")
            tool_call = (
                subject.get("toolCall")
                if isinstance(subject, dict) and subject.get("type") == "tool_call"
                else None
            )
            items = tool_call.get("content") if isinstance(tool_call, dict) else None
            where = "session/request_permission subject.toolCall"
        elif kind in ("tool_call", "tool_call_update"):
            items = update.get("content")
            where = f"session/update {kind}"
        elif kind == "tool_call_content_chunk":
            items = [update.get("content")]
            where = f"session/update {kind}"
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict) or item.get("type") != "session":
                continue
            target = item.get("sessionId")
            if not isinstance(target, str):
                continue
            references.append(target)
            if target not in known:
                problems.append(
                    f"{where} content references session {target!r}, which is neither a session "
                    f"the client created nor announced by an earlier `subagent_update` on a known "
                    f"session (known: {sorted(known)!r})"
                )
    return references, problems


def is_absolute_path(value: Any) -> bool:
    """True if `value` is a string that is an absolute path in the native syntax of the machine
    the agent runs on (`AbsolutePath`): POSIX `/...`, a Windows drive path or a UNC path. It is not
    a URI, and a rooted-but-driveless Windows path (`\\dir`) or `C:dir` is not absolute."""
    return isinstance(value, str) and (
        PurePosixPath(value).is_absolute() or PureWindowsPath(value).is_absolute()
    )


_GIT_ESCAPES = {"a": 7, "b": 8, "f": 12, "n": 10, "r": 13, "t": 9, "v": 11, "\\": 92, '"': 34}
_GIT_OCTAL = re.compile(r"[0-7]{1,3}")
_HUNK_HEADER = re.compile(r"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")
_GIT_PATH_LINES = ("--- ", "+++ ", "rename from ", "rename to ", "copy from ", "copy to ")


def git_unquote(token: str) -> str:
    """`token` with Git's `core.quotePath` quoting removed: a double-quoted token holds C-style
    escapes (backslash, quote, control characters, octal bytes) and decodes as UTF-8; anything
    else is returned as is (tool-calls.mdx:675-676)."""
    if not (len(token) >= 2 and token.startswith('"') and token.endswith('"')):
        return token
    body, out, i = token[1:-1], bytearray(), 0
    while i < len(body):
        if body[i] != "\\" or i + 1 >= len(body):
            out += body[i].encode()
            i += 1
        elif body[i + 1] in _GIT_ESCAPES:
            out.append(_GIT_ESCAPES[body[i + 1]])
            i += 2
        elif octal := _GIT_OCTAL.match(body, i + 1):
            out.append(int(octal.group(), 8) & 0xFF)
            i = octal.end()
        else:
            out += b"\\"
            i += 1
    return out.decode("utf-8", errors="replace")


def _git_header_lines(text: str) -> Iterator[str]:
    """The lines of a `git_patch` outside hunk bodies, so a removed line that reads `-- x` is not
    mistaken for a header. A hunk's extent comes from its `@@ -a,b +c,d @@` counts, and the `\r` of
    a CRLF line ending is dropped (Git quotes a path that contains one)."""
    old_left = new_left = 0
    for line in text.split("\n"):
        line = line.removesuffix("\r")
        if old_left > 0 or new_left > 0:
            if line.startswith("+"):
                new_left -= 1
            elif line.startswith("-"):
                old_left -= 1
            elif not line.startswith("\\"):
                old_left, new_left = old_left - 1, new_left - 1
            continue
        if hunk := _HUNK_HEADER.match(line):
            old_left = int(hunk.group(1)) if hunk.group(1) is not None else 1
            new_left = int(hunk.group(2)) if hunk.group(2) is not None else 1
            continue
        yield line


def _git_path_line(line: str) -> tuple[str, str] | None:
    """`(prefix, unquoted path)` if `line` is a path-bearing header line. A trailing TAB, which Git
    writes after a path with spaces, is dropped."""
    for prefix in _GIT_PATH_LINES:
        if line.startswith(prefix):
            return prefix.rstrip(), git_unquote(line[len(prefix) :].removesuffix("\t"))
    return None


def git_patch_paths(text: str) -> list[tuple[str, str]]:
    """`(header line prefix, unquoted path)` for the path-bearing header lines of a `git_patch`
    (`---`, `+++`, `rename from/to`, `copy from/to`), in order (tool-calls.mdx:669-676). The
    `diff --git` line is left out (ambiguous when a path has spaces, tool-calls.mdx:688-690)."""
    return [found for line in _git_header_lines(text) if (found := _git_path_line(line))]


_GIT_OPERATION_LINES = {
    "new file mode ": "add",
    "deleted file mode ": "delete",
    "rename from ": "move",
    "rename to ": "move",
    "copy from ": "copy",
    "copy to ": "copy",
}


def _git_all_section_operations(text: str) -> list[tuple[str, str]]:
    """`(path, operation)` for each `diff --git` section of a `git_patch` whose Git headers name its
    operation and its (new) path unambiguously (tool-calls.mdx:631-633,669-677): `new file mode` is
    `add` (path of `+++`), `deleted file mode` `delete` (path of `---`), `rename from/to` `move` and
    `copy from/to` `copy` (path of `rename to`/`copy to`); a section with none of these is `modify`
    (path of `+++`) only when both `---` and `+++` name a real file. A section with conflicting
    headers or no path to read is left out, and so is the `diff --git` line itself."""
    sections: list[tuple[set[str], dict[str, str]]] = []
    for line in _git_header_lines(text):
        if line.startswith("diff --git "):
            sections.append((set(), {}))
        elif sections:
            operations, paths = sections[-1]
            for prefix, operation in _GIT_OPERATION_LINES.items():
                if line.startswith(prefix):
                    operations.add(operation)
            if found := _git_path_line(line):
                paths.setdefault(*found)
    result: list[tuple[str, str]] = []
    for operations, paths in sections:
        old, new = paths.get("---"), paths.get("+++")
        if len(operations) > 1:
            continue
        if not operations:
            path, operation = new, "modify"
            if old in (None, "/dev/null") or new in (None, "/dev/null"):
                continue
        else:
            (operation,) = operations
            path = {
                "add": new,
                "delete": old,
                "move": paths.get("rename to"),
                "copy": paths.get("copy to"),
            }[operation]
        if path is not None and path != "/dev/null":
            result.append((path, operation))
    return result


def git_patch_section_operations(text: str) -> list[tuple[str, str]]:
    """`_git_all_section_operations` without a path that more than one section names: Git writes a
    type change (file to symlink) as a delete and an add of the same path, which `changes` reports
    as one `modify` (tool-calls.mdx:636-637)."""
    result = _git_all_section_operations(text)
    counts = Counter(path for path, _ in result)
    return [(path, operation) for path, operation in result if counts[path] == 1]


def git_patch_split_rename_targets(text: str, changes: list[dict[str, Any]]) -> set[str]:
    """The `path` of each `changes` entry whose `oldPath` the patch deletes: Git writes a rename it
    did not detect as a delete of the old path and an add of the new one, while `changes` reports one
    `move` (tool-calls.mdx:636-637). Read from every section, so the old path still counts when the
    patch also re-creates it (a moved file replaced by a new one, break-rewrites without rename
    detection), which `git_patch_section_operations` leaves out."""
    deleted = {path for path, operation in _git_all_section_operations(text) if operation == "delete"}
    return {
        change["path"]
        for change in changes
        if isinstance(change.get("path"), str) and change.get("oldPath") in deleted
    }


@dataclass
class SubagentUpdates:
    """What `subagent_updates` found: the `updates` seen (`sessionId` of the child and the outer
    session each was sent on, in wire order) and, per rule, the violations."""

    updates: list[tuple[str, str]] = field(default_factory=list)
    self_parented: list[str] = field(default_factory=list)
    client_sessions_announced: list[str] = field(default_factory=list)
    reparented: list[str] = field(default_factory=list)
    relative_paths: list[str] = field(default_factory=list)
    reported_directories: bool = False


def subagent_updates(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> SubagentUpdates:
    """Replay the agent's traffic in wire order and judge the `subagent_update` association
    rules (`SubagentUpdate`; `subagents.mdx:68,128`): the outer `sessionId` is the immediate parent
    of `update.sessionId`.

    The three association rules are disjoint by construction, so one defect FAILs one row. A
    child equal to its own parent is `self_parented`, whatever session that is. Otherwise a child
    that is a session the client created is `client_sessions_announced`. Otherwise, on a known
    parent, a child already announced under another parent is `reparented` (a cycle is a
    reparenting whose new parent descends from the child). Reparenting is judged only for an update
    sent on a known session; one sent on an unknown session is `child_session_traffic`'s to judge.
    Every update's `cwd` and `additionalDirectories` entries are checked for `relative_paths`
    regardless, but only well-typed (string) values: a malformed one is `ACP-PROMPT-002`'s, and
    `reported_directories` counts only the strings judged."""
    result = SubagentUpdates()
    parents: dict[str, str] = {}
    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        if not isinstance(update, dict) or update.get("sessionUpdate") != "subagent_update":
            continue
        outer, child = params.get("sessionId"), update.get("sessionId")
        if not isinstance(outer, str) or not isinstance(child, str):
            continue
        result.updates.append((child, outer))
        if child == outer:
            result.self_parented.append(
                f"subagent_update on session {outer!r} announces that same session as its own child; "
                f"the association cannot refer to itself (draft docs)"
            )
        elif child in client_sessions:
            result.client_sessions_announced.append(
                f"subagent_update on session {outer!r} announces session {child!r}, which the "
                f"client created, as a child; a child's ID is unique on the connection (draft docs)"
            )
        elif outer in known:
            old = parents.setdefault(child, outer)
            if old != outer:
                ancestor, cycle = outer, False
                while ancestor in parents and not cycle:  # parents is acyclic by construction
                    ancestor = parents[ancestor]
                    cycle = ancestor == child
                result.reparented.append(
                    f"subagent_update on session {outer!r} announces {child!r}, already a child "
                    f"of {old!r}"
                    + (" (the new parent descends from it: a cycle)" if cycle else "")
                    + "; a child keeps one immediate parent (draft docs)"
                )
        for field_name in ("cwd", "additionalDirectories"):
            value = update.get(field_name)
            # A value of the wrong type (a non-string `cwd`, a non-list `additionalDirectories`,
            # a non-string entry) is a schema defect, `ACP-PROMPT-002`'s: not judged here.
            if field_name == "additionalDirectories":
                items = value if isinstance(value, list) else []
            else:
                items = [value]
            for item in items:
                if not isinstance(item, str):
                    continue
                result.reported_directories = True
                if not is_absolute_path(item):
                    result.relative_paths.append(
                        f"subagent_update for {child!r} reports {field_name} {item!r}, "
                        f"which is not an absolute path"
                    )
    return result


@dataclass
class SessionMessages:
    """What `session_messages` found: how many `session_message` upserts were seen, how many
    messages had both participants known (`participants_judged`, what `ACP-SUBAGENT-007`/`-008`
    judge), how many view links had both sides carrying a reference (`links_judged`,
    `ACP-SUBAGENT-009`) and, per rule, the violations."""

    count: int = 0
    participants_judged: int = 0
    links_judged: int = 0
    same_participants: list[str] = field(default_factory=list)
    foreign_outer: list[str] = field(default_factory=list)
    unlinked_views: list[str] = field(default_factory=list)


def _patched(stored: str | None, update: dict[str, Any], key: str) -> str | None:
    """The stored value of a nullable string patch field: omitted leaves it, `null` clears it, a
    string replaces it. Anything else is malformed (`ACP-PROMPT-002`'s) and counts as unknown."""
    if key not in update:
        return stored
    value = update[key]
    return value if isinstance(value, str) else None


def session_messages(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> SessionMessages:
    """Replay the agent's `session_message` upserts in wire order and judge the participant and
    link consistency rules (Completed Subagents RFD, "Session-directed messages"). A message is the
    transcript entry `(params.sessionId, messageId)`, and its participants and references follow
    the patch convention across upserts (omitted keeps, `null` clears, a value replaces).

    The participant rules are judged once both participant IDs are stored and are disjoint by
    construction: equal participants are `same_participants`, whatever the outer session is;
    different ones whose outer session is neither are `foreign_outer`. The link rule is judged on
    the final stored state: a view's `recipientMessageId` names a view in the recipient's
    transcript and its `senderMessageId` one in the sender's, and when that view was reported and
    references back, the two must name each other, else `unlinked_views` (also when the referenced
    view's own sender or recipient is a third session). A referenced view that was not reported,
    or has no reference of its own, is not judged. `session_message_chunk`
    carries no identity."""
    result = SessionMessages()
    views: dict[tuple[str, str], dict[str, str | None]] = {}
    seen: set[tuple[str, str, str]] = set()
    with_participants: set[tuple[str, str]] = set()
    for _msg, method, params, _known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        if not isinstance(update, dict) or update.get("sessionUpdate") != "session_message":
            continue
        outer, message_id = params.get("sessionId"), update.get("messageId")
        if not isinstance(outer, str) or not isinstance(message_id, str):
            continue
        result.count += 1
        view = views.setdefault(
            (outer, message_id),
            {"sender": None, "recipient": None, "sender_msg": None, "recipient_msg": None},
        )
        for name, key in (
            ("sender", "senderSessionId"),
            ("recipient", "recipientSessionId"),
            ("sender_msg", "senderMessageId"),
            ("recipient_msg", "recipientMessageId"),
        ):
            view[name] = _patched(view[name], update, key)
        sender, recipient = view["sender"], view["recipient"]
        if sender is None or recipient is None:
            continue
        with_participants.add((outer, message_id))
        if sender == recipient:
            if ("same", outer, message_id) not in seen:
                seen.add(("same", outer, message_id))
                result.same_participants.append(
                    f"session_message {message_id!r} on session {outer!r} has {sender!r} as both "
                    f"senderSessionId and recipientSessionId; they must identify different "
                    f"sessions (Completed RFD)"
                )
        elif outer not in (sender, recipient) and ("foreign", outer, message_id) not in seen:
            seen.add(("foreign", outer, message_id))
            result.foreign_outer.append(
                f"session_message {message_id!r} is sent on session {outer!r}, which is neither "
                f"its sender {sender!r} nor its recipient {recipient!r}; the outer sessionId "
                f"must be one of them (Completed RFD)"
            )

    result.participants_judged = len(with_participants)
    for (outer, message_id), view in views.items():
        # (this view's session / message reference, the other view's reference back)
        for session_key, ref_key, back_ref, back_name in (
            ("recipient", "recipient_msg", "sender_msg", "senderMessageId"),
            ("sender", "sender_msg", "recipient_msg", "recipientMessageId"),
        ):
            target_session, target_id = view[session_key], view[ref_key]
            if target_session is None or target_id is None or target_session == outer:
                continue
            other = views.get((target_session, target_id))
            if other is None or other[back_ref] is None:
                continue
            result.links_judged += 1
            if other[back_ref] == message_id:
                continue
            result.unlinked_views.append(
                f"session_message {message_id!r} on session {outer!r} names {target_id!r} on "
                f"session {target_session!r} as its other view, but that view's {back_name} "
                f"is {other[back_ref]!r}; the two views must name each other (Completed RFD)"
            )
    return result


@dataclass
class ChildStateMirrors:
    """What `child_state_mirrors` found: how many child `state_update` snapshots were judged and
    the ones with no mirror on the immediate parent."""

    judged: int = 0
    unmirrored: list[str] = field(default_factory=list)


def _child_state_paths(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> tuple[dict[str, str], dict[str, list[tuple[int, str]]], dict[str, list[tuple[int, str]]]]:
    """The two copies of every announced child's reported states, in wire order:
    `(parents, own, mirrored)`. `parents` maps a child, once a `subagent_update` on a known
    session announces it, to its immediate parent (the session that first announced it). `own` holds
    the distinct consecutive `state` strings of the child's own `state_update`s and `mirrored` every
    `state.state` string of a `subagent_update` for it on that parent, each with the index of its
    message in the agent's traffic."""
    parents: dict[str, str] = {}
    own: dict[str, list[tuple[int, str]]] = {}
    mirrored: dict[str, list[tuple[int, str]]] = {}
    for position, (_msg, method, params, known) in enumerate(_wire_messages(transcript, client_sessions)):
        update = params.get("update") if method == "session/update" else None
        outer = params.get("sessionId")
        if not isinstance(update, dict) or not isinstance(outer, str):
            continue
        kind = update.get("sessionUpdate")
        child = update.get("sessionId")
        if kind == "subagent_update" and isinstance(child, str):
            if outer in known and child != outer and child not in client_sessions:
                parents.setdefault(child, outer)
            state = update.get("state")
            if (
                parents.get(child) == outer
                and isinstance(state, dict)
                and isinstance(state.get("state"), str)
            ):
                mirrored.setdefault(child, []).append((position, state["state"]))
        elif kind == "state_update" and outer in parents and isinstance(update.get("state"), str):
            states = own.setdefault(outer, [])
            if not states or states[-1][1] != update["state"]:
                states.append((position, update["state"]))
    return parents, own, mirrored


def child_state_mirrors(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> ChildStateMirrors:
    """Replay the agent's traffic in wire order and judge the state mirroring rule
    (`subagents.mdx:334,354-356`; `SubagentUpdate`): every state a child reports in its own
    `state_update` is also reported in the `state` of a `subagent_update` for that child on its
    immediate parent (the session that first announced it).

    A child is judged once a `subagent_update` on a known session announces it. For each child the
    distinct consecutive states of its own `state_update`s (a repeated snapshot is idempotent) must
    appear, in order, among the states of its mirrors. A mirror may arrive before or after the copy
    on the child's own stream and extra mirrors are fine. Only `state.state` is compared: a
    mirror is "the same snapshot", and `stopReason`/`background` are not judged."""
    parents, own, mirrored = _child_state_paths(transcript, client_sessions)
    result = ChildStateMirrors()
    for child, states in own.items():
        copies = [state for _position, state in mirrored.get(child, [])]
        position = 0
        for _index, state in states:
            result.judged += 1
            while position < len(copies) and copies[position] != state:
                position += 1
            if position == len(copies):
                result.unmirrored.append(
                    f"child {child!r} reported state {state!r}, but no `subagent_update.state` "
                    f"for it on its parent {parents[child]!r} mirrors it (in order)"
                )
            else:
                position += 1
    return result


@dataclass
class ChildStateOrder:
    """What `child_state_order` found: how many consecutive pairs of aligned transitions were
    judged and the pairs whose later transition began before both copies of the earlier one."""

    judged: int = 0
    out_of_order: list[str] = field(default_factory=list)


def child_state_order(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> ChildStateOrder:
    """Judge the ordering rule of the two copies of a child's state (`subagents.mdx:355`): the
    Agent sends both copies of a transition before a later transition on either path.

    Per announced child, the distinct consecutive states of each path (the child's own
    `state_update`s, and the `subagent_update.state`s on its parent) are paired in order, n-th
    with n-th, while the two paths agree. Mirrors that arrive before the child's first own state
    and differ from it (an announcement carrying an `idle` snapshot, say) mirror no own state and
    are skipped first. At the first state that differs (a missing, extra or swapped mirror,
    `child_state_mirrors`' finding) the pairing stops: scanning ahead would pair an own state
    with the mirror of a later transition and report a missing mirror as a late one. For each
    two consecutive paired transitions, the later one's first copy must arrive after the earlier
    one's second copy."""
    _parents, own, mirrored = _child_state_paths(transcript, client_sessions)
    result = ChildStateOrder()
    for child, states in own.items():
        mirrors = mirrored.get(child, [])
        first_position, first_state = states[0]
        skipped = 0
        while (
            skipped < len(mirrors)
            and mirrors[skipped][0] < first_position
            and mirrors[skipped][1] != first_state
        ):
            skipped += 1
        copies: list[tuple[int, str]] = []
        for position, state in mirrors[skipped:]:
            if not copies or copies[-1][1] != state:  # a repeated snapshot is idempotent
                copies.append((position, state))
        aligned: list[tuple[int, int, str]] = []  # (own position, mirror position, state)
        for (own_position, state), (mirror_position, copy) in zip(states, copies):
            if copy != state:
                break
            aligned.append((own_position, mirror_position, state))
        for earlier, later in zip(aligned, aligned[1:]):
            result.judged += 1
            if max(earlier[:2]) > min(later[:2]):
                result.out_of_order.append(
                    f"child {child!r}: a copy of its {earlier[2]!r} state arrived after a copy of "
                    f"the later {later[2]!r} state (both copies of a transition must precede a "
                    f"later transition on either path)"
                )
    return result


@dataclass
class ChildStopReasons:
    """What `child_stop_reasons` found: how many idle snapshots carrying a `stopReason` were judged
    and the ones whose value is neither a defined constant nor `_`-prefixed; how many idles ended
    a child's foreground work and the ones without a `stopReason`."""

    reported: int = 0
    invalid: list[str] = field(default_factory=list)
    ended: int = 0
    missing: list[str] = field(default_factory=list)


def child_stop_reasons(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> ChildStopReasons:
    """Judge the stop reasons of an announced child's `idle` snapshots, as for any session
    (`subagents.mdx:317`; `prompt-lifecycle.mdx:1068,1216`; `extensibility.mdx:238-243`).

    A child is judged once a `subagent_update` on a known session announces it. A `stopReason` on
    one of its idle snapshots, in its own `state_update` or mirrored in a `subagent_update.state`
    for it on its parent, must be a defined constant or `_`-prefixed (a non-string one is a schema
    defect, `ACP-PROMPT-002`'s: not judged). The first idle after the child's own `running` or
    `requires_action` ends its foreground work and should carry a `stopReason`; later idle
    snapshots are not judged for one, since they may repeat the state or follow no work."""
    result = ChildStopReasons()
    parents: dict[str, str] = {}
    active: set[str] = set()

    def judge(child: str, stop_reason: Any, where: str) -> None:
        if isinstance(stop_reason, str):
            result.reported += 1
            if not is_valid_open_enum_value(stop_reason, STOP_REASONS):
                result.invalid.append(
                    f"child {child!r} reported idle with stopReason {stop_reason!r} in {where}, "
                    f"which is neither a defined constant nor `_`-prefixed"
                )

    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        outer = params.get("sessionId")
        if not isinstance(update, dict) or not isinstance(outer, str):
            continue
        kind = update.get("sessionUpdate")
        child = update.get("sessionId")
        if kind == "subagent_update" and isinstance(child, str):
            if outer in known and child != outer and child not in client_sessions:
                parents.setdefault(child, outer)
            state = update.get("state")
            if parents.get(child) == outer and isinstance(state, dict) and state.get("state") == "idle":
                judge(child, state.get("stopReason"), "its `subagent_update.state`")
        elif kind == "state_update" and outer in parents:
            state = update.get("state")
            if state in ("running", "requires_action"):
                active.add(outer)
            elif state == "idle":
                judge(outer, update.get("stopReason"), "its own `state_update`")
                if outer in active:
                    active.discard(outer)
                    result.ended += 1
                    if update.get("stopReason") is None:
                        result.missing.append(
                            f"child {outer!r} ended its foreground work with an idle `state_update` "
                            f"that carries no stopReason"
                        )
    return result


def announced_children(transcript: list[TranscriptEntry], client_sessions: set[str]) -> list[str]:
    """The child session IDs a `subagent_update` sent on an already-known session announced, in
    first-announcement order (the rule `child_session_traffic` judges). A session the client
    created or the update's own session is never a child."""
    children: list[str] = []
    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        if not isinstance(update, dict) or update.get("sessionUpdate") != "subagent_update":
            continue
        outer, child = params.get("sessionId"), update.get("sessionId")
        if (
            isinstance(outer, str)
            and isinstance(child, str)
            and outer in known
            and child != outer
            and child not in client_sessions
            and child not in children
        ):
            children.append(child)
    return children


def _announcing(msg: dict[str, Any], known: set[str]) -> str | None:
    """The child a `session/update` `msg` announces: a `subagent_update` sent on a session in
    `known`, naming another session. `None` otherwise."""
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
    update = params.get("update") if msg.get("method") == "session/update" else None
    if not isinstance(update, dict) or update.get("sessionUpdate") != "subagent_update":
        return None
    outer, child = params.get("sessionId"), update.get("sessionId")
    if outer in known and isinstance(child, str) and child != outer:
        return child
    return None


def resume_reaction_start(messages: list[dict[str, Any]], session_id: str) -> int:
    """The index in `messages` (the agent's traffic from a `session/resume` request on, in wire
    order) of the first message that shows the agent acting on the resume: a `session/update`
    or agent request whose `params.sessionId` is `session_id`, or a response. `len(messages)`
    when there is none. A resume of a session already active on the connection lets its ongoing
    work continue (`session-setup.mdx:55`), so child traffic before that index may have been
    written before the agent read the request and is not judged against it."""
    for index, msg in enumerate(messages):
        if "method" not in msg and "id" in msg:
            return index
        params = msg.get("params")
        if isinstance(msg.get("method"), str) and isinstance(params, dict) and params.get("sessionId") == session_id:
            return index
    return len(messages)


def child_replay_complete_problems(
    messages: list[dict[str, Any]], session_id: str
) -> tuple[list[str], list[str]]:
    """Judge the per-child `replay_complete` rule over the messages of one replay resume exchange,
    request to response, in wire order (`session-setup.mdx:415-416`; `subagents.mdx:468,490`).
    A child is announced by a `subagent_update` on `session_id` or on a child already announced
    in the exchange. Each announced child gets exactly one `replay_complete` on its own
    `sessionId` after its announcement, and no `state_update` of its own before that. Returns
    `(children, problems)`: the announced children in announcement order, and one message per
    violation. Updates for a child before its announcement are not judged (`ACP-RESUME-209`)."""
    known = {session_id}
    children: list[str] = []
    completes: dict[str, int] = {}
    problems: list[str] = []
    for msg in messages:
        if msg.get("method") != "session/update":
            continue
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
        update = params.get("update") if isinstance(params.get("update"), dict) else {}
        outer = params.get("sessionId")
        if outer in children:
            kind = update.get("sessionUpdate")
            if kind == "replay_complete":
                completes[outer] = completes.get(outer, 0) + 1
            elif kind == "state_update" and not completes.get(outer):
                problems.append(
                    f"child {outer!r} sent a state_update before its replay_complete (a child's "
                    f"state_update is never replayed history): {update!r}"
                )
        child = _announcing(msg, known)
        if child is not None and child not in known:
            known.add(child)
            children.append(child)
    for child in children:
        count = completes.get(child, 0)
        if count != 1:
            problems.append(
                f"child {child!r} was announced during the replay resume but got {count} "
                "replay_complete update(s) of its own before the response, not exactly one"
            )
    return children, problems


def unannounced_resumed_child_traffic(
    messages: list[dict[str, Any]], session_id: str, children: set[str]
) -> tuple[int, list[str]]:
    """Judge the announcement rule after a resume without replay (`subagents.mdx:70,466,473`)
    over the messages from the resume request on, in wire order: every `session/update` or agent
    request whose `params.sessionId` is one of `children` follows a `subagent_update` announcing
    it, sent within `messages` on `session_id` or on a child already announced there (ancestors
    first). Returns `(judged, problems)`: how many such messages were judged, and one message per
    violation."""
    known = {session_id}
    judged = 0
    problems: list[str] = []
    for msg in messages:
        method = msg.get("method")
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
        carried = params.get("sessionId")
        if isinstance(method, str) and (method == "session/update" or "id" in msg) and carried in children:
            judged += 1
            if carried not in known:
                update = params.get("update") if isinstance(params.get("update"), dict) else {}
                what = update.get("sessionUpdate") if method == "session/update" else f"request {method}"
                problems.append(
                    f"{what} for child {carried!r} arrived before any subagent_update announced it "
                    f"since the resume (announced since then: {sorted(known - {session_id})!r})"
                )
        child = _announcing(msg, known)
        if child is not None:
            known.add(child)
    return judged, problems


# Each update kind that reports an entity -> (entity type, its id field). An ID is unique per entity
# type, and the message types share `messageId` (prompt-lifecycle.mdx:68), so the type is in the key.
_ENTITY_UPDATE_IDS: dict[str, tuple[str, str]] = {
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
    "terminal_update": ("terminal", "terminalId"),
    "terminal_output_chunk": ("terminal", "terminalId"),
    "compaction_update": ("compaction", "compactionId"),
    "compaction_summary_chunk": ("compaction", "compactionId"),
}


def _entity_key(update: dict[str, Any]) -> tuple[str, str] | None:
    """`(entity type, id)` of the entity a session update reports, or `None`."""
    kind = update.get("sessionUpdate")
    spec = _ENTITY_UPDATE_IDS.get(kind) if isinstance(kind, str) else None
    if spec is None or not isinstance(update.get(spec[1]), str):
        return None
    return spec[0], update[spec[1]]


def _addressed_update(msg: dict[str, Any]) -> tuple[Any, dict[str, Any]] | None:
    """`(params.sessionId, update)` of a `session/update` message, else `None`."""
    params = msg.get("params")
    if msg.get("method") != "session/update" or not isinstance(params, dict):
        return None
    update = params.get("update")
    return (params.get("sessionId"), update) if isinstance(update, dict) else None


def replayed_child_history_problems(
    before: list[dict[str, Any]], exchange: list[dict[str, Any]], session_id: str
) -> tuple[list[str], list[str]]:
    """Judge replayed child history against what the client saw before a resume
    (`subagents.mdx:486`): replayed child updates keep their known parent and their order within
    each session. `before` is the agent's traffic on the connection before the resume, `exchange`
    the replay resume's traffic from `resume_reaction_start` to the response, both in wire order.

    The tree before the resume is built like `announced_children`'s, from `session_id` down. A
    session's replayed part is its updates before its own `replay_complete`; a session that sends
    none in `exchange` is not judged. A replayed `subagent_update` for a child of that tree, sent
    on `session_id` or a child announced earlier in the exchange, must be sent on the child's
    parent from before. Each child's replayed updates are compared by entity (`_entity_key`):
    when one entity's updates all came before another's began, the replay must not report the
    later one first. Entities replayed under other IDs are not compared (`session-setup.mdx:296`
    only asks agents to preserve them). Returns `(judged, problems)`: the children with a judged
    announcement or replayed entity, and one message per violation."""
    parent: dict[str, Any] = {}
    spans: dict[str, dict[tuple[str, str], list[int]]] = {}
    for index, msg in enumerate(before):
        addressed = _addressed_update(msg)
        if addressed is None:
            continue
        outer, update = addressed
        key = _entity_key(update)
        if outer in parent and key is not None:
            span = spans.setdefault(outer, {}).setdefault(key, [index, index])
            span[1] = index
        child = _announcing(msg, {session_id, *parent})
        if child is not None and child != session_id and child not in parent:
            parent[child] = outer

    known = {session_id}
    completed: set[Any] = set()
    announcements: list[tuple[Any, str]] = []  # (announcing session, child), replayed if it completes
    firsts: dict[str, dict[tuple[str, str], int]] = {}
    for index, msg in enumerate(exchange):
        addressed = _addressed_update(msg)
        if addressed is None:
            continue
        outer, update = addressed
        if update.get("sessionUpdate") == "replay_complete":
            completed.add(outer)
            continue
        child = _announcing(msg, known)
        if child is not None:
            known.add(child)
            if child in parent and outer not in completed:
                announcements.append((outer, child))
        key = _entity_key(update)
        if outer in parent and outer not in completed and key is not None:
            firsts.setdefault(outer, {}).setdefault(key, index)

    judged: list[str] = []
    problems: list[str] = []
    for outer, child in announcements:
        if outer not in completed:
            continue
        if child not in judged:
            judged.append(child)
        if outer != parent[child]:
            problems.append(
                f"replayed subagent_update for child {child!r} was sent on {outer!r}, but before "
                f"the resume its parent was {parent[child]!r}"
            )
    for child, replayed in firsts.items():
        if child not in completed:
            continue
        common = [key for key in replayed if key in spans.get(child, {})]
        if common and child not in judged:
            judged.append(child)
        for earlier in common:
            for later in common:
                if spans[child][earlier][1] < spans[child][later][0] and replayed[later] < replayed[earlier]:
                    problems.append(
                        f"child {child!r} replayed {later!r} before {earlier!r}, but before the resume "
                        f"{earlier!r} was over before {later!r} began"
                    )
    return judged, problems


_CHILD_OUTPUT_KINDS = {"agent_message", "agent_message_chunk", "agent_thought", "agent_thought_chunk"}
_USER_MESSAGE_KINDS = {"user_message", "user_message_chunk"}


@dataclass
class ChildTasks:
    """What `child_task_reports` found: how many announced children began agent output
    (`started`), how many of those were not told the task as a user message (`judged`, what
    `ACP-SUBAGENT-012` judges) and, per rule, the violations."""

    started: int = 0
    judged: int = 0
    user_message_tasks: list[str] = field(default_factory=list)
    unreported: list[str] = field(default_factory=list)


def child_task_reports(transcript: list[TranscriptEntry], client_sessions: set[str]) -> ChildTasks:
    """Replay the agent's traffic in wire order and judge how each announced child is told its
    task (`docs/protocol/v2/draft/prompt-lifecycle.mdx` "Session-directed messages"; `subagents.mdx`
    "Messages from a parent to a child"). The task starts the child's work, so only what the child's
    transcript holds before its first agent output (`agent_message`, `agent_thought` or a chunk of
    either) is judged.

    The two rules are disjoint by construction. A `user_message`/`user_message_chunk` there is
    `user_message_tasks`. Otherwise a child whose first output was not preceded by an incoming
    `session_message` (outer `sessionId` the child, `senderSessionId` its immediate parent, the
    parent being the session that first announced it; the sender is stored across upserts of the
    `messageId`) is `unreported`. An incoming `session_message` that names no sender counts as
    reported: an Agent with no evidence of who sent the message omits `senderSessionId` and does
    not assume the parent (`subagents.mdx:269`, `prompt-lifecycle.mdx:153-156`). Incoming means
    its recipient, once stored, is the child or absent. A child that never produces output is not
    judged, and a child already in `user_message_tasks` is left out of `judged`."""
    result = ChildTasks()
    parents: dict[str, str] = {}
    senders: dict[tuple[str, str], str | None] = {}
    recipients: dict[tuple[str, str], str | None] = {}
    tasked: set[str] = set()  # children told the task, either way
    started: set[str] = set()
    user_message_children: set[str] = set()  # `ACP-SUBAGENT-011`'s, not judged by 012
    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        outer = params.get("sessionId")
        if not isinstance(update, dict) or not isinstance(outer, str):
            continue
        kind = update.get("sessionUpdate")
        if kind == "subagent_update":
            child = update.get("sessionId")
            if (
                isinstance(child, str)
                and outer in known
                and child != outer
                and child not in client_sessions
            ):
                parents.setdefault(child, outer)
            continue
        if outer not in parents or outer in started:
            continue
        if kind in _USER_MESSAGE_KINDS:
            tasked.add(outer)
            user_message_children.add(outer)
            result.user_message_tasks.append(
                f"child {outer!r} has a {kind} before its first agent output; the task a parent "
                f"gives a child is a `session_message`, not the user's"
            )
        elif kind == "session_message" and isinstance(update.get("messageId"), str):
            key = (outer, update["messageId"])
            senders[key] = _patched(senders.get(key), update, "senderSessionId")
            recipients[key] = _patched(recipients.get(key), update, "recipientSessionId")
            no_sender = senders[key] is None and recipients[key] in (None, outer)
            if senders[key] == parents[outer] or no_sender:
                tasked.add(outer)
        elif kind in _CHILD_OUTPUT_KINDS:
            started.add(outer)
            result.started += 1
            if outer not in user_message_children:
                result.judged += 1
            if outer not in tasked:
                result.unreported.append(
                    f"child {outer!r} produced agent output before an incoming `session_message` "
                    f"from its parent {parents[outer]!r}"
                )
    return result


@dataclass
class SessionMessageStreams:
    """What `session_message_streams` found: how many session-directed messages were streamed (got
    a `session_message_chunk`) and the ones whose participants came only after the first chunk."""

    streamed: int = 0
    late_participants: list[str] = field(default_factory=list)


def session_message_streams(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> SessionMessageStreams:
    """Replay the agent's `session_message` / `session_message_chunk` updates in wire order and
    judge the participant-ordering rule (`docs/protocol/v2/draft/prompt-lifecycle.mdx`
    "Session-directed messages"): participant IDs go on the first `session_message` when
    available, before the first chunk of a streamed message.

    A message is `(params.sessionId, messageId)`. Whether the participants were available
    cannot be seen, so a message is flagged only when it is streamed, none of its participant IDs
    was stored when its first chunk arrived (no upsert yet, or one without them) and some upsert
    for it supplies one later, evidence that the agent knew them. A message that never names a
    participant, or has one stored at its first chunk, is not flagged. Participant IDs follow the
    patch convention across upserts (omitted keeps, `null` clears)."""
    result = SessionMessageStreams()
    stored: dict[tuple[str, str], tuple[str | None, str | None]] = {}
    at_first_chunk: dict[tuple[str, str], bool] = {}
    later: set[tuple[str, str]] = set()
    for _msg, method, params, _known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        outer = params.get("sessionId")
        if not isinstance(update, dict) or not isinstance(outer, str):
            continue
        kind = update.get("sessionUpdate")
        message_id = update.get("messageId")
        if kind not in ("session_message", "session_message_chunk") or not isinstance(message_id, str):
            continue
        key = (outer, message_id)
        if kind == "session_message_chunk":
            if key not in at_first_chunk:
                at_first_chunk[key] = any(value is not None for value in stored.get(key, (None, None)))
            continue
        sender, recipient = stored.get(key, (None, None))
        sender = _patched(sender, update, "senderSessionId")
        recipient = _patched(recipient, update, "recipientSessionId")
        stored[key] = (sender, recipient)
        if key in at_first_chunk and not at_first_chunk[key] and (sender or recipient):
            later.add(key)
    for key, had_participants in at_first_chunk.items():
        result.streamed += 1
        if not had_participants and key in later:
            result.late_participants.append(
                f"session_message {key[1]!r} on session {key[0]!r} was streamed with "
                f"`session_message_chunk` before any `session_message` upsert named its participants; "
                f"participant IDs go on the first message when available (Completed RFD)"
            )
    return result


@dataclass
class ChildConfigSelects:
    """What `child_config_selects` found: how many select options a child reported and the ones
    that offer a value other than the current one."""

    selects: int = 0
    with_choices: list[str] = field(default_factory=list)


def child_config_selects(
    transcript: list[TranscriptEntry], client_sessions: set[str]
) -> ChildConfigSelects:
    """Replay the agent's traffic in wire order and judge the child configuration rule
    (`subagents.mdx:254-256`, "Configuration"): a select option in a `config_option_update` for an
    announced child offers only its current value, because no Client-initiated configuration
    change is permitted on a child. Values are counted across option groups. Updates for a
    session the client created, or for a child not yet announced (`child_session_traffic`'s), are
    not judged, and neither are boolean options."""
    result = ChildConfigSelects()
    for _msg, method, params, known in _wire_messages(transcript, client_sessions):
        update = params.get("update") if method == "session/update" else None
        outer = params.get("sessionId")
        if (
            not isinstance(update, dict)
            or update.get("sessionUpdate") != "config_option_update"
            or outer not in known
            or outer in client_sessions
            or not isinstance(update.get("configOptions"), list)
        ):
            continue
        for option in update["configOptions"]:
            if not isinstance(option, dict) or option.get("type") != "select":
                continue
            entries = option.get("options")
            if not isinstance(entries, list) or not entries:
                continue
            values = []
            for entry in entries:
                nested = entry.get("options") if isinstance(entry, dict) else None
                values.extend(nested if isinstance(nested, list) else [entry])
            values = [item.get("value") for item in values if isinstance(item, dict)]
            result.selects += 1
            extra = [value for value in values if value != option.get("currentValue")]
            if extra:
                result.with_choices.append(
                    f"config_option_update for child {outer!r}: select {option.get('configId')!r} "
                    f"has current value {option.get('currentValue')!r} but also offers {extra!r}; "
                    f"a child permits no Client-initiated configuration change (draft docs)"
                )
    return result


def flatten_select_values(options: Any) -> list[Any]:
    """`SessionConfigSelectOptions` is `anyOf` a flat array of `{value, name, ...}` or a grouped
    array of `{groupId, name, options: [{value, ...}]}` -- flatten either shape down to the set
    of legal `value`s."""
    values: list[Any] = []
    for entry in options or []:
        if not isinstance(entry, dict):
            continue
        if "value" in entry:
            values.append(entry["value"])
        elif "options" in entry:
            for sub in entry["options"]:
                if isinstance(sub, dict) and "value" in sub:
                    values.append(sub["value"])
    return values


def config_state(options: Any) -> dict[Any, Any]:
    """`{configId: currentValue}` of a `configOptions` list, for before/after comparisons."""
    return {
        option["configId"]: option.get("currentValue")
        for option in options or []
        if isinstance(option, dict) and "configId" in option
    }


def config_updates(entries: list[Any], session_id: str) -> list[dict[str, Any]]:
    """Every `config_option_update` `session/update` for `session_id` among received `entries`."""
    return [
        message
        for entry in entries
        if entry.direction is Direction.RECEIVED
        for message in iter_messages(entry)
        if message.get("method") == "session/update"
        and isinstance(message.get("params"), dict)
        and message["params"].get("sessionId") == session_id
        and isinstance(message["params"].get("update"), dict)
        and message["params"]["update"].get("sessionUpdate") == "config_option_update"
    ]


def is_response_line(entry: TranscriptEntry) -> bool:
    """True if `entry` carries a reply: any JSON-RPC object without `method`, bare or inside an
    array line, even a malformed one missing `id`/`result`/`error`.

    The one rule every "a notification gets no response" check uses. ACP and JSON-RPC 2.0
    §4.1/§6 forbid only *replies* to a notification. The agent's own notifications and agent ->
    client requests carry `method`, are not replies, and may arrive at any time after
    `initialize`. A non-JSON line is not a reply either; the transport rows judge it."""
    return any("method" not in msg for msg in iter_messages(entry))


async def first_response_within(agent: AgentProcess, quiet: float) -> TranscriptEntry | None:
    """Wait up to `quiet` seconds for a reply (`is_response_line`) and return it, or `None` if
    none arrived. Agent-initiated messages read meanwhile are skipped and left in
    `agent.pending()`. An agent -> client request among them is left unanswered, like in every
    other wait outside `run_prompt`: the check is about what the agent sends, not about driving
    it further. `AgentExited` propagates."""
    try:
        return await agent.wait_for_message(is_response_line, timeout=quiet)
    except AgentTimeout:
        return None


def is_agent_initiated(entry: TranscriptEntry) -> bool:
    """True if `entry` is a single JSON-RPC object carrying `method` -- a notification or an
    agent -> client request the agent initiated on its own. Such a line may arrive at any time
    after `initialize`, so it is never the reply a check is waiting for.

    Always False for an array: ACP v2 has no batches, so an array is never an agent-initiated
    message, and a probe waiting for its reply must see it instead of skipping past it."""
    parsed = entry.parsed
    return isinstance(parsed, dict) and "method" in parsed


async def next_reply_line(agent: AgentProcess, timeout: float) -> TranscriptEntry:
    """Return the first line within `timeout` that is not agent-initiated
    (`is_agent_initiated`), for the caller to judge as the reply it waits for. Anything else --
    a response object, but also an array or a non-JSON or otherwise malformed line -- is
    returned as-is, so the caller still judges the reply's shape. Skipped lines stay in
    `agent.pending()`, and an agent -> client request among them is left unanswered. `AgentTimeout`/`AgentExited` propagate."""
    return await agent.wait_for_message(lambda entry: not is_agent_initiated(entry), timeout=timeout)


async def probe_behaviour(
    read: Awaitable[TranscriptEntry],
    on_reply: Callable[[TranscriptEntry], str],
) -> str:
    """Run one already-started read `read` and classify the outcome as "silent" / "agent exited
    (exit_code=...)" / whatever `on_reply` returns for a reply that did arrive.

    Shared by the near-identical "did the agent stay silent, exit, or reply" INFORMATIONAL
    probes across `test_informational.py` and `test_cancel.py` -- only the
    common `AgentTimeout`/`AgentExited` ladder is identical between them; each site still
    supplies its own read call (a specific
    `wait_for_response`/`wait_for_message`/`read_line`, each with its own predicate/timeout) and
    its own `on_reply` classifier, since what counts as "a reply" differs (a JSON-RPC
    error/result split vs. a raw-text dump)."""
    try:
        entry = await read
    except AgentTimeout:
        return "silent"
    except AgentExited as exc:
        return f"agent exited (exit_code={exc.exit_code!r})"
    else:
        return on_reply(entry)


def update_of(entry: TranscriptEntry) -> dict[str, Any] | None:
    """Extract the `update` payload from a `session/update` transcript entry, or `None` if the
    entry is not a well-formed `session/update` notification."""
    msg = entry.parsed
    if not isinstance(msg, dict) or msg.get("method") != "session/update":
        return None
    params = msg.get("params")
    if not isinstance(params, dict):
        return None
    update = params.get("update")
    return update if isinstance(update, dict) else None


def skip_if_version_mismatch(init_result: dict[str, Any]) -> None:
    """Skip with the `VERSION-MISMATCH: ` marker (`tck.common.plugin`'s `_VERSION_MISMATCH_MARKER`
    substring, scanned by `_build_report()` to set `Verdict.blocked_by_version_mismatch`) unless
    `init_result`'s negotiated `protocolVersion` is this suite's own `PROTOCOL_VERSION` (2).

    An agent that honestly negotiates down to a lower version (e.g. a v1-only agent answering `1`
    to a v2 client -- see `ACP-INIT-201`) is not thereby
    "broken": the negotiation itself is judged normally by `ACP-INIT-001`/`003`/`201`/`202`/`208`, which
    only ever assert on the negotiation outcome, never on the *shape* of the result payload. But
    a test that goes on to assert v2-only shape requirements against that same result -- `info`
    being REQUIRED (`ACP-INIT-004`), capability markers being objects (`ACP-INIT-204`), or the
    exchange validating against the v2 schema (`ACP-SCHEMA-001`) -- cannot honestly judge a
    result the agent never claimed was v2-shaped; call this right after such a test has its own
    `init_result` in hand, before evaluating any v2-shape assertion.

    Unlike `tck.common.plugin`'s `_tck_capability_gate`, which only runs for
    `@pytest.mark.capability(...)`-marked tests sharing the session-scoped
    `agent_initialize_result` fixture, every test in `test_initialize.py` spawns its own fresh
    process and sends its own `initialize` (so a probe's connection state is never inherited
    from the cached handshake) -- so this has to be called explicitly rather than picked up by
    an autouse fixture.
    """
    negotiated = init_result.get("protocolVersion")
    if negotiated != PROTOCOL_VERSION:
        pytest.skip(
            f"VERSION-MISMATCH: negotiated protocolVersion={negotiated!r}, expected "
            f"{PROTOCOL_VERSION!r} -- this agent does not speak v2, so its result cannot be "
            "judged against v2-only shape requirements"
        )


def advertises_session(init_result: dict[str, Any] | None) -> bool:
    """Whether an `initialize` result advertises `capabilities.session` (object marker: present
    and non-null). Only `initialize` is unconditional in v2, so a test that is not
    `capabilities.session`-gated must not call `session/*` methods unless this holds; it falls
    back to `_`-prefixed probe traffic instead. A v1-shaped result has no `capabilities`."""
    capabilities = init_result.get("capabilities") if isinstance(init_result, dict) else None
    return isinstance(capabilities, dict) and capabilities.get("session") is not None


def cancel_race_peek(timeout: float) -> float:
    """Like v1's `cancel_race_peek` (same formula, deliberately re-implemented rather than
    imported): a short, bounded look for a line that may already be sitting in the pipe, used by
    `run_prompt` right after it decides the turn has ended, to give a trailing/out-of-order
    response (e.g. `on_action`'s) one last chance to be captured before returning."""
    return max(0.05, min(0.5, timeout / 50))


def quiet_period(timeout: float) -> float:
    """v2 twin of v1's `quiet_period` (identical formula, deliberately re-implemented rather than
    imported -- honest duplication, not shared machinery): the heuristic "nothing more is
    coming" wait used by probes that conclude absence (e.g. `ACP-INFO-PARSE-001`'s "did the
    agent reply at all") -- derived from `--tck-timeout` rather than a hard-coded sub-second
    constant, clamped to a sane range."""
    return max(0.5, min(2.0, timeout / 10))


# Stop reasons an agent may have reached on its own just before reading the trigger.
_RACE_PLAUSIBLE_STOP_REASONS = frozenset({"end_turn", "max_tokens", "max_turn_requests", "refusal"})


def race_plausible(stop_reason) -> bool:
    return (
        stop_reason is None
        or stop_reason in _RACE_PLAUSIBLE_STOP_REASONS
        or (isinstance(stop_reason, str) and stop_reason.startswith("_"))
    )


def response_error(turn) -> dict | None:
    msg = turn.response_entry.parsed
    error = msg.get("error") if isinstance(msg, dict) else None
    return error if isinstance(error, dict) else None


def skip_if_turn_end_race_not_exercised(
    agent,
    turn,
    record_property,
    *,
    race_window: float,
    trigger_at_index: int | None,
    trigger_method: str,
    verb: str,
    property_prefix: str,
) -> None:
    """Shared race gate for the rows triggered by `session/cancel`, `session/close` or
    `session/delete` mid-turn; see `test_cancel.py`'s module docstring for the rules. Only ever
    SKIPs or returns; never asserts."""
    if trigger_at_index is None:
        pytest.skip(f"{verb} not exercised: the turn ended before {trigger_method} could be sent")
    record_property(f"acp_tck_{property_prefix}_state_at_trigger", turn.state_at_cancel)
    if response_error(turn) is not None and turn.response_index < trigger_at_index:
        pytest.skip(
            f"{verb} not exercised: session/prompt was rejected before {trigger_method} was sent"
        )
    if turn.idle_update is None:
        return  # error response with no foreground work: judged by the caller
    stop_reason = turn.stop_reason
    if stop_reason == "cancelled" or not race_plausible(stop_reason):
        return
    trigger_timestamp = agent.transcript[trigger_at_index].timestamp
    elapsed_ms = (turn.idle_update.timestamp - trigger_timestamp) * 1000
    record_property(f"acp_tck_{property_prefix}_race_window_ms", f"{race_window * 1000:.0f}")
    if elapsed_ms < race_window * 1000:
        record_property(f"acp_tck_{property_prefix}_race_ms", f"{elapsed_ms:.0f}")
        pytest.skip(
            f"{verb} not exercised: idle arrived {elapsed_ms:.0f} ms after {trigger_method} "
            f"(within the race window) with stopReason {stop_reason!r} -- the agent may simply "
            "have finished before reading it"
        )


ACTIVE_STATES = frozenset({"running", "requires_action"})
"""The foreground-active `state_update.state` values (prompt-lifecycle.mdx:166,1355). Work may
start directly in `requires_action` (prompt-lifecycle.mdx:1362-1364), so both count as "active"."""


def is_active_state(state: Any) -> bool:
    """Whether `state` is in `ACTIVE_STATES`; a non-string (even unhashable) value never is."""
    return isinstance(state, str) and state in ACTIVE_STATES


def session_state_update(msg: dict[str, Any], session_id: str) -> dict[str, Any] | None:
    """The `update` payload if `msg` is a `session/update` `state_update` for `session_id`, else
    `None`. A child session's state (announced via `subagent_update`) is never the parent's."""
    if msg.get("method") != "session/update":
        return None
    params = msg.get("params")
    if not isinstance(params, dict) or params.get("sessionId") != session_id:
        return None
    update = params.get("update")
    if isinstance(update, dict) and update.get("sessionUpdate") == "state_update":
        return update
    return None


BACKGROUND_ID_FIELDS = {"terminal": "terminalId", "tool_call": "toolCallId", "subagent": "sessionId"}
"""The id field of each defined `background` item type (`#/$defs/BackgroundWork`)."""


def background_keys(update: dict[str, Any]) -> set[tuple[str, str]] | None:
    """`(type, id)` of every defined-type item in a `state_update`'s `background` list, or
    `None` when the list is omitted, `null` or not an array: not reported
    (prompt-lifecycle.mdx:217-218). Items of other types, or without a string id, are left out."""
    items = update.get("background")
    if not isinstance(items, list):
        return None
    keys = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        item_type = item.get("type")
        field_name = BACKGROUND_ID_FIELDS.get(item_type) if isinstance(item_type, str) else None
        if field_name is not None and isinstance(item.get(field_name), str):
            keys.add((item["type"], item[field_name]))
    return keys


def last_known_background(agent: AgentProcess, session_id: str) -> set[tuple[str, str]] | None:
    """`background_keys` of the last `state_update` for `session_id` already read on this
    connection, or `None` if there is none or it did not report a list."""
    keys = None
    for entry in agent.transcript:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            update = session_state_update(msg, session_id)
            if update is not None:
                keys = background_keys(update)
    return keys


def permission_subject_keys(params: dict[str, Any]) -> set[tuple[str, str]]:
    """The `background` keys a `session/request_permission`'s `subject` references: a
    `tool_call` subject's `toolCall.toolCallId`, or a `command` subject's `toolCallId`/
    `terminalId` (tool-calls.mdx:272)."""
    subject = params.get("subject")
    if not isinstance(subject, dict):
        return set()
    keys = set()
    if subject.get("type") == "tool_call":
        tool_call = subject.get("toolCall")
        if isinstance(tool_call, dict) and isinstance(tool_call.get("toolCallId"), str):
            keys.add(("tool_call", tool_call["toolCallId"]))
    elif subject.get("type") == "command":
        if isinstance(subject.get("toolCallId"), str):
            keys.add(("tool_call", subject["toolCallId"]))
        if isinstance(subject.get("terminalId"), str):
            keys.add(("terminal", subject["terminalId"]))
    return keys


def last_known_state(agent: AgentProcess, session_id: str) -> Any:
    """The `state` of the last `state_update` for `session_id` already read on this connection,
    or `None` if none was. Seeds `run_prompt`'s notion of "active" so a prompt sent while earlier
    (e.g. agent-initiated) foreground work is still running is not misjudged."""
    state = None
    for entry in agent.transcript:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            update = session_state_update(msg, session_id)
            if update is not None:
                state = update.get("state")
    return state


PermissionPolicy = Literal[
    "allow", "reject_once", "unknown_option", "unknown_outcome", "cancelled", "error", "stale_option"
]
"""How `run_prompt` answers `session/request_permission` (until `session/cancel` is sent):
`allow` (the default) selects `allow_once`, else `allow_always`, else `reject_once`;
`reject_once` selects `reject_once`. When the policy's kinds are not offered it never picks
another option (a `*_always` would persist an approval or a standing deny in the operator's
agent): it sends `session/cancel` and answers `cancelled`. `unknown_option` selects an
`optionId` the agent never offered; `unknown_outcome` answers a `_`-prefixed custom outcome
(`UNKNOWN_PERMISSION_OUTCOME`); `cancelled` answers the `cancelled` outcome without sending
`session/cancel`; `error` answers a JSON-RPC error `-32603` (`PERMISSION_ERROR_CODE`), not a
result (docs/protocol/v2/draft/tool-calls.mdx:346). `stale_option` is for the second or later
request of a turn: it selects an `optionId` an earlier request offered that this one does not
(docs/protocol/v2/draft/tool-calls.mdx:350). The first request, and one with no such id, are
answered like `allow`, the latter with a note (`STALE_OPTION_UNAVAILABLE`) so the caller can skip."""

PERMISSION_ERROR_CODE = INTERNAL_ERROR
"""The JSON-RPC error code the `error` policy answers with."""

STALE_OPTION_UNAVAILABLE = (
    "no optionId offered on an earlier request was absent from this one, so there was no stale id to select"
)
"""The note `permission_outcome` returns for a second or later request under `stale_option` when
every earlier `optionId` is offered again (an agent with constant option ids)."""

UNKNOWN_PERMISSION_OPTION_ID = "_tck_unoffered_option"
"""The `optionId` the `unknown_option` policy selects (`_`-prefixed per the extensibility rule)."""

UNKNOWN_PERMISSION_OUTCOME = "_tck_unknown"
"""The `outcome` the `unknown_outcome` policy answers. A legal custom value: the outcome is an
open enum (`#/$defs/RequestPermissionOutcome`, `other` branch) and `_` marks an extension."""


def permission_error() -> dict[str, Any]:
    """The answer the `error` policy gives: `{"error": {...}}`, which `permission_reply` sends as
    a JSON-RPC error response. A `RequestPermissionOutcome` always has an `outcome` key."""
    return {"error": {"code": PERMISSION_ERROR_CODE, "message": "Internal error"}}


def permission_reply(request_id: Any, answer: dict[str, Any]) -> dict[str, Any]:
    """The JSON-RPC response to a permission request for `answer` (an outcome, or
    `permission_error()`)."""
    if "error" in answer:
        return {"jsonrpc": "2.0", "id": request_id, "error": answer["error"]}
    return {"jsonrpc": "2.0", "id": request_id, "result": {"outcome": answer}}


def _option_ids(options: Any) -> set[str]:
    """The string `optionId`s of `options`, tolerating malformed entries."""
    if not isinstance(options, list):
        return set()
    return {o["optionId"] for o in options if isinstance(o, dict) and isinstance(o.get("optionId"), str)}


def permission_outcome(
    options: Any, policy: PermissionPolicy, offered_before: frozenset[str] | set[str] = frozenset()
) -> tuple[dict[str, Any], str | None]:
    """The answer for `policy` (a `RequestPermissionOutcome`, or `permission_error()` for the
    `error` policy), plus a note when the preferred option kind was not offered (else `None`).
    Options are picked by `kind`, never by position. `offered_before` is the `optionId`s the
    turn's earlier requests offered, which only `stale_option` reads: the first request (empty)
    is answered like `allow`, with no note; a later one with no id absent from `options` gets
    `STALE_OPTION_UNAVAILABLE`.

    `allow`: `allow_once`, else `allow_always` (noted), else `reject_once` (noted).
    `reject_once`: `reject_once` only. Neither ever selects a `*_always` it was not asked for:
    with none of its kinds offered it answers `cancelled` *with a note*, and the caller must
    then send `session/cancel` first, as a conforming client does before answering a pending
    permission request `cancelled`. Tolerates malformed options."""
    if policy == "cancelled":
        return {"outcome": "cancelled"}, None
    if policy == "unknown_option":
        return {"outcome": "selected", "optionId": UNKNOWN_PERMISSION_OPTION_ID}, None
    if policy == "unknown_outcome":
        return {"outcome": UNKNOWN_PERMISSION_OUTCOME}, None
    if policy == "error":
        return permission_error(), None
    if policy == "stale_option":
        stale = sorted(offered_before - _option_ids(options))
        if stale:
            return {"outcome": "selected", "optionId": stale[0]}, None
        outcome, note = permission_outcome(options, "allow")
        if not offered_before:
            return outcome, note
        return outcome, STALE_OPTION_UNAVAILABLE if note is None else f"{STALE_OPTION_UNAVAILABLE}; {note}"
    candidates = [o for o in options if isinstance(o, dict)] if isinstance(options, list) else []

    def first_of_kind(kind: str) -> dict[str, Any] | None:
        return next((o for o in candidates if o.get("kind") == kind), None)

    if policy == "reject_once":
        preferences = [("reject_once", None)]
        missing = "agent offered no reject_once option"
    else:
        preferences = [
            ("allow_once", None),
            ("allow_always", "allow_always selected (allow_once not offered)"),
            ("reject_once", "reject_once selected (no allow option offered)"),
        ]
        missing = "agent offered no allow_once, allow_always or reject_once option"
    for kind, note in preferences:
        chosen = first_of_kind(kind)
        if chosen is not None:
            return {"outcome": "selected", "optionId": chosen.get("optionId")}, note
    return {"outcome": "cancelled"}, missing


def client_cancelled(agent: AgentProcess, session_id: str, since: int) -> bool:
    """Whether the TCK has sent `session/cancel` for `session_id` at or after transcript index
    `since`, whoever sent it (this turn's trigger or a driver on the same connection)."""
    for entry in agent.transcript[since:]:
        message = entry.parsed
        if (
            entry.direction is Direction.SENT
            and isinstance(message, dict)
            and message.get("method") == "session/cancel"
            and isinstance(message.get("params"), dict)
            and message["params"].get("sessionId") == session_id
        ):
            return True
    return False


def _answer_permission(
    options: Any, policy: PermissionPolicy, offered_before: frozenset[str] | set[str] = frozenset()
) -> tuple[dict[str, Any], str | None]:
    """`permission_outcome`, recording any fallback note on the current test's report entry."""
    outcome, note = permission_outcome(options, policy, offered_before)
    if note is not None:
        record_test_property("acp_tck_permission_fallback", note)
    return outcome, note


def _same_request_id(a: Any, b: Any) -> bool:
    return type(a) is type(b) and a == b


def reported_cancelled_idle(agent: AgentProcess, session_id: str, since: int) -> bool:
    """Whether `session_id` reported `idle` with `stopReason: "cancelled"` in a `state_update` of
    its own at or after transcript index `since`."""
    for entry in agent.transcript[since:]:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            update = session_state_update(msg, session_id)
            if update is not None and update.get("state") == "idle" and update.get("stopReason") == "cancelled":
                return True
    return False


@dataclass
class HeldRequest:
    """A `session/request_permission` of another session (a subagent's) that `run_prompt` holds
    unanswered (`ChildPermissionHold`)."""

    request_id: Any
    session_id: str
    options: Any
    index: int
    """Transcript index of the request."""
    subject: frozenset[tuple[str, str]] = frozenset()
    """The `background` keys its `subject` references (`permission_subject_keys`)."""
    withdrawn_at: int | None = None
    """Transcript index of the agent's `$/cancel_request` naming it, read while it was held."""
    answered_on: str | None = None
    """Why the TCK answered it: `"cancel_request"` (withdrawn), `"released"` (the caller released
    it), `"turn_end"` or `"timeout"`; `None` while held."""
    answered_at: int | None = None
    """Transcript index of the TCK's answer."""


@dataclass
class ChildPermissionHold:
    """`run_prompt`'s hold mode for the permission requests of sessions other than the prompted
    one (v2): each is left unanswered until the agent withdraws it with `$/cancel_request`
    (answered `cancelled`), the caller `release`s it, or the turn ends. The caller keeps the
    object, so it can see the requests while the turn is still running."""

    policy: PermissionPolicy = "allow"
    requests: list[HeldRequest] = field(default_factory=list)

    def pending(self, sessions: Any = None) -> list[HeldRequest]:
        """The still-held requests, of `sessions` only when given."""
        return [
            held
            for held in self.requests
            if held.answered_on is None and (sessions is None or held.session_id in sessions)
        ]

    def find(self, request_id: Any) -> HeldRequest | None:
        return next((held for held in self.requests if _same_request_id(held.request_id, request_id)), None)

    async def answer(self, agent: AgentProcess, held: HeldRequest, reason: str, outcome: dict[str, Any]) -> None:
        """Answer `held` with `outcome`, once."""
        if held.answered_on is not None:
            return
        held.answered_on = reason
        start = len(agent.transcript)
        await agent.send_message(permission_reply(held.request_id, outcome))
        # Another task may read lines while the write drains, so find the answer itself.
        held.answered_at = next(
            index
            for index in range(start, len(agent.transcript))
            if agent.transcript[index].direction is Direction.SENT
        )

    async def release(self, agent: AgentProcess, sessions: Any) -> int:
        """Answer every still-held request of `sessions` per `policy`, as a user who answers the
        prompt would: a response that arrives after the work was cancelled still resolves its
        request (`subagents.mdx:424`). When no option fits the policy it is answered `cancelled`,
        without any `session/cancel`. Returns how many were answered."""
        released = self.pending(sessions)
        for held in released:
            outcome, _note = _answer_permission(held.options, self.policy)
            await self.answer(agent, held, "released", outcome)
        return len(released)


@dataclass(frozen=True)
class PromptTurn:
    """The outcome of one v2 `session/prompt` turn driven by `run_prompt`.

    Unlike v1's `PromptTurn` (whose `response_entry` *is* the turn result), v2's response is only
    an acceptance receipt -- the turn's outcome is learned from `state_update` notifications.
    """

    session_id: str
    response_entry: TranscriptEntry
    """The `session/prompt` response (the acceptance receipt, or a JSON-RPC error)."""
    response_index: int
    """Transcript line index of `response_entry`."""
    message_id: str | None
    """The response result's `messageId` if it is a string; `None` otherwise."""
    idle_update: TranscriptEntry | None
    """The `session/update` carrying the turn-ending idle, or `None` when the turn ended with an
    error response and no foreground work (`terminated_by == "error"`)."""
    idle_index: int | None = None
    """Transcript line index of `idle_update` (an array line's own index)."""
    stop_reason: Any = None
    """The turn-ending idle's `stopReason` exactly as sent (missing and `null` both read as
    `None`); validity is the caller's job."""
    terminated_by: str = "idle"
    """`"idle"` (an idle after an active state), `"idle_without_active"` (the confirmed fallback:
    a stopReason-bearing idle with no active state before it), or `"error"`."""
    active_seen: bool = False
    """Whether the session was active at any point: `running`/`requires_action` observed during
    the turn, or already the last known state when the prompt was sent."""
    requires_action_seen: bool = False
    states: list[tuple[int, dict[str, Any]]] = field(default_factory=list)
    """`(transcript_index, update)` for every `state_update` of `session_id` during the turn."""
    updates: list[tuple[int, TranscriptEntry]] = field(default_factory=list)
    """`(transcript_index, entry)` for every `session/update` observed during the turn, in wire
    order, whatever `sessionId` it carried (`ACP-PROMPT-002` judges attribution)."""
    client_requests_seen: list[TranscriptEntry] = field(default_factory=list)
    """Every agent -> client request (answered by the mock client) and every agent -> client
    notification other than `session/update` (e.g. `$/cancel_request`, or an undefined method,
    for `ACP-CLIENTCAP-202`) observed during the turn."""
    permission_requests: list[tuple[int, TranscriptEntry]] = field(default_factory=list)
    """`(transcript_index, entry)` for every `session/request_permission` observed during the
    turn, whatever `sessionId` it carried, so it can be merged with `updates` in wire order."""
    cancelled_at_index: int | None = None
    """Transcript index of the `session/cancel` sent for this turn, or `None` if none was."""
    state_at_cancel: Any = None
    """The session's last known `state` when the trigger (cancel or `on_action`) fired. With
    `cancel_after_action`, the state when `on_action` fired, before the delayed cancel."""
    held_permission: TranscriptEntry | None = None
    """In `hold_permission` mode, the `session/request_permission` that was pending, unanswered,
    when the trigger fired."""
    held_cancel_request_index: int | None = None
    """Transcript index of the first agent `$/cancel_request` naming `held_permission` that
    `run_prompt` read while the request was still unanswered, before or after the turn-ending
    idle."""
    held_answered_on: str | None = None
    """What made `run_prompt` answer `held_permission` `cancelled`: `"cancel_request"` (the agent
    withdrew it), `"turn_end"` (the turn ended with it still pending), `"timeout"` (the turn had
    not ended by the deadline), or `None` if it was never answered."""
    action_response: TranscriptEntry | None = None
    """The response to `on_action`'s request, if it fired and was answered within the turn."""
    action_sent_at_index: int | None = None
    """Transcript index at which `on_action`'s request was sent."""
    permission_fallbacks: list[str] = field(default_factory=list)
    """A note per `session/request_permission` answered with other than the preferred option
    kind (`permission_outcome`), including one for listed background work that the policy could
    not satisfy (answered `cancelled`, no `session/cancel`); also recorded as the
    `acp_tck_permission_fallback` property."""
    permission_cancels: list[str] = field(default_factory=list)
    """A note per other `session/request_permission` the policy could not satisfy: the mock
    client sent `session/cancel` and answered `cancelled` instead. Also recorded as the
    `acp_tck_permission_fallback` property."""
    permission_cancel_indices: list[int] = field(default_factory=list)
    """The transcript index of the request behind each `permission_cancels` note."""
    stale_option_probes: list[tuple[int, str]] = field(default_factory=list)
    """`(transcript_index, optionId)` for every request the `stale_option` policy answered with an
    `optionId` an earlier request of the same session offered and the request did not."""


async def run_prompt(
    agent: AgentProcess,
    session_id: str,
    blocks: list[dict[str, Any]],
    *,
    on_cancel: bool = False,
    on_action: Callable[[], Awaitable[Any]] | None = None,
    action_cancels: bool = True,
    cancel_wait: float = 0.5,
    cancel_meta: dict[str, Any] | None = None,
    hold_permission: bool = False,
    answer_held: bool = True,
    hold_children: ChildPermissionHold | None = None,
    cancel_after_action: float | None = None,
    permission: PermissionPolicy = "allow",
    extra_params: dict[str, Any] | None = None,
    timeout: float,
) -> PromptTurn:
    """Drive one v2 `session/prompt` turn to its end, acting as a minimal mock client.

    The response is only an acceptance receipt; the turn's end is learned from `state_update`s
    for `session_id` (a child session's states never count). The whole turn has
    one deadline of `timeout`, not one per wait; an agent that does not reach a turn end within
    it raises `AgentTimeout`. A `-32000` answer to the prompt, or to the `on_action` request unless
    that is a second `session/prompt`, SKIPs (`skip_if_auth_required`): nothing was judged.

    **Turn-end predicate.** `active` starts as "the session's last known state is `running` or
    `requires_action`" and becomes true on either state during the turn. Then, once the response
    has been read:
    - the first `idle` after an active state ends the turn, whatever its `stopReason` (it is
      SHOULD, and may be omitted; prompt-lifecycle.mdx:1216) -- `terminated_by="idle"`. The idle
      may arrive before or after the response (prompt-lifecycle.mdx:407). One read before the response is only a
      candidate: it ends the turn once `quiet_period(timeout)` passes after the response with no
      active state, and an active state voids it, because it may end earlier work rather than
      this prompt's (a prompt sent during active work may be held until that work ends,
      prompt-lifecycle.mdx:419-423);
    - an error response with no active state ends the turn after a short peek finds none
      (a rejection with no foreground work needs no state transition, prompt-lifecycle.mdx:434) --
      `terminated_by="error"`. If work is active, the driver keeps waiting for the idle the
      agent still owes (prompt-lifecycle.mdx:434,1249);
    - fallback for agents that never report an active state: an `idle` carrying a `stopReason`
      ends the turn once `quiet_period(timeout)` passes with no active state after it and after
      the response -- `terminated_by="idle_without_active"`. An active state inside that window
      voids it, since repeated idle snapshots may carry the previous stopReason (prompt-lifecycle.mdx:1366-1369).
    `unknown` and custom states are recorded but neither start nor end a turn.

    The trigger (`on_cancel`/`on_action`) fires on the first transition to an active state, after
    a short race-aware peek, or once `cancel_wait` elapses. With `hold_permission=True` (needs a
    trigger), it instead fires when the first `session/request_permission` for `session_id`
    arrives, and that request is held: left unanswered, because after `session/cancel` the agent
    must stop waiting for it (prompt-lifecycle.mdx:1477,1485). It is answered `cancelled`
    only when the agent withdraws it with `$/cancel_request` (the client then answers it,
    cancellation.mdx:30; tool-calls.mdx:330), when the turn ends (after `quiet_period(timeout)`
    for a late `$/cancel_request`), or when `timeout` expires with the turn still open: then the
    driver answers it and waits `quiet_period(timeout)` more, so a caller can tell "ended only
    once answered" (`held_answered_on == "timeout"`) from "never ended" (`AgentTimeout`).
    `cancel_wait` remains the fallback trigger. With `answer_held=False` a withdrawal or the turn's end
    leaves the request unanswered, so the caller can send a late answer; the deadline still answers it.

    With `hold_children` (a `ChildPermissionHold` the caller keeps), every
    `session/request_permission` carrying another session's ID (a subagent's) is held instead
    of answered, and a trigger without `hold_permission` fires when the first one arrives. A held
    request is answered `cancelled` once the agent withdraws it with `$/cancel_request`, or when
    the caller releases it (`ChildPermissionHold.release`). When the turn ends, the driver waits
    `quiet_period(timeout)` for late withdrawals, then answers the rest: `cancelled` for a
    session that reported its own cancelled `idle` after the TCK cancelled it (the Client MAY
    answer then, and leaves the request open before that, `subagents.mdx:423`), else per
    `permission`. At the deadline it answers them the same way, once; requests read after that
    are answered as without the hold.

    `on_action` is assumed to cancel the foreground work (`session/close`, a delete): once it
    fired, foreground permission requests of the prompted session are answered `cancelled`. With
    `action_cancels=False` (an action that leaves the turn running, such as `session/set_title`)
    they are answered per `permission` until a `session/cancel` is sent.

    With `on_cancel`, `on_action` and `cancel_after_action` all set, the trigger fires only
    `on_action`. `session/cancel` follows once the action's response arrives or
    `cancel_after_action` seconds pass, unless the turn has ended by then (`cancelled_at_index`
    then stays `None`). Until it is sent, permission requests are answered per `permission`.

    While waiting, `session/request_permission` is answered per `permission` (see
    `PermissionPolicy`; options are picked by `kind`, never by position), or `cancelled` for the
    prompted session once the trigger has fired; any other
    agent -> client request gets `-32601` (the mock client advertises no capabilities).
    A request whose `subject` names an item in the session's latest `background` list is
    background work, which `session/cancel` does not cover (prompt-lifecycle.mdx:1471,1477;
    tool-calls.mdx:272): it is never held and is always answered per `permission`, and if the
    policy's kinds are not offered it is answered `cancelled` without `session/cancel`. A
    `state_update` that omits the list leaves none known (prompt-lifecycle.mdx:218).

    v2 lets a client prompt in any state (prompt-lifecycle.mdx:419), but `run_prompt` cannot
    attribute an idle to one of several outstanding prompts, so callers serialize prompts per
    session. A second prompt during the turn is sent raw, as `on_action` (see
    `prompt_during_active_work`).
    """
    seed_state = last_known_state(agent, session_id)
    latest_background = last_known_background(agent, session_id)
    params = {"sessionId": session_id, "prompt": blocks}
    if extra_params:
        params.update(extra_params)
    turn_start = len(agent.transcript)
    prompt_id = await agent.send_request("session/prompt", params)

    loop = asyncio.get_running_loop()
    overall_deadline = loop.time() + timeout
    peek_timeout = cancel_race_peek(timeout)
    confirm_window = quiet_period(timeout)

    response_entry: TranscriptEntry | None = None
    response_index: int | None = None
    response_at: float | None = None
    response_error = False
    message_id: str | None = None
    active = is_active_state(seed_state)
    active_seen = active
    requires_action_seen = False
    last_state = seed_state
    states: list[tuple[int, dict[str, Any]]] = []
    idle_update: TranscriptEntry | None = None
    idle_index: int | None = None
    stop_reason: Any = None
    terminated_by: str | None = None
    # (entry, line_index, stopReason, arrival time) of a stopReason-bearing idle with no active
    # state before it -- see the fallback in the docstring.
    provisional: tuple[TranscriptEntry, int, Any, float] | None = None
    # (entry, line_index, stopReason) of an idle after an active state read before the response:
    # the candidate turn end (see the docstring).
    early_idle: tuple[TranscriptEntry, int, Any] | None = None
    error_end_deadline: float | None = None
    updates: list[tuple[int, TranscriptEntry]] = []
    client_requests_seen: list[TranscriptEntry] = []
    permission_requests: list[tuple[int, TranscriptEntry]] = []
    permission_fallbacks: list[str] = []
    permission_cancels: list[str] = []
    permission_cancel_indices: list[int] = []
    stale_option_probes: list[tuple[int, str]] = []
    offered_option_ids: dict[str, set[str]] = {}  # sessionId -> optionIds earlier requests offered
    cancelled_at_index: int | None = None
    state_at_cancel: Any = None
    held_permission: TranscriptEntry | None = None
    held_cancel_request_index: int | None = None
    held_answered_on: str | None = None
    action_response: TranscriptEntry | None = None
    action_sent_at_index: int | None = None
    action_id: Any = None

    trigger_armed = on_cancel or on_action is not None
    trigger_on_active = trigger_armed and not hold_permission and hold_children is None
    trigger_sent = False
    # Cleared once the held child requests were answered at the turn end or the deadline.
    holding_children = hold_children is not None
    trigger_deadline = loop.time() + cancel_wait
    delay_cancel = on_cancel and on_action is not None and cancel_after_action is not None
    # When the delayed `session/cancel` is due (set once `on_action` fired).
    cancel_due: float | None = None

    async def _send_cancel() -> None:
        nonlocal cancelled_at_index
        cancel_params: dict[str, Any] = {"sessionId": session_id}
        if cancel_meta is not None:
            cancel_params["_meta"] = cancel_meta
        await agent.send_notification("session/cancel", cancel_params)
        cancelled_at_index = len(agent.transcript) - 1

    async def _fire_trigger() -> None:
        nonlocal trigger_sent, state_at_cancel, action_id, action_sent_at_index, cancel_due
        if trigger_sent:
            return
        trigger_sent = True
        state_at_cancel = last_state
        if on_cancel and cancelled_at_index is None and not delay_cancel:
            await _send_cancel()
        if on_action is not None:
            action_id = await on_action()
            action_sent_at_index = len(agent.transcript) - 1
            if delay_cancel:
                assert cancel_after_action is not None
                cancel_due = loop.time() + cancel_after_action

    async def _send_delayed_cancel_if_due() -> None:
        if cancel_due is None or cancelled_at_index is not None:
            return
        if action_response is not None or loop.time() >= cancel_due:
            await _send_cancel()

    def _cancel_pending() -> bool:
        """Whether a delayed `session/cancel` has yet to be sent."""
        return delay_cancel and cancelled_at_index is None

    async def _send_permission_answer(request_id: Any, outcome: dict[str, Any]) -> None:
        await agent.send_message(permission_reply(request_id, outcome))

    async def _answer_held(reason: str) -> None:
        """Answer the held permission request `cancelled`, once."""
        nonlocal held_answered_on
        if held_permission is None or held_answered_on is not None:
            return
        held_answered_on = reason
        await _send_permission_answer(held_permission.parsed["id"], {"outcome": "cancelled"})

    def _names_held(msg: dict[str, Any]) -> bool:
        """Whether `msg` (a `$/cancel_request`) names the held request's id, type included."""
        if held_permission is None:
            return False
        params = msg.get("params")
        if not isinstance(params, dict) or "requestId" not in params:
            return False
        request_id = params["requestId"]
        held_id = held_permission.parsed["id"]
        return type(request_id) is type(held_id) and request_id == held_id

    def _holding() -> bool:
        """Whether a held request (the prompted session's or another session's) is unanswered."""
        return (held_permission is not None and held_answered_on is None) or (
            holding_children and hold_children is not None and bool(hold_children.pending())
        )

    async def _answer_held_children(reason: str) -> None:
        """Answer every still-held request of another session (see the docstring) and stop
        holding new ones."""
        nonlocal holding_children
        if not holding_children or hold_children is None:
            return
        holding_children = False
        for held in hold_children.pending():
            if client_cancelled(agent, held.session_id, turn_start) and reported_cancelled_idle(
                agent, held.session_id, turn_start
            ):
                outcome: dict[str, Any] = {"outcome": "cancelled"}
            else:
                outcome, _note = _answer_permission(held.options, permission)
            await hold_children.answer(agent, held, reason, outcome)

    def _pending_end_deadline() -> float | None:
        """When a not-yet-final turn end (early idle, error peek or fallback idle) becomes
        final."""
        if response_entry is None or idle_update is not None:
            return None
        if early_idle is not None:
            assert response_at is not None
            return response_at + confirm_window
        if active:
            return None
        if response_error:
            return error_end_deadline
        if provisional is not None:
            assert response_at is not None
            return max(provisional[3], response_at) + confirm_window
        return None

    def _try_end() -> bool:
        nonlocal idle_update, idle_index, stop_reason, terminated_by
        if response_entry is None:
            return False
        if idle_update is not None:
            return True
        deadline = _pending_end_deadline()
        if deadline is None or loop.time() < deadline:
            return False
        if early_idle is not None:
            idle_update, idle_index, stop_reason = early_idle
            terminated_by = "idle"
        elif response_error:
            terminated_by = "error"
        else:
            assert provisional is not None
            idle_update, idle_index, stop_reason, _ = provisional
            terminated_by = "idle_without_active"
        return True

    async def _handle_one(entry: TranscriptEntry) -> None:
        """Dispatch one line. An array line is non-conformant (`ACP-TRANSPORT-001` judges it)
        but is still dispatched element by element, through synthetic per-item entries sharing
        the line's raw/timestamp, so the agent fails only that row; their recorded index is the
        line's own."""
        line_index = agent.transcript.index(entry)
        raw_msg = entry.parsed
        if isinstance(raw_msg, list):
            for item in raw_msg:
                if isinstance(item, dict):
                    await _handle_message(replace(entry, parsed=item), line_index)
        elif isinstance(raw_msg, dict):
            await _handle_message(entry, line_index)

    def _skip_if_action_auth_required(entry: TranscriptEntry) -> None:
        """SKIP when the `on_action` request was answered `-32000`: the turn it was meant to affect
        runs on, so the driver would otherwise wait out the deadline. A second `session/prompt` is
        not skipped: a `-32000` before insertion is one of its judged outcomes."""
        sent = agent.transcript[action_sent_at_index].parsed if action_sent_at_index is not None else None
        method = sent.get("method") if isinstance(sent, dict) else None
        if isinstance(method, str) and method != "session/prompt":
            skip_if_auth_required(entry, method)

    async def _handle_message(entry: TranscriptEntry, line_index: int) -> None:
        nonlocal response_entry, response_index, response_at, response_error, message_id
        nonlocal active, active_seen, requires_action_seen, last_state, provisional, early_idle
        nonlocal idle_update, idle_index, stop_reason, terminated_by, error_end_deadline
        nonlocal action_response, held_permission, cancelled_at_index, held_cancel_request_index
        nonlocal latest_background
        msg = entry.parsed
        if entry.matches_id(prompt_id):
            response_entry, response_index, response_at = entry, line_index, loop.time()
            if "error" in msg:
                skip_if_auth_required(entry, "session/prompt")
                response_error = True
                error_end_deadline = loop.time() + peek_timeout
            else:
                result = msg.get("result")
                if isinstance(result, dict) and isinstance(result.get("messageId"), str):
                    message_id = result["messageId"]
            return
        if action_id is not None and entry.matches_id(action_id):
            action_response = entry
            _skip_if_action_auth_required(entry)
            return

        method = msg.get("method")
        if method == "session/update":
            updates.append((line_index, entry))
            update = session_state_update(msg, session_id)
            if update is None:
                return
            state = update.get("state")
            states.append((line_index, update))
            last_state = state
            latest_background = background_keys(update)
            if is_active_state(state):
                active = active_seen = True
                requires_action_seen = requires_action_seen or state == "requires_action"
                provisional = None
                early_idle = None
            elif state == "idle" and idle_update is None:
                sr = update.get("stopReason")
                if active:
                    if early_idle is not None:
                        pass  # a repeated snapshot; the candidate stands
                    elif response_entry is None:
                        early_idle = (entry, line_index, sr)
                    else:
                        idle_update, idle_index, stop_reason = entry, line_index, sr
                        terminated_by = "idle"
                elif sr is not None and provisional is None:
                    provisional = (entry, line_index, sr, loop.time())
            return

        if method == "session/request_permission" and "id" in msg:
            client_requests_seen.append(entry)
            permission_requests.append((line_index, entry))
            req_params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
            for_this_session = req_params.get("sessionId") == session_id
            offered_key = str(req_params.get("sessionId"))
            offered_before = frozenset(offered_option_ids.get(offered_key, ()))
            offered_option_ids.setdefault(offered_key, set()).update(_option_ids(req_params.get("options")))
            for_background = for_this_session and bool(
                latest_background and permission_subject_keys(req_params) & latest_background
            )
            for_foreground = for_this_session and not for_background
            if hold_permission and not trigger_sent and for_foreground:
                held_permission = entry
                await _fire_trigger()
                return  # left unanswered; see `_answer_held`
            target = req_params.get("sessionId")
            if holding_children and hold_children is not None and not for_this_session and isinstance(target, str):
                hold_children.requests.append(
                    HeldRequest(
                        request_id=msg["id"],
                        session_id=target,
                        options=req_params.get("options"),
                        index=line_index,
                        subject=frozenset(permission_subject_keys(req_params)),
                    )
                )
                if trigger_armed and not hold_permission and not trigger_sent:
                    await _fire_trigger()
                return  # left unanswered; see `ChildPermissionHold`
            cancelled = (
                for_this_session
                and for_foreground
                and (
                    (trigger_sent and (on_cancel or action_cancels) and not _cancel_pending())
                    or cancelled_at_index is not None
                    or client_cancelled(agent, session_id, turn_start)
                )
            ) or (not for_this_session and isinstance(target, str) and client_cancelled(agent, target, turn_start))
            # A request of a session the TCK cancelled (this turn's trigger, or a driver on the
            # same connection) is answered `cancelled` (prompt-lifecycle.mdx:1477: the Client
            # MAY answer a request it knows belongs to the cancelled work).
            if cancelled:
                outcome: dict[str, Any] = {"outcome": "cancelled"}
            else:
                outcome, note = _answer_permission(req_params.get("options"), permission, offered_before)
                if (
                    permission == "stale_option"
                    and outcome.get("optionId") in offered_before
                    and outcome["optionId"] not in _option_ids(req_params.get("options"))
                ):
                    stale_option_probes.append((line_index, outcome["optionId"]))
                if note is not None and outcome["outcome"] == "cancelled" and for_background:
                    # `session/cancel` does not cover listed background work
                    # (prompt-lifecycle.mdx:1471,1477), so only this request is declined
                    # (tool-calls.mdx:344).
                    permission_fallbacks.append(note)
                elif note is not None and outcome["outcome"] == "cancelled" and not for_this_session:
                    # No option can be selected. A client MUST NOT cancel a subagent that does
                    # not advertise `capabilities.cancel` (`subagents.mdx:377`), and this client
                    # does not track which do, so it sends no `session/cancel` for a subagent
                    # and declines only this request.
                    permission_fallbacks.append(f"{note}; answered cancelled for session {target!r}")
                elif note is not None and outcome["outcome"] == "cancelled":
                    # The policy's option kinds were not offered: cancel this turn's session
                    # first, then answer `cancelled` without waiting for `$/cancel_request`
                    # (prompt-lifecycle.mdx:1477). The turn then drains to its `idle` like any
                    # other cancelled turn.
                    await agent.send_notification("session/cancel", {"sessionId": session_id})
                    cancelled_at_index = len(agent.transcript) - 1
                    permission_cancels.append(note)
                    permission_cancel_indices.append(line_index)
                elif note is not None:
                    permission_fallbacks.append(note)
            await _send_permission_answer(msg["id"], outcome)
            return

        if method is not None and "id" in msg:
            client_requests_seen.append(entry)
            await agent.send_message(
                {
                    "jsonrpc": "2.0",
                    "id": msg["id"],
                    "error": {"code": METHOD_NOT_FOUND, "message": "Method not found"},
                }
            )
            return

        if method is not None:
            client_requests_seen.append(entry)
            if method == "$/cancel_request" and _names_held(msg):
                # One read after the TCK already answered the request is not a withdrawal.
                if held_cancel_request_index is None and held_answered_on is None:
                    held_cancel_request_index = line_index
                if answer_held:
                    await _answer_held("cancel_request")
            withdrawal = msg.get("params")
            if method == "$/cancel_request" and hold_children is not None and isinstance(withdrawal, dict):
                held_child = hold_children.find(withdrawal.get("requestId"))
                if held_child is not None and held_child.answered_on is None:
                    held_child.withdrawn_at = line_index
                    await hold_children.answer(agent, held_child, "cancel_request", {"outcome": "cancelled"})

    def _clamped(seconds: float) -> float:
        # A non-positive value still resolves: `read_line` forwards it to `asyncio.wait_for`,
        # which then checks once without blocking.
        return min(seconds, overall_deadline - loop.time())

    ended = False
    while not ended:
        now = loop.time()
        remaining = overall_deadline - now
        if remaining <= 0:
            if _holding():
                # Answer once, then allow a short grace only to tell "ended once answered" from
                # "never ended".
                await _answer_held("timeout")
                await _answer_held_children("timeout")
                overall_deadline = loop.time() + confirm_window
                continue
            detail = ""
            if held_answered_on == "timeout":
                detail = (
                    ", not even after its held session/request_permission was answered "
                    "`cancelled` at the deadline"
                )
            raise AgentTimeout(
                f"session/prompt {prompt_id!r} on session {session_id!r} did not reach a "
                f"turn end within {timeout}s{detail}",
                agent.transcript,
                stderr=agent.stderr_text(),
            )
        read_timeout = remaining
        if trigger_armed and not trigger_sent:
            wait_remaining = trigger_deadline - now
            read_timeout = min(read_timeout, wait_remaining if wait_remaining > 0 else 0.05)
        end_deadline = _pending_end_deadline()
        if end_deadline is not None:
            read_timeout = min(read_timeout, max(0.0, end_deadline - now))
        if cancel_due is not None and _cancel_pending():
            read_timeout = min(read_timeout, max(0.0, cancel_due - now))

        try:
            entry = await agent.read_line(timeout=read_timeout)
        except AgentTimeout:
            if trigger_armed and not trigger_sent and loop.time() >= trigger_deadline:
                await _fire_trigger()
            ended = _try_end()
            if not ended:
                await _send_delayed_cancel_if_due()
            continue

        was_active = active
        await _handle_one(entry)
        ended = _try_end()
        if not ended:
            await _send_delayed_cancel_if_due()

        if not ended and trigger_on_active and not trigger_sent and active and not was_active:
            # Race-aware peek: a turn end already sitting in the pipe is read before acting, so
            # an agent that finished first is not misjudged as having ignored the trigger.
            try:
                peek_entry = await agent.read_line(timeout=_clamped(peek_timeout))
            except AgentTimeout:
                await _fire_trigger()
            else:
                await _handle_one(peek_entry)
                ended = _try_end()
                if not ended:
                    await _fire_trigger()

    assert response_entry is not None and response_index is not None and terminated_by is not None

    if _holding():
        # The turn ended with a request still pending. A `$/cancel_request` may still follow
        # the idle (it has no ordering rule); give it `confirm_window`, then answer anyway.
        grace_end = loop.time() + confirm_window
        while _holding() and (left := grace_end - loop.time()) > 0:
            try:
                entry = await agent.read_line(timeout=left)
            except AgentTimeout:
                break
            await _handle_one(entry)
        if answer_held:
            await _answer_held("turn_end")
    await _answer_held_children("turn_end")

    if terminated_by != "error" and action_id is not None and action_response is None:
        # One short trailing peek for `on_action`'s response arriving just after the turn ended.
        try:
            peek_entry = await agent.read_line(timeout=_clamped(peek_timeout))
        except AgentTimeout:
            pass
        else:
            await _handle_one(peek_entry)

    return PromptTurn(
        session_id=session_id,
        response_entry=response_entry,
        response_index=response_index,
        message_id=message_id,
        idle_update=idle_update,
        idle_index=idle_index,
        stop_reason=stop_reason,
        terminated_by=terminated_by,
        active_seen=active_seen,
        requires_action_seen=requires_action_seen,
        states=states,
        updates=updates,
        client_requests_seen=client_requests_seen,
        permission_requests=permission_requests,
        cancelled_at_index=cancelled_at_index,
        state_at_cancel=state_at_cancel,
        held_permission=held_permission,
        held_cancel_request_index=held_cancel_request_index,
        held_answered_on=held_answered_on,
        action_response=action_response,
        action_sent_at_index=action_sent_at_index,
        permission_fallbacks=permission_fallbacks,
        permission_cancels=permission_cancels,
        permission_cancel_indices=permission_cancel_indices,
        stale_option_probes=stale_option_probes,
    )


def session_events(turn: PromptTurn) -> list[tuple[int, str, dict[str, Any]]]:
    """The prompted session's `session/update` payloads (`"update"`) and
    `session/request_permission` params (`"permission"`) from `turn`, in wire order, as
    `(transcript_index, kind, payload)`. Clients apply a `tool_call` subject in the order it was
    received relative to updates (tool-calls.mdx:274-277). A child session's traffic is left
    out: entity ids are per session."""
    events: list[tuple[int, str, dict[str, Any]]] = []
    for index, entry in turn.updates:
        params = entry.parsed.get("params") if isinstance(entry.parsed, dict) else None
        if isinstance(params, dict) and params.get("sessionId") == turn.session_id:
            if isinstance(params.get("update"), dict):
                events.append((index, "update", params["update"]))
    for index, entry in turn.permission_requests:
        params = entry.parsed.get("params") if isinstance(entry.parsed, dict) else None
        if isinstance(params, dict) and params.get("sessionId") == turn.session_id:
            events.append((index, "permission", params))
    events.sort(key=lambda event: event[0])  # stable: one array line keeps its own order
    return events


def tool_call_report(kind: str, payload: dict[str, Any]) -> tuple[str, str, dict[str, Any]] | None:
    """`(toolCallId, source, fields)` if a `session_events` event reports a tool call, else
    `None`. Three things report one, and each creates it on a first-seen id: a
    `tool_call_update` (`fields` is the update), a `tool_call_content_chunk` (no tool-call fields
    of its own, so `fields` is `{}`; tool-calls.mdx:199-201), and a `tool_call` permission
    subject (`fields` is its `toolCall`, applied like an update; tool-calls.mdx:274-277). A report without a
    non-empty string id is `ACP-PATCH-204`'s concern and yields `None`."""
    if kind == "permission":
        subject = payload.get("subject")
        if not isinstance(subject, dict) or subject.get("type") != "tool_call":
            return None
        fields = subject.get("toolCall")
        source = "permission subject"
    else:
        source = payload.get("sessionUpdate")
        if source == "tool_call_update":
            fields = payload
        elif source == "tool_call_content_chunk":
            fields = {"toolCallId": payload.get("toolCallId")}
        else:
            return None
    if not isinstance(fields, dict):
        return None
    tool_call_id = fields.get("toolCallId")
    if not isinstance(tool_call_id, str) or not tool_call_id:
        return None
    return tool_call_id, source, {} if source == "tool_call_content_chunk" else fields


FINAL_TOOL_CALL_STATUSES = frozenset({"completed", "failed", "cancelled"})
"""The tool-call statuses that are final (tool-calls.mdx:429)."""


def _advertises_cancel(capabilities: Any) -> bool:
    """Whether a `capabilities` patch value advertises `cancel`: only an object `cancel` does
    (tool-calls.mdx:446). A malformed value means no controls
    (`x-deserialize-default-on-error`, `#/$defs/ToolCallUpdate/properties/capabilities`)."""
    return isinstance(capabilities, dict) and isinstance(capabilities.get("cancel"), dict)


@dataclass
class TrackedToolCall:
    status: Any = "pending"
    cancel: bool = False
    terminal_ids: set[str] = field(default_factory=set)
    """Every `terminalId` a `terminal` content item of this tool call has referenced
    (tool-calls.mdx:488-494)."""


@dataclass
class TrackedTerminal:
    exited: bool = False
    cancel: bool = False


@dataclass
class PatchTracker:
    """The effective tool-call and terminal state of one session, built by `apply`ing its
    `session_events` in wire order. Patch rules (tool-calls.mdx:103-109,446,591): an omitted field
    is unchanged, `null` resets it to its default (`status` `pending`, no `capabilities`, no
    `exitStatus`), and a concrete value replaces it. Violations are collected, not raised."""

    tool_calls: dict[str, TrackedToolCall] = field(default_factory=dict)
    terminals: dict[str, TrackedTerminal] = field(default_factory=dict)
    status_violations: list[str] = field(default_factory=list)
    """A status back to `pending`, or a change after a final status (tool-calls.mdx:427,429)."""
    cancel_violations: list[str] = field(default_factory=list)
    """`cancel` still advertised by a final tool call or an exited terminal (tool-calls.mdx:446,604)."""
    tool_call_cancel_seen: bool = False
    """Some tool call advertised `cancel` at some point."""
    terminal_cancel_seen: bool = False

    @property
    def cancel_seen(self) -> bool:
        return self.tool_call_cancel_seen or self.terminal_cancel_seen

    def apply(self, kind: str, payload: dict[str, Any]) -> None:
        report = tool_call_report(kind, payload)
        if report is not None:
            self._apply_tool_call(*report)
            self._note_terminal_references(report, payload)
        elif kind == "update" and payload.get("sessionUpdate") in ("terminal_update", "terminal_output_chunk"):
            terminal_id = payload.get("terminalId")
            if isinstance(terminal_id, str) and terminal_id:
                self._apply_terminal(terminal_id, payload)

    def _note_terminal_references(
        self, report: tuple[str, str, dict[str, Any]], payload: dict[str, Any]
    ) -> None:
        """Record the terminals the report's `content` references: an update's or permission
        subject's `content` list, or a content chunk's single `content` object."""
        tool_call_id, source, fields = report
        content = payload.get("content") if source == "tool_call_content_chunk" else fields.get("content")
        items = [content] if isinstance(content, dict) else content if isinstance(content, list) else []
        for item in items:
            if (
                isinstance(item, dict)
                and item.get("type") == "terminal"
                and isinstance(item.get("terminalId"), str)
            ):
                self.tool_calls[tool_call_id].terminal_ids.add(item["terminalId"])

    def _apply_tool_call(self, tool_call_id: str, source: str, fields: dict[str, Any]) -> None:
        tool_call = self.tool_calls.setdefault(tool_call_id, TrackedToolCall())
        if "status" in fields:
            old = tool_call.status
            new = "pending" if fields["status"] is None else fields["status"]
            if old in FINAL_TOOL_CALL_STATUSES and new != old:
                self.status_violations.append(
                    f"tool call {tool_call_id!r} changed from final status {old!r} to {new!r} "
                    f"(via {source})"
                )
            elif new == "pending" and old != "pending":
                self.status_violations.append(
                    f"tool call {tool_call_id!r} went back from {old!r} to 'pending' (via {source})"
                )
            tool_call.status = new
        if "capabilities" in fields:
            tool_call.cancel = _advertises_cancel(fields["capabilities"])
            self.tool_call_cancel_seen = self.tool_call_cancel_seen or tool_call.cancel
        if tool_call.cancel and tool_call.status in FINAL_TOOL_CALL_STATUSES:
            self.cancel_violations.append(
                f"tool call {tool_call_id!r} still advertises capabilities.cancel with final "
                f"status {tool_call.status!r} (via {source})"
            )

    def _apply_terminal(self, terminal_id: str, update: dict[str, Any]) -> None:
        terminal = self.terminals.setdefault(terminal_id, TrackedTerminal())
        if update.get("sessionUpdate") != "terminal_update":
            return  # an output chunk patches no field
        if "exitStatus" in update:
            terminal.exited = isinstance(update["exitStatus"], dict)
        if "capabilities" in update:
            terminal.cancel = _advertises_cancel(update["capabilities"])
            self.terminal_cancel_seen = self.terminal_cancel_seen or terminal.cancel
        if terminal.cancel and terminal.exited:
            self.cancel_violations.append(
                f"terminal {terminal_id!r} still advertises capabilities.cancel after reporting "
                f"exitStatus"
            )


SECOND_PROMPT_TEXT = "hi"
"""The text of `prompt_during_active_work`'s second prompt."""


@dataclass(frozen=True)
class ActiveWorkPrompt:
    """The outcome of `prompt_during_active_work`."""

    turn: PromptTurn
    """The first prompt's turn; its `on_action` sent the second prompt."""
    second_id: Any
    second_response: TranscriptEntry | None
    """The second prompt's response, or `None` if none arrived in time."""
    second_response_index: int | None
    outcome: str | None
    """What the agent did with the second prompt while the first prompt's work was active:
    `"inserted"` (a success, or a user-message update with its `messageId`, before
    `session/cancel`), `"rejected"` (an error before it), or `"held"` (still unanswered when
    `session/cancel` was sent). `None` when not exercised."""
    not_exercised: str | None
    """Why the scenario does not show a prompt sent during active work, else `None`."""
    retry_id: Any = None
    """With an `idempotency_key`, the JSON-RPC id of the second prompt's retry (same params, sent
    right after it), else `None`."""
    retry_response: TranscriptEntry | None = None
    """The retry's response, or `None` if none arrived in time (or there was no retry)."""

    @property
    def second_error(self) -> dict[str, Any] | None:
        msg = self.second_response.parsed if self.second_response is not None else None
        error = msg.get("error") if isinstance(msg, dict) else None
        return error if isinstance(error, dict) else None


def _first_echo_index(
    agent: AgentProcess, session_id: str, result: Any, after: int
) -> int | None:
    """The transcript index of the first `user_message`/`user_message_chunk` for `session_id`
    after line `after` carrying the `messageId` of `result` (a `session/prompt` result), else
    `None`."""
    message_id = result.get("messageId") if isinstance(result, dict) else None
    if not isinstance(message_id, str):
        return None
    for index in range(after + 1, len(agent.transcript)):
        entry = agent.transcript[index]
        if entry.direction is Direction.RECEIVED and message_id in user_message_ids(
            [entry], session_id
        ):
            return index
    return None


async def prompt_during_active_work(
    agent: AgentProcess,
    session_id: str,
    first_text: str,
    *,
    timeout: float,
    idempotency_key: str | None = None,
) -> ActiveWorkPrompt:
    """Send a second `session/prompt` while the first prompt's foreground work is active, then
    `session/cancel` (prompt-lifecycle.mdx:419-423,1471).

    The first prompt (`first_text`, normally the cancel prompt) runs through `run_prompt`. The
    second (`SECOND_PROMPT_TEXT`) is its `on_action`, sent raw on the first `running`/
    `requires_action`. `session/cancel` follows once the second prompt is answered or
    `quiet_period(timeout)` passes. A second prompt still unanswered when the first turn ends is
    then awaited for up to `timeout` more.

    The agent reads in order, so a second prompt answered before the first turn ended (and
    before the cancel) was answered while that work was active. So was a successful one whose
    user-message update (its `messageId`) came that early: insertion precedes that update
    (prompt-lifecycle.mdx:371), while the response itself may follow the idle that ends the
    resulting work (prompt-lifecycle.mdx:407). One still unanswered at the cancel is held,
    provided the first turn ended only after the cancel. Anything else is `not_exercised`: the
    first work may have ended before the agent read the second prompt. Raises `AgentTimeout` if
    the first turn never ends."""
    second_id: Any = None
    retry_id: Any = None

    async def _send_second() -> Any:
        nonlocal second_id, retry_id
        params: dict[str, Any] = {
            "sessionId": session_id,
            "prompt": [{"type": "text", "text": SECOND_PROMPT_TEXT}],
        }
        if idempotency_key is not None:
            params["idempotencyKey"] = idempotency_key
        second_id = await agent.send_request("session/prompt", params)
        if idempotency_key is not None:
            retry_id = await agent.send_request("session/prompt", dict(params))
        return second_id

    turn = await run_prompt(
        agent,
        session_id,
        [{"type": "text", "text": first_text}],
        on_cancel=True,
        on_action=_send_second,
        cancel_after_action=quiet_period(timeout),
        cancel_wait=timeout / 4,
        timeout=timeout,
    )
    response = turn.action_response
    if response is None and second_id is not None:
        try:
            response = await agent.wait_for_response(second_id, timeout=timeout)
        except AgentTimeout:
            response = None
    response_index = agent.transcript.index(response) if response is not None else None
    retry_response: TranscriptEntry | None = None
    if retry_id is not None:
        retry_response = next(
            (
                e
                for e in agent.transcript
                if e.direction is Direction.RECEIVED and e.matches_id(retry_id)
            ),
            None,
        )
        if retry_response is None:
            try:
                retry_response = await agent.wait_for_response(retry_id, timeout=timeout)
            except AgentTimeout:
                retry_response = None

    def _result(outcome: str | None, not_exercised: str | None) -> ActiveWorkPrompt:
        return ActiveWorkPrompt(
            turn=turn,
            second_id=second_id,
            second_response=response,
            second_response_index=response_index,
            outcome=outcome,
            not_exercised=not_exercised,
            retry_id=retry_id,
            retry_response=retry_response,
        )

    if turn.action_sent_at_index is None:
        return _result(None, "the first prompt's turn ended before a second prompt could be sent")
    if not is_active_state(turn.state_at_cancel):
        return _result(
            None,
            f"the session was {turn.state_at_cancel!r}, not running/requires_action, when the "
            "second prompt was sent",
        )
    end_index = turn.idle_index if turn.idle_index is not None else turn.response_index
    cancel_index = turn.cancelled_at_index
    rejected = (
        response is not None and isinstance(response.parsed, dict) and "error" in response.parsed
    )
    handled_index = response_index
    if response_index is not None and not rejected and isinstance(response.parsed, dict):
        echo_index = _first_echo_index(
            agent, session_id, response.parsed.get("result"), turn.action_sent_at_index
        )
        if echo_index is not None and echo_index < response_index:
            handled_index = echo_index
    if handled_index is not None and handled_index < end_index and (
        cancel_index is None or handled_index < cancel_index
    ):
        return _result("rejected" if rejected else "inserted", None)
    if cancel_index is None:
        return _result(
            None,
            "the first prompt's work ended on its own before the second prompt was answered",
        )
    if response_index is not None and response_index < cancel_index:
        return _result(None, "the first prompt's work ended before the second prompt was answered")
    if end_index < cancel_index:
        return _result(None, "the first prompt's work ended before session/cancel was sent")
    return _result("held", None)


@dataclass(frozen=True)
class PromptAfterCancel:
    """The outcome of `prompt_after_cancel`. Indices are transcript line indices."""

    turn: PromptTurn
    """The first prompt's turn (the cancelled one); its `on_action` wrote `session/cancel` and
    prompt B."""
    b_id: Any
    b_response: TranscriptEntry | None
    """Prompt B's response, or `None` if none arrived within `timeout` of the first turn's end."""
    b_response_index: int | None
    cancel_index: int | None
    """The `session/cancel` write; `None` when the scenario did not get that far."""
    b_sent_index: int | None
    """Prompt B's write, right after the cancel."""
    cancelled_idle_index: int | None
    """The first `idle` with `stopReason: "cancelled"` the TCK read for the session at or after
    the cancel."""
    b_end_index: int | None
    """B's turn-ending `idle`: the first `idle` after an active state that follows the cancelled
    idle (or, with none, the first turn's end). `None` when B never ran (an error response, or
    no response and no turn within `timeout`)."""
    cancel_exercised: bool
    """`session/cancel` was written while the first prompt's work was `running`/`requires_action`,
    so it was a real cancellation. A turn the agent finished on its own just before it read the
    cancel looks the same; the caller applies the race window to `turn`."""
    idle_before_b_sent: bool
    """The cancelled idle was read before B was written (its index is between the cancel's and
    B's). Then B was not sent while cancellation was in progress (docs/protocol/v2/draft/prompt-lifecycle.mdx:1487), and
    only the "not cancelled by it" half (docs/protocol/v2/draft/prompt-lifecycle.mdx:1471) is exercised. The two writes are back to back, so
    this holds only if a line was recorded between them; an agent that finishes cancelling before
    it reads B is indistinguishable from one that holds B."""
    not_exercised: str | None
    """Why the scenario does not show a prompt sent right after `session/cancel`, else `None`."""

    @property
    def b_error(self) -> dict[str, Any] | None:
        msg = self.b_response.parsed if self.b_response is not None else None
        error = msg.get("error") if isinstance(msg, dict) else None
        return error if isinstance(error, dict) else None


def _state_updates_since(agent: AgentProcess, session_id: str, start: int) -> list[tuple[int, dict[str, Any]]]:
    """`(line_index, update)` for every `state_update` of `session_id` the agent sent at or after
    transcript index `start`."""
    found: list[tuple[int, dict[str, Any]]] = []
    for index in range(start, len(agent.transcript)):
        entry = agent.transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            update = session_state_update(msg, session_id)
            if update is not None:
                found.append((index, update))
    return found


def _turn_end_after(updates: list[tuple[int, dict[str, Any]]], base: int) -> int | None:
    """The index of the first `idle` that follows an active state, both after line `base`."""
    active = False
    for index, update in updates:
        if index <= base:
            continue
        if is_active_state(update.get("state")):
            active = True
        elif update.get("state") == "idle" and active:
            return index
    return None


async def prompt_after_cancel(
    agent: AgentProcess, session_id: str, first_text: str, *, timeout: float
) -> PromptAfterCancel:
    """Write `session/cancel` and a second `session/prompt` (B, `SECOND_PROMPT_TEXT`) back to
    back while the first prompt's work is active, then follow both to their ends. A prompt
    received after `session/cancel` is not covered by it (docs/protocol/v2/draft/prompt-lifecycle.mdx:1471), and the
    agent must not reject it only because cancellation is in progress (docs/protocol/v2/draft/prompt-lifecycle.mdx:1487).

    The first prompt (`first_text`, normally the cancel prompt) runs through `run_prompt`; B is
    its `on_action`, which sends the cancel and B with no await between the two writes and no
    gap: on stdio both reach the agent in wire order, which is what "received after" means, and
    a gap could let the cancelled idle arrive first. `idle_before_b_sent` records whether it did
    anyway. Afterwards the TCK reads until B's response and, when B was accepted, its turn's
    `idle` (answering agent requests, `session/request_permission` per the `allow` policy), each
    for up to `timeout`; neither is required, so a missing one is `None`, not an error.
    Raises `AgentTimeout` if the first turn never ends."""
    b_id: Any = None
    cancel_index: int | None = None
    b_sent_index: int | None = None

    async def _cancel_then_b() -> Any:
        nonlocal b_id, cancel_index, b_sent_index
        await agent.send_notification("session/cancel", {"sessionId": session_id})
        cancel_index = len(agent.transcript) - 1
        b_id = await agent.send_request(
            "session/prompt",
            {"sessionId": session_id, "prompt": [{"type": "text", "text": SECOND_PROMPT_TEXT}]},
        )
        b_sent_index = len(agent.transcript) - 1
        return b_id

    turn = await run_prompt(
        agent,
        session_id,
        [{"type": "text", "text": first_text}],
        on_action=_cancel_then_b,
        cancel_wait=timeout / 4,
        timeout=timeout,
    )
    answer_since = len(agent.transcript)

    def _b_response() -> TranscriptEntry | None:
        return next(
            (
                e
                for e in agent.transcript
                if b_id is not None and e.direction is Direction.RECEIVED and e.matches_id(b_id)
            ),
            None,
        )

    def _b_end() -> int | None:
        if b_sent_index is None:
            return None
        updates = _state_updates_since(agent, session_id, b_sent_index)
        cancelled = next(
            (i for i, u in updates if u.get("state") == "idle" and u.get("stopReason") == "cancelled"), None
        )
        base = cancelled if cancelled is not None else (
            turn.idle_index if turn.idle_index is not None else turn.response_index
        )
        return _turn_end_after(updates, base)

    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while b_id is not None:
        response = _b_response()
        if response is not None and (
            (isinstance(response.parsed, dict) and "error" in response.parsed) or _b_end() is not None
        ):
            break
        remaining = deadline - loop.time()
        if remaining <= 0:
            break
        try:
            entry = await agent.read_line(timeout=remaining)
        except AgentTimeout:
            break
        await answer_post_turn_requests(agent, entry, since=answer_since)

    response = _b_response()
    response_index = agent.transcript.index(response) if response is not None else None
    cancelled_idle_index = None
    if cancel_index is not None:
        for index, update in _state_updates_since(agent, session_id, cancel_index):
            if update.get("state") == "idle" and update.get("stopReason") == "cancelled":
                cancelled_idle_index = index
                break
    b_error = isinstance(response.parsed, dict) and "error" in response.parsed if response is not None else False
    exercised = turn.action_sent_at_index is not None and is_active_state(turn.state_at_cancel)
    not_exercised = None
    if turn.action_sent_at_index is None:
        not_exercised = "the first prompt's turn ended before session/cancel and a second prompt could be sent"
    elif not exercised:
        not_exercised = (
            f"the session was {turn.state_at_cancel!r}, not running/requires_action, when "
            "session/cancel was written"
        )
    return PromptAfterCancel(
        turn=turn,
        b_id=b_id,
        b_response=response,
        b_response_index=response_index,
        cancel_index=cancel_index,
        b_sent_index=b_sent_index,
        cancelled_idle_index=cancelled_idle_index,
        b_end_index=None if b_error else _b_end(),
        cancel_exercised=exercised,
        idle_before_b_sent=(
            cancelled_idle_index is not None and b_sent_index is not None and cancelled_idle_index < b_sent_index
        ),
        not_exercised=not_exercised,
    )


@dataclass
class ItemCancel:
    """What cancelling one kind of item (`tool_call/cancel` or `terminal/cancel`) showed."""

    outcome: str = "none"
    """`none`: no item advertised `capabilities.cancel` while still live. `raced`: every such
    item was final, or had stopped advertising `cancel`, when the agent read the request, so it
    rightly answered `-32602` (tool-calls.mdx:446,465,621). `rejected`: any other error, or a
    `-32602` for an item that stayed live and kept advertising `cancel`. `unanswered`: no
    response in time. `unconfirmed`: an empty result, but no final status or `exitStatus` in
    time. `confirmed`: a result, then the final update (tool-calls.mdx:464,620). `claimed`: like
    `none`, but an item did advertise `cancel` while live; every such item had already been sent
    a further request (`_ItemProbe.claimed`), which the main request never repeats."""
    item_id: str | None = None
    result: Any = None
    """The response's `result`, for `unconfirmed`/`confirmed`."""
    error: dict[str, Any] | None = None
    """The response's `error`, for `rejected`."""


@dataclass
class FollowUpCancel:
    """What one further cancel request beside the main one showed, for a target the agent must
    reject with `-32602` (tool-calls.mdx:465,621): an item that was final yet still advertised
    `capabilities.cancel`, an id no update announced, a live item that did not advertise
    `cancel`, or the item the main request was accepted for once it is final and no longer
    advertises `cancel` (a repeat)."""

    outcome: str = "none"
    """`none`: not sent (no such target). `tried`: not sent, because every live item that did not
    advertise `cancel` had already been sent the main request (`_ItemProbe.tried`), which this
    request never repeats. `error`: answered with an error (`error`). `result`: answered with a
    result (`result`). `raced`: a result, but the live item started advertising `cancel` as the
    request crossed, so it was legitimate. `unanswered`: no response in time. `stale`: not sent
    (a repeat only): the accepted-and-confirmed item still advertised `cancel`, so the stale
    probe's request is the repeat."""
    item_id: str | None = None
    result: Any = None
    error: dict[str, Any] | None = None
    response: TranscriptEntry | None = None
    """The response entry, for `error`/`result`."""


@dataclass
class ItemCancelRun:
    """The outcome of `drive_item_cancel`."""

    turn: PromptTurn | None
    """The driven turn, or `None` when it did not end in time (the turn is not judged here)."""
    tool_call: ItemCancel
    terminal: ItemCancel
    tool_call_stale: FollowUpCancel = field(default_factory=FollowUpCancel)
    terminal_stale: FollowUpCancel = field(default_factory=FollowUpCancel)
    tool_call_unknown: FollowUpCancel = field(default_factory=FollowUpCancel)
    terminal_unknown: FollowUpCancel = field(default_factory=FollowUpCancel)
    tool_call_uncancellable: FollowUpCancel = field(default_factory=FollowUpCancel)
    terminal_uncancellable: FollowUpCancel = field(default_factory=FollowUpCancel)
    tool_call_repeat: FollowUpCancel = field(default_factory=FollowUpCancel)
    terminal_repeat: FollowUpCancel = field(default_factory=FollowUpCancel)
    tool_call_unknown_session: FollowUpCancel = field(default_factory=FollowUpCancel)
    """The main tool call's id requested in a session no one created (`_UnknownSessionProbe`)."""
    terminal_unknown_session: FollowUpCancel = field(default_factory=FollowUpCancel)
    tool_call_cancel_seen: bool = False
    """Some tool call advertised `cancel` at some point in the turn (the follow-up gate)."""
    terminal_cancel_seen: bool = False


class _ItemProbe:
    """One kind of item's cancel request, from choosing a live candidate to the verdict."""

    def __init__(self, kind: str, method: str, id_field: str, *, grace: float) -> None:
        self.kind, self.method, self.id_field = kind, method, id_field
        self.grace = grace
        """How long a `-32602` waits for the final update or the withdrawal of `cancel` that
        explains it."""
        self.result = ItemCancel()
        self.tried: set[str] = set()
        self.claimed: set[str] = set()
        """Ids a follow-up probe sent a request for. The main probe never targets them, so it never
        judges the answer to a repeat request the TCK itself caused."""
        self.shadowed = False
        """Some item advertised `cancel` while live but was in `claimed`, so the main probe had
        nothing to send a request for."""
        self.request_id: Any = None
        self.sent_at = 0.0
        self.response: TranscriptEntry | None = None
        self.response_index = -1
        self.final_index: int | None = None
        self.withdrawn = False
        """The item stopped advertising `cancel` after the request was sent."""
        self.grace_until: float | None = None
        self.done = False

    def _advertising(self, tracker: PatchTracker) -> list[str]:
        """The items that advertise `cancel` and are not final, in first-report order."""
        if self.kind == "tool_call":
            return [
                item_id
                for item_id, item in tracker.tool_calls.items()
                if item.cancel and item.status not in FINAL_TOOL_CALL_STATUSES
            ]
        return [item_id for item_id, item in tracker.terminals.items() if item.cancel and not item.exited]

    def _live(self, tracker: PatchTracker) -> list[str]:
        """`_advertising`, except the items a follow-up probe already sent a request for."""
        return [item_id for item_id in self._advertising(tracker) if item_id not in self.claimed]

    def _is_final(self, tracker: PatchTracker) -> bool:
        item_id = self.result.item_id
        assert item_id is not None
        if self.kind == "tool_call":
            return tracker.tool_calls[item_id].status in FINAL_TOOL_CALL_STATUSES
        return tracker.terminals[item_id].exited

    def _advertises_cancel(self, tracker: PatchTracker) -> bool:
        item_id = self.result.item_id
        assert item_id is not None
        if self.kind == "tool_call":
            return tracker.tool_calls[item_id].cancel
        return tracker.terminals[item_id].cancel

    def observe(self, index: int, entry: TranscriptEntry, tracker: PatchTracker) -> None:
        """Called after `tracker` applied `entry`: note the response, the final update and a
        withdrawal of `cancel`."""
        if self.request_id is None or self.done:
            return
        if self.response is None and entry.matches_id(self.request_id):
            self.response, self.response_index = entry, index
        if self.final_index is None and self._is_final(tracker):
            self.final_index = index
        if not self._advertises_cancel(tracker):
            self.withdrawn = True

    def in_flight(self) -> bool:
        return self.request_id is not None and not self.done

    async def step(
        self, agent: AgentProcess, session_id: str, tracker: PatchTracker, now: float, window: float
    ) -> None:
        if self.done:
            return
        if self.request_id is None:
            live = self._live(tracker)
            if not live and self._advertising(tracker):
                self.shadowed = True
            for item_id in live:
                if item_id not in self.tried:
                    self.tried.add(item_id)
                    self.result.item_id = item_id
                    self.final_index, self.withdrawn, self.grace_until = None, False, None
                    self.sent_at = now
                    self.request_id = await agent.send_request(
                        self.method, {"sessionId": session_id, self.id_field: item_id}
                    )
                    return
            return
        if self.response is not None:
            message = self.response.parsed
            if "error" in message:
                error = message["error"]
                code = error.get("code") if isinstance(error, dict) else None
                if code == INVALID_PARAMS:
                    # `-32602` is the documented answer for an item that is already final or
                    # not cancellable (tool-calls.mdx:465,621). Either explains it: the final
                    # update (it may be flushed after the response) or the agent no longer
                    # advertising `cancel`. Wait a moment for one, then judge.
                    if self.final_index is not None or self.withdrawn:
                        self.request_id, self.response, self.grace_until = None, None, None
                        self.result.outcome = "raced"
                        return
                    if self.grace_until is None:
                        self.grace_until = now + self.grace
                    if now < self.grace_until:
                        return
                self._finish("rejected", error=error)
                return
            self.result.result = message.get("result")
            if self.final_index is not None:
                self._finish("confirmed")
                return
        if now - self.sent_at > window:
            self._finish("unanswered" if self.response is None else "unconfirmed")

    def _finish(self, outcome: str, *, error: dict[str, Any] | None = None) -> None:
        self.result.outcome, self.result.error, self.done = outcome, error, True

    def idle(self, tracker: PatchTracker) -> bool:
        """Nothing in flight and no untried live item."""
        return self.request_id is None and not any(i not in self.tried for i in self._live(tracker))


class _FollowUpProbe:
    """One further cancel request beside a kind's main probe, sent at most once and only while
    the main probe has no request in flight; judged on its response alone. Subclasses choose the
    target, which the main probe then never targets (`_ItemProbe.claimed`)."""

    def __init__(self, main: _ItemProbe) -> None:
        self.main = main
        self.result = FollowUpCancel()
        self.request_id: Any = None
        self.sent_at = 0.0
        self.response: TranscriptEntry | None = None
        self.done = False

    probe_session_id: str | None = None
    """The `sessionId` to send instead of the prompted session's."""
    claims_target = True
    """Whether the target is added to `_ItemProbe.claimed`."""

    def _target(self, tracker: PatchTracker) -> str | None:
        """The id to send the request for now, or `None` while there is none."""
        raise NotImplementedError

    def observe(self, entry: TranscriptEntry, tracker: PatchTracker) -> None:
        """Called after `tracker` applied `entry`."""
        if self.request_id is not None and self.response is None and entry.matches_id(self.request_id):
            self.response = entry

    def in_flight(self) -> bool:
        return self.request_id is not None and not self.done

    async def step(
        self, agent: AgentProcess, session_id: str, tracker: PatchTracker, now: float, window: float
    ) -> None:
        if self.done:
            return
        if self.request_id is None:
            if self.main.in_flight():
                return
            target = self._target(tracker)
            if target is not None:
                self.result.item_id = target
                if self.claims_target:
                    self.main.claimed.add(target)
                self.sent_at = now
                self.request_id = await agent.send_request(
                    self.main.method,
                    {"sessionId": self.probe_session_id or session_id, self.main.id_field: target},
                )
            return
        if self.response is not None:
            message = self.response.parsed
            self.result.response = self.response
            if "error" in message:
                self.result.outcome, self.result.error = "error", message["error"]
            else:
                self.result.outcome, self.result.result = "result", message.get("result")
            self.done = True
        elif now - self.sent_at > window:
            self.result.outcome, self.done = "unanswered", True


class _StaleProbe(_FollowUpProbe):
    """The first item that is final yet still advertises `cancel`. Such an item is not live, but
    the client may send the request while the advertisement stands, and the agent must answer
    `-32602` (tool-calls.mdx:446,465,604,621)."""

    def _target(self, tracker: PatchTracker) -> str | None:
        if self.main.kind == "tool_call":
            candidates = [
                item_id
                for item_id, item in tracker.tool_calls.items()
                if item.cancel and item.status in FINAL_TOOL_CALL_STATUSES
            ]
        else:
            candidates = [item_id for item_id, item in tracker.terminals.items() if item.cancel and item.exited]
        return candidates[0] if candidates else None


class _UnknownProbe(_FollowUpProbe):
    """An id no update announced, in the prompted session, which the agent must answer `-32602`
    (tool-calls.mdx:465,621). It breaks the client rule at tool-calls.mdx:462/618 (nothing advertises `cancel`
    for it), which the probe rules allow because the spec defines the answer. Sent only once an
    item of the kind advertised `cancel` during the turn: an agent that never does may not
    implement the method, and then `-32601` is its answer (error.mdx:44)."""

    def _target(self, tracker: PatchTracker) -> str | None:
        if self.main.kind == "tool_call":
            seen, known = tracker.tool_call_cancel_seen, tracker.tool_calls
        else:
            seen, known = tracker.terminal_cancel_seen, tracker.terminals
        if not seen:
            return None
        item_id = f"_tck_unknown_{self.main.kind}"
        while item_id in known:
            item_id += "_"
        return item_id


class _UncancellableProbe(_FollowUpProbe):
    """The first live item (not final, no `exitStatus`) that does not currently advertise
    `cancel`, which the agent must answer `-32602` (tool-calls.mdx:446,465,591,621). It breaks the
    client rule at tool-calls.mdx:462/618, which the probe rules allow because the spec defines the answer.
    Gated like `_UnknownProbe`. An item the main probe already sent a request for is skipped: the
    agent may be cancelling it, and a repeat request would judge the main row's finding again.

    An item that turns final as the request crosses is still answered `-32602` ("already final"),
    so it needs no excuse. One that starts advertising `cancel` before the agent reads the request
    may rightly be accepted: a result is `raced` when the advertisement arrives after the request
    was sent, up to `grace` after the response."""

    def __init__(self, main: _ItemProbe, *, grace: float) -> None:
        super().__init__(main)
        self.grace = grace
        self.gained = False
        """The target advertised `cancel` after the request was sent."""
        self.grace_until: float | None = None
        self.skipped_tried = False
        """A live item without `cancel` was passed over because the main probe had tried it."""

    def _items(self, tracker: PatchTracker) -> dict[str, TrackedToolCall] | dict[str, TrackedTerminal]:
        return tracker.tool_calls if self.main.kind == "tool_call" else tracker.terminals

    def _target(self, tracker: PatchTracker) -> str | None:
        if self.main.kind == "tool_call":
            if not tracker.tool_call_cancel_seen:
                return None
            candidates = [
                item_id
                for item_id, item in tracker.tool_calls.items()
                if not item.cancel and item.status not in FINAL_TOOL_CALL_STATUSES
            ]
        else:
            if not tracker.terminal_cancel_seen:
                return None
            candidates = [
                item_id for item_id, item in tracker.terminals.items() if not item.cancel and not item.exited
            ]
        untried = [item_id for item_id in candidates if item_id not in self.main.tried]
        if candidates and not untried:
            self.skipped_tried = True
        return untried[0] if untried else None

    def observe(self, entry: TranscriptEntry, tracker: PatchTracker) -> None:
        super().observe(entry, tracker)
        if self.in_flight() and self._items(tracker)[self.result.item_id].cancel:
            self.gained = True

    async def step(
        self, agent: AgentProcess, session_id: str, tracker: PatchTracker, now: float, window: float
    ) -> None:
        if self.in_flight() and self.response is not None and "error" not in self.response.parsed:
            if self.gained:
                self.result.outcome, self.result.result = "raced", self.response.parsed.get("result")
                self.done = True
                return
            if self.grace_until is None:
                self.grace_until = now + self.grace
            if now < self.grace_until:
                return
        await super().step(agent, session_id, tracker, now, window)


class _RepeatProbe(_FollowUpProbe):
    """The item the main request was accepted for, once it is final and no longer advertises
    `cancel`: a request sent again must get `-32602` (tool-calls.mdx:465,621). It breaks the client
    rule at tool-calls.mdx:462/618, which the probe rules allow because the spec defines the answer. An item that
    still advertises `cancel` is `_StaleProbe`'s, and one a follow-up probe already sent a request
    for (`_ItemProbe.claimed`: the stale probe, before the agent withdrew `cancel`) is not sent
    another, so no item is asked twice."""

    def _target(self, tracker: PatchTracker) -> str | None:
        if self.main.result.outcome != "confirmed" or not self.main._is_final(tracker):
            return None
        item_id = self.main.result.item_id
        assert item_id is not None
        if item_id in self.main.claimed or self.main._advertises_cancel(tracker):
            return None
        return item_id


UNKNOWN_SESSION_ID = "_tck_unknown_session"
"""A `sessionId` no one created, `_`-prefixed so it cannot collide with the agent's ids."""


class _UnknownSessionProbe(_FollowUpProbe):
    """The main request's item id, sent in a session no one created (`UNKNOWN_SESSION_ID`): a
    session-scoped request naming a session that is not active gets `-32002` with
    `data.sessionId` (docs/protocol/v2/draft/error.mdx:56-58), and the session is checked before
    the item (`assert_unknown_session_error` judges the response). Sent once an item of the kind
    advertised `cancel` during the turn (an agent that never does may not implement the method,
    and then `-32601` is its answer) and the main request was answered. It breaks the client rule
    that the request goes to an item that advertises `cancel`, which the probe rules allow because
    the spec defines the answer. The item is the main probe's own, so it is not `claimed`."""

    probe_session_id = UNKNOWN_SESSION_ID
    claims_target = False

    def _target(self, tracker: PatchTracker) -> str | None:
        seen = tracker.tool_call_cancel_seen if self.main.kind == "tool_call" else tracker.terminal_cancel_seen
        if not seen or not self.main.done or self.main.result.outcome == "unanswered":
            return None
        return self.main.result.item_id


async def answer_post_turn_requests(agent: AgentProcess, entry: TranscriptEntry, *, since: int) -> None:
    """Answer the agent -> client requests in `entry`, a line read after `run_prompt` returned,
    as `run_prompt` would have: `session/request_permission` per the `allow` policy (`cancelled`
    for a session the TCK sent `session/cancel` for at or after transcript index `since`),
    anything else `-32601` (the mock client advertises no capabilities). Background work may ask
    after the turn's idle (tool-calls.mdx:272), and an agent may wait for the answer."""
    if entry.direction is not Direction.RECEIVED:
        return
    for message in iter_messages(entry):
        if "method" not in message or "id" not in message:
            continue
        if message["method"] == "session/request_permission":
            params = message.get("params")
            if not isinstance(params, dict):
                params = {}
            target = params.get("sessionId")
            if isinstance(target, str) and client_cancelled(agent, target, since):
                outcome: dict[str, Any] = {"outcome": "cancelled"}
            else:
                outcome, _note = _answer_permission(params.get("options"), "allow")
            await agent.send_message(
                {"jsonrpc": "2.0", "id": message["id"], "result": {"outcome": outcome}}
            )
        else:
            await agent.send_message(
                {
                    "jsonrpc": "2.0",
                    "id": message["id"],
                    "error": {"code": METHOD_NOT_FOUND, "message": "Method not found"},
                }
            )


async def drive_item_cancel(
    agent: AgentProcess, session_id: str, prompt_text: str, *, timeout: float
) -> ItemCancelRun:
    """Drive one turn of `prompt_text` and, for the first tool call and the first terminal that
    advertise `capabilities.cancel` while still live, send `tool_call/cancel` / `terminal/cancel`
    and watch for the confirming final update (tool-calls.mdx:446,462-465,604-621). The client
    MUST NOT send either unless the item currently advertises `cancel`, so the main request goes
    only to an item that does. Further requests go to the first item that is final yet still
    advertises `cancel` (`_StaleProbe`) and, once an item of the kind advertised `cancel`, to an
    id no update announced (`_UnknownProbe`) and to the first live item that does not advertise
    `cancel` (`_UncancellableProbe`), and to the item the main request was accepted for, once it
    is final and no longer advertises `cancel` (`_RepeatProbe`): probes the spec defines the
    answer to. The main request never goes to an item a further request went to, nor the not-cancellable one to an item the
    main request went to: neither row judges the answer to a repeat request for an item the agent
    may still be cancelling.

    A candidate is judged on what the TCK had read when it chose it. A `-32602` is the documented
    answer for an item that is already final or not cancellable (tool-calls.mdx:465,621), so it is `raced`
    when the item's final update, or the agent's withdrawal of `cancel`, arrives before it or
    within `quiet_period(timeout)` after it, and the next live item is tried; any other error is
    `rejected`. Items still live, or announced, after the turn's idle (background work) count
    too: the TCK keeps reading for `quiet_period(timeout)` after it.

    Every wait is bounded per step, never by one overall deadline that a long turn could exhaust:
    `timeout` to find something to cancel, `timeout / 2` for each response and its final update.
    Once every kind is settled (judged, nothing live for `max(quiet_period(timeout), timeout / 4)`
    of silence, `quiet_period(timeout)` of silence after the idle, or the `timeout` search over),
    the TCK sends `session/cancel` if the turn is still
    running so no work is left behind. The turn's own end is not judged here (`ACP-CANCEL-*` own
    that): `turn` is `None` if it does not end within `timeout * 3`. Agent requests read after the
    turn's idle are answered like `run_prompt` does."""
    loop = asyncio.get_running_loop()
    window = timeout / 2
    grace = quiet_period(timeout)
    silence = max(grace, timeout / 4)
    probes = [
        _ItemProbe("tool_call", "tool_call/cancel", "toolCallId", grace=grace),
        _ItemProbe("terminal", "terminal/cancel", "terminalId", grace=grace),
    ]
    follow_ups: list[_FollowUpProbe] = [_StaleProbe(probe) for probe in probes]
    follow_ups += [_UnknownProbe(probe) for probe in probes]
    follow_ups += [_UncancellableProbe(probe, grace=grace) for probe in probes]
    follow_ups += [_RepeatProbe(probe) for probe in probes]
    follow_ups += [_UnknownSessionProbe(probe) for probe in probes]
    tracker = PatchTracker()
    cursor = since = len(agent.transcript)
    started = last_activity = loop.time()
    cancel_sent = False
    answer_from: int | None = None
    turn: PromptTurn | None = None
    # Several times the per-response timeout: the waits above are bounded one by one and add up
    # to less, so the turn's own deadline never fires first in a normal run.
    turn_task = asyncio.ensure_future(
        run_prompt(agent, session_id, [{"type": "text", "text": prompt_text}], timeout=timeout * 3)
    )
    try:
        while True:
            turn_done = turn_task.done()
            if turn_done and answer_from is None:
                answer_from = len(agent.transcript)
            while cursor < len(agent.transcript):
                index, entry = cursor, agent.transcript[cursor]
                cursor += 1
                last_activity = loop.time()
                if entry.direction is not Direction.RECEIVED:
                    continue
                if answer_from is not None and index >= answer_from:
                    await answer_post_turn_requests(agent, entry, since=since)
                for message in iter_messages(entry):
                    params = message.get("params")
                    if not isinstance(params, dict) or params.get("sessionId") != session_id:
                        continue
                    if message.get("method") == "session/update" and isinstance(params.get("update"), dict):
                        tracker.apply("update", params["update"])
                    elif message.get("method") == "session/request_permission":
                        tracker.apply("permission", params)
                for probe in probes:
                    probe.observe(index, entry, tracker)
                for follow_up in follow_ups:
                    follow_up.observe(entry, tracker)
            now = loop.time()
            for probe in probes:
                await probe.step(agent, session_id, tracker, now, window)
            for follow_up in follow_ups:
                await follow_up.step(agent, session_id, tracker, now, window)
            error = turn_task.exception() if turn_done else None
            if error is not None and not isinstance(error, AgentTimeout):
                raise error
            quiet = now - last_activity
            search_over = (turn_done and quiet > grace) or now - started > timeout or quiet > silence
            settled = all(
                probe.done or (probe.idle(tracker) and search_over) for probe in probes
            ) and not any(follow_up.in_flight() for follow_up in follow_ups)
            if settled and not cancel_sent and (not turn_done or error is not None):
                await agent.send_notification("session/cancel", {"sessionId": session_id})
                cancel_sent = True
            if settled and turn_done:
                turn = turn_task.result() if error is None else None
                break
            if turn_done:
                with contextlib.suppress(AgentTimeout):
                    await agent.read_line(timeout=0.05)
            else:
                await asyncio.sleep(0.01)
    finally:
        if not turn_task.done():
            turn_task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await turn_task
    results = []
    for probe in probes:
        if probe.result.outcome == "none" and probe.tried:
            probe.result.outcome = "raced"
        elif probe.result.outcome == "none" and probe.shadowed:
            probe.result.outcome = "claimed"
        results.append(probe.result)
    for follow_up in follow_ups:
        if isinstance(follow_up, _UncancellableProbe):
            if follow_up.result.outcome == "none" and follow_up.skipped_tried:
                follow_up.result.outcome = "tried"
        elif isinstance(follow_up, _RepeatProbe):
            if follow_up.result.outcome == "none" and follow_up.main.result.outcome == "confirmed":
                follow_up.result.outcome = "stale"
    return ItemCancelRun(
        turn=turn,
        tool_call=results[0],
        terminal=results[1],
        tool_call_stale=follow_ups[0].result,
        terminal_stale=follow_ups[1].result,
        tool_call_unknown=follow_ups[2].result,
        terminal_unknown=follow_ups[3].result,
        tool_call_uncancellable=follow_ups[4].result,
        terminal_uncancellable=follow_ups[5].result,
        tool_call_repeat=follow_ups[6].result,
        terminal_repeat=follow_ups[7].result,
        tool_call_unknown_session=follow_ups[8].result,
        terminal_unknown_session=follow_ups[9].result,
        tool_call_cancel_seen=tracker.tool_call_cancel_seen,
        terminal_cancel_seen=tracker.terminal_cancel_seen,
    )


_USER_MESSAGE_UPDATES = frozenset({"user_message", "user_message_chunk"})


async def assert_prompt_rejected_not_inserted(
    agent: AgentProcess,
    session_id: str,
    blocks: list[dict[str, Any]],
    *,
    what: str,
    timeout: float,
    extra_params: dict[str, Any] | None = None,
) -> None:
    """Send a prompt the agent must refuse and assert it was answered `-32602` and not inserted
    (prompt-lifecycle.mdx:332,432). Shared by `ACP-PROMPT-211`, `ACP-PROMPT-213` (whose probe is
    an `idempotencyKey` in `extra_params`) and `ACP-PROMPTCAP-201`.

    The prompt goes through `run_prompt` on a fresh session, so any `user_message`/
    `user_message_chunk` or `running`/`requires_action` update for that session means it was
    inserted (an accepted prompt also fails the "error" check; both are reported). A
    rejection owes no state transition (prompt-lifecycle.mdx:434), so a short `quiet_period` after the response
    catches late updates too. `what` names the probe in the failure message."""
    turn = await run_prompt(agent, session_id, blocks, extra_params=extra_params, timeout=timeout)
    entry = turn.response_entry
    skip_if_auth_gated(entry, "session/prompt")
    late = await drain_quiet(agent, quiet_period(timeout))
    problems = []
    msg = entry.parsed
    error = msg.get("error") if isinstance(msg, dict) else None
    if not isinstance(error, dict):
        problems.append("the prompt was accepted instead of answered with an error")
    elif error.get("code") != INVALID_PARAMS:
        problems.append(f"expected error code -32602, got {error.get('code')!r}")
    seen = [e for _, e in turn.updates] + late
    for observed in seen:
        for message in iter_messages(observed):
            params = message.get("params")
            if message.get("method") != "session/update" or not isinstance(params, dict):
                continue
            update = params.get("update")
            if params.get("sessionId") != session_id or not isinstance(update, dict):
                continue
            kind = update.get("sessionUpdate")
            if kind in _USER_MESSAGE_UPDATES:
                problems.append(f"a {kind} update was emitted for it (it was inserted)")
            elif kind == "state_update" and is_active_state(update.get("state")):
                problems.append(f"state {update.get('state')!r} was reported for it (it was inserted)")
    assert not problems, f"{what}: {'; '.join(dict.fromkeys(problems))} ({entry.text!r})"


def user_message_ids(entries: list[TranscriptEntry], session_id: str) -> set[str]:
    """The `messageId`s of the `user_message`/`user_message_chunk` updates for `session_id` in
    `entries` (an update without a string `messageId` is the schema rows' concern)."""
    ids: set[str] = set()
    for entry in entries:
        for message in iter_messages(entry):
            params = message.get("params")
            if message.get("method") != "session/update" or not isinstance(params, dict):
                continue
            update = params.get("update")
            if params.get("sessionId") != session_id or not isinstance(update, dict):
                continue
            if update.get("sessionUpdate") in _USER_MESSAGE_UPDATES and isinstance(
                update.get("messageId"), str
            ):
                ids.add(update["messageId"])
    return ids


@dataclass
class PromptAttempt:
    """One raw `session/prompt` attempt made by `send_prompt_attempt`."""

    response_entry: TranscriptEntry
    entries: list[TranscriptEntry]
    """Every line the agent sent from the request until the end of the quiet period, in order."""

    @property
    def error(self) -> dict[str, Any] | None:
        msg = self.response_entry.parsed
        error = msg.get("error") if isinstance(msg, dict) else None
        return error if isinstance(error, dict) else None

    @property
    def message_id(self) -> str | None:
        msg = self.response_entry.parsed
        result = msg.get("result") if isinstance(msg, dict) else None
        message_id = result.get("messageId") if isinstance(result, dict) else None
        return message_id if isinstance(message_id, str) else None


async def send_prompt_attempt(
    agent: AgentProcess,
    session_id: str,
    blocks: list[dict[str, Any]],
    *,
    idempotency_key: str,
    timeout: float,
) -> PromptAttempt:
    """Send one `session/prompt` carrying `idempotency_key` and collect what follows: wait for
    its response (`AgentTimeout` if none), then read for `quiet_period(timeout)` more, since the
    user-message update may arrive after the response (prompt-lifecycle.mdx:350) and a retry
    that starts no work never ends in the `idle` that `run_prompt` waits for. Agent -> client
    requests are left unanswered."""
    start = len(agent.transcript)
    req_id = await agent.send_request(
        "session/prompt",
        {"sessionId": session_id, "prompt": blocks, "idempotencyKey": idempotency_key},
    )
    response = await agent.wait_for_response(req_id, timeout=timeout)
    skip_if_auth_gated(response, "session/prompt")
    await drain_quiet(agent, quiet_period(timeout))
    entries = [e for e in agent.transcript[start:] if e.direction is Direction.RECEIVED]
    return PromptAttempt(response_entry=response, entries=entries)


def retry_problems(attempt: PromptAttempt, session_id: str, original_id: str) -> list[str]:
    """What is wrong with `attempt` as the answer to a retry of the message `original_id`
    (prompt-lifecycle.mdx:471,476): an error, another `messageId`, or a user-message update for
    any other message. An update repeating `original_id` is not an insertion."""
    problems = []
    error = attempt.error
    if error is not None:
        problems.append(f"it was answered with an error ({error!r}), not the original messageId")
    elif attempt.message_id != original_id:
        problems.append(
            f"it was answered with messageId {attempt.message_id!r}, not the original {original_id!r}"
        )
    inserted = user_message_ids(attempt.entries, session_id) - {original_id}
    if inserted:
        problems.append(f"a second message was inserted (user-message update for {sorted(inserted)!r})")
    return problems


# --- session metadata, status and cursors: titles, `session/status`, `quota/status`, `auth/status_update`,
# fork and rewind ---


@dataclass(frozen=True)
class Reply:
    """The response to one request, with the parts a judgement reads."""

    entry: TranscriptEntry

    @property
    def result(self) -> dict[str, Any] | None:
        """The `result` object of a success reply, else `None`."""
        message = self.entry.parsed
        result = message.get("result") if isinstance(message, dict) else None
        return result if isinstance(result, dict) else None

    @property
    def error(self) -> dict[str, Any] | None:
        """The `error` object of an error reply, else `None`."""
        message = self.entry.parsed
        error = message.get("error") if isinstance(message, dict) else None
        return error if isinstance(error, dict) else None

    @property
    def error_code(self) -> Any:
        error = self.error
        return error.get("code") if error is not None else None

    @property
    def error_data(self) -> Any:
        error = self.error
        return error.get("data") if error is not None else None


async def request_reply(agent: AgentProcess, method: str, params: dict[str, Any], *, timeout: float) -> Reply:
    """Send one request and wait for its response (`AgentTimeout`/`AgentExited` propagate)."""
    request_id = await agent.send_request(method, params)
    return Reply(await agent.wait_for_response(request_id, timeout=timeout))


def _index_of(transcript: list[TranscriptEntry], entry: TranscriptEntry) -> int:
    return next(index for index, candidate in enumerate(transcript) if candidate is entry)


def session_updates(
    transcript: list[TranscriptEntry], session_id: str, *, start: int = 0, end: int | None = None
) -> list[tuple[int, dict[str, Any]]]:
    """`(transcript_index, update)` for every `session/update` the agent sent for `session_id` in
    `transcript[start:end]`, in wire order. An array line contributes each element it carries."""
    found: list[tuple[int, dict[str, Any]]] = []
    for index in range(start, len(transcript) if end is None else min(end, len(transcript))):
        entry = transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            params = msg.get("params")
            if msg.get("method") != "session/update" or not isinstance(params, dict):
                continue
            update = params.get("update")
            if params.get("sessionId") == session_id and isinstance(update, dict):
                found.append((index, update))
    return found


async def session_status(agent: AgentProcess, session_id: str, *, timeout: float) -> Reply:
    """`session/status` for `session_id`. Send it only when `capabilities.session.status` is
    advertised (`schema/v2/schema.unstable.json#/$defs/SessionStatusRequest`)."""
    return await request_reply(agent, "session/status", {"sessionId": session_id}, timeout=timeout)


async def quota_status(agent: AgentProcess, *, timeout: float) -> Reply:
    """`quota/status` (no params). Send it only when `capabilities.quota` is advertised
    (`schema/v2/schema.unstable.json#/$defs/QuotaStatusRequest`)."""
    return await request_reply(agent, "quota/status", {}, timeout=timeout)


def session_info_updates(
    transcript: list[TranscriptEntry], session_id: str, *, start: int = 0
) -> list[tuple[int, dict[str, Any]]]:
    """`(transcript_index, update)` for every `session_info_update` the agent sent for
    `session_id` at or after transcript index `start`, in wire order."""
    return [
        (index, update)
        for index, update in session_updates(transcript, session_id, start=start)
        if update.get("sessionUpdate") == "session_info_update"
    ]


@dataclass(frozen=True)
class TitleSet:
    """The outcome of one `set_title` call."""

    reply: Reply
    response_index: int
    """The transcript index of the `session/set_title` response."""
    updates: list[tuple[int, dict[str, Any]]]
    """The `session_info_update`s for the session read from the request on (`session_info_updates`)."""

    @property
    def stored(self) -> str | None:
        """The title the response reports, `None` unless it is a success with a string `title`."""
        result = self.reply.result
        title = result.get("title") if result is not None else None
        return title if isinstance(title, str) else None

    @property
    def before_response(self) -> list[tuple[int, dict[str, Any]]]:
        return [(index, update) for index, update in self.updates if index < self.response_index]

    @property
    def after_response(self) -> list[tuple[int, dict[str, Any]]]:
        """The updates that arrived after the response."""
        return [(index, update) for index, update in self.updates if index > self.response_index]


async def set_title(
    agent: AgentProcess, session_id: str, title: Any, *, timeout: float, quiet: float | None = None
) -> TitleSet:
    """`session/set_title`, then, when `quiet` is given, a drain of that many seconds (the mock
    client keeps answering requests), so `TitleSet.updates` covers what trails the response. `title`
    is sent verbatim, a malformed one too. Send it only when `capabilities.session.title` is
    advertised. Only `session_info_update`s for `session_id` are collected: every other line is
    left in the transcript for the caller."""
    start = len(agent.transcript)
    reply = await request_reply(agent, "session/set_title", {"sessionId": session_id, "title": title}, timeout=timeout)
    if quiet is not None:
        await drain_quiet(agent, quiet, answer_requests=True)
    return TitleSet(
        reply,
        _index_of(agent.transcript, reply.entry),
        session_info_updates(agent.transcript, session_id, start=start),
    )


async def set_title_on_fresh_session(agent_launch, tmp_path) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    """`session/set_title` with a nonce title on a session just created on a fresh connection (so it
    is active there), after a quiet period. Returns `(stored, early, late)`: the title the response
    reports, and the `session_info_update`s for the session that arrived before the response, or in
    the quiet drain after it. SKIPs when the call does not succeed: no row judges that."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        await drain_quiet(agent, quiet_period(timeout))
        titled = await set_title(
            agent, session_id, f"TCK title {uuid.uuid4().hex[:8]}", timeout=timeout, quiet=quiet_period(timeout)
        )
        if titled.stored is None:
            pytest.skip(f"session/set_title did not succeed: {titled.reply.entry.text!r}")
        return (
            titled.stored,
            [update for _index, update in titled.before_response],
            [update for _index, update in titled.after_response],
        )


@dataclass(frozen=True)
class AuthStatusUpdate:
    """One `auth/status_update` notification the agent sent."""

    index: int
    """Its transcript index."""
    params: dict[str, Any]

    @property
    def snapshot(self) -> tuple[Any, str]:
        """What the notification reports, for comparing two: `state` and the `accounts` (omitted,
        `null` and empty are equivalent), without `_meta`."""
        return self.params.get("state"), json.dumps(self.params.get("accounts") or [], sort_keys=True)


def auth_status_updates(transcript: list[TranscriptEntry], *, start: int = 0) -> list[AuthStatusUpdate]:
    """Every `auth/status_update` notification the agent sent at or after transcript index
    `start`, in wire order."""
    found: list[AuthStatusUpdate] = []
    for index in range(start, len(transcript)):
        entry = transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            if msg.get("method") == "auth/status_update" and "id" not in msg:
                params = msg.get("params")
                found.append(AuthStatusUpdate(index, params if isinstance(params, dict) else {}))
    return found


@dataclass(frozen=True)
class MidTurnRequest:
    """The outcome of `request_during_turn`."""

    turn: PromptTurn
    request_index: int | None
    """The transcript index the request was sent at, `None` when the turn ended before it fired."""
    reply: Reply | None
    """The request's response, `None` when it never fired or was not answered in time."""
    landed_mid_turn: bool
    """Whether the response arrived before the turn ended (its idle, or the prompt's error
    response when no foreground work ran)."""


async def request_during_turn(
    agent: AgentProcess,
    session_id: str,
    blocks: list[dict[str, Any]],
    method: str,
    params: dict[str, Any],
    *,
    timeout: float,
    quiet: float | None = None,
    permission: PermissionPolicy = "allow",
    cancel: bool = False,
) -> MidTurnRequest:
    """Send `method` while a `session/prompt` turn is in flight: `run_prompt` fires the request at
    its trigger point (the turn's first active state, or `cancel_wait`), and the turn is awaited. A
    request still unanswered then is awaited too, and `quiet` seconds are drained after (the mock
    client keeps answering requests), so the transcript covers what trails the turn. A turn that
    ends before the trigger leaves the request unsent: `request_index` is `None`, which is how a
    caller tells the turn was too short to test.

    With `cancel`, the turn is one that does not end by itself (the cancel prompt): `session/cancel`
    follows once the request is answered or `quiet_period(timeout)` passes, as in
    `prompt_during_active_work`."""

    async def send() -> Any:
        return await agent.send_request(method, params)

    cancel_options: dict[str, Any] = (
        {"on_cancel": True, "cancel_after_action": quiet_period(timeout), "cancel_wait": timeout / 4}
        if cancel
        else {}
    )
    turn = await run_prompt(
        agent,
        session_id,
        blocks,
        on_action=send,
        action_cancels=False,
        permission=permission,
        timeout=timeout,
        **cancel_options,
    )
    request_index = turn.action_sent_at_index
    reply_entry = turn.action_response
    if request_index is not None and reply_entry is None:
        sent = agent.transcript[request_index].parsed
        try:
            reply_entry = await agent.wait_for_response(sent["id"], timeout=timeout)
        except (AgentTimeout, AgentExited):
            pass
    if quiet is not None:
        await drain_quiet(agent, quiet, answer_requests=True)
    turn_end = turn.idle_index if turn.idle_index is not None else turn.response_index
    landed_mid_turn = reply_entry is not None and _index_of(agent.transcript, reply_entry) < turn_end
    return MidTurnRequest(
        turn,
        request_index,
        Reply(reply_entry) if reply_entry is not None else None,
        landed_mid_turn,
    )


# --- cursors, fork and rewind (`session/fork`, `session/rewind`, the `session.rewind` client capability) ---

REWIND_CLIENT_CAPABILITIES: dict[str, Any] = {"session": {"rewind": {}}}
"""The one client capability set that lets an agent announce rewind cursors and send
`session_rewound`: `session.rewind` (`docs/protocol/v2/draft/initialization.mdx:272-277`)."""


def rewind_connection(launch: AgentLaunch) -> contextlib.AbstractAsyncContextManager[AgentProcess]:
    """`connected_agent` with `REWIND_CLIENT_CAPABILITIES`: the connection the rewind rows share."""
    return connected_agent(launch, capabilities=copy.deepcopy(REWIND_CLIENT_CAPABILITIES))


OMITTED: Any = object()
"""`fork_session`'s default for `cursor_id`: leave `cursorId` out of the request. `None` sends
an explicit `null`."""


async def fork_session(
    agent: AgentProcess,
    session_id: str,
    cwd: Any,
    *,
    timeout: float,
    cursor_id: Any = OMITTED,
    **extra: Any,
) -> Reply:
    """`session/fork` of `session_id` with `cwd`. `cursor_id` is omitted from the request by
    default, sent as `null` when `None`, and sent as given otherwise; `extra` adds request fields.
    Send it only when `capabilities.session.fork` is advertised
    (`docs/protocol/v2/draft/session-fork.mdx:63`)."""
    params: dict[str, Any] = {"sessionId": session_id, "cwd": str(cwd), **extra}
    if cursor_id is not OMITTED:
        params["cursorId"] = cursor_id
    return await request_reply(agent, "session/fork", params, timeout=timeout)


@dataclass(frozen=True)
class AnnouncedCursor:
    """One cursor an agent announced, as its `cursor_update`s left it."""

    index: int
    """The transcript index of the cursor's first `cursor_update`."""
    cursor_id: str
    anchor: dict[str, Any] | None
    capabilities: dict[str, Any]
    """The `capabilities` after every `cursor_update` read: omitted leaves them, `null` clears
    them, an object replaces them (`schema/v2/schema.unstable.json#/$defs/CursorUpdate/properties/capabilities`)."""

    @property
    def can_fork(self) -> bool:
        return self.capabilities.get("fork") is not None

    @property
    def can_rewind(self) -> bool:
        return self.capabilities.get("rewind") is not None


def announced_cursors(
    transcript: list[TranscriptEntry], session_id: str, *, end: int | None = None
) -> list[AnnouncedCursor]:
    """The cursors the agent announced on `session_id` in `transcript[:end]`, by first
    announcement. `end` (a transcript index, such as a request's) gives the capabilities the
    cursors had at that point. A `cursor_update` without a string `cursorId` is skipped."""
    cursors: dict[str, AnnouncedCursor] = {}
    for index, update in session_updates(transcript, session_id, end=end):
        if update.get("sessionUpdate") != "cursor_update":
            continue
        cursor_id = update.get("cursorId")
        if not isinstance(cursor_id, str):
            continue
        known = cursors.get(cursor_id)
        anchor = update.get("anchor") if isinstance(update.get("anchor"), dict) else None
        capabilities = known.capabilities if known is not None else {}
        if "capabilities" in update:
            capabilities = update["capabilities"] if isinstance(update["capabilities"], dict) else {}
        cursors[cursor_id] = AnnouncedCursor(
            known.index if known is not None else index,
            cursor_id,
            known.anchor if known is not None and known.anchor is not None else anchor,
            capabilities,
        )
    return list(cursors.values())


def rewind_cursors(
    transcript: list[TranscriptEntry], session_id: str, *, end: int | None = None
) -> list[AnnouncedCursor]:
    """The announced cursors of `session_id` that advertise `capabilities.rewind` at transcript
    index `end` (`announced_cursors`), by first announcement: the only ones `session/rewind` may
    be sent (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1021,1023`)."""
    return [cursor for cursor in announced_cursors(transcript, session_id, end=end) if cursor.can_rewind]


@dataclass(frozen=True)
class Rewind:
    """The outcome of one `rewind_session` call."""

    reply: Reply
    request_index: int
    response_index: int
    updates: list[tuple[int, dict[str, Any]]]
    """Every `session/update` for the session read from the request on, as `(transcript index,
    update)`, in wire order."""

    @property
    def rewound(self) -> list[tuple[int, dict[str, Any]]]:
        """The `session_rewound` updates among `updates`."""
        return [(index, update) for index, update in self.updates if update.get("sessionUpdate") == "session_rewound"]

    @property
    def before_response(self) -> list[tuple[int, dict[str, Any]]]:
        return [(index, update) for index, update in self.updates if index < self.response_index]

    @property
    def after_response(self) -> list[tuple[int, dict[str, Any]]]:
        return [(index, update) for index, update in self.updates if index > self.response_index]


async def rewind_session(
    agent: AgentProcess, session_id: str, cursor_id: str, *, timeout: float, quiet: float | None = None
) -> Rewind:
    """`session/rewind` at `cursor_id`, collecting the session's updates until the response. When
    `quiet` is given, a drain of that many seconds follows (the mock client keeps answering
    requests), so `Rewind.updates` also covers what trails the response. Send it only after an
    announced cursor advertised `capabilities.rewind` (`rewind_cursors`); a request with any other
    id probes the `-32602` rule."""
    request_index = len(agent.transcript)
    reply = await request_reply(
        agent, "session/rewind", {"sessionId": session_id, "cursorId": cursor_id}, timeout=timeout
    )
    if quiet is not None:
        await drain_quiet(agent, quiet, answer_requests=True)
    return Rewind(
        reply,
        request_index,
        _index_of(agent.transcript, reply.entry),
        session_updates(agent.transcript, session_id, start=request_index),
    )


def replay_user_text(updates: list[tuple[int, TranscriptEntry]], session_id: str | None = None) -> list[str]:
    """The text of each user message in a replay (`resume_session`'s `updates`), in order of first
    appearance, for `session_id` when given. A message is built as the updates say
    (`docs/protocol/v2/draft/prompt-lifecycle.mdx:590-595`): a `user_message` `content` array
    replaces what the message has gathered, `null` clears it, and each `user_message_chunk` appends
    its block. Only `text` blocks count, joined in order. The agent need not retain a prompt
    (`docs/protocol/v2/draft/session-setup.mdx:240-243`), so an absent text is not a finding by itself."""
    messages: dict[str, list[Any]] = {}
    for _index, entry in updates:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            params = msg.get("params")
            update = params.get("update") if isinstance(params, dict) else None
            if msg.get("method") != "session/update" or not isinstance(update, dict):
                continue
            kind, message_id = update.get("sessionUpdate"), update.get("messageId")
            if kind not in _USER_MESSAGE_UPDATES or not isinstance(message_id, str):
                continue
            if session_id is not None and params.get("sessionId") != session_id:
                continue
            blocks = messages.setdefault(message_id, [])
            if kind == "user_message_chunk":
                blocks.append(update.get("content"))
            elif "content" in update:
                blocks[:] = update["content"] if isinstance(update["content"], list) else []
    return [
        "".join(
            block["text"]
            for block in blocks
            if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str)
        )
        for blocks in messages.values()
    ]


@dataclass(frozen=True)
class ForkedReplay:
    """The outcome of `fork_then_resume`."""

    fork: Reply
    fork_id: str | None
    """The new session's id, `None` when the fork did not succeed."""
    resume: Reply | None
    """The fork's `session/resume` response, `None` when there was no fork to resume."""
    updates: list[tuple[int, TranscriptEntry]]
    """The `session/update`s read before the resume response (`resume_session`), in wire order."""

    @property
    def replayed(self) -> bool:
        """Whether the resume succeeded."""
        return self.resume is not None and self.resume.result is not None

    @property
    def user_text(self) -> list[str]:
        """The user messages of the fork's replay (`replay_user_text`)."""
        return replay_user_text(self.updates, self.fork_id)


async def fork_then_resume(
    agent: AgentProcess,
    session_id: str,
    cwd: Any,
    *,
    timeout: float,
    cursor_id: Any = OMITTED,
) -> ForkedReplay:
    """`session/fork` of `session_id` (`fork_session`), then `session/resume` of the new session with
    `replayFrom: {"type": "start"}`: the fork's response carries no history, a client reads it with a
    replay (`docs/protocol/v2/draft/session-fork.mdx:105`). The replay is returned for the caller to
    judge (`replay_user_text`); a fork that failed, or a resume that did, is in the result rather than
    raised."""
    fork = await fork_session(agent, session_id, cwd, timeout=timeout, cursor_id=cursor_id)
    fork_id = fork.result.get("sessionId") if fork.result is not None else None
    if not isinstance(fork_id, str) or not fork_id:
        return ForkedReplay(fork, None, None, [])
    resume, updates = await resume_session(
        agent, fork_id, cwd, replay_from={"type": "start"}, timeout=timeout
    )
    return ForkedReplay(fork, fork_id, Reply(resume), updates)
