"""Content hints an agent attaches to its own content blocks: ACP-CONTENT-201 (an icon's `sizes`) and
ACP-CONTENT-202 (`annotations.lastModified`).

Both are ADVISORY and passive: they read the content blocks the agent authors over one `session/new`
and prompt turn (`agent_content_blocks`: agent message and thought, tool-call content, compaction
summary, prompt suggestion and permission-request tool calls; never a user message) and SKIP when
the agent sends no such hint. The open-enum rules for the same blocks (`type`, `Role`, `IconTheme`)
belong to `ACP-ENUM-201`.

An ADVISORY row must not block the verdict, so these tests never SKIP with the `AUTH-GATED:` marker:
a `-32000` answer, an unusable `--auth-method`, or a login that fails or never answers SKIPs plainly
(hence the local `_agent_blocks` instead of `connected_agent`'s embedded login and `new_session`).
"""

from __future__ import annotations

from typing import Any

import pytest

from tck.common.harness import AgentTimeout, Direction
from tck.common.plugin import current_auth_method_id, current_initialize_auth_methods
from tck.v2 import SPEC
from tck.v2.protocol import (
    AUTHENTICATION_REQUIRED,
    agent_content_blocks,
    is_iso8601_date_or_datetime,
    is_valid_icon_size,
)

from ._helpers import (
    Reply,
    connected_agent,
    iter_messages,
    request_reply,
    run_prompt,
    skip_if_version_mismatch,
)

_PROMPT_TEXT = "hi"


async def _skip_unless_logged_in(agent, timeout: float) -> None:
    """Send `auth/login` for `--auth-method` when one was given and may be used (advertised, not a
    `terminal` entry: client MUST NOTs, `authentication.mdx:180,221-222`); SKIP, plainly, when it
    cannot be or does not succeed."""
    method_id = current_auth_method_id()
    auth_methods = current_initialize_auth_methods()
    if method_id is None or not auth_methods:
        return
    match = next(
        (m for m in auth_methods if isinstance(m, dict) and m.get("methodId") == method_id), None
    )
    if match is None or match.get("type") == "terminal":
        pytest.skip(f"not calling auth/login: --auth-method {method_id!r} is not usable")
    req_id = await agent.send_request("auth/login", {"methodId": method_id})
    try:
        entry = await agent.wait_for_response(req_id, timeout=timeout)
    except AgentTimeout:
        pytest.skip(f"auth/login with methodId={method_id!r} did not answer within {timeout}s")
    if Reply(entry).result is None:
        pytest.skip(f"auth/login with methodId={method_id!r} failed: {entry.text!r}")


async def _agent_blocks(agent_launch, tmp_path) -> list[tuple[str, dict[str, Any]]]:
    """`(where, block)` for every object content block the agent authored over `session/new` and
    one prompt turn."""
    timeout = agent_launch.default_timeout
    async with connected_agent(agent_launch, handshake=False) as agent:
        req_id = await agent.send_request("initialize", SPEC.initialize_params())
        init = Reply(await agent.wait_for_response(req_id, timeout=agent_launch.startup_timeout))
        assert init.result is not None, f"initialize did not succeed: {init.entry.text!r}"
        skip_if_version_mismatch(init.result)
        await _skip_unless_logged_in(agent, agent_launch.startup_timeout)
        created = await request_reply(agent, "session/new", {"cwd": str(tmp_path)}, timeout=timeout)
        if created.error_code == AUTHENTICATION_REQUIRED:
            pytest.skip("session/new returned -32000 (authentication required)")
        session_id = created.result.get("sessionId") if created.result is not None else None
        assert isinstance(session_id, str) and session_id, (
            f"session/new did not return a sessionId: {created.entry.text!r}"
        )
        await run_prompt(agent, session_id, [{"type": "text", "text": _PROMPT_TEXT}], timeout=timeout)
    return [
        (where, block)
        for entry in agent.transcript
        if entry.direction is Direction.RECEIVED
        for message in iter_messages(entry)
        for where, block in agent_content_blocks(message.get("method"), message.get("params"))
        if isinstance(block, dict)
    ]


@pytest.mark.requirement("ACP-CONTENT-201")
@pytest.mark.capability("capabilities.session")
async def test_icon_sizes_are_wxh_or_any(agent_launch, tmp_path):
    """ACP-CONTENT-201 (ADVISORY). Each `sizes` entry of an icon in an agent-authored `resource_link`
    block is `WxH` (digits) or `any` (`schema/v2/schema.unstable.json#/$defs/Icon/properties/sizes`,
    `content.mdx:236-240`: "SHOULD"). Omitted or `null` `sizes` is not judged, and SKIPs the row
    when no icon carries any."""
    judged = 0
    problems: list[str] = []
    for where, block in await _agent_blocks(agent_launch, tmp_path):
        icons = block.get("icons")
        for icon in icons if isinstance(icons, list) else []:
            sizes = icon.get("sizes") if isinstance(icon, dict) else None
            for size in sizes if isinstance(sizes, list) else []:
                judged += 1
                if not is_valid_icon_size(size):
                    problems.append(f"{where}: icon size {size!r}")
    if not judged:
        pytest.skip("the agent sent no icon with sizes during this turn")
    assert not problems, "icon sizes that are neither `WxH` nor `any`: " + "; ".join(problems)


@pytest.mark.requirement("ACP-CONTENT-202")
@pytest.mark.capability("capabilities.session")
async def test_last_modified_is_iso_8601(agent_launch, tmp_path):
    """ACP-CONTENT-202 (ADVISORY). A string `annotations.lastModified` on an agent-authored content
    block is an ISO 8601 date or date-time (`content.mdx:42`;
    `schema/v2/schema.unstable.json#/$defs/Annotations/properties/lastModified`). `null` and an
    omitted value are not judged, and SKIP the row when no block carries one."""
    judged = 0
    problems: list[str] = []
    for where, block in await _agent_blocks(agent_launch, tmp_path):
        annotations = block.get("annotations")
        last_modified = annotations.get("lastModified") if isinstance(annotations, dict) else None
        if not isinstance(last_modified, str):
            continue
        judged += 1
        if not is_iso8601_date_or_datetime(last_modified):
            problems.append(f"{where}: lastModified {last_modified!r}")
    if not judged:
        pytest.skip("the agent sent no annotations.lastModified during this turn")
    assert not problems, "lastModified values that are not ISO 8601: " + "; ".join(problems)
