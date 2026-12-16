"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_session_titles.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

import pytest

from .._runner import FIXTURES_DIR_V2, _fails, _run_cli, _table_statuses

_TITLE_IDS = {f"ACP-TITLE-{n:03}" for n in (1, 2, 3, 4, 5, 6, 7, 201)}
_ADVISORY_TITLE_IDS = {"ACP-TITLE-002", "ACP-TITLE-006", "ACP-TITLE-007", "ACP-TITLE-201"}
_K = "session_titles"


def _run(fixture: str, k: str = _K):
    """Only the title rows, against `fixture`. `-k` scoping makes the verdict NOT CONFORMANT (every
    unselected MANDATORY row is NOT_TESTED), so only the statuses are judged."""
    return _run_cli(FIXTURES_DIR_V2, fixture, protocol_version=2, k=k, timeout="3")


@pytest.mark.parametrize(
    ("fixture", "failing", "skipped"),
    [
        ("set_title_unknown_no_data.py", {"ACP-TITLE-001"}, {"ACP-TITLE-007"}),
        ("set_title_accepts_empty.py", {"ACP-TITLE-002"}, {"ACP-TITLE-007"}),
        ("set_title_closed_session_unknown.py", {"ACP-TITLE-003"}, {"ACP-TITLE-007"}),
        (
            "set_title_returns_empty.py",
            {"ACP-TITLE-004"},
            {"ACP-TITLE-005", "ACP-TITLE-006", "ACP-TITLE-007", "ACP-TITLE-201"},
        ),
        ("set_title_not_listed.py", {"ACP-TITLE-005"}, {"ACP-TITLE-007"}),
        ("set_title_retry_differs.py", {"ACP-TITLE-201"}, {"ACP-TITLE-007"}),
        ("set_title_replaced_by_generated.py", {"ACP-TITLE-006"}, set()),
        ("set_title_cancels_work.py", {"ACP-TITLE-007"}, set()),
        ("set_title_cancels_work_asking_permission.py", {"ACP-TITLE-007"}, set()),
    ],
)
def test_defect_fixture_fails_only_its_title_row(fixture, failing, skipped):
    """Each defect fixture FAILs exactly its row; the other title rows PASS, except `ACP-TITLE-007`,
    which SKIPs unless the fixture holds the turn the rename lands in (`_titles.py`), and the rows
    that need a stored title the fixture never reports (`set_title_returns_empty.py`)."""
    result = _run(fixture)
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == failing, result.stdout
    for req_id in _TITLE_IDS:
        expected = "FAIL" if req_id in failing else "SKIPPED" if req_id in skipped else "PASS"
        assert statuses.get(req_id) == expected, f"{req_id}: expected {expected}:\n{result.stdout}"


@pytest.mark.parametrize(
    ("fixture", "failing"),
    [
        ("set_title_no_info_update.py", {"ACP-LIST-208"}),
        ("set_title_info_update_after_response.py", {"ACP-LIST-209"}),
    ],
)
def test_list_defects_trip_no_title_row(fixture, failing):
    """The fixtures for the `session_info_update` rows still send and store titles correctly, so only
    their own `ACP-LIST-*` row FAILs when the title rows run alongside."""
    result = _run(fixture, k=f"{_K} or session_capabilities")
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == failing, result.stdout
    assert {req_id for req_id in _TITLE_IDS if statuses.get(req_id) == "FAIL"} == set(), result.stdout


def test_advisory_title_defects_keep_the_verdict_conformant():
    """The ADVISORY rows never affect the verdict: a full run against a fixture that trips only
    `ACP-TITLE-201` is CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "set_title_retry_differs.py", protocol_version=2)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert _fails(_table_statuses(result.stdout)) == {"ACP-TITLE-201"}, result.stdout


def test_capability_title_defect_makes_the_verdict_non_conformant():
    """A CAPABILITY row's FAIL does."""
    result = _run_cli(FIXTURES_DIR_V2, "set_title_closed_session_unknown.py", protocol_version=2)
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _fails(_table_statuses(result.stdout)) == {"ACP-TITLE-003"}, result.stdout


def test_conforming_full_agent_passes_every_title_row():
    """`conforming_full.py` advertises `title` and asks for permission in every turn. The rename
    cancels nothing, so the mock client grants the request and the turn ends `end_turn`: every title
    row, ACP-TITLE-007 included, PASSes."""
    result = _run("conforming_full.py")
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        assert statuses.get(req_id) == "PASS", f"{req_id}:\n{result.stdout}"


def test_permission_asked_mid_turn_is_granted_so_title_007_passes():
    """`set_title_asks_permission.py` holds the turn the rename lands in and asks for permission in it;
    it ends the turn `cancelled` only if the request was answered `cancelled`. Every title row PASSes.
    `set_title_cancels_work_asking_permission.py` (above) shows the row still FAILs an agent that
    cancels its work on the rename."""
    result = _run("set_title_asks_permission.py")
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        assert statuses.get(req_id) == "PASS", f"{req_id}:\n{result.stdout}"


def test_conforming_agent_skips_every_title_row():
    """`conforming.py` advertises no `title`: every title row SKIPs, never FAILs."""
    result = _run("conforming.py")
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"


def test_set_title_requiring_auth_skips_advisory_rows_without_the_auth_marker(tmp_path):
    """`set_title_requires_auth.py` answers `session/set_title` with `-32000`. Every title row SKIPs.
    The CAPABILITY rows carry `AUTH-GATED:` (the run is blocked by authentication); the ADVISORY rows
    do not, since an ADVISORY row must not block the verdict."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "set_title_requires_auth.py",
        protocol_version=2,
        k=_K,
        timeout="3",
        report_json=str(report_path),
    )
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"

    by_id = {r["id"]: r for r in json.loads(report_path.read_text())["requirements"]}
    for req_id in _TITLE_IDS:
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == (req_id not in _ADVISORY_TITLE_IDS), f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
