"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_session_options.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

from .._runner import _output_fail_ids, _run_cli, _table_statuses


def test_options_defect_fixtures_fail_only_their_own_row():
    """Each fixture advertises `sessionCapabilities.options` (and `list`/`loadSession` where its row
    needs them) and breaks one `session/options` rule. ACP-OPTIONS-001 FAILs only for a method that
    errors; the others SKIP on that prerequisite, never pass vacuously. The run is scoped with
    `-k`, so its verdict is not asserted."""
    ids = [f"ACP-OPTIONS-{n:03}" for n in (1, 2, 3, 9, 12, 13)]
    for fixture, expected in (
        ("options_method_errors.py", {"ACP-OPTIONS-001"}),
        ("options_creates_session.py", {"ACP-OPTIONS-002"}),
        ("options_accepts_unknown_session.py", {"ACP-OPTIONS-003"}),
        ("options_connects_mcp.py", {"ACP-OPTIONS-009"}),
        ("options_closed_session_not_found.py", {"ACP-OPTIONS-012"}),
        ("options_unknown_session_wrong_code.py", {"ACP-OPTIONS-013"}),
        ("options_unknown_session_no_data.py", {"ACP-OPTIONS-013"}),
        ("boolean_option_on_options.py", {"ACP-CONFIG-003"}),
    ):
        result = _run_cli(fixture, k="test_session_options or test_session_config")
        assert _output_fail_ids(result.stdout) == expected, f"{fixture}:\n{result.stdout}"
        statuses = _table_statuses(result.stdout)
        for req_id in set(ids) - expected:
            assert statuses[req_id] in ("PASS", "SKIPPED"), f"{fixture} {req_id}:\n{result.stdout}"
    errors = _table_statuses(_run_cli("options_method_errors.py", k="test_session_options").stdout)
    assert [errors[f"ACP-OPTIONS-{n:03}"] for n in (1, 2, 3, 9, 12, 13)] == ["FAIL"] + ["SKIPPED"] * 5, errors


def test_options_session_id_probe_runs_on_a_fork_only_agent():
    """`options_fork_accepts_malformed.py` advertises `fork` but neither `loadSession` nor `resume`,
    which is enough for the client to send `session/options` a `sessionId`: ACP-OPTIONS-003 probes
    it and PASSes instead of SKIPping."""
    statuses = _table_statuses(_run_cli("options_fork_accepts_malformed.py", k="test_session_options").stdout)
    assert statuses["ACP-OPTIONS-003"] == "PASS", statuses


def test_options_unknown_session_with_the_wrong_code_is_an_advisory_finding_only():
    """`options_unknown_session_wrong_code.py` answers an unknown `sessionId` with `-32602`: an error,
    so ACP-OPTIONS-003 PASSes, but not the `-32002` ACP-OPTIONS-013 (ADVISORY) looks for, so the run
    stays CONFORMANT. `options_unknown_session_no_data.py` (`-32002` without `data.sessionId`) FAILs
    ACP-OPTIONS-013 the same way (checked in the defect-fixtures test above). A fixture that answers it with a result FAILs 003 and leaves 013 SKIPPED."""
    result = _run_cli("options_unknown_session_wrong_code.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert _output_fail_ids(result.stdout) == {"ACP-OPTIONS-013"}, result.stdout
    assert _table_statuses(result.stdout)["ACP-OPTIONS-003"] == "PASS", result.stdout
    accepted = _table_statuses(_run_cli("options_accepts_unknown_session.py", k="test_session_options").stdout)
    assert (accepted["ACP-OPTIONS-003"], accepted["ACP-OPTIONS-013"]) == ("FAIL", "SKIPPED"), accepted


def test_options_for_a_closed_session_fails_a_capability_row():
    """`options_closed_session_not_found.py` answers a closed, still listed session with `-32002`:
    ACP-OPTIONS-012 is CAPABILITY, so the verdict is NOT CONFORMANT."""
    result = _run_cli("options_closed_session_not_found.py")
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _output_fail_ids(result.stdout) == {"ACP-OPTIONS-012"}, result.stdout


def test_conforming_agents_for_the_options_session_id_rows():
    """`conforming_full.py` keeps closed sessions known and listed, so ACP-OPTIONS-012 and -013 PASS
    (with 001..003); `conforming.py` advertises no `options` and SKIPs them."""
    ids = [f"ACP-OPTIONS-{n:03}" for n in (1, 2, 3, 12, 13)]
    full = _table_statuses(_run_cli("conforming_full.py", k="test_session_options").stdout)
    assert {full[i] for i in ids} == {"PASS"}, full
    plain = _table_statuses(_run_cli("conforming.py", k="test_session_options").stdout)
    assert {plain[i] for i in ids} == {"SKIPPED"}, plain


def test_options_requiring_auth_skips_the_advisory_row_without_the_auth_marker(tmp_path):
    """`options_requires_auth.py` answers every `session/options` with `-32000`. Every row SKIPs: the
    CAPABILITY rows carry `AUTH-GATED:` (the run is blocked by authentication), the ADVISORY
    ACP-OPTIONS-013 does not, since an ADVISORY row must not block the verdict."""
    report_path = tmp_path / "report.json"
    result = _run_cli("options_requires_auth.py", k="test_session_options", report_json=str(report_path))
    statuses = _table_statuses(result.stdout)
    ids = [f"ACP-OPTIONS-{n:03}" for n in (1, 3, 12, 13)]
    for req_id in ids:
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"
    by_id = {r["id"]: r for r in json.loads(report_path.read_text())["requirements"]}
    for req_id in ids:
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == (req_id != "ACP-OPTIONS-013"), f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
