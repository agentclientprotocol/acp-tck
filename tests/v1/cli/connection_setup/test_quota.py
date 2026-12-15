"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_quota.py`: each runs fixture
agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import _fail_ids, _run_cli, _table_statuses

_QUOTA_IDS = {"ACP-QUOTA-001", "ACP-QUOTA-003"}


def _quota_statuses(fixture: str):
    """The quota rows only (`-k test_quota`). `-k` scoping makes the verdict NOT CONFORMANT (every
    unselected MANDATORY row is NOT_TESTED), so only the statuses are judged."""
    result = _run_cli(fixture, k="test_quota", timeout="3")
    statuses = _table_statuses(result.stdout)
    return result, {req_id: statuses[req_id] for req_id in _QUOTA_IDS}


def test_quota_status_not_implemented_fails_quota_001_only():
    """`quota_status_not_implemented.py` advertises `quota` but answers `quota/status` with `-32601`.
    It sends no update, so ACP-QUOTA-003 SKIPs."""
    result, statuses = _quota_statuses("quota_status_not_implemented.py")
    assert statuses == {"ACP-QUOTA-001": "FAIL", "ACP-QUOTA-003": "SKIPPED"}, result.stdout


def test_quota_status_not_implemented_makes_the_verdict_non_conformant():
    """ACP-QUOTA-001 is CAPABILITY: its FAIL does."""
    result = _run_cli("quota_status_not_implemented.py")
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _fail_ids(_table_statuses(result.stdout)) == {"ACP-QUOTA-001"}, result.stdout


def test_duplicate_snapshot_warns_quota_003_advisory_only():
    """`quota_duplicate_snapshot.py` sends a `quota/status_update` equal to its `quota/status` result:
    ACP-QUOTA-003 is ADVISORY, so the verdict stays CONFORMANT, and ACP-QUOTA-001 PASSes."""
    result = _run_cli("quota_duplicate_snapshot.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    statuses = _table_statuses(result.stdout)
    assert _fail_ids(statuses) == {"ACP-QUOTA-003"}, result.stdout
    assert statuses["ACP-QUOTA-001"] == "PASS", result.stdout


def test_distinct_updates_pass_both_quota_rows():
    """`quota_updates_distinct.py` sends one changed snapshot per turn: ACP-QUOTA-003 compares it with
    the `quota/status` result and PASSes."""
    _result, statuses = _quota_statuses("quota_updates_distinct.py")
    assert statuses == {"ACP-QUOTA-001": "PASS", "ACP-QUOTA-003": "PASS"}


def test_agent_without_quota_skips_both_quota_rows():
    """`conforming.py` advertises no `quota`: both rows SKIP, never FAIL."""
    _result, statuses = _quota_statuses("conforming.py")
    assert statuses == {"ACP-QUOTA-001": "SKIPPED", "ACP-QUOTA-003": "SKIPPED"}
