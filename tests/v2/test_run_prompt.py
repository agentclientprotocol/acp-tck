"""Unit tests for `tck.v2.conformance._helpers.run_prompt`'s turn-end predicate and permission
handling, driven against a tiny scripted stdio agent.

The script replays a JSON plan once it reads `session/prompt`: each step is a message to write
(`"$ID"` stands for the prompt's request id, `"$ID2"` for the id of a later `session/prompt`
read by `wait_method`), `{"sleep": s}`, `{"wait_method": m}` (read until a message with that
method arrives) or `{"wait_id": i}` (read until the response to `i`). `"pre"` steps are written
at startup, before any prompt.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from tck.common.harness import AgentLaunch, AgentProcess, AgentTimeout, Direction
from tck.common.plugin import _TEST_PROPERTIES
from tck.v2.conformance._child_cancel import drive_child_cancel, stopped_requests_kept
from tck.v2.conformance._helpers import (
    ChildPermissionHold,
    PERMISSION_ERROR_CODE,
    STALE_OPTION_UNAVAILABLE,
    UNKNOWN_PERMISSION_OPTION_ID,
    UNKNOWN_PERMISSION_OUTCOME,
    background_keys,
    permission_outcome,
    permission_reply,
    prompt_after_cancel,
    new_session,
    v2_only_agent,
    prompt_during_active_work,
    run_prompt,
    session_events,
    tool_call_report,
)

_SCRIPT = r"""
import json, sys, time
plan = json.loads(sys.argv[1])
def out(m):
    sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
def read_until(pred):
    for line in sys.stdin:
        m = json.loads(line)
        if pred(m):
            return m
    sys.exit(0)
for step in plan.get("pre", []):
    out(step)
prompt = read_until(lambda m: m.get("method") == "session/prompt")
second = None
for step in plan["steps"]:
    if "sleep" in step:
        time.sleep(step["sleep"])
    elif "wait_method" in step:
        m = read_until(lambda m, w=step["wait_method"]: m.get("method") == w)
        if m.get("method") == "session/prompt":
            second = m
    elif "wait_id" in step:
        read_until(lambda m, w=step["wait_id"]: "method" not in m and m.get("id") == w)
    else:
        text = json.dumps(step).replace('"$ID"', json.dumps(prompt["id"]))
        if second is not None:
            text = text.replace('"$ID2"', json.dumps(second["id"]))
        out(json.loads(text))
for line in sys.stdin:
    pass
"""

_SESSION = "s1"
_RESPONSE = {"jsonrpc": "2.0", "id": "$ID", "result": {"messageId": "m1"}}
_ERROR = {"jsonrpc": "2.0", "id": "$ID", "error": {"code": -32603, "message": "boom"}}


def _update(update: dict[str, Any], session_id: str = _SESSION) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "method": "session/update",
        "params": {"sessionId": session_id, "update": update},
    }


def _state(state: str, session_id: str = _SESSION, **extra: Any) -> dict[str, Any]:
    return _update({"sessionUpdate": "state_update", "state": state, **extra}, session_id)


def _drive(steps: list[dict[str, Any]], *, pre: list[dict[str, Any]] | None = None, **kwargs: Any):
    async def go():
        plan = json.dumps({"pre": pre or [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            for _ in pre or []:
                await agent.read_line(timeout=2.0)
            turn = await run_prompt(
                agent, _SESSION, [{"type": "text", "text": "hi"}], timeout=3.0, **kwargs
            )
            return agent, turn

    return asyncio.run(go())


def test_stale_idle_snapshot_before_running_does_not_end_the_turn():
    _, turn = _drive(
        [_RESPONSE, _state("idle", stopReason="end_turn"), {"sleep": 0.2}, _state("running"),
         _state("idle", stopReason="max_tokens")]
    )
    assert turn.terminated_by == "idle"
    assert turn.stop_reason == "max_tokens"
    assert [update["state"] for _, update in turn.states] == ["idle", "running", "idle"]


def test_idle_after_requires_action_ends_the_turn_without_a_stop_reason():
    _, turn = _drive([_RESPONSE, _state("requires_action"), _state("idle")])
    assert turn.terminated_by == "idle"
    assert turn.stop_reason is None
    assert turn.active_seen and turn.requires_action_seen


def test_error_response_after_active_work_waits_for_the_idle():
    _, turn = _drive(
        [_state("running"), _ERROR, {"sleep": 0.3}, _state("idle", stopReason="error")]
    )
    assert "error" in turn.response_entry.parsed
    assert turn.terminated_by == "idle"
    assert turn.stop_reason == "error"


def test_error_response_without_active_work_ends_the_turn():
    _, turn = _drive([_ERROR])
    assert turn.terminated_by == "error"
    assert turn.idle_update is None


def test_stop_reason_idle_without_active_state_is_the_confirmed_fallback():
    _, turn = _drive([_RESPONSE, _state("idle", stopReason="end_turn")])
    assert turn.terminated_by == "idle_without_active"
    assert turn.stop_reason == "end_turn"
    assert not turn.active_seen


def test_unknown_state_is_not_active():
    _, turn = _drive([_RESPONSE, _state("unknown"), _state("idle", stopReason="end_turn")])
    assert turn.terminated_by == "idle_without_active"


def test_child_session_states_do_not_end_the_parent_turn():
    _, turn = _drive(
        [_RESPONSE, _state("running"), _state("running", "child"),
         _state("idle", "child", stopReason="end_turn"), {"sleep": 0.2},
         _state("idle", stopReason="refusal")]
    )
    assert turn.stop_reason == "refusal"
    assert [update["state"] for _, update in turn.states] == ["running", "idle"]


def test_last_known_active_state_seeds_the_turn():
    _, turn = _drive([_RESPONSE, _state("idle")], pre=[_state("running")])
    assert turn.terminated_by == "idle"
    assert turn.active_seen


def test_idle_before_the_response_still_ends_the_turn():
    _, turn = _drive([_state("running"), _state("idle", stopReason="end_turn"), _RESPONSE])
    assert turn.terminated_by == "idle"
    assert turn.stop_reason == "end_turn"
    assert turn.idle_index < turn.response_index


def test_active_state_after_the_response_voids_an_idle_read_before_it():
    """The first idle may end earlier work (a held prompt waits for it), so it is only a
    candidate until `quiet_period` passes after the response."""
    _, turn = _drive(
        [_state("running"), _state("idle", stopReason="end_turn"), _RESPONSE, {"sleep": 0.1},
         _state("running"), _state("idle", stopReason="max_tokens")]
    )
    assert turn.terminated_by == "idle"
    assert turn.stop_reason == "max_tokens"
    assert turn.idle_index > turn.response_index


def test_repeated_idle_snapshot_keeps_the_early_idle_candidate():
    _, turn = _drive(
        [_state("running"), _state("idle", stopReason="end_turn"), _RESPONSE,
         _state("idle", stopReason="max_tokens")]
    )
    assert turn.stop_reason == "end_turn"
    assert turn.idle_index < turn.response_index


def test_error_response_after_an_early_idle_ends_the_turn_with_that_idle():
    _, turn = _drive([_state("running"), _state("idle", stopReason="error"), _ERROR])
    assert turn.terminated_by == "idle"
    assert turn.stop_reason == "error"


def _drive_with_action(steps: list[dict[str, Any]], **kwargs: Any):
    """`_drive`, with `on_action` sending a `_tck/second` request with id `"b1"`."""

    async def go():
        plan = json.dumps({"pre": [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:

            async def _action():
                return await agent.send_request("_tck/second", id="b1")

            turn = await run_prompt(
                agent, _SESSION, [{"type": "text", "text": "hi"}], timeout=3.0,
                on_action=_action, **kwargs,
            )
            return agent, turn

    return asyncio.run(go())


_ACTION_RESPONSE = {"jsonrpc": "2.0", "id": "b1", "result": {}}


def _sent_at(agent, index: int | None) -> float:
    assert index is not None
    return agent.transcript[index].timestamp


def test_delayed_cancel_follows_the_action_response_without_waiting_out_the_delay():
    agent, turn = _drive_with_action(
        [_RESPONSE, _state("running"), {"wait_method": "_tck/second"}, _ACTION_RESPONSE,
         {"wait_method": "session/cancel"}, _state("idle", stopReason="cancelled")],
        on_cancel=True,
        cancel_after_action=2.0,
    )
    action_index = agent.transcript.index(turn.action_response)
    assert turn.action_sent_at_index < action_index < turn.cancelled_at_index < turn.idle_index
    assert _sent_at(agent, turn.cancelled_at_index) - _sent_at(agent, turn.action_sent_at_index) < 1.0
    assert turn.state_at_cancel == "running"
    assert turn.stop_reason == "cancelled"


def test_delayed_cancel_is_sent_once_the_delay_passes_without_an_action_response():
    agent, turn = _drive_with_action(
        [_RESPONSE, _state("running"), {"wait_method": "_tck/second"},
         {"wait_method": "session/cancel"}, _state("idle", stopReason="cancelled")],
        on_cancel=True,
        cancel_after_action=0.3,
    )
    assert turn.action_response is None
    elapsed = _sent_at(agent, turn.cancelled_at_index) - _sent_at(agent, turn.action_sent_at_index)
    assert elapsed >= 0.3
    assert turn.stop_reason == "cancelled"


def test_delayed_cancel_is_not_sent_when_the_turn_ends_first():
    agent, turn = _drive_with_action(
        [_RESPONSE, _state("running"), {"wait_method": "_tck/second"},
         _state("idle", stopReason="end_turn")],
        on_cancel=True,
        cancel_after_action=1.0,
    )
    assert turn.cancelled_at_index is None
    assert turn.stop_reason == "end_turn"
    assert not any(
        entry.direction is Direction.SENT and entry.parsed.get("method") == "session/cancel"
        for entry in agent.transcript
    )


def test_permission_before_the_delayed_cancel_is_answered_per_policy():
    agent, _ = _drive_with_action(
        [_RESPONSE, _state("running"), {"wait_method": "_tck/second"},
         _permission_request([{"optionId": "yes", "name": "Yes", "kind": "allow_once"}]),
         {"wait_id": "perm-1"}, _state("idle", stopReason="end_turn")],
        on_cancel=True,
        cancel_after_action=2.0,
    )
    _, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "selected", "optionId": "yes"}


def _scenario(steps: list[dict[str, Any]]):
    async def go():
        plan = json.dumps({"pre": [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            return await prompt_during_active_work(agent, _SESSION, "work", timeout=3.0)

    return asyncio.run(go())


_SECOND_OK = {"jsonrpc": "2.0", "id": "$ID2", "result": {"messageId": "m2"}}
_SECOND_CANCELLED = {"jsonrpc": "2.0", "id": "$ID2", "error": {"code": -32800, "message": "x"}}
_SECOND_BUSY = {"jsonrpc": "2.0", "id": "$ID2", "error": {"code": -32603, "message": "busy"}}
_UNTIL_SECOND = [_RESPONSE, _state("running"), {"wait_method": "session/prompt"}]
_CANCELLED_IDLE = _state("idle", stopReason="cancelled")


def test_second_prompt_answered_during_active_work_is_inserted():
    scenario = _scenario(
        [*_UNTIL_SECOND, _SECOND_OK, {"wait_method": "session/cancel"}, _CANCELLED_IDLE]
    )
    assert (scenario.outcome, scenario.not_exercised) == ("inserted", None)


def test_second_prompt_errored_during_active_work_is_rejected():
    scenario = _scenario(
        [*_UNTIL_SECOND, _SECOND_BUSY, {"wait_method": "session/cancel"}, _CANCELLED_IDLE]
    )
    assert (scenario.outcome, scenario.not_exercised) == ("rejected", None)
    assert scenario.second_error["code"] == -32603


def test_second_prompt_unanswered_at_the_cancel_is_held():
    scenario = _scenario(
        [*_UNTIL_SECOND, {"wait_method": "session/cancel"}, _SECOND_CANCELLED, _CANCELLED_IDLE]
    )
    assert (scenario.outcome, scenario.not_exercised) == ("held", None)
    assert scenario.second_response_index > scenario.turn.cancelled_at_index


def test_held_prompt_answered_after_the_cancelled_idle_is_still_captured():
    scenario = _scenario(
        [*_UNTIL_SECOND, {"wait_method": "session/cancel"}, _CANCELLED_IDLE, {"sleep": 0.3},
         _SECOND_CANCELLED]
    )
    assert scenario.outcome == "held"
    assert scenario.second_error["code"] == -32800


def test_first_turn_ending_on_its_own_before_the_second_answer_is_not_exercised():
    """The idle may already have been in the pipe when the second prompt was sent."""
    chunk = _update(
        {"sessionUpdate": "agent_message_chunk", "messageId": "a1",
         "content": {"type": "text", "text": "ok"}}
    )
    scenario = _scenario(
        [_RESPONSE, _state("running"), chunk, _state("idle", stopReason="end_turn"),
         {"wait_method": "session/prompt"}, _SECOND_OK]
    )
    assert scenario.outcome is None
    assert scenario.turn.cancelled_at_index is None
    assert "ended on its own" in scenario.not_exercised


_SECOND_ECHO = _update({"sessionUpdate": "user_message", "messageId": "m2", "content": []})
_SECOND_CHUNK = _update(
    {"sessionUpdate": "agent_message_chunk", "messageId": "a2",
     "content": {"type": "text", "text": "ok"}}
)
_END_TURN_IDLE = _state("idle", stopReason="end_turn")


def test_second_prompt_echoed_before_the_idle_is_inserted_though_answered_after_it():
    """Its user message proves insertion before the work ended (prompt-lifecycle.mdx:371); the
    response may follow the idle (prompt-lifecycle.mdx:407)."""
    scenario = _scenario(
        [*_UNTIL_SECOND, _SECOND_ECHO, _SECOND_CHUNK, _END_TURN_IDLE, _SECOND_OK]
    )
    assert (scenario.outcome, scenario.not_exercised) == ("inserted", None)
    assert scenario.turn.cancelled_at_index is None
    assert scenario.second_response_index > scenario.turn.idle_index


def test_second_prompt_echoed_only_after_the_idle_is_not_exercised():
    scenario = _scenario(
        [*_UNTIL_SECOND, _SECOND_CHUNK, _END_TURN_IDLE, _SECOND_ECHO, _SECOND_OK]
    )
    assert scenario.outcome is None
    assert "ended on its own" in scenario.not_exercised


def test_echo_of_another_message_does_not_count_as_insertion():
    other_echo = _update({"sessionUpdate": "user_message", "messageId": "m9", "content": []})
    scenario = _scenario([*_UNTIL_SECOND, other_echo, _END_TURN_IDLE, _SECOND_OK])
    assert scenario.outcome is None
    assert "ended on its own" in scenario.not_exercised


def test_error_after_the_idle_stays_not_exercised():
    """An error has no user message to date it: rejecting after the work ended is allowed."""
    scenario = _scenario([*_UNTIL_SECOND, _SECOND_CHUNK, _END_TURN_IDLE, _SECOND_BUSY])
    assert scenario.outcome is None
    assert "ended on its own" in scenario.not_exercised


def test_second_prompt_echoed_before_the_cancel_is_inserted_not_held():
    scenario = _scenario(
        [*_UNTIL_SECOND, _SECOND_ECHO, {"wait_method": "session/cancel"}, _SECOND_OK,
         _CANCELLED_IDLE]
    )
    assert (scenario.outcome, scenario.not_exercised) == ("inserted", None)
    assert scenario.second_response_index > scenario.turn.cancelled_at_index


def test_second_prompt_sent_without_an_active_state_is_not_exercised():
    scenario = _scenario(
        [_RESPONSE, {"wait_method": "session/prompt"}, _SECOND_OK,
         {"wait_method": "session/cancel"}, _state("idle", stopReason="end_turn")]
    )
    assert scenario.outcome is None
    assert "not running/requires_action" in scenario.not_exercised


def _sent_answer(agent, request_id: str) -> tuple[int, dict[str, Any]]:
    for index, entry in enumerate(agent.transcript):
        msg = entry.parsed
        if entry.direction is Direction.SENT and isinstance(msg, dict) and msg.get("id") == request_id:
            return index, msg
    raise AssertionError(f"no answer sent for {request_id!r}")


def _permission_request(options: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": "perm-1",
        "method": "session/request_permission",
        "params": {"sessionId": _SESSION, "title": "ok?", "options": options},
    }


def test_permission_answer_falls_back_to_allow_always_when_no_allow_once():
    options = [
        {"optionId": "no", "name": "No", "kind": "reject_once"},
        {"optionId": "yes", "name": "Yes", "kind": "allow_always"},
    ]
    agent, _ = _drive(
        [_RESPONSE, _state("running"), _permission_request(options), {"wait_id": "perm-1"},
         _state("idle", stopReason="end_turn")]
    )
    _, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "selected", "optionId": "yes"}


_HELD_PREFIX = [_RESPONSE, _state("running"), _state("requires_action")]
_CANCEL_REQUEST = {"jsonrpc": "2.0", "method": "$/cancel_request", "params": {"requestId": "perm-1"}}
_ALLOW_ONCE = [{"optionId": "yes", "name": "Yes", "kind": "allow_once"}]


def _hold(steps: list[dict[str, Any]]):
    return _drive(
        [*_HELD_PREFIX, _permission_request(_ALLOW_ONCE), {"wait_method": "session/cancel"}, *steps],
        on_cancel=True,
        hold_permission=True,
    )


def test_hold_permission_leaves_the_request_unanswered_until_the_turn_ends():
    agent, turn = _hold([_state("idle", stopReason="cancelled")])
    assert turn.held_permission is not None
    assert turn.state_at_cancel == "requires_action"
    assert turn.stop_reason == "cancelled"
    assert turn.held_answered_on == "turn_end"
    assert turn.held_cancel_request_index is None
    answer_index, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "cancelled"}
    assert turn.cancelled_at_index < turn.idle_index < answer_index


def test_hold_permission_answers_a_withdrawn_request_cancelled():
    agent, turn = _hold(
        [_CANCEL_REQUEST, {"wait_id": "perm-1"}, _state("idle", stopReason="cancelled")]
    )
    assert turn.held_answered_on == "cancel_request"
    answer_index, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "cancelled"}
    assert turn.cancelled_at_index < turn.held_cancel_request_index < answer_index < turn.idle_index


def test_hold_permission_sees_a_withdrawal_that_follows_the_idle():
    _, turn = _hold([_state("idle", stopReason="cancelled"), {"sleep": 0.1}, _CANCEL_REQUEST])
    assert turn.held_answered_on == "cancel_request"
    assert turn.held_cancel_request_index > turn.idle_index


def test_hold_permission_answers_at_the_deadline_and_records_it():
    agent, turn = _hold([{"wait_id": "perm-1"}, _state("idle", stopReason="cancelled")])
    assert turn.held_answered_on == "timeout"
    assert turn.stop_reason == "cancelled"
    answer_index, _ = _sent_answer(agent, "perm-1")
    assert answer_index < turn.idle_index


def test_hold_permission_ignores_a_withdrawal_after_answering_at_the_deadline():
    _, turn = _hold([{"wait_id": "perm-1"}, _CANCEL_REQUEST, _state("idle", stopReason="cancelled")])
    assert turn.held_answered_on == "timeout"
    assert turn.held_cancel_request_index is None


def test_hold_permission_holds_a_request_sent_before_requires_action():
    """The diagram order (prompt-lifecycle.mdx:260-261): the request is held while the session
    is still `running`."""
    agent, turn = _drive(
        [_RESPONSE, _state("running"), _permission_request(_ALLOW_ONCE), _state("requires_action"),
         {"wait_method": "session/cancel"}, _CANCEL_REQUEST, {"wait_id": "perm-1"},
         _state("idle", stopReason="cancelled")],
        on_cancel=True,
        hold_permission=True,
    )
    assert turn.held_permission is not None
    assert turn.state_at_cancel == "running"
    assert turn.held_answered_on == "cancel_request"
    assert turn.stop_reason == "cancelled"


def test_hold_permission_times_out_when_the_turn_never_ends_even_once_answered():
    with pytest.raises(AgentTimeout, match="not even after its held session/request_permission"):
        _hold([{"wait_id": "perm-1"}])


def _opts(*kinds: str) -> list[dict[str, Any]]:
    return [{"optionId": f"id-{i}-{kind}", "name": kind, "kind": kind} for i, kind in enumerate(kinds)]


def _selected(option_id: Any) -> dict[str, Any]:
    return {"outcome": "selected", "optionId": option_id}


def test_allow_picks_allow_once_regardless_of_position():
    outcome, note = permission_outcome(
        _opts("allow_always", "reject_once", "allow_once"), "allow"
    )
    assert outcome == _selected("id-2-allow_once")
    assert note is None


def test_allow_falls_back_to_allow_always_and_says_so():
    outcome, note = permission_outcome(_opts("reject_once", "allow_always"), "allow")
    assert outcome == _selected("id-1-allow_always")
    assert note == "allow_always selected (allow_once not offered)"


_NO_ALLOW_NOTE = "agent offered no allow_once, allow_always or reject_once option"


def test_allow_without_any_allow_option_falls_back_to_reject_once_never_reject_always():
    outcome, note = permission_outcome(_opts("reject_always", "reject_once"), "allow")
    assert outcome == _selected("id-1-reject_once")
    assert note == "reject_once selected (no allow option offered)"


def test_allow_never_selects_reject_always_or_an_unknown_kind():
    for kinds in (("reject_always",), ("reject_always", "_tck_custom_kind"), ()):
        outcome, note = permission_outcome(_opts(*kinds), "allow")
        assert outcome == {"outcome": "cancelled"}
        assert note == _NO_ALLOW_NOTE


def test_unknown_outcome_answers_an_underscore_prefixed_custom_outcome():
    outcome, note = permission_outcome(_opts("allow_once"), "unknown_outcome")
    assert outcome == {"outcome": UNKNOWN_PERMISSION_OUTCOME}
    assert UNKNOWN_PERMISSION_OUTCOME.startswith("_")
    assert UNKNOWN_PERMISSION_OUTCOME not in {"selected", "cancelled"}
    assert note is None


def test_reject_once_picks_reject_once_regardless_of_position():
    outcome, note = permission_outcome(_opts("allow_once", "reject_always", "reject_once"), "reject_once")
    assert outcome == _selected("id-2-reject_once")
    assert note is None


def test_reject_once_never_falls_back_to_another_option_kind():
    for kinds in (("allow_once", "reject_always"), ("allow_once", "allow_always"), ()):
        outcome, note = permission_outcome(_opts(*kinds), "reject_once")
        assert outcome == {"outcome": "cancelled"}
        assert note == "agent offered no reject_once option"


def test_unknown_option_selects_an_unoffered_underscore_prefixed_id():
    options = _opts("allow_once", "reject_once")
    outcome, note = permission_outcome(options, "unknown_option")
    assert outcome == _selected(UNKNOWN_PERMISSION_OPTION_ID)
    assert UNKNOWN_PERMISSION_OPTION_ID.startswith("_")
    assert UNKNOWN_PERMISSION_OPTION_ID not in {o["optionId"] for o in options}
    assert note is None


def test_cancelled_policy_answers_cancelled():
    assert permission_outcome(_opts("allow_once"), "cancelled") == ({"outcome": "cancelled"}, None)


def test_malformed_or_missing_options_do_not_crash():
    assert permission_outcome(None, "allow")[0] == {"outcome": "cancelled"}
    assert permission_outcome(["junk", {"kind": "allow_once", "optionId": "x"}], "allow") == (
        _selected("x"),
        None,
    )
    assert permission_outcome([], "reject_once")[0] == {"outcome": "cancelled"}


def _assert_answered(agent, request_id: str, outcome: dict[str, Any]) -> None:
    _, answer = _sent_answer(agent, request_id)
    assert answer["result"]["outcome"] == outcome


def _recording(**kwargs: Any):
    """Run `_drive` with a per-test property list in scope; returns (agent, turn, properties)."""
    props: list[tuple[str, object]] = []
    token = _TEST_PROPERTIES.set(props)
    try:
        agent, turn = _drive(**kwargs)
    finally:
        _TEST_PROPERTIES.reset(token)
    return agent, turn, props


def test_default_policy_selects_allow_once_not_the_first_option():
    options = [
        {"optionId": "always", "name": "Always", "kind": "allow_always"},
        {"optionId": "once", "name": "Once", "kind": "allow_once"},
    ]
    agent, turn, props = _recording(steps=_permission_steps(options))
    _assert_answered(agent, "perm-1", {"outcome": "selected", "optionId": "once"})
    assert turn.permission_fallbacks == []
    assert props == []


def test_allow_always_fallback_is_recorded_on_the_turn_and_the_report_property():
    options = [
        {"optionId": "no", "name": "No", "kind": "reject_once"},
        {"optionId": "always", "name": "Always", "kind": "allow_always"},
    ]
    agent, turn, props = _recording(steps=_permission_steps(options))
    _assert_answered(agent, "perm-1", {"outcome": "selected", "optionId": "always"})
    note = "allow_always selected (allow_once not offered)"
    assert turn.permission_fallbacks == [note]
    assert props == [("acp_tck_permission_fallback", note)]


def test_reject_once_policy_selects_the_reject_option():
    options = [
        {"optionId": "yes", "name": "Yes", "kind": "allow_once"},
        {"optionId": "no", "name": "No", "kind": "reject_once"},
    ]
    agent, _, _ = _recording(steps=_permission_steps(options), permission="reject_once")
    _assert_answered(agent, "perm-1", {"outcome": "selected", "optionId": "no"})


def test_reject_once_without_a_reject_option_cancels_the_turn_instead_of_selecting_any_option():
    options = [
        {"optionId": "always", "name": "Always", "kind": "allow_always"},
        {"optionId": "once", "name": "Once", "kind": "allow_once"},
    ]
    agent, turn, props = _recording(
        steps=[_RESPONSE, _state("running"), _permission_request(options),
               {"wait_method": "session/cancel"}, {"wait_id": "perm-1"},
               _state("idle", stopReason="cancelled")],
        permission="reject_once",
    )
    answer_index, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "cancelled"}
    cancels = [
        i for i, e in enumerate(agent.transcript)
        if e.direction is Direction.SENT and (e.parsed or {}).get("method") == "session/cancel"
    ]
    assert len(cancels) == 1 and cancels[0] < answer_index
    assert agent.transcript[cancels[0]].parsed["params"] == {"sessionId": _SESSION}
    assert turn.cancelled_at_index == cancels[0]
    assert turn.terminated_by == "idle" and turn.stop_reason == "cancelled"
    note = "agent offered no reject_once option"
    assert turn.permission_cancels == [note]
    assert turn.permission_fallbacks == []
    assert props == [("acp_tck_permission_fallback", note)]


def _sent_cancels(agent) -> list[int]:
    return [
        i for i, e in enumerate(agent.transcript)
        if e.direction is Direction.SENT and (e.parsed or {}).get("method") == "session/cancel"
    ]


def test_allow_with_only_reject_always_cancels_the_turn_instead_of_selecting_it():
    options = [{"optionId": "never", "name": "Never", "kind": "reject_always"}]
    agent, turn, props = _recording(
        steps=[_RESPONSE, _state("running"), _permission_request(options),
               {"wait_method": "session/cancel"}, {"wait_id": "perm-1"},
               _state("idle", stopReason="cancelled")],
    )
    answer_index, answer = _sent_answer(agent, "perm-1")
    assert answer["result"]["outcome"] == {"outcome": "cancelled"}
    cancels = _sent_cancels(agent)
    assert len(cancels) == 1 and cancels[0] < answer_index
    assert turn.cancelled_at_index == cancels[0]
    assert turn.stop_reason == "cancelled"
    assert turn.permission_cancels == [_NO_ALLOW_NOTE]
    assert props == [("acp_tck_permission_fallback", _NO_ALLOW_NOTE)]


def test_background_request_the_policy_cannot_satisfy_is_declined_without_session_cancel():
    """`session/cancel` does not cover listed background work, so an unsatisfiable background
    request is only answered `cancelled`; the foreground turn goes on."""
    never = [{"optionId": "never", "name": "Never", "kind": "reject_always"}]
    request = _background_permission("bg-perm", _BG_TOOL_SUBJECT)
    request["params"]["options"] = never
    agent, turn, _ = _recording(
        steps=[_RESPONSE, _BG_RUNNING, request, {"wait_id": "bg-perm"},
               _state("idle", stopReason="end_turn", background=[])],
    )
    _assert_answered(agent, "bg-perm", {"outcome": "cancelled"})
    assert _sent_cancels(agent) == []
    assert turn.cancelled_at_index is None
    assert turn.stop_reason == "end_turn"
    assert turn.permission_cancels == []
    assert turn.permission_fallbacks == [_NO_ALLOW_NOTE]


def test_unknown_outcome_policy_answers_the_custom_outcome():
    agent, turn, _ = _recording(steps=_permission_steps(_ALLOW_ONCE), permission="unknown_outcome")
    _assert_answered(agent, "perm-1", {"outcome": UNKNOWN_PERMISSION_OUTCOME})
    assert _sent_cancels(agent) == []
    assert turn.permission_fallbacks == [] and turn.permission_cancels == []


def test_unhashable_background_type_or_state_does_not_crash_run_prompt():
    """Agent input never crashes the driver: a list-valued `type` or `state` is just not a
    known item or active state."""
    assert background_keys({"background": [{"type": ["tool_call"], "toolCallId": "x"}]}) == set()
    _, turn = _drive(
        [_RESPONSE, _state("running", background=[{"type": ["tool_call"], "toolCallId": "x"}]),
         _update({"sessionUpdate": "state_update", "state": ["running"]}),
         _state("idle", stopReason="end_turn")]
    )
    assert turn.terminated_by == "idle" and turn.stop_reason == "end_turn"


def test_unknown_option_policy_selects_an_unoffered_id():
    options = [{"optionId": "yes", "name": "Yes", "kind": "allow_once"}]
    agent, _, _ = _recording(steps=_permission_steps(options), permission="unknown_option")
    _assert_answered(
        agent, "perm-1", {"outcome": "selected", "optionId": UNKNOWN_PERMISSION_OPTION_ID}
    )


def test_cancelled_policy_answers_cancelled_without_sending_session_cancel():
    options = [{"optionId": "yes", "name": "Yes", "kind": "allow_once"}]
    agent, turn, _ = _recording(steps=_permission_steps(options), permission="cancelled")
    _assert_answered(agent, "perm-1", {"outcome": "cancelled"})
    assert turn.cancelled_at_index is None
    assert not [
        e for e in agent.transcript
        if e.direction is Direction.SENT and (e.parsed or {}).get("method") == "session/cancel"
    ]


def _permission_steps(options: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [_RESPONSE, _state("running"), _permission_request(options), {"wait_id": "perm-1"},
            _state("idle", stopReason="end_turn")]


def _background_permission(request_id: str, subject: dict[str, Any]) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "session/request_permission",
        "params": {"sessionId": _SESSION, "title": "ok?", "options": _ALLOW_ONCE, "subject": subject},
    }


_BG_TOOL_SUBJECT = {"type": "tool_call", "toolCall": {"toolCallId": "bg-1"}}
_BG_RUNNING = _state("running", background=[{"type": "tool_call", "toolCallId": "bg-1"}])


def test_permission_for_listed_background_work_is_answered_normally_after_the_cancel():
    """`session/cancel` does not cover listed background work, so its permission request is
    answered per policy, while the foreground one is still answered `cancelled`."""
    agent, turn = _drive(
        [_RESPONSE, _BG_RUNNING, {"wait_method": "session/cancel"},
         _background_permission("bg-perm", _BG_TOOL_SUBJECT), {"wait_id": "bg-perm"},
         _permission_request(_ALLOW_ONCE), {"wait_id": "perm-1"},
         _state("idle", stopReason="cancelled", background=[])],
        on_cancel=True,
    )
    assert turn.cancelled_at_index is not None
    _assert_answered(agent, "bg-perm", _selected("yes"))
    _assert_answered(agent, "perm-1", {"outcome": "cancelled"})


def test_command_subject_naming_a_listed_terminal_counts_as_background_work():
    subject = {"type": "command", "command": "ls", "cwd": "/tmp", "terminalId": "term-1"}
    agent, _ = _drive(
        [_RESPONSE, _state("running", background=[{"type": "terminal", "terminalId": "term-1"}]),
         {"wait_method": "session/cancel"}, _background_permission("bg-perm", subject),
         {"wait_id": "bg-perm"}, _state("idle", stopReason="cancelled", background=[])],
        on_cancel=True,
    )
    _assert_answered(agent, "bg-perm", _selected("yes"))


def test_subject_naming_an_unlisted_item_is_still_foreground_after_the_cancel():
    """Only the latest list counts: once a snapshot drops the item (or omits the list), a
    request naming it is answered `cancelled` like any other after the cancel."""
    for later in (_state("running", background=[]), _state("running")):
        agent, _ = _drive(
            [_RESPONSE, _BG_RUNNING, later, {"wait_method": "session/cancel"},
             _background_permission("bg-perm", _BG_TOOL_SUBJECT), {"wait_id": "bg-perm"},
             _state("idle", stopReason="cancelled")],
            on_cancel=True,
        )
        _assert_answered(agent, "bg-perm", {"outcome": "cancelled"})


def test_background_permission_is_not_held_and_the_foreground_one_is():
    agent, turn = _drive(
        [_RESPONSE, _BG_RUNNING, _background_permission("bg-perm", _BG_TOOL_SUBJECT),
         {"wait_id": "bg-perm"}, _state("requires_action", background=[
             {"type": "tool_call", "toolCallId": "bg-1"}]),
         _permission_request(_ALLOW_ONCE), {"wait_method": "session/cancel"},
         _state("idle", stopReason="cancelled", background=[])],
        on_cancel=True,
        hold_permission=True,
    )
    _assert_answered(agent, "bg-perm", _selected("yes"))
    assert turn.held_permission is not None and turn.held_permission.parsed["id"] == "perm-1"
    _assert_answered(agent, "perm-1", {"outcome": "cancelled"})


def test_background_list_read_before_the_prompt_counts():
    """The latest list may come from a snapshot read before the prompt was sent."""
    agent, _ = _drive(
        [_RESPONSE, {"wait_method": "session/cancel"},
         _background_permission("bg-perm", _BG_TOOL_SUBJECT), {"wait_id": "bg-perm"},
         _state("idle", stopReason="cancelled", background=[])],
        pre=[_BG_RUNNING],
        on_cancel=True,
    )
    _assert_answered(agent, "bg-perm", _selected("yes"))


def test_session_events_merge_permission_subjects_with_updates_in_wire_order():
    """A permission request is recorded with its line index, so `session_events` can place its
    `tool_call` subject between the updates around it (tool-calls.mdx:274-277). Another
    session's traffic is left out."""
    subject = {"type": "tool_call", "toolCall": {"toolCallId": "t1", "title": "Edit"}}
    _, turn, _ = _recording(
        steps=[
            _RESPONSE,
            _state("running"),
            _update({"sessionUpdate": "tool_call_update", "toolCallId": "t0", "title": "Read"}),
            _background_permission("perm-1", subject),
            {"wait_id": "perm-1"},
            _update({"sessionUpdate": "tool_call_update", "toolCallId": "t9"}, session_id="other"),
            _update({"sessionUpdate": "tool_call_update", "toolCallId": "t1", "status": "completed"}),
            _state("idle", stopReason="end_turn"),
        ]
    )
    assert [index for index, _ in turn.permission_requests] == sorted(
        index for index, _ in turn.permission_requests
    )
    reports = [
        tool_call_report(kind, payload)
        for _, kind, payload in session_events(turn)
        if tool_call_report(kind, payload) is not None
    ]
    assert [(tool_call_id, source) for tool_call_id, source, _ in reports] == [
        ("t0", "tool_call_update"),
        ("t1", "permission subject"),
        ("t1", "tool_call_update"),
    ]


# --- session/cancel sent by a driver on the same connection, and subagent requests

_CHILD = "s1-child"


def _child_request(request_id: str, options: list[dict[str, Any]], session_id: str = _CHILD) -> dict[str, Any]:
    request = _permission_request(options)
    request["id"] = request_id
    request["params"]["sessionId"] = session_id
    return request


def _drive_cancelling(steps: list[dict[str, Any]], *cancelled: str, **kwargs: Any):
    """Like `_drive`, but a driver on the connection sends `session/cancel` for each of
    `cancelled` once the turn is under way (the plan's first message has been read)."""

    async def go():
        plan = json.dumps({"pre": [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            task = asyncio.ensure_future(
                run_prompt(agent, _SESSION, [{"type": "text", "text": "hi"}], timeout=3.0, **kwargs)
            )
            while not any(e.direction is Direction.RECEIVED for e in agent.transcript):
                await asyncio.sleep(0.01)
            for session_id in cancelled:
                await agent.send_notification("session/cancel", {"sessionId": session_id})
            return agent, await task

    return asyncio.run(go())


def test_requests_after_a_drivers_own_cancel_are_answered_cancelled_not_allowed():
    """The driver's `session/cancel` for the prompted session or for a subagent resolves that
    session's later permission requests `cancelled` (prompt-lifecycle.mdx:1477: the Client MAY
    answer a request it knows belongs to the cancelled work); a request of a session nobody
    cancelled is still answered per the policy."""
    steps = [
        _RESPONSE,
        _state("running"),
        {"wait_method": "session/cancel"},
        {"wait_method": "session/cancel"},
        _permission_request(_ALLOW_ONCE),
        _child_request("perm-child", _ALLOW_ONCE),
        _child_request("perm-other", _ALLOW_ONCE, "s1-other"),
        {"wait_id": "perm-1"},
        {"wait_id": "perm-child"},
        {"wait_id": "perm-other"},
        _state("idle", stopReason="cancelled"),
    ]
    agent, turn = _drive_cancelling(steps, _SESSION, _CHILD)
    _assert_answered(agent, "perm-1", {"outcome": "cancelled"})
    _assert_answered(agent, "perm-child", {"outcome": "cancelled"})
    _assert_answered(agent, "perm-other", _selected("yes"))
    assert turn.cancelled_at_index is None  # the turn itself sent no cancel
    assert turn.stop_reason == "cancelled"


def test_an_earlier_turns_cancel_does_not_cancel_a_later_turns_requests():
    async def go():
        plan = json.dumps({"pre": [], "steps": _permission_steps(_ALLOW_ONCE)})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            await agent.send_notification("session/cancel", {"sessionId": _SESSION})
            turn = await run_prompt(agent, _SESSION, [{"type": "text", "text": "hi"}], timeout=3.0)
            return agent, turn

    agent, _ = asyncio.run(go())
    _assert_answered(agent, "perm-1", _selected("yes"))


def test_a_subagents_unsatisfiable_request_is_declined_without_any_session_cancel():
    """No option fits the policy and the request is a subagent's. A client MUST NOT cancel a
    subagent that does not advertise `capabilities.cancel` and the TCK does not track which do,
    and cancelling the prompted session would end this turn: only the request is answered
    `cancelled`."""
    never = [{"optionId": "never", "name": "Never", "kind": "reject_always"}]
    agent, turn, _ = _recording(
        steps=[_RESPONSE, _state("running"), _child_request("perm-child", never),
               {"wait_id": "perm-child"}, _state("idle", stopReason="end_turn")],
    )
    _assert_answered(agent, "perm-child", {"outcome": "cancelled"})
    assert _sent_cancels(agent) == []
    assert turn.cancelled_at_index is None
    assert turn.permission_cancels == []
    assert turn.permission_fallbacks == [f"{_NO_ALLOW_NOTE}; answered cancelled for session {_CHILD!r}"]
    assert turn.stop_reason == "end_turn"


# --- holding other sessions' permission requests (`hold_children`) ---

_CHILD_WITHDRAWAL = {"jsonrpc": "2.0", "method": "$/cancel_request", "params": {"requestId": "perm-child"}}


def test_hold_children_answers_a_withdrawn_child_request_cancelled():
    hold = ChildPermissionHold()
    agent, turn = _drive(
        [_RESPONSE, _state("running"), _child_request("perm-child", _ALLOW_ONCE), {"sleep": 0.1},
         _CHILD_WITHDRAWAL, {"wait_id": "perm-child"}, _state("idle", stopReason="end_turn")],
        hold_children=hold,
    )
    (held,) = hold.requests
    assert (held.session_id, held.request_id, held.answered_on) == (_CHILD, "perm-child", "cancel_request")
    answer_index, answer = _sent_answer(agent, "perm-child")
    assert answer["result"]["outcome"] == {"outcome": "cancelled"}
    assert held.index < held.withdrawn_at < held.answered_at == answer_index < turn.idle_index


def test_hold_children_answers_a_still_held_request_per_policy_at_the_turn_end():
    """The prompted session's own request is not held; the child's is answered only once the turn
    has ended (after the wait for a late withdrawal), and per the policy: nobody cancelled it."""
    hold = ChildPermissionHold()
    agent, turn = _drive(
        [_RESPONSE, _state("running"), _permission_request(_ALLOW_ONCE), {"wait_id": "perm-1"},
         _child_request("perm-child", _ALLOW_ONCE), _state("idle", stopReason="end_turn")],
        hold_children=hold,
    )
    (held,) = hold.requests
    assert held.answered_on == "turn_end" and held.withdrawn_at is None
    _assert_answered(agent, "perm-1", _selected("yes"))
    answer_index, answer = _sent_answer(agent, "perm-child")
    assert answer["result"]["outcome"] == _selected("yes")
    assert turn.idle_index < answer_index


def test_hold_children_answers_cancelled_once_the_cancelled_child_reported_its_cancelled_idle():
    """A child the TCK cancelled that then reports `idle`/`cancelled` may have its request answered
    `cancelled` (`subagents.mdx:423`); one that did not is still answered per the policy."""
    for child_idle, expected in ((True, {"outcome": "cancelled"}), (False, _selected("yes"))):
        hold = ChildPermissionHold()
        steps = [_RESPONSE, _state("running"), {"wait_method": "session/cancel"},
                 _child_request("perm-child", _ALLOW_ONCE)]
        if child_idle:
            steps.append(_state("idle", _CHILD, stopReason="cancelled"))
        agent, _ = _drive_cancelling(
            [*steps, _state("idle", stopReason="end_turn")], _CHILD, hold_children=hold
        )
        assert hold.requests[0].answered_on == "turn_end"
        _assert_answered(agent, "perm-child", expected)


def test_hold_children_fires_the_trigger_on_the_first_held_request():
    hold = ChildPermissionHold()
    agent, turn = _drive(
        [_RESPONSE, _state("running"), _child_request("perm-child", _ALLOW_ONCE),
         {"wait_method": "session/cancel"}, _CHILD_WITHDRAWAL, _state("idle", stopReason="cancelled")],
        hold_children=hold,
        on_cancel=True,
        cancel_wait=2.5,
    )
    assert hold.requests[0].index < turn.cancelled_at_index
    assert hold.requests[0].answered_on == "cancel_request"
    assert turn.stop_reason == "cancelled"


def test_hold_children_answers_at_the_deadline_and_holds_no_later_request():
    hold = ChildPermissionHold()
    agent, turn = _drive(
        [_RESPONSE, _state("running"), _child_request("perm-child", _ALLOW_ONCE),
         {"wait_id": "perm-child"}, _child_request("perm-late", _ALLOW_ONCE), {"wait_id": "perm-late"},
         _state("idle", stopReason="end_turn")],
        hold_children=hold,
    )
    assert [held.request_id for held in hold.requests] == ["perm-child"]
    assert hold.requests[0].answered_on == "timeout"
    _assert_answered(agent, "perm-late", _selected("yes"))
    assert turn.stop_reason == "end_turn"


def test_released_child_requests_are_answered_per_policy_while_the_turn_runs():
    hold = ChildPermissionHold()
    steps = [_RESPONSE, _state("running"), _child_request("perm-child", _ALLOW_ONCE),
             _child_request("perm-other", _ALLOW_ONCE, "s1-other"), {"wait_id": "perm-child"},
             _state("idle", stopReason="end_turn")]

    async def go():
        plan = json.dumps({"pre": [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            task = asyncio.ensure_future(
                run_prompt(agent, _SESSION, [{"type": "text", "text": "hi"}], hold_children=hold, timeout=3.0)
            )
            while len(hold.requests) < 2:
                await asyncio.sleep(0.01)
            assert await hold.release(agent, {_CHILD}) == 1
            assert await hold.release(agent, {_CHILD}) == 0
            return agent, await task

    agent, _ = asyncio.run(go())
    by_id = {held.request_id: held for held in hold.requests}
    assert by_id["perm-child"].answered_on == "released"
    assert by_id["perm-other"].answered_on == "turn_end"
    _assert_answered(agent, "perm-child", _selected("yes"))


# --- the child-cancel driver (`drive_child_cancel`) ---

_CANCELLABLE = _update(
    {"sessionUpdate": "subagent_update", "sessionId": _CHILD, "capabilities": {"cancel": {}}}
)
_CHILD_RUNNING = [_RESPONSE, _state("running"), _CANCELLABLE, _state("running", _CHILD)]
_PARENT_CANCELLED = [{"wait_method": "session/cancel"}, _state("idle", stopReason="cancelled")]


def _drive_child_cancel(steps: list[dict[str, Any]], before_cancel: list[dict[str, Any]] = ()):
    """`drive_child_cancel` with `timeout` 2 s (`timeout / 2` waits of 1 s, `quiet_period` 0.5 s)
    against a turn that runs `_CHILD_RUNNING` and `before_cancel`, reads the child's
    `session/cancel`, then runs `steps`, then ends on the parent's `session/cancel`."""

    async def go():
        script = [*_CHILD_RUNNING, *before_cancel, {"wait_method": "session/cancel"}, *steps, *_PARENT_CANCELLED]
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, json.dumps({"pre": [], "steps": script})],
            startup_timeout=2.0,
            default_timeout=2.0,
        )
        async with AgentProcess(launch) as agent:
            run = await drive_child_cancel(agent, _SESSION, "hi", timeout=2.0)
            return agent, run

    return asyncio.run(go())


def test_child_cancel_running_after_unknown_is_judged_as_unconfirmed():
    """A later `running` replaces `unknown` (subagents.mdx:367): no confirmation then FAILs 016."""
    _, run = _drive_child_cancel([_state("unknown", _CHILD), _state("running", _CHILD)])
    assert (run.target, run.outcome) == (_CHILD, "unconfirmed")
    _, run = _drive_child_cancel([_state("unknown", _CHILD)])
    assert run.outcome == "unobservable"


def test_child_cancel_non_cancelled_idle_straight_after_unknown_is_unobservable():
    """The work ended while the Agent could not see it (subagents.mdx:369): not judged. After a
    `running` replaced `unknown` the same idle is `not_cancelled`; a cancelled idle confirms."""
    late_end = [{"sleep": 0.7}, _state("idle", _CHILD, stopReason="end_turn")]
    _, run = _drive_child_cancel([_state("unknown", _CHILD), *late_end])
    assert run.outcome == "unobservable"
    _, run = _drive_child_cancel([_state("unknown", _CHILD), _state("running", _CHILD), *late_end])
    assert run.outcome == "not_cancelled"
    _, run = _drive_child_cancel([_state("unknown", _CHILD), _state("idle", _CHILD, stopReason="cancelled")])
    assert run.outcome == "confirmed"


def test_child_cancel_a_mirrored_running_does_not_replace_unknown():
    """A parent's `subagent_update` may be a stale copy of an earlier `running`; only the child's
    own `running` replaces `unknown`, so the idle after it stays `unobservable`."""
    stale_mirror = _update({"sessionUpdate": "subagent_update", "sessionId": _CHILD, "state": {"state": "running"}})
    late_end = [{"sleep": 0.7}, _state("idle", _CHILD, stopReason="end_turn")]
    _, run = _drive_child_cancel([_state("unknown", _CHILD), stale_mirror, *late_end])
    assert run.outcome == "unobservable"


def _held_child_stop(pause: float):
    """A child that holds a permission request and confirms its cancel `pause` s after the TCK
    releases it (at `timeout / 2`)."""
    return _drive_child_cancel(
        [{"wait_id": "perm-child"}, {"sleep": pause}, _state("idle", _CHILD, stopReason="cancelled")],
        before_cancel=[_child_request("perm-child", _ALLOW_ONCE)],
    )


def test_child_cancel_confirmed_right_after_the_release_waited_for_it():
    """Confirming within `quiet_period` of the release is the wait 204 FAILs; a later one is a slow
    stop, which 016 still confirms."""
    _, run = _held_child_stop(0.0)
    assert (run.outcome, run.released, run.settled_after_release) == ("confirmed", True, True)
    _, run = _held_child_stop(0.8)
    assert (run.outcome, run.released, run.settled_after_release) == ("confirmed", True, False)


def test_stopped_child_requests_for_listed_background_work_are_not_judged():
    """prompt-lifecycle.mdx:1477: a request whose `subject` names an item in the child's latest
    `background` list is not cancelled, so 204 does not require its withdrawal."""
    tool_call = {"sessionUpdate": "tool_call", "toolCallId": "bg", "title": "bg", "status": "in_progress"}

    def steps(listed: list[dict[str, Any]]) -> list[dict[str, Any]]:
        request = _child_request("perm-child", _ALLOW_ONCE)
        request["params"]["subject"] = {"type": "tool_call", "toolCall": {"toolCallId": "bg"}}
        return [
            _update(tool_call, _CHILD),
            _state("running", _CHILD, background=listed),
            request,
            {"sleep": 0.1},
            _state("idle", _CHILD, stopReason="cancelled", background=listed),
        ]

    cases = (
        ([{"type": "tool_call", "toolCallId": "bg"}], ([], [])),
        ([], (["perm-child"], [(_CHILD, "perm-child")])),
    )
    for listed, expected in cases:
        agent, run = _drive_child_cancel(steps(listed))
        assert run.outcome == "confirmed"
        assert stopped_requests_kept(run, agent.transcript, 0.5) == expected, listed


# --- `error` and `stale_option` permission policies ---


def test_error_policy_answers_a_json_rpc_error_not_a_result():
    agent, _, _ = _recording(steps=_permission_steps(_opts("allow_once", "reject_once")), permission="error")
    _, answer = _sent_answer(agent, "perm-1")
    assert "result" not in answer
    assert answer["error"]["code"] == PERMISSION_ERROR_CODE == -32603


def test_error_policy_is_not_a_fallback_and_sends_no_session_cancel():
    outcome, note = permission_outcome(_opts("allow_once"), "error")
    assert note is None
    assert permission_reply("p", outcome) == {
        "jsonrpc": "2.0",
        "id": "p",
        "error": {"code": -32603, "message": "Internal error"},
    }
    agent, turn, props = _recording(steps=_permission_steps(_ALLOW_ONCE), permission="error")
    assert turn.cancelled_at_index is None and turn.permission_fallbacks == []
    assert not [name for name, _ in props if name == "acp_tck_permission_fallback"]


def test_a_result_reply_wraps_the_outcome():
    assert permission_reply(7, {"outcome": "cancelled"}) == {
        "jsonrpc": "2.0",
        "id": 7,
        "result": {"outcome": {"outcome": "cancelled"}},
    }


def test_stale_option_selects_an_id_offered_earlier_and_absent_now():
    earlier = {"allow-once-1"}
    outcome, note = permission_outcome(_opts("allow_once", "reject_once"), "stale_option", earlier)
    assert outcome == _selected("allow-once-1")
    assert note is None


def test_stale_option_never_selects_an_id_the_request_still_offers():
    options = [{"optionId": "allow-once", "name": "Allow", "kind": "allow_once"}]
    outcome, note = permission_outcome(options, "stale_option", {"allow-once"})
    assert outcome == _selected("allow-once")  # the `allow` fallback, so the turn continues
    assert note == STALE_OPTION_UNAVAILABLE


def test_stale_option_on_the_first_request_answers_like_allow_without_a_note():
    options = [{"optionId": "allow-once", "name": "Allow", "kind": "allow_once"}]
    assert permission_outcome(options, "stale_option") == (_selected("allow-once"), None)


def test_stale_option_keeps_the_allow_note_when_no_allow_kind_is_offered():
    options = [{"optionId": "no", "name": "No", "kind": "reject_always"}]
    outcome, note = permission_outcome(options, "stale_option", {"no"})
    assert outcome == {"outcome": "cancelled"}
    assert note.startswith(STALE_OPTION_UNAVAILABLE) and "agent offered no allow_once" in note


def _perm(request_id: str, option_ids: list[str]) -> dict[str, Any]:
    options = [
        {"optionId": option_ids[0], "name": "Allow", "kind": "allow_once"},
        {"optionId": option_ids[1], "name": "Reject", "kind": "reject_once"},
    ]
    return {**_permission_request(options), "id": request_id}


def _two_requests(first: list[str], second: list[str]) -> list[dict[str, Any]]:
    return [_RESPONSE, _state("running"), _perm("p1", first), {"wait_id": "p1"},
            _perm("p2", second), {"wait_id": "p2"}, _state("idle", stopReason="end_turn")]


def test_run_prompt_probes_the_second_request_with_an_id_only_the_first_offered():
    agent, turn, _ = _recording(
        steps=_two_requests(["allow-1", "reject-1"], ["allow-2", "reject-2"]), permission="stale_option"
    )
    _assert_answered(agent, "p1", _selected("allow-1"))
    _assert_answered(agent, "p2", _selected("allow-1"))  # first id offered earlier, now absent
    (probe_index, option_id), = turn.stale_option_probes
    assert option_id == "allow-1"
    assert agent.transcript[probe_index].parsed["id"] == "p2"
    assert turn.permission_fallbacks == []


def test_run_prompt_with_constant_option_ids_cannot_probe_and_says_so():
    agent, turn, props = _recording(
        steps=_two_requests(["allow", "reject"], ["allow", "reject"]), permission="stale_option"
    )
    _assert_answered(agent, "p2", _selected("allow"))
    assert turn.stale_option_probes == []
    assert turn.permission_fallbacks == [STALE_OPTION_UNAVAILABLE]
    assert ("acp_tck_permission_fallback", STALE_OPTION_UNAVAILABLE) in props


# --- `prompt_after_cancel` ---


def _after_cancel(steps: list[dict[str, Any]]):
    async def go():
        plan = json.dumps({"pre": [], "steps": steps})
        launch = AgentLaunch(
            command=[sys.executable, "-c", _SCRIPT, plan], startup_timeout=2.0, default_timeout=2.0
        )
        async with AgentProcess(launch) as agent:
            return agent, await prompt_after_cancel(agent, _SESSION, "work", timeout=3.0)

    return asyncio.run(go())


_UNTIL_CANCEL_AND_B = [
    _RESPONSE, _state("running"), {"wait_method": "session/cancel"}, {"wait_method": "session/prompt"},
]
_B_OK = {"jsonrpc": "2.0", "id": "$ID2", "result": {"messageId": "m2"}}


def test_prompt_after_cancel_writes_the_cancel_and_b_back_to_back():
    agent, result = _after_cancel(
        [*_UNTIL_CANCEL_AND_B, _CANCELLED_IDLE, _B_OK, _state("running"), _state("idle", stopReason="end_turn")]
    )
    assert result.not_exercised is None and result.cancel_exercised
    assert result.b_sent_index == result.cancel_index + 1
    cancel, b = agent.transcript[result.cancel_index], agent.transcript[result.b_sent_index]
    assert cancel.parsed["method"] == "session/cancel"
    assert b.parsed["method"] == "session/prompt" and b.parsed["id"] == result.b_id
    assert b.parsed["params"]["sessionId"] == _SESSION


def test_prompt_after_cancel_follows_the_cancelled_idle_and_b_to_its_end():
    _, result = _after_cancel(
        [*_UNTIL_CANCEL_AND_B, _CANCELLED_IDLE, _B_OK, _state("running"), _state("idle", stopReason="end_turn")]
    )
    assert result.b_error is None and result.b_response.parsed["result"]["messageId"] == "m2"
    assert result.cancel_index < result.cancelled_idle_index < result.b_response_index < result.b_end_index
    assert result.cancelled_idle_index == result.turn.idle_index
    assert not result.idle_before_b_sent  # back to back: nothing was read between the writes


def test_prompt_after_cancel_b_held_with_its_response_after_the_cancelled_idle():
    _, result = _after_cancel(
        [*_UNTIL_CANCEL_AND_B, _CANCELLED_IDLE, {"sleep": 0.2}, _state("running"), _B_OK,
         _state("idle", stopReason="end_turn")]
    )
    assert result.b_error is None
    assert result.cancelled_idle_index < result.b_response_index < result.b_end_index


def test_prompt_after_cancel_reports_b_rejected_as_covered_by_the_cancel():
    _, result = _after_cancel([*_UNTIL_CANCEL_AND_B, _SECOND_CANCELLED, _CANCELLED_IDLE])
    assert result.b_error["code"] == -32800
    assert result.b_end_index is None
    assert result.cancelled_idle_index is not None


def test_prompt_after_cancel_without_a_response_for_b_is_none_not_an_error():
    _, result = _after_cancel([*_UNTIL_CANCEL_AND_B, _CANCELLED_IDLE])
    assert result.b_response is None and result.b_response_index is None and result.b_end_index is None


def test_prompt_after_cancel_is_not_exercised_when_the_first_turn_already_ended():
    _, result = _after_cancel([_RESPONSE, _state("running"), _state("idle", stopReason="end_turn")])
    assert not result.cancel_exercised
    assert result.cancel_index is None and result.b_id is None
    assert "ended before" in result.not_exercised


def test_prompt_after_cancel_is_not_exercised_without_an_active_state():
    _, result = _after_cancel(
        [_RESPONSE, {"wait_method": "session/cancel"}, _state("idle", stopReason="end_turn")]
    )
    assert not result.cancel_exercised
    assert "not running/requires_action" in result.not_exercised


def test_prompt_after_cancel_answers_the_permission_request_of_bs_work():
    agent, result = _after_cancel(
        [*_UNTIL_CANCEL_AND_B, _CANCELLED_IDLE, _B_OK, _state("running"),
         _permission_request(_ALLOW_ONCE), {"wait_id": "perm-1"}, _state("idle", stopReason="end_turn")]
    )
    assert result.b_end_index is not None  # the agent only finished once the TCK answered
    _assert_answered(agent, "perm-1", _selected("yes"))  # allowed: the cancel no longer applies to B


# --- the v2 fixture base, driven by the helpers ---

_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "agents" / "v2"


def _fixture(agent_code: str) -> AgentLaunch:
    """Launch `agent_code`, run with the fixture directory importable (`from _base import ...`)."""
    code = f"import sys; sys.path.insert(0, {str(_FIXTURES)!r})\n{agent_code}"
    return AgentLaunch(command=[sys.executable, "-c", code], startup_timeout=5.0, default_timeout=3.0)


def _on_fixture(agent_code: str, scenario, tmp_path):
    async def go():
        async with v2_only_agent(_fixture(agent_code), require_session=True) as agent:
            session_id = await new_session(agent, tmp_path, timeout=3.0)
            return agent, await scenario(agent, session_id)

    return asyncio.run(go())


_ASKS = (
    "from _base import AsksPermissionAgent\n"
    "AsksPermissionAgent(capabilities={'session': {}}, permission_tool_call=True).run()"
)


def _tool_call_statuses(turn) -> list[str]:
    return [
        entry.parsed["params"]["update"]["status"]
        for _, entry in turn.updates
        if entry.parsed["params"]["update"].get("sessionUpdate") == "tool_call_update"
        and "status" in entry.parsed["params"]["update"]
    ]


def _permission_turn(code: str, tmp_path, **kwargs: Any):
    async def scenario(agent, session_id):
        return await run_prompt(agent, session_id, [{"type": "text", "text": "hi"}], timeout=3.0, **kwargs)

    return _on_fixture(code, scenario, tmp_path)


def test_an_approved_permission_tool_call_goes_in_progress_before_completed(tmp_path):
    _, turn = _permission_turn(_ASKS, tmp_path)
    assert _tool_call_statuses(turn) == ["in_progress", "completed"]


def test_a_denied_permission_tool_call_is_cancelled_without_in_progress(tmp_path):
    _, turn = _permission_turn(_ASKS, tmp_path, permission="reject_once")
    assert _tool_call_statuses(turn) == ["cancelled"]


def test_an_error_reply_to_the_permission_request_is_not_approval(tmp_path):
    agent, turn = _permission_turn(_ASKS, tmp_path, permission="error")
    answer = next(
        e.parsed for e in agent.transcript if e.direction is Direction.SENT and (e.parsed or {}).get("error")
    )
    assert answer["error"]["code"] == -32603
    assert _tool_call_statuses(turn) == ["cancelled"]
    assert turn.stop_reason == "end_turn"


_ASKS_TWICE = (
    "from _base import AsksPermissionAgent\n"
    "class Twice(AsksPermissionAgent):\n"
    "    def _mid_turn_action(self, session_id):\n"
    "        deferred = super()._mid_turn_action(session_id)\n"
    "        self._send_permission_request(self._next_permission_id(), session_id)\n"
    "        return deferred\n"
    "Twice(capabilities={'session': {}}, permission_tool_call=True%s).run()"
)


def _offered_ids(turn) -> list[list[str]]:
    return [
        [o["optionId"] for o in entry.parsed["params"]["options"]] for _, entry in turn.permission_requests
    ]


def test_per_request_option_ids_make_the_stale_option_probe_possible(tmp_path):
    _, turn = _permission_turn(_ASKS_TWICE % ", per_request_option_ids=True", tmp_path, permission="stale_option")
    first, second = _offered_ids(turn)
    assert not set(first) & set(second)
    assert [option_id for _, option_id in turn.stale_option_probes] == [first[0]]
    assert turn.permission_fallbacks == []


def test_constant_option_ids_skip_the_stale_option_probe_by_default(tmp_path):
    _, turn = _permission_turn(_ASKS_TWICE % "", tmp_path, permission="stale_option")
    first, second = _offered_ids(turn)
    assert first == second
    assert turn.stale_option_probes == []
    assert turn.permission_fallbacks == [STALE_OPTION_UNAVAILABLE]


def test_an_option_id_of_the_request_itself_is_still_approval_with_per_request_ids(tmp_path):
    code = _ASKS.replace("permission_tool_call=True", "permission_tool_call=True, per_request_option_ids=True")
    _, turn = _permission_turn(code, tmp_path)
    assert _tool_call_statuses(turn) == ["in_progress", "completed"]


def test_prompt_b_after_a_cancel_gets_the_cancelled_idle_first_and_is_not_rejected(tmp_path):
    code = "from _base import ConformingAgent\nConformingAgent(capabilities={'session': {}}).run()"

    async def scenario(agent, session_id):
        return await prompt_after_cancel(agent, session_id, "__hang__", timeout=3.0)

    _, result = _on_fixture(code, scenario, tmp_path)
    assert result.cancel_exercised and result.not_exercised is None
    assert result.b_error is None and result.b_response is not None
    assert result.cancel_index < result.cancelled_idle_index < result.b_end_index
    assert result.turn.stop_reason == "cancelled"


@pytest.mark.parametrize(
    ("method", "params"),
    [
        ("auth/status", {}),
        ("session/set_title", {"title": "t"}),
        ("quota/status", {}),
        ("session/status", {}),
    ],
)
def test_unadvertised_methods_are_method_not_found_on_the_base_fixture(tmp_path, method, params):
    code = "from _base import ConformingAgent\nConformingAgent(capabilities={'session': {}}).run()"

    async def scenario(agent, session_id):
        request_id = await agent.send_request(method, {"sessionId": session_id, **params})
        return (await agent.wait_for_response(request_id, timeout=3.0)).parsed

    _, reply = _on_fixture(code, scenario, tmp_path)
    assert reply["error"]["code"] == -32601
