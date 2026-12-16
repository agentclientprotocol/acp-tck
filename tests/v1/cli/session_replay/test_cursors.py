"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_cursors.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import _output_fail_ids, _run_cli, _table_statuses


def test_cursor_defect_fixtures_fail_only_their_own_row():
    """Each fixture announces cursors only to a client that advertised `session.cursors`, so
    ACP-CLIENTCAP-009 stays PASS, and advertises `loadSession` and `fork`. Everything but the
    defective row PASSes or SKIPs (ACP-CURSOR-004 SKIPs when no replayed cursor is placeable). The three
    fixtures whose cursors are not anchored right (the anchor moves, is missing or names an unreported
    entity) also FAIL the ADVISORY `ACP-FORK-005` as a cascade: no cursor is anchored `after` the last entity
    where it was announced. `fork_ignores_cursor_id.py` forks the cursors it did issue correctly, so it
    keeps `ACP-FORK-005` PASS. `fork_accepts_rewind_only_cursor.py` rejects an unissued `cursorId` but forks
    at the rewind-only cursors it announces to a client that advertised `session.rewind` (the probe on the
    rewind connection), so it also keeps ACP-FORK-005 PASS. The run is scoped with `-k`, so its verdict is
    not asserted."""
    ids = [f"ACP-CURSOR-00{n}" for n in (1, 2, 3, 4)] + ["ACP-FORK-005"]
    for fixture, expected in (
        ("cursor_anchor_moves.py", {"ACP-CURSOR-001", "ACP-FORK-005"}),
        ("cursor_first_update_no_anchor.py", {"ACP-CURSOR-001", "ACP-FORK-005"}),
        ("cursor_anchor_unknown_entity.py", {"ACP-CURSOR-002", "ACP-FORK-005"}),
        ("fork_ignores_cursor_id.py", {"ACP-CURSOR-003"}),
        ("fork_accepts_rewind_only_cursor.py", {"ACP-CURSOR-003"}),
        ("unstable_cursor_ids.py", {"ACP-CURSOR-004"}),
    ):
        result = _run_cli(fixture, k="test_cursors or test_client_capabilities")
        assert _output_fail_ids(result.stdout) == expected, f"{fixture}:\n{result.stdout}"
        statuses = _table_statuses(result.stdout)
        assert statuses["ACP-CLIENTCAP-009"] == "PASS", f"{fixture}:\n{result.stdout}"
        for req_id in set(ids) - expected:
            assert statuses[req_id] in ("PASS", "SKIPPED"), f"{fixture} {req_id}:\n{result.stdout}"


def test_conforming_cursors_pass_non_vacuously_and_conforming_skips():
    """`conforming_full.py` announces cursors, replays them stably on `session/load` and rejects an
    unissued `cursorId` on `session/fork`, so all four ACP-CURSOR rows PASS (none SKIPs);
    `conforming.py` announces none and has no `fork`: 001/002 pass vacuously, 003 and 004 SKIP.
    `ACP-FORK-005` (ADVISORY, same connection) PASSes on `conforming_full.py`, SKIPs on `conforming.py` (no `fork`) and FAILs on `forks_without_cursors.py`."""
    scope = "test_cursors"
    full = _table_statuses(_run_cli("conforming_full.py", k=scope).stdout)
    assert {full[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)} == {"PASS"}, full
    assert full["ACP-FORK-005"] == "PASS", full
    plain = _table_statuses(_run_cli("conforming.py", k=scope).stdout)
    assert [plain[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)] == ["PASS", "PASS", "SKIPPED", "SKIPPED"], plain
    assert plain["ACP-FORK-005"] == "SKIPPED", plain
    # An agent that advertises `fork` but announces no cursor is probed all the same, and a
    # rejection is all it takes to PASS.
    unaware = _table_statuses(_run_cli("forks_without_cursors.py", k=scope).stdout)
    assert [unaware[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)] == ["PASS", "PASS", "PASS", "SKIPPED"], unaware
    # ... but a turn ended with a result and it announced no fork cursor at all: the ADVISORY SHOULD
    # (`session-fork.mdx:115`) fails, so it WARNs.
    assert unaware["ACP-FORK-005"] == "FAIL", unaware


def test_fork_without_any_cursor_warns_only_fork_005():
    """`forks_without_cursors.py` advertises `fork` but announces no cursor to a client that advertised
    `session.cursors`: only the ADVISORY `ACP-FORK-005` FAILs (a WARN), so the verdict stays CONFORMANT."""
    result = _run_cli("forks_without_cursors.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert _output_fail_ids(result.stdout) == {"ACP-FORK-005"}, result.stdout


def test_end_cursor_sent_after_the_response_warns_only_fork_005():
    """`end_cursor_after_response.py` announces the end-of-turn cursor after the `session/prompt` response
    (it is replayed before the load response): ADVISORY `ACP-FORK-005` is the only FAIL (a WARN in the
    report), and the cursor rows still PASS (the anchors name reported entities and never move)."""
    result = _run_cli("end_cursor_after_response.py", k="test_cursors")
    assert _output_fail_ids(result.stdout) == {"ACP-FORK-005"}, result.stdout
    statuses = _table_statuses(result.stdout)
    assert {statuses[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)} == {"PASS"}, result.stdout
