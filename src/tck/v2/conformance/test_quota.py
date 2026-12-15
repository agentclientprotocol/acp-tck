"""Quota: `quota/status` and `quota/status_update` (ACP-QUOTA-001, ACP-QUOTA-003).

Both are gated on `capabilities.quota` with `@pytest.mark.capability(...)`
(`initialization.mdx:314-319`). `ACP-QUOTA-001` is CAPABILITY and, on a `-32000` reply, SKIPs with the
`AUTH-GATED:` marker as every CAPABILITY row does. `ACP-QUOTA-003` is ADVISORY and never carries it,
since an ADVISORY row must not block the verdict.
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from tck.common.harness import Direction, TranscriptEntry
from tck.v2.protocol import AUTHENTICATION_REQUIRED, METHOD_NOT_FOUND
from tck.v2.validation import validate_agent_response

from ._helpers import (
    advertises_session,
    connected_agent,
    drain_quiet,
    iter_messages,
    quiet_period,
    quota_status,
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


def repeated_snapshots(transcript: list[TranscriptEntry]) -> tuple[int, list[Any]]:
    """`(updates compared, repeated update params)` over the agent's `quota/status_update`s, in wire
    order. Each update is compared only with the update before it: a `quota/status` response does not
    count as a sent snapshot (as for `ACP-AUTH-010`), and the first update is not compared."""
    last: str | None = None
    compared = 0
    repeated: list[Any] = []
    for entry in transcript:
        if entry.direction is not Direction.RECEIVED:
            continue
        for message in iter_messages(entry):
            if message.get("method") != "quota/status_update" or "id" in message:
                continue
            current = snapshot_of(message.get("params"))
            if last is not None:
                compared += 1
                if current == last:
                    repeated.append(message.get("params"))
            last = current
    return compared, repeated


@pytest.mark.requirement("ACP-QUOTA-001")
@pytest.mark.capability("capabilities.quota")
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
@pytest.mark.capability("capabilities.quota")
async def test_quota_updates_differ_from_the_previous_update(agent_launch, agent_initialize_result, tmp_path):
    """ACP-QUOTA-003 (ADVISORY). Over one connection that asks `quota/status`, runs one prompt turn and
    waits a quiet period (the spec gives no deadline), no `quota/status_update` repeats the update before
    it (`_meta` ignored). A `quota/status` result is not a sent update (as for `ACP-AUTH-010`). SKIPs, never
    with `AUTH-GATED:`, on `-32000`, without `capabilities.session`, and with fewer than two updates."""
    init_result = agent_initialize_result.result
    if init_result is not None:
        skip_if_version_mismatch(init_result)
        if not advertises_session(init_result):
            pytest.skip("capability 'capabilities.session' not advertised by the agent under test")
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch) as agent:
        status = await quota_status(agent, timeout=timeout)
        if status.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("quota/status returned -32000 (authentication required)")
        created = await request_reply(agent, "session/new", {"cwd": str(tmp_path)}, timeout=timeout)
        if created.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("session/new returned -32000 (authentication required)")
        session_id = created.result.get("sessionId") if created.result is not None else None
        assert isinstance(session_id, str), f"session/new did not return a string sessionId: {created.entry.text!r}"
        await run_prompt(agent, session_id, [{"type": "text", "text": _PROMPT_TEXT}], timeout=timeout)
        await drain_quiet(agent, quiet_period(timeout), answer_requests=True)
        compared, repeated = repeated_snapshots(agent.transcript)
    if compared == 0:
        pytest.skip("fewer than two quota/status_update notifications arrived, so none could be compared")
    assert not repeated, (
        "quota/status_update repeated the previous update's snapshot, although agents "
        f"SHOULD NOT send an unchanged one: {repeated!r}"
    )
