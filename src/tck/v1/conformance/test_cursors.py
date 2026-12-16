"""Session-cursor conformance: ACP-CURSOR-001..004, and ACP-FORK-005 (the end-of-session fork cursor).

Cursors are only sent to a client that advertised `clientCapabilities.session.cursors`, which
every other connection in this suite leaves out (ACP-CLIENTCAP-009 depends on that). So the rows
share one connection that advertises `session: {cursors: {}}` and nothing else: `session/new`, two
prompt turns (the first prompt of a session has no position before it to anchor a cursor to), a
quiet period, `session/load` twice when `loadSession` is advertised, and a `session/fork` probe
with a fabricated `cursorId` when `fork` is advertised. It is made once per run and every row
judges the same traffic. Cursors are unstable and optional ("an Agent that supports cursors
announces them"), so an agent that announces none passes ACP-CURSOR-001/002 vacuously and SKIPs
ACP-CURSOR-004. ACP-CURSOR-003 is literal: it probes every agent that advertises `fork`, and also, on the
rewind connection (`_rewind_connection.py`), `session/fork` at an announced cursor that advertises
`rewind` but not `fork` when the agent announced one. A turn
that outlasts `--timeout` FAILs every row, like any broken setup. ACP-FORK-005 (ADVISORY, gated on
`fork`) judges the same traffic: each prompt turn's end and each replay's end must have announced a
fork-capable cursor `after` the last entity, and an agent that announced no such cursor at all fails.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

import pytest

from tck.common.harness import AgentExited, AgentTimeout, Direction
from tck.common.plugin import capability_is_supported, register_active_process, reraise_cached
from tck.v1.protocol import INVALID_PARAMS

from ._cursor_entities import ENTITY_OF_UPDATE, anchored_entity
from ._helpers import (
    AnnouncedCursor,
    announced_cursors,
    connected_agent,
    new_session,
    quiet_period,
    run_prompt,
    session_update_kind,
    skip_if_auth_required,
    skip_if_auth_required_msg,
    skip_if_version_mismatch,
)
from ._rewind_connection import RewindConnection, rewind_session

_FIRST_PROMPT_TEXT = "Describe the layout of this project."
_SECOND_PROMPT_TEXT = "Now suggest where to start reading the code."

_CONNECTION_KEY = pytest.StashKey[dict[str, Any]]()
"""The run's one connection, in `config.stash`: `connection` once it completed, or `error` (the
exception it ended with), so every row sees the same outcome."""


@dataclass(frozen=True)
class CursorsConnection:
    transcript: list
    session_id: str
    loads: tuple[tuple[int, int], ...]
    """The `[start, end)` transcript range of each `session/load` exchange: from the request to the
    next request the TCK sent, or the end. Empty when `loadSession` is not advertised."""
    fork: tuple[int, dict | None] | None
    """`(request index, parsed response or None if it never came)` of the `session/fork` probe,
    `None` when it was not sent (no `fork` capability)."""


async def _drain(agent, seconds: float) -> None:
    try:
        await agent.wait_for_message(lambda _entry: False, timeout=seconds)
    except (AgentTimeout, AgentExited):
        pass


async def _make_connection(agent_launch, init_result, tmp_path) -> CursorsConnection:
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch, client_capabilities={"session": {"cursors": {}}}) as agent:
        register_active_process(agent)
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        await run_prompt(agent, session_id, [{"type": "text", "text": _FIRST_PROMPT_TEXT}], timeout=timeout)
        await run_prompt(agent, session_id, [{"type": "text", "text": _SECOND_PROMPT_TEXT}], timeout=timeout)
        await _drain(agent, quiet_period(timeout))
        loads: list[int] = []
        if init_result is not None and capability_is_supported(
            init_result, "agentCapabilities.loadSession", boolean=True
        ):
            for _ in range(2):
                load_id = await agent.send_request(
                    "session/load", {"sessionId": session_id, "cwd": str(tmp_path), "mcpServers": []}
                )
                loads.append(len(agent.transcript) - 1)
                try:
                    await agent.wait_for_response(load_id, timeout=timeout)
                except (AgentTimeout, AgentExited):
                    break  # ACP-LOAD-001's finding; judge the traffic seen
        fork = None
        if init_result is not None and capability_is_supported(
            init_result, "agentCapabilities.sessionCapabilities.fork"
        ):
            fork_id = await agent.send_request(
                "session/fork",
                {
                    "sessionId": session_id,
                    "cursorId": f"tck-unissued-{uuid.uuid4().hex}",
                    "cwd": str(tmp_path),
                    "mcpServers": [],
                },
            )
            probe_at = len(agent.transcript) - 1
            try:
                entry = await agent.wait_for_response(fork_id, timeout=timeout)
                fork = (probe_at, entry.parsed if isinstance(entry.parsed, dict) else {})
            except (AgentTimeout, AgentExited):
                fork = (probe_at, None)
        transcript = list(agent.transcript)
    ends = [*loads[1:], fork[0] if fork is not None else len(transcript)]
    windows = tuple(zip(loads, ends))
    return CursorsConnection(transcript, session_id, windows, fork)


async def cursors_connection(request, agent_launch, agent_initialize_result, tmp_path) -> CursorsConnection:
    """The connection described in the module docstring, made by the first row that asks and
    reused by the rest. An error or SKIP that ended it is re-raised for each row. An agent that
    did not negotiate v1 SKIPs (`VERSION-MISMATCH:`)."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    cache = request.config.stash.setdefault(_CONNECTION_KEY, {})
    if "error" in cache:
        reraise_cached(cache["error"])
    if "connection" not in cache:
        try:
            cache["connection"] = await _make_connection(agent_launch, init_result, tmp_path)
        except BaseException as exc:
            cache["error"] = exc
            raise
    return cache["connection"]


def _session_events(connection: CursorsConnection) -> list[tuple[int, str, dict]]:
    """`(transcript index, sessionUpdate kind, update)` of each `session/update` for the session
    the TCK created, in wire order."""
    events = []
    for index, entry in enumerate(connection.transcript):
        msg = entry.parsed
        if entry.direction is not Direction.RECEIVED or not (
            isinstance(msg, dict) and msg.get("method") == "session/update"
        ):
            continue
        params = msg.get("params")
        if not isinstance(params, dict) or params.get("sessionId") != connection.session_id:
            continue
        update = params.get("update")
        if isinstance(update, dict) and isinstance(update.get("sessionUpdate"), str):
            events.append((index, update["sessionUpdate"], update))
    return events


def _successful_loads(connection: CursorsConnection) -> dict[int, int]:
    """The transcript index of each `session/load` request that got a success response, mapped to
    the index of that response: the session's replayed state starts afresh at the request, and
    the replay ends at the response. A failed or unanswered load rebuilds nothing."""
    loads = {}
    for start, end in connection.loads:
        request_id = connection.transcript[start].parsed.get("id")
        for index in range(start + 1, end):
            entry = connection.transcript[index]
            if entry.direction is Direction.RECEIVED and entry.matches_id(request_id):
                if isinstance(entry.parsed, dict) and "result" in entry.parsed:
                    loads[start] = index
                break
    return loads


def _walk(connection: CursorsConnection):
    """Yield `("reset", None)` at each successful `session/load` request, `("replay_end", None)`
    at its response, and `(kind, update)` for each `session/update` of the TCK's session, in wire
    order."""
    loads = _successful_loads(connection)
    marks = {start: "reset" for start in loads} | {end: "replay_end" for end in loads.values()}
    events = {index: (kind, update) for index, kind, update in _session_events(connection)}
    for index in sorted(marks.keys() | events.keys()):
        if index in marks:
            yield marks[index], None
        if index in events:
            yield events[index]


def _anchor_identity(anchor: dict) -> dict:
    return {key: value for key, value in anchor.items() if key != "_meta"}


def anchor_problems(connection: CursorsConnection) -> list[str]:
    """ACP-CURSOR-001's findings, in wire order. The first update seen for a `cursorId` since the
    start of the session or its last successful load must carry an object `anchor`; a later
    non-null anchor must equal it (`_meta` aside). A replayed update "carries the cursor's
    `capabilities` and `anchor`, like a first update", so the first one inside a load's replay
    needs its anchor too. After the load's response, an anchor-less update for a cursor anchored
    before the load is not judged: the agent may clear the `capabilities` of a cursor it stopped
    accepting, and such a cursor is left out of the replay."""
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
async def test_anchor_comes_first_and_never_changes(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-001. See module docstring and `anchor_problems`."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    problems = anchor_problems(connection)
    assert not problems, "ACP-CURSOR-001: " + "; ".join(problems)


def unreported_anchor_problems(connection: CursorsConnection) -> list[str]:
    """ACP-CURSOR-002's findings, in wire order. An entity is reported by a `session/update` of
    `ENTITY_OF_UPDATE` carrying its ID; the set starts afresh at each successful `session/load`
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
async def test_anchor_names_an_entity_already_reported(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-002. See module docstring and `unreported_anchor_problems`."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    problems = unreported_anchor_problems(connection)
    assert not problems, "ACP-CURSOR-002: " + "; ".join(problems)


def rewind_only_fork_finding(connection: RewindConnection) -> str | None:
    """ACP-CURSOR-003's extra finding, `None` when the probe was not sent or got the `-32602` the
    docs require: `session/fork` at an announced cursor that advertises `rewind` but not `fork`
    ("when the cursor does not support that method", `docs/protocol/v1/draft/prompt-turn.mdx:680`)."""
    if connection.fork_probe is None:
        return "session/fork at a rewind-only cursor got no response" if connection.unanswered == "fork" else None
    cursor, reply = connection.fork_probe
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
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_fork_with_unissued_cursor_id_is_rejected(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-003. See module docstring: a fabricated `cursorId` (decision: literal, so even
    an agent that sent no cursor is probed). Only `-32602` passes. A success means the agent forked
    anyway; any other error code, or no response, is not the specified rejection. Then, on the rewind
    connection, a cursor that does not support forking gets the same answer (`rewind_only_fork_finding`)."""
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
    finding = rewind_only_fork_finding(await rewind_session(request, agent_launch, agent_initialize_result, tmp_path))
    assert finding is None, f"ACP-CURSOR-003: {finding}"


def _replayed_cursor_ids(connection: CursorsConnection, window: tuple[int, int]) -> dict[tuple, tuple[str, ...]]:
    """The cursors a load replayed, keyed by `(anchor type, position, ordinal of the entity among
    the replayed entities of that type)` and valued with their `cursorId`s in order. A cursor
    whose anchored entity the replay did not report, or whose anchor is not of a defined type,
    cannot be placed and is left out."""
    start, end = window
    ordinals: dict[str, dict[Any, int]] = {}
    keyed: dict[tuple, list[str]] = {}
    for index, kind, update in _session_events(connection):
        if not start <= index < end:
            continue
        if kind in ENTITY_OF_UPDATE:
            entity_type, field = ENTITY_OF_UPDATE[kind]
            if isinstance(update.get(field), str):
                known = ordinals.setdefault(entity_type, {})
                known.setdefault(update[field], len(known))
        elif kind == "cursor_update" and isinstance(update.get("cursorId"), str):
            entity = anchored_entity(update.get("anchor"))
            ordinal = ordinals.get(entity[0], {}).get(entity[1]) if entity is not None else None
            if ordinal is not None:
                key = (entity[0], update["anchor"].get("position"), ordinal)
                ids = keyed.setdefault(key, [])
                if update["cursorId"] not in ids:
                    ids.append(update["cursorId"])
    return {key: tuple(ids) for key, ids in keyed.items()}


def compared_loads(connection: CursorsConnection) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """The windows of the first two `session/load`s when both succeeded, else `None`: a failed
    load replays nothing to compare."""
    loads = _successful_loads(connection)
    windows = [window for window in connection.loads[:2] if window[0] in loads]
    return (windows[0], windows[1]) if len(windows) == 2 else None


@pytest.mark.requirement("ACP-CURSOR-004")
@pytest.mark.capability("agentCapabilities.loadSession", boolean=True)
async def test_cursor_ids_are_stable_across_loads(request, agent_launch, agent_initialize_result, tmp_path):
    """ACP-CURSOR-004. Compares the cursors the two `session/load`s replayed (`_replayed_cursor_ids`).
    SKIPs when either load did not succeed (`compared_loads`), or when the first replayed none (an
    agent without cursors). Positions only one load replayed are not compared."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    windows = compared_loads(connection)
    if windows is None:
        pytest.skip("fewer than two session/load exchanges succeeded")
    first = _replayed_cursor_ids(connection, windows[0])
    if not first:
        pytest.skip("the first session/load replayed no cursor with a placeable anchor")
    second = _replayed_cursor_ids(connection, windows[1])
    changed = [
        f"{key[0]} {key[1]!r} #{key[2]}: {ids!r} then {second[key]!r}"
        for key, ids in first.items()
        if key in second and second[key] != ids
    ]
    assert not changed, "ACP-CURSOR-004: the same position got a different `cursorId` on the next load: " + "; ".join(
        changed
    )


def last_entity(
    transcript: list, session_id: str, window: tuple[int, int]
) -> tuple[str, str] | None:
    """`(type, ID)` of the entity `session_id`'s updates in `window` (`[start, end)` transcript
    indices) reported last, entities ordered by their first report (`ENTITY_OF_UPDATE`): a later
    update of an entity already reported does not move it. `None` when the window reported no
    entity, or the last one carries no string ID to anchor to (such a window is not judged)."""
    seen: set[tuple[str, Any]] = set()
    last: tuple[str, Any] | None = None
    for entry in transcript[window[0] : window[1]]:
        if entry.direction is not Direction.RECEIVED:
            continue
        kind = session_update_kind(entry, session_id)
        if kind not in ENTITY_OF_UPDATE:
            continue
        entity_type, field = ENTITY_OF_UPDATE[kind]
        entity_id = entry.parsed["params"]["update"].get(field)
        entity = (entity_type, entity_id if isinstance(entity_id, str) else None)
        if entity[1] is None or entity not in seen:
            seen.add(entity)
            last = entity
    return last if last is not None and last[1] is not None else None


def end_cursors(transcript: list, session_id: str, window: tuple[int, int]) -> list[AnnouncedCursor] | None:
    """The cursors `session_id` announced in `window` that advertise `capabilities.fork` and sit
    `after` the window's last entity (`last_entity`), by first announcement: the end-of-session
    fork cursors (`session-fork.mdx:115`). `None` when the window is not judged."""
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


def _turn_windows(connection: CursorsConnection) -> list[tuple[str, tuple[int, int]]]:
    """`(label, (start, end))` for each `session/prompt` of the TCK's session that got a result:
    the window runs from the session's start (or its last successful load before the prompt, which
    rebuilt the session) to the response, so a cursor announced before the response counts."""
    loads = _successful_loads(connection)
    windows = []
    for index, entry in enumerate(connection.transcript):
        message = entry.parsed
        if entry.direction is not Direction.SENT or not (
            isinstance(message, dict) and message.get("method") == "session/prompt"
        ):
            continue
        params = message.get("params")
        if not isinstance(params, dict) or params.get("sessionId") != connection.session_id:
            continue
        response = next(
            (
                later
                for later in range(index + 1, len(connection.transcript))
                if connection.transcript[later].direction is Direction.RECEIVED
                and connection.transcript[later].matches_id(message.get("id"))
            ),
            None,
        )
        if response is None or "result" not in connection.transcript[response].parsed:
            continue
        start = max((load for load in loads if load < index), default=0)
        windows.append((f"prompt turn {len(windows) + 1}", (start, response)))
    return windows


def end_cursor_findings(connection: CursorsConnection) -> tuple[int, list[str]]:
    """ACP-FORK-005's `(windows judged, findings)`: each turn end and each successful load's replay
    end is a window (`_turn_windows`, `_successful_loads`) that needs an end cursor (`end_cursors`)."""
    windows = _turn_windows(connection)
    windows += [
        (f"session/load replay {number}", (start, end))
        for number, (start, end) in enumerate(sorted(_successful_loads(connection).items()), 1)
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
                + ("`session/prompt` response" if label.startswith("prompt") else "`session/load` response")
            )
    return judged, problems


def missing_fork_end_cursor(connection: CursorsConnection) -> str | None:
    """ACP-FORK-005's outright finding: a prompt turn of the TCK's session ended with a result, yet the
    agent announced no cursor with `capabilities.fork` anchored `after` an entity at all, whether or not
    the turn reported an entity ID. `None` when none ended, or one was announced."""
    if not _turn_windows(connection):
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
        "the agent advertises `sessionCapabilities.fork` and a prompt turn ended with a result, but it "
        "announced no cursor with `capabilities.fork` anchored `after` an entity, to a client that "
        f"advertised `session.cursors` ({seen})"
    )


@pytest.mark.requirement("ACP-FORK-005")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.fork")
async def test_turn_and_replay_ends_announce_a_fork_cursor(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-FORK-005 (ADVISORY). See module docstring and `end_cursor_findings`. The connection
    advertises `session.cursors`, so a prompt turn that ended with a result while the agent announced
    no fork-capable `after` cursor at all fails the SHOULD outright (`missing_fork_end_cursor`)
    (`session-fork.mdx:115`). Otherwise SKIPs when no turn or replay ended with an entity that carries
    an ID."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    missing = missing_fork_end_cursor(connection)
    assert missing is None, f"ACP-FORK-005: {missing}"
    judged, problems = end_cursor_findings(connection)
    if judged == 0:
        pytest.skip("no prompt turn or replay ended with an entity that has an ID to anchor a cursor to")
    assert not problems, "ACP-FORK-005: " + "; ".join(problems)
