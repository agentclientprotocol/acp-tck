"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_session_fork.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import _output_fail_ids, _run_cli, _table_statuses

_SCOPE = "test_session_fork"
_IDS = [f"ACP-FORK-00{n}" for n in (1, 2, 3, 4, 6, 7)]
"""The rows of `test_session_fork.py`; `ACP-FORK-005` is judged in `test_cursors.py` (see `test_cursors.py` here)."""


def test_fork_defect_fixtures_fail_only_their_own_row():
    """Each fixture advertises `fork` (and, but for `fork_without_load_session.py`, `loadSession`) and breaks
    one rule. Everything but the defective row PASSes or SKIPs (ACP-FORK-002, 006 and 007 SKIP when the fork
    or the prompt turn they need fails). The run is scoped with `-k`, so its verdict is not asserted. The
    two replay rows have a defect fixture of their own: `fork_changes_source.py` (the fork's prompt shows up
    in the source's replay) and `fork_point_moves.py` (a fork at the first turn's end cursor also replays
    the second turn)."""
    for fixture, expected in (
        ("fork_requires_cursor.py", "ACP-FORK-001"),
        ("fork_session_not_active.py", "ACP-FORK-002"),
        ("fork_unknown_source_succeeds.py", "ACP-FORK-003"),
        ("fork_without_load_session.py", "ACP-FORK-004"),
        ("fork_changes_source.py", "ACP-FORK-006"),
        ("fork_point_moves.py", "ACP-FORK-007"),
    ):
        result = _run_cli(fixture, k=_SCOPE)
        assert _output_fail_ids(result.stdout) == {expected}, f"{fixture}:\n{result.stdout}"
        statuses = _table_statuses(result.stdout)
        for req_id in set(_IDS) - {expected}:
            assert statuses[req_id] in ("PASS", "SKIPPED"), f"{fixture} {req_id}:\n{result.stdout}"


def test_fork_without_cursor_rejection_skips_the_active_row():
    """`fork_requires_cursor.py` fails the plain fork, so the row that needs a fork to prompt SKIPs
    instead of FAILing a second time. `options_fork_always_fails.py` fails every fork with `-32603`, so it
    FAILs ACP-FORK-001 too (and ACP-FORK-003: it answers the unknown source with `-32603`, not
    `-32002`) and SKIPs ACP-FORK-002; it advertises no `loadSession`, so ACP-FORK-004 FAILs as well."""
    statuses = _table_statuses(_run_cli("fork_requires_cursor.py", k=_SCOPE).stdout)
    assert statuses["ACP-FORK-002"] == "SKIPPED", statuses
    result = _run_cli("options_fork_always_fails.py", k=_SCOPE)
    assert _output_fail_ids(result.stdout) == {"ACP-FORK-001", "ACP-FORK-003", "ACP-FORK-004"}, result.stdout
    assert _table_statuses(result.stdout)["ACP-FORK-002"] == "SKIPPED", result.stdout


def test_conforming_fork_passes_non_vacuously_and_conforming_skips():
    """`conforming_full.py` forks with and without a cursor, answers an unknown source with `-32002`,
    advertises `loadSession` and replays each prompt, so all six rows PASS (none SKIPs); `conforming.py`
    advertises no `fork`, so they all SKIP."""
    full = _table_statuses(_run_cli("conforming_full.py", k=_SCOPE).stdout)
    assert [full[req_id] for req_id in _IDS] == ["PASS"] * 6, full
    plain = _table_statuses(_run_cli("conforming.py", k=_SCOPE).stdout)
    assert [plain[req_id] for req_id in _IDS] == ["SKIPPED"] * 6, plain


def test_fork_replay_rows_skip_without_load_session_or_a_cursor_to_fork_at():
    """`fork_without_load_session.py` cannot replay, so `ACP-FORK-006` and `007` SKIP. `forks_without_cursors.py`
    announces no cursor, so `ACP-FORK-007` has none to fork at and SKIPs, while `ACP-FORK-006` (a fork
    without a cursor) PASSes: its prompts are replayed on `session/load`."""
    statuses = _table_statuses(_run_cli("fork_without_load_session.py", k=_SCOPE).stdout)
    assert [statuses["ACP-FORK-006"], statuses["ACP-FORK-007"]] == ["SKIPPED", "SKIPPED"], statuses
    statuses = _table_statuses(_run_cli("forks_without_cursors.py", k=_SCOPE).stdout)
    assert [statuses["ACP-FORK-006"], statuses["ACP-FORK-007"]] == ["PASS", "SKIPPED"], statuses
