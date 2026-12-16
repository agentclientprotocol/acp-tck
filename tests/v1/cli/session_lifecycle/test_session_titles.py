"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_session_titles.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

import pytest

from .._runner import _output_fail_ids, _run_cli, _table_statuses

_TITLE_IDS = {f"ACP-TITLE-{n:03}" for n in range(1, 8)}
_ADVISORY_TITLE_IDS = {"ACP-TITLE-001", "ACP-TITLE-002", "ACP-TITLE-006", "ACP-TITLE-007"}


def _run(fixture: str):
    """The title rows only (`-k title`), against `fixture`. `-k` scoping makes the verdict NOT
    CONFORMANT (every unselected MANDATORY row is NOT_TESTED), so only the statuses are judged."""
    return _run_cli(fixture, k="title", timeout="3")


@pytest.mark.parametrize(
    ("fixture", "failing", "skipped"),
    [
        ("set_title_unknown_session_succeeds.py", {"ACP-TITLE-001"}, {"ACP-TITLE-006", "ACP-TITLE-007"}),
        ("set_title_accepts_empty.py", {"ACP-TITLE-002"}, {"ACP-TITLE-006", "ACP-TITLE-007"}),
        ("set_title_closed_session_not_found.py", {"ACP-TITLE-003"}, {"ACP-TITLE-006", "ACP-TITLE-007"}),
        (
            "set_title_empty_result.py",
            {"ACP-TITLE-004"},
            {"ACP-TITLE-005", "ACP-TITLE-006", "ACP-TITLE-007"},
        ),
        ("set_title_list_keeps_old_title.py", {"ACP-TITLE-005"}, {"ACP-TITLE-006", "ACP-TITLE-007"}),
        (
            "set_title_second_rename_empty_result.py",
            set(),
            {"ACP-TITLE-005", "ACP-TITLE-006", "ACP-TITLE-007"},
        ),
        ("set_title_generated_title_replaces.py", {"ACP-TITLE-006"}, set()),
        ("set_title_mid_turn_cancels_turn.py", {"ACP-TITLE-007"}, set()),
        ("set_title_cancels_turn_asking_permission.py", {"ACP-TITLE-007"}, set()),
    ],
)
def test_defect_fixture_fails_only_its_title_row(fixture, failing, skipped):
    """Each defect fixture FAILs exactly its row; the other title rows PASS, except those that
    need a turn the fixture does not hold (`ACP-TITLE-006`/`007`, which SKIP) or a stored title
    the fixture never reports (`ACP-TITLE-005` for `set_title_empty_result.py` and, for its second
    rename, `set_title_second_rename_empty_result.py`, which FAILs nothing). The held turn
    ends once the rename arrives, so a fixture that holds one passes the other of the two rows."""
    result = _run(fixture)
    assert _output_fail_ids(result.stdout) == failing, result.stdout
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        expected = "FAIL" if req_id in failing else "SKIPPED" if req_id in skipped else "PASS"
        assert statuses.get(req_id) == expected, f"{req_id}: expected {expected}:\n{result.stdout}"


def test_advisory_title_defects_keep_the_verdict_conformant():
    """The ADVISORY rows never affect the verdict: a full run against a fixture that trips only
    `ACP-TITLE-001` is CONFORMANT."""
    result = _run_cli("set_title_unknown_session_succeeds.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert _output_fail_ids(result.stdout) == {"ACP-TITLE-001"}, result.stdout


def test_capability_title_defect_makes_the_verdict_non_conformant():
    """A CAPABILITY row's FAIL does."""
    result = _run_cli("set_title_closed_session_not_found.py")
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _output_fail_ids(result.stdout) == {"ACP-TITLE-003"}, result.stdout


def test_conforming_full_agent_skips_the_mid_turn_title_rows():
    """`conforming_full.py` advertises `title`, `list` and `close`: ACP-TITLE-001..005 PASS. It answers
    every prompt before the rename can be sent, so ACP-TITLE-006/007 SKIP (the turn ended first)."""
    result = _run("conforming_full.py")
    statuses = _table_statuses(result.stdout)
    for req_id in {f"ACP-TITLE-{n:03}" for n in range(1, 6)}:
        assert statuses.get(req_id) == "PASS", f"{req_id}:\n{result.stdout}"
    for req_id in ("ACP-TITLE-006", "ACP-TITLE-007"):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"


def test_permission_asked_mid_turn_is_granted_so_title_007_passes():
    """`set_title_asks_permission.py` asks for permission in the turn the rename lands in and ends it
    `cancelled` only if the request was answered `cancelled`. The rename cancels nothing, so the mock
    client grants the request and every title row PASSes. `set_title_cancels_turn_asking_permission.py`
    (above) shows the row still FAILs an agent that cancels its work on the rename."""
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
    result = _run_cli("set_title_requires_auth.py", k="title", timeout="3", report_json=str(report_path))
    statuses = _table_statuses(result.stdout)
    for req_id in _TITLE_IDS:
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"

    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id in _TITLE_IDS:
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == (req_id not in _ADVISORY_TITLE_IDS), f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
