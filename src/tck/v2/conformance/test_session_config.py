"""Session `configOptions` (ACP-CONFIG-001/002/201/203, ACP-CONFIG-206..216).

`configOptions` has no `capabilities` marker of its own -- support is *inferred* from whether
`session/new`'s response carries a non-empty `configOptions` list at all. `Requirement.capability`
is therefore the documentation-only `"inferred:configOptions"` string (mirrors v1's
`ACP-MODES-001`/`ACP-CONFIG-001/002` pattern exactly -- see `tck.v1.requirements`/
`tck.v2.requirements` module docstrings); it is *not* looked up by `@pytest.mark.capability(...)`.
Each test instead performs its own `session/new` and manually `pytest.skip`s with the reason
"session/new returned no configOptions" when the field is absent/empty.

Must NOT assert that a `configId`'s value scheme means anything beyond schema validity, or that
`session/set_config_option`'s *new* value is reflected anywhere besides its own response/an
observed `config_option_update` (the spec lets the response report a different `currentValue`
than the one requested, `session-config-options.mdx:254`).

`ACP-CONFIG-001`/`210` also judge the `configOptions` of a `session/options` result when
`capabilities.session.options` is advertised (`_config_option_lists`).

Only the `configOptions` items are schema-validated (against `SessionConfigOption`), and only by
the shape rows (`ACP-CONFIG-201`/`203`): an unrelated violation elsewhere in `session/new`'s result
is the whole-result rows' to report (`ACP-SESSION-001`), not a reason for every config row to
FAIL instead of SKIP.

`ACP-CONFIG-207..209` deliberately send requests a client must not (an unadvertised `configId`,
an undeclared value, a mismatched or unsupported value `type`, a `boolean` option set with a string): the same spec sentence fixes the
agent's answer (`-32602`, state unchanged), so the probes use `_tck_`-prefixed ids/values that no
real option can collide with.

None of these tests carries a `@pytest.mark.capability(...)` marker (there is nothing for the
autouse `_tck_capability_gate` to look up -- `capability="inferred:configOptions"` is
documentation-only), so each connects via `_helpers.v2_only_agent` -- the shared "manual
initialize + skip on VERSION-MISMATCH + login_if_needed" pattern -- instead of
`connected_agent(agent_launch)` directly, so a v1-only agent forced under
`--protocol-version 2` SKIPs with the `VERSION-MISMATCH:` marker instead of just "session/new
returned no configOptions" (`tests/v2/cli/connection_setup/test_initialize.py`'s
`test_v1_conforming_agent_under_protocol_version_2_is_blocked_by_version_mismatch` invariant).
"""

from __future__ import annotations

from typing import Any

import pytest

from tck.common.plugin import capability_is_supported
from tck.v2.protocol import AUTHENTICATION_REQUIRED, INVALID_PARAMS
from tck.v2.validation import validate_agent_message, validate_agent_response, validate_def_value

from ._helpers import (
    config_state,
    config_updates,
    drain_quiet,
    flatten_select_values,
    iter_messages,
    new_session_result,
    obtain_resumable_session,
    quiet_period,
    request_during_turn,
    set_config_option,
    skip_if_auth_required,
    v2_only_agent,
)

# Probe values for ACP-CONFIG-207..209; `_`-prefixed so no real option or value can collide.
_UNKNOWN_CONFIG_ID = "_tck_unknown_config"
_UNKNOWN_VALUE = "_tck_unknown_value"
_UNSUPPORTED_VALUE_TYPE = "_tck_unsupported"

_MID_TURN_PROMPT = "Count from 1 to 50, one number per line, with no other text."
"""The turn `ACP-CONFIG-216` changes an option during: long enough that a real agent is still working
when the request goes out, short enough to end by itself (the TCK never cancels it). An agent whose
turn ends first SKIPs the row."""


async def _new_session_full_result(agent, cwd, *, timeout):
    """`session/new`'s whole result dict (not just `sessionId`) so callers can inspect
    `configOptions`. Not schema-validated: only the shape rows judge the `configOptions` items,
    and `ACP-SESSION-001` judges the rest of the result."""
    return await new_session_result(agent, cwd, timeout=timeout)


def _assert_config_options_shape_valid(config_options: list[Any]) -> None:
    """ACP-CONFIG-201's shape checks, factored out so ACP-CONFIG-203 (the `session/resume`
    carrier) can reuse them verbatim. An empty `configOptions` list is valid (it means none);
    the non-empty rule is per `select` option (and per group) below. Only the `configOptions`
    items are schema-validated, never the message that carries them."""
    assert isinstance(config_options, list), f"configOptions must be an array, got {config_options!r}"
    for option in config_options:
        assert isinstance(option, dict) and "configId" in option and "name" in option, (
            f"each configOptions entry needs at least configId/name: {option!r}"
        )
        issues = validate_def_value("SessionConfigOption", option)
        assert not issues, (
            f"config option {option['configId']!r} failed schema validation: {issues!r}"
        )
        option_type = option.get("type")
        if option_type == "boolean":
            assert isinstance(option.get("currentValue"), bool), (
                f"config option {option['configId']!r} is type=boolean but currentValue is "
                f"{option.get('currentValue')!r}"
            )
        elif option_type == "select":
            assert "currentValue" in option, (
                f"select config option {option['configId']!r} has no currentValue"
            )
            opts = option.get("options")
            assert isinstance(opts, list) and opts, (
                f"select config option {option['configId']!r} options must be a non-empty "
                f"array: {opts!r}"
            )
            is_flat = all(isinstance(o, dict) and "value" in o for o in opts)
            is_grouped = all(isinstance(o, dict) and "groupId" in o for o in opts)
            assert is_flat or is_grouped, (
                f"select config option {option['configId']!r} mixes flat and grouped option "
                f"shapes, never allowed: {opts!r}"
            )
            if is_grouped:
                empty = [g.get("groupId") for g in opts if not g.get("options")]
                assert not empty, (
                    f"select config option {option['configId']!r} has empty group(s) {empty!r}: "
                    "every group must contain at least one value"
                )
        # any other `type` is a custom/`_`-prefixed variant -- nothing further to check here.


@pytest.mark.requirement("ACP-CONFIG-201")
async def test_config_options_shape_is_valid(agent_launch, tmp_path):
    """ACP-CONFIG-201."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        result = await _new_session_full_result(agent, tmp_path, timeout=agent_launch.default_timeout)
        config_options = result.get("configOptions")
        if not config_options:
            pytest.skip("session/new returned no configOptions")
        _assert_config_options_shape_valid(config_options)


def _pick_settable_option(config_options: list[Any]) -> tuple[dict[str, Any], str, Any]:
    """Pick the first configOptions entry this suite knows how to `session/set_config_option`,
    returning `(option, set_type, new_value)`. Skips if `config_options[0]` is a custom type this
    suite has no wire encoding for. Plain function, not `async def`: it never awaits anything."""
    target = config_options[0]
    if target.get("type") == "boolean":
        return target, "boolean", not target.get("currentValue")
    if target.get("type") == "select":
        legal_values = flatten_select_values(target.get("options"))
        remaining = [value for value in legal_values if value != target.get("currentValue")]
        if not remaining:
            pytest.skip(f"config option {target['configId']!r} has no alternative value to switch to")
        return target, "id", remaining[0]
    pytest.skip(f"config option {target['configId']!r} has an unrecognized/custom type {target.get('type')!r}")
    raise AssertionError("unreachable")  # pytest.skip always raises


@pytest.mark.requirement("ACP-CONFIG-002")
async def test_set_config_option_returns_the_complete_list(agent_launch, tmp_path, record_property):
    """ACP-CONFIG-002. SKIPs rather than ever speculatively calling `session/set_config_option`
    when `session/new` advertised no `configOptions` at all -- there would be nothing legitimate
    to set.

    Asserts only array + schema validity + the changed `configId` being present. Recorded, never
    asserted: whether every originally-advertised id is still there (a change may remove
    dependent options) and whether the changed entry echoes the sent value (an agent may
    reflect a dependent adjustment instead)."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        result = await _new_session_full_result(agent, tmp_path, timeout=agent_launch.default_timeout)
        config_options = result.get("configOptions")
        if not config_options:
            pytest.skip("session/new returned no configOptions")
        session_id = result["sessionId"]
        original_ids = {
            option["configId"]
            for option in config_options
            if isinstance(option, dict) and "configId" in option
        }
        target, set_type, new_value = _pick_settable_option(config_options)

        entry = await set_config_option(
            agent,
            session_id,
            target["configId"],
            type=set_type,
            value=new_value,
            timeout=agent_launch.default_timeout,
        )
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"session/set_config_option did not succeed: {entry.text!r}"
        )
        returned = msg["result"].get("configOptions")
        assert isinstance(returned, list), (
            f"session/set_config_option result.configOptions must be an array, got {returned!r}"
        )
        issues = validate_agent_response("session/set_config_option", msg)
        assert not issues, f"session/set_config_option result failed schema validation: {issues!r}"
        returned_ids = {option.get("configId") for option in returned if isinstance(option, dict)}
        record_property("acp_tck_config_set_keeps_all_ids", original_ids <= returned_ids)
        changed = next(
            (o for o in returned if isinstance(o, dict) and o.get("configId") == target["configId"]),
            None,
        )
        assert changed is not None, (
            f"session/set_config_option's returned list is missing the changed option "
            f"{target['configId']!r} entirely: {returned!r}"
        )
        record_property(
            "acp_tck_config_option_echoes_sent_value", changed.get("currentValue") == new_value
        )


@pytest.mark.requirement("ACP-CONFIG-203")
async def test_resume_config_options_shape_is_valid_when_present(agent_launch, tmp_path):
    """ACP-CONFIG-203. A new carrier in v2 -- v1's `session/load` had no analogous field.

    The first connection only establishes that `configOptions` are offered at all (and keeps the
    `VERSION-MISMATCH:` skip). The resume itself goes through `obtain_resumable_session`, whose
    successful probe response is the one validated -- so a resume error SKIPs exactly as it
    does for `ACP-RESUME-001`. Shape only: a resume that omits `configOptions` SKIPs here and is
    `ACP-RESUME-210`'s to FAIL."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        result = await _new_session_full_result(agent, tmp_path, timeout=agent_launch.default_timeout)
        if not result.get("configOptions"):
            pytest.skip("session/new returned no configOptions")
    async with obtain_resumable_session(
        agent_launch, tmp_path, timeout=agent_launch.default_timeout
    ) as (_agent, _session_id, response_entry, _resume_cwd):
        msg = response_entry.parsed
        config_options = msg["result"].get("configOptions")
        if config_options is None:
            pytest.skip("session/resume result carried no configOptions to validate")
        _assert_config_options_shape_valid(config_options)


@pytest.mark.requirement("ACP-CONFIG-001")
async def test_select_config_option_current_value_is_declared(agent_launch, tmp_path):
    """ACP-CONFIG-001. Judges `session/new`'s `configOptions` and a `session/options` result's."""
    async with v2_only_agent(agent_launch, require_session=True, yield_result=True) as (agent, init_result):
        lists = await _config_option_lists(
            agent, tmp_path, init_result, timeout=agent_launch.default_timeout
        )
        for source, option in _select_options(lists):
            legal_values = flatten_select_values(option.get("options"))
            assert option.get("currentValue") in legal_values, (
                f"{source}: config option {option.get('configId')!r} currentValue "
                f"{option.get('currentValue')!r} is not among its declared options {legal_values!r}"
            )


@pytest.mark.requirement("ACP-CONFIG-206")
async def test_config_option_update_is_complete_if_observed(agent_launch, tmp_path, record_property):
    """ACP-CONFIG-206. Conditional and vacuous (recorded, never FAILed) when no
    `config_option_update` is ever observed during the run. Whether the update still carries
    every originally-advertised id is recorded, not asserted: the current state may drop
    options."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        result = await _new_session_full_result(agent, tmp_path, timeout=agent_launch.default_timeout)
        config_options = result.get("configOptions")
        if not config_options:
            pytest.skip("session/new returned no configOptions")
        session_id = result["sessionId"]
        original_ids = {
            option["configId"]
            for option in config_options
            if isinstance(option, dict) and "configId" in option
        }
        target, set_type, new_value = _pick_settable_option(config_options)

        entry = await set_config_option(
            agent,
            session_id,
            target["configId"],
            type=set_type,
            value=new_value,
            timeout=agent_launch.default_timeout,
        )
        msg = entry.parsed
        assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
            f"session/set_config_option did not succeed: {entry.text!r}"
        )

        # `wait_for_response` (inside `set_config_option`) may already have buffered a
        # same-timing `config_option_update` into `agent.pending()`; a short quiet drain then
        # catches one sent just after the response too.
        observed = agent.pending() + await drain_quiet(agent, quiet_period(agent_launch.default_timeout))
        update_msgs = [
            msg
            for entry in observed
            for msg in iter_messages(entry)
            if msg.get("method") == "session/update"
            and ((msg.get("params") or {}).get("update") or {}).get("sessionUpdate")
            == "config_option_update"
        ]
        record_property("acp_tck_config_option_update_observed", bool(update_msgs))
        if not update_msgs:
            return  # vacuous -- conforming, nothing further to check
        keeps_all_ids = True
        for update_msg in update_msgs:
            returned = update_msg["params"]["update"].get("configOptions")
            assert isinstance(returned, list), (
                f"config_option_update.configOptions must be an array, got {returned!r}"
            )
            issues = validate_agent_message(update_msg)
            assert not issues, f"config_option_update failed schema validation: {issues!r}"
            returned_ids = {o.get("configId") for o in returned if isinstance(o, dict)}
            keeps_all_ids = keeps_all_ids and original_ids <= returned_ids
        record_property("acp_tck_config_option_update_keeps_all_ids", keeps_all_ids)


async def _advertised_config(agent, cwd, *, timeout) -> tuple[str, list[Any]]:
    """`session/new`, returning `(sessionId, configOptions)`; SKIPs when no options are advertised."""
    result = await _new_session_full_result(agent, cwd, timeout=timeout)
    config_options = result.get("configOptions")
    if not isinstance(config_options, list) or not config_options:
        pytest.skip("session/new returned no configOptions")
    return result["sessionId"], config_options


async def _config_option_lists(
    agent, cwd, init_result, *, timeout
) -> list[tuple[str, list[Any]]]:
    """`(source, configOptions)` for every non-empty list the passive rows judge: `session/new`'s
    and, when `session.options` is advertised, a `session/options` result's (same type and rules
    as on `NewSessionResponse`, `session-config-options.mdx:553`). A `session/options` that does not
    answer with a result contributes nothing: ACP-OPTIONS-001 judges that. SKIPs when both are
    empty."""
    result = await _new_session_full_result(agent, cwd, timeout=timeout)
    lists = [("session/new", result.get("configOptions"))]
    if capability_is_supported(init_result, "capabilities.session.options"):
        req_id = await agent.send_request("session/options", {"cwd": str(cwd)})
        entry = await agent.wait_for_response(req_id, timeout=timeout)
        options_result = entry.parsed.get("result") if isinstance(entry.parsed, dict) else None
        if isinstance(options_result, dict):
            lists.append(("session/options", options_result.get("configOptions")))
    observed = [(source, options) for source, options in lists if isinstance(options, list) and options]
    if not observed:
        pytest.skip("neither session/new nor session/options returned configOptions")
    return observed


def _select_options(lists: list[tuple[str, list[Any]]]) -> list[tuple[str, dict[str, Any]]]:
    selects = [
        (source, option)
        for source, options in lists
        for option in options
        if isinstance(option, dict) and option.get("type") == "select"
    ]
    if not selects:
        pytest.skip("no select-type configOptions to check")
    return selects


def _settable_options(config_options: list[Any]) -> list[dict[str, Any]]:
    """Options of a type this suite knows how to set (`select`/`boolean`), in advertised order."""
    return [
        option
        for option in config_options
        if isinstance(option, dict)
        and isinstance(option.get("configId"), str)
        and option.get("type") in ("select", "boolean")
    ]


def _no_op_value(option: dict[str, Any]) -> tuple[str, Any]:
    """`(type, value)` that sets `option` to the value it already has."""
    if option["type"] == "boolean":
        return "boolean", option.get("currentValue")
    return "id", option.get("currentValue")


def _error_code(entry) -> Any:
    msg = entry.parsed
    error = msg.get("error") if isinstance(msg, dict) else None
    return error.get("code") if isinstance(error, dict) else None


def _is_error(entry) -> bool:
    msg = entry.parsed
    return isinstance(msg, dict) and isinstance(msg.get("error"), dict)


@pytest.mark.requirement("ACP-CONFIG-207")
async def test_unknown_config_id_is_rejected_with_invalid_params(agent_launch, tmp_path):
    """ACP-CONFIG-207. Sends a `configId` the session never advertised on purpose
    (`_tck_unknown_config`): the spec defines the agent's answer, `-32602`."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        session_id, _options = await _advertised_config(
            agent, tmp_path, timeout=agent_launch.default_timeout
        )
        entry = await set_config_option(
            agent,
            session_id,
            _UNKNOWN_CONFIG_ID,
            type="id",
            value=_UNKNOWN_VALUE,
            timeout=agent_launch.default_timeout,
        )
        assert _error_code(entry) == INVALID_PARAMS, (
            f"session/set_config_option with an unadvertised configId must be rejected with "
            f"-32602, got: {entry.text!r}"
        )


def _invalid_value_probes(config_options: list[Any]) -> list[tuple[str, dict[str, Any], str, Any]]:
    """`(label, option, type, value)` per invalid-value probe the session's option types allow:
    undeclared select value, `boolean` for a select, `id` for a boolean, a string for a `boolean`
    value (`type` and `value` disagree), unsupported value type."""
    probes: list[tuple[str, dict[str, Any], str, Any]] = []
    settable = _settable_options(config_options)
    select = next((o for o in settable if o["type"] == "select"), None)
    boolean = next((o for o in settable if o["type"] == "boolean"), None)
    if select is not None:
        probes.append(("undeclared select value", select, "id", _UNKNOWN_VALUE))
        probes.append(("boolean value for a select", select, "boolean", True))
    if boolean is not None:
        probes.append(("id value for a boolean", boolean, "id", _UNKNOWN_VALUE))
        probes.append(("string value for a boolean-typed value", boolean, "boolean", "true"))
    if settable:
        probes.append(("unsupported value type", settable[0], _UNSUPPORTED_VALUE_TYPE, 1))
    return probes


@pytest.mark.requirement("ACP-CONFIG-208")
async def test_invalid_config_value_is_rejected_with_invalid_params(agent_launch, tmp_path):
    """ACP-CONFIG-208. Sends values a client must not on purpose (an undeclared select value, a
    mismatched or unsupported value `type`, the string `"true"` as a `boolean` value): the spec
    defines the agent's answer, `-32602`.
    Probes needing an option type the session lacks are skipped. Failures are reported together."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        session_id, config_options = await _advertised_config(
            agent, tmp_path, timeout=agent_launch.default_timeout
        )
        probes = _invalid_value_probes(config_options)
        if not probes:
            pytest.skip("no select/boolean configOption to send an invalid value to")
        failures = []
        for label, option, value_type, value in probes:
            entry = await set_config_option(
                agent,
                session_id,
                option["configId"],
                type=value_type,
                value=value,
                timeout=agent_launch.default_timeout,
            )
            if _error_code(entry) != INVALID_PARAMS:
                failures.append(f"{label} ({option['configId']!r}): {entry.text!r}")
        assert not failures, "invalid set_config_option values must be rejected with -32602: " + "; ".join(
            failures
        )


@pytest.mark.requirement("ACP-CONFIG-209")
async def test_rejected_config_set_leaves_configuration_unchanged(agent_launch, tmp_path):
    """ACP-CONFIG-209. Sends the probes of `ACP-CONFIG-207`/`208` (an unadvertised `configId`,
    and when a second settable option exists an invalid value for the first), each followed by a
    valid no-op set of a *different* option whose returned list is compared with the previous
    one. Setting the probed option itself would overwrite any damage the probe did, so a session
    whose only option is the follow-up's has nothing to observe through and SKIPs. Only rejected
    probes are judged: after an accepted one (`207`/`208`'s FAIL) the baseline is re-taken. SKIPs
    if a `config_option_update` arrived before a follow-up: the agent may change its own
    configuration (`session-config-options.mdx:477-481`)."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        session_id, config_options = await _advertised_config(
            agent, tmp_path, timeout=agent_launch.default_timeout
        )
        settable = _settable_options(config_options)
        if not settable:
            pytest.skip("no select/boolean configOption to set")
        follow_up = settable[-1]
        if not any(
            isinstance(option, dict) and option.get("configId") != follow_up["configId"]
            for option in config_options
        ):
            pytest.skip("needs a second option to observe through: the only option is the follow-up's")
        timeout = agent_launch.default_timeout

        probes = [(_UNKNOWN_CONFIG_ID, "id", _UNKNOWN_VALUE)]
        if len(settable) > 1:
            probes.append((settable[0]["configId"], "id", _UNKNOWN_VALUE))

        state = config_state(config_options)
        rejected = 0
        changed: dict[Any, Any] = {}
        for config_id, probe_type, probe_value in probes:
            start = len(agent.transcript)
            probe = await set_config_option(
                agent, session_id, config_id, type=probe_type, value=probe_value, timeout=timeout
            )
            # Before the follow-up: the valid no-op set may legitimately notify.
            if config_updates(agent.transcript[start:], session_id):
                pytest.skip("config_option_update observed after a probe; the agent changed its own state")
            value_type, value = _no_op_value(follow_up)
            entry = await set_config_option(
                agent, session_id, follow_up["configId"], type=value_type, value=value, timeout=timeout
            )
            msg = entry.parsed
            result = msg.get("result") if isinstance(msg, dict) else None
            returned = result.get("configOptions") if isinstance(result, dict) else None
            if not isinstance(returned, list):
                pytest.skip(f"the follow-up no-op set did not return a list (ACP-CONFIG-002): {entry.text!r}")
            # An option the reply omits is `ACP-CONFIG-002`'s concern, not a state change.
            after = config_state(returned)
            if _is_error(probe):
                rejected += 1
                changed.update(
                    {k: (state.get(k, "<absent>"), v) for k, v in after.items() if state.get(k, object()) != v}
                )
            state = {**state, **after}
        if not rejected:
            pytest.skip("the agent accepted every probe (ACP-CONFIG-207/208 judge that)")
        assert not changed, (
            f"configuration changed after rejected probes (configId: (before, after)): {changed!r}"
        )


@pytest.mark.requirement("ACP-CONFIG-210")
async def test_select_values_are_unique_within_an_option(agent_launch, tmp_path):
    """ACP-CONFIG-210. Passive, on `session/new`'s `configOptions` and a `session/options`
    result's."""
    async with v2_only_agent(agent_launch, require_session=True, yield_result=True) as (agent, init_result):
        lists = await _config_option_lists(
            agent, tmp_path, init_result, timeout=agent_launch.default_timeout
        )
        for source, option in _select_options(lists):
            values = flatten_select_values(option.get("options"))
            duplicates = sorted({v for v in values if values.count(v) > 1}, key=repr)
            assert not duplicates, (
                f"{source}: config option {option.get('configId')!r} declares value(s) {duplicates!r} "
                f"more than once (across groups included): {values!r}"
            )


def _duplicates(values: list[Any]) -> list[Any]:
    """Each value that occurs more than once in `values`, once, in first-seen order (no hashing:
    a broken agent may send unhashable ids)."""
    seen: list[Any] = []
    for value in values:
        if values.count(value) > 1 and value not in seen:
            seen.append(value)
    return seen


@pytest.mark.requirement("ACP-CONFIG-214")
async def test_config_ids_and_group_ids_are_unique(agent_launch, tmp_path):
    """ACP-CONFIG-214. Passive, on `session/new`'s `configOptions` and a `session/options`
    result's: every `configId` once per list, every `groupId` once per grouped `select`. Failures
    are reported together."""
    async with v2_only_agent(agent_launch, require_session=True, yield_result=True) as (agent, init_result):
        lists = await _config_option_lists(
            agent, tmp_path, init_result, timeout=agent_launch.default_timeout
        )
    problems = []
    for source, options in lists:
        entries = [option for option in options if isinstance(option, dict)]
        if duplicated := _duplicates([option["configId"] for option in entries if "configId" in option]):
            problems.append(f"{source}: configId(s) {duplicated!r} occur more than once")
        for option in entries:
            groups = option.get("options") if option.get("type") == "select" else None
            group_ids = [g["groupId"] for g in groups or [] if isinstance(g, dict) and "groupId" in g]
            if duplicated := _duplicates(group_ids):
                problems.append(
                    f"{source}: config option {option.get('configId')!r} declares groupId(s) "
                    f"{duplicated!r} more than once"
                )
    assert not problems, "; ".join(problems)


@pytest.mark.requirement("ACP-CONFIG-215")
async def test_config_option_types_are_defined_or_underscore_prefixed(agent_launch, tmp_path):
    """ACP-CONFIG-215. Passive, on the same lists as `ACP-CONFIG-214`: every string `type` is
    `select`, `boolean` or begins with `_`. A missing or non-string `type` is a schema defect
    (`ACP-CONFIG-201`'s)."""
    async with v2_only_agent(agent_launch, require_session=True, yield_result=True) as (agent, init_result):
        lists = await _config_option_lists(
            agent, tmp_path, init_result, timeout=agent_launch.default_timeout
        )
    unreserved = [
        (source, option.get("configId"), option["type"])
        for source, options in lists
        for option in options
        if isinstance(option, dict)
        and isinstance(option.get("type"), str)
        and option["type"] not in ("select", "boolean")
        and not option["type"].startswith("_")
    ]
    assert not unreserved, (
        "config option types other than select/boolean must begin with `_` (the rest are reserved "
        f"for future ACP variants), got (list, configId, type): {unreserved!r}"
    )


async def _state_changing_set(agent_launch, agent, tmp_path):
    """Set an option to a different value and return `(response_state, before_updates,
    after_updates)`: the response's `{configId: currentValue}` and the `config_option_update`
    messages for the session that arrived before the response, or in the quiet drain after it.
    SKIPs when the call changed nothing (a duplicate notification is only owed for a change)."""
    session_id, config_options = await _advertised_config(
        agent, tmp_path, timeout=agent_launch.default_timeout
    )
    target, set_type, new_value = _pick_settable_option(config_options)
    before = config_state(config_options)
    start = len(agent.transcript)
    entry = await set_config_option(
        agent,
        session_id,
        target["configId"],
        type=set_type,
        value=new_value,
        timeout=agent_launch.default_timeout,
    )
    msg = entry.parsed
    assert isinstance(msg, dict) and isinstance(msg.get("result"), dict), (
        f"session/set_config_option did not succeed: {entry.text!r}"
    )
    returned = msg["result"].get("configOptions")
    assert isinstance(returned, list), (
        f"session/set_config_option result.configOptions must be an array, got {returned!r}"
    )
    await drain_quiet(agent, quiet_period(agent_launch.default_timeout))
    transcript = agent.transcript
    end = next((i for i in range(start, len(transcript)) if transcript[i] is entry), len(transcript))
    state = config_state(returned)
    if state == before:
        pytest.skip("session/set_config_option changed nothing")
    return (
        state,
        config_updates(transcript[start:end], session_id),
        config_updates(transcript[end + 1 :], session_id),
    )


@pytest.mark.requirement("ACP-CONFIG-211")
async def test_state_changing_set_is_accompanied_by_config_option_update(agent_launch, tmp_path):
    """ACP-CONFIG-211 (ADVISORY). A set that changed the configuration is also notified, before
    the response or in the quiet drain after it. Only the requesting connection is observable."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        _state, early, late = await _state_changing_set(agent_launch, agent, tmp_path)
        assert early or late, (
            "session/set_config_option changed the configuration but no config_option_update "
            "was sent on the requesting connection"
        )


@pytest.mark.requirement("ACP-CONFIG-212")
async def test_config_option_update_precedes_the_set_response(agent_launch, tmp_path):
    """ACP-CONFIG-212 (ADVISORY). Judged on updates carrying the response's state: a later update
    with different state may be a legitimate subsequent change. SKIPs when none matches."""
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        state, early, late = await _state_changing_set(agent_launch, agent, tmp_path)

        def matches(message: dict[str, Any]) -> bool:
            return config_state(message["params"]["update"].get("configOptions")) == state

        if not any(matches(m) for m in early + late):
            pytest.skip("no config_option_update carrying the response's state was observed")
        assert any(matches(m) for m in early), (
            "the config_option_update duplicating the set change arrived only after the "
            "session/set_config_option response"
        )


def _skip_if_unauthenticated(entry, method: str) -> None:
    """SKIP, without the `AUTH-GATED:` marker, when `entry` is the `-32000` answer: the ADVISORY rows
    must not block the verdict."""
    if _error_code(entry) == AUTHENTICATION_REQUIRED:
        pytest.skip(f"{method} returned -32000 (authentication required)")


def _set_params(session_id: str, target: dict[str, Any], set_type: str, value: Any) -> dict[str, Any]:
    return {"sessionId": session_id, "configId": target["configId"], "type": set_type, "value": value}


@pytest.mark.requirement("ACP-CONFIG-213")
async def test_repeated_set_config_option_reports_the_same_state(agent_launch, tmp_path):
    """ACP-CONFIG-213 (ADVISORY). A real change, a quiet period (the duplicate update of the first
    call may arrive late), then the same `session/set_config_option` again: it must succeed with the
    same `(configId, currentValue)` pairs as the first response. SKIPs when the first call fails
    (ACP-CONFIG-002's) or an update with other pairs arrives (the agent changed itself). `-32000`
    SKIPs without the `AUTH-GATED:` marker."""
    timeout = agent_launch.default_timeout
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        session_id, config_options = await _advertised_config(agent, tmp_path, timeout=timeout)
        target, set_type, new_value = _pick_settable_option(config_options)
        start = len(agent.transcript)
        first = await set_config_option(
            agent, session_id, target["configId"], type=set_type, value=new_value, timeout=timeout
        )
        _skip_if_unauthenticated(first, "session/set_config_option")
        first_result = first.parsed.get("result") if isinstance(first.parsed, dict) else None
        returned = first_result.get("configOptions") if isinstance(first_result, dict) else None
        if not isinstance(returned, list):
            pytest.skip(
                f"prerequisite not met: the first session/set_config_option did not return a list "
                f"(see ACP-CONFIG-002): {first.text!r}"
            )
        first_state = config_state(returned)
        await drain_quiet(agent, quiet_period(timeout))
        for update in config_updates(agent.transcript[start:], session_id):
            if config_state(update["params"]["update"].get("configOptions")) != first_state:
                pytest.skip("a config_option_update carried a state other than the first response's")
        second = await set_config_option(
            agent, session_id, target["configId"], type=set_type, value=new_value, timeout=timeout
        )
        _skip_if_unauthenticated(second, "session/set_config_option")
        second_result = second.parsed.get("result") if isinstance(second.parsed, dict) else None
        assert isinstance(second_result, dict), (
            "a repeated session/set_config_option with the same parameters failed after the first "
            f"succeeded: {second.text!r}"
        )
        repeated = second_result.get("configOptions")
        assert isinstance(repeated, list), (
            f"the repeated session/set_config_option result.configOptions must be an array, got {repeated!r}"
        )
        assert config_state(repeated) == first_state, (
            "a repeated session/set_config_option with the same parameters reports "
            f"{config_state(repeated)!r}, the first reported {first_state!r}"
        )


@pytest.mark.requirement("ACP-CONFIG-216")
async def test_set_config_option_during_a_turn_succeeds(agent_launch, tmp_path, record_property):
    """ACP-CONFIG-216. A counting prompt runs a turn the TCK never cancels, and a real
    `session/set_config_option` change goes out at its first active state (`request_during_turn`).
    Only an error response FAILs. Whether the response arrived before the turn ended is recorded:
    an agent may answer only after it. Whether the change reaches the current work is the agent's
    choice (`session-config-options.mdx:254`) and is not judged. SKIPs when the turn ended before
    the request could be sent or it is not answered."""
    timeout = agent_launch.default_timeout
    async with v2_only_agent(agent_launch, require_session=True) as agent:
        session_id, config_options = await _advertised_config(agent, tmp_path, timeout=timeout)
        target, set_type, new_value = _pick_settable_option(config_options)
        mid_turn = await request_during_turn(
            agent,
            session_id,
            [{"type": "text", "text": _MID_TURN_PROMPT}],
            "session/set_config_option",
            _set_params(session_id, target, set_type, new_value),
            timeout=timeout,
            quiet=quiet_period(timeout),
        )
    if mid_turn.request_index is None:
        pytest.skip("not exercised: the prompt turn ended before session/set_config_option could be sent")
    reply = mid_turn.reply
    if reply is None:
        pytest.skip("session/set_config_option was not answered after it was sent mid-turn")
    skip_if_auth_required(reply.entry, "session/set_config_option")
    record_property("acp_tck_config_set_answered_before_turn_end", mid_turn.landed_mid_turn)
    assert reply.error is None, (
        "session/set_config_option sent while a turn was in flight must succeed, not fail "
        f"(a change may apply to later work only): {reply.entry.text!r}"
    )
