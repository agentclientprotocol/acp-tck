"""Tests for `tck.v2.validation` -- the v2-specific behaviors called out in its module
docstring: no batching (any array is one issue), no `null` special case for responses, `RequestId`
never `null` (except on an error response), and the open-fallback carve-out in
`find_unknown_root_keys`. Fixtures here are hand-built JSON-RPC messages, not
fixture agents -- unit tests of the validator itself.
"""

from __future__ import annotations

from tck.v2 import protocol, validation
import pytest

from tck.v2.validation import (
    find_unknown_root_keys,
    is_valid_request_id,
    validate_agent_message,
    validate_agent_response,
    validate_response_envelope,
)


# --- root dispatch: object / any array ---


def test_valid_initialize_response_passes():
    msg = {
        "jsonrpc": "2.0",
        "id": 1,
        "result": {
            "protocolVersion": 2,
            "capabilities": {},
            "info": {"name": "fixture", "version": "0.0.0"},
        },
    }
    assert validate_agent_response("initialize", msg) == []


def test_any_array_is_exactly_one_issue_and_is_not_looked_into():
    good = {
        "jsonrpc": "2.0",
        "id": 1,
        "result": {
            "protocolVersion": 2,
            "capabilities": {},
            "info": {"name": "fixture", "version": "0.0.0"},
        },
    }
    for arr in ([], [good], [good, good], [17, True, None]):
        for issues in (validate_agent_message(arr), validate_agent_response("initialize", arr)):
            assert len(issues) == 1, arr
            assert issues[0].path == ""
            assert "array" in issues[0].message
            assert issues[0].schema_path == "#/anyOf"


# --- no null special case (unlike v1's session/load) ---


def test_null_result_fails_for_an_object_response_schema():
    msg = {"jsonrpc": "2.0", "id": 1, "result": None}
    issues = validate_agent_response("initialize", msg)
    assert issues, "a null result must fail validation against InitializeResponse's object schema"


# --- RequestId is never null, except on an error response (overview.mdx:17-19) ---

_ERROR = {"code": -32600, "message": "Invalid Request"}


@pytest.mark.parametrize("value", [1, 0, -7, "abc", ""])
def test_string_and_integer_ids_are_valid(value):
    assert is_valid_request_id(value)
    assert is_valid_request_id(value, allow_null=True)


@pytest.mark.parametrize("value", [True, 1.5, [], {}])
def test_other_id_types_are_never_valid(value):
    assert not is_valid_request_id(value)
    assert not is_valid_request_id(value, allow_null=True)


def test_null_id_is_valid_only_when_null_is_allowed():
    assert not is_valid_request_id(None)
    assert is_valid_request_id(None, allow_null=True)


def test_result_response_with_null_id_is_an_issue():
    issues = validate_response_envelope({"jsonrpc": "2.0", "id": None, "result": {}})
    assert [i.path for i in issues] == ["/id"]
    assert issues[0].schema_path == "#/$defs/RequestId"
    assert validate_response_envelope({"jsonrpc": "2.0", "id": 3, "result": {}}) == []


def test_error_response_with_null_id_is_valid():
    assert validate_response_envelope({"jsonrpc": "2.0", "id": None, "error": _ERROR}) == []
    assert validate_agent_message({"jsonrpc": "2.0", "id": None, "error": _ERROR}) == []


def test_response_with_both_result_and_error_and_null_id_reports_the_id_too():
    issues = validate_response_envelope({"jsonrpc": "2.0", "id": None, "result": {}, "error": _ERROR})
    assert {i.path for i in issues} == {"/id", ""}


def test_agent_request_with_null_id_is_an_issue_for_standard_and_custom_methods():
    for method in ("session/request_permission", "_tck/custom"):
        msg = {"jsonrpc": "2.0", "id": None, "method": method, "params": {}}
        paths = [i.path for i in validate_agent_message(msg) if i.schema_path == "#/$defs/RequestId"]
        assert paths == ["/id"], method


def test_agent_request_with_string_or_integer_id_has_no_id_issue():
    for req_id in (1, "perm-1"):
        msg = {"jsonrpc": "2.0", "id": req_id, "method": "_tck/custom", "params": {}}
        assert validate_agent_message(msg) == []


def test_notification_has_no_id_to_check():
    assert validate_agent_message({"jsonrpc": "2.0", "method": "_tck/note"}) == []


# --- open-enum discriminator: is_valid_open_enum_value ---


def test_underscore_prefixed_stop_reason_is_a_valid_extension():
    assert protocol.is_valid_open_enum_value("_custom_stop", protocol.STOP_REASONS)


def test_unknown_non_underscore_stop_reason_is_rejected():
    assert not protocol.is_valid_open_enum_value("something_new", protocol.STOP_REASONS)


def test_defined_stop_reason_is_valid():
    assert protocol.is_valid_open_enum_value("end_turn", protocol.STOP_REASONS)


# --- agent_content_blocks: the content an agent authors (never a user message) ---

_SKILL = {"type": "skill", "name": "s"}
_TEXT = {"type": "text", "text": "t"}


def _blocks(method: str, params: dict) -> list:
    return [block for _where, block in protocol.agent_content_blocks(method, params)]


@pytest.mark.parametrize(
    "update",
    [
        {"sessionUpdate": "agent_message_chunk", "content": _SKILL},
        {"sessionUpdate": "agent_thought_chunk", "content": _SKILL},
        {"sessionUpdate": "compaction_summary_chunk", "content": _SKILL},
        {"sessionUpdate": "agent_message", "content": [_TEXT, _SKILL]},
        {"sessionUpdate": "agent_thought", "content": [_SKILL]},
        {"sessionUpdate": "compaction_update", "summary": [_SKILL]},
        {"sessionUpdate": "tool_call_update", "content": [{"type": "content", "content": _SKILL}]},
        {"sessionUpdate": "tool_call_content_chunk", "content": {"type": "content", "content": _SKILL}},
        {"sessionUpdate": "prompt_suggestions_update", "suggestions": [{"prompt": [_SKILL]}]},
    ],
)
def test_agent_content_blocks_reads_every_agent_authored_site(update):
    assert _SKILL in _blocks("session/update", {"sessionId": "s", "update": update})


def test_agent_content_blocks_reads_a_permission_request_tool_call():
    params = {"subject": {"type": "tool_call", "toolCall": {"content": [{"type": "content", "content": _SKILL}]}}}
    assert _blocks("session/request_permission", params) == [_SKILL]


@pytest.mark.parametrize(
    "update",
    [
        {"sessionUpdate": "user_message_chunk", "content": _SKILL},
        {"sessionUpdate": "user_message", "content": [_SKILL]},
        {"sessionUpdate": "session_message_chunk", "content": _SKILL},
        {"sessionUpdate": "available_commands_update", "availableCommands": [{**_SKILL, "description": "d"}]},
        {"sessionUpdate": "tool_call_update", "content": [{"type": "diff"}, {"type": "terminal"}]},
        {"sessionUpdate": "agent_message", "content": None},
    ],
)
def test_agent_content_blocks_ignores_user_messages_and_non_content(update):
    assert _blocks("session/update", {"sessionId": "s", "update": update}) == []


def test_agent_content_blocks_tolerates_malformed_input():
    assert protocol.agent_content_blocks("session/update", None) == []
    assert protocol.agent_content_blocks("session/update", {"update": "x"}) == []
    assert protocol.agent_content_blocks("session/request_permission", {"subject": 1}) == []
    assert protocol.agent_content_blocks("session/update", {"update": {"sessionUpdate": "agent_message", "content": 5}}) == []


# --- find_unknown_root_keys: named branch vs. open "other" fallback carve-out ---


def test_unknown_key_on_a_named_branch_is_flagged():
    named = {"type": "terminal", "methodId": "m1", "bogus": True}
    assert find_unknown_root_keys("AuthMethod", named) == ["bogus"]


def test_extra_fields_on_the_open_fallback_branch_are_not_flagged():
    """`AuthMethod`'s `"other"` branch is the open, custom/future-method fallback: an object
    whose `type` doesn't match any named branch's `const` is presumed to be legitimately using
    it, so its extra fields (which the schema deliberately does not enumerate for that case) are
    not flagged as unknown."""
    other = {"type": "_custom_method", "methodId": "m1", "customField": "abc"}
    assert find_unknown_root_keys("AuthMethod", other) == []


def test_unknown_key_on_a_plain_object_def_is_still_flagged():
    assert find_unknown_root_keys("InitializeResponse", {"protocolVersion": 2, "bogus": True}) == [
        "bogus"
    ]


# --- the open-fallback carve-out must not swallow a missing/null/non-`_`-prefixed discriminator
# -- each of these must fall through to the normal allowed-root-properties comparison instead of
# being waved through as "legitimately open" ---


def test_missing_discriminator_falls_through_to_normal_check():
    assert find_unknown_root_keys("AuthMethod", {"methodId": "m1", "bogus": True}) == ["bogus"]


def test_null_discriminator_falls_through_to_normal_check():
    assert find_unknown_root_keys("AuthMethod", {"type": None, "bogus": True}) == ["bogus"]


def test_non_underscore_unknown_discriminator_falls_through_and_is_flagged():
    """A non-`_`-prefixed unknown discriminator value is illegal, not a legitimate use of the
    open fallback -- it must not dodge the unknown-root-key check the way a `_`-prefixed value
    legitimately does."""
    assert find_unknown_root_keys("AuthMethod", {"type": "something_else", "bogus": True}) == [
        "bogus"
    ]


# --- neither helper may raise on an unhashable agent-supplied value (a list or dict where a
# string was expected) ---


def test_find_unknown_root_keys_never_raises_on_a_list_discriminator_value():
    assert find_unknown_root_keys("AuthMethod", {"type": ["x"], "bogus": True}) == ["bogus"]


def test_find_unknown_root_keys_never_raises_on_a_dict_discriminator_value():
    assert find_unknown_root_keys("AuthMethod", {"type": {"nested": True}, "bogus": True}) == [
        "bogus"
    ]


def test_find_unknown_root_keys_never_raises_on_a_none_obj():
    assert find_unknown_root_keys("AuthMethod", None) == []


def test_is_valid_open_enum_value_never_raises_on_a_list_value():
    assert protocol.is_valid_open_enum_value([], protocol.STOP_REASONS) is False


def test_is_valid_open_enum_value_never_raises_on_a_dict_value():
    assert protocol.is_valid_open_enum_value({}, protocol.STOP_REASONS) is False


def test_is_valid_open_enum_value_never_raises_on_a_none_value():
    assert protocol.is_valid_open_enum_value(None, protocol.STOP_REASONS) is False


# --- ACP-ENUM-201's defined-constant sets, cross-checked against the schema itself ---


def _consts_from_schema(def_name: str, *, discriminator: str | None = None) -> frozenset[str]:
    """Independently derive the set of defined `const` values an `anyOf`-shaped `$def` permits,
    straight from `schema.unstable.json` -- deliberately not calling any of `tck.v2.protocol`'s own code,
    so this is a real cross-check rather than the module re-affirming itself.

    Each `anyOf` branch is either a bare scalar with its own top-level `const` (e.g. `ToolKind`),
    or an object branch whose discriminator field carries the `const` under
    `properties.<discriminator>.const` (e.g. `SessionUpdate.sessionUpdate`,
    `StateUpdate.state`, `ToolCallContent.type`) -- `discriminator` selects which shape to read.
    The catch-all "custom or future ..." branch has no `const` at all and is silently skipped.
    """
    defs = protocol.load_schema()["$defs"]
    consts: set[str] = set()
    for branch in defs[def_name]["anyOf"]:
        const = (
            branch.get("properties", {}).get(discriminator, {}).get("const")
            if discriminator is not None
            else branch.get("const")
        )
        if isinstance(const, str):
            consts.add(const)
    return frozenset(consts)


def test_enum_sets_match_the_schema():
    """`tck.v2.protocol`'s hand-copied `TOOL_KIND`/`TOOL_CALL_STATUS`/`PLAN_ENTRY_PRIORITY`/
    `PLAN_ENTRY_STATUS`/`SESSION_UPDATE_KIND`/`STATE_UPDATE_STATE`/`TOOL_CALL_CONTENT_TYPE`/
    `PERMISSION_OPTION_KIND`/`STOP_REASONS`/`PLAN_CONTENT_TYPE`/`DIFF_OPERATION`/
    `DIFF_FILE_TYPE`/`DIFF_PATCH_FORMAT`/`AVAILABLE_COMMAND_TYPE`/`AVAILABLE_COMMAND_INPUT_TYPE`/`BACKGROUND_WORK_TYPE`/`CURSOR_ANCHOR_TYPE`/`CURSOR_ANCHOR_POSITION`/`PERMISSION_SUBJECT_TYPE`/`CONTENT_BLOCK_TYPE`/`ROLE`/`ICON_THEME` sets must exactly match the defined `const` branches `schema.unstable.json`
    itself declares for `ToolKind`/`ToolCallStatus`/`PlanEntryPriority`/`PlanEntryStatus`/
    `SessionUpdate.sessionUpdate`/`StateUpdate.state`/`ToolCallContent.type`/
    `PermissionOptionKind`/`IdleStateUpdate.stopReason` -- so a schema refresh that adds, removes, or renames a branch fails this test instead of
    silently drifting out of sync with `test_enums.py`'s ACP-ENUM-201 check."""
    assert protocol.TOOL_KIND == _consts_from_schema("ToolKind")
    assert protocol.TOOL_CALL_STATUS == _consts_from_schema("ToolCallStatus")
    assert protocol.PLAN_ENTRY_PRIORITY == _consts_from_schema("PlanEntryPriority")
    assert protocol.PLAN_ENTRY_STATUS == _consts_from_schema("PlanEntryStatus")
    assert protocol.SESSION_UPDATE_KIND == _consts_from_schema(
        "SessionUpdate", discriminator="sessionUpdate"
    )
    assert protocol.STATE_UPDATE_STATE == _consts_from_schema("StateUpdate", discriminator="state")
    assert protocol.TOOL_CALL_CONTENT_TYPE == _consts_from_schema(
        "ToolCallContent", discriminator="type"
    )
    assert protocol.PERMISSION_OPTION_KIND == _consts_from_schema("PermissionOptionKind")
    assert protocol.STOP_REASONS == _consts_from_schema("IdleStateUpdate", discriminator="stopReason")
    assert protocol.PLAN_CONTENT_TYPE == _consts_from_schema("PlanUpdateContent", discriminator="type")
    assert protocol.DIFF_OPERATION == _consts_from_schema("DiffChange", discriminator="operation")
    assert protocol.DIFF_FILE_TYPE == _consts_from_schema("DiffFileType")
    assert protocol.DIFF_PATCH_FORMAT == _consts_from_schema("DiffPatchFormat")
    assert protocol.AVAILABLE_COMMAND_TYPE == _consts_from_schema(
        "AvailableCommand", discriminator="type"
    )
    assert protocol.AVAILABLE_COMMAND_INPUT_TYPE == _consts_from_schema(
        "AvailableCommandInput", discriminator="type"
    )
    assert protocol.CONTENT_BLOCK_TYPE == _consts_from_schema("ContentBlock", discriminator="type")
    assert protocol.ROLE == _consts_from_schema("Role")
    assert protocol.ICON_THEME == _consts_from_schema("IconTheme")
    assert protocol.BACKGROUND_WORK_TYPE == _consts_from_schema("BackgroundWork", discriminator="type")
    assert protocol.CURSOR_ANCHOR_TYPE == _consts_from_schema("CursorAnchor", discriminator="type")
    assert protocol.CURSOR_ANCHOR_POSITION == _consts_from_schema("CursorAnchorPosition")
    assert protocol.PERMISSION_SUBJECT_TYPE == _consts_from_schema(
        "RequestPermissionSubject", discriminator="type"
    )


@pytest.mark.parametrize("value", ["48x48", "1x1", "512x256", "any"])
def test_valid_icon_size(value):
    assert protocol.is_valid_icon_size(value)


@pytest.mark.parametrize("value", ["large", "ANY", "48X48", "48x", "x48", "48x48\n", "48 x 48", "", None, 48])
def test_invalid_icon_size(value):
    assert not protocol.is_valid_icon_size(value)


@pytest.mark.parametrize(
    "value",
    [
        "2025-01-12T15:00:58Z",
        "2025-01-12T15:00:58.123+02:00",
        "2025-01-12T15:00:58,5Z",
        "2025-01-12T15:00:58-0500",
        "2025-01-12T15:00:58+02",
        "2025-01-12T15:00",
        "2025-01-12T15:00Z",
        "2025-01-12T15",
        "2025-01-12T15Z",
        "2025-01-12T15.5Z",
        "2025-01-12T15:30.5Z",
        "2025-01-12T24:00:00Z",
        "2016-12-31T23:59:60Z",
        "2025",
        "2025-01",
        "2025-01-12",
        "2024-02-29",
        "20250112",
        "20250112T150058Z",
        "20250112T1500Z",
        "20250112T15Z",
        "20250112T150058.5+0200",
        "2025-012",
        "2024-366",
        "2025-W02",
        "2025-W02-7",
        "2020-W53-1",
        "2025W027",
        "2025W02",
        "2025-012T15:00Z",
        "2025-W02-7T15:00:58Z",
        "2025-01-12T15:00:58+14:00",
    ],
)
def test_valid_iso8601_date_or_datetime(value):
    assert protocol.is_iso8601_date_or_datetime(value)


@pytest.mark.parametrize(
    "value",
    [
        "yesterday",
        "",
        "2025-13-01",
        "2025-00",
        "2025-02-30",
        "2025-02-29",
        "2025-366",
        "2025-000",
        "2025-W54",
        "2025-W00",
        "2025-W02-8",
        "2021-W53-1",
        "2025-01-12T25:00:58Z",
        "2025-01-12T24:00:01Z",
        "2025-01-12T15:60:00Z",
        "2025-01-12T15:00:61Z",
        "2025-01-12T15:00:58+24:00",
        "2025-01-12 15:00:58",
        "2025-01-12T",
        "2025-01-12T15:00:58Zjunk",
        "2025-01T15:00Z",
        "2025T15:00Z",
        "2025-W02T15:00Z",
        "2025-01-12T1500",
        "20250112T15:00:58Z",
        "2025-0112",
        "202501",
        "25-01-12",
        "12:00",
        "2025-01-12\n",
        None,
        1736694058,
    ],
)
def test_invalid_iso8601_date_or_datetime(value):
    assert not protocol.is_iso8601_date_or_datetime(value)


def test_error_codes_are_the_ones_error_mdx_lists():
    """`ERROR_CODES` is derived from the schema's `ErrorCode` members; pin it to the codes
    `error.mdx:26-36,75-76` lists so a schema refresh that adds or drops one is noticed."""
    assert protocol.ERROR_CODES == {
        -32700, -32600, -32601, -32602, -32603, -32800, -32000, -32002, -32022, -32003, -32004
    }


def test_wrong_kind_known_method_is_a_schema_violation_not_unknown():
    note = {"jsonrpc": "2.0", "id": 1, "method": "session/update", "params": {}}
    issues = validate_agent_message(note)
    assert any("notification but was sent with an id" in i.message for i in issues)
    assert not any("not a known" in i.message for i in issues)

    req = {"jsonrpc": "2.0", "method": "session/request_permission", "params": {}}
    issues = validate_agent_message(req)
    assert any("request but was sent without an id" in i.message for i in issues)
    assert not any("not a known" in i.message for i in issues)


# --- find_non_object_markers (ACP-INIT-204) ---


def test_non_object_markers_flags_boolean_object_markers_at_any_depth():
    from tck.v2.validation import find_non_object_markers

    assert find_non_object_markers("AgentCapabilities", {"session": True, "auth": {}}) == ["session"]
    assert find_non_object_markers("AgentCapabilities", {"session": {"prompt": True}}) == [
        "session.prompt"
    ]


def test_non_object_markers_accepts_draft_fields_and_ignores_unknown_ones():
    from tck.v2.validation import find_non_object_markers

    caps = {"session": {}, "auth": None, "providers": {}, "positionEncoding": "utf-16"}
    assert find_non_object_markers("AgentCapabilities", caps) == []
    assert find_non_object_markers("AgentCapabilities", {"providers": False}) == ["providers"]
    # `nes`/`positionEncoding` left the draft schema; unknown fields are never judged.
    assert find_non_object_markers("AgentCapabilities", {"nes": False}) == []


# --- x-deserialize-* markers are not honored ---

_TERMINAL = {"methodId": "t", "name": "Terminal", "type": "terminal"}


def validate_against_def(def_name: str, value: object) -> list:
    return validation._issues_from_errors(validation._def_validator(def_name).iter_errors(value))


def test_null_rejected_at_default_on_null_nodes() -> None:
    """`AuthMethodTerminal`'s `args`/`env` carry `x-deserialize-default-on-null`, an SDK receiver
    leniency: `null` there is still a type violation."""
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "args": None})
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "env": None})


def test_null_rejected_at_hinted_node_nested_in_a_union() -> None:
    """The `AuthMethod` union wraps the terminal branch; the hint is ignored inside it too."""
    assert validate_against_def("AuthMethod", {**_TERMINAL, "args": None, "env": None})


def test_omitted_and_well_typed_values_pass_at_default_on_null_nodes() -> None:
    assert validate_against_def("AuthMethodTerminal", _TERMINAL) == []
    method = {**_TERMINAL, "args": ["--login"], "env": [{"name": "A", "value": "B"}]}
    assert validate_against_def("AuthMethodTerminal", method) == []


def test_null_rejected_at_node_without_the_hint() -> None:
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "name": None})
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "methodId": None})


def test_wrong_non_null_type_rejected_at_hinted_node() -> None:
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "args": "--flag"})
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "env": {"A": "B"}})
    assert validate_against_def("AuthMethodTerminal", {**_TERMINAL, "args": [None]})


def test_skip_invalid_items_hint_is_not_honored() -> None:
    """`InitializeResponse.authMethods` carries `x-deserialize-skip-invalid-items`; an invalid
    item stays a violation."""
    result = {"protocolVersion": 2, "authMethods": [{**_TERMINAL, "args": "--flag"}]}
    assert validate_against_def("InitializeResponse", result)
