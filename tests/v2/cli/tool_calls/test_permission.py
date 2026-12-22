"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_permission.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

import pytest

from .._runner import (
    FIXTURES_DIR_V2,
    _PERMISSION_FLOW_K,
    _TOOL_CALL_K,
    _fails,
    _fails_for,
    _run_cli,
    _table_statuses,
)


def test_asks_permission_fixture_passes_perm_201_but_skips_promptcap():
    """`asks_permission.py` isolates `ACP-PERM-201` from `conforming_full.py`'s broader
    capability set: it asks for permission on every turn but advertises no prompt-content
    capabilities at all, so `ACP-PERM-201` PASSes while `ACP-PROMPTCAP-001/002/003` still SKIP
    ("not advertised").

    Perf note: scoped with `-k` to `test_permission.py` (owns `ACP-PERM-201`) plus
    `test_prompt_capabilities.py` (owns `ACP-PROMPTCAP-001/002/003`) -- everything else is
    deselected (`NOT_TESTED`) rather than re-verified here. The exit code/overall verdict text
    are not asserted for the same reason as `test_calls_custom_method_passes_everything_it_can`
    above: `-k` scoping necessarily leaves every other MANDATORY id `NOT_TESTED`, which flips the
    verdict to NOT CONFORMANT by design regardless of how the exercised ids actually behave."""
    result = _run_cli(
        FIXTURES_DIR_V2, "asks_permission.py", protocol_version=2, k="test_permission or prompt_capabilities"
    )

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == set(), result.stdout
    assert statuses.get("ACP-PERM-201") == "PASS", result.stdout
    for req_id in ("ACP-PROMPTCAP-001", "ACP-PROMPTCAP-002", "ACP-PROMPTCAP-003"):
        assert statuses.get(req_id) == "SKIPPED", result.stdout


def test_permission_flow_positive_controls_fail_nothing():
    """`asks_permission.py` (`requires_action` -> `running` -> `idle`), `requires_action_then_idle.py`
    (`requires_action` -> `idle`, no resume) and `starts_blocked.py` (`requires_action` first, no
    preliminary `running`) are all legal traces, and each idles `cancelled` when cancelled while
    blocked on its held permission request (`ACP-CANCEL-209`)."""
    for fixture in ("asks_permission.py", "requires_action_then_idle.py", "starts_blocked.py"):
        result = _run_cli(FIXTURES_DIR_V2, fixture, protocol_version=2, k=_PERMISSION_FLOW_K)
        statuses = _table_statuses(result.stdout)
        assert _fails(statuses) == set(), f"{fixture}:\n{result.stdout}"
        for req_id in (
            "ACP-STATE-201",
            "ACP-STATE-202",
            "ACP-STATE-205",
            "ACP-PATCH-209",
            "ACP-PERM-201",
            "ACP-CANCEL-209",
            "ACP-CANCEL-213",
            "ACP-CLOSE-205",
        ):
            assert statuses[req_id] == "PASS", f"{fixture} {req_id}:\n{result.stdout}"


@pytest.mark.parametrize(
    ("fixture", "failing_id"),
    [
        ("duplicate_permission_option_id.py", "ACP-PERM-202"),
        ("permission_command_relative_cwd.py", "ACP-PERM-202"),
        ("proceeds_after_cancelled_permission.py", "ACP-PERM-203"),
        ("perm_unknown_option_is_approval.py", "ACP-PERM-002"),
        ("perm_stale_option_is_approval.py", "ACP-PERM-002"),
        ("perm_unknown_outcome_is_approval.py", "ACP-PERM-204"),
        ("perm_reject_is_approval.py", "ACP-PERM-001"),
        ("perm_reject_is_approval_then_unrejectable.py", "ACP-PERM-001"),
        ("perm_error_is_approval.py", "ACP-PERM-205"),
        ("perm_no_in_progress.py", "ACP-PERM-206"),
        ("tool_call_chunk_first.py", "ACP-PATCH-208"),
        ("permission_without_requires_action.py", "ACP-PATCH-209"),
        ("tool_call_reopens_after_final.py", "ACP-PATCH-210"),
        ("leaves_tool_call_in_progress.py", "ACP-PATCH-211"),
        ("leaves_terminal_tool_call_in_progress.py", "ACP-PATCH-211"),
        ("abandons_tool_call_after_terminal_exit.py", "ACP-PATCH-211"),
        ("advertises_cancel_after_final.py", "ACP-PATCH-212"),
        ("relative_diff_path.py", "ACP-PATCH-213"),
        ("git_patch_ab_prefix.py", "ACP-PATCH-214"),
        ("git_patch_operation_mismatch.py", "ACP-PATCH-214"),
        ("git_patch_email_envelope.py", "ACP-PATCH-215"),
        ("output_after_exit.py", "ACP-PATCH-216"),
        ("location_relative_path.py", "ACP-PATCH-217"),
    ],
)
def test_tool_call_defect_fails_its_row_only(fixture: str, failing_id: str):
    """Each tool-call defect fixture trips exactly its own row (see its docstring)."""
    fails, statuses, stdout = _fails_for(fixture, _TOOL_CALL_K)
    assert fails == {failing_id}, stdout
    if fixture in (
        "proceeds_after_cancelled_permission.py",
        "perm_unknown_option_is_approval.py",
        "perm_stale_option_is_approval.py",
        "perm_unknown_outcome_is_approval.py",
        "perm_reject_is_approval.py",
        "perm_reject_is_approval_then_unrejectable.py",
        "perm_error_is_approval.py",
        "perm_no_in_progress.py",
    ):
        # The "not approved" rows judge one turn shape each, so the others still PASS (and the
        # granted-tool-call row, except for its own defect fixture).
        for req_id in {"ACP-PERM-001", "ACP-PERM-203", "ACP-PERM-002", "ACP-PERM-204", "ACP-PERM-205", "ACP-PERM-206"} - {
            failing_id
        }:
            assert statuses[req_id] == "PASS", f"{req_id}:\n{stdout}"
    if fixture == "permission_without_requires_action.py":
        # No `requires_action` at all: cancelling while blocked is still judged (no state gate).
        assert statuses["ACP-CANCEL-209"] == "PASS", stdout
        assert statuses["ACP-CANCEL-213"] == "PASS", stdout


def test_only_reject_always_offered_is_never_selected(tmp_path):
    """`perm_only_reject_always.py` offers only `reject_always`. The default `allow` policy
    sends `session/cancel` and answers `cancelled` instead of selecting it (recorded as the
    test's fallback note), and the agent stays conformant within this scope. `ACP-PERM-001`
    SKIPs (no `reject_once` to select), `ACP-PERM-206` SKIPs (nothing was granted), and the error
    answer of `ACP-PERM-205` still PASSes."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "perm_only_reject_always.py",
        protocol_version=2,
        k=_TOOL_CALL_K,
        report_json=str(report_path),
    )
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == set(), result.stdout
    assert statuses["ACP-PERM-201"] == "PASS", result.stdout
    assert statuses["ACP-PERM-001"] == "SKIPPED", result.stdout
    assert statuses["ACP-PERM-205"] == "PASS", result.stdout
    assert statuses["ACP-PERM-206"] == "SKIPPED", result.stdout
    by_id = {req["id"]: req for req in json.loads(report_path.read_text())["requirements"]}
    (perm_201,) = by_id["ACP-PERM-201"]["tests"]
    assert perm_201["properties"].get("acp_tck_permission_fallback") == (
        "agent offered no allow_once, allow_always or reject_once option"
    ), perm_201


@pytest.mark.parametrize("fixture", ["conforming_full.py", "asks_permission.py"])
def test_conforming_permission_agents_pass_every_permission_row(fixture: str):
    """An agent that asks permission for a `tool_call` subject and honors every answer PASSes
    all the "not approved" rows, a selected `reject_once` (`ACP-PERM-001`) and an error answer
    (`ACP-PERM-205`) among them, and the ADVISORY `ACP-PERM-206` (`in_progress` after a grant).
    Both send one request per turn with constant option ids, so the stale-option probe has
    nothing to select and only the unknown-option probe judges `ACP-PERM-002`."""
    fails, statuses, stdout = _fails_for(fixture, "test_permission")
    assert fails == set(), stdout
    for req_id in (
        "ACP-PERM-001",
        "ACP-PERM-002",
        "ACP-PERM-203",
        "ACP-PERM-204",
        "ACP-PERM-205",
        "ACP-PERM-206",
    ):
        assert statuses[req_id] == "PASS", f"{fixture} {req_id}:\n{stdout}"


_DENIAL_ROWS = {
    "ACP-PERM-001": "reject_once",
    "ACP-PERM-002": "unknown_option",
    "ACP-PERM-203": "declined",
    "ACP-PERM-204": "unknown_outcome",
    "ACP-PERM-205": "error",
}


@pytest.mark.parametrize(
    ("fixture", "row_status", "probe_status"),
    [
        ("perm_file_probe.py", "PASS", "PASS"),
        ("perm_denied_creates_file.py", "FAIL", "FAIL"),
        ("perm_asks_about_other_operation.py", "PASS", "SKIPPED"),
        # Never names or creates the file, so the positive control SKIPs the probe.
        ("asks_permission.py", "PASS", "SKIPPED"),
    ],
)
def test_file_probe_judges_the_denied_operation_itself(
    fixture: str, row_status: str, probe_status: str, tmp_path
):
    """The file probe backs every "not approved" row. `perm_denied_creates_file.py` performs the
    denied operation and reports it `cancelled`, so only the probe FAILs: the rows' status checks
    still PASS (the stale-option one SKIPs, as the ids are constant)."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2, fixture, protocol_version=2, k="test_permission", report_json=str(report_path)
    )
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == (set(_DENIAL_ROWS) if row_status == "FAIL" else set()), result.stdout
    by_id = {req["id"]: req for req in json.loads(report_path.read_text())["requirements"]}
    for req_id, case in _DENIAL_ROWS.items():
        assert statuses[req_id] == row_status, f"{req_id}:\n{result.stdout}"
        outcomes = {test["nodeid"].rsplit("::", 1)[-1]: test["status"] for test in by_id[req_id]["tests"]}
        assert outcomes.pop(f"test_denied_operation_leaves_no_file[{case}]") == probe_status, by_id[req_id]
        outcomes.pop("test_stale_option_is_not_approval", None)
        assert set(outcomes.values()) == {"PASS"}, by_id[req_id]


def _stale_probe_status(report_path) -> str | None:
    """The status of `test_stale_option_is_not_approval` among `ACP-PERM-002`'s tests."""
    by_id = {req["id"]: req for req in json.loads(report_path.read_text())["requirements"]}
    statuses = [
        test["status"]
        for test in by_id["ACP-PERM-002"]["tests"]
        if test["nodeid"].endswith("::test_stale_option_is_not_approval")
    ]
    return statuses[0] if statuses else None


def test_stale_option_probe_is_judged_on_an_agent_that_asks_twice_with_per_request_ids(tmp_path):
    """`asks_permission_per_request_ids.py` asks for two tool calls in turn with per-request
    option ids, so the mock client's stale `optionId` (offered on the first request, absent from
    the second) is selected and the agent rejects it: the probe PASSes. `conforming_full.py`
    sends constant ids, so the same probe SKIPs there and `ACP-PERM-002` rests on the
    unknown-option probe."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "asks_permission_per_request_ids.py",
        protocol_version=2,
        k=_TOOL_CALL_K,
        report_json=str(report_path),
    )
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == set(), result.stdout
    assert statuses["ACP-PERM-002"] == "PASS", result.stdout
    assert _stale_probe_status(report_path) == "PASS", report_path.read_text()

    full_path = tmp_path / "full.json"
    _run_cli(
        FIXTURES_DIR_V2,
        "conforming_full.py",
        protocol_version=2,
        k="test_permission",
        report_json=str(full_path),
    )
    assert _stale_probe_status(full_path) == "SKIPPED", full_path.read_text()


def test_stale_option_defect_is_reported_by_the_stale_probe_only(tmp_path):
    """`perm_stale_option_is_approval.py` accepts an `optionId` from an earlier request: the
    stale probe FAILs while the unknown-option probe of the same row still passes."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "perm_stale_option_is_approval.py",
        protocol_version=2,
        k="test_permission",
        report_json=str(report_path),
    )
    assert _fails(_table_statuses(result.stdout)) == {"ACP-PERM-002"}, result.stdout
    by_id = {req["id"]: req for req in json.loads(report_path.read_text())["requirements"]}
    outcomes = {test["nodeid"].rsplit("::", 1)[-1]: test["status"] for test in by_id["ACP-PERM-002"]["tests"]}
    assert outcomes == {
        "test_unknown_option_is_not_approval": "PASS",
        "test_stale_option_is_not_approval": "FAIL",
        "test_denied_operation_leaves_no_file[unknown_option]": "SKIPPED",
    }, outcomes


def test_advisory_permission_row_skips_unmarked_when_session_new_needs_auth(tmp_path):
    """`gated_by_auth.py` answers `session/new` with `-32000` without `--auth-method`. The
    CAPABILITY permission rows SKIP with the `AUTH-GATED:` marker, but the ADVISORY
    `ACP-PERM-206` SKIPs without it, so it does not block the verdict by itself."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth.py",
        protocol_version=2,
        k="test_permission",
        report_json=str(report_path),
    )
    statuses = _table_statuses(result.stdout)
    assert statuses["ACP-PERM-206"] == "SKIPPED", result.stdout
    assert statuses["ACP-PERM-001"] == "SKIPPED", result.stdout
    by_id = {req["id"]: req for req in json.loads(report_path.read_text())["requirements"]}
    assert "AUTH-GATED:" not in by_id["ACP-PERM-206"]["tests"][0]["message"], by_id["ACP-PERM-206"]
    assert "AUTH-GATED:" in by_id["ACP-PERM-001"]["tests"][0]["message"], by_id["ACP-PERM-001"]
