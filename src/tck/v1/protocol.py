"""ACP v1 protocol-level constants and method inventories.

Everything here is derived from the vendored spec artifacts in `tck/v1/schema/` (see
`tck/v1/schema/VENDORED.md` for provenance) rather than hand-copied from documentation, so a
schema refresh re-derives these automatically.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = 1
"""The ACP protocol version `tck.v1` speaks. Wire encoding is a bare JSON integer, not a
version string. `tck.v2` declares its own `PROTOCOL_VERSION` in `tck/v2/protocol.py` -- see
`tck.common.version.VersionSpec` for how the two coexist without either module reading the
other's constant.
"""

SCHEMA_DIR = Path(__file__).parent / "schema"

SCHEMA_REVISION = "6cfd016aa671d049c7ae35a0354f09b68168050c"
"""The spec commit the vendored `schema/{schema,meta}.unstable.json` -- and every requirement
citation in `tck.v1.requirements` -- are pinned to (see `schema/VENDORED.md`). Single source of
truth: `tck.v1.requirements.SPEC_REVISION` and `Report.schema_revision` both read it from here."""

# JSON-RPC / ACP error codes (schema/v1/schema.unstable.json#/$defs/ErrorCode). Names follow
# the schema's own `title` for each variant.
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
REQUEST_CANCELLED = -32800
AUTHENTICATION_REQUIRED = -32000
RESOURCE_NOT_FOUND = -32002

# `StopReason` values (schema/v1/schema.unstable.json#/$defs/StopReason). Closed enum in v1.
STOP_REASON_END_TURN = "end_turn"
STOP_REASON_MAX_TOKENS = "max_tokens"
STOP_REASON_MAX_TURN_REQUESTS = "max_turn_requests"
STOP_REASON_REFUSAL = "refusal"
STOP_REASON_CANCELLED = "cancelled"
STOP_REASONS = frozenset(
    {
        STOP_REASON_END_TURN,
        STOP_REASON_MAX_TOKENS,
        STOP_REASON_MAX_TURN_REQUESTS,
        STOP_REASON_REFUSAL,
        STOP_REASON_CANCELLED,
    }
)


@lru_cache(maxsize=1)
def load_meta() -> dict[str, Any]:
    """Parse `schema/meta.unstable.json`.

    Structure: a `version` int, plus four flat `{internal_name: "wire/method"}` dicts --
    `agentMethods`, `clientMethods`, `protocolMethods` (bidirectional, e.g. `$/cancel_request`),
    `proxyMethods` (proxy-chain methods, not used here).
    It doesn't distinguish requests from notifications -- that split is derived from
    `schema.unstable.json` below.
    """
    return json.loads((SCHEMA_DIR / "meta.unstable.json").read_text())


@lru_cache(maxsize=1)
def load_schema() -> dict[str, Any]:
    """Parse `schema/schema.unstable.json`."""
    return json.loads((SCHEMA_DIR / "schema.unstable.json").read_text())


def _const_members(def_name: str) -> frozenset[Any]:
    """The `const` values of a schema `anyOf` enum `$def`, ignoring its open "other" variant."""
    variants = load_schema()["$defs"][def_name]["anyOf"]
    return frozenset(v["const"] for v in variants if "const" in v)


def _collect_ref_names(node: Any) -> list[str]:
    """Recursively collect every local `$ref` target name (`#/$defs/X` -> `X`) under `node`."""
    names: list[str] = []
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/$defs/"):
            names.append(ref.removeprefix("#/$defs/"))
        for value in node.values():
            names.extend(_collect_ref_names(value))
    elif isinstance(node, list):
        for item in node:
            names.extend(_collect_ref_names(item))
    return names


def _notification_methods(notification_def_name: str) -> frozenset[str]:
    """Wire methods of every non-extension variant listed under a top-level notification
    envelope $def (`AgentNotification` or `ClientNotification`).

    Each variant $def carries its own `x-method` annotation (e.g. `SessionNotification` ->
    `session/update`); `ExtNotification` has none and is skipped since its method name is
    dynamic (`_`-prefixed, caller-chosen).
    """
    defs = load_schema()["$defs"]
    envelope = defs[notification_def_name]
    methods = set()
    for ref_name in _collect_ref_names(envelope.get("properties", {}).get("params", {})):
        method = defs.get(ref_name, {}).get("x-method")
        if method:
            methods.add(method)
    return frozenset(methods)


AGENT_METHODS: frozenset[str] = frozenset(load_meta()["agentMethods"].values())
"""Wire methods the agent must be able to handle (client -> agent), requests and
notifications alike."""

CLIENT_METHODS: frozenset[str] = frozenset(load_meta()["clientMethods"].values())
"""Wire methods the client must be able to handle (agent -> client), requests and
notifications alike."""

PROTOCOL_METHODS: frozenset[str] = frozenset(load_meta()["protocolMethods"].values())
"""Bidirectional protocol-level notifications (`$/cancel_request`)."""

AGENT_NOTIFICATIONS: frozenset[str] = _notification_methods("ClientNotification") & AGENT_METHODS
"""Subset of `AGENT_METHODS` that are notifications, not requests (`session/cancel`,
`mcp/message`)."""

CLIENT_NOTIFICATIONS: frozenset[str] = _notification_methods("AgentNotification") & CLIENT_METHODS
"""Subset of `CLIENT_METHODS` that are notifications, not requests (`session/update`,
`elicitation/complete`)."""


ERROR_CODES: frozenset[int] = _const_members("ErrorCode")
"""The named `ErrorCode` values (`error.mdx`'s codes, including the unstable `-32003` and `-32004`);
any other code is "other"."""

AUTH_STATES: frozenset[str] = _const_members("AuthState")
"""The defined `AuthState` values; any other string must start with `_`."""


_HEX_LOWER = frozenset("0123456789abcdef")


def _is_lower_hex(text: str, length: int) -> bool:
    return len(text) == length and all(ch in _HEX_LOWER for ch in text)


def is_valid_traceparent(value: Any) -> bool:
    """W3C Trace Context `traceparent`: `version-trace_id-parent_id-trace_flags`, lowercase hex
    (2, 32, 16 and 2 digits), version `ff` invalid, trace id and parent id not all zeros. Version
    `00` is exactly those four fields; a later version may append `-<more>` after them
    (https://www.w3.org/TR/trace-context/#traceparent-header-field-values)."""
    if not isinstance(value, str) or len(value) < 55:
        return False
    version, trace_id, parent_id, flags = value[0:2], value[3:35], value[36:52], value[53:55]
    if not (value[2] == value[35] == value[52] == "-"):
        return False
    if not (
        _is_lower_hex(version, 2)
        and _is_lower_hex(trace_id, 32)
        and _is_lower_hex(parent_id, 16)
        and _is_lower_hex(flags, 2)
    ):
        return False
    if version == "ff" or trace_id == "0" * 32 or parent_id == "0" * 16:
        return False
    if len(value) == 55:
        return True
    return version != "00" and value[55] == "-"


W3C_META_KEYS = frozenset({"traceparent", "tracestate", "baggage"})
"""The root `_meta` keys reserved for W3C trace context (`extensibility.mdx:37-41`)."""


def judge_w3c_meta(meta: dict[str, Any]) -> tuple[int, list[str]]:
    """`(keys judged, problems)` for the root W3C keys of one `_meta` object. A `null` value is
    skipped: it is equivalent to the key being omitted."""
    judged = 0
    problems: list[str] = []
    for key in sorted(W3C_META_KEYS):
        value = meta.get(key)
        if value is None:
            continue
        judged += 1
        valid = is_valid_traceparent(value) if key == "traceparent" else isinstance(value, str)
        if not valid:
            problems.append(f"{key}={value!r}")
    return judged, problems
