"""The v2 authentication surface: `authMethods` shape, the terminal-method client-capability
gate, the `auth/login`/`auth/logout`/`session/new` flow, and the open-enum `type` rule
(ACP-AUTH-001..006/206/208/210/211/213), plus the `auth/status` query (ACP-AUTH-007/008), the
`auth/status_update` notification and the state/accounts consistency checks (ACP-AUTH-009..012) and
the repeated `auth/login` (ACP-AUTH-212).

v2 renames v1's `authenticate`/`logout` to `auth/login`/`auth/logout` and drops the separate
`agentCapabilities.auth.logout` marker. Ids shared with v1 name the same rule; the `2xx` ids are
v2-only rules.

Deliberately not asserted: that non-empty `authMethods` implies `session/new` fails with
`-32000` before authentication (no RFC keyword); session state after `auth/logout`; that
`auth/login`/`auth/logout` themselves succeed (a real agent may legitimately reject
bad/expired credentials -- that SKIPs with a diagnosable reason instead of FAILing).

The `auth/login` probe for an unadvertised `methodId` (ACP-AUTH-208/210) deliberately breaks the
client rule to send only advertised ids: the spec defines the agent's answer
(`authentication.mdx:195`). It uses a `_tck`-prefixed id that cannot collide with an agent's own
and never targets a `terminal` id (a bold client MUST NOT, `authentication.mdx:180,221-222`).

The ADVISORY `auth/status` rows (ACP-AUTH-009..012/212) never SKIP with the `AUTH-GATED:` marker: an
ADVISORY row must not block the verdict, so a `-32000` answer or a login that fails or never
answers SKIPs plainly (`auth_gate_prefix`). The local `_try_login` returns the failure instead of SKIPping,
because ACP-AUTH-010 does not judge a failed login.
"""

from __future__ import annotations

import contextlib

import pytest

from tck.common.harness import AgentProcess, AgentTimeout
from tck.common.plugin import (
    current_allow_logout,
    current_auth_method_id,
    current_initialize_auth_methods,
    skip_if_login_times_out,
)

from .. import SPEC
from ..protocol import (
    AUTH_STATES,
    AUTHENTICATION_REQUIRED,
    INVALID_PARAMS,
    METHOD_NOT_FOUND,
    is_valid_open_enum_value,
)
from ..validation import validate_agent_response, validate_def_value
from ._helpers import (
    AuthStatusUpdate,
    Reply,
    advertises_session,
    auth_status_updates,
    connected_agent,
    drain_quiet,
    new_session,
    quiet_period,
    request_reply,
    skip_if_version_mismatch,
    validate_login_method_id,
)


@contextlib.asynccontextmanager
async def _initialized_agent(agent_launch, *, capabilities=None):
    """A fresh connection with a manual `initialize` (optional `capabilities` override), SKIPping
    with `VERSION-MISMATCH:` unless the agent negotiated v2. Kept local rather than shared,
    since these tests need `handshake=False` to control `auth/login` timing relative to their
    own SKIP checks. Yields `(agent, init_result)`.
    """
    async with connected_agent(agent_launch, handshake=False) as agent:
        params = SPEC.initialize_params()
        if capabilities is not None:
            params = {**params, "capabilities": capabilities}
        req_id = await agent.send_request("initialize", params)
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.startup_timeout)
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"initialize did not succeed: {entry.text!r}"
        )
        skip_if_version_mismatch(msg["result"])
        yield agent, msg["result"]


@pytest.mark.requirement("ACP-AUTH-001")
async def test_auth_methods_have_unique_method_ids(agent_initialize_result):
    """ACP-AUTH-001 (MANDATORY: "Each `methodId` MUST be unique within the list",
    `authentication.mdx:54`). Schema-shape
    validation of `authMethods` is already covered by ACP-SCHEMA-001; this adds the
    id-uniqueness check schema validation alone can't express. Uses the cached
    `agent_initialize_result` rather than a second connection -- the handshake result is already on
    hand."""
    outcome = agent_initialize_result
    assert outcome.result is not None, f"initialize did not succeed: {outcome.error_message}"
    skip_if_version_mismatch(outcome.result)
    auth_methods = outcome.result.get("authMethods")
    if not auth_methods:
        # Nothing to check here -- record it as a SKIP, not a vacuous PASS.
        pytest.skip("agent advertises no authMethods")
    assert isinstance(auth_methods, list)
    method_ids = [method.get("methodId") for method in auth_methods if isinstance(method, dict)]
    assert len(method_ids) == len(set(method_ids)), f"authMethods methodIds are not unique: {method_ids!r}"


@pytest.mark.requirement("ACP-AUTH-206")
async def test_auth_method_type_is_a_defined_or_prefixed_value(agent_initialize_result):
    """ACP-AUTH-206 (MANDATORY, new in v2). Every `authMethods[*].type` is `"agent"`,
    `"terminal"`, or begins with `_` -- the general open-enum extensibility rule applied to this
    field (`docs/protocol/v2/draft/authentication.mdx:122-124`)."""
    outcome = agent_initialize_result
    assert outcome.result is not None, f"initialize did not succeed: {outcome.error_message}"
    skip_if_version_mismatch(outcome.result)
    auth_methods = outcome.result.get("authMethods") or []
    if not auth_methods:
        # A vacuous PASS is more misleading than a SKIP for a MANDATORY row (SKIPPED doesn't
        # block conformance; FAIL/NOT_TESTED do).
        pytest.skip("agent advertises no authMethods")
    defined = frozenset({"agent", "terminal"})
    for method in auth_methods:
        if not isinstance(method, dict):
            continue
        type_value = method.get("type")
        assert is_valid_open_enum_value(type_value, defined), (
            f"authMethods entry has an unrecognized, non-`_`-prefixed type: {method!r}"
        )


@pytest.mark.requirement("ACP-AUTH-002")
async def test_no_terminal_auth_method_without_client_capability(agent_launch):
    """ACP-AUTH-002 (MANDATORY: "Agents MUST NOT advertise a `terminal` method unless this
    capability is present", `authentication.mdx:153-155`). Connects with no
    `capabilities.auth.terminal` (the default v2 handshake omits it entirely) and asserts no
    `authMethods[*].type == "terminal"` is advertised."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        auth_methods = init_result.get("authMethods") or []
        terminal_methods = [
            method for method in auth_methods if isinstance(method, dict) and method.get("type") == "terminal"
        ]
        assert not terminal_methods, (
            "agent advertised authMethods[*].type == 'terminal' without the client advertising "
            f"capabilities.auth.terminal: {terminal_methods!r}"
        )


def _terminal_entries(init_result: dict) -> list[dict]:
    auth_methods = init_result.get("authMethods") or []
    return [method for method in auth_methods if isinstance(method, dict) and method.get("type") == "terminal"]


@pytest.mark.requirement("ACP-AUTH-006")
async def test_terminal_auth_method_descriptor_shape(agent_launch):
    """ACP-AUTH-006 (MANDATORY). On a dedicated connection that *does* advertise
    `capabilities.auth.terminal: {}`, every `type: "terminal"` entry's `args` (if present) is an
    array of strings and `env` (if present) an array of well-formed `EnvVariable` objects
    (`schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal`). `null` is not "omitted": the
    schema has no nullable branch, and `x-deserialize-default-on-null` is an SDK receiver
    leniency. Name uniqueness is ACP-AUTH-213's (SHOULD). Conditional on at least one terminal
    entry actually appearing -- SKIPs otherwise, since there is nothing to check."""
    async with _initialized_agent(agent_launch, capabilities={"auth": {"terminal": {}}}) as (agent, init_result):
        terminal_methods = _terminal_entries(init_result)
        if not terminal_methods:
            pytest.skip("agent advertises no type=='terminal' authMethods entry; nothing to check")
        for method in terminal_methods:
            if "args" in method:
                args = method["args"]
                assert isinstance(args, list) and all(isinstance(a, str) for a in args), (
                    f"terminal authMethods entry's args must be an array of strings: {method!r}"
                )
            if "env" in method:
                env = method["env"]
                assert isinstance(env, list), f"terminal authMethods entry's env must be an array: {method!r}"
                for var in env:
                    assert (
                        isinstance(var, dict)
                        and isinstance(var.get("name"), str)
                        and isinstance(var.get("value"), str)
                    ), f"env entry is not a well-formed EnvVariable (name/value both required strings): {var!r}"


@pytest.mark.requirement("ACP-AUTH-213")
async def test_terminal_auth_method_env_names_are_unique(agent_launch):
    """ACP-AUTH-213 (ADVISORY). On a dedicated connection that advertises
    `capabilities.auth.terminal: {}`, each `type: "terminal"` entry's `env` names are unique
    (SHOULD; otherwise the last entry with a name wins, `authentication.mdx:208-209`). SKIPs when
    no terminal entry carries an `env` with two or more well-formed entries; a malformed `env`
    is ACP-AUTH-006's concern."""
    async with _initialized_agent(agent_launch, capabilities={"auth": {"terminal": {}}}) as (agent, init_result):
        checked = False
        for method in _terminal_entries(init_result):
            env = method.get("env")
            if not isinstance(env, list):
                continue
            names = [var["name"] for var in env if isinstance(var, dict) and isinstance(var.get("name"), str)]
            if len(names) < 2:
                continue
            checked = True
            assert len(names) == len(set(names)), (
                f"terminal authMethods entry's env names are not unique (the last one wins): {names!r}"
            )
        if not checked:
            pytest.skip("no type=='terminal' authMethods entry carries an env with two or more entries")


@pytest.mark.requirement("ACP-AUTH-003")
async def test_login_then_session_new_succeeds(agent_launch, tmp_path):
    """ACP-AUTH-003 (CAPABILITY, `capability="inferred:authMethods"`; v1's `authenticate` is
    renamed `auth/login`). SKIPs unless `authMethods`
    is non-empty and `--tck-auth-method` was given (the TCK cannot guess a `methodId`), or if
    `validate_login_method_id` rejects an unadvertised/terminal id.

    `auth/login` succeeding is not a hard requirement -- an agent may legitimately reject
    bad/expired credentials, which SKIPs with a diagnosable reason instead of failing. But
    `-32601` FAILs: an agent advertising `authMethods` MUST implement `auth/login`
    (authentication.mdx:53-55), and so does `-32602` for an advertised `type: "agent"` entry
    (`authentication.mdx:195`: `-32602` is for an id that is not an advertised login method; a
    custom `_`-prefixed type may legitimately answer it, so that SKIPs). After a successful login, a `session/new` on the same connection
    (only when `capabilities.session` is advertised) must not fail with `-32000`.

    The `--tck-auth-method` check happens inside `_initialized_agent`, after the
    version-mismatch check has already had a chance to fire, so a version-mismatched agent
    SKIPs with `VERSION-MISMATCH:` rather than an unrelated reason."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        method_id = current_auth_method_id()
        if method_id is None:
            pytest.skip("no --tck-auth-method given; cannot exercise the auth/login flow")

        auth_methods = init_result.get("authMethods") or []
        if not auth_methods:
            pytest.skip("agent advertises no authMethods; nothing to authenticate against")
        method = validate_login_method_id(auth_methods, method_id)

        login_id = await agent.send_request("auth/login", {"methodId": method_id})
        with skip_if_login_times_out("auth/login", method_id, agent_launch.default_timeout):
            login_entry = await agent.wait_for_response(login_id, timeout=agent_launch.default_timeout)
        login_msg = login_entry.parsed
        if not (isinstance(login_msg, dict) and isinstance(login_msg.get("result"), dict)):
            error = login_msg.get("error") if isinstance(login_msg, dict) else None
            code = error.get("code") if isinstance(error, dict) else None
            assert code != METHOD_NOT_FOUND, (
                "agent advertises authMethods but answered auth/login with -32601 (Method not "
                f"found): {login_entry.text!r}"
            )
            assert not (code == INVALID_PARAMS and method.get("type") == "agent"), (
                f"auth/login for the advertised type 'agent' method {method_id!r} was answered "
                "-32602 (Invalid params), which is for an id that is not an advertised login "
                f"method: {login_entry.text!r}"
            )
            pytest.skip(f"auth/login with methodId={method_id!r} failed: {error or login_entry.text!r}")

        if not advertises_session(init_result):
            return
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        assert isinstance(session_id, str) and session_id


@pytest.mark.requirement("ACP-AUTH-005")
async def test_session_new_not_gated_when_no_auth_methods_advertised(agent_launch, tmp_path):
    """ACP-AUTH-005 (ADVISORY; `schema.mdx:1074` carries no RFC keyword). If `initialize` advertises no
    `authMethods` at all, `session/new` must not fail with `-32000` -- there would be no
    defined remedy. SKIPs when the agent does advertise auth methods (that case is
    ACP-AUTH-003's territory), or does not advertise `capabilities.session`."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        auth_methods = init_result.get("authMethods") or []
        if auth_methods:
            pytest.skip("agent advertises authMethods; AUTH-005 only concerns the empty case")
        if not advertises_session(init_result):
            pytest.skip("capability 'capabilities.session' not advertised by the agent under test")

        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        assert isinstance(session_id, str)


_UNADVERTISED_METHOD_ID = "_tck_unadvertised_method"


async def _login_with_unadvertised_method(agent_launch) -> dict | None:
    """Send `auth/login` with a `methodId` that is not advertised, on a fresh connection that has
    not logged in. SKIPs when no `authMethods` are advertised (or one is the probe id). Returns
    the parsed response (`None` if it was not a JSON object)."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        auth_methods = init_result.get("authMethods") or []
        if not auth_methods:
            pytest.skip("agent advertises no authMethods; auth/login is not advertised")
        advertised = {m.get("methodId") for m in auth_methods if isinstance(m, dict)}
        if _UNADVERTISED_METHOD_ID in advertised:
            pytest.skip(f"agent advertises the probe methodId {_UNADVERTISED_METHOD_ID!r}")
        login_id = await agent.send_request("auth/login", {"methodId": _UNADVERTISED_METHOD_ID})
        entry = await agent.wait_for_response(login_id, timeout=agent_launch.default_timeout)
        return entry.parsed if isinstance(entry.parsed, dict) else None


@pytest.mark.requirement("ACP-AUTH-208")
async def test_login_with_unadvertised_method_id_is_rejected(agent_launch):
    """ACP-AUTH-208 (CAPABILITY, `capability="inferred:authMethods"`). `auth/login` with a
    `methodId` that is not advertised is rejected with an error, not answered with a result
    (`authentication.mdx:195`). The probe breaks the client rule to send only an advertised id on
    purpose: the spec defines the agent's answer. Only error-vs-result is asserted: the sentence
    naming `-32602` carries no RFC keyword, so the code is ACP-AUTH-210's (ADVISORY) concern."""
    msg = await _login_with_unadvertised_method(agent_launch)
    assert msg is not None and isinstance(msg.get("error"), dict), (
        f"auth/login with an unadvertised methodId was not rejected with an error: {msg!r}"
    )


@pytest.mark.requirement("ACP-AUTH-210")
async def test_unadvertised_method_id_rejection_code_is_invalid_params(agent_launch):
    """ACP-AUTH-210 (ADVISORY). The rejection of `auth/login` for an unadvertised `methodId` is
    `-32602` (`authentication.mdx:195`; no RFC keyword, hence ADVISORY). SKIPs when the probe was
    not rejected: that is ACP-AUTH-208's failure, not a second one."""
    msg = await _login_with_unadvertised_method(agent_launch)
    error = msg.get("error") if msg is not None else None
    if not isinstance(error, dict):
        pytest.skip(f"auth/login with an unadvertised methodId was not rejected: {msg!r}")
    assert error.get("code") == INVALID_PARAMS, (
        f"auth/login with an unadvertised methodId was rejected with {error.get('code')!r}, "
        f"expected -32602 (Invalid params): {msg!r}"
    )


async def _fresh_auth_status(agent_launch) -> tuple[dict | None, str]:
    """Send `auth/status` on a fresh connection that never logs in (even with `--auth-method`:
    `_initialized_agent` runs a manual `initialize` on a `handshake=False` connection, so no
    login step). Returns the parsed response and its raw text. `auth/status` is a pure query
    that never changes the agent's authentication."""
    async with _initialized_agent(agent_launch) as (agent, _init_result):
        req_id = await agent.send_request("auth/status", {})
        entry = await agent.wait_for_response(req_id, timeout=agent_launch.default_timeout)
        msg = entry.parsed
        return (msg if isinstance(msg, dict) else None), entry.text


@pytest.mark.requirement("ACP-AUTH-007")
@pytest.mark.capability("capabilities.auth.status")
async def test_auth_status_succeeds_before_login(agent_launch, agent_initialize_result):
    """ACP-AUTH-007 (CAPABILITY, `capability="capabilities.auth.status"`). `auth/status`
    right after `initialize`, with no `auth/login`, returns a result that validates as
    `AuthStatusResponse`. An error is a FAIL, `-32000` (auth-gated) and `-32601` (advertised, yet
    not found) above all. Not run through `skip_if_auth_gated`: the method exists to be
    answerable while unauthenticated."""
    assert agent_initialize_result.result is not None, (
        f"initialize did not succeed: {agent_initialize_result.error_message}"
    )
    skip_if_version_mismatch(agent_initialize_result.result)
    msg, text = await _fresh_auth_status(agent_launch)
    _assert_auth_status_accepted(msg, text, "before logging in")


def _assert_auth_status_accepted(msg: dict | None, text: str, when: str) -> None:
    """ACP-AUTH-007's judgement of one `auth/status` answer sent `when`: a schema-valid result,
    never an error; `-32000` and `-32601` (advertised, yet not found) above all."""
    error = msg.get("error") if msg is not None else None
    if isinstance(error, dict):
        code = error.get("code")
        if code == AUTHENTICATION_REQUIRED:
            raise AssertionError(
                f"auth/status was rejected with -32000 (authentication required) {when}; "
                f"it is how a client learns whether authentication is needed: {text!r}"
            )
        if code == METHOD_NOT_FOUND:
            raise AssertionError(f"auth/status was advertised but answered -32601 {when}: {text!r}")
        raise AssertionError(f"auth/status returned an error instead of a result {when}: {text!r}")
    assert msg is not None and "result" in msg, f"auth/status returned no result {when}: {text!r}"
    issues = validate_agent_response("auth/status", msg)
    assert not issues, f"auth/status result {when} failed AuthStatusResponse validation: {issues!r}"


@pytest.mark.requirement("ACP-AUTH-007")
@pytest.mark.capability("capabilities.auth.status")
async def test_auth_status_succeeds_after_login_and_session_new(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-AUTH-007. `auth/status` is accepted at any time after `initialize`
    (`authentication.mdx:389`), so it is asked again once `auth/login` has run (when
    `--auth-method` is given and the agent advertises `authMethods`) and once a session exists
    (when `capabilities.session` is advertised). Each answer must be a schema-valid result, never
    an error. A session this connection cannot create SKIPs with `AUTH-GATED:` (`new_session`)
    as for any CAPABILITY row; with neither a login nor a session to follow, the first test has
    already covered everything and this one SKIPs."""
    init_result = agent_initialize_result.result
    assert init_result is not None, f"initialize did not succeed: {agent_initialize_result.error_message}"
    skip_if_version_mismatch(init_result)
    login = current_auth_method_id() is not None and bool(current_initialize_auth_methods())
    session = advertises_session(init_result)
    if not (login or session):
        pytest.skip("no --auth-method login and no capabilities.session: nothing beyond the first probe")
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:  # logs in right after `initialize`
        if login:
            reply = await request_reply(agent, "auth/status", {}, timeout=timeout)
            _assert_auth_status_accepted(reply.entry.parsed, reply.entry.text, "after auth/login")
        if session:
            await new_session(agent, tmp_path, timeout=timeout)
            reply = await request_reply(agent, "auth/status", {}, timeout=timeout)
            _assert_auth_status_accepted(reply.entry.parsed, reply.entry.text, "after session/new")




@pytest.mark.requirement("ACP-AUTH-008")
@pytest.mark.capability("capabilities.auth.status")
async def test_auth_status_state_is_defined_or_underscore_prefixed(
    agent_launch, agent_initialize_result
):
    """ACP-AUTH-008 (CAPABILITY, `capability="capabilities.auth.status"`). The `state`
    of an unauthenticated `auth/status` result is a defined `AuthState` value or `_`-prefixed
    (other strings are reserved for future ACP variants). SKIPs when the call yields no string
    `state`: that is ACP-AUTH-007's failure, not a second one."""
    assert agent_initialize_result.result is not None, (
        f"initialize did not succeed: {agent_initialize_result.error_message}"
    )
    skip_if_version_mismatch(agent_initialize_result.result)
    msg, text = await _fresh_auth_status(agent_launch)
    result = msg.get("result") if msg is not None else None
    state = result.get("state") if isinstance(result, dict) else None
    if not isinstance(state, str):
        pytest.skip(f"auth/status returned no string state to judge: {text!r}")
    assert is_valid_open_enum_value(state, AUTH_STATES), (
        f"auth/status state {state!r} is neither a defined value ({sorted(AUTH_STATES)}) nor "
        f"`_`-prefixed; other strings are reserved for future ACP variants: {text!r}"
    )


async def _logout_session_setup(agent, agent_launch, init_result) -> bool:
    """The shared start of the logout tests, on a fresh initialized connection: SKIPs when no
    `authMethods` are advertised or `--allow-logout` was not given. With `--tck-auth-method`,
    logs in first (gated by the same `validate_login_method_id` check as ACP-AUTH-003, so an
    unadvertised/terminal id SKIPs rather than sending a spec-forbidden `auth/login`); a login
    that fails SKIPs, since an earlier logout in this run may have revoked it. Returns whether
    the TCK logged in."""
    auth_methods = init_result.get("authMethods") or []
    if not auth_methods:
        pytest.skip("agent advertises no authMethods; nothing to log out of")
    if not current_allow_logout():
        pytest.skip(
            "auth/logout not exercised: pass --allow-logout (it may revoke the operator's "
            "credentials)"
        )
    method_id = current_auth_method_id()
    if method_id is None:
        return False
    validate_login_method_id(auth_methods, method_id)
    login_id = await agent.send_request("auth/login", {"methodId": method_id})
    with skip_if_login_times_out("auth/login", method_id, agent_launch.default_timeout):
        login_entry = await agent.wait_for_response(login_id, timeout=agent_launch.default_timeout)
    login_msg = login_entry.parsed
    if not (isinstance(login_msg, dict) and isinstance(login_msg.get("result"), dict)):
        detail = (login_msg.get("error") if isinstance(login_msg, dict) else None) or login_entry.text
        pytest.skip(
            f"auth/login with methodId={method_id!r} failed (an earlier auth/logout in this run "
            f"may have revoked it): {detail!r}"
        )
    return True


async def _logout(agent, agent_launch):
    """Sends `auth/logout {}` and returns `(parsed message, raw text)`."""
    logout_id = await agent.send_request("auth/logout", {})
    entry = await agent.wait_for_response(logout_id, timeout=agent_launch.default_timeout)
    return entry.parsed, entry.text


@pytest.mark.requirement("ACP-AUTH-004")
@pytest.mark.revokes("auth", reason="auth/logout may drop credentials other tests rely on")
async def test_logout_succeeds(agent_launch):
    """ACP-AUTH-004 (CAPABILITY, `capability="inferred:authMethods"`, since v2 has no
    `agentCapabilities.auth.logout` marker). SKIPs when the agent advertises no `authMethods`,
    or unless `--allow-logout`/`--tck-allow-logout` was given, since a real `auth/logout` may
    revoke the operator's own credentials.

    With `--tck-auth-method` the TCK logs in first, so there is authenticated state to end and
    any error FAILs. Without it the agent may have none, and logging out then is only a SHOULD
    to succeed (authentication.mdx:276): the logout MUST exists (`docs/protocol/v2/draft/authentication.mdx:53-54`), so only `-32601`
    FAILs and any other error SKIPs. Only `auth/logout`'s own success (an object result) is
    checked -- nothing about session state after logout."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        logged_in = await _logout_session_setup(agent, agent_launch, init_result)
        logout_msg, text = await _logout(agent, agent_launch)
        error = logout_msg.get("error") if isinstance(logout_msg, dict) else None
        if not logged_in and isinstance(error, dict) and error.get("code") != METHOD_NOT_FOUND:
            pytest.skip(
                "auth/logout was rejected with no TCK login before it, so the agent may have had "
                "no authenticated state to end; succeeding then is only a SHOULD "
                f"(authentication.mdx:276): {text!r}"
            )
        assert isinstance(logout_msg, dict) and isinstance(logout_msg.get("result"), dict), (
            f"auth/logout did not succeed with an object result: {text!r}"
        )


@pytest.mark.requirement("ACP-AUTH-211")
@pytest.mark.revokes("auth", reason="auth/logout may drop credentials other tests rely on")
async def test_second_logout_returns_the_empty_result(agent_launch):
    """ACP-AUTH-211 (ADVISORY). A second `auth/logout` right after a successful one, on the same
    connection, returns the same empty result: logging out is idempotent, and with no
    authenticated state left to end the agent SHOULD still answer it (authentication.mdx:276).
    SKIPs as ACP-AUTH-004 does, and when the login fails (an earlier logout in this run may have
    revoked it) or the first logout did not return an object result (ACP-AUTH-004's concern).
    The result is judged as a `LogoutAuthResponse`, not byte-for-byte against the first."""
    async with _initialized_agent(agent_launch) as (agent, init_result):
        await _logout_session_setup(agent, agent_launch, init_result)
        first, first_text = await _logout(agent, agent_launch)
        if not (isinstance(first, dict) and isinstance(first.get("result"), dict)):
            pytest.skip(f"the first auth/logout did not succeed (ACP-AUTH-004's concern): {first_text!r}")
        second, second_text = await _logout(agent, agent_launch)
        assert isinstance(second, dict) and isinstance(second.get("result"), dict), (
            f"a second auth/logout right after a successful one did not return the empty result: "
            f"{second_text!r}"
        )
        issues = validate_def_value("LogoutAuthResponse", second["result"])
        assert not issues, f"the second auth/logout result failed LogoutAuthResponse validation: {issues!r}"


def _unusable_login_reason(auth_methods: list | None, method_id: str | None) -> str | None:
    """Why `auth/login` must not be sent with `--auth-method` (`method_id`) given the advertised
    `authMethods`, or `None` if it may. The non-skipping twin of `validate_login_method_id`, whose
    `AUTH-GATED:` SKIP the ADVISORY rows must not use: the id must be advertised and must not be a
    `terminal` entry (client MUST NOTs, `authentication.mdx:180,221-222`)."""
    if method_id is None:
        return "no --auth-method given"
    match = next(
        (m for m in auth_methods or [] if isinstance(m, dict) and m.get("methodId") == method_id), None
    )
    if match is None:
        return f"not calling auth/login: methodId={method_id!r} is not among the advertised authMethods"
    if match.get("type") == "terminal":
        return f"not calling auth/login: methodId={method_id!r} is a terminal auth method"
    return None


async def _try_login(agent: AgentProcess, method_id: str, timeout: float) -> str | None:
    """Send `auth/login`; `None` when it answered with a result, else why it did not. Never
    carries the `AUTH-GATED:` marker, which the callers' ADVISORY rows must not use."""
    req_id = await agent.send_request("auth/login", {"methodId": method_id})
    try:
        entry = await agent.wait_for_response(req_id, timeout=timeout)
    except AgentTimeout:
        return f"auth/login with methodId={method_id!r} did not answer within {timeout}s"
    if Reply(entry).result is None:
        return f"auth/login with methodId={method_id!r} failed: {entry.text!r}"
    return None


async def _status_result(agent: AgentProcess, timeout: float) -> dict | None:
    """The `result` of an `auth/status` call, `None` when it did not return one."""
    return (await request_reply(agent, "auth/status", {}, timeout=timeout)).result


def _advertises_auth_status(init_result: dict) -> bool:
    capabilities = init_result.get("capabilities")
    auth = capabilities.get("auth") if isinstance(capabilities, dict) else None
    return isinstance(auth, dict) and auth.get("status") is not None


def _snapshot(result: dict) -> tuple:
    return AuthStatusUpdate(-1, result).snapshot


@pytest.mark.requirement("ACP-AUTH-009")
@pytest.mark.capability("capabilities.auth.status")
async def test_login_that_changes_status_sends_update(agent_launch):
    """ACP-AUTH-009 (ADVISORY, `authentication.mdx:307-311,494`). On a fresh connection that
    reports `unauthenticated`, a successful `auth/login` (`--auth-method`) that changes the
    `auth/status` snapshot is followed, before or after the login response, by an
    `auth/status_update` carrying the new snapshot, within a quiet period. SKIPs, never with
    `AUTH-GATED:`, when any precondition fails: no usable `--auth-method`, no `unauthenticated`
    start (stored credentials persist), a refused or unanswered `auth/login`, or an unchanged
    snapshot."""
    timeout = agent_launch.default_timeout
    async with _initialized_agent(agent_launch) as (agent, init_result):
        method_id = current_auth_method_id()
        why = _unusable_login_reason(init_result.get("authMethods"), method_id)
        if why is not None:
            pytest.skip(why)
        before = await _status_result(agent, timeout)
        if before is None or before.get("state") != "unauthenticated":
            pytest.skip(f"the fresh connection does not report `unauthenticated`: {before!r}")
        start = len(agent.transcript)
        failure = await _try_login(agent, method_id, timeout)
        if failure is not None:
            pytest.skip(failure)
        after = await _status_result(agent, timeout)
        if after is None:
            pytest.skip("auth/status after auth/login returned no result (ACP-AUTH-007's concern)")
        new_snapshot = _snapshot(after)
        if new_snapshot == _snapshot(before):
            pytest.skip(f"auth/login did not change the auth/status snapshot: {after!r}")
        await drain_quiet(agent, quiet_period(timeout), answer_requests=True)
        updates = auth_status_updates(agent.transcript, start=start)
        assert any(update.snapshot == new_snapshot for update in updates), (
            f"auth/login changed the auth/status snapshot from {before!r} to {after!r}, but no "
            f"auth/status_update carrying the new snapshot arrived within the quiet period; "
            f"updates seen: {[update.params for update in updates]!r}"
        )


@pytest.mark.requirement("ACP-AUTH-010")
@pytest.mark.capability("capabilities.auth.status")
async def test_consecutive_status_updates_differ(agent_launch):
    """ACP-AUTH-010 (ADVISORY, `authentication.mdx:386,492,494`). Over one fresh connection that
    queries `auth/status`, logs in when `--auth-method` is usable (a refused or unanswered login
    is not judged) and then waits a quiet period, no two consecutive `auth/status_update`
    notifications carry equal snapshots. SKIPs with fewer than two updates. An `auth/status`
    response is not an update."""
    timeout = agent_launch.default_timeout
    async with _initialized_agent(agent_launch) as (agent, init_result):
        method_id = current_auth_method_id()
        await _status_result(agent, timeout)
        if _unusable_login_reason(init_result.get("authMethods"), method_id) is None:
            await _try_login(agent, method_id, timeout)
        await drain_quiet(agent, quiet_period(timeout), answer_requests=True)
        updates = auth_status_updates(agent.transcript)
    if len(updates) < 2:
        pytest.skip(f"fewer than two auth/status_update notifications to compare: {len(updates)}")
    repeated = [(a.params, b.params) for a, b in zip(updates, updates[1:]) if a.snapshot == b.snapshot]
    assert not repeated, (
        "two consecutive auth/status_update notifications carried the same snapshot, although "
        f"agents SHOULD only send one when the status differs from the last sent: {repeated!r}"
    )


@pytest.mark.requirement("ACP-AUTH-011")
@pytest.mark.capability("capabilities.auth.status")
async def test_not_required_status_does_not_gate_session_new(agent_launch, tmp_path):
    """ACP-AUTH-011 (ADVISORY, `authentication.mdx:403,406`). A fresh unauthenticated connection
    that reports `not_required` can create a session: `session/new` is not rejected with `-32000`.
    Any other `session/new` failure is ACP-SESSION-001's concern. SKIPs, without `AUTH-GATED:`,
    unless the state is `not_required` and `capabilities.session` is advertised; `authenticated`
    does not guarantee valid credentials, so it is not judged."""
    timeout = agent_launch.default_timeout
    async with _initialized_agent(agent_launch) as (agent, init_result):
        status = await _status_result(agent, timeout)
        if status is None or status.get("state") != "not_required":
            pytest.skip(f"auth/status does not report `not_required`: {status!r}")
        if not advertises_session(init_result):
            pytest.skip("capability 'capabilities.session' not advertised by the agent under test")
        reply = await request_reply(agent, "session/new", {"cwd": str(tmp_path)}, timeout=timeout)
        assert reply.error_code != AUTHENTICATION_REQUIRED, (
            "auth/status reported `not_required` but session/new failed with -32000 "
            f"(authentication required): {reply.entry.text!r}"
        )


@pytest.mark.requirement("ACP-AUTH-012")
@pytest.mark.capability("capabilities.auth.status")
async def test_authenticated_status_lists_an_active_account(agent_launch):
    """ACP-AUTH-012 (ADVISORY, `authentication.mdx:401,408,471`). A fresh connection that reports
    `authenticated` (credentials are configured) lists at least one account and marks at least one
    `active: true`. SKIPs, without `AUTH-GATED:`, unless the state is `authenticated`, which a
    freshly started agent reports only when it holds stored credentials."""
    msg, text = await _fresh_auth_status(agent_launch)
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


@pytest.mark.requirement("ACP-AUTH-212")
async def test_repeated_login_succeeds_and_leaves_status_unchanged(agent_launch):
    """ACP-AUTH-212 (ADVISORY, v2-only, `overview.mdx:273,283`). Sent again with the same
    `methodId` right after a successful one, `auth/login` answers with a result as well, and
    `auth/status` (when `capabilities.auth.status` is advertised) reports the same snapshot before
    and after the repeat. SKIPs, never with `AUTH-GATED:`, without a usable `--auth-method`, when
    the first login fails, and when the repeat never answers or is answered `-32000` (a failed or
    abandoned login, `authentication.mdx:195`: the agent may run a second login flow the TCK cannot
    complete); any other error is the failure."""
    timeout = agent_launch.default_timeout
    async with _initialized_agent(agent_launch) as (agent, init_result):
        method_id = current_auth_method_id()
        why = _unusable_login_reason(init_result.get("authMethods"), method_id)
        if why is not None:
            pytest.skip(why)
        failure = await _try_login(agent, method_id, timeout)
        if failure is not None:
            pytest.skip(failure)
        before = await _status_result(agent, timeout) if _advertises_auth_status(init_result) else None
        req_id = await agent.send_request("auth/login", {"methodId": method_id})
        try:
            entry = await agent.wait_for_response(req_id, timeout=timeout)
        except AgentTimeout:
            pytest.skip(f"the repeated auth/login did not answer within {timeout}s")
        repeat = Reply(entry)
        if repeat.error_code == AUTHENTICATION_REQUIRED:
            # Stays a private SKIP: a failed login inside an authentication row never carries `AUTH-GATED:`.
            pytest.skip(f"the repeated auth/login was answered -32000 (failed or abandoned): {entry.text!r}")
        assert repeat.result is not None, (
            f"a second auth/login with the same methodId right after a successful one did not "
            f"return a result (auth/login is idempotent): {entry.text!r}"
        )
        if before is None:
            return
        after = await _status_result(agent, timeout)
        if after is None:
            pytest.skip("auth/status after the repeated auth/login returned no result (ACP-AUTH-007's concern)")
        assert _snapshot(after) == _snapshot(before), (
            "the repeated auth/login changed the auth/status snapshot (it leads to the same "
            f"authenticated state): before {before!r}, after {after!r}"
        )
