"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_quota.py`: each runs fixture
agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import FIXTURES_DIR_V2, _run_cli, _table_statuses

_QUOTA_IDS = {"ACP-QUOTA-001", "ACP-QUOTA-003"}


def _quota_statuses(fixture: str):
    """The quota rows only (`-k test_quota`). `-k` scoping makes the verdict NOT CONFORMANT (every
    unselected MANDATORY row is NOT_TESTED), so only the statuses are judged."""
    result = _run_cli(FIXTURES_DIR_V2, fixture, protocol_version=2, k="test_quota", timeout="3")
    statuses = _table_statuses(result.stdout)
    return result, {req_id: statuses[req_id] for req_id in _QUOTA_IDS}


def _fails(statuses: dict[str, str]) -> set[str]:
    return {req_id for req_id, status in statuses.items() if status == "FAIL"}


def test_quota_advertised_unimplemented_fails_quota_001_only():
    """`quota_advertised_unimplemented.py` advertises `quota` but answers `quota/status` with `-32601`.
    It sends no update, so ACP-QUOTA-003 SKIPs."""
    result, statuses = _quota_statuses("quota_advertised_unimplemented.py")
    assert statuses == {"ACP-QUOTA-001": "FAIL", "ACP-QUOTA-003": "SKIPPED"}, result.stdout


def test_quota_advertised_unimplemented_makes_the_verdict_non_conformant():
    """ACP-QUOTA-001 is CAPABILITY: its FAIL does."""
    result = _run_cli(FIXTURES_DIR_V2, "quota_advertised_unimplemented.py", protocol_version=2)
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _fails(_table_statuses(result.stdout)) == {"ACP-QUOTA-001"}, result.stdout


def test_duplicate_snapshot_warns_quota_003_advisory_only():
    """`quota_duplicate_snapshot.py` sends two equal consecutive `quota/status_update`s per prompt:
    ACP-QUOTA-003 is ADVISORY, so the verdict stays CONFORMANT, and ACP-QUOTA-001 PASSes."""
    result = _run_cli(FIXTURES_DIR_V2, "quota_duplicate_snapshot.py", protocol_version=2)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    statuses = _table_statuses(result.stdout)
    assert _fails(statuses) == {"ACP-QUOTA-003"}, result.stdout
    assert statuses["ACP-QUOTA-001"] == "PASS", result.stdout


def test_distinct_updates_pass_both_quota_rows():
    """`quota_updates_distinct.py` sends two changed snapshots per turn: ACP-QUOTA-003 compares the
    second with the first and PASSes."""
    _result, statuses = _quota_statuses("quota_updates_distinct.py")
    assert statuses == {"ACP-QUOTA-001": "PASS", "ACP-QUOTA-003": "PASS"}


def test_agent_with_quota_but_no_updates_passes_001_and_skips_003():
    """`conforming_full.py` advertises `quota` and answers `quota/status`, but sends no update to compare."""
    _result, statuses = _quota_statuses("conforming_full.py")
    assert statuses == {"ACP-QUOTA-001": "PASS", "ACP-QUOTA-003": "SKIPPED"}


def test_agent_without_quota_skips_both_quota_rows():
    """`conforming.py` advertises no `quota`: both rows SKIP, never FAIL."""
    _result, statuses = _quota_statuses("conforming.py")
    assert statuses == {"ACP-QUOTA-001": "SKIPPED", "ACP-QUOTA-003": "SKIPPED"}
