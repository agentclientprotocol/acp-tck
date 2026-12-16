"""The one connection that advertises `capabilities.session.rewind` (`rewind_connection`), shared by
`test_rewind.py` (every `ACP-REWIND-*` row) and `test_cursors.py` (ACP-CURSOR-003's probe at a
rewind-only cursor).

`session/new`, two prompt turns (a rewind that removes something needs a position with an entity
after it), a quiet period, and then, only when the agent announced a cursor that advertises
`capabilities.rewind` (`session/rewind` has no agent capability: the cursor is the only sign the
agent offers it):

1. `session/fork` at an announced cursor that advertises `rewind` but not `fork`, when `fork` is
   advertised (ACP-CURSOR-003);
2. `session/rewind` at the latest cursor whose position has a reported entity after it, else the
   latest one (`rewind_target`), and a quiet period after the response (ACP-REWIND-002, 004);
3. the same `session/rewind` again (ACP-REWIND-003);
4. `session/rewind` with a fabricated `cursorId`, and with up to `_MAX_LACKING_PROBES` announced
   cursors that do not advertise `rewind` (ACP-REWIND-001), then a last quiet period.

The rewinds come before the probes of step 4, so an agent that wrongly accepts a probe cannot
disturb the rewind it is judged on. It is made once per run and every row judges the same traffic.
A turn that outlasts `--timeout` FAILs every row, like any broken setup. A request that gets no
answer ends the sequence: the row that owns it FAILs and `RewindExchange.unanswered` names it,
the rows after it SKIP.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

import pytest

from tck.common.harness import AgentExited, AgentTimeout, TranscriptEntry
from tck.common.plugin import capability_is_supported, reraise_cached

from ._cursor_entities import removed_entities
from ._helpers import (
    AnnouncedCursor,
    Reply,
    Rewind,
    advertises_session,
    announced_cursors,
    drain_quiet,
    fork_session,
    new_session,
    quiet_period,
    rewind_connection,
    rewind_cursors,
    rewind_session,
    run_prompt,
    skip_if_version_mismatch,
)

_FIRST_PROMPT_TEXT = "Describe the layout of this project."
_SECOND_PROMPT_TEXT = "Now suggest where to start reading the code."

_MAX_LACKING_PROBES = 2
"""How many announced cursors without `capabilities.rewind` receive a `session/rewind` probe."""

_CONNECTION_KEY = pytest.StashKey[dict[str, Any]]()
"""The run's one connection, in `config.stash`: `exchange` once it completed, or `error` (the
exception it ended with), so every row sees the same outcome."""


@dataclass(frozen=True)
class RewindExchange:
    transcript: list[TranscriptEntry]
    session_id: str
    cursors: tuple[AnnouncedCursor, ...]
    """The cursors announced on the session that advertise `capabilities.rewind` once the two turns
    and the quiet period were over (`rewind_cursors`). Empty: the agent offers no rewind, and no
    request below was sent."""
    fork_probe: tuple[AnnouncedCursor, Reply] | None
    """The rewind-only cursor `session/fork` was sent at, and the reply; `None` when `fork` is not
    advertised, no announced cursor advertises `rewind` without `fork`, or the sequence ended first."""
    target: AnnouncedCursor | None
    """The cursor the rewinds were sent at (`rewind_target`)."""
    removed: tuple[tuple[str, str], ...] | None
    """The entities the rewind at `target` removes, as `(type, ID)` (`removed_entities`); `None`
    when its position cannot be placed."""
    rewind: Rewind | None
    repeat: Rewind | None
    """The second `session/rewind` at `target`."""
    unissued: Rewind | None
    """`session/rewind` with a `cursorId` no session was given."""
    lacking: tuple[tuple[AnnouncedCursor, Rewind], ...]
    """`session/rewind` at each probed announced cursor that did not advertise `rewind`."""
    unanswered: str | None
    """The step whose request got no answer (`fork`, `rewind`, `repeat`, `unissued` or `lacking`),
    which ended the sequence; `None` when every request was answered."""


def rewind_target(
    transcript: list[TranscriptEntry], session_id: str, *, end: int
) -> tuple[AnnouncedCursor, tuple[tuple[str, str], ...] | None] | None:
    """The cursor to rewind at and the entities that removes, or `None` without a cursor that
    advertises `rewind` in `transcript[:end]`. The latest such cursor whose position has a reported
    entity after it (a rewind that removes something can be judged for ACP-REWIND-004), else the
    latest one."""
    cursors = rewind_cursors(transcript, session_id, end=end)
    for cursor in reversed(cursors):
        removed = removed_entities(transcript, session_id, cursor, end=end)
        if removed:
            return cursor, tuple(removed)
    if not cursors:
        return None
    removed = removed_entities(transcript, session_id, cursors[-1], end=end)
    return cursors[-1], tuple(removed) if removed is not None else None


async def _make_exchange(agent_launch, init_result, tmp_path) -> RewindExchange:
    timeout = agent_launch.default_timeout
    quiet = quiet_period(timeout)
    async with rewind_connection(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        await run_prompt(agent, session_id, [{"type": "text", "text": _FIRST_PROMPT_TEXT}], timeout=timeout)
        await run_prompt(agent, session_id, [{"type": "text", "text": _SECOND_PROMPT_TEXT}], timeout=timeout)
        await drain_quiet(agent, quiet)
        cursors = tuple(rewind_cursors(agent.transcript, session_id))
        fork_probe = target = removed = rewind = repeat = unissued = None
        lacking: list[tuple[AnnouncedCursor, Rewind]] = []
        step = None
        try:
            if cursors:
                rewind_only = [cursor for cursor in cursors if not cursor.can_fork]
                if rewind_only and init_result is not None and capability_is_supported(
                    init_result, "capabilities.session.fork"
                ):
                    step = "fork"
                    reply = await fork_session(
                        agent, session_id, tmp_path, timeout=timeout, cursor_id=rewind_only[-1].cursor_id
                    )
                    fork_probe = (rewind_only[-1], reply)
                target, removed = rewind_target(agent.transcript, session_id, end=len(agent.transcript))
                step = "rewind"
                rewind = await rewind_session(agent, session_id, target.cursor_id, timeout=timeout, quiet=quiet)
                if rewind.reply.result is not None:
                    step = "repeat"
                    repeat = await rewind_session(agent, session_id, target.cursor_id, timeout=timeout)
                step = "unissued"
                unissued = await rewind_session(
                    agent, session_id, f"tck-unissued-{uuid.uuid4().hex}", timeout=timeout
                )
                step = "lacking"
                without = [c for c in announced_cursors(agent.transcript, session_id) if not c.can_rewind]
                for cursor in without[:_MAX_LACKING_PROBES]:
                    lacking.append((cursor, await rewind_session(agent, session_id, cursor.cursor_id, timeout=timeout)))
                step = None
        except (AgentTimeout, AgentExited):
            pass  # the row that owns `step` judges it; later steps were not sent
        unanswered = step
        await drain_quiet(agent, quiet)
        transcript = list(agent.transcript)
    return RewindExchange(
        transcript,
        session_id,
        cursors,
        fork_probe,
        target,
        tuple(removed) if removed is not None else None,
        rewind,
        repeat,
        unissued,
        tuple(lacking),
        unanswered,
    )


async def rewind_exchange(request, agent_launch, agent_initialize_result, tmp_path) -> RewindExchange:
    """The connection described in the module docstring, made by the first row that asks and
    reused by the rest. An error or SKIP that ended it is re-raised for each row. An agent that
    did not negotiate v2 SKIPs (`VERSION-MISMATCH:`), and one that advertises no
    `capabilities.session` SKIPs like a capability-gated row."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
        if not advertises_session(init_result):
            pytest.skip("capability 'capabilities.session' not advertised by the agent under test")
    cache = request.config.stash.setdefault(_CONNECTION_KEY, {})
    if "error" in cache:
        reraise_cached(cache["error"])
    if "exchange" not in cache:
        try:
            cache["exchange"] = await _make_exchange(agent_launch, init_result, tmp_path)
        except BaseException as exc:
            cache["error"] = exc
            raise
    return cache["exchange"]
