"""ACP v2 protocol-level constants and method inventories.

v2 is in Preview upstream (schema `2.0.0-beta.N`). The TCK checks the v2 *draft* pages and the
unstable schema, which may still change.

Everything here is derived from the vendored spec artifacts in `tck/v2/schema/` (see
`tck/v2/schema/VENDORED.md` for provenance) rather than hand-copied from documentation, so a
schema refresh re-derives these automatically. Deliberately duplicated from `tck.v1.protocol`
rather than imported -- each version's schema-derivation code is honest duplication, not shared
machinery that would couple the two versions' schema shapes together, since the two will drift
as v2 evolves.
"""

from __future__ import annotations

import calendar
import json
import re
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = 2
"""The ACP protocol version `tck.v2` speaks. Wire encoding is a bare JSON integer, not a version
string, same as v1."""

SCHEMA_DIR = Path(__file__).parent / "schema"

SCHEMA_REVISION = "6cfd016aa671d049c7ae35a0354f09b68168050c"
"""The spec commit the vendored `schema/{schema,meta}.unstable.json` -- and every
requirement citation in `tck.v2.requirements` -- are pinned to (see `schema/VENDORED.md`). v2 is
in Preview upstream (schema `2.0.0-beta.7` at this commit). The TCK checks the v2 *draft* pages
and the unstable schema, which may still change; expect this pin to move more often than v1's."""

# JSON-RPC / ACP error codes (schema/v2/schema.unstable.json#/$defs/ErrorCode; `error.mdx:26-36,75-76`).
# Unchanged from v1, plus `UNSUPPORTED_PROTOCOL_VERSION` and the unstable `-32003` (Quota exceeded)
# and `-32004` (Overloaded), which `ERROR_CODES` also carries.
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
REQUEST_CANCELLED = -32800
AUTHENTICATION_REQUIRED = -32000
RESOURCE_NOT_FOUND = -32002
UNSUPPORTED_PROTOCOL_VERSION = -32022

# Stop-reason values (the `stopReason` discriminator of
# schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/anyOf). The five v1 constants plus v2's
# `error`; the union also has an open `"other"` fallback branch (`type: "string"`, no defined
# `const`) that still accepts unknown values -- see `is_valid_open_enum_value` below, which is
# the hand-written check that enforces the `_`-prefix extensibility rule the schema itself
# cannot express.
STOP_REASON_END_TURN = "end_turn"
STOP_REASON_MAX_TOKENS = "max_tokens"
STOP_REASON_MAX_TURN_REQUESTS = "max_turn_requests"
STOP_REASON_REFUSAL = "refusal"
STOP_REASON_CANCELLED = "cancelled"
STOP_REASON_ERROR = "error"
STOP_REASONS = frozenset(
    {
        STOP_REASON_END_TURN,
        STOP_REASON_MAX_TOKENS,
        STOP_REASON_MAX_TURN_REQUESTS,
        STOP_REASON_REFUSAL,
        STOP_REASON_CANCELLED,
        STOP_REASON_ERROR,
    }
)

# Open-enum value sets for `ACP-ENUM-201` (schema/v2/schema.unstable.json's
# `ToolKind`, `ToolCallStatus`, `PlanEntryPriority`, `PlanEntryStatus`,
# `SessionUpdate.sessionUpdate`, `StateUpdate.state`, `ToolCallContent.type`,
# `PermissionOptionKind`). Hand-copied
# constants, same as `STOP_REASONS` above. `tests/v2/test_validation.py`'s
# `test_enum_sets_match_the_schema` independently re-derives each of these from the schema's
# own `anyOf`/`const` branches and asserts equality, so a schema refresh that adds, removes, or
# renames a branch is caught as a test failure rather than silently drifting out of sync.
TOOL_KIND = frozenset(
    {"read", "edit", "delete", "move", "search", "execute", "think", "fetch", "switch_mode", "other"}
)
TOOL_CALL_STATUS = frozenset(
    {"pending", "in_progress", "paused", "completed", "failed", "cancelled"}
)
PLAN_ENTRY_PRIORITY = frozenset({"high", "medium", "low"})
PLAN_ENTRY_STATUS = frozenset({"pending", "in_progress", "completed", "cancelled"})
SESSION_UPDATE_KIND = frozenset(
    {
        "user_message_chunk",
        "user_message",
        "agent_message_chunk",
        "agent_message",
        "agent_thought_chunk",
        "agent_thought",
        "state_update",
        "tool_call_content_chunk",
        "tool_call_update",
        "terminal_update",
        "terminal_output_chunk",
        "plan_update",
        "available_commands_update",
        "config_option_update",
        "session_info_update",
        "usage_update",
        "notice",
        "plan_removed",
        "compaction_update",
        "compaction_summary_chunk",
        "session_message",
        "session_message_chunk",
        "subagent_update",
        "cursor_update",
        "prompt_suggestions_update",
        "replay_complete",
        "session_rewound",
    }
)
STATE_UPDATE_STATE = frozenset({"running", "idle", "requires_action", "unknown"})
TOOL_CALL_CONTENT_TYPE = frozenset({"content", "diff", "terminal", "session"})
PERMISSION_OPTION_KIND = frozenset({"allow_once", "allow_always", "reject_once", "reject_always"})
# More `ACP-ENUM-201` sites: `PlanUpdateContent.type`, the diff-content enums,
# `AvailableCommand.type`, `BackgroundWork.type`, `CursorAnchor.type`, `CursorAnchorPosition` and `RequestPermissionSubject.type`. Cross-checked against the schema the same way as the sets above.
PLAN_CONTENT_TYPE = frozenset({"items", "markdown"})
DIFF_OPERATION = frozenset({"add", "delete", "modify", "move", "copy"})
DIFF_FILE_TYPE = frozenset({"text", "binary", "directory", "symlink"})
DIFF_PATCH_FORMAT = frozenset({"git_patch"})
AVAILABLE_COMMAND_TYPE = frozenset({"command", "skill"})
# `AvailableCommandInput.type` (a command's `input`); `slash-commands.mdx:124` says custom input types
# begin with `_`.
AVAILABLE_COMMAND_INPUT_TYPE = frozenset({"text"})
# `ContentBlock.type`, `Role` (`annotations.audience`) and `IconTheme` (`icons[].theme`); the schema's
# `other` branches accept any string, and `content.mdx:38` and `extensibility.mdx:242` say custom values
# begin with `_`.
CONTENT_BLOCK_TYPE = frozenset({"text", "image", "audio", "resource_link", "resource", "skill"})
ROLE = frozenset({"assistant", "user"})
ICON_THEME = frozenset({"light", "dark"})
# `BackgroundWork.type` (a `state_update`'s `background` items); the schema's `other` branch accepts
# any string, and says values that do not begin with `_` are reserved for future ACP variants.
BACKGROUND_WORK_TYPE = frozenset({"terminal", "tool_call", "subagent"})
# `CursorAnchor.type` and `CursorAnchorPosition` (a `cursor_update`'s `anchor`); the schema's
# fallbacks accept any string, and `prompt-lifecycle.mdx:1008` says both take custom and future values.
CURSOR_ANCHOR_TYPE = frozenset(
    {"user_message", "agent_message", "agent_thought", "session_message", "tool_call", "compaction"}
)
CURSOR_ANCHOR_POSITION = frozenset({"before", "after"})
# `RequestPermissionSubject.type`; the `other` branch accepts any string and reserves non-`_` values
# for future ACP variants.
PERMISSION_SUBJECT_TYPE = frozenset({"tool_call", "command"})


def is_valid_open_enum_value(value: Any, defined: frozenset[str]) -> bool:
    """A value for an open enum / tagged-union discriminator (e.g. a stop reason) is
    legal iff it is one of `defined`'s fixed constants, OR it is a string beginning with `_`
    (reserved for implementation-specific extensions). Any other value -- including a
    non-`_`-prefixed string the schema's own open `"other"` fallback branch would otherwise
    accept -- is reserved for future ACP variants and is not legal for *this* agent to emit.

    Never raises, even for an unhashable agent-supplied `value` (a `list`/`dict`): the
    `isinstance` check runs before any membership test against `defined`, which would otherwise
    raise `TypeError` for `value in defined` on an unhashable `value`.
    """
    if not isinstance(value, str):
        return False
    return value in defined or value.startswith("_")


_ICON_SIZE = re.compile(r"[0-9]+x[0-9]+")


def is_valid_icon_size(value: Any) -> bool:
    """An `Icon.sizes` entry is `WxH` (digits, e.g. `48x48`) or `any` (the `Icon` schema description,
    `content.mdx:236-240`)."""
    return isinstance(value, str) and (value == "any" or _ICON_SIZE.fullmatch(value) is not None)


# An ISO 8601 date -- calendar (`2025`, `2025-01`, `2025-01-12`, basic `20250112`), ordinal (`2025-012`)
# or week (`2025-W02`, `2025-W02-7`) -- and, after a date that names a day, an optional time of day
# (`T15`, `T15:00`, `T15:00:58`, the lowest component with a decimal fraction) and UTC offset (`Z`,
# `+02`, `+02:00`, `+0200`). The extended and basic forms are not mixed, bar the offset.
_ISO_DATE_EXTENDED = (
    r"(?P<y>[0-9]{4})(?:-(?P<m>[0-9]{2})(?:-(?P<d>[0-9]{2}))?|-(?P<o>[0-9]{3})"
    r"|-W(?P<w>[0-9]{2})(?:-(?P<wd>[0-9]))?)?"
)
_ISO_DATE_BASIC = (
    r"(?P<y>[0-9]{4})(?:(?P<m>[0-9]{2})(?P<d>[0-9]{2})|(?P<o>[0-9]{3})|W(?P<w>[0-9]{2})(?P<wd>[0-9])?)?"
)
_ISO_8601_EXTENDED = re.compile(
    _ISO_DATE_EXTENDED
    + r"(?:T(?P<H>[0-9]{2})(?::(?P<M>[0-9]{2})(?::(?P<S>[0-9]{2}))?)?(?:[.,](?P<f>[0-9]+))?"
    r"(?P<z>Z|[+-][0-9]{2}(?::?[0-9]{2})?)?)?"
)
_ISO_8601_BASIC = re.compile(
    _ISO_DATE_BASIC
    + r"(?:T(?P<H>[0-9]{2})(?:(?P<M>[0-9]{2})(?P<S>[0-9]{2})?)?(?:[.,](?P<f>[0-9]+))?"
    r"(?P<z>Z|[+-][0-9]{2}(?:[0-9]{2})?)?)?"
)


def _valid_iso_date(parts: dict[str, str | None]) -> bool:
    year = int(parts["y"] or 0)
    if parts["m"] is not None:
        month = int(parts["m"])
        if not 1 <= month <= 12:
            return False
        return parts["d"] is None or 1 <= int(parts["d"]) <= calendar.monthrange(year, month)[1]
    if parts["o"] is not None:
        return 1 <= int(parts["o"]) <= (366 if calendar.isleap(year) else 365)
    if parts["w"] is not None:
        try:
            date.fromisocalendar(year, int(parts["w"]), int(parts["wd"] or 1))
        except ValueError:
            return False
    return True


def _valid_iso_time(parts: dict[str, str | None]) -> bool:
    hour = int(parts["H"] or 0)
    minute, second = int(parts["M"] or 0), int(parts["S"] or 0)
    if hour > 24 or minute > 59 or second > 60:  # 60: a leap second
        return False
    if hour == 24 and (minute or second or (parts["f"] or "").strip("0")):  # 24:00 ends the day
        return False
    zone = parts["z"]
    if zone is not None and zone != "Z":
        digits = zone[1:].replace(":", "")
        if int(digits[:2]) > 23 or (len(digits) > 2 and int(digits[2:]) > 59):
            return False
    return True


def is_iso8601_date_or_datetime(value: Any) -> bool:
    """A string that is an ISO 8601 date or date-time (`content.mdx:42`: `lastModified` is an ISO 8601
    string such as `2025-01-12T15:00:58Z`), at any precision: a year, a year and month or a full
    calendar, ordinal or week date, with or without a time of day, fraction and UTC offset. The
    date and the time must be real; a time needs a date that names a day."""
    if not isinstance(value, str):
        return False
    for pattern in (_ISO_8601_EXTENDED, _ISO_8601_BASIC):
        match = pattern.fullmatch(value)
        if match is None:
            continue
        parts = match.groupdict()
        if not _valid_iso_date(parts):
            continue
        if parts["H"] is None:
            return True
        names_a_day = parts["d"] is not None or parts["o"] is not None or (parts["w"] is not None and parts["wd"])
        if names_a_day and _valid_iso_time(parts):
            return True
    return False


def agent_content_blocks(method: Any, params: Any) -> list[tuple[str, Any]]:
    """Every `ContentBlock` an agent-authored message carries, as `(where, block)`. Reads a
    `session/update`'s `update` (agent message and thought, tool-call content, compaction summary,
    prompt-suggestion prompts) and a `session/request_permission`'s `subject.toolCall.content`.
    User messages (`user_message`, `user_message_chunk`) and inter-session messages
    (`session_message*`, whose participants the spec does not call users) are not read, so a
    caller finds content that appears outside user messages (`content.mdx:270`). A malformed
    value yields nothing for its site."""
    if not isinstance(params, dict):
        return []
    found: list[tuple[str, Any]] = []

    def add(where: str, blocks: Any) -> None:
        found.extend((where, block) for block in (blocks if isinstance(blocks, list) else []))

    def tool_call_blocks(items: Any) -> list[Any]:
        return [
            item.get("content")
            for item in (items if isinstance(items, list) else [])
            if isinstance(item, dict) and item.get("type") == "content"
        ]

    if method == "session/request_permission":
        subject = params.get("subject")
        tool_call = subject.get("toolCall") if isinstance(subject, dict) else None
        if isinstance(tool_call, dict):
            add("session/request_permission subject.toolCall", tool_call_blocks(tool_call.get("content")))
    elif method == "session/update" and isinstance(params.get("update"), dict):
        update = params["update"]
        kind = update.get("sessionUpdate")
        where = f"session/update {kind}"
        if kind in ("agent_message_chunk", "agent_thought_chunk", "compaction_summary_chunk"):
            add(where, [update.get("content")])
        elif kind in ("agent_message", "agent_thought"):
            add(where, update.get("content"))
        elif kind == "compaction_update":
            add(where, update.get("summary"))
        elif kind in ("tool_call", "tool_call_update"):
            add(where, tool_call_blocks(update.get("content")))
        elif kind == "tool_call_content_chunk":
            add(where, tool_call_blocks([update.get("content")]))
        elif kind == "prompt_suggestions_update":
            suggestions = update.get("suggestions")
            for suggestion in suggestions if isinstance(suggestions, list) else []:
                if isinstance(suggestion, dict):
                    add(where, suggestion.get("prompt"))
    return found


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


def judge_w3c_meta(meta: dict[str, Any]) -> tuple[int, list[str]]:
    """`(keys judged, problems)` for the root W3C keys of one `_meta` object. A `null` value is
    skipped: on updates `_meta` is a patch where `null` removes the key
    (`extensibility.mdx:111-118`), so it carries no value to judge."""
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


def is_namespaced_meta_key(key: str) -> bool:
    """`<reverse-dns>/<name>`: a prefix of two or more dot-separated labels ending in `/`, then a
    name, whose second label is not `agentclientprotocol` (that namespace is reserved for ACP;
    `extensibility.mdx:105,262`)."""
    prefix, slash, name = key.partition("/")
    labels = prefix.split(".")
    return bool(
        slash and name and len(labels) >= 2 and all(labels) and labels[1] != "agentclientprotocol"
    )


@lru_cache(maxsize=1)
def load_meta() -> dict[str, Any]:
    """Parse `schema/meta.unstable.json`: a `version` int, plus four flat `{internal_name: "wire/
    method"}` dicts -- `agentMethods`, `clientMethods`, `protocolMethods` (just
    `cancel_request` -> `$/cancel_request`, same as v1), and `proxyMethods` (proxy-chain
    methods, not used here). Does not itself distinguish requests from notifications -- that
    split is derived from the schema below."""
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

    Each variant $def carries its own `x-method` annotation (e.g. `UpdateSessionNotification` ->
    `session/update`); `Ext*` defs carry no `x-side`/`x-method` annotation and are skipped since
    their method name is dynamic (`_`-prefixed, caller-chosen).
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
"""Wire methods the agent must be able to handle (client -> agent), requests and notifications
alike."""

CLIENT_METHODS: frozenset[str] = frozenset(load_meta()["clientMethods"].values())
"""Wire methods the client must be able to handle (agent -> client), requests and notifications
alike."""

PROTOCOL_METHODS: frozenset[str] = frozenset(load_meta()["protocolMethods"].values())
"""Bidirectional protocol-level notifications (`$/cancel_request`)."""

AGENT_NOTIFICATIONS: frozenset[str] = _notification_methods("ClientNotification") & AGENT_METHODS
"""Subset of `AGENT_METHODS` that are notifications, not requests (`session/cancel`)."""

CLIENT_NOTIFICATIONS: frozenset[str] = _notification_methods("AgentNotification") & CLIENT_METHODS
"""Subset of `CLIENT_METHODS` that are notifications, not requests (`session/update`,
`elicitation/complete`)."""

KNOWN_METHODS: frozenset[str] = AGENT_METHODS | CLIENT_METHODS | PROTOCOL_METHODS
"""The full "known method" union across the agent, client, and protocol inventories (not
`proxyMethods`)."""


ERROR_CODES: frozenset[int] = _const_members("ErrorCode")
"""The named `ErrorCode` values (`error.mdx:26-36,75-76`); any other code is "other"."""

AUTH_STATES: frozenset[str] = _const_members("AuthState")
"""The defined `AuthState` values; any other string must start with `_`."""
