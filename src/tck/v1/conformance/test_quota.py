"""Quota: `quota/status` and `quota/status_update` (ACP-QUOTA-001, ACP-QUOTA-003).

Both are gated on `agentCapabilities.quota` with `@pytest.mark.capability(...)`
(`docs/protocol/v1/draft/initialization.mdx:369-371`). `ACP-QUOTA-001` is CAPABILITY and, on a `-32000`
reply, SKIPs with the `AUTH-GATED:` marker as every CAPABILITY row does. `ACP-QUOTA-003` is ADVISORY
and never carries it, since an ADVISORY row must not block the verdict.
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from tck.common.harness import Direction, TranscriptEntry
from tck.v1.protocol import AUTHENTICATION_REQUIRED, METHOD_NOT_FOUND
from tck.v1.validation import validate_agent_response

from ._helpers import (
    connected_agent,
    quiet_period,
    quota_status,
    read_answering,
    request_reply,
    run_prompt,
    skip_if_auth_required,
    skip_if_version_mismatch,
)

_PROMPT_TEXT = "Say hello."


def snapshot_of(params: Any) -> str:
    """What a `quota/status` result or `quota/status_update` reports, for comparing two: the
    parameters without `_meta`."""
    body = {key: value for key, value in params.items() if key != "_meta"} if isinstance(params, dict) else params
    return json.dumps(body, sort_keys=True)


def repeated_snapshots(
    transcript: list[TranscriptEntry], status_response: TranscriptEntry | None
) -> tuple[int, list[Any]]:
    """`(updates compared, repeated update params)` over the agent's `quota/status_update`s, in wire
    order. The last snapshot sent is the previous update or, before any, the `quota/status` result
    (`status_response`, when it is a success); an update with no earlier snapshot is not compared."""
    last: str | None = None
    compared = 0
    repeated: list[Any] = []
    for entry in transcript:
        if entry.direction is not Direction.RECEIVED:
            continue
        message = entry.parsed
        if not isinstance(message, dict):
            continue
        if entry is status_response:
            result = message.get("result")
            if isinstance(result, dict):
                last = snapshot_of(result)
        elif message.get("method") == "quota/status_update" and "id" not in message:
            current = snapshot_of(message.get("params"))
            if last is not None:
                compared += 1
                if current == last:
                    repeated.append(message.get("params"))
            last = current
    return compared, repeated


@pytest.mark.requirement("ACP-QUOTA-001")
@pytest.mark.capability("agentCapabilities.quota")
async def test_quota_status_is_implemented(agent_launch, agent_initialize_result):
    """ACP-QUOTA-001. `quota/status` with `{}` params right after `initialize` is not `-32601`, and a
    result validates as `QuotaStatusResponse`. Any other error SKIPs (the agent MAY be unable to
    get quota data); `-32000` SKIPs with `AUTH-GATED:` (`skip_if_auth_required`)."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    async with connected_agent(agent_launch) as agent:
        reply = await quota_status(agent, timeout=agent_launch.default_timeout)
    skip_if_auth_required(reply.entry, "quota/status")
    assert reply.error_code != METHOD_NOT_FOUND, (
        f"quota/status was answered -32601 (method not found) although `quota` is advertised: {reply.entry.text!r}"
    )
    if reply.error is not None:
        pytest.skip(f"quota/status failed (the agent MAY be unable to get quota data): {reply.entry.text!r}")
    issues = validate_agent_response("quota/status", reply.entry.parsed)
    assert not issues, f"quota/status result failed QuotaStatusResponse validation: {issues!r}"


@pytest.mark.requirement("ACP-QUOTA-003")
@pytest.mark.capability("agentCapabilities.quota")
async def test_quota_updates_differ_from_the_last_snapshot(agent_launch, agent_initialize_result, tmp_path):
    """ACP-QUOTA-003 (ADVISORY). Over one connection that asks `quota/status`, runs one prompt turn and
    waits a quiet period (the spec gives no deadline), no `quota/status_update` repeats the last snapshot
    sent (`_meta` ignored): the previous update, or before any, the `quota/status` result. SKIPs, never with
    `AUTH-GATED:`, on `-32000`, and when no update could be compared (none arrived, or the first had no
    earlier snapshot)."""
    if agent_initialize_result.result is not None:
        skip_if_version_mismatch(agent_initialize_result.result)
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        status = await quota_status(agent, timeout=timeout)
        if status.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("quota/status returned -32000 (authentication required)")
        created = await request_reply(
            agent, "session/new", {"cwd": str(tmp_path), "mcpServers": []}, timeout=timeout
        )
        if created.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("session/new returned -32000 (authentication required)")
        session_id = created.result.get("sessionId") if created.result is not None else None
        assert isinstance(session_id, str), f"session/new did not return a string sessionId: {created.entry.text!r}"
        await run_prompt(agent, session_id, [{"type": "text", "text": _PROMPT_TEXT}], timeout=timeout)
        await read_answering(agent, quiet_period(timeout), since=len(agent.transcript))
        compared, repeated = repeated_snapshots(agent.transcript, status.entry)
    if compared == 0:
        pytest.skip("no quota/status_update arrived that had an earlier snapshot to compare with")
    assert not repeated, (
        "quota/status_update repeated the last snapshot sent on the connection, although agents "
        f"SHOULD NOT send an unchanged one: {repeated!r}"
    )
