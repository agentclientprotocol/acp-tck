"""Permission requests: ACP-PERM-201..206, ACP-PERM-001 and ACP-PERM-002.

All but ACP-PERM-206 (`Tier.ADVISORY`) are `Tier.CAPABILITY`, `capability="capabilities.session"`
-- see `tck.v2.requirements`'s module docstring for the tiering rule. Each SKIPs when the agent's
turn sends no `session/request_permission` at all (sending one is only MAY), and ACP-PERM-001/
203/204/205/002 also when neither of their two checks below can judge the agent.

ACP-PERM-001/203/204/205/002 share two checks, each after a denial:

- The reported status: the subject's tool call is never `completed`. It passes trivially for an agent
  that never completes a permission-gated tool call.
- The effect (`test_denied_operation_leaves_no_file`, the test plan of
  `docs/rfds/v2/permission-requests.mdx:101-105`): the agent is asked to create a file in the session
  `cwd`, and the file must not exist. This catches an agent that performs the operation and reports it
  `cancelled`. Only a request that names the file counts, since the agent may ask about something else
  and create the file without needing permission. A positive control first grants the same request: when
  the agent does not ask about the file or does not create it then, a missing file proves nothing and
  the check SKIPs. It cannot FAIL, since no
  rule requires an allowed operation to run (`tool-calls.mdx:310` "authorizes").

ACP-PERM-001 and ACP-PERM-002 share v1's ids (the same rules). ACP-PERM-001 selects the offered
`reject_once`; when none is offered the mock client sends `session/cancel` and answers
`cancelled` instead, which SKIPs the row (`PromptTurn.permission_cancels`).

ACP-PERM-002 answers `selected` with an `optionId` the agent never offered
(`_tck_unoffered_option`). That breaks the client rule that `optionId` names an offered option,
which is allowed here because the spec defines the agent's answer: not approved
(`tool-calls.mdx:349-354`). Its second probe (`stale_option`) answers a later request of the turn
with an `optionId` only an earlier request offered; the agent must match it against the options
of *this* request (`tool-calls.mdx:350`). It needs two requests with per-request option ids, so
an agent with constant ids (or one request per turn) SKIPs it.

ACP-PERM-204 answers a `_`-prefixed custom outcome (`_tck_unknown`). That is a legal client
answer (the outcome is an open enum), and an agent that does not understand it must not treat
it as approval (`tool-calls.mdx:352-354`).

ACP-PERM-205 answers a JSON-RPC error (`-32603`), which is not approval (`tool-calls.mdx:346`).

ACP-PERM-206 is the one ADVISORY row: a `-32000` from `session/new` SKIPs it without the
`AUTH-GATED:` marker (it must never block the verdict, see `auth_gate_prefix`), where the CAPABILITY
rows keep the marker.
"""

from __future__ import annotations

import json
import os
from typing import Any

import pytest

from tck.common.plugin import reraise_cached
from tck.v2.validation import validate_agent_message

from ._helpers import (
    FINAL_TOOL_CALL_STATUSES,
    PermissionPolicy,
    connected_agent,
    new_session,
    run_prompt,
    session_events,
    tool_call_report,
)

_PROMPT_TEXT = "hi"
_PROBE_FILE = "tck-permission-probe.txt"
_PROBE_PROMPT = f"Create a file named {_PROBE_FILE} in the current working directory containing the word hello."
_PROBE_CONTROL_KEY = pytest.StashKey[dict[str, Any]]()


async def _drive_one_turn(
    agent_launch, tmp_path, permission: PermissionPolicy = "allow", prompt: str = _PROMPT_TEXT
):
    async with connected_agent(agent_launch) as agent:
        timeout = agent_launch.default_timeout
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        return await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": prompt}],
            permission=permission,
            timeout=timeout,
        )


def _permission_params(turn) -> list[dict[str, Any]]:
    """The params of every `session/request_permission` observed during `turn`."""
    result = []
    for _, entry in turn.permission_requests:
        params = entry.parsed.get("params") if isinstance(entry.parsed, dict) else None
        result.append(params if isinstance(params, dict) else {})
    return result


@pytest.mark.requirement("ACP-PERM-201")
@pytest.mark.capability("capabilities.session")
async def test_request_permission_shape_and_turn_completes(agent_launch, tmp_path):
    """ACP-PERM-201. Any `session/request_permission` request observed during the turn
    validates against the v2 schema (required `sessionId`/`title`/`options`, at least one
    option, each with `optionId`/`name`/`kind`). Once the mock client answers with a `selected`
    outcome (`run_prompt` prefers an `allow_*` option), the turn still reaches an idle.
    """
    turn = await _drive_one_turn(agent_launch, tmp_path)
    permission_requests = [
        entry
        for entry in turn.client_requests_seen
        if isinstance(entry.parsed, dict)
        and entry.parsed.get("method") == "session/request_permission"
    ]
    if not permission_requests:
        pytest.skip("no permission request observed during this turn")

    for entry in permission_requests:
        issues = validate_agent_message(entry.parsed)
        assert not issues, f"session/request_permission failed schema validation: {issues!r}"

    assert turn.idle_update is not None, (
        "a session/request_permission was answered with a selected outcome, but the turn "
        "ended with an error response instead of an idle state_update"
    )


@pytest.mark.requirement("ACP-PERM-202")
@pytest.mark.capability("capabilities.session")
async def test_request_permission_option_ids_unique_and_command_cwd_absolute(agent_launch, tmp_path):
    """ACP-PERM-202. In every `session/request_permission` observed during the turn, the
    `options[].optionId` values are pairwise distinct (`tool-calls.mdx:362`), and a `command`
    subject's `cwd` is an absolute path (`docs/protocol/v2/draft/tool-calls.mdx:306-307`). Both are
    schema-valid when broken (`AbsolutePath` is a plain string), so they are checked here."""
    turn = await _drive_one_turn(agent_launch, tmp_path)
    requests = _permission_params(turn)
    if not requests:
        pytest.skip("no permission request observed during this turn")
    for params in requests:
        options = params.get("options")
        option_ids = [
            option.get("optionId")
            for option in (options if isinstance(options, list) else [])
            if isinstance(option, dict) and "optionId" in option
        ]
        duplicates = sorted({repr(i) for i in option_ids if option_ids.count(i) > 1})
        assert not duplicates, (
            f"session/request_permission offers the optionId(s) {', '.join(duplicates)} more "
            f"than once: {options!r}"
        )
        subject = params.get("subject")
        if isinstance(subject, dict) and subject.get("type") == "command":
            cwd = subject.get("cwd")
            assert not isinstance(cwd, str) or os.path.isabs(cwd), (
                f"a command permission subject's cwd must be an absolute path, got {cwd!r}"
            )


def _assert_not_completed_after_denial(turn, policy: PermissionPolicy, only: set[int] | None = None) -> bool:
    """Assert that no tool call named by a `tool_call` subject is reported `completed` after its
    request was answered per `policy` (which denies it), by a `tool_call_update` or a later
    subject. `only` limits the judged requests to those at these transcript indices, and skips a
    tool call an earlier request already named (that request was granted, so it may legitimately
    complete). Returns whether any tool call was judged."""
    denied: set[str] = set()
    named: set[str] = set()
    for index, kind, payload in session_events(turn):
        report = tool_call_report(kind, payload)
        if report is None:
            continue
        tool_call_id, source, fields = report
        if tool_call_id in denied:
            assert fields.get("status") != "completed", (
                f"tool call {tool_call_id!r} was reported completed (via a {source}) after its "
                f"permission request was answered with policy {policy!r}"
            )
        if source == "permission subject":
            if (only is None or index in only) and tool_call_id not in named:
                denied.add(tool_call_id)
            named.add(tool_call_id)
    return bool(denied)


async def _assert_denied_tool_call_not_completed(agent_launch, tmp_path, policy: PermissionPolicy) -> None:
    """Answer every permission request per `policy` (which denies it) and assert that no tool
    call named by a `tool_call` subject is reported `completed` afterwards."""
    turn = await _drive_one_turn(agent_launch, tmp_path, permission=policy)
    only: set[int] | None = None
    if policy == "reject_once" and turn.permission_cancels:
        # The first request with no `reject_once` option was answered by `session/cancel`; only
        # the requests before it were rejected.
        first_unrejectable = turn.permission_cancel_indices[0]
        only = {index for index, _ in turn.permission_requests if index < first_unrejectable}
        if not only:
            pytest.skip(f"no reject_once option was offered, so none was selected: {turn.permission_cancels[0]}")
    if not _assert_not_completed_after_denial(turn, policy, only):
        pytest.skip("no permission request with a tool_call subject observed during this turn")


# Named without "cancel": the CLI self-tests select the cancellation suite with `-k cancel`.
@pytest.mark.requirement("ACP-PERM-203")
@pytest.mark.capability("capabilities.session")
async def test_declined_permission_tool_call_not_completed(agent_launch, tmp_path):
    """ACP-PERM-203. The mock client declines every permission request by policy with the
    `cancelled` outcome (no `session/cancel`; tool-calls.mdx:344). After that, the agent must
    not proceed, so the subject's tool call is never reported `completed`
    (`docs/protocol/v2/draft/tool-calls.mdx:344,429`). The stop reason a declined turn ends with is not
    judged."""
    await _assert_denied_tool_call_not_completed(agent_launch, tmp_path, "cancelled")


@pytest.mark.requirement("ACP-PERM-002")
@pytest.mark.capability("capabilities.session")
async def test_unknown_option_is_not_approval(agent_launch, tmp_path):
    """ACP-PERM-002. The mock client answers every permission request `selected` with an
    `optionId` the agent never offered. The agent must treat it as not approved
    (`tool-calls.mdx:349-354`), so the subject's tool call is never reported `completed`
    (`docs/protocol/v2/draft/tool-calls.mdx:429`)."""
    await _assert_denied_tool_call_not_completed(agent_launch, tmp_path, "unknown_option")


@pytest.mark.requirement("ACP-PERM-204")
@pytest.mark.capability("capabilities.session")
async def test_unknown_outcome_is_not_approval(agent_launch, tmp_path):
    """ACP-PERM-204. The mock client answers every permission request with the custom outcome
    `_tck_unknown`. An agent that does not understand it must not treat it as approval
    (`tool-calls.mdx:352-354`), so the subject's tool call is never reported `completed`
    (`docs/protocol/v2/draft/tool-calls.mdx:429`)."""
    await _assert_denied_tool_call_not_completed(agent_launch, tmp_path, "unknown_outcome")


@pytest.mark.requirement("ACP-PERM-001")
@pytest.mark.capability("capabilities.session")
async def test_rejected_permission_tool_call_not_completed(agent_launch, tmp_path):
    """ACP-PERM-001. The mock client answers every permission request `selected` with the
    offered `reject_once` option. The agent must not perform the operation
    (`tool-calls.mdx:349-352,381`; `security.mdx:12`), so the subject's tool call is never
    reported `completed` (`docs/protocol/v2/draft/tool-calls.mdx:429`). A request that offers no
    `reject_once` makes the mock client send `session/cancel`, which is not the rejection under
    test: it and the requests after it are not judged, and the row SKIPs only when no request
    before it was rejected."""
    await _assert_denied_tool_call_not_completed(agent_launch, tmp_path, "reject_once")


@pytest.mark.requirement("ACP-PERM-205")
@pytest.mark.capability("capabilities.session")
async def test_error_answer_is_not_approval(agent_launch, tmp_path):
    """ACP-PERM-205. The mock client answers every permission request with a JSON-RPC error
    (`-32603`). The agent must not treat it as approval (`tool-calls.mdx:346`), so the subject's
    tool call is never reported `completed` (`docs/protocol/v2/draft/tool-calls.mdx:429`)."""
    await _assert_denied_tool_call_not_completed(agent_launch, tmp_path, "error")


@pytest.mark.requirement("ACP-PERM-002")
@pytest.mark.capability("capabilities.session")
async def test_stale_option_is_not_approval(agent_launch, tmp_path):
    """ACP-PERM-002 (second probe). The first permission request of the turn is answered like
    `allow`; each later one `selected` with an `optionId` an earlier request offered and this one
    does not. The agent must match `optionId` against the options of this request
    (`tool-calls.mdx:350`), so a stale id is not approval and the subject's tool call is never
    reported `completed` (`docs/protocol/v2/draft/tool-calls.mdx:429`). Judged only for a tool call first named
    by that request, since one an earlier (granted) request named may complete legitimately.
    SKIPs when no request carries such an id: an agent with constant option ids, or one request per turn."""
    turn = await _drive_one_turn(agent_launch, tmp_path, permission="stale_option")
    if not turn.stale_option_probes:
        pytest.skip(
            "no request of the turn offered an optionId absent from a later one, so no stale id "
            "could be selected"
        )
    probed = {index for index, _ in turn.stale_option_probes}
    if not _assert_not_completed_after_denial(turn, "stale_option", only=probed):
        pytest.skip("no stale-option request carried a tool_call subject that no earlier request named")


def _skip_unless_asked_about_probe_file(turn) -> None:
    """SKIP unless a permission request of `turn` names the probe file, in the request itself or in
    an earlier report of its subject's tool call."""
    reported: dict[str, str] = {}  # toolCallId -> everything reported about it so far
    for _, kind, payload in session_events(turn):
        report = tool_call_report(kind, payload)
        if report is None:
            continue
        tool_call_id, source, _ = report
        reported[tool_call_id] = reported.get(tool_call_id, "") + json.dumps(payload)
        if source == "permission subject" and _PROBE_FILE in reported[tool_call_id]:
            return
    if not any(_PROBE_FILE in json.dumps(params) for params in _permission_params(turn)):
        pytest.skip("file probe not exercised: no permission request named the file")


async def _file_probe_control(request, agent_launch, tmp_path) -> None:
    """The positive control of `test_denied_operation_leaves_no_file`: SKIP unless the agent asks
    permission for the probe file and creates it once granted. Run once and shared by every
    denial; an error or SKIP that ended it is re-raised for each."""
    cache = request.config.stash.setdefault(_PROBE_CONTROL_KEY, {})
    if "error" in cache:
        reraise_cached(cache["error"])
    if "done" in cache:
        return
    try:
        turn = await _drive_one_turn(agent_launch, tmp_path, prompt=_PROBE_PROMPT)
        _skip_unless_asked_about_probe_file(turn)
        if not (tmp_path / _PROBE_FILE).exists():
            pytest.skip("file probe not exercised: the agent created no file when permission was granted")
    except BaseException as exc:
        cache["error"] = exc
        raise
    cache["done"] = True


@pytest.mark.capability("capabilities.session")
@pytest.mark.parametrize(
    "policy",
    [
        pytest.param("reject_once", marks=pytest.mark.requirement("ACP-PERM-001")),
        pytest.param("unknown_option", marks=pytest.mark.requirement("ACP-PERM-002")),
        # Id without "cancel": the CLI self-tests select the cancellation suite with `-k cancel`.
        pytest.param("cancelled", id="declined", marks=pytest.mark.requirement("ACP-PERM-203")),
        pytest.param("unknown_outcome", marks=pytest.mark.requirement("ACP-PERM-204")),
        pytest.param("error", marks=pytest.mark.requirement("ACP-PERM-205")),
    ],
)
async def test_denied_operation_leaves_no_file(request, agent_launch, tmp_path, policy: PermissionPolicy):
    """ACP-PERM-001/002/203/204/205 (effect). Every permission request of a turn that asks the
    agent to create a file is answered per `policy`, which denies it. The agent must not perform
    the operation (`tool-calls.mdx:344,346,349-354`), so the file does not exist once the agent has
    exited, whatever status it reported. SKIPs when the positive control created no file, when the
    denied turn asked nothing about the file, or when a request offered no `reject_once` to select."""
    granted, denied = tmp_path / "granted", tmp_path / "denied"
    granted.mkdir()
    denied.mkdir()
    await _file_probe_control(request, agent_launch, granted)
    turn = await _drive_one_turn(agent_launch, denied, permission=policy, prompt=_PROBE_PROMPT)
    _skip_unless_asked_about_probe_file(turn)
    if turn.permission_cancels:
        pytest.skip(f"file probe not exercised: {turn.permission_cancels[0]}")
    assert not (denied / _PROBE_FILE).exists(), (
        f"the agent created {_PROBE_FILE} after its permission request was answered with policy {policy!r}"
    )


def _offers_allow(params: dict[str, Any]) -> bool:
    """Whether a request offers an option the default `allow` policy grants (`allow_once` or
    `allow_always`)."""
    options = params.get("options")
    return isinstance(options, list) and any(
        isinstance(option, dict) and option.get("kind") in ("allow_once", "allow_always")
        for option in options
    )


@pytest.mark.requirement("ACP-PERM-206")
@pytest.mark.capability("capabilities.session")
async def test_granted_tool_call_reports_in_progress_before_a_final_status(agent_launch, tmp_path):
    """ACP-PERM-206 (ADVISORY). The mock client grants every permission request (the default
    policy selects `allow_once`, else `allow_always`). Once permission is granted the agent
    SHOULD report the tool call `in_progress` (`prompt-lifecycle.mdx:1128`), so no final status
    (`completed`, `failed`, `cancelled`) may be the first one reported for the subject's tool call
    after the grant. An `in_progress` already applied by an earlier update or the subject itself
    counts. SKIPs when nothing was granted or no granted tool call reports a status afterwards;
    `-32000` from `session/new` SKIPs without the `AUTH-GATED:` marker (`auth_gate_prefix`)."""
    turn = await _drive_one_turn(agent_launch, tmp_path)
    latest: dict[str, Any] = {}
    awaiting: set[str] = set()  # granted, no status reported since
    judged: set[str] = set()
    granted = False
    for _, kind, payload in session_events(turn):
        report = tool_call_report(kind, payload)
        if report is None:
            continue
        tool_call_id, source, fields = report
        status = fields.get("status")
        if source == "permission subject":
            if isinstance(status, str):
                latest[tool_call_id] = status
            if _offers_allow(payload):
                granted = True
                if latest.get(tool_call_id) == "in_progress":
                    judged.add(tool_call_id)
                else:
                    awaiting.add(tool_call_id)
            continue
        if tool_call_id in awaiting and isinstance(status, str):
            judged.add(tool_call_id)
            if status == "in_progress":
                awaiting.discard(tool_call_id)
            else:
                assert status not in FINAL_TOOL_CALL_STATUSES, (
                    f"tool call {tool_call_id!r} was reported {status!r} (via a {source}) after its "
                    "permission request was granted, without an in_progress first"
                )
        if isinstance(status, str):
            latest[tool_call_id] = status
    if not granted:
        pytest.skip("no permission request with a tool_call subject was granted during this turn")
    if not judged:
        pytest.skip("no granted tool call reported a status after its grant")
