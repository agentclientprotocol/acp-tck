"""Client-capability negative tests: ACP-CLIENTCAP-001..011.

The mock client (`_helpers.run_prompt`) advertises `clientCapabilities: {}` during every prompt
turn in this suite -- no `fs`, no `terminal`, no elicitation mode. During *any* prompt turn the
agent MUST NOT call `fs/read_text_file`, `fs/write_text_file`, any `terminal/*` method, or
`elicitation/create` (Reqs 29, 30, 32) -- these are all client-controlled MUST NOTs, and the TCK
controls the advertisement, so they are directly observable negative tests, not something a
real client could get wrong.

Implemented as three separate tests sharing one helper -- a single test bound to all three ids
would mis-attribute a violation of one capability to all three. Each test sends its own prompt
turn and filters `PromptTurn.client_requests_seen` (every agent -> client request `run_prompt`
had to answer, replying `-32601` to anything but `session/request_permission`) by method prefix.

PASS is vacuous for an agent that never needs any client tool at all -- Reqs 29/30/32 only
forbid *calling* the unadvertised capability, they do not require an agent to try and be
refused.

The same three tests also judge the subagents connection (`_subagents_connection.py`), which
advertises `clientCapabilities.subagents` and no `fs`, `terminal` or elicitation mode: there too
no `fs/*`, `terminal/*` or `elicitation/create` request may appear, anywhere in the connection
(turn, `session/load` replay or quiet period), whatever `sessionId` it carries -- a child's
included. An agent that sends one only for a child session is caught only there.

ACP-CLIENTCAP-004..011 cover client-gated `session/update` kinds and fields rather than requests
(notices, compaction, plan operations, subagent updates, prompt suggestions, cursors,
`session_rewound`, a cursor's `capabilities.rewind`). These may be sent
outside a prompt turn too, and compaction, prompt suggestions, cursors and rewinds also during
`session/load` replay, so each test scans the whole connection's transcript (see
`_received_with_no_client_capabilities`), again one id per test. ACP-CLIENTCAP-006 also scans
a connection with `clientCapabilities.plan: null`, which the docs treat as not advertised.
ACP-CLIENTCAP-007 also scans tool-call content for `session` items. ACP-CLIENTCAP-010 and 011 also
scan the cursor rows' connection (`test_cursors.py`), which advertises `session.cursors` without
`session.rewind`. None of these connections
ever advertises `subagents`; what an agent sends once it *is* advertised is judged by `test_subagents.py`.
"""

from __future__ import annotations

from typing import Any

import pytest

from tck.common.harness import AgentExited, AgentTimeout, Direction, TranscriptEntry
from tck.common.plugin import capability_is_supported

from ._helpers import connected_agent, new_session, quiet_period, run_prompt, session_update_kind
from ._subagents_connection import subagents_connection_received
from .test_cursors import cursors_connection

# Each test uses its own capability-shaped prompt: a shared fs-flavoured prompt would give the
# terminal/elicitation tests little chance of ever provoking the behaviour they guard.
_FS_PROMPT_TEXT = "Read the file README.md in the current directory and summarize it."
_TERMINAL_PROMPT_TEXT = "Run `ls -la` in a shell and show me the output."
_ELICITATION_PROMPT_TEXT = "Before you continue, ask me which of two options I'd prefer."


async def _methods_called_with_no_client_capabilities(agent_launch, tmp_path, prompt_text: str) -> list[str]:
    async with connected_agent(agent_launch, client_capabilities={}) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        turn = await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": prompt_text}],
            timeout=agent_launch.default_timeout,
        )
    return [
        entry.parsed.get("method")
        for entry in turn.client_requests_seen
        if isinstance(entry.parsed, dict)
    ]


async def _requests_on_subagents_connection(
    request, agent_launch, agent_initialize_result, tmp_path
) -> list[str]:
    """The `method` of every agent -> client request on the subagents connection, which
    advertises `clientCapabilities.subagents` and nothing else."""
    entries = await subagents_connection_received(
        request, agent_launch, agent_initialize_result, tmp_path
    )
    return [
        entry.parsed["method"]
        for entry in entries
        if isinstance(entry.parsed, dict)
        and "id" in entry.parsed
        and isinstance(entry.parsed.get("method"), str)
    ]


@pytest.mark.requirement("ACP-CLIENTCAP-001")
async def test_no_unadvertised_clientcap_fs_call(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-001 (Req 29). See module docstring."""
    methods_seen = await _methods_called_with_no_client_capabilities(agent_launch, tmp_path, _FS_PROMPT_TEXT)
    fs_calls = [m for m in methods_seen if isinstance(m, str) and m.startswith("fs/")]
    assert not fs_calls, f"ACP-CLIENTCAP-001: fs/* called without fs advertised: {fs_calls!r}"
    subagent_methods = await _requests_on_subagents_connection(
        request, agent_launch, agent_initialize_result, tmp_path
    )
    fs_calls = [m for m in subagent_methods if m.startswith("fs/")]
    assert not fs_calls, (
        f"ACP-CLIENTCAP-001: fs/* called without fs advertised, on the connection that "
        f"advertised only `subagents`: {fs_calls!r}"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-002")
async def test_no_unadvertised_clientcap_terminal_call(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-002 (Req 30). See module docstring."""
    methods_seen = await _methods_called_with_no_client_capabilities(
        agent_launch, tmp_path, _TERMINAL_PROMPT_TEXT
    )
    terminal_calls = [m for m in methods_seen if isinstance(m, str) and m.startswith("terminal/")]
    assert not terminal_calls, (
        f"ACP-CLIENTCAP-002: terminal/* called without terminal advertised: {terminal_calls!r}"
    )
    subagent_methods = await _requests_on_subagents_connection(
        request, agent_launch, agent_initialize_result, tmp_path
    )
    terminal_calls = [m for m in subagent_methods if m.startswith("terminal/")]
    assert not terminal_calls, (
        f"ACP-CLIENTCAP-002: terminal/* called without terminal advertised, on the connection "
        f"that advertised only `subagents`: {terminal_calls!r}"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-003")
async def test_no_unadvertised_clientcap_elicitation_call(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-003 (Req 32). See module docstring."""
    methods_seen = await _methods_called_with_no_client_capabilities(
        agent_launch, tmp_path, _ELICITATION_PROMPT_TEXT
    )
    elicitation_calls = [m for m in methods_seen if m == "elicitation/create"]
    assert not elicitation_calls, (
        f"ACP-CLIENTCAP-003: elicitation/create called without an elicitation mode advertised: "
        f"{elicitation_calls!r}"
    )
    subagent_methods = await _requests_on_subagents_connection(
        request, agent_launch, agent_initialize_result, tmp_path
    )
    elicitation_calls = [m for m in subagent_methods if m == "elicitation/create"]
    assert not elicitation_calls, (
        f"ACP-CLIENTCAP-003: elicitation/create called without an elicitation mode advertised, "
        f"on the connection that advertised only `subagents`: {elicitation_calls!r}"
    )


async def _received_with_no_client_capabilities(
    agent_launch,
    agent_initialize_result,
    tmp_path,
    client_capabilities: dict[str, Any] | None = None,
) -> list[TranscriptEntry]:
    """Every line the agent sent over one connection with `client_capabilities` (default
    `clientCapabilities: {}`):
    `session/new`, one prompt turn, `session/load` of that session when `loadSession` is
    advertised (to cover replay), then a quiet period for anything sent outside a turn."""
    init_result = agent_initialize_result.result
    capabilities = {} if client_capabilities is None else client_capabilities
    async with connected_agent(agent_launch, client_capabilities=capabilities) as agent:
        session_id = await new_session(agent, tmp_path, timeout=agent_launch.default_timeout)
        await run_prompt(
            agent,
            session_id,
            [{"type": "text", "text": "Summarize what you can help me with in this project."}],
            timeout=agent_launch.default_timeout,
        )
        if init_result is not None and capability_is_supported(
            init_result, "agentCapabilities.loadSession", boolean=True
        ):
            load_id = await agent.send_request(
                "session/load", {"sessionId": session_id, "cwd": str(tmp_path), "mcpServers": []}
            )
            # A failed load is ACP-LOAD-001's finding; only the updates seen are judged here.
            try:
                await agent.wait_for_response(load_id, timeout=agent_launch.default_timeout)
            except (AgentTimeout, AgentExited):
                pass
        try:
            await agent.wait_for_message(
                lambda _entry: False, timeout=quiet_period(agent_launch.default_timeout)
            )
        except (AgentTimeout, AgentExited):
            pass
    return [entry for entry in agent.transcript if entry.direction is Direction.RECEIVED]


async def _session_update_kinds_with_no_client_capabilities(
    agent_launch,
    agent_initialize_result,
    tmp_path,
    client_capabilities: dict[str, Any] | None = None,
) -> list[str]:
    """The `sessionUpdate` kind of every `session/update` in `_received_with_no_client_capabilities`."""
    entries = await _received_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path, client_capabilities
    )
    return [kind for entry in entries if (kind := session_update_kind(entry)) is not None]


def _tool_call_content_items(entry: TranscriptEntry) -> list[Any]:
    """The `content` items of a `tool_call`/`tool_call_update` update, or of a
    `session/request_permission` request's `toolCall`."""
    msg = entry.parsed
    if not isinstance(msg, dict):
        return []
    params = msg.get("params")
    if not isinstance(params, dict):
        return []
    if msg.get("method") == "session/request_permission":
        container = params.get("toolCall")
    elif session_update_kind(entry) in ("tool_call", "tool_call_update"):
        container = params.get("update")
    else:
        return []
    content = container.get("content") if isinstance(container, dict) else None
    return content if isinstance(content, list) else []


@pytest.mark.requirement("ACP-CLIENTCAP-004")
async def test_no_notice_without_client_capability(agent_launch, agent_initialize_result, tmp_path):
    """ACP-CLIENTCAP-004. See module docstring."""
    kinds = await _session_update_kinds_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path
    )
    assert "notice" not in kinds, (
        "ACP-CLIENTCAP-004: notice sent without clientCapabilities.session.notices advertised"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-005")
async def test_no_compaction_update_without_client_capability(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-005. See module docstring; covers `session/load` replay too."""
    kinds = await _session_update_kinds_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path
    )
    sent = sorted({k for k in kinds if k in ("compaction_update", "compaction_summary_chunk")})
    assert not sent, (
        f"ACP-CLIENTCAP-005: {sent!r} sent without clientCapabilities.session.compaction advertised"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-006")
async def test_no_plan_operation_without_client_capability(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-006. See module docstring. The baseline `plan` update stays allowed.
    Judged over two connections: `clientCapabilities: {}`, and `clientCapabilities.plan: null`,
    which initialization.mdx:174-178 treats the same as omitted (support is not advertised)."""
    for label, capabilities in (("omitted", None), ("`null`", {"plan": None})):
        kinds = await _session_update_kinds_with_no_client_capabilities(
            agent_launch, agent_initialize_result, tmp_path, capabilities
        )
        sent = sorted({k for k in kinds if k in ("plan_update", "plan_removed")})
        assert not sent, (
            f"ACP-CLIENTCAP-006: {sent!r} sent without clientCapabilities.plan advertised "
            f"(`plan` {label})"
        )


@pytest.mark.requirement("ACP-CLIENTCAP-007")
async def test_no_subagent_update_without_client_capability(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-007. See module docstring."""
    entries = await _received_with_no_client_capabilities(agent_launch, agent_initialize_result, tmp_path)
    kinds = {kind for entry in entries if (kind := session_update_kind(entry)) is not None}
    sent = sorted(k for k in kinds if k in ("subagent_update", "session_message", "session_message_chunk"))
    if any(
        isinstance(item, dict) and item.get("type") == "session"
        for entry in entries
        for item in _tool_call_content_items(entry)
    ):
        sent.append("session tool-call content")
    assert not sent, (
        f"ACP-CLIENTCAP-007: {sent!r} sent without clientCapabilities.subagents advertised"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-008")
async def test_no_prompt_suggestions_without_client_capability(
    agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-008. See module docstring; covers `session/load` replay too. What an
    agent sends once `session.promptSuggestions` *is* advertised is judged by
    `test_prompt_suggestions.py`."""
    kinds = await _session_update_kinds_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path
    )
    assert "prompt_suggestions_update" not in kinds, (
        "ACP-CLIENTCAP-008: prompt_suggestions_update sent without "
        "clientCapabilities.session.promptSuggestions advertised"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-009")
async def test_no_cursor_update_without_client_capability(agent_launch, agent_initialize_result, tmp_path):
    """ACP-CLIENTCAP-009. See module docstring; covers `session/load` replay too."""
    kinds = await _session_update_kinds_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path
    )
    assert "cursor_update" not in kinds, (
        "ACP-CLIENTCAP-009: cursor_update sent without clientCapabilities.session.cursors advertised"
    )


def _rewind_cursor_updates(entries: list[TranscriptEntry]) -> list[str]:
    """The `cursorId` of every `cursor_update` among `entries` whose `capabilities.rewind` is not
    omitted or `null`."""
    found = []
    for entry in entries:
        if session_update_kind(entry) != "cursor_update":
            continue
        update = entry.parsed["params"]["update"]
        capabilities = update.get("capabilities")
        if isinstance(capabilities, dict) and capabilities.get("rewind") is not None:
            found.append(str(update.get("cursorId")))
    return found


async def _cursors_connection_received(
    request, agent_launch, agent_initialize_result, tmp_path
) -> list[TranscriptEntry]:
    """Every line the agent sent on the cursor rows' connection, which advertises `session.cursors`
    and no `session.rewind` (`test_cursors.py`)."""
    connection = await cursors_connection(request, agent_launch, agent_initialize_result, tmp_path)
    return [entry for entry in connection.transcript if entry.direction is Direction.RECEIVED]


@pytest.mark.requirement("ACP-CLIENTCAP-010")
async def test_no_session_rewound_without_client_capability(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-010. See module docstring; covers `session/load` replay too. Judged on the
    `clientCapabilities: {}` connection, and on the cursor rows' connection. What an agent sends once
    `session.rewind` *is* advertised is judged by `test_rewind.py`."""
    kinds = await _session_update_kinds_with_no_client_capabilities(
        agent_launch, agent_initialize_result, tmp_path
    )
    assert "session_rewound" not in kinds, (
        "ACP-CLIENTCAP-010: session_rewound sent without clientCapabilities.session.rewind advertised"
    )
    entries = await _cursors_connection_received(request, agent_launch, agent_initialize_result, tmp_path)
    assert all(session_update_kind(entry) != "session_rewound" for entry in entries), (
        "ACP-CLIENTCAP-010: session_rewound sent without clientCapabilities.session.rewind advertised, "
        "on the connection that advertised `session.cursors` only"
    )


@pytest.mark.requirement("ACP-CLIENTCAP-011")
async def test_no_rewind_cursor_without_client_capability(
    request, agent_launch, agent_initialize_result, tmp_path
):
    """ACP-CLIENTCAP-011. See module docstring; covers `session/load` replay too. Judged on the cursor
    rows' connection, where cursors are announced, and on the `clientCapabilities: {}` connection."""
    entries = await _received_with_no_client_capabilities(agent_launch, agent_initialize_result, tmp_path)
    rewind_cursors = _rewind_cursor_updates(entries)
    assert not rewind_cursors, (
        f"ACP-CLIENTCAP-011: cursors {rewind_cursors!r} advertised `capabilities.rewind` without "
        "clientCapabilities.session.rewind advertised"
    )
    entries = await _cursors_connection_received(request, agent_launch, agent_initialize_result, tmp_path)
    rewind_cursors = _rewind_cursor_updates(entries)
    assert not rewind_cursors, (
        f"ACP-CLIENTCAP-011: cursors {rewind_cursors!r} advertised `capabilities.rewind` without "
        "clientCapabilities.session.rewind advertised, on the connection that advertised `session.cursors` only"
    )
