"""The authentication surface: `authMethods` shape, the terminal-method client-capability
gate, the `authenticate`/`session/new` flow, `logout`, and the `auth/status` query and `auth/status_update` notification (ACP-AUTH-001..012).

Deliberately not asserted here: that a non-empty `authMethods` implies `session/new` fails with
`-32000` before authentication (v1: MAY, not MUST -- `testy` itself does not enforce it), and
nothing about session state after `logout`.

The ADVISORY `auth/status` rows (ACP-AUTH-008..012) never SKIP with the `AUTH-GATED:` marker: an
ADVISORY row must not block the verdict, so a `-32000` answer or a login that fails or never answers
SKIPs plainly.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import AsyncIterator, Callable
from typing import Any

import pytest

from tck.common.harness import AgentProcess, AgentTimeout
from tck.common.plugin import current_allow_logout, current_auth_method_id, skip_if_login_times_out
from tck.v1.protocol import AUTH_STATES, AUTHENTICATION_REQUIRED
from tck.v1.validation import validate_against_def, validate_agent_response

from ._helpers import (
    AuthStatusUpdate,
    Reply,
    auth_status_updates,
    connected_agent,
    new_session,
    quiet_period,
    read_answering,
    request_reply,
    skip_if_version_mismatch,
    unusable_auth_method_reason,
)


@pytest.mark.requirement("ACP-AUTH-001")
async def test_auth_methods_have_unique_ids(agent_initialize_result):
    """ACP-AUTH-001 (ADVISORY -- the schema only describes `id` as unique, it is not a MUST).
    Schema-shape validation is already covered by ACP-SCHEMA-001; this adds the id-uniqueness
    check schema validation can't express.

    Reads the cached `agent_initialize_result` instead of sending a second `initialize` --
    a repeat `initialize` is unspecified in v1 and a strict agent may reject it with -32600."""
    outcome = agent_initialize_result
    assert outcome.result is not None, f"initialize did not succeed: {outcome.error_message}"
    auth_methods = outcome.result.get("authMethods")
    if not auth_methods:
        return  # nothing to check -- vacuously true, per "authMethods (if present)"
    assert isinstance(auth_methods, list)
    # Entries without a string id are a shape problem, left to ACP-SCHEMA-001.
    ids = [
        method.get("id")
        for method in auth_methods
        if isinstance(method, dict) and isinstance(method.get("id"), str)
    ]
    assert len(ids) == len(set(ids)), f"authMethods ids are not unique: {ids!r}"


@pytest.mark.requirement("ACP-AUTH-002")
async def test_no_terminal_auth_method_without_client_capability(agent_launch):
    """ACP-AUTH-002. Connects with `clientCapabilities: {}` explicitly (no `auth.terminal`)
    and asserts no `authMethods[*].type == "terminal"` is advertised."""
    async with connected_agent(agent_launch, handshake=False) as agent:
        req_id = await agent.send_request("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"initialize did not succeed: {entry.text!r}"
        )
        auth_methods = msg["result"].get("authMethods") or []
        terminal_methods = [
            method for method in auth_methods if isinstance(method, dict) and method.get("type") == "terminal"
        ]
        assert not terminal_methods, (
            "agent advertised authMethods[*].type == 'terminal' without the client advertising "
            f"clientCapabilities.auth.terminal: {terminal_methods!r}"
        )


@pytest.mark.requirement("ACP-AUTH-003")
async def test_authenticate_then_session_new_succeeds(agent_launch, tmp_path):
    """ACP-AUTH-003 (CAPABILITY, `capability="inferred:authMethods"`). Only exercised when
    `authMethods` is non-empty AND `--tck-auth-method` names one of its non-terminal entries --
    SKIPs otherwise, since the TCK cannot guess a valid `methodId`, v1 never requires a testable
    auth flow to exist, and a client must not `authenticate` with a `terminal` method.

    `authenticate` succeeding is never asserted -- a real agent may legitimately reject
    bad/expired/cancelled credentials, so an `authenticate` error SKIPs with a distinct reason,
    and one that never answers SKIPs with `AUTH-GATED:` (the login may be interactive).
    When it does return a result, the one hard assertion is that a subsequent `session/new` on
    the same connection does not fail with `-32000`."""
    method_id = current_auth_method_id()
    if method_id is None:
        pytest.skip("no --tck-auth-method given; cannot exercise the authenticate flow")

    async with connected_agent(agent_launch, handshake=False) as agent:
        init_id = await agent.send_request("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        init_entry = await agent.wait_for_response(init_id, timeout=agent_launch.default_timeout)
        init_msg = init_entry.parsed
        assert isinstance(init_msg, dict) and isinstance(init_msg.get("result"), dict), (
            f"initialize did not succeed: {init_entry.text!r}"
        )
        auth_methods = init_msg["result"].get("authMethods") or []
        if not auth_methods:
            pytest.skip("agent advertises no authMethods; nothing to authenticate against")
        reason = unusable_auth_method_reason(auth_methods, method_id)
        if reason is not None:
            pytest.skip(f"not calling authenticate: {reason}")

        auth_id = await agent.send_request("authenticate", {"methodId": method_id})
        with skip_if_login_times_out("authenticate", method_id, agent_launch.default_timeout):
            auth_entry = await agent.wait_for_response(auth_id, timeout=agent_launch.default_timeout)
        auth_msg = auth_entry.parsed
        if not (isinstance(auth_msg, dict) and isinstance(auth_msg.get("result"), dict)):
            detail = (auth_msg.get("error") if isinstance(auth_msg, dict) else None) or auth_entry.text
            pytest.skip(f"authenticate with methodId={method_id!r} failed: {detail!r}")
        session_id = await agent.send_request(
            "session/new", {"cwd": str(tmp_path), "mcpServers": []}
        )
        session_entry = await agent.wait_for_response(session_id, timeout=agent_launch.default_timeout)
        session_msg = session_entry.parsed
        # Only "not -32000" is assertable here -- full success shape is already covered
        # elsewhere (ACP-SESSION-001 etc.) for the non-auth-gated path.
        error = session_msg.get("error") if isinstance(session_msg, dict) else None
        assert not (isinstance(error, dict) and error.get("code") == AUTHENTICATION_REQUIRED), (
            f"session/new failed with -32000 (authentication required) after a successful "
            f"authenticate: {session_entry.text!r}"
        )


@pytest.mark.requirement("ACP-AUTH-005")
async def test_session_new_not_gated_when_no_auth_methods_advertised(agent_launch, tmp_path):
    """ACP-AUTH-005 (ADVISORY). If `initialize` advertises no `authMethods` at all,
    `session/new` must not fail with `-32000` -- there would be no defined remedy. Any other
    `session/new` outcome PASSes here; whether it succeeded is ACP-SESSION-001's concern. SKIPs
    when the agent does advertise auth methods (that case is ACP-AUTH-003's territory)."""
    async with connected_agent(agent_launch, handshake=False) as agent:
        init_id = await agent.send_request("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        init_entry = await agent.wait_for_response(init_id, timeout=agent_launch.default_timeout)
        init_msg = init_entry.parsed
        assert isinstance(init_msg, dict) and isinstance(init_msg.get("result"), dict), (
            f"initialize did not succeed: {init_entry.text!r}"
        )
        auth_methods = init_msg["result"].get("authMethods") or []
        if auth_methods:
            pytest.skip("agent advertises authMethods; this only concerns the empty case")

        session_id = await agent.send_request(
            "session/new", {"cwd": str(tmp_path), "mcpServers": []}
        )
        entry = await agent.wait_for_response(session_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        error = msg.get("error") if isinstance(msg, dict) else None
        assert not (isinstance(error, dict) and error.get("code") == AUTHENTICATION_REQUIRED), (
            "session/new failed with -32000 (authentication required) although initialize "
            f"advertised no authMethods: {entry.text!r}"
        )


@pytest.mark.requirement("ACP-AUTH-006")
async def test_terminal_auth_capability_initialize_validates(agent_launch):
    """ACP-AUTH-006. The only handshake in the suite that advertises `auth.terminal: true`, so
    the only place a conforming agent's `terminal` auth methods are ever schema-validated.
    Never launches the terminal flow, and never passes such a method to `authenticate`.

    `AuthMethod`'s `type` is its discriminator, but the schema's `anyOf` also accepts a
    malformed `type: "terminal"` entry as an `agent` method, so each such entry is validated
    against `AuthMethodTerminal` itself as well. Only the result is judged; the response
    envelope is ACP-JSONRPC-002's concern."""
    async with connected_agent(agent_launch, handshake=False) as agent:
        req_id = await agent.send_request(
            "initialize",
            {"protocolVersion": 1, "clientCapabilities": {"auth": {"terminal": True}}},
        )
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"initialize did not succeed: {entry.text!r}"
        )
        skip_if_version_mismatch(msg["result"])
        issues: list = validate_against_def("InitializeResponse", msg["result"])
        auth_methods = msg["result"].get("authMethods")
        for index, method in enumerate(auth_methods if isinstance(auth_methods, list) else []):
            if isinstance(method, dict) and method.get("type") == "terminal":
                issues.extend(
                    (f"authMethods/{index}", issue)
                    for issue in validate_against_def("AuthMethodTerminal", method)
                )
        assert not issues, (
            f"initialize result with auth.terminal advertised failed schema validation: {issues!r}"
        )


@pytest.mark.requirement("ACP-AUTH-004")
@pytest.mark.capability("agentCapabilities.auth.logout")
@pytest.mark.revokes("auth", reason="logout may drop credentials other tests rely on")
async def test_logout_succeeds(agent_launch):
    """ACP-AUTH-004. If `--tck-auth-method` was given, `connected_agent`'s handshake has
    already authenticated, so `logout` runs on that authenticated connection; otherwise it's
    called standalone. Only its own success is checked, nothing about session state after.

    SKIPs unless `--allow-logout`/`--tck-allow-logout` was given, since calling `logout` for
    real may revoke the operator's own credentials -- v2's `ACP-AUTH-004` gates `auth/logout`
    the same way."""
    if not current_allow_logout():
        pytest.skip(
            "logout not exercised: pass --allow-logout (it may revoke the operator's credentials)"
        )
    async with connected_agent(agent_launch) as agent:
        req_id = await agent.send_request("logout", {})
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"logout did not succeed with an object result: {entry.text!r}"
        )


@contextlib.asynccontextmanager
async def _unauthenticated_agent(agent_launch, agent_initialize_result) -> AsyncIterator[AgentProcess]:
    """A fresh connection that has not authenticated (even with `--tck-auth-method`:
    `authenticate=False`), after the version-mismatch check. `auth/status` is a pure query, so
    using it never changes the agent's authentication."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    async with connected_agent(agent_launch, authenticate=False) as agent:
        yield agent


async def _fresh_auth_status(agent_launch, agent_initialize_result) -> tuple[dict | None, str]:
    """Send `auth/status` on a fresh unauthenticated connection. Returns the parsed response and
    its raw text."""
    async with _unauthenticated_agent(agent_launch, agent_initialize_result) as agent:
        req_id = await agent.send_request("auth/status", {})
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        return (msg if isinstance(msg, dict) else None), entry.text


def _assert_auth_status_accepted(msg: dict | None, text: str, when: str) -> None:
    """ACP-AUTH-007's judgement of one `auth/status` answer sent `when`: a schema-valid result,
    never an error and `-32000` above all."""
    error = msg.get("error") if msg is not None else None
    if isinstance(error, dict):
        if error.get("code") == AUTHENTICATION_REQUIRED:
            raise AssertionError(
                f"auth/status was rejected with -32000 (authentication required) {when}; "
                f"it is how a client learns whether authentication is needed: {text!r}"
            )
        raise AssertionError(f"auth/status returned an error instead of a result {when}: {text!r}")
    assert msg is not None and "result" in msg, f"auth/status returned no result {when}: {text!r}"
    issues = validate_agent_response("auth/status", msg)
    assert not issues, f"auth/status result {when} failed AuthStatusResponse validation: {issues!r}"


@pytest.mark.requirement("ACP-AUTH-007")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_auth_status_succeeds_before_authenticating(agent_launch, agent_initialize_result):
    """ACP-AUTH-007. `auth/status` right after `initialize`, with no `authenticate`, returns a
    schema-valid `AuthStatusResponse`; an error, `-32000` above all, is a FAIL. Does not go
    through `skip_if_auth_gated`: the method exists to be answerable while unauthenticated."""
    msg, text = await _fresh_auth_status(agent_launch, agent_initialize_result)
    _assert_auth_status_accepted(msg, text, "before authenticating")


@pytest.mark.requirement("ACP-AUTH-007")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_auth_status_succeeds_after_session_new(agent_launch, agent_initialize_result, tmp_path):
    """ACP-AUTH-007. `auth/status` is accepted at any time after `initialize`
    (`authentication.mdx:331`), so it is asked again once a session exists, and also once
    `authenticate` has run when `--tck-auth-method` is given (`connected_agent` authenticates
    right after `initialize`). A session this connection cannot create SKIPs with `AUTH-GATED:`
    (`new_session`) as for any CAPABILITY row."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        if current_auth_method_id() is not None:
            reply = await request_reply(agent, "auth/status", {}, timeout=timeout)
            _assert_auth_status_accepted(reply.entry.parsed, reply.entry.text, "after authenticate")
        await new_session(agent, tmp_path, timeout=timeout)
        reply = await request_reply(agent, "auth/status", {}, timeout=timeout)
        _assert_auth_status_accepted(reply.entry.parsed, reply.entry.text, "after session/new")


@pytest.mark.requirement("ACP-AUTH-008")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_auth_status_state_is_defined_or_underscore_prefixed(
    agent_launch, agent_initialize_result
):
    """ACP-AUTH-008 (ADVISORY). The `state` of an `auth/status` result is one of the four
    defined values or `_`-prefixed. SKIPs when the call yields no string `state`: that is
    ACP-AUTH-007's failure, not a second one."""
    msg, text = await _fresh_auth_status(agent_launch, agent_initialize_result)
    result = msg.get("result") if msg is not None else None
    state = result.get("state") if isinstance(result, dict) else None
    if not isinstance(state, str):
        pytest.skip(f"auth/status returned no string state to judge: {text!r}")
    assert state in AUTH_STATES or state.startswith("_"), (
        f"auth/status state {state!r} is neither a defined value ({sorted(AUTH_STATES)}) nor "
        f"`_`-prefixed; other strings are reserved for future ACP variants: {text!r}"
    )


def _usable_auth_method(agent_initialize_result) -> tuple[str | None, str]:
    """The `--tck-auth-method` id when `authenticate` may be called with it, else `None` and why not."""
    method_id = current_auth_method_id()
    if method_id is None:
        return None, "no --tck-auth-method given"
    outcome = agent_initialize_result.result
    reason = unusable_auth_method_reason(
        outcome.get("authMethods") if isinstance(outcome, dict) else None, method_id
    )
    if reason is not None:
        return None, f"not calling authenticate: {reason}"
    return method_id, ""


async def _try_login(agent: AgentProcess, method_id: str, timeout: float) -> str | None:
    """Send `authenticate`; `None` when it answered with a result, else why it did not. Never
    carries the `AUTH-GATED:` marker, which the callers' ADVISORY rows must not use."""
    req_id = await agent.send_request("authenticate", {"methodId": method_id})
    try:
        entry = await agent.wait_for_response(req_id, timeout=timeout)
    except AgentTimeout:
        return f"authenticate with methodId={method_id!r} did not answer within {timeout}s"
    if Reply(entry).result is None:
        return f"authenticate with methodId={method_id!r} failed: {entry.text!r}"
    return None


def _is_status_update(entry: Any) -> bool:
    message = entry.parsed
    return isinstance(message, dict) and message.get("method") == "auth/status_update" and "id" not in message


async def _collect_updates(
    agent: AgentProcess,
    start: int,
    quiet: float,
    enough: Callable[[list[AuthStatusUpdate]], bool],
) -> list[AuthStatusUpdate]:
    """The `auth/status_update`s at or after transcript index `start`, read until `enough` accepts
    them or `quiet` seconds have passed (the spec gives no deadline)."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + quiet
    while True:
        updates = auth_status_updates(agent.transcript, start=start)
        remaining = deadline - loop.time()
        if enough(updates) or remaining <= 0:
            return updates
        if await read_answering(agent, remaining, since=len(agent.transcript), until=_is_status_update) is None:
            return auth_status_updates(agent.transcript, start=start)


def _snapshot(result: dict[str, Any]) -> tuple[Any, str]:
    return AuthStatusUpdate(-1, result).snapshot


@pytest.mark.requirement("ACP-AUTH-009")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_authenticate_that_changes_status_sends_update(agent_launch, agent_initialize_result):
    """ACP-AUTH-009 (ADVISORY, `authentication.mdx:434`). On a fresh connection that reports
    `unauthenticated`, a successful `authenticate` (`--tck-auth-method`) that changes the
    `auth/status` snapshot is followed by an `auth/status_update` carrying the new snapshot, within
    a quiet period. SKIPs, never with `AUTH-GATED:`, when any precondition fails: no usable
    `--tck-auth-method`, no `unauthenticated` start (stored credentials persist), a refused or
    unanswered `authenticate`, or an unchanged snapshot."""
    method_id, why = _usable_auth_method(agent_initialize_result)
    if method_id is None:
        pytest.skip(why)
    timeout = agent_launch.default_timeout
    async with _unauthenticated_agent(agent_launch, agent_initialize_result) as agent:
        before = (await request_reply(agent, "auth/status", {}, timeout=timeout)).result
        if before is None or before.get("state") != "unauthenticated":
            pytest.skip(f"the fresh connection does not report `unauthenticated`: {before!r}")
        start = len(agent.transcript)
        failure = await _try_login(agent, method_id, timeout)
        if failure is not None:
            pytest.skip(failure)
        after = (await request_reply(agent, "auth/status", {}, timeout=timeout)).result
        if after is None:
            pytest.skip("auth/status after authenticate returned no result (ACP-AUTH-007's concern)")
        new_snapshot = _snapshot(after)
        if new_snapshot == _snapshot(before):
            pytest.skip(f"authenticate did not change the auth/status snapshot: {after!r}")
        updates = await _collect_updates(
            agent,
            start,
            quiet_period(timeout),
            lambda found: any(update.snapshot == new_snapshot for update in found),
        )
        assert any(update.snapshot == new_snapshot for update in updates), (
            f"authenticate changed the auth/status snapshot from {before!r} to {after!r}, but no "
            f"auth/status_update carrying the new snapshot arrived within the quiet period; "
            f"updates seen: {[update.params for update in updates]!r}"
        )


@pytest.mark.requirement("ACP-AUTH-010")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_consecutive_status_updates_differ(agent_launch, agent_initialize_result):
    """ACP-AUTH-010 (ADVISORY, `authentication.mdx:434`). Over one fresh connection that queries
    `auth/status`, authenticates when `--tck-auth-method` is usable (a refused or unanswered login
    is not judged) and then waits a quiet period, no two consecutive `auth/status_update`
    notifications carry equal snapshots. SKIPs with fewer than two updates. An `auth/status`
    response is not an update."""
    method_id, _why = _usable_auth_method(agent_initialize_result)
    timeout = agent_launch.default_timeout
    async with _unauthenticated_agent(agent_launch, agent_initialize_result) as agent:
        await request_reply(agent, "auth/status", {}, timeout=timeout)
        if method_id is not None:
            await _try_login(agent, method_id, timeout)

        def duplicated(found: list[AuthStatusUpdate]) -> bool:
            return any(a.snapshot == b.snapshot for a, b in zip(found, found[1:]))

        updates = await _collect_updates(agent, 0, quiet_period(timeout), duplicated)
    if len(updates) < 2:
        pytest.skip(f"fewer than two auth/status_update notifications to compare: {len(updates)}")
    repeated = [(a.params, b.params) for a, b in zip(updates, updates[1:]) if a.snapshot == b.snapshot]
    assert not repeated, (
        "two consecutive auth/status_update notifications carried the same snapshot, although "
        f"agents SHOULD only send one when the status differs from the last sent: {repeated!r}"
    )


@pytest.mark.requirement("ACP-AUTH-011")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_not_required_status_does_not_gate_session_new(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-AUTH-011 (ADVISORY, `authentication.mdx:345,348`). A fresh unauthenticated connection
    that reports `not_required` can create a session: `session/new` is not rejected with `-32000`.
    Any other `session/new` failure is ACP-SESSION-001's concern. SKIPs, without `AUTH-GATED:`,
    unless the state is `not_required`; `authenticated` does not guarantee valid credentials, so
    it is not judged."""
    timeout = agent_launch.default_timeout
    async with _unauthenticated_agent(agent_launch, agent_initialize_result) as agent:
        status = (await request_reply(agent, "auth/status", {}, timeout=timeout)).result
        if status is None or status.get("state") != "not_required":
            pytest.skip(f"auth/status does not report `not_required`: {status!r}")
        reply = await request_reply(
            agent, "session/new", {"cwd": str(tmp_path), "mcpServers": []}, timeout=timeout
        )
        assert reply.error_code != AUTHENTICATION_REQUIRED, (
            "auth/status reported `not_required` but session/new failed with -32000 "
            f"(authentication required): {reply.entry.text!r}"
        )


@pytest.mark.requirement("ACP-AUTH-012")
@pytest.mark.capability("agentCapabilities.auth.status")
async def test_authenticated_status_lists_an_active_account(agent_launch, agent_initialize_result):
    """ACP-AUTH-012 (ADVISORY, `authentication.mdx:343,350,411`). A fresh connection that reports
    `authenticated` (credentials are configured) lists at least one account and marks at least one
    `active: true`. SKIPs, without `AUTH-GATED:`, unless the state is `authenticated`, which a
    freshly started agent reports only when it holds stored credentials."""
    msg, text = await _fresh_auth_status(agent_launch, agent_initialize_result)
    result = msg.get("result") if msg is not None else None
    if not isinstance(result, dict) or result.get("state") != "authenticated":
        pytest.skip(f"auth/status does not report `authenticated`: {text!r}")
    accounts = result.get("accounts")
    assert isinstance(accounts, list) and accounts, (
        f"auth/status reported `authenticated` but lists no accounts: {text!r}"
    )
    assert any(isinstance(account, dict) and account.get("active") is True for account in accounts), (
        f"auth/status reported `authenticated` but no account is marked `active: true`: {text!r}"
    )
