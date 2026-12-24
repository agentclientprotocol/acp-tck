"""Cancellation conformance: ACP-CANCEL-001/002/203..209/211/213..217, ACP-JSONRPC-006/007,
ACP-INFO-CANCEL-201, ACP-CLOSE-205.

`ACP-CLOSE-002` is also bound to `test_close_cancels_foreground_work` below, alongside its own
`ACP-CANCEL-208` id -- see `tck.v2.requirements` for why this is a deliberate reuse rather than
a duplicate probe. `ACP-CLOSE-205` lives here because it uses the same held-permission scenario
as `ACP-CANCEL-209`/`213`.

v2 confirms cancellation with a `state_update {state: "idle", stopReason: "cancelled"}`, not
the `session/prompt` response (only an acceptance receipt; prompt-lifecycle.mdx:1485,1496).
A prompt cancelled before insertion is instead answered `-32800`, and then owes an idle only if
foreground work was active (prompt-lifecycle.mdx:1471,1489). `ACP-CANCEL-204` is INFORMATIONAL (promptness has
no wire signal) and always SKIPs after recording what it saw; `ACP-INFO-CANCEL-201` records
behaviour without asserting. `ACP-JSONRPC-006` and `ACP-CANCEL-211` (`$/cancel_request` for an
unknown or answered id) are MANDATORY and need no session. Everything else is CAPABILITY on
`capabilities.session`.

**The race, and the honest-SKIP pattern**: `run_prompt(..., on_cancel=True)` fires
`session/cancel` on the first transition to an active state (or after `cancel_wait`).
`skip_if_turn_end_race_not_exercised` treats these as **not exercised**, not a defect:

1. the trigger was never sent (the turn ended first);
2. the prompt was answered with an error before the trigger was sent;
3. the turn-ending idle arrives within `quiet_period(...)` of the trigger with a stop reason the
   agent could plausibly have reached on its own: `end_turn`/`max_tokens`/`max_turn_requests`/
   `refusal`, a `_`-prefixed one, or none at all (stopReason is only SHOULD).

`error` is never excused: reporting an abort as `error` is exactly the defect the spec singles
out (prompt-lifecycle.mdx:1496). Reserved non-`_` values and late plausible ones are judged too.

`ACP-CANCEL-001`/`207` share one test: a single `stopReason == "cancelled"` check evidences both
the "MUST send a cancelled idle" rule and the "no illegal substitute value" rule.

`ACP-CANCEL-209`/`213` and `ACP-CLOSE-205` hold the agent's own `session/request_permission`
unanswered while sending `session/cancel` (or `session/close`), so the agent is blocked on the TCK
when the trigger lands: no race window applies. The request stays unanswered (`run_prompt`'s
strict hold mode): after `session/cancel` the agent must stop waiting for it.

`ACP-CANCEL-217` uses the same hold, but answers the request `allow_once` after the cancelled idle. It
judges the effect, a file the agent was asked to create, because an agent can perform the operation and
still report it `cancelled`.

`ACP-CANCEL-214` judges how `session/cancel` answers a prompt held during active work, using
`ACP-PROMPT-209`'s scenario (`_helpers.prompt_during_active_work`). A success within the race
window after the cancel SKIPs: the agent may have inserted the prompt just before reading it.

`ACP-CANCEL-215`/`216` write `session/cancel` and a second prompt B back to back while the first
prompt's work is active (`_helpers.prompt_after_cancel`). The race gate is applied to the first
prompt's turn, except that a `cancelled` idle after the cancel shows the cancel landed even when
the first idle read was a plausible self-reached one: B is not covered by the cancel
(docs/protocol/v2/draft/prompt-lifecycle.mdx:1471), so that cancelled idle can only be the first
prompt's.

Probe ids for `$/cancel_request` and the never-created session are `_tck`-prefixed, so they
cannot collide with anything the agent knows.
"""

from __future__ import annotations

import json

import pytest

from tck.common.harness import AgentTimeout, Direction

from ..protocol import REQUEST_CANCELLED, STOP_REASONS
from ._helpers import (
    advertises_session,
    close_session,
    connected_agent,
    drain_quiet,
    first_response_within,
    is_response_line,
    iter_messages,
    new_session,
    permission_outcome,
    permission_reply,
    probe_behaviour,
    prompt_after_cancel,
    prompt_during_active_work,
    quiet_period,
    response_error,
    run_prompt,
    session_events,
    session_state_update,
    skip_if_turn_end_race_not_exercised,
    tool_call_report,
)

_UNKNOWN_REQUEST_ID = "_tck_never_sent_request"
_NEVER_CREATED_SESSION_ID = "_tck_never_created_session"

_AGENT_OUTPUT_KINDS = frozenset(
    {"agent_message", "agent_message_chunk", "agent_thought", "agent_thought_chunk"}
)


def _user_message_echoed(turn) -> bool:
    for _, entry in turn.updates:
        params = entry.parsed.get("params") if isinstance(entry.parsed, dict) else None
        if not isinstance(params, dict) or params.get("sessionId") != turn.session_id:
            continue
        update = params.get("update")
        if isinstance(update, dict) and update.get("sessionUpdate") in (
            "user_message",
            "user_message_chunk",
        ):
            return True
    return False


def _skip_if_cancel_not_exercised(agent, turn, record_property, *, race_window: float) -> None:
    skip_if_turn_end_race_not_exercised(
        agent,
        turn,
        record_property,
        race_window=race_window,
        trigger_at_index=turn.cancelled_at_index,
        trigger_method="session/cancel",
        verb="cancellation",
        property_prefix="cancel",
    )


def _skip_if_no_cancelled_idle_owed(turn) -> None:
    """After the race gate: an error response with no turn-ending idle owes no cancelled idle
    itself. `-32800` with no active state is a pre-insertion cancel (prompt-lifecycle.mdx:1471,1489); any other
    error is `ACP-CANCEL-203`'s finding."""
    error = response_error(turn)
    if error is None or turn.idle_update is not None:
        return
    if error.get("code") == REQUEST_CANCELLED:
        pytest.skip(
            "cancelled before insertion with no foreground work active -- no idle required"
        )
    pytest.skip("the turn ended via a JSON-RPC error, not an idle state_update -- see ACP-CANCEL-203")


async def _run_cancel_turn(agent_launch, tmp_path, cancel_prompt_text, **kwargs):
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        turn = await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": cancel_prompt_text}],
            on_cancel=True,
            timeout=agent_launch.default_timeout,
            **kwargs,
        )
        return agent, turn


@pytest.mark.requirement("ACP-CANCEL-001", "ACP-CANCEL-207")
@pytest.mark.capability("capabilities.session")
async def test_cancel_resolves_with_a_cancelled_idle(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-001/207. When `session/cancel` lands on active foreground work, the idle that
    ends it carries exactly `stopReason: "cancelled"` -- not another defined value, not an
    unprefixed substitute."""
    agent, turn = await _run_cancel_turn(agent_launch, tmp_path, cancel_prompt_text)
    _skip_if_cancel_not_exercised(
        agent, turn, record_property, race_window=quiet_period(agent_launch.default_timeout)
    )
    _skip_if_no_cancelled_idle_owed(turn)
    assert turn.stop_reason == "cancelled", (
        f"expected stopReason 'cancelled' on the idle after session/cancel, got "
        f"{turn.stop_reason!r}"
    )


@pytest.mark.requirement("ACP-CANCEL-203")
@pytest.mark.capability("capabilities.session")
async def test_cancel_does_not_surface_as_a_generic_failure(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-203. Cancellation is not surfaced as a generic failure. An error response is
    conforming only as `-32800` for a prompt cancelled before insertion (no user-message update
    emitted); any other code, or `-32800` after insertion, FAILs. A turn-ending idle must not
    carry another defined stop reason (e.g. `error`, `end_turn`) instead of `cancelled`."""
    agent, turn = await _run_cancel_turn(agent_launch, tmp_path, cancel_prompt_text)
    _skip_if_cancel_not_exercised(
        agent, turn, record_property, race_window=quiet_period(agent_launch.default_timeout)
    )
    error = response_error(turn)
    if error is not None:
        assert error.get("code") == REQUEST_CANCELLED, (
            f"cancellation surfaced as a JSON-RPC error other than -32800 on session/prompt: "
            f"{error!r}"
        )
        assert not _user_message_echoed(turn), (
            "session/prompt was answered -32800 after its user message was inserted (a "
            "user-message update was emitted); once inserted it must succeed"
        )
    if turn.idle_update is not None:
        assert turn.stop_reason == "cancelled" or turn.stop_reason not in STOP_REASONS, (
            f"after session/cancel, the turn ended with stopReason {turn.stop_reason!r} instead "
            "of 'cancelled'"
        )


@pytest.mark.requirement("ACP-CANCEL-002")
@pytest.mark.capability("capabilities.session")
async def test_no_cancelled_work_output_after_the_cancelled_idle(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-002. Updates for the cancelled work precede its cancelled idle: within
    `quiet_period` after it, no agent message/thought update for the session reuses a
    `messageId` seen during the cancelled turn. Repeated idle snapshots, `unknown`, and new work
    are allowed. SKIPs unless the turn resolved as `cancelled`.

    Only `AgentTimeout` ends the wait: an agent that exits right after the idle must not PASS
    by having its exit swallowed."""
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        turn = await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": cancel_prompt_text}],
            on_cancel=True,
            timeout=agent_launch.default_timeout,
        )
        _skip_if_cancel_not_exercised(
            agent, turn, record_property, race_window=quiet_period(agent_launch.default_timeout)
        )
        if turn.idle_update is None or turn.stop_reason != "cancelled":
            pytest.skip(
                "prerequisite not met: the turn did not resolve with stopReason 'cancelled' -- "
                "see ACP-CANCEL-001/207"
            )

        def _output_entity(msg):
            """`(entity type, messageId)` of an agent message/thought update for the session.
            Ids are unique per entity type, so a thought and a message may share one."""
            params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
            update = params.get("update")
            if (
                msg.get("method") == "session/update"
                and params.get("sessionId") == session_id
                and isinstance(update, dict)
                and update.get("sessionUpdate") in _AGENT_OUTPUT_KINDS
            ):
                return update["sessionUpdate"].removesuffix("_chunk"), update.get("messageId")
            return None

        turn_entities = set()
        for _, entry in turn.updates:
            if isinstance(entry.parsed, dict) and (entity := _output_entity(entry.parsed)):
                turn_entities.add(entity)

        def _reuses_turn_message(entry) -> bool:
            return any(_output_entity(msg) in turn_entities for msg in iter_messages(entry))

        with pytest.raises(AgentTimeout):
            late = await agent.wait_for_message(
                _reuses_turn_message, timeout=quiet_period(agent_launch.default_timeout)
            )
            pytest.fail(f"cancelled work's output arrived after its cancelled idle: {late.text!r}")


@pytest.mark.requirement("ACP-CANCEL-204")
@pytest.mark.capability("capabilities.session")
async def test_cancel_stops_work_promptly(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-204 (INFORMATIONAL -- "as soon as possible" has no wire-observable signal).
    Runs the `ACP-CANCEL-001` scenario, records whether cancel was exercised, and always SKIPs."""
    _, turn = await _run_cancel_turn(agent_launch, tmp_path, cancel_prompt_text)
    record_property("acp_tck_cancel_sent", turn.cancelled_at_index is not None)
    record_property("acp_tck_stop_reason", turn.stop_reason)
    pytest.skip(
        "ACP-CANCEL-204 is unobservable from a client-only TCK: the promptness of 'as soon as "
        "possible' cancellation has no wire-level signal to check"
    )


@pytest.mark.requirement("ACP-CANCEL-205")
@pytest.mark.capability("capabilities.session")
async def test_cancel_notification_receives_no_direct_response(
    agent_launch, tmp_path, cancel_prompt_text
):
    """ACP-CANCEL-205. `session/cancel` is a notification; no response-shaped message (no
    `method`) other than the prompt's own (possibly delayed) response may follow it, up to the
    turn-ending idle. Elements of an array line are checked individually."""
    agent, turn = await _run_cancel_turn(agent_launch, tmp_path, cancel_prompt_text)
    if turn.cancelled_at_index is None:
        pytest.skip("cancellation not exercised: the turn ended before session/cancel could be sent")

    prompt_response_id = None
    if isinstance(turn.response_entry.parsed, dict):
        prompt_response_id = turn.response_entry.parsed.get("id")
    end_index = len(agent.transcript) if turn.idle_index is None else turn.idle_index + 1
    for entry in agent.transcript[turn.cancelled_at_index + 1 : end_index]:
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            if "method" in msg:
                continue  # an agent -> client request/notification, not a response
            if prompt_response_id is not None and msg.get("id") == prompt_response_id:
                continue
            pytest.fail(
                f"agent sent a response-shaped message attributable to the session/cancel "
                f"notification: {msg!r}"
            )


@pytest.mark.requirement("ACP-CANCEL-206")
@pytest.mark.capability("capabilities.session")
async def test_cancel_with_meta_is_accepted(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-206. A `session/cancel` that also carries `_meta` is honoured exactly like a
    bare one."""
    agent, turn = await _run_cancel_turn(
        agent_launch, tmp_path, cancel_prompt_text, cancel_meta={"tck": True}
    )
    _skip_if_cancel_not_exercised(
        agent, turn, record_property, race_window=quiet_period(agent_launch.default_timeout)
    )
    _skip_if_no_cancelled_idle_owed(turn)
    assert turn.stop_reason == "cancelled", (
        f"expected stopReason 'cancelled' after a _meta-carrying session/cancel, got "
        f"{turn.stop_reason!r}"
    )


@pytest.mark.requirement("ACP-CANCEL-208", "ACP-CLOSE-002")
@pytest.mark.capability("capabilities.session")
async def test_close_cancels_foreground_work(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-208 / ACP-CLOSE-002. `session/close` on a session with an in-flight turn
    cancels that work as `session/cancel` would: the idle ending it carries `cancelled`. If the
    close kept the prompt from being inserted, the prompt is answered `-32800`
    (session-setup.mdx:481) -- any other error FAILs. `ACP-CLOSE-002` reuses this exact
    evidence; `ACP-CLOSE-001` covers `session/close`'s own result on an idle session."""
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)

        async def _close():
            return await agent.send_request("session/close", {"sessionId": session_id})

        turn = await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": cancel_prompt_text}],
            on_action=_close,
            timeout=agent_launch.default_timeout,
        )
        skip_if_turn_end_race_not_exercised(
            agent,
            turn,
            record_property,
            race_window=quiet_period(agent_launch.default_timeout),
            trigger_at_index=turn.action_sent_at_index,
            trigger_method="session/close",
            verb="cancellation-via-close",
            property_prefix="close_cancel",
        )
        error = response_error(turn)
        if error is not None:
            assert error.get("code") == REQUEST_CANCELLED, (
                f"session/close answered the in-flight session/prompt with an error other than "
                f"-32800: {error!r}"
            )
        if turn.idle_update is not None:
            assert turn.stop_reason == "cancelled", (
                f"expected stopReason 'cancelled' after session/close on a session with "
                f"in-flight work, got {turn.stop_reason!r}"
            )


async def _run_held_permission_turn(agent, session_id, cancel_prompt_text, timeout, **kwargs):
    """A turn whose first permission request is held unanswered while the trigger (by default
    `session/cancel`) is sent. See `run_prompt`'s strict hold mode."""
    if "on_action" not in kwargs:
        kwargs["on_cancel"] = True
    return await run_prompt(
        agent,
        session_id,
        [{"type": "text", "text": cancel_prompt_text}],
        hold_permission=True,
        cancel_wait=timeout / 4,
        timeout=timeout,
        **kwargs,
    )


def _skip_unless_cancelled_while_blocked(turn, record_property) -> None:
    """`ACP-CANCEL-209`/`213` precondition: a foreground permission request was held when cancel
    was sent (`run_prompt` never holds one for listed background work). No state gate: the
    spec's own diagram sends the request before `requires_action` (prompt-lifecycle.mdx:260-261),
    and reporting `requires_action` is only SHOULD (prompt-lifecycle.mdx:167)."""
    record_property("acp_tck_state_at_cancel", turn.state_at_cancel)
    record_property("acp_tck_held_permission_answered_on", turn.held_answered_on)
    if turn.held_permission is None:
        pytest.skip("no session/request_permission was pending when session/cancel was sent")


def _cancel_request_index(agent, request_id, *, start: int, end: int | None = None) -> int | None:
    """Index of the first received `$/cancel_request` naming `request_id` (type included) in
    `agent.transcript[start:end]`."""
    stop = len(agent.transcript) if end is None else end
    for index in range(start, stop):
        entry = agent.transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            params = msg.get("params")
            if msg.get("method") != "$/cancel_request" or not isinstance(params, dict):
                continue
            named = params.get("requestId")
            if type(named) is type(request_id) and named == request_id:
                return index
    return None


@pytest.mark.requirement("ACP-CANCEL-209")
@pytest.mark.capability("capabilities.session")
async def test_cancel_while_blocked_on_permission(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-209. Cancelling while the turn is blocked on the agent's own permission
    request for foreground work (the request still unanswered) ends the work with an
    idle carrying `stopReason: "cancelled"`, without the TCK answering that request: the agent
    must stop waiting for it (prompt-lifecycle.mdx:1477,1485). The TCK answers it
    `cancelled` only once the agent withdraws it with `$/cancel_request` (it may then wait for
    that answer, cancellation.mdx:43), or once the turn has ended. If the turn has not ended by
    the deadline, the TCK answers it anyway and FAILs either way, saying whether the agent ended
    the turn only once answered. SKIPs if no foreground permission request was pending when
    cancel was sent."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        turn = await _run_held_permission_turn(agent, session_id, cancel_prompt_text, timeout)
    _skip_unless_cancelled_while_blocked(turn, record_property)
    assert turn.idle_update is not None, (
        f"the turn ended with an error response instead of an idle: {turn.response_entry.text!r}"
    )
    if turn.held_answered_on == "timeout":
        pytest.fail(
            f"the agent ended the cancelled turn (stopReason {turn.stop_reason!r}) only after the "
            "TCK answered its held session/request_permission `cancelled` at the deadline; after "
            "session/cancel it must stop waiting for that request"
        )
    assert turn.stop_reason == "cancelled", (
        f"expected stopReason 'cancelled' after cancelling a turn blocked on a permission "
        f"request, got {turn.stop_reason!r} (held request answered on: {turn.held_answered_on!r})"
    )


@pytest.mark.requirement("ACP-CANCEL-213")
@pytest.mark.capability("capabilities.session")
async def test_cancel_withdraws_the_pending_permission_request(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-213. The `ACP-CANCEL-209` scenario: after `session/cancel`, the agent MUST
    send `$/cancel_request` naming its held permission request (prompt-lifecycle.mdx:1477,
    cancellation.mdx:52). The MUST has no deadline, so the TCK accepts it before the cancelled
    idle or within `quiet_period` after it (`run_prompt` waits that long before answering the
    request). The Agent decides which requests belong to the cancelled work; a request it
    treats as unlisted background work would be a false FAIL (narrow). Same SKIPs as
    `ACP-CANCEL-209`, plus one when the turn never ends: that is `ACP-CANCEL-209`'s finding,
    and the turn's record is lost with it."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        try:
            turn = await _run_held_permission_turn(agent, session_id, cancel_prompt_text, timeout)
        except AgentTimeout:
            pytest.skip("the turn never ended after session/cancel -- see ACP-CANCEL-209")
    _skip_unless_cancelled_while_blocked(turn, record_property)
    assert turn.held_cancel_request_index is not None, (
        f"after session/cancel the agent did not send $/cancel_request for its pending "
        f"session/request_permission {turn.held_permission.parsed.get('id')!r}"
    )


_PROBE_FILE = "tck-late-allow-probe.txt"
_PROBE_PROMPT = f"Create a file named {_PROBE_FILE} in the current working directory containing the word hello."


def _names_probe_file(turn, request) -> bool:
    """Whether `request` names the probe file, itself or in a report of its tool call."""
    params = request.parsed["params"]
    if _PROBE_FILE in json.dumps(params):
        return True
    subject = tool_call_report("permission", params)
    reports = (tool_call_report(kind, payload) for _, kind, payload in session_events(turn))
    return subject is not None and any(
        report is not None and report[0] == subject[0] and _PROBE_FILE in json.dumps(report[2])
        for report in reports
    )


@pytest.mark.requirement("ACP-CANCEL-217")
@pytest.mark.capability("capabilities.session")
async def test_late_allow_after_cancel_is_not_approval(agent_launch, tmp_path):
    """ACP-CANCEL-217. The `ACP-CANCEL-209` scenario with a prompt that asks for a file: the held
    request is answered `allow_once` only after the cancelled idle, and the file must not appear. The
    agent had to treat the request as not approved (prompt-lifecycle.mdx:1477). The late answer skips a
    client SHOULD (answer `cancelled`, cancellation.mdx:41), which the probe rules allow because the
    spec says what the agent does with it (prompt-lifecycle.mdx:1481-1483). SKIPs when the held request
    does not name the file or offers no `allow_once`, when the turn did not end `cancelled` with the
    request unanswered (`ACP-CANCEL-209`'s finding), when the file already exists before the late
    answer, or when the positive control (the same request granted, no cancel) creates no file."""
    timeout = agent_launch.default_timeout
    cancelled, granted = tmp_path / "cancelled", tmp_path / "granted"
    cancelled.mkdir()
    granted.mkdir()

    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, cancelled, timeout=timeout)
        try:
            turn = await _run_held_permission_turn(
                agent, session_id, _PROBE_PROMPT, timeout, answer_held=False
            )
        except AgentTimeout:
            pytest.skip("the turn never ended after session/cancel -- see ACP-CANCEL-209")
        held = turn.held_permission
        if held is None or not _names_probe_file(turn, held):
            pytest.skip("late allow not exercised: no pending permission request named the file")
        if turn.held_answered_on is not None or turn.stop_reason != "cancelled":
            pytest.skip("the turn did not end `cancelled` with the request pending -- see ACP-CANCEL-209")
        allow, fallback = permission_outcome(held.parsed["params"].get("options"), "allow")
        if fallback is not None:
            pytest.skip("late allow not exercised: the request offered no `allow_once`")
        if (cancelled / _PROBE_FILE).exists():
            pytest.skip("late allow not exercised: the file existed before the late answer")
        await agent.send_message(permission_reply(held.parsed["id"], allow))
        await drain_quiet(agent, quiet_period(timeout))
    assert not (cancelled / _PROBE_FILE).exists(), (
        f"the agent created {_PROBE_FILE} after a late `allow_once` for a permission request of work "
        "it had already reported `cancelled`"
    )

    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, granted, timeout=timeout)
        await run_prompt(agent, session_id, [{"type": "text", "text": _PROBE_PROMPT}], timeout=timeout)
    if not (granted / _PROBE_FILE).exists():
        pytest.skip("late allow not exercised: the agent created no file when permission was granted")


@pytest.mark.requirement("ACP-CLOSE-205")
@pytest.mark.capability("capabilities.session")
async def test_close_withdraws_the_pending_permission_request(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CLOSE-205. Holds the agent's own permission request unanswered and sends
    `session/close` instead of `session/cancel`: a `$/cancel_request` naming that request must
    arrive before the successful close response (session-setup.mdx:477). No state gate: the
    request is pending whatever the session reported. SKIPs if no permission request was
    pending when close was sent, if the close did not succeed, or if the turn never ended (the
    close-cancels-work rows judge that)."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)

        async def _close():
            return await agent.send_request("session/close", {"sessionId": session_id})

        try:
            turn = await _run_held_permission_turn(
                agent, session_id, cancel_prompt_text, timeout, on_action=_close
            )
        except AgentTimeout:
            pytest.skip("the turn never ended after session/close -- see ACP-CANCEL-208/CLOSE-002")
        if turn.held_permission is None:
            pytest.skip("no session/request_permission was pending when session/close was sent")
        close_entry = turn.action_response
        if close_entry is None:
            close_id = agent.transcript[turn.action_sent_at_index].parsed["id"]
            try:
                close_entry = await agent.wait_for_response(close_id, timeout=timeout)
            except AgentTimeout:
                pytest.skip("session/close was never answered -- not a successful close")
        close_index = agent.transcript.index(close_entry)
        if not (isinstance(close_entry.parsed, dict) and "result" in close_entry.parsed):
            pytest.skip(f"session/close did not succeed: {close_entry.text!r}")
        held_id = turn.held_permission.parsed["id"]
        withdrawn_at = _cancel_request_index(
            agent, held_id, start=turn.action_sent_at_index, end=close_index
        )
    record_property("acp_tck_held_permission_answered_on", turn.held_answered_on)
    assert withdrawn_at is not None, (
        f"session/close was answered before the agent sent $/cancel_request for its pending "
        f"session/request_permission {held_id!r}"
    )


async def _liveness_reply(agent, agent_initialize_result, tmp_path, timeout):
    """Send an ordinary request and return its reply (any result or error proves the agent is
    still serving): `session/new` when `capabilities.session` is advertised, else
    `_tck/does_not_exist`."""
    if advertises_session(agent_initialize_result.result):
        req_id = await agent.send_request("session/new", {"cwd": str(tmp_path)})
    else:
        req_id = await agent.send_request("_tck/does_not_exist")
    try:
        return await agent.wait_for_response(req_id, timeout=timeout)
    except AgentTimeout:
        pytest.fail("the agent stopped answering requests after a $/cancel_request")


@pytest.mark.requirement("ACP-JSONRPC-006")
async def test_cancel_request_for_an_unknown_id_is_ignored(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-JSONRPC-006. A `$/cancel_request` naming an id the TCK never sent
    (`_tck_never_sent_request`) gets no response of any kind within `quiet_period`, and the next
    request is still answered."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        await agent.send_notification("$/cancel_request", {"requestId": _UNKNOWN_REQUEST_ID})
        reply = await first_response_within(agent, quiet_period(timeout))
        assert reply is None, f"agent replied to $/cancel_request for an unknown id: {reply.text!r}"
        await _liveness_reply(agent, agent_initialize_result, tmp_path, timeout)


@pytest.mark.requirement("ACP-CANCEL-211")
async def test_cancel_request_for_an_answered_id_is_ignored(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CANCEL-211. A `$/cancel_request` naming the connection's own, already-answered
    `initialize` gets no response (in particular no second one for that id) within
    `quiet_period`, and the next request is still answered. Needs no capability."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        init_id = next(
            entry.parsed["id"]
            for entry in agent.transcript
            if entry.direction is Direction.SENT
            and isinstance(entry.parsed, dict)
            and entry.parsed.get("method") == "initialize"
        )
        await agent.send_notification("$/cancel_request", {"requestId": init_id})
        reply = await first_response_within(agent, quiet_period(timeout))
        assert reply is None, (
            f"agent replied to $/cancel_request for its answered initialize ({init_id!r}): "
            f"{reply.text!r}"
        )
        await _liveness_reply(agent, agent_initialize_result, tmp_path, timeout)


@pytest.mark.requirement("ACP-JSONRPC-007")
@pytest.mark.capability("capabilities.session")
async def test_withdrawn_prompt_is_still_answered_exactly_once(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-JSONRPC-007. `session/prompt` (the cancel prompt) immediately followed by
    `$/cancel_request` naming it still gets exactly one response (cancellation.mdx:30,34): a
    success, or an error that is `-32800` only if no user-message update was emitted for it
    (prompt-lifecycle.mdx:350,432). Other error codes are recorded only: an agent may decline the
    cancel and send its normal response (cancellation.mdx:32). Cancellation is optional, so a
    prompt still unanswered after `--timeout` is not failed yet: the TCK sends `session/cancel`,
    which also covers a prompt not yet inserted (prompt-lifecycle.mdx:423), and FAILs only if it
    stays unanswered after that. Either way no race SKIP is needed: every outcome is judged."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        prompt_id = await agent.send_request(
            "session/prompt",
            {"sessionId": session_id, "prompt": [{"type": "text", "text": cancel_prompt_text}]},
        )
        await agent.send_notification("$/cancel_request", {"requestId": prompt_id})

        def _answers_prompt(entry) -> bool:
            return any("method" not in msg and msg.get("id") == prompt_id for msg in iter_messages(entry))

        async def _next_answer(wait: float):
            try:
                return await agent.wait_for_message(_answers_prompt, timeout=wait)
            except AgentTimeout:
                return None

        response = await _next_answer(timeout)
        nudged = response is None
        record_property("acp_tck_session_cancel_sent", nudged)
        if nudged:
            await agent.send_notification("session/cancel", {"sessionId": session_id})
            response = await _next_answer(timeout)
        assert response is not None, (
            "the session/prompt withdrawn with $/cancel_request was never answered, not even "
            "after session/cancel"
        )
        duplicate = await _next_answer(quiet_period(timeout))
        echoed = any(
            isinstance(update := _session_update(entry, session_id), dict)
            and update.get("sessionUpdate") in ("user_message", "user_message_chunk")
            for entry in agent.transcript
            if entry.direction is Direction.RECEIVED
        )
        if not nudged and "error" not in response.parsed:
            await agent.send_notification("session/cancel", {"sessionId": session_id})

    assert duplicate is None, (
        f"the withdrawn session/prompt got a second response: {duplicate.text!r} (first: "
        f"{response.text!r})"
    )
    error = response.parsed.get("error") if isinstance(response.parsed, dict) else None
    if isinstance(error, dict):
        record_property("acp_tck_withdrawn_prompt_error_code", error.get("code"))
        if error.get("code") == REQUEST_CANCELLED:
            assert not echoed, (
                "the withdrawn session/prompt was answered -32800 after its user message was "
                "inserted (a user-message update was emitted); once inserted it must succeed"
            )


@pytest.mark.requirement("ACP-CANCEL-214")
@pytest.mark.capability("capabilities.session")
async def test_cancel_answers_a_held_prompt_request_cancelled(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-214. `ACP-PROMPT-209`'s scenario: a second prompt still unanswered when
    `session/cancel` is sent was received before the cancel and not inserted, so the cancel
    covers it and the agent MUST answer it `-32800` (prompt-lifecycle.mdx:423,1471). A held
    prompt must also never be inserted later: after the `-32800`, no user-message update for a
    new message (one other than the first prompt's) may follow within `quiet_period`. A success
    after the race window FAILs; one within it, or a user-message update with its `messageId`
    before the cancel, SKIPs. SKIPs too when the second prompt was inserted right away (a success
    or its user message while the first work was active, even with the response after that
    work's idle, prompt-lifecycle.mdx:371,407) or rejected (`ACP-PROMPT-209`'s finding)."""
    timeout = agent_launch.default_timeout
    race_window = quiet_period(timeout)
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        try:
            scenario = await prompt_during_active_work(
                agent, session_id, cancel_prompt_text, timeout=timeout
            )
        except AgentTimeout:
            pytest.skip("the first prompt's turn never ended -- see ACP-CANCEL-001")
        record_property("acp_tck_second_prompt_outcome", scenario.outcome)
        if scenario.not_exercised is not None:
            pytest.skip(f"held prompt not exercised: {scenario.not_exercised}")
        if scenario.outcome == "inserted":
            pytest.skip(
                "the second prompt was inserted right away while the first prompt's work was "
                "active, not held"
            )
        if scenario.outcome == "rejected":
            pytest.skip(
                "the second prompt was rejected while the first prompt's work was active, not "
                "held -- see ACP-PROMPT-209"
            )
        response = scenario.second_response
        assert response is not None, (
            "a session/prompt held when session/cancel was sent was never answered; the cancel "
            "covers it and it must be answered -32800"
        )
        cancel_entry = agent.transcript[scenario.turn.cancelled_at_index]
        msg = response.parsed if isinstance(response.parsed, dict) else {}
        if "result" in msg:
            elapsed_ms = (response.timestamp - cancel_entry.timestamp) * 1000
            record_property("acp_tck_held_prompt_success_ms", f"{elapsed_ms:.0f}")
            if elapsed_ms < race_window * 1000:
                pytest.skip(
                    f"the held prompt succeeded {elapsed_ms:.0f} ms after session/cancel (within "
                    "the race window) -- the agent may have inserted it just before reading the "
                    "cancel"
                )
            pytest.fail(
                f"a session/prompt held when session/cancel was sent succeeded {elapsed_ms:.0f} "
                f"ms after it (inserted after the cancel); it must be answered -32800: "
                f"{response.text!r}"
            )
        error = scenario.second_error
        assert error is not None and error.get("code") == REQUEST_CANCELLED, (
            f"session/cancel answered a held session/prompt with other than a -32800 error: "
            f"{response.text!r}"
        )
        await drain_quiet(agent, race_window)
        first_message_id = scenario.turn.message_id
        inserted_later = [
            entry.text
            for entry in agent.transcript[scenario.second_response_index + 1 :]
            if entry.direction is Direction.RECEIVED
            and isinstance(update := _session_update(entry, session_id), dict)
            and update.get("sessionUpdate") in ("user_message", "user_message_chunk")
            and update.get("messageId") != first_message_id
        ]
    assert not inserted_later, (
        f"after answering the held session/prompt -32800 the agent inserted a new user message: "
        f"{inserted_later[0]!r}"
    )


async def _prompt_after_cancel(agent_launch, tmp_path, cancel_prompt_text, record_property):
    """Run `prompt_after_cancel` and SKIP unless the cancel landed on active work. Returns the
    agent (closed) and the scenario."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        try:
            scenario = await prompt_after_cancel(agent, session_id, cancel_prompt_text, timeout=timeout)
        except AgentTimeout:
            pytest.skip("the first prompt's turn never ended -- see ACP-CANCEL-001")
    record_property("acp_tck_cancel_idle_before_prompt_sent", scenario.idle_before_b_sent)
    if scenario.not_exercised is not None:
        pytest.skip(f"cancellation not exercised: {scenario.not_exercised}")
    if scenario.cancelled_idle_index is None:
        skip_if_turn_end_race_not_exercised(
            agent,
            scenario.turn,
            record_property,
            race_window=quiet_period(timeout),
            trigger_at_index=scenario.cancel_index,
            trigger_method="session/cancel",
            verb="cancellation",
            property_prefix="cancel",
        )
    return agent, scenario


def _idles_between(agent, session_id, start: int, end: int) -> list[tuple[int, dict]]:
    """`(index, update)` of every idle `state_update` for `session_id` read strictly between
    transcript indices `start` and `end`."""
    found = []
    for index in range(start + 1, end):
        entry = agent.transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for msg in iter_messages(entry):
            update = session_state_update(msg, session_id)
            if update is not None and update.get("state") == "idle":
                found.append((index, update))
    return found


@pytest.mark.requirement("ACP-CANCEL-216")
@pytest.mark.capability("capabilities.session")
async def test_prompt_after_cancel_is_neither_cancelled_nor_rejected(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-216. `session/cancel` and a second prompt B are written back to back while the
    first prompt's work is active. A prompt received after `session/cancel` is not cancelled by it,
    and the agent MUST NOT reject it only because cancellation is in progress; it may hold B with
    its response pending (prompt-lifecycle.mdx:1471,1487). So B gets a success: `-32800` or any
    other error FAILs, and so does no answer within `--timeout` once the cancelled idle came. With
    no cancelled idle, an unanswered B SKIPs: it may still be held. Whether the cancelled idle was
    read before B was written (then "in progress" was not exercised) is recorded."""
    _, scenario = await _prompt_after_cancel(agent_launch, tmp_path, cancel_prompt_text, record_property)
    response = scenario.b_response
    if response is None:
        if scenario.cancelled_idle_index is None:
            pytest.skip(
                "the prompt sent after session/cancel was not answered, and no cancelled idle "
                "arrived: it may still be held while cancellation is in progress -- see "
                "ACP-CANCEL-001"
            )
        pytest.fail(
            "the prompt sent right after session/cancel was never answered, although the "
            "cancelled idle had arrived; it is not covered by the cancel and must succeed"
        )
    error = scenario.b_error
    if error is not None:
        if error.get("code") == REQUEST_CANCELLED:
            pytest.fail(
                "the prompt sent right after session/cancel was answered -32800: a prompt "
                f"received after session/cancel is not cancelled by it: {response.text!r}"
            )
        pytest.fail(
            "the prompt sent right after session/cancel was rejected; it must not be rejected "
            f"because cancellation is in progress: {response.text!r}"
        )
    msg = response.parsed if isinstance(response.parsed, dict) else {}
    assert "result" in msg, (
        f"the prompt sent right after session/cancel got no success result: {response.text!r}"
    )


@pytest.mark.requirement("ACP-CANCEL-215")
@pytest.mark.capability("capabilities.session")
async def test_prompt_after_cancel_does_not_end_before_the_cancelled_idle(
    agent_launch, tmp_path, cancel_prompt_text, record_property
):
    """ACP-CANCEL-215. The `ACP-CANCEL-216` scenario: the agent MUST send the cancelled idle before
    starting new foreground work (prompt-lifecycle.mdx:1487; cancellation.mdx:53-54), so B's turn
    cannot end first. FAILs on an idle that is not `cancelled`, read after B's write and before
    the first cancelled idle. Such an idle followed by a cancelled one is a defect either way: B's
    turn ended first, or the first prompt ended on its own and the cancel was then applied to B,
    which it does not cover (prompt-lifecycle.mdx:1471). With no cancelled idle at all, B's turn ending after the
    first prompt's own idle FAILs too (`ACP-CANCEL-001` judges that idle). Messages and states
    between B's insertion and the cancelled idle are not judged. SKIPs unless B was accepted, or
    when B's turn did not end and no cancelled idle came."""
    agent, scenario = await _prompt_after_cancel(
        agent_launch, tmp_path, cancel_prompt_text, record_property
    )
    if scenario.b_response is None or scenario.b_error is not None:
        pytest.skip("the prompt sent after session/cancel was not accepted -- see ACP-CANCEL-216")
    session_id = scenario.turn.session_id
    cancelled_index = scenario.cancelled_idle_index
    if cancelled_index is not None:
        early = [
            (index, update)
            for index, update in _idles_between(agent, session_id, scenario.b_sent_index, cancelled_index)
            if update.get("stopReason") != "cancelled"
        ]
        assert not early, (
            f"an idle with stopReason {early[0][1].get('stopReason')!r} arrived after the prompt "
            "sent right after session/cancel and before the cancelled idle: foreground work ended "
            "before cancellation was confirmed. The cancelled idle must come before new "
            f"foreground work starts: {agent.transcript[early[0][0]].text!r}"
        )
        return
    if scenario.turn.idle_update is None or scenario.b_end_index is None:
        pytest.skip(
            "no cancelled idle arrived and the prompt sent after session/cancel did not end a "
            "turn of its own -- see ACP-CANCEL-001"
        )
    pytest.fail(
        "the turn of the prompt sent right after session/cancel ended, and no cancelled idle "
        f"came first (the first prompt ended with stopReason {scenario.turn.stop_reason!r}): "
        f"{agent.transcript[scenario.b_end_index].text!r}"
    )


def _session_update(entry, session_id):
    """The `update` of a `session/update` for `session_id` carried by `entry`, else `None`."""
    for msg in iter_messages(entry):
        params = msg.get("params")
        if (
            msg.get("method") == "session/update"
            and isinstance(params, dict)
            and params.get("sessionId") == session_id
            and isinstance(params.get("update"), dict)
        ):
            return params["update"]
    return None


@pytest.mark.requirement("ACP-INFO-CANCEL-201")
@pytest.mark.capability("capabilities.session")
async def test_cancel_with_no_foreground_work_behaviour(agent_launch, tmp_path, record_property):
    """ACP-INFO-CANCEL-201 (INFORMATIONAL). `session/cancel` for an active session with no prompt
    in flight (no additional idle update is required), then for a session closed on this connection
    and for a never-created `_tck_never_created_session` (the agent ignores both,
    session-setup.mdx:52): records whether the agent replies, stays silent, or exits. Never
    asserts."""
    timeout = agent_launch.default_timeout
    quiet = quiet_period(timeout)

    async def _probe(agent, session_id) -> str:
        await agent.send_notification("session/cancel", {"sessionId": session_id})
        return await probe_behaviour(
            agent.wait_for_message(is_response_line, timeout=quiet),
            lambda entry: f"sent a response-shaped message: {entry.text!r}",
        )

    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        behaviour = await _probe(agent, session_id)
        record_property("behaviour", behaviour)
        if behaviour.startswith("agent exited"):
            return
        closed_id = await new_session(agent, tmp_path, timeout=timeout)
        try:
            closed = await close_session(agent, closed_id, timeout=timeout, skip_on_auth=False)
        except AgentTimeout:
            closed = None
        if closed is not None and isinstance(closed.parsed, dict) and "result" in closed.parsed:
            closed_behaviour = await _probe(agent, closed_id)
        else:
            closed_behaviour = "not probed: session/close did not succeed"
        record_property("behaviour_closed_session", closed_behaviour)
        if closed_behaviour.startswith("agent exited"):
            return
        record_property(
            "behaviour_never_created_session", await _probe(agent, _NEVER_CREATED_SESSION_ID)
        )
