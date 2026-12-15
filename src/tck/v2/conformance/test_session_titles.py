"""Session titles: `session/set_title` (ACP-TITLE-001..007, ACP-TITLE-201).

Every test is gated on `capabilities.session.title` with `@pytest.mark.capability(...)`, ADVISORY
rows included (`docs/protocol/v2/draft/session-titles.mdx:54`: a client MUST NOT call the method
otherwise). `session/new`, `session/list` and `session/close` come with `capabilities.session`, which
`session.title` is nested under, so no sibling capability is checked.

A `-32000` answer (authentication required) to `session/set_title` SKIPs. For the CAPABILITY rows the
SKIP carries `AUTH-GATED:` when `skip_if_auth_required` does; for the ADVISORY rows it never does, since
an ADVISORY row must not block the verdict. An agent MAY refuse to rename a session it cannot safely
update (`session-titles.mdx:111`), so a refused preliminary rename SKIPs the row that needs it.

Titles are nonces (`TCK title <8 hex>`), already in normalized form: no edge whitespace, no line
breaks, short. The stored title in a response may still differ (`session-titles.mdx:105`), so a test
compares later reports with the stored title, never the requested one.

`ACP-TITLE-006`/`007` rename during a prompt turn the TCK never cancels: the turn is a counting prompt
that ends by itself (`_MID_TURN_PROMPT`), so any `cancelled` stop reason is the agent's own doing. A
turn that is still going when `--timeout` passes FAILs, like any broken setup.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest

from tck.v2.validation import validate_agent_response

from ..protocol import AUTHENTICATION_REQUIRED, INVALID_PARAMS, RESOURCE_NOT_FOUND
from ._helpers import (
    Reply,
    TitleSet,
    assert_unknown_session_error,
    close_session,
    connected_agent,
    list_sessions,
    new_session,
    quiet_period,
    request_during_turn,
    request_reply,
    session_info_updates,
    set_title,
    skip_if_auth_required,
)

_UNKNOWN_SESSION_ID = "tck-never-created-session"
_MAX_LIST_PAGES = 20

_MID_TURN_PROMPT = "Count from 1 to 50, one number per line, with no other text."
"""The turn `ACP-TITLE-006`/`007` rename during: long enough that a real agent is still working when
the rename goes out, short enough to end by itself (the TCK never cancels it). An agent whose turn
ends first SKIPs the rows."""


def _nonce_title() -> str:
    return f"TCK title {uuid.uuid4().hex[:8]}"


def _skip_if_unauthenticated(reply: Reply, method: str) -> None:
    """SKIP, without the `AUTH-GATED:` marker, when `reply` is the `-32000` answer: the ADVISORY rows
    must not block the verdict."""
    if reply.error_code == AUTHENTICATION_REQUIRED:
        pytest.skip(f"{method} returned -32000 (authentication required)")


def _skip_if_refused(reply: Reply, what: str) -> None:
    """SKIP when `reply` is not a success: the agent MAY refuse to rename (`session-titles.mdx:111`)."""
    if reply.result is None:
        pytest.skip(f"prerequisite not met: {what} was refused (the agent MAY refuse): {reply.entry.text!r}")


def _stored_or_skip(titled: TitleSet) -> str:
    stored = titled.stored
    if not stored:
        pytest.skip(
            "session/set_title reported no stored title string (see ACP-TITLE-004): "
            f"{titled.reply.entry.text!r}"
        )
    return stored


async def _list_entry(agent: Any, session_id: str, cwd: Path, *, timeout: float) -> dict[str, Any] | None:
    """The `session/list` entry for `session_id`, listing `cwd` through every page. `None` when it is
    not listed. A failing page is the list rows' finding, so it SKIPs here."""
    cursor = None
    for _ in range(_MAX_LIST_PAGES):
        entry = await list_sessions(agent, cwd=cwd, cursor=cursor, timeout=timeout)
        reply = Reply(entry)
        result = reply.result
        if result is None or not isinstance(result.get("sessions"), list):
            pytest.skip(f"prerequisite not met: session/list did not succeed (see ACP-LIST-001): {entry.text!r}")
        for info in result["sessions"]:
            if isinstance(info, dict) and info.get("sessionId") == session_id:
                return info
        cursor = result.get("nextCursor")
        if not isinstance(cursor, str):
            return None
    return None


def _request_session(entry: Any) -> Any:
    """The `sessionId` an agent -> client request names."""
    params = entry.parsed.get("params") if isinstance(entry.parsed, dict) else None
    return params.get("sessionId") if isinstance(params, dict) else None


# --- ACP-TITLE-001, ACP-TITLE-002: rejections ---


@pytest.mark.requirement("ACP-TITLE-001")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_unknown_session_gets_resource_not_found(agent_launch, tmp_path):
    """ACP-TITLE-001. A `session/set_title` for a `sessionId` the agent never issued gets `-32002`
    with `data.sessionId` set to that id (`error.mdx:56`, `session-titles.mdx:109`). The title is
    valid, so title validation cannot answer first. The code and the data are reported together."""
    async with connected_agent(agent_launch) as agent:
        await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": _UNKNOWN_SESSION_ID, "title": _nonce_title()},
            timeout=agent_launch.default_timeout,
        )
        skip_if_auth_required(reply.entry, "session/set_title")
        assert_unknown_session_error(reply.entry, "session/set_title", _UNKNOWN_SESSION_ID)


@pytest.mark.requirement("ACP-TITLE-002")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_empty_title_gets_invalid_params(agent_launch, tmp_path):
    """ACP-TITLE-002 (ADVISORY). `title: ""` is empty under any normalization, so it is rejected
    with `-32602` (`session-titles.mdx:110`). A valid rename comes first: the agent MAY refuse a
    session it cannot safely update with another code (`session-titles.mdx:111`), and a fresh
    session may be unsaved. A refused first rename SKIPs. Whitespace-only titles are not probed:
    trimming is only a MAY."""
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        first = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": session_id, "title": _nonce_title()},
            timeout=agent_launch.default_timeout,
        )
        _skip_if_unauthenticated(first, "session/set_title")
        _skip_if_refused(first, "the preliminary session/set_title")
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": session_id, "title": ""},
            timeout=agent_launch.default_timeout,
        )
        _skip_if_unauthenticated(reply, "session/set_title")
        assert reply.error is not None, (
            f"session/set_title with an empty title should fail with -32602, but succeeded: {reply.entry.text!r}"
        )
        assert reply.error_code == INVALID_PARAMS, (
            f"session/set_title with an empty title should fail with -32602, got "
            f"{reply.error_code!r}: {reply.entry.text!r}"
        )


# --- ACP-TITLE-003: an inactive session ---


@pytest.mark.requirement("ACP-TITLE-003")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_closed_listed_session_is_not_resource_not_found(agent_launch, tmp_path):
    """ACP-TITLE-003. A session that exists but is not active on the connection (closed, and still
    returned by `session/list`) is not answered `-32002`: `session/set_title` does not need an
    active session (`session-titles.mdx:75-77`, `error.mdx:60`). Success or any other error is
    accepted (`session-titles.mdx:111`). SKIPs when the close fails, or when the closed session is
    no longer listed (its existence is then unproven)."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        closed = Reply(await close_session(agent, session_id, timeout=timeout))
        if closed.result is None:
            pytest.skip(f"prerequisite not met: session/close did not succeed (see ACP-CLOSE-001): {closed.entry.text!r}")
        if await _list_entry(agent, session_id, tmp_path, timeout=timeout) is None:
            pytest.skip("the closed session is not listed by session/list, so its existence is unproven")
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": session_id, "title": _nonce_title()},
            timeout=timeout,
        )
        skip_if_auth_required(reply.entry, "session/set_title")
        assert reply.error_code != RESOURCE_NOT_FOUND, (
            f"session/set_title on a closed session that session/list still returns must not be "
            f"answered -32002: {reply.entry.text!r}"
        )


# --- ACP-TITLE-004, ACP-TITLE-005, ACP-TITLE-201: success ---


@pytest.mark.requirement("ACP-TITLE-004")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_success_result_validates(agent_launch, tmp_path):
    """ACP-TITLE-004. A successful `session/set_title` result validates as `SetSessionTitleResponse`
    and carries a non-empty string `title`: a title that is empty after normalization is always an
    error (`session-titles.mdx:110`). The stored title is not compared with the requested one
    (`session-titles.mdx:105`). An error answer SKIPs (`session-titles.mdx:111`)."""
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": session_id, "title": _nonce_title()},
            timeout=agent_launch.default_timeout,
        )
        skip_if_auth_required(reply.entry, "session/set_title")
        _skip_if_refused(reply, "session/set_title")
        issues = validate_agent_response("session/set_title", reply.entry.parsed)
        assert not issues, f"session/set_title result failed schema validation: {issues!r}"
        stored = reply.result.get("title")
        assert isinstance(stored, str) and stored, (
            f"session/set_title result must carry a non-empty string title: {reply.entry.text!r}"
        )


@pytest.mark.requirement("ACP-TITLE-005")
@pytest.mark.capability("capabilities.session.title")
async def test_list_reports_the_last_stored_title(agent_launch, tmp_path):
    """ACP-TITLE-005. After two renames, the session's `session/list` entry carries the title the
    last successful response reported (`session-titles.mdx:85,117,123`). No prompt is sent, so
    nothing can generate a title. SKIPs when the first rename fails or reports no stored title
    (ACP-TITLE-004 judges that), or when the session is not listed. A second rename that errors
    leaves the first stored title as the expected one; one that succeeds without a title SKIPs,
    since the title the agent stored is unknown."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        first = await set_title(agent, session_id, _nonce_title(), timeout=timeout)
        skip_if_auth_required(first.reply.entry, "session/set_title")
        _skip_if_refused(first.reply, "the first session/set_title")
        expected = _stored_or_skip(first)
        second = await set_title(agent, session_id, _nonce_title(), timeout=timeout)
        if second.stored:
            expected = second.stored
        elif second.reply.result is not None:
            _stored_or_skip(second)
        info = await _list_entry(agent, session_id, tmp_path, timeout=timeout)
        if info is None:
            pytest.skip("the session is not listed by session/list, so its title cannot be read")
        assert "title" in info, (
            f"session/list entry for a renamed session carries no title, expected {expected!r}: {info!r}"
        )
        assert info["title"] == expected, (
            f"session/list reports title {info['title']!r} for a session whose last stored title is {expected!r}"
        )


@pytest.mark.requirement("ACP-TITLE-201")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_repeated_with_the_same_title_succeeds(agent_launch, tmp_path):
    """ACP-TITLE-201 (ADVISORY). `session/set_title` is idempotent: the same request sent again right
    after a successful one succeeds, and its `title` is the first response's (`overview.mdx:273,293`).
    The repeat is judged on the stored title, never the requested one (`session-titles.mdx:105`).
    SKIPs when the first call fails or reports no stored title, and when the repeat succeeds without
    a string `title` (ACP-TITLE-004 judges that)."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=timeout)
        title = _nonce_title()
        first = await set_title(agent, session_id, title, timeout=timeout)
        _skip_if_unauthenticated(first.reply, "session/set_title")
        _skip_if_refused(first.reply, "the first session/set_title")
        expected = _stored_or_skip(first)
        repeat = await set_title(agent, session_id, title, timeout=timeout)
        _skip_if_unauthenticated(repeat.reply, "session/set_title")
        assert repeat.reply.error is None, (
            f"a repeated session/set_title with the same title failed after the first succeeded: "
            f"{repeat.reply.entry.text!r}"
        )
        stored = _stored_or_skip(repeat)
        assert stored == expected, (
            f"a repeated session/set_title with the same title reports {stored!r}, the first reported {expected!r}"
        )


# --- ACP-TITLE-006, ACP-TITLE-007: renaming while the agent works ---


async def _rename_mid_turn(agent_launch, agent, tmp_path):
    """Run one turn and send `session/set_title` at its trigger point. Returns
    `(session_id, mid_turn)`; SKIPs when the turn ended first or the rename failed."""
    timeout = agent_launch.default_timeout
    session_id = await new_session(agent, tmp_path, timeout=timeout)
    mid_turn = await request_during_turn(
        agent,
        session_id,
        [{"type": "text", "text": _MID_TURN_PROMPT}],
        "session/set_title",
        {"sessionId": session_id, "title": _nonce_title()},
        timeout=timeout,
        quiet=quiet_period(timeout),
    )
    if mid_turn.request_index is None:
        pytest.skip("rename not exercised: the prompt turn ended before session/set_title could be sent")
    if mid_turn.reply is None:
        pytest.skip("session/set_title was not answered after it was sent mid-turn")
    _skip_if_unauthenticated(mid_turn.reply, "session/set_title")
    _skip_if_refused(mid_turn.reply, "the mid-turn session/set_title")
    return session_id, mid_turn


@pytest.mark.requirement("ACP-TITLE-006")
@pytest.mark.capability("capabilities.session.title")
async def test_generated_title_does_not_replace_a_set_title(agent_launch, tmp_path):
    """ACP-TITLE-006 (ADVISORY, FAIL-only). `session/set_title` is sent while a prompt turn is in
    flight, the one time an agent may be generating a title (`session-titles.mdx:8,115-116`). After
    the turn's end and a quiet drain, a `session_info_update` after the rename response whose
    non-null `title` differs from the stored one, or a `session/list` entry with a different title,
    is a FAIL. The TCK sends nothing else that renames the session (`session-titles.mdx:117`). A
    repeated stored title is fine (`session-list.mdx:164-167` is `ACP-LIST-208`'s), and a `null`
    title clears rather than generates. A clean run only shows that no replacement was seen. A
    rename answered only after the turn's end still counts: the first rule still applies."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        session_id, mid_turn = await _rename_mid_turn(agent_launch, agent, tmp_path)
        reply = mid_turn.reply
        stored = reply.result.get("title")
        if not isinstance(stored, str) or not stored:
            pytest.skip(f"session/set_title reported no stored title string (see ACP-TITLE-004): {reply.entry.text!r}")
        response_index = agent.transcript.index(reply.entry)
        replaced = [
            update["title"]
            for _index, update in session_info_updates(agent.transcript, session_id, start=response_index + 1)
            if isinstance(update.get("title"), str) and update["title"] != stored
        ]
        assert not replaced, (
            f"after session/set_title stored {stored!r}, the agent sent session_info_update title(s) "
            f"{replaced!r}"
        )
        info = await _list_entry(agent, session_id, tmp_path, timeout=timeout)
        listed = info.get("title") if info is not None else None
        assert not (isinstance(listed, str) and listed != stored), (
            f"after session/set_title stored {stored!r}, session/list reports title {listed!r}"
        )


@pytest.mark.requirement("ACP-TITLE-007")
@pytest.mark.capability("capabilities.session.title")
async def test_set_title_mid_turn_leaves_the_work_alone(agent_launch, tmp_path):
    """ACP-TITLE-007 (ADVISORY). The rename response arrives before the turn's idle (the rename
    landed mid-turn), and the idle's `stopReason` is not `cancelled` (`session-titles.mdx:118`).
    The TCK sends no `session/cancel`, so a `cancelled` idle is the rename's doing, unless the turn
    asked for permission: `run_prompt` answers such a request `cancelled` once its trigger (here the
    rename) fired, which ends the turn `cancelled` by itself. "Doesn't affect that work" has no
    client-visible definition beyond that. SKIPs when the turn ended first, the prompt was
    rejected, the turn asked for permission and ended `cancelled`, or the rename fails."""
    async with connected_agent(agent_launch) as agent:
        _, mid_turn = await _rename_mid_turn(agent_launch, agent, tmp_path)
        if not mid_turn.landed_mid_turn:
            pytest.skip("rename not exercised: the turn ended before the session/set_title response arrived")
        turn = mid_turn.turn
        if turn.terminated_by == "error":
            pytest.skip(f"the prompt was rejected, so no turn ran: {turn.response_entry.text!r}")
        if turn.stop_reason == "cancelled" and any(
            _request_session(entry) == turn.session_id for _index, entry in turn.permission_requests
        ):
            pytest.skip(
                "the turn asked for permission, which the mock client answers `cancelled` once the rename "
                "is sent, so that answer may itself have ended the turn `cancelled`"
            )
        assert turn.stop_reason != "cancelled", (
            f"a session/set_title that landed mid-turn ended the turn with stopReason 'cancelled': "
            f"{turn.idle_update.text!r}"
        )
