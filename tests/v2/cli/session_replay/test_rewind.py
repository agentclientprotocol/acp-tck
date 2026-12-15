"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_rewind.py`: each runs fixture
agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import _fails_for

_REWIND_IDS = [f"ACP-REWIND-00{n}" for n in (1, 2, 3, 4)]
_SCOPE = "test_rewind or test_cursors or test_client_capabilities"


def test_rewind_defect_fixtures_fail_only_their_own_row():
    """Each fixture announces rewind cursors only to a client that advertised `session.rewind`, so
    ACP-CLIENTCAP-010/011 stay PASS, and advertises `fork`; every other row PASSes (ACP-CURSOR-003
    included: the cursors a rewind client gets that do not fork are rejected by `session/fork`).
    `rewind_responds_before_update.py` sends `session_rewound` after the response, where ACP-REWIND-004
    still finds no update for a removed entity, and `rewind_retry_accepted.py`'s second rewind is its
    own request, so neither cascades. The run is scoped with `-k`, so its verdict is not asserted."""
    for fixture, expected in (
        ("rewind_accepts_unissued_cursor.py", {"ACP-REWIND-001"}),
        ("rewind_accepts_fork_only_cursor.py", {"ACP-REWIND-001"}),
        ("rewind_responds_before_update.py", {"ACP-REWIND-002"}),
        ("rewind_retry_accepted.py", {"ACP-REWIND-003"}),
        ("rewind_updates_removed_entity.py", {"ACP-REWIND-004"}),
    ):
        fails, statuses, out = _fails_for(fixture, _SCOPE)
        assert fails == expected, f"{fixture}:\n{out}"
        for req_id in ("ACP-CLIENTCAP-010", "ACP-CLIENTCAP-011", "ACP-CURSOR-003", *_REWIND_IDS):
            if req_id not in expected:
                assert statuses[req_id] == "PASS", f"{fixture} {req_id}:\n{out}"


def test_conforming_rewind_passes_non_vacuously_and_conforming_skips():
    """`conforming_full.py` and `announces_fork_only_cursors.py` announce rewind cursors to a client
    that advertised `session.rewind` and answer every rewind row correctly: all four PASS. The second also
    announces cursors that lack `rewind`, so ACP-REWIND-001's probe at them is exercised (the first offers
    none, and its row is judged on the fabricated `cursorId` alone). `conforming.py` announces no cursor:
    the four rows SKIP, since `session/rewind` has no agent capability, and ACP-CLIENTCAP-010/011 PASS
    vacuously."""
    for fixture in ("conforming_full.py", "announces_fork_only_cursors.py"):
        _fails, statuses, out = _fails_for(fixture, _SCOPE)
        assert {statuses[req_id] for req_id in _REWIND_IDS} == {"PASS"}, f"{fixture}:\n{out}"
        assert statuses["ACP-CURSOR-003"] == "PASS", f"{fixture}:\n{out}"
    _fails, plain, out = _fails_for("conforming.py", _SCOPE)
    assert {plain[req_id] for req_id in _REWIND_IDS} == {"SKIPPED"}, out
    assert {plain["ACP-CLIENTCAP-010"], plain["ACP-CLIENTCAP-011"]} == {"PASS"}, out

