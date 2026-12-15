"""Session titles: `session/set_title` (ACP-TITLE-001..007).

Every test is gated on `agentCapabilities.sessionCapabilities.title` with
`@pytest.mark.capability(...)`, ADVISORY rows included (`docs/protocol/v1/draft/session-titles.mdx:49`:
a client MUST NOT call the method otherwise). `ACP-TITLE-003`..`005` are CAPABILITY and need
`close` and/or `list` as well; they SKIP without them.

A `-32000` answer (authentication required) to `session/set_title` SKIPs. For the CAPABILITY rows the
SKIP carries `AUTH-GATED:` when `skip_if_auth_required` does; for the ADVISORY rows it never does, since
an ADVISORY row must not block the verdict. An agent MAY refuse to rename a session it cannot safely
update (`session-titles.mdx:105`), so a refused preliminary rename SKIPs the row that needs it.

Titles are nonces (`TCK title <8 hex>`), already in normalized form: no edge whitespace, no line
breaks, short. The stored title in a response may still differ (`session-titles.mdx:99`), so a test
compares later reports with the stored title, never the requested one.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest

from tck.common.plugin import capability_is_supported
from tck.v1.protocol import AUTHENTICATION_REQUIRED, INVALID_PARAMS, RESOURCE_NOT_FOUND
from tck.v1.validation import validate_agent_response

from ._helpers import (
    Reply,
    TitleSet,
    connected_agent,
    new_session,
    quiet_period,
    request_during_turn,
    request_reply,
    session_info_updates,
    set_title,
    skip_if_auth_required,
    skip_if_version_mismatch,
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
    """SKIP when `reply` is not a success: the agent MAY refuse to rename (`session-titles.mdx:105`)."""
    if reply.result is None:
        pytest.skip(f"prerequisite not met: {what} was refused (the agent MAY refuse): {reply.entry.text!r}")


def _require_sibling_capabilities(init_result: Any, *names: str) -> None:
    """SKIP unless every `sessionCapabilities.<name>` is advertised."""
    for name in names:
        path = f"agentCapabilities.sessionCapabilities.{name}"
        if init_result is None or not capability_is_supported(init_result, path):
            pytest.skip(f"capability {path!r} not advertised by the agent under test")


async def _list_entry(agent: Any, session_id: str, cwd: Path, *, timeout: float) -> dict[str, Any] | None:
    """The `session/list` entry for `session_id`, listing `cwd` through every page. `None` when it is
    not listed. A failing page is the list rows' finding, so it SKIPs here."""
    cursor = None
    for _ in range(_MAX_LIST_PAGES):
        params: dict[str, Any] = {"cwd": str(cwd)}
        if cursor is not None:
            params["cursor"] = cursor
        reply = await request_reply(agent, "session/list", params, timeout=timeout)
        result = reply.result
        if result is None or not isinstance(result.get("sessions"), list):
            pytest.skip(f"prerequisite not met: session/list did not succeed (see ACP-LIST-001): {reply.entry.text!r}")
        for info in result["sessions"]:
            if isinstance(info, dict) and info.get("sessionId") == session_id:
                return info
        cursor = result.get("nextCursor")
        if not isinstance(cursor, str):
            return None
    return None


# --- ACP-TITLE-001, ACP-TITLE-002: rejections ---


@pytest.mark.requirement("ACP-TITLE-001")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_set_title_unknown_session_gets_resource_not_found(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-TITLE-001 (ADVISORY). A `session/set_title` for a `sessionId` the agent never issued
    gets `-32002` with `data.sessionId` set to that id. The title is valid, so title validation
    cannot answer first. The code and the data are reported together."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    async with connected_agent(agent_launch) as agent:
        await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": _UNKNOWN_SESSION_ID, "title": _nonce_title()},
            timeout=agent_launch.default_timeout,
        )
        _skip_if_unauthenticated(reply, "session/set_title")
        error = reply.error
        assert error is not None, (
            f"session/set_title for an unknown session should fail with -32002 and "
            f"data.sessionId={_UNKNOWN_SESSION_ID!r}, but did not return an error: {reply.entry.text!r}"
        )
        problems = []
        if error.get("code") != RESOURCE_NOT_FOUND:
            problems.append(f"expected code -32002, got {error.get('code')!r}")
        data = reply.error_data
        if not isinstance(data, dict):
            problems.append(f"expected error.data to be an object with sessionId, got {data!r}")
        elif data.get("sessionId") != _UNKNOWN_SESSION_ID:
            problems.append(f"expected data.sessionId={_UNKNOWN_SESSION_ID!r}, got {data.get('sessionId')!r}")
        assert not problems, f"session/set_title for an unknown session: {'; '.join(problems)} ({reply.entry.text!r})"


@pytest.mark.requirement("ACP-TITLE-002")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_set_title_empty_title_gets_invalid_params(agent_launch, agent_initialize_result, tmp_path):
    """ACP-TITLE-002 (ADVISORY). `title: ""` is empty under any normalization, so it is rejected
    with `-32602`. A valid rename comes first: the agent MAY refuse a session it cannot safely
    update with another code (`session-titles.mdx:105`), and a fresh session may be unsaved. A
    refused first rename SKIPs. Whitespace-only titles are not probed: trimming is only a MAY."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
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
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_set_title_closed_listed_session_is_not_resource_not_found(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-TITLE-003. A session that exists but is not active on the connection (closed, and still
    returned by `session/list`) is not answered `-32002`: `session/set_title` does not need an
    active session (`session-titles.mdx:70-71`, `error.mdx:57`). Success or any other error is
    accepted (`session-titles.mdx:105`). SKIPs when `close` or `list` is not advertised, when the
    close fails, or when the closed session is no longer listed (its existence is then unproven)."""
    init_result = agent_initialize_result.result
    _require_sibling_capabilities(init_result, "close", "list")
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        closed = await request_reply(
            agent, "session/close", {"sessionId": session_id}, timeout=agent_launch.default_timeout
        )
        if closed.result is None:
            pytest.skip(f"prerequisite not met: session/close did not succeed (see ACP-CLOSE-001): {closed.entry.text!r}")
        if await _list_entry(agent, session_id, tmp_path, timeout=agent_launch.default_timeout) is None:
            pytest.skip("the closed session is not listed by session/list, so its existence is unproven")
        reply = await request_reply(
            agent,
            "session/set_title",
            {"sessionId": session_id, "title": _nonce_title()},
            timeout=agent_launch.default_timeout,
        )
        skip_if_auth_required(reply.entry, "session/set_title")
        assert reply.error_code != RESOURCE_NOT_FOUND, (
            f"session/set_title on a closed session that session/list still returns must not be "
            f"answered -32002: {reply.entry.text!r}"
        )


# --- ACP-TITLE-004, ACP-TITLE-005: success ---


@pytest.mark.requirement("ACP-TITLE-004")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_set_title_success_result_validates(agent_launch, tmp_path):
    """ACP-TITLE-004. A successful `session/set_title` result validates as `SetSessionTitleResponse`
    and carries a non-empty string `title`: a title that is empty after normalization is always an
    error (`session-titles.mdx:104`). The stored title is not compared with the requested one
    (`session-titles.mdx:99`). An error answer SKIPs (`session-titles.mdx:105`)."""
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
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_list_reports_the_last_stored_title(agent_launch, agent_initialize_result, tmp_path):
    """ACP-TITLE-005. After two renames, the session's `session/list` entry carries the title the
    last successful response reported (`session-titles.mdx:111,117`). No prompt is sent, so nothing
    can generate a title. SKIPs without `list`, when the first rename fails or reports no stored
    title (ACP-TITLE-004 judges that), or when the session is not listed. A second rename that errors
    leaves the first stored title as the expected one; one that succeeds without a title SKIPs, since
    the title the agent stored is unknown."""
    _require_sibling_capabilities(agent_initialize_result.result, "list")
    async with connected_agent(agent_launch) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        timeout = agent_launch.default_timeout
        first = await set_title(agent, session_id, _nonce_title(), timeout=timeout)
        skip_if_auth_required(first.reply.entry, "session/set_title")
        _skip_if_refused(first.reply, "the first session/set_title")
        expected = _stored_or_skip(first)
        second = await set_title(agent, session_id, _nonce_title(), timeout=timeout)
        if second.stored is not None:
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


def _stored_or_skip(titled: TitleSet) -> str:
    stored = titled.stored
    if stored is None:
        pytest.skip(
            "session/set_title reported no stored title string (see ACP-TITLE-004): "
            f"{titled.reply.entry.text!r}"
        )
    return stored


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
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_generated_title_does_not_replace_a_set_title(agent_launch, agent_initialize_result, tmp_path):
    """ACP-TITLE-006 (ADVISORY, FAIL-only). `session/set_title` is sent while a prompt turn is in
    flight, the one time an agent may be generating a title (`session-titles.mdx:8,110`). After
    both responses and a quiet drain, a `session_info_update` after the rename response whose
    non-null `title` differs from the stored one, or a `session/list` entry with a different
    title, is a FAIL. The TCK sends nothing else that renames the session (`session-titles.mdx:111`).
    A repeated stored title is fine (`session-titles.mdx:116`), and a `null` title clears rather
    than generates. A clean run only shows that no replacement was seen."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    list_advertised = init_result is not None and capability_is_supported(
        init_result, "agentCapabilities.sessionCapabilities.list"
    )
    async with connected_agent(agent_launch) as agent:
        session_id, mid_turn = await _rename_mid_turn(agent_launch, agent, tmp_path)
        reply = mid_turn.reply
        stored = reply.result.get("title")
        if not isinstance(stored, str):
            pytest.skip(f"session/set_title reported no stored title string (see ACP-TITLE-004): {reply.entry.text!r}")
        response_index = agent.transcript.index(reply.entry)
        replaced = [
            update["title"]
            for index, update in session_info_updates(agent.transcript, session_id, start=response_index + 1)
            if isinstance(update.get("title"), str) and update["title"] != stored
        ]
        assert not replaced, (
            f"after session/set_title stored {stored!r}, the agent sent session_info_update title(s) "
            f"{replaced!r}"
        )
        if list_advertised:
            info = await _list_entry(agent, session_id, tmp_path, timeout=agent_launch.default_timeout)
            listed = info.get("title") if info is not None else None
            assert not (isinstance(listed, str) and listed != stored), (
                f"after session/set_title stored {stored!r}, session/list reports title {listed!r}"
            )


@pytest.mark.requirement("ACP-TITLE-007")
@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")
async def test_set_title_mid_turn_does_not_cancel_the_turn(agent_launch, agent_initialize_result, tmp_path):
    """ACP-TITLE-007 (ADVISORY). The rename response arrives before the prompt response (the rename
    landed mid-turn), and the prompt still completes with a result whose `stopReason` is not
    `cancelled` (`session-titles.mdx:112`). "Doesn't affect the turn" has no client-visible
    definition beyond that. Permission requests are answered per the `allow` policy, not
    `cancelled`, because the rename cancels nothing. SKIPs when the turn ended first, the TCK had
    to cancel the turn itself (a permission request with no allow option), or the rename fails."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
    async with connected_agent(agent_launch) as agent:
        _, mid_turn = await _rename_mid_turn(agent_launch, agent, tmp_path)
        if not mid_turn.landed_mid_turn:
            pytest.skip("rename not exercised: the prompt response arrived before the session/set_title response")
        if mid_turn.turn.permission_cancels:
            pytest.skip(f"the mock client cancelled the turn itself, not the rename: {mid_turn.turn.permission_cancels[0]}")
        prompt = Reply(mid_turn.turn.response_entry)
        _skip_if_unauthenticated(prompt, "session/prompt")
        assert prompt.result is not None, (
            f"the prompt turn did not complete after a mid-turn session/set_title: {prompt.entry.text!r}"
        )
        assert prompt.result.get("stopReason") != "cancelled", (
            f"a session/set_title that landed mid-turn ended the turn with stopReason 'cancelled': "
            f"{prompt.entry.text!r}"
        )
