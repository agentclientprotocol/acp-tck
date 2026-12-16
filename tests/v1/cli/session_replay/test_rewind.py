"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_rewind.py`: each runs fixture
agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import _output_fail_ids, _run_cli, _table_statuses

_REWIND_IDS = [f"ACP-REWIND-00{n}" for n in (1, 2, 3, 4)]
_SCOPE = "test_rewind or test_cursors or test_client_capabilities"


def test_rewind_defect_fixtures_fail_only_their_own_row():
    """Each fixture announces rewind cursors only to a client that advertised `session.rewind`, so
    ACP-CLIENTCAP-010/011 stay PASS, and advertises `loadSession` and `fork`; every other row PASSes
    (ACP-CURSOR-003 included: the cursors a rewind client gets that do not fork are rejected by
    `session/fork`). `rewind_no_update_before_response.py` sends `session_rewound` after the response,
    where ACP-REWIND-004 still finds no update for a removed entity, and `rewind_reuses_cursor.py`'s
    second rewind is its own request, so neither cascades. The run is scoped with `-k`, so its verdict is
    not asserted."""
    for fixture, expected in (
        ("rewind_accepts_unknown_cursor.py", {"ACP-REWIND-001"}),
        ("rewind_accepts_fork_only_cursor.py", {"ACP-REWIND-001"}),
        ("rewind_no_update_before_response.py", {"ACP-REWIND-002"}),
        ("rewind_reuses_cursor.py", {"ACP-REWIND-003"}),
        ("rewind_updates_removed_entity.py", {"ACP-REWIND-004"}),
    ):
        result = _run_cli(fixture, k=_SCOPE)
        assert _output_fail_ids(result.stdout) == expected, f"{fixture}:\n{result.stdout}"
        statuses = _table_statuses(result.stdout)
        for req_id in ("ACP-CLIENTCAP-010", "ACP-CLIENTCAP-011", "ACP-CURSOR-003", *_REWIND_IDS):
            if req_id not in expected:
                assert statuses[req_id] == "PASS", f"{fixture} {req_id}:\n{result.stdout}"


def test_conforming_rewind_passes_non_vacuously_and_conforming_skips():
    """`conforming_full.py` and `announces_fork_only_cursors.py` announce rewind cursors to a client
    that advertised `session.rewind` and answer every rewind row correctly: all four PASS. The second also
    announces cursors that lack `rewind`, so ACP-REWIND-001's probe at them is exercised (the first offers
    none, and its row is judged on the fabricated `cursorId` alone). `conforming.py` announces no cursor: the
    four rows SKIP, since `session/rewind` has no agent capability marker, and ACP-CLIENTCAP-010/011 PASS
    vacuously."""
    for fixture in ("conforming_full.py", "announces_fork_only_cursors.py"):
        statuses = _table_statuses(_run_cli(fixture, k=_SCOPE).stdout)
        assert {statuses[req_id] for req_id in _REWIND_IDS} == {"PASS"}, f"{fixture}: {statuses}"
        assert statuses["ACP-CURSOR-003"] == "PASS", f"{fixture}: {statuses}"
    plain = _table_statuses(_run_cli("conforming.py", k=_SCOPE).stdout)
    assert {plain[req_id] for req_id in _REWIND_IDS} == {"SKIPPED"}, plain
    assert {plain["ACP-CLIENTCAP-010"], plain["ACP-CLIENTCAP-011"]} == {"PASS"}, plain


def test_a_cursor_id_shared_by_every_cursor_also_fails_rewind_003():
    """`cursor_anchor_moves.py` gives every cursor the same `cursorId`, so the cursor recorded after a
    rewind carries the id the rewind invalidated and a repeated `session/rewind` succeeds: ACP-REWIND-003
    FAILs as a cascade of ACP-CURSOR-001 and the ADVISORY ACP-FORK-005. The other rewind rows PASS."""
    result = _run_cli("cursor_anchor_moves.py", k=_SCOPE)
    assert _output_fail_ids(result.stdout) == {"ACP-CURSOR-001", "ACP-FORK-005", "ACP-REWIND-003"}, result.stdout


def test_cursors_without_a_placeable_anchor_leave_rewind_004_unjudged():
    """When the anchor is missing (`cursor_first_update_no_anchor.py`) or names an entity the session did
    not report (`cursor_anchor_unknown_entity.py`), the rewind cannot be placed in the timeline: ACP-REWIND-004
    SKIPs, and the other rewind rows PASS."""
    for fixture in ("cursor_first_update_no_anchor.py", "cursor_anchor_unknown_entity.py"):
        statuses = _table_statuses(_run_cli(fixture, k=_SCOPE).stdout)
        assert statuses["ACP-REWIND-004"] == "SKIPPED", f"{fixture}: {statuses}"
        assert {statuses[f"ACP-REWIND-00{n}"] for n in (1, 2, 3)} == {"PASS"}, f"{fixture}: {statuses}"
