"""Session-cursor conformance: ACP-CURSOR-001..004, and ACP-FORK-005 (the end-of-session fork cursor).

v2 has no client capability for cursors ("No Client capability is required in v2"), so the rows
share one connection that advertises nothing: `session/new`, two prompt turns, a quiet period (a
cursor may follow the turn's idle), two `session/resume`s of the same session with
`replayFrom: {"type": "start"}` (a full replay each, the windows of ACP-CURSOR-001, -002 and -004),
and a `session/fork` probe with a fabricated `cursorId` when `fork` is advertised. It is made once
per run and every row judges the same traffic. Cursors are unstable and optional ("An Agent that
supports cursors announces them"), so an agent that announces none SKIPs ACP-CURSOR-001, -002 and
-004. ACP-CURSOR-003 is literal: it probes every agent that advertises `fork`, and also, on the
rewind connection (`_rewind_connection.py`), `session/fork` at an announced cursor that advertises
`rewind` but not `fork` when the agent announced one. A turn that
outlasts `--timeout` FAILs every row, like any broken setup. ACP-FORK-005 (ADVISORY, gated on
`fork`) judges the same traffic: the end of each prompt turn (before its idle `state_update`) and
the end of each replay must have announced a fork-capable cursor `after` the last entity.

The state of ACP-CURSOR-001 and -002 starts afresh at each successful resume request: on a full
replay the client discards its cursors and rebuilds them from the replayed `cursor_update`s
(session-setup.mdx:340), and the replay re-delivers entities before the cursors anchored to them
(`docs/protocol/v2/draft/session-setup.mdx:338`). ACP-CURSOR-001 demands a replayed
anchor only inside the replay, up to `replay_complete` (or the response); ACP-CURSOR-004 compares
each resume's traffic up to the next request.

The connection's mock client answers any agent -> client request with `-32601`, as everywhere.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

import pytest

from tck.common.harness import AgentExited, AgentTimeout, Direction
from tck.common.plugin import reraise_cached
from tck.v2.protocol import INVALID_PARAMS

from ._cursor_entities import ENTITY_OF_UPDATE, anchored_entity
from ._helpers import (
    AnnouncedCursor,
    announced_cursors,
    connected_agent,
    drain_quiet,
    iter_messages,
    new_session,
    quiet_period,
    resume_session,
    run_prompt,
    session_updates,
    skip_if_auth_required,
    skip_if_auth_required_msg,
)
from ._rewind_connection import RewindExchange, rewind_exchange

_FIRST_PROMPT_TEXT = "Describe the layout of this project."
_SECOND_PROMPT_TEXT = "Now suggest where to start reading the code."

_CONNECTION_KEY = pytest.StashKey[dict[str, Any]]()
"""The run's one connection, in `config.stash`: `connection` once it completed, or `error` (the
exception it ended with), so every row sees the same outcome."""


@dataclass(frozen=True)
class CursorsConnection:
    transcript: list
    session_id: str
    resumes: tuple[tuple[int, int, bool], ...]
    """`(request index, end index, succeeded)` of each full-replay `session/resume`: the end is the
    next request the TCK sent, or the end of the transcript."""
    fork: tuple[int, dict | None] | None
    """`(request index, parsed response or None if it never came)` of the `session/fork` probe,
    `None` when it was not sent (no `fork` capability)."""
    turn_ends: tuple[int, ...] = ()
    """The transcript index of the idle `state_update` that ended each prompt turn, in order (a
    turn that ended with an error and no idle has none). The prompts precede the resumes, so the
    session's updates from the start of the transcript belong to the window of each."""


def _request_index(transcript: list, start: int, method: str) -> int:
    """The index of the first request of `method` the TCK sent at or after `start`."""
    for index in range(start, len(transcript)):
        entry = transcript[index]
        if (
            entry.direction is Direction.SENT
            and isinstance(entry.parsed, dict)
            and entry.parsed.get("method") == method
        ):
            return index
    return start


async def _make_connection(agent_launch, init_result, tmp_path) -> CursorsConnection:
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        turns = [
            await run_prompt(agent, session_id, [{"type": "text", "text": text}], timeout=timeout)
            for text in (_FIRST_PROMPT_TEXT, _SECOND_PROMPT_TEXT)
        ]
        await drain_quiet(agent, quiet_period(timeout))
        starts: list[tuple[int, bool]] = []
        for _ in range(2):
            before = len(agent.transcript)
            try:
                response, _updates = await resume_session(
                    agent, session_id, tmp_path, replay_from={"type": "start"}, timeout=timeout, skip_on_auth=False
                )
            except (AgentTimeout, AgentExited):
                starts.append((_request_index(agent.transcript, before, "session/resume"), False))
                break  # the resume rows' finding; judge the traffic seen
            parsed = response.parsed
            starts.append(
                (
                    _request_index(agent.transcript, before, "session/resume"),
                    isinstance(parsed, dict) and "result" in parsed,
                )
            )
        fork = None
        capabilities = init_result.get("capabilities") if isinstance(init_result, dict) else None
        session_caps = capabilities.get("session") if isinstance(capabilities, dict) else None
        if isinstance(session_caps, dict) and session_caps.get("fork") not in (None, False):
            fork_id = await agent.send_request(
                "session/fork",
                {"sessionId": session_id, "cursorId": f"tck-unissued-{uuid.uuid4().hex}", "cwd": str(tmp_path)},
            )
            probe_at = _request_index(agent.transcript, len(agent.transcript) - 1, "session/fork")
            try:
                entry = await agent.wait_for_response(fork_id, timeout=timeout)
                fork = (probe_at, entry.parsed if isinstance(entry.parsed, dict) else {})
            except (AgentTimeout, AgentExited):
                fork = (probe_at, None)
        transcript = list(agent.transcript)
    ends = [index for index, _ in starts[1:]] + [fork[0] if fork is not None else len(transcript)]
    resumes = tuple((start, end, ok) for (start, ok), end in zip(starts, ends))
    turn_ends = tuple(turn.idle_index for turn in turns if turn.idle_index is not None)
    return CursorsConnection(transcript, session_id, resumes, fork, turn_ends)


async def cursors_connection(request, agent_launch, agent_initialize_result, tmp_path) -> CursorsConnection:
    """The connection described in the module docstring, made by the first row that asks and
    reused by the rest. An error or SKIP that ended it is re-raised for each row."""
    cache = request.config.stash.setdefault(_CONNECTION_KEY, {})
    if "error" in cache:
        reraise_cached(cache["error"])
    if "connection" not in cache:
        try:
            cache["connection"] = await _make_connection(agent_launch, agent_initialize_result.result, tmp_path)
        except BaseException as exc:
            cache["error"] = exc
            raise
    return cache["connection"]


def _replay_end(connection: CursorsConnection, start: int, end: int) -> int:
    """The index just past the replay of the resume requested at `start`: past its
    `replay_complete` on the session, else at its response, else `end`."""
    request_id = connection.transcript[start].parsed.get("id")
    for index in range(start + 1, end):
        entry = connection.transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        if entry.matches_id(request_id):
            return index
        for message in iter_messages(entry):
            params = message.get("params")
            if message.get("method") != "session/update" or not isinstance(params, dict):
                continue
            update = params.get("update")
            if (
                params.get("sessionId") == connection.session_id
                and isinstance(update, dict)
                and update.get("sessionUpdate") == "replay_complete"
            ):
                return index + 1
    return end


def _walk(connection: CursorsConnection):
    """Yield `("reset", None)` at each successful full-replay `session/resume` request,
    `("replay_end", None)` where its replay ends (`_replay_end`), and `(kind, update)` for each
    `session/update` of the TCK's session, in wire order."""
    resets = {start for start, _end, ok in connection.resumes if ok}
    replay_ends = {_replay_end(connection, start, end) for start, end, ok in connection.resumes if ok}
    for index, entry in enumerate(connection.transcript):
        if index in replay_ends:
            yield "replay_end", None
        if index in resets:
            yield "reset", None
        if entry.direction is not Direction.RECEIVED:
            continue
        for message in iter_messages(entry):
            params = message.get("params")
            if message.get("method") != "session/update" or not isinstance(params, dict):
                continue
            update = params.get("update")
            if (
                params.get("sessionId") == connection.session_id
                and isinstance(update, dict)
                and isinstance(update.get("sessionUpdate"), str)
            ):
                yield update["sessionUpdate"], update
    if len(connection.transcript) in replay_ends:
        yield "replay_end", None


def _skip_if_no_cursor(connection: CursorsConnection) -> None:
    if not any(kind == "cursor_update" for kind, _ in _walk(connection)):
        pytest.skip("the agent sent no cursor_update")


def _anchor_identity(anchor: dict) -> dict:
    return {key: value for key, value in anchor.items() if key != "_meta"}


def anchor_problems(connection: CursorsConnection) -> list[str]:
    """ACP-CURSOR-001's findings, in wire order. The first update seen for a `cursorId` since the
    start of the session or its last successful full replay must carry an object `anchor` (a
    replayed update "carries the cursor's `capabilities` and `anchor`, like a first update"); a
    later non-null anchor must equal it (`_meta` aside). After a replay ends, an anchor-less update
    for a cursor anchored before it is not judged: the agent may clear the `capabilities` of a
    cursor it stopped accepting, and such a cursor is left out of the replay."""
    anchors: dict[Any, dict] = {}
    earlier: set[Any] = set()
    in_replay = False
    problems = []
    for kind, update in _walk(connection):
        if kind == "reset":
            earlier |= anchors.keys()
            anchors, in_replay = {}, True
        elif kind == "replay_end":
            in_replay = False
        elif kind == "cursor_update" and isinstance(update.get("cursorId"), str):
            cursor_id, anchor = update["cursorId"], update.get("anchor")
            if cursor_id not in anchors:
                if isinstance(anchor, dict):
                    anchors[cursor_id] = _anchor_identity(anchor)
                elif in_replay or cursor_id not in earlier:
                    problems.append(f"first update for cursor {cursor_id!r} has no `anchor` (got {anchor!r})")
            elif isinstance(anchor, dict) and _anchor_identity(anchor) != anchors[cursor_id]:
                problems.append(
                    f"cursor {cursor_id!r} moved from {anchors[cursor_id]!r} to {_anchor_identity(anchor)!r}"
                )
    return list(dict.fromkeys(problems))


@pytest.mark.requirement("ACP-CURSOR-001")
@pytest.mark.capability("capabilities.session")
async def test_anchor_comes_first_and_never_changes(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-001. See module docstring and `anchor_problems`."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_if_no_cursor(connection)
    problems = anchor_problems(connection)
    assert not problems, "ACP-CURSOR-001: " + "; ".join(problems)


def unreported_anchor_problems(connection: CursorsConnection) -> list[str]:
    """ACP-CURSOR-002's findings, in wire order. An entity is reported by a `session/update` of
    `ENTITY_OF_UPDATE` carrying its ID; the set starts afresh at each successful full-replay resume
    (the replay re-delivers entities before their cursors). A defined-`type` anchor without its ID
    field is a schema defect, not judged here."""
    reported: set[tuple[str, Any]] = set()
    problems = []
    for kind, update in _walk(connection):
        if kind == "reset":
            reported = set()
        elif kind in ENTITY_OF_UPDATE:
            entity_type, field = ENTITY_OF_UPDATE[kind]
            if isinstance(update.get(field), str):
                reported.add((entity_type, update[field]))
        elif kind == "cursor_update":
            entity = anchored_entity(update.get("anchor"))
            if entity is not None and isinstance(entity[1], str) and entity not in reported:
                problems.append(
                    f"cursor {update.get('cursorId')!r} is anchored to {entity[0]} {entity[1]!r}, "
                    "which was not reported on the session before"
                )
    return list(dict.fromkeys(problems))


@pytest.mark.requirement("ACP-CURSOR-002")
@pytest.mark.capability("capabilities.session")
async def test_anchor_names_an_entity_already_reported(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-002. See module docstring and `unreported_anchor_problems`."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    _skip_if_no_cursor(connection)
    problems = unreported_anchor_problems(connection)
    assert not problems, "ACP-CURSOR-002: " + "; ".join(problems)


def rewind_only_fork_finding(exchange: RewindExchange) -> str | None:
    """ACP-CURSOR-003's extra finding, `None` when the probe was not sent or got the `-32602` the
    docs require: `session/fork` at an announced cursor that advertises `rewind` but not `fork`
    (an Agent rejects a request "when the cursor does not support that method",
    `docs/protocol/v2/draft/prompt-lifecycle.mdx:1023`)."""
    if exchange.fork_probe is None:
        return "session/fork at a rewind-only cursor got no response" if exchange.unanswered == "fork" else None
    cursor, reply = exchange.fork_probe
    skip_if_auth_required(reply.entry, "session/fork")
    label = f"session/fork at cursor {cursor.cursor_id!r}, which advertises `rewind` but not `fork`"
    if reply.error_code == INVALID_PARAMS:
        return None
    if reply.error is None:
        return f"{label}, succeeded (the agent forked anyway) instead of failing with -32602: {reply.entry.parsed!r}"
    return (
        f"{label}, failed with code {reply.error_code!r}, expected {INVALID_PARAMS} (Invalid params): "
        f"{reply.error!r}"
    )


@pytest.mark.requirement("ACP-CURSOR-003")
@pytest.mark.capability("capabilities.session.fork")
async def test_fork_with_unissued_cursor_id_is_rejected(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-003. See module docstring: a fabricated `cursorId` (decision: literal, so even
    an agent that sent no cursor is probed). Only `-32602` passes. A success means the agent forked
    anyway; any other error code, or no response, is not the specified rejection. Then, on the rewind
    connection, a cursor that does not support forking gets the same answer (`rewind_only_fork_finding`);
    that part is not judged when the agent announced no such cursor."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    assert connection.fork is not None, "the fork probe was not sent although `fork` is advertised"
    _, response = connection.fork
    assert response is not None, "ACP-CURSOR-003: session/fork with an unissued `cursorId` got no response"
    skip_if_auth_required_msg(response, "session/fork")
    error = response.get("error")
    assert isinstance(error, dict), (
        "ACP-CURSOR-003: session/fork with an unissued `cursorId` succeeded (the agent forked "
        f"anyway) instead of failing with -32602: {response!r}"
    )
    assert error.get("code") == INVALID_PARAMS, (
        f"ACP-CURSOR-003: session/fork with an unissued `cursorId` failed with code {error.get('code')!r}, "
        f"expected {INVALID_PARAMS} (Invalid params): {error!r}"
    )
    finding = rewind_only_fork_finding(await rewind_exchange(request, agent_launch, agent_initialize_result, tmp_path))
    assert finding is None, f"ACP-CURSOR-003: {finding}"


def _replayed_cursors(connection: CursorsConnection, window: tuple[int, int]) -> dict[str, tuple[str, ...]]:
    """The cursors a replay delivered, keyed by their anchor (`type`, entity ID, `position`) and
    valued with their `cursorId`s in order. A cursor with no object anchor is left out."""
    start, end = window
    keyed: dict[str, list[str]] = {}
    for index in range(start, end):
        entry = connection.transcript[index]
        if entry.direction is not Direction.RECEIVED:
            continue
        for message in iter_messages(entry):
            params = message.get("params")
            update = params.get("update") if isinstance(params, dict) else None
            if (
                message.get("method") == "session/update"
                and isinstance(params, dict)
                and params.get("sessionId") == connection.session_id
                and isinstance(update, dict)
                and update.get("sessionUpdate") == "cursor_update"
                and isinstance(update.get("cursorId"), str)
                and isinstance(update.get("anchor"), dict)
            ):
                key = repr(sorted(_anchor_identity(update["anchor"]).items()))
                ids = keyed.setdefault(key, [])
                if update["cursorId"] not in ids:
                    ids.append(update["cursorId"])
    return {key: tuple(ids) for key, ids in keyed.items()}


@pytest.mark.requirement("ACP-CURSOR-004")
@pytest.mark.capability("capabilities.session")
async def test_cursor_ids_are_stable_across_replays(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-004. Compares the cursors the two full-replay resumes delivered
    (`_replayed_cursors`). SKIPs when fewer than two resumes succeeded or no anchor appears in both
    replays (an agent without cursors, or one whose anchors changed across the replay, which the
    spec allows)."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    if len(connection.resumes) < 2 or not all(ok for _, _, ok in connection.resumes):
        pytest.skip("fewer than two full-replay session/resume exchanges succeeded")
    first = _replayed_cursors(connection, connection.resumes[0][:2])
    second = _replayed_cursors(connection, connection.resumes[1][:2])
    shared = first.keys() & second.keys()
    if not shared:
        pytest.skip("no cursor anchor appears in both replays")
    changed = [f"anchor {key}: {first[key]!r} then {second[key]!r}" for key in sorted(shared) if first[key] != second[key]]
    assert not changed, "ACP-CURSOR-004: the same anchor got a different `cursorId` on the next replay: " + "; ".join(
        changed
    )


def last_entity(transcript: list, session_id: str, window: tuple[int, int]) -> tuple[str, str] | None:
    """`(type, ID)` of the entity `session_id`'s updates in `window` (`[start, end)` transcript
    indices) reported last, entities ordered by their first report (`ENTITY_OF_UPDATE`): a later
    update of an entity already reported does not move it. `None` when the window reported no
    entity, or the last one carries no string ID to anchor to (such a window is not judged)."""
    seen: set[tuple[str, Any]] = set()
    last: tuple[str, Any] | None = None
    for _index, update in session_updates(transcript, session_id, start=window[0], end=window[1]):
        kind = update.get("sessionUpdate")
        if kind not in ENTITY_OF_UPDATE:
            continue
        entity_type, field = ENTITY_OF_UPDATE[kind]
        entity_id = update.get(field)
        entity = (entity_type, entity_id if isinstance(entity_id, str) else None)
        if entity[1] is None or entity not in seen:
            seen.add(entity)
            last = entity
    return last if last is not None and last[1] is not None else None


def end_cursors(transcript: list, session_id: str, window: tuple[int, int]) -> list[AnnouncedCursor] | None:
    """The cursors `session_id` announced in `window` that advertise `capabilities.fork` and sit
    `after` the window's last entity (`last_entity`), by first announcement: the end-of-session
    fork cursors (`session-fork.mdx:122`). `None` when the window is not judged."""
    entity = last_entity(transcript, session_id, window)
    if entity is None:
        return None
    return [
        cursor
        for cursor in announced_cursors(transcript[window[0] : window[1]], session_id)
        if cursor.can_fork
        and cursor.anchor is not None
        and cursor.anchor.get("position") == "after"
        and anchored_entity(cursor.anchor) == entity
    ]


def end_cursor_findings(connection: CursorsConnection) -> tuple[int, list[str]]:
    """ACP-FORK-005's `(windows judged, findings)`: the end of each prompt turn (from the session's
    start to its idle `state_update`, so a cursor sent before the idle counts) and of each successful
    full-replay resume (up to `_replay_end`) needs an end cursor (`end_cursors`)."""
    windows = [(f"prompt turn {number}", (0, end)) for number, end in enumerate(connection.turn_ends, 1)]
    windows += [
        (f"session/resume replay {number}", (start, _replay_end(connection, start, end)))
        for number, (start, end, ok) in enumerate((resume for resume in connection.resumes if resume[2]), 1)
    ]
    judged, problems = 0, []
    for label, window in windows:
        cursors = end_cursors(connection.transcript, connection.session_id, window)
        if cursors is None:
            continue
        judged += 1
        if not cursors:
            entity = last_entity(connection.transcript, connection.session_id, window)
            problems.append(
                f"the end of {label} announced no cursor with `capabilities.fork` anchored `after` the last "
                f"entity ({entity[0]} {entity[1]!r}) before the "
                + ("idle `state_update`" if label.startswith("prompt") else "end of the replay")
            )
    return judged, problems


def missing_fork_end_cursor(connection: CursorsConnection) -> str | None:
    """ACP-FORK-005's outright finding: a prompt turn of the TCK's session ended, yet the agent
    announced no cursor with `capabilities.fork` anchored `after` an entity at all, whether or not
    the turn reported an entity ID. `None` when no turn ended, or one was announced."""
    if not connection.turn_ends:
        return None
    announced = announced_cursors(connection.transcript, connection.session_id)
    if any(
        cursor.can_fork and cursor.anchor is not None and cursor.anchor.get("position") == "after"
        for cursor in announced
    ):
        return None
    seen = (
        f"cursors announced: {[(c.cursor_id, c.capabilities, c.anchor) for c in announced]!r}"
        if announced
        else "no cursor_update at all"
    )
    return (
        "the agent advertises `session.fork` and a prompt turn ended, but it announced no cursor with "
        f"`capabilities.fork` anchored `after` an entity ({seen})"
    )


@pytest.mark.requirement("ACP-FORK-005")
@pytest.mark.capability("capabilities.session.fork")
async def test_turn_and_replay_ends_announce_a_fork_cursor(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-FORK-005 (ADVISORY). See module docstring and `end_cursor_findings`. v2 needs no client
    capability for cursors, so a prompt turn that ended while the agent announced no fork-capable
    `after` cursor at all fails the SHOULD outright (`missing_fork_end_cursor`, `session-fork.mdx:122`).
    Otherwise SKIPs when no turn or replay ended with an entity that carries an ID."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    missing = missing_fork_end_cursor(connection)
    assert missing is None, f"ACP-FORK-005: {missing}"
    judged, problems = end_cursor_findings(connection)
    if judged == 0:
        pytest.skip("no prompt turn or replay ended with an entity that has an ID to anchor a cursor to")
    assert not problems, "ACP-FORK-005: " + "; ".join(problems)
