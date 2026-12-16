"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_cursors.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import FIXTURES_DIR_V2, _run_cli, _table_statuses


def test_cursor_defect_fixtures_fail_only_their_own_row():
    """Each fixture advertises `fork` and announces cursors on every turn (v2 has no client
    capability for them). Everything but the defective row PASSes or SKIPs (ACP-CURSOR-004 SKIPs for
    the fixture whose replayed cursors carry no anchor, so none matches across the two replays), apart
    from the cascade into the ADVISORY `ACP-FORK-005` a defect in the cursors themselves causes: a
    cursor that moves keeps its first (`before`) anchor, and a replay that drops the anchors announces
    no placeable end cursor. `fork_accepts_rewind_only_cursor.py` rejects an unissued `cursorId` but forks
    at the rewind-only cursors it announces to a client that advertised `session.rewind` (the probe on
    the rewind connection). The run is scoped with `-k`, so its verdict is not asserted."""
    ids = [f"ACP-CURSOR-00{n}" for n in (1, 2, 3, 4)]
    for fixture, expected in (
        ("cursor_anchor_moves.py", {"ACP-CURSOR-001", "ACP-FORK-005"}),
        ("replays_cursor_without_anchor.py", {"ACP-CURSOR-001", "ACP-FORK-005"}),
        ("cursor_anchor_unknown_entity.py", {"ACP-CURSOR-002"}),
        ("replays_cursor_before_entity.py", {"ACP-CURSOR-002"}),
        ("fork_ignores_cursor_id.py", {"ACP-CURSOR-003"}),
        ("fork_accepts_rewind_only_cursor.py", {"ACP-CURSOR-003"}),
        ("unstable_cursor_ids.py", {"ACP-CURSOR-004"}),
    ):
        result = _run_cli(FIXTURES_DIR_V2, fixture, protocol_version=2, k="test_cursors")
        statuses = _table_statuses(result.stdout)
        fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
        assert fails == expected, f"{fixture}:\n{result.stdout}"
        for req_id in set(ids) - expected:
            assert statuses[req_id] in ("PASS", "SKIPPED"), f"{fixture} {req_id}:\n{result.stdout}"


def test_conforming_cursors_pass_non_vacuously_and_conforming_skips():
    """`conforming_full.py` announces cursors, replays them with the same ids on a full resume and
    rejects an unissued `cursorId` on `session/fork`, so all four ACP-CURSOR rows PASS (none
    SKIPs). `conforming.py` announces none and advertises no `fork`: all four SKIP. An agent that
    advertises `fork` but announces no cursor is probed all the same (literal reading of the rule), so
    `forks_without_cursors.py` PASSes ACP-CURSOR-003 and SKIPs the other three. `ACP-FORK-005`
    (ADVISORY, same connection) PASSes on `conforming_full.py`, SKIPs on `conforming.py` (no `fork`)
    and FAILs (a WARN) on `forks_without_cursors.py`: a turn ended and no fork-capable `after` cursor
    was announced at all (`session-fork.mdx:122`)."""
    scope = "test_cursors"
    full = _table_statuses(_run_cli(FIXTURES_DIR_V2, "conforming_full.py", protocol_version=2, k=scope).stdout)
    assert {full[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)} == {"PASS"}, full
    plain = _table_statuses(_run_cli(FIXTURES_DIR_V2, "conforming.py", protocol_version=2, k=scope).stdout)
    assert {plain[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)} == {"SKIPPED"}, plain
    unaware = _table_statuses(
        _run_cli(FIXTURES_DIR_V2, "forks_without_cursors.py", protocol_version=2, k=scope).stdout
    )
    assert [unaware[f"ACP-CURSOR-00{n}"] for n in (1, 2, 3, 4)] == ["SKIPPED", "SKIPPED", "PASS", "SKIPPED"], unaware
    assert full["ACP-FORK-005"] == "PASS", full
    assert plain["ACP-FORK-005"] == "SKIPPED", plain
    assert unaware["ACP-FORK-005"] == "FAIL", unaware


def test_fork_without_any_cursor_warns_only_fork_005():
    """`forks_without_cursors.py` advertises `fork` but announces no cursor: only the ADVISORY
    `ACP-FORK-005` FAILs (a WARN), so the verdict stays CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "forks_without_cursors.py", protocol_version=2)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    statuses = _table_statuses(result.stdout)
    assert {req_id for req_id, status in statuses.items() if status == "FAIL"} == {"ACP-FORK-005"}, result.stdout


def test_end_cursor_sent_after_the_idle_warns_only_fork_005():
    """`end_cursor_after_idle.py` announces each turn's end cursor after the idle `state_update`
    instead of before it, but replays it before `replay_complete`: only the ADVISORY `ACP-FORK-005`
    FAILs (a WARN), the verdict stays CONFORMANT, and the other cursor rows PASS."""
    result = _run_cli(FIXTURES_DIR_V2, "end_cursor_after_idle.py", protocol_version=2)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    statuses = _table_statuses(result.stdout)
    assert {req_id for req_id, status in statuses.items() if status == "FAIL"} == {"ACP-FORK-005"}, result.stdout
    for req_id in (f"ACP-CURSOR-00{n}" for n in (1, 2, 3, 4)):
        assert statuses[req_id] == "PASS", f"{req_id}:\n{result.stdout}"
    assert statuses["ACP-FORK-007"] == "SKIPPED", result.stdout  # no fork cursor was announced before the idle
