"""Stopping a subagent: ACP-SUBAGENT-016/017.

A child that advertises `capabilities.cancel` (`SubagentSessionCapabilities`) may be cancelled with
`session/cancel` carrying the child's `sessionId`; that cancels the child's current work, not its
parent or its siblings, and the child confirms with `idle` and `stopReason: "cancelled"` through
its state snapshot, which in v1 is the parent association's `subagent_update.state`
(`subagents.mdx:431,443,455,457`), or reports `unknown` when it can no longer observe the child
(`subagents.mdx:458`: the row SKIPs).

No `initialize` marker announces the per-child capability, so each `Requirement.capability` is the
documentation-only `inferred:subagentCancel` string, the tests carry no
`@pytest.mark.capability(...)` marker and SKIP themselves when nothing was exercised. Subagent
traffic reaches only a client that advertised `clientCapabilities.subagents`, so the driven turn
runs on its own connection that does (`subagents: {}` and nothing else, as
`_subagents_connection.py` does). One driven turn (`drive_child_cancel`: `--subagent-cancel-prompt`,
else the cancel prompt, so a real agent still has a running child) serves both rows, made by the first test that asks and
reused by the rest. The request goes only to a child that advertises `cancel` and was last
reported running, since a client MUST NOT cancel one that does not; a cancel that races with work
that has already ended does not rewrite its outcome, so a child that ends otherwise within the
race window (`quiet_period`, as for `ACP-CANCEL-*`) is not judged, while one that finishes later
without cancelling is (see `_child_cancel.py`).
016 judges the confirmation, 017 that the parent was left alone (a stopped sibling is only
recorded: the Agent may cancel its own delegated work), so one defect fails one row. The v2-only rows (`ACP-SUBAGENT-202`, the child tool call and terminal cancels)
have no v1 counterpart: v1 has no `background` list to tell which children the parent waits on, and
the tool call and terminal cancel methods are v2's.

The module and its tests are named without "cancel": the CLI self-tests select the cancellation
suite with `-k cancel`, and a defect fixture that hangs on `session/cancel` must not be judged here.
"""

from __future__ import annotations

from typing import Any

import pytest

from tck.common.plugin import register_active_process, reraise_cached

from ._child_cancel import ChildCancelRun, drive_child_cancel
from ._helpers import connected_agent, new_session, skip_if_version_mismatch

_RUN_KEY = pytest.StashKey[dict[str, Any]]()
"""The run's one driven turn, in `config.stash`: `agent` and `run` once it completed, or `error`
(the exception it ended with) so every row sees the same outcome."""


async def _child_run(
    request: pytest.FixtureRequest, agent_launch, agent_initialize_result, tmp_path, subagent_cancel_prompt_text: str
) -> ChildCancelRun:
    """An agent that did not negotiate v1 SKIPs (`VERSION-MISMATCH:`): its subagent shapes are not
    v1's. The first test that asks makes the run, a SKIP or error that ended it is re-raised for
    each row, and each test registers the agent process so a FAIL attaches its transcript."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    cache = request.config.stash.setdefault(_RUN_KEY, {})
    if "error" in cache:
        reraise_cached(cache["error"])
    if "run" not in cache:
        try:
            async with connected_agent(agent_launch, client_capabilities={"subagents": {}}) as agent:
                session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
                run = await drive_child_cancel(
                    agent, session_id, subagent_cancel_prompt_text, timeout=agent_launch.default_timeout
                )
                cache.update(agent=agent, run=run)
        except BaseException as exc:
            cache["error"] = exc
            raise
    register_active_process(cache["agent"])
    return cache["run"]


def _skip_unless_child_cancelled(run: ChildCancelRun) -> None:
    if run.target is None:
        pytest.skip("no child advertised capabilities.cancel while reported running during the driven turn")
    if run.outcome == "raced":
        pytest.skip(
            f"child {run.target!r} ended on its own before the agent read session/cancel (within "
            "the race window): a cancel racing with ended work is not judged"
        )


@pytest.mark.requirement("ACP-SUBAGENT-016")
async def test_child_stop_is_confirmed_by_the_child(
    request, agent_launch, agent_initialize_result, tmp_path, subagent_cancel_prompt_text
):
    """ACP-SUBAGENT-016 (CAPABILITY, `inferred:subagentCancel`). After `session/cancel` for a
    running child that advertises `capabilities.cancel`, the parent's snapshot of the child
    (`subagent_update.state`) becomes `idle` with `stopReason: "cancelled"`. SKIPs when no such
    child was running or it ended on its own within the race window, and when the child reported
    `unknown` after the request and no `idle` followed, or a non-cancelled one came straight after
    it: an Agent that can no longer observe the child reports `unknown` instead of a confirmation
    (`subagents.mdx:458`), so the cancellation is not observable. A later `running` or
    `requires_action` replaces `unknown` (`subagents.mdx:421`)."""
    run = await _child_run(request, agent_launch, agent_initialize_result, tmp_path, subagent_cancel_prompt_text)
    _skip_unless_child_cancelled(run)
    if run.outcome == "unobservable":
        pytest.skip(
            f"cancellation not observable: child {run.target!r} reported `unknown` after "
            "session/cancel and no idle snapshot, or only a non-cancelled one, followed (the Agent "
            "could no longer observe it)"
        )
    assert run.outcome != "not_cancelled", (
        f"session/cancel for child {run.target!r}, which advertised capabilities.cancel and was "
        "running, was followed by an idle snapshot without stopReason 'cancelled' after the race "
        "window: the child finished by other means instead of stopping"
    )
    assert run.outcome == "confirmed", (
        f"session/cancel for child {run.target!r}, which advertised capabilities.cancel and was "
        "running, was not followed by a subagent_update whose state is idle with stopReason "
        "'cancelled' within the timeout"
    )


@pytest.mark.requirement("ACP-SUBAGENT-017")
async def test_child_stop_leaves_the_parent_running(
    request, agent_launch, agent_initialize_result, tmp_path, subagent_cancel_prompt_text, record_property
):
    """ACP-SUBAGENT-017 (CAPABILITY, `inferred:subagentCancel`). `session/cancel` for a child
    cancels that child's work, not its parent: the parent's prompt is not answered `cancelled`
    because of it. Siblings are not judged, since the per-child capability does not prevent the
    Agent from cancelling its own delegated work (`subagents.mdx:455`) and that is indistinguishable
    from a leaked cancel; a sibling reported `idle`/`cancelled` is recorded as
    `acp_tck_cancelled_siblings`. SKIPs when no such child was running or it ended on its own
    within the race window."""
    run = await _child_run(request, agent_launch, agent_initialize_result, tmp_path, subagent_cancel_prompt_text)
    _skip_unless_child_cancelled(run)
    if run.cancelled_siblings:
        record_property("acp_tck_cancelled_siblings", ", ".join(run.cancelled_siblings))
    assert not run.parent_cancelled, (
        f"after session/cancel for child {run.target!r}, the parent's prompt was answered with "
        "stopReason 'cancelled'"
    )
