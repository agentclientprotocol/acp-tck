"""Session-rewind conformance: ACP-REWIND-001..004.

`session/rewind` has no agent capability marker: "An Agent that supports it advertises
`capabilities.rewind` on its cursors" (`schema/v1/schema.unstable.json#/$defs/RewindSessionRequest`).
The rows are gated on that behaviour (`capability="inferred:cursorRewind"`, documentation-only;
`session.rewind` is the *client's* capability, which the TCK advertises on the rewind connection
itself). They SKIP unless the agent announced a cursor that advertises `capabilities.rewind` on it,
and an agent that does is held to every rule. The connection and its steps are in
`_rewind_connection.py`; it is made once per run and every row judges the same traffic.

ACP-REWIND-001 also probes an announced cursor that does not advertise `rewind` when the agent
announced one: an agent whose every cursor advertises it is judged on the fabricated `cursorId` alone.
ACP-REWIND-004 is judged only when the rewind removed an entity the TCK could identify: it reads the
updates from `session_rewound` until a quiet period after the response, without sending a new prompt
(a rewind starts no work, and a later reuse of an ID could not be told from a defect).
"""

from __future__ import annotations

from typing import Any

import pytest

from tck.common.harness import Direction
from tck.v1.protocol import INVALID_PARAMS, METHOD_NOT_FOUND

from ._cursor_entities import reported_entity
from ._helpers import Reply, Rewind, announced_cursors, session_update_kind, skip_if_auth_required
from ._rewind_connection import RewindConnection, rewind_session


def _succeeded(reply: Reply) -> bool:
    return reply.result is not None


def _describe(reply: Reply) -> str:
    if reply.error is not None:
        return f"failed with code {reply.error_code!r}: {reply.error!r}"
    return f"answered {reply.entry.parsed!r}"


def _skip_without_rewind_cursor(connection: RewindConnection) -> None:
    if not connection.cursors:
        pytest.skip(
            "the agent announced no cursor with `capabilities.rewind` on the connection that advertises "
            "`session.rewind` (session rewind is an optional unstable feature)"
        )


def _require(connection: RewindConnection, outcome: Any, step: str, row: str, what: str) -> Any:
    """`outcome` when the step ran. Otherwise FAIL when this row's request got no answer, else SKIP:
    an earlier request ended the sequence."""
    if outcome is not None:
        return outcome
    if connection.unanswered == step:
        pytest.fail(f"{row}: {what} got no response")
    pytest.skip(f"{what} was not sent: the agent gave no answer to an earlier request")


def rejection_finding(label: str, rewind: Any) -> str | None:
    """`None` when `rewind` (a `send_rewind` outcome) is the `-32602` the docs require for `label`,
    else what the agent did instead."""
    reply = rewind.reply
    skip_if_auth_required(reply.entry, "session/rewind")
    if _succeeded(reply):
        return f"{label}: succeeded instead of failing with -32602 (the agent rewound, or acted as if it had)"
    if reply.error_code == INVALID_PARAMS:
        return None
    if reply.error_code == METHOD_NOT_FOUND:
        return f"{label}: failed with -32601 although the agent announced cursors that advertise `rewind`"
    return f"{label}: {_describe(reply)}, expected {INVALID_PARAMS} (Invalid params)"


def probe_findings(connection: RewindConnection) -> list[str]:
    """ACP-REWIND-001's findings: the fabricated `cursorId` and each probed cursor that did not
    advertise `rewind` when the request was sent. A probed cursor that a later `cursor_update` gave
    `rewind` is not judged (the agent may have accepted it from then on)."""
    probes = [("`session/rewind` with a `cursorId` the agent did not issue", connection.unissued)]
    final = {cursor.cursor_id: cursor for cursor in announced_cursors(connection.transcript, connection.session_id)}
    for cursor, rewind in connection.lacking:
        if not final[cursor.cursor_id].can_rewind:
            label = f"`session/rewind` at announced cursor {cursor.cursor_id!r}, which does not advertise `rewind`"
            probes.append((label, rewind))
    return [finding for label, rewind in probes if (finding := rejection_finding(label, rewind))]


@pytest.mark.requirement("ACP-REWIND-001")
async def test_rewind_at_an_unissued_or_non_rewind_cursor_is_rejected(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-REWIND-001. See module docstring and `probe_findings`. A success means the agent rewound
    anyway; any other code, or no response, is not the specified rejection. The probes break a client MUST
    on purpose (only pass an announced cursor that advertises the method), because the docs define the
    agent's answer."""
    connection = await rewind_session(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_without_rewind_cursor(connection)
    _require(
        connection, connection.unissued, "unissued", "ACP-REWIND-001", "session/rewind with an unissued `cursorId`"
    )
    findings = probe_findings(connection)
    if connection.unanswered == "lacking":
        findings.append("`session/rewind` at an announced cursor that does not advertise `rewind` got no response")
    assert not findings, "ACP-REWIND-001: " + "; ".join(findings)


def rewound_finding(connection: RewindConnection) -> str | None:
    """ACP-REWIND-002's finding: `None` when a `session_rewound` naming the rewound cursor arrived
    before the response, else what arrived instead."""
    rewind, target = connection.rewind, connection.target
    named = [index for index, update in rewind.rewound if update.get("cursorId") == target.cursor_id]
    if any(index < rewind.response_index for index in named):
        return None
    if named:
        return f"`session_rewound` for cursor {target.cursor_id!r} arrived only after the `session/rewind` response"
    if rewind.rewound:
        ids = [update.get("cursorId") for _, update in rewind.rewound]
        return f"`session_rewound` named {ids!r} instead of the rewound cursor {target.cursor_id!r}"
    return "the agent sent no `session_rewound` for the session before the `session/rewind` response"


def _first_rewind(connection: RewindConnection, row: str):
    """The first rewind, SKIPping when it was not sent, got an error, or did not succeed."""
    rewind = _require(connection, connection.rewind, "rewind", row, "session/rewind at an announced `rewind` cursor")
    skip_if_auth_required(rewind.reply.entry, "session/rewind")
    if not _succeeded(rewind.reply):
        pytest.skip(
            f"session/rewind at cursor {connection.target.cursor_id!r} {_describe(rewind.reply)}; the agent "
            "can stop accepting a cursor at any time (`docs/protocol/v1/draft/prompt-turn.mdx:688`), "
            "so nothing was judged"
        )
    return rewind


@pytest.mark.requirement("ACP-REWIND-002")
async def test_rewind_is_preceded_by_session_rewound(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-REWIND-002. See module docstring and `rewound_finding`. SKIPs when the rewind got an error."""
    connection = await rewind_session(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_without_rewind_cursor(connection)
    _first_rewind(connection, "ACP-REWIND-002")
    finding = rewound_finding(connection)
    assert finding is None, f"ACP-REWIND-002: {finding}"


def readvertised_rewind(connection: RewindConnection, rewind: Rewind, repeat: Rewind) -> bool:
    """Whether a `cursor_update` between the first rewind's request and the repeat's gave the target
    cursor `capabilities.rewind` again, so the client was told it may rewind there once more
    (`capabilities` is replaced by an object, `docs/protocol/v1/draft/prompt-turn.mdx:618`)."""
    for entry in connection.transcript[rewind.request_index + 1 : repeat.request_index]:
        if entry.direction is not Direction.RECEIVED or session_update_kind(entry, connection.session_id) != "cursor_update":
            continue
        update = entry.parsed["params"]["update"]
        capabilities = update.get("capabilities")
        if (
            update.get("cursorId") == connection.target.cursor_id
            and isinstance(capabilities, dict)
            and capabilities.get("rewind") is not None
        ):
            return True
    return False


@pytest.mark.requirement("ACP-REWIND-003")
async def test_repeating_a_rewind_is_rejected(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-REWIND-003. See module docstring: the second `session/rewind` at the cursor ACP-REWIND-002
    rewound at must fail with `-32602`. SKIPs when the first rewind did not succeed, or when a
    `cursor_update` gave the target `capabilities.rewind` again after the first rewind (the client
    was then told it may rewind there once more)."""
    connection = await rewind_session(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_without_rewind_cursor(connection)
    first = _first_rewind(connection, "ACP-REWIND-003")
    repeat = _require(connection, connection.repeat, "repeat", "ACP-REWIND-003", "the repeated session/rewind")
    if readvertised_rewind(connection, first, repeat):
        pytest.skip(
            f"a cursor_update gave cursor {connection.target.cursor_id!r} `capabilities.rewind` again after "
            "the first rewind, so the repeat was not a request the agent had to reject"
        )
    finding = rejection_finding(f"repeated `session/rewind` at cursor {connection.target.cursor_id!r}", repeat)
    assert finding is None, f"ACP-REWIND-003: {finding}"


def removed_entity_updates(connection: RewindConnection) -> list[tuple[int, str, str]]:
    """ACP-REWIND-004's findings: `(transcript index, type, ID)` of each update that reported a
    removed entity after the first `session_rewound`, up to the quiet period after the response."""
    rewind = connection.rewind
    first = min((index for index, _ in rewind.rewound), default=None)
    removed = set(connection.removed or ())
    if first is None:
        return []
    return [
        (index, *entity)
        for index, update in rewind.updates
        if index > first and (entity := reported_entity(update)) is not None and entity in removed
    ]


@pytest.mark.requirement("ACP-REWIND-004")
async def test_no_update_for_a_removed_entity_after_session_rewound(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-REWIND-004. See module docstring and `removed_entity_updates`. SKIPs when the rewind got
    an error, when the agent sent no `session_rewound` (ACP-REWIND-002's finding), or when it removed no
    entity the TCK could identify."""
    connection = await rewind_session(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_without_rewind_cursor(connection)
    rewind = _first_rewind(connection, "ACP-REWIND-004")
    if connection.removed is None:
        pytest.skip(
            f"the position of cursor {connection.target.cursor_id!r} could not be placed: its anchor is not "
            "of a defined type or position, or names an entity the session did not report"
        )
    if not connection.removed:
        pytest.skip(f"the rewind at cursor {connection.target.cursor_id!r} removes no reported entity")
    if not rewind.rewound:
        pytest.skip("the agent sent no `session_rewound`, so there is no point after which to judge")
    late = removed_entity_updates(connection)
    assert not late, "ACP-REWIND-004: updates for removed entities after `session_rewound`: " + "; ".join(
        f"{entity_type} {entity_id!r} at transcript index {index}" for index, entity_type, entity_id in late
    )
