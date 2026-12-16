"""Subagent announcement ordering, `session` content references, association integrity, schema
validity and the SHOULDs around them (ACP-SUBAGENT-001..009, -011..015, -018..020,
ACP-LIST-004).

v1 gates subagents on the client: an agent may send `subagent_update`, `session_message`,
`session_message_chunk` and `session` tool-call content only to a client that advertised
`clientCapabilities.subagents` (`ACP-CLIENTCAP-007` judges that on the default connection, which
never advertises it). These rows judge what an agent that does expose a child sends once the
client *did* advertise it, so they run over their own connection (`_subagents_connection.py`):
`subagents: {}` and nothing else, `session/new`, one prompt turn, `session/load` of that session
when `loadSession` is advertised (replay is part of what the agent sends), and quiet periods
(child traffic may trail the turn). It is made once per run and every row judges the same
traffic, so an agent whose turns vary is judged on one turn by every row. A `session/load` that
errors or never answers does not end the connection: that is `ACP-LOAD-001`'s finding, and every
row here is judged on the traffic seen. The default connections stay as they were (`subagents`
is never advertised there).

Replay is judged on its own terms. Inside the `session/load` exchange, and after its successful
response, only announcements made during that load count (001), because the client may be loading
on a fresh connection and the rule applies again on every load; a replayed
`session_message` participant and a replayed `session` reference are historical addresses, not
announcements, so 001 does not judge the participant and 002 does not judge the reference.

There is no agent-side marker for subagents: the feature is *inferred* from the agent's traffic,
so `Requirement.capability` is the documentation-only `"inferred:subagents"` string, the tests
carry no `@pytest.mark.capability(...)` marker and SKIP themselves when the agent shows no use of
the feature (001: no child session appears; 002: no `session` tool-call content item appears
outside a replay; 015: no subagent message appears). A `session` content reference is not child
traffic, so an unknown reference FAILs only 002. 003..005 (self-parent, a client session
announced as a child, a reparented child) are disjoint by construction in `subagent_updates`, as
is 006 (absolute `cwd`/`additionalDirectories`), so one defect FAILs one row; each SKIPs when no
`subagent_update` appears (006: none carries a well-typed directory string; a malformed one is
015's). 007..009 judge `session_message` participants and view links and are disjoint by
construction in `session_messages`. 011..014 are ADVISORY (SHOULDs). An ADVISORY row has no
`capability`, so each SKIPs itself when the agent shows nothing to judge; 011/012 are disjoint by
construction in `child_task_reports`. 015 validates only the subagent-specific parts (the
`subagent_update`, `session_message` and `session_message_chunk` updates and each `session`
content item), never the tool call, permission request or notification that carries them, so one
defect there FAILs `ACP-PROMPT-002` or `ACP-SCHEMA-001` and not 015 too. v1 has no child-addressed
`state_update`, so the v2-only mirroring row (`ACP-SUBAGENT-201`) has no counterpart; a child's
work state is only a parent's `subagent_update.state`, whose shape 015 validates.

018/019 and `ACP-LIST-004` judge the connection's last, probe phase (`_subagents_connection.py`):
the `session/list` and the mutating requests naming an announced child, sent after the transcript
the other rows judge was read. The probes deliberately break a Client MUST NOT (the
restricted-methods allowlist), because the docs define the Agent's answer. 018 judges an error's
code and a `session/fork` that succeeded (a child cannot be forked), and 019 a `session/close` or
`session/delete` that succeeded, so one defect FAILs one row; each SKIPs when no child was
announced (018: or nothing was probed). 020 validates a child's reported state values against
the protocol's and the `_` namespace.

The mock client advertises neither `fs` nor `terminal` on this connection, so it answers any
such request `-32601` like on every other v1 connection. `ACP-CLIENTCAP-001`..`003` judge those
requests on this connection too (`test_client_capabilities.py`).
"""

from __future__ import annotations

import pytest

from ._helpers import (
    child_config_selects,
    child_session_traffic,
    child_state_values,
    child_task_reports,
    session_content_references,
    session_message_streams,
    session_messages,
    subagent_shape_issues,
    subagent_updates,
)
from ._subagents_connection import ChildProbe, subagents_connection


def _summary(problems: list[str]) -> str:
    return "; ".join(problems[:3]) + (
        f" (and {len(problems) - 3} more)" if len(problems) > 3 else ""
    )


@pytest.mark.requirement("ACP-SUBAGENT-001")
async def test_child_session_traffic_follows_its_announcement(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-001. Over the whole connection -- turn, replay and quiet periods alike -- no
    `session/update`, agent -> client request (`fs/*` and `terminal/*` included) or live
    `session_message` participant names a session ID the client did not create before a
    `subagent_update` on a known session announced it. Inside the `session/load` exchange, and
    after a successful response, only announcements made during that load count, even if the turn
    announced the child (the rule applies again on every load, `subagents.mdx:525`); a replayed
    `session_message` participant is a historical address and is not judged. SKIPs when the agent
    sends no such ID at all."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    children, problems = child_session_traffic(conn.transcript, {conn.session_id}, conn.replay)
    if not children:
        pytest.skip("the agent exposed no subagent: no session ID the client did not create")
    assert not problems, _summary(problems)


@pytest.mark.requirement("ACP-SUBAGENT-002")
async def test_session_content_names_a_known_session(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-002. Every `session` tool-call content item names a session the client
    created or one an earlier `subagent_update` on a known session announced. A reference
    replayed inside the `session/load` exchange is a historical address and is not judged: the
    docs state no such exemption (subagents.mdx:92,525; tool-calls.mdx:348-351), so this is a
    likely spec gap kept on the Completed RFD's basis (docs/rfds/subagents.mdx:645-648) that
    may be tightened upstream, after which the exemption may be removed. SKIPs when no `session`
    content item appears outside a replay."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    references, problems = session_content_references(
        conn.transcript, {conn.session_id}, conn.replay
    )
    if not references:
        pytest.skip("the agent emitted no `session` tool-call content item outside a replay")
    assert not problems, _summary(problems)


@pytest.mark.requirement("ACP-SUBAGENT-003")
async def test_subagent_update_never_makes_a_session_its_own_parent(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-003. No `subagent_update` has the same `sessionId` as the session it is sent
    on. SKIPs when the agent sends no `subagent_update`."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = subagent_updates(conn.transcript, {conn.session_id})
    if not found.updates:
        pytest.skip("the agent sent no `subagent_update`")
    assert not found.self_parented, _summary(found.self_parented)


@pytest.mark.requirement("ACP-SUBAGENT-004")
async def test_subagent_update_never_announces_a_client_created_session(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-004. No `subagent_update` announces, as a child of another session, a session
    the client created with `session/new`. SKIPs when the agent sends no `subagent_update`."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = subagent_updates(conn.transcript, {conn.session_id})
    if not found.updates:
        pytest.skip("the agent sent no `subagent_update`")
    assert not found.client_sessions_announced, _summary(found.client_sessions_announced)


@pytest.mark.requirement("ACP-SUBAGENT-005")
async def test_announced_child_keeps_its_one_parent(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-005. A child announced on a known session is never announced again on a
    different session, which would reparent it (or close a cycle). SKIPs when the agent sends no
    `subagent_update`."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = subagent_updates(conn.transcript, {conn.session_id})
    if not found.updates:
        pytest.skip("the agent sent no `subagent_update`")
    assert not found.reparented, _summary(found.reparented)


@pytest.mark.requirement("ACP-SUBAGENT-006")
async def test_subagent_update_directories_are_absolute(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-006. Every `subagent_update.cwd` and `additionalDirectories` entry is an
    absolute path. SKIPs when no `subagent_update` reports a string for either (a value of the
    wrong type is `ACP-SUBAGENT-015`'s)."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = subagent_updates(conn.transcript, {conn.session_id})
    if not found.reported_directories:
        pytest.skip("no `subagent_update` reported `cwd` or `additionalDirectories`")
    assert not found.relative_paths, _summary(found.relative_paths)


@pytest.mark.requirement("ACP-SUBAGENT-007")
async def test_session_message_participants_differ(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-007. When both `senderSessionId` and `recipientSessionId` of a
    `session_message` are known, they identify different sessions. The adopted docs only imply
    the two views (subagents.mdx:285-286); the Completed RFD is the reference for the rule
    (docs/rfds/subagents.mdx:483-486). SKIPs when no `session_message` has both participants
    known."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = session_messages(conn.transcript, {conn.session_id})
    if not found.participants_judged:
        pytest.skip("no `session_message` had both `senderSessionId` and `recipientSessionId` known")
    assert not found.same_participants, _summary(found.same_participants)


@pytest.mark.requirement("ACP-SUBAGENT-008")
async def test_session_message_outer_session_is_a_participant(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-008. When both participants of a `session_message` are known and differ,
    `params.sessionId` is one of them. The adopted docs only imply the two views
    (subagents.mdx:285-286); the Completed RFD is the reference for the rule
    (docs/rfds/subagents.mdx:483-487). SKIPs when no `session_message` has both participants
    known."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = session_messages(conn.transcript, {conn.session_id})
    if not found.participants_judged:
        pytest.skip("no `session_message` had both `senderSessionId` and `recipientSessionId` known")
    assert not found.foreign_outer, _summary(found.foreign_outer)


@pytest.mark.requirement("ACP-SUBAGENT-009")
async def test_session_message_views_reference_each_other(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-009. When both views of one message carry `senderMessageId` /
    `recipientMessageId`, each names the other's `messageId`. The adopted docs only imply the
    two views (subagents.mdx:285-286); the Completed RFD is the reference for the MUST
    (docs/rfds/subagents.mdx:464-473, the MUST at :470). SKIPs when no two such views are
    linked."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = session_messages(conn.transcript, {conn.session_id})
    if not found.links_judged:
        pytest.skip("no two linked `session_message` views both carried a reference")
    assert not found.unlinked_views, _summary(found.unlinked_views)


@pytest.mark.requirement("ACP-SUBAGENT-011")
async def test_child_task_is_not_a_user_message(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-011. An announced child has no `user_message_chunk` before its first agent
    output. SKIPs when no announced child produces agent output or has one."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = child_task_reports(conn.transcript, {conn.session_id})
    if not found.started and not found.user_message_tasks:
        pytest.skip("no announced child produced agent output")
    assert not found.user_message_tasks, _summary(found.user_message_tasks)


@pytest.mark.requirement("ACP-SUBAGENT-012")
async def test_child_task_is_an_incoming_session_message_before_its_output(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-012. An announced child's first agent output is preceded by an incoming
    `session_message` whose `senderSessionId` is its parent, or that names no sender (an Agent
    with no evidence of the sender omits it, `subagents.mdx:288`). A task reported as a user message is
    `ACP-SUBAGENT-011`'s. SKIPs when no announced child that was not told the task as a user
    message produces agent output."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = child_task_reports(conn.transcript, {conn.session_id})
    if not found.judged:
        pytest.skip("no announced child produced agent output without a user-message task")
    assert not found.unreported, _summary(found.unreported)


@pytest.mark.requirement("ACP-SUBAGENT-013")
async def test_session_message_participants_precede_the_first_chunk(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-013. A streamed `session_message` has a participant ID stored by its first
    chunk, unless none is ever supplied. SKIPs when no `session_message_chunk` appears."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = session_message_streams(conn.transcript, {conn.session_id})
    if not found.streamed:
        pytest.skip("the agent sent no `session_message_chunk`")
    assert not found.late_participants, _summary(found.late_participants)


@pytest.mark.requirement("ACP-SUBAGENT-014")
async def test_child_select_offers_only_its_current_value(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-014. A select option in a `config_option_update` for an announced child
    offers no value but the current one. SKIPs when no such select is reported."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = child_config_selects(conn.transcript, {conn.session_id})
    if not found.selects:
        pytest.skip("the agent reported no select config option for an announced child")
    assert not found.with_choices, _summary(found.with_choices)


@pytest.mark.requirement("ACP-SUBAGENT-015")
async def test_subagent_messages_validate_against_the_schema(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-015. Every `subagent_update` (its `state` snapshot included),
    `session_message` and `session_message_chunk` update, and every `session` tool-call content
    item, validates against the v1 schema. Only those parts are judged, not the tool call,
    permission request or notification that carries them. SKIPs when the agent sends none."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    judged, problems = subagent_shape_issues(conn.transcript)
    if not judged:
        pytest.skip("the agent sent no subagent message")
    assert not problems, _summary(problems)


def _probe_summary(probes: list[ChildProbe], what: str) -> str:
    return _summary([f"{probe.method} for child {probe.child!r} {what}" for probe in probes])


@pytest.mark.requirement("ACP-SUBAGENT-018")
async def test_request_naming_a_child_is_rejected_as_invalid_params(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-018 (ADVISORY). After the judged transcript, the TCK sends `session/load`,
    `session/fork`, `session/close` and `session/delete` (each only when advertised) naming each of
    the first two announced children. This deliberately breaks a Client MUST NOT, because the docs
    define the Agent's answer to exactly that input: any such request gets `-32602`
    (`error.mdx:59`, `subagents.mdx:433,436,492`, `session-fork.mdx:130`). Only mutating methods
    are probed (`SubagentUpdate.capabilities` leaves read-only operations their normal
    semantics). Judged for a probe that came back as an error, and for a `session/fork` that
    succeeded (a child cannot be forked, `session-fork.mdx:130`); a success of `session/close` or
    `session/delete` is `ACP-SUBAGENT-019`'s. SKIPs without an announced child, without a probe
    method, when the agent stopped answering before any probe (during `session/list`) or when no
    probe was answered with an error (or a `session/fork`, with a success)."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    if not conn.probes.children:
        pytest.skip("the agent announced no child session")
    if not conn.probes.methods:
        pytest.skip("the agent advertised none of `loadSession`, `fork`, `close` and `delete`: no probe method")
    if not conn.probes.probes:
        pytest.skip(
            "the agent stopped answering during the `session/list` probe, so no request naming a "
            "child was sent"
        )
    errored = [probe for probe in conn.probes.probes if probe.errored]
    forked = [probe for probe in conn.probes.probes if probe.method == "session/fork" and probe.succeeded]
    if not errored and not forked:
        pytest.skip("no probe naming a child was answered with an error")
    wrong = [probe for probe in errored if probe.error_code != -32602]
    problems = [
        f"{probe.method} for child {probe.child!r} got error {probe.error_code!r}, not "
        f"-32602 (Invalid params)"
        for probe in wrong
    ] + [
        f"session/fork for child {probe.child!r} reported success; a child session cannot be forked"
        for probe in forked
    ]
    assert not problems, _summary(problems)


@pytest.mark.requirement("ACP-SUBAGENT-019")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.close")
async def test_close_and_delete_of_a_child_do_not_succeed(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-019. The `session/close` (and, when advertised, `session/delete`) probe naming
    an announced child (see `ACP-SUBAGENT-018`, whose probe deliberately breaks a Client MUST
    NOT) is not answered with a success: the docs say they do not report success for a child
    (`subagents.mdx:436`). Any error passes here, whatever its code. SKIPs without an announced
    child or when no probe was answered."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    if not conn.probes.children:
        pytest.skip("the agent announced no child session")
    answered = [
        probe
        for probe in conn.probes.probes
        if probe.method in ("session/close", "session/delete") and probe.response is not None
    ]
    if not answered:
        pytest.skip("no `session/close` or `session/delete` probe naming a child was answered")
    succeeded = [probe for probe in answered if probe.succeeded]
    assert not succeeded, _probe_summary(succeeded, "reported success; a child is not closed or deleted")


@pytest.mark.requirement("ACP-LIST-004")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.list")
async def test_session_list_does_not_return_an_announced_child(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-LIST-004. `session/list`, sent after the turn and replay of the subagents connection
    (`params: {}`, `nextCursor` followed for at most ten pages), returns no session an earlier
    `subagent_update` announced as a child (`subagents.mdx:438`). SKIPs without an announced child
    or when the list did not answer with a `sessions` array (`ACP-LIST-001`'s finding)."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    if not conn.probes.children:
        pytest.skip("the agent announced no child session")
    if conn.probes.listed is None:
        pytest.skip("`session/list` did not return a `sessions` array")
    leaked = [child for child in conn.probes.children if child in conn.probes.listed]
    assert not leaked, _summary(
        [f"session/list returned the announced child session {child!r}" for child in leaked]
    )


@pytest.mark.requirement("ACP-SUBAGENT-020")
async def test_child_state_values_are_protocol_or_extension_values(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-SUBAGENT-020 (ADVISORY). Every `subagent_update.state` has a `state` of `running`,
    `idle`, `requires_action`, `unknown` or a `_`-prefixed name, and an `idle` `stopReason` that
    is a v1 stop reason, `error` or `_`-prefixed (`subagents.mdx:381`). SKIPs when no
    `subagent_update` carries a `state`."""
    conn = await subagents_connection(request, agent_launch, agent_initialize_result, tmp_path)
    found = child_state_values(conn.transcript)
    if not found.judged:
        pytest.skip("no `subagent_update` carried a `state`")
    assert not found.problems, _summary(found.problems)
