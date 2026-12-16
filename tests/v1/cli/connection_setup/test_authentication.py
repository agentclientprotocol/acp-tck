"""End-to-end CLI tests for the rows of `src/tck/v1/conformance/test_authentication.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

import pytest

from .._expectations import _CAPABILITY_GATED_IDS, _MANDATORY_IDS
from .._runner import _fail_ids, _output_fail_ids, _run_cli, _table_statuses


def test_terminal_auth_unadvertised_fails_auth_002():
    """`terminal_auth_unadvertised.py` advertises `authMethods[*].type == "terminal"` even to a
    client that never advertised `clientCapabilities.auth.terminal` -- a MANDATORY (Req 23) FAIL."""
    result = _run_cli("terminal_auth_unadvertised.py", k="auth")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-002") == "FAIL", result.stdout


def test_gated_by_auth_without_auth_method_skips_with_hint_and_is_not_conformant():
    """`gated_by_auth.py` requires `authenticate` before `session/new` succeeds. Without
    `--auth-method`, every session-dependent test SKIPs (not FAILs) with a message pointing at
    the flag, and the run is scored NOT CONFORMANT via `Verdict.blocked_by_auth` even though no
    MANDATORY test actually FAILed."""
    result = _run_cli("gated_by_auth.py", k="session")
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert "blocked by authentication" in result.stdout, result.stdout
    assert "--auth-method" in result.stdout, result.stdout

    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-SESSION-001") == "SKIPPED", result.stdout
    assert statuses.get("ACP-SESSION-002") == "SKIPPED", result.stdout


def test_gated_by_auth_with_auth_method_succeeds():
    """The same fixture, scoped the same way, but with `--auth-method tck` -- the auto-
    authenticate step in `connected_agent` makes it behave like a normal conforming agent for
    every session-dependent test in scope. The overall exit code is *not* asserted here (see
    `test_hangs_until_cancel_agent_passes_cancel_requirements` for why): a `-k`-scoped run
    necessarily leaves every out-of-scope MANDATORY requirement NOT_TESTED, which by itself
    forces a non-conformant verdict regardless of whether authentication itself worked -- what
    this test checks is that the in-scope session tests PASS instead of SKIPPING."""
    result = _run_cli("gated_by_auth.py", k="session", auth_method="tck")

    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-SESSION-001") == "PASS", result.stdout
    assert statuses.get("ACP-SESSION-002") == "PASS", result.stdout
    assert "blocked by authentication" not in result.stdout, result.stdout


def test_login_that_never_answers_skips_auth_gated_and_blocks_the_verdict(tmp_path):
    """`gated_by_auth_login_never_answers.py` never answers `authenticate` (an interactive
    login that stays pending). `connected_agent`'s embedded login times out, which SKIPs with
    the `AUTH-GATED:` marker and a hint instead of FAILing, and blocks the verdict like any
    other auth gate."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth_login_never_answers.py",
        k="test_session_new_succeeds_with_a_unique_session_id",
        auth_method="tck",
        report_json=str(report_path),
        startup_timeout="1",  # the login waits the startup timeout out
    )
    assert result.returncode != 0, result.stdout + result.stderr
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-SESSION-001") == "SKIPPED", result.stdout
    assert "blocked by authentication" in result.stdout, result.stdout

    report = json.loads(report_path.read_text())
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]
    assert report["verdict"]["conformant"] is False, report["verdict"]
    by_id = {r["id"]: r for r in report["requirements"]}
    message = by_id["ACP-SESSION-001"]["tests"][0]["message"]
    assert "AUTH-GATED:" in message and "interactive" in message, message


def test_gated_by_auth_full_run_without_auth_method_is_not_conformant_and_blocked_by_auth(
    tmp_path,
):
    """A full (unscoped) run against `gated_by_auth.py` without `--auth-method`: every
    session-dependent test SKIPs with the auth hint, no MANDATORY requirement actually FAILs
    (everything reachable without a session -- `initialize`, JSON-RPC envelope/id echo, the
    schema-less parts of ACP-AUTH-001/002 -- still PASSes), and the run is scored NOT CONFORMANT
    solely via `Verdict.blocked_by_auth`. The JSON report's `verdict.blocked_by_auth` must be
    `true` and `verdict.conformant` `false`."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth.py",
        cancel_prompt="__hang__",
        report_json=str(report_path),
    )
    assert result.returncode != 0, result.stdout + result.stderr
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert "blocked by authentication" in result.stdout, result.stdout

    statuses = _table_statuses(result.stdout)
    mandatory_fails = {
        req_id for req_id in _MANDATORY_IDS if statuses.get(req_id) == "FAIL"
    }
    assert not mandatory_fails, f"unexpected MANDATORY FAILs: {mandatory_fails}\n{result.stdout}"

    report = json.loads(report_path.read_text())
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]
    assert report["verdict"]["conformant"] is False, report["verdict"]


def test_gated_by_auth_full_run_with_auth_method_is_fully_conformant():
    """The same full (unscoped) run, but with `--auth-method tck`: the auto-authenticate step
    in `connected_agent` makes `gated_by_auth.py` behave exactly like `conforming_full.py` minus
    the extra capabilities it doesn't advertise (`loadSession`, `sessionCapabilities`,
    `promptCapabilities`, `auth.logout`, `modes`/`configOptions`) -- every one of those SKIPs as
    "not advertised", every other MANDATORY/ADVISORY requirement PASSes, and the overall exit
    code is 0/CONFORMANT. `--cancel-prompt __hang__` is needed for the same reason
    `conforming_full.py`'s own self-test needs it: `_base.py`'s hang-on-`__hang__` behavior is
    unconditional, so ACP-CANCEL-001/002 need that exact prompt text to exercise the race
    instead of SKIPping as "cancellation not exercised"."""
    result = _run_cli("gated_by_auth.py", cancel_prompt="__hang__", auth_method="tck")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert "NOT TESTED" not in result.stdout, result.stdout

    statuses = _table_statuses(result.stdout)
    # ACP-AUTH-005 (AUTH-A1) legitimately SKIPs too: it only concerns an agent advertising no
    # authMethods, and `gated_by_auth.py` advertises one -- inapplicability, not a gap.
    capability_gated = _CAPABILITY_GATED_IDS - {"ACP-AUTH-003"} | {"ACP-AUTH-005"}
    for req_id in capability_gated:
        assert statuses.get(req_id) == "SKIPPED", f"{req_id} should SKIP (not advertised):\n{result.stdout}"
    for req_id, status in statuses.items():
        if req_id in capability_gated:
            continue
        assert status == "PASS", f"{req_id} is {status}, expected PASS:\n{result.stdout}"


def test_terminal_auth_bad_shape_fails_auth_006_only():
    """`terminal_auth_bad_shape.py` advertises a terminal method with a string `args` only to a
    client that enabled `auth.terminal`. The schema's lax `AuthMethod` union alone would accept
    it as an `agent` method; ACP-AUTH-006 validates it as the terminal variant it claims to be."""
    result = _run_cli("terminal_auth_bad_shape.py")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    assert _fail_ids(statuses) == {"ACP-AUTH-006"}, result.stdout
    assert statuses.get("ACP-AUTH-002") == "PASS", result.stdout


_AUTH_005_SCOPE = "not_gated_when_no_auth_methods or test_session_new_succeeds"


def test_auth_005_fails_on_minus_32000_without_auth_methods():
    result = _run_cli("auth_required_without_methods.py", k=_AUTH_005_SCOPE)
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-005") == "FAIL", result.stdout
    assert statuses.get("ACP-SESSION-001") == "FAIL", result.stdout


def test_auth_005_leaves_other_session_new_errors_to_session_001():
    result = _run_cli("session_new_internal_error.py", k=_AUTH_005_SCOPE)
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-005") == "PASS", result.stdout
    assert statuses.get("ACP-SESSION-001") == "FAIL", result.stdout


def _skip_message(report: dict, req_id: str) -> str:
    by_id = {r["id"]: r for r in report["requirements"]}
    (test,) = by_id[req_id]["tests"]
    assert test["status"] == "SKIPPED", by_id[req_id]
    return test["message"]


def test_auth_method_naming_a_terminal_method_skips_without_authenticating(tmp_path):
    """`terminal_auth_unadvertised.py` advertises a `terminal` method (id `term`) that its
    `authenticate` would accept. A client must not pass a terminal method to `authenticate`, so
    `--auth-method term` SKIPs session-dependent tests (blocked by auth) rather than using it."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "terminal_auth_unadvertised.py",
        k="test_session_new_succeeds or test_authenticate_then",
        auth_method="term",
        report_json=str(report_path),
    )
    assert "blocked by authentication" in result.stdout, result.stdout

    report = json.loads(report_path.read_text())
    assert "terminal auth method" in _skip_message(report, "ACP-SESSION-001")
    assert "terminal auth method" in _skip_message(report, "ACP-AUTH-003")


def test_auth_method_not_advertised_skips_without_authenticating(tmp_path):
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth.py",
        k="test_session_new_succeeds or test_authenticate_then",
        auth_method="nope",
        report_json=str(report_path),
    )
    assert "blocked by authentication" in result.stdout, result.stdout

    report = json.loads(report_path.read_text())
    for req_id in ("ACP-SESSION-001", "ACP-AUTH-003"):
        assert "not one of the ids advertised" in _skip_message(report, req_id)


def test_auth_status_auth_required_fails_auth_007_only():
    """`auth_status_auth_required.py` answers `auth/status` with `-32000`; ACP-AUTH-008 SKIPs
    for want of a `state` to judge."""
    result = _run_cli("auth_status_auth_required.py")
    assert result.returncode != 0
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-007"}, result.stdout
    assert _table_statuses(result.stdout).get("ACP-AUTH-008") == "SKIPPED", result.stdout
    assert "-32000" in result.stdout, result.stdout


def test_auth_status_missing_state_fails_auth_007_only():
    result = _run_cli("auth_status_missing_state.py")
    assert result.returncode != 0
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-007"}, result.stdout
    assert _table_statuses(result.stdout).get("ACP-AUTH-008") == "SKIPPED", result.stdout


def test_auth_status_unreserved_state_fails_auth_008_advisory_only():
    """`auth_status_unreserved_state.py` answers `state: "logged_in"`: schema-valid (ACP-AUTH-007
    PASSes) but an ADVISORY failure, so the run stays CONFORMANT."""
    result = _run_cli("auth_status_unreserved_state.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-008"}, result.stdout
    assert _table_statuses(result.stdout).get("ACP-AUTH-007") == "PASS", result.stdout


def test_auth_status_is_judged_unauthenticated_even_with_auth_method():
    """`gated_by_auth_with_status.py` is unauthenticated until `authenticate`: ACP-AUTH-007/008
    PASS against it both without `--auth-method` and with `--auth-method tck`, whose
    auto-`authenticate` the `auth/status` tests skip. Scoped with `-k` to those tests only."""
    for auth_method in (None, "tck"):
        result = _run_cli(
            "gated_by_auth_with_status.py", k="auth_status", auth_method=auth_method
        )
        statuses = _table_statuses(result.stdout)
        assert statuses.get("ACP-AUTH-007") == "PASS", result.stdout
        assert statuses.get("ACP-AUTH-008") == "PASS", result.stdout


def test_terminal_auth_null_args_fails_auth_006_only():
    """`terminal_auth_null_args.py` advertises a terminal method with `args` and `env` set to
    `null`. The schema's `x-deserialize-default-on-null` marker is SDK leniency the TCK does not
    honor, so ACP-AUTH-006 fails it."""
    result = _run_cli("terminal_auth_null_args.py")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    assert _fail_ids(statuses) == {"ACP-AUTH-006"}, result.stdout
    assert statuses.get("ACP-AUTH-002") == "PASS", result.stdout


def test_auth_status_rejected_after_session_fails_auth_007_only():
    """`auth_status_rejects_after_session.py` answers `auth/status` until a session exists, then
    rejects it with `-32000`: only the second ACP-AUTH-007 probe catches it."""
    result = _run_cli("auth_status_rejects_after_session.py")
    assert result.returncode != 0
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-007"}, result.stdout
    assert "after session/new" in result.stdout, result.stdout
    assert "-32000" in result.stdout, result.stdout


def test_auth_status_after_authenticate_is_probed_with_an_auth_method():
    """With `--auth-method tck`, `gated_by_auth_with_status.py` is probed after `authenticate`
    and after `session/new`, and PASSes ACP-AUTH-007 both without and with it."""
    for auth_method in (None, "tck"):
        result = _run_cli("gated_by_auth_with_status.py", k="auth_status", auth_method=auth_method)
        assert _table_statuses(result.stdout).get("ACP-AUTH-007") == "PASS", result.stdout


def test_authenticate_without_status_update_warns_auth_009_only():
    """`auth_status_no_update_after_login.py` changes its status on `authenticate` but never says
    so: an ADVISORY failure, so the run stays CONFORMANT. Without `--auth-method` the row SKIPs."""
    result = _run_cli("auth_status_no_update_after_login.py", auth_method="tck", cancel_prompt="__hang__")
    assert result.returncode == 0, result.stdout + result.stderr
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-009"}, result.stdout
    assert "no auth/status_update carrying the new snapshot" in result.stdout, result.stdout

    result = _run_cli("auth_status_no_update_after_login.py", k="authentication")
    assert _table_statuses(result.stdout).get("ACP-AUTH-009") == "SKIPPED", result.stdout


def test_authenticate_with_status_update_passes_auth_009():
    """`gated_by_auth_with_status.py` reports `unauthenticated`, then sends the update after
    `authenticate`. One update only, so ACP-AUTH-010 SKIPs. `authenticated` is never reported on a
    fresh connection and `not_required` never, so ACP-AUTH-011/012 SKIP."""
    result = _run_cli("gated_by_auth_with_status.py", k="authentication", auth_method="tck")
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-009") == "PASS", result.stdout
    assert statuses.get("ACP-AUTH-010") == "SKIPPED", result.stdout
    assert statuses.get("ACP-AUTH-011") == "SKIPPED", result.stdout
    assert statuses.get("ACP-AUTH-012") == "SKIPPED", result.stdout


def test_duplicate_status_updates_warn_auth_010_only():
    """`auth_status_duplicate_updates.py` sends the update for `authenticate` twice."""
    result = _run_cli("auth_status_duplicate_updates.py", auth_method="tck", cancel_prompt="__hang__")
    assert result.returncode == 0, result.stdout + result.stderr
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-010"}, result.stdout
    assert _table_statuses(result.stdout).get("ACP-AUTH-009") == "PASS", result.stdout


def test_distinct_status_updates_pass_auth_010():
    """`auth_status_updates_distinct.py` sends two different updates (after `initialize` and after
    `authenticate`)."""
    result = _run_cli("auth_status_updates_distinct.py", k="authentication", auth_method="tck")
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-010") == "PASS", result.stdout
    assert statuses.get("ACP-AUTH-009") == "PASS", result.stdout


def test_status_updates_need_an_authenticate_to_be_compared():
    """Without `--auth-method`, `auth_status_updates_distinct.py` shows one update only."""
    result = _run_cli("auth_status_updates_distinct.py", k="authentication")
    assert _table_statuses(result.stdout).get("ACP-AUTH-010") == "SKIPPED", result.stdout


def test_not_required_but_gated_warns_auth_011_only_within_its_scope():
    """`auth_not_required_but_gated.py` reports `not_required` but gates `session/new` with
    `-32000`. The same `-32000` makes the session-dependent tests SKIP with `AUTH-GATED:`, so the
    run is scoped to the authentication tests."""
    result = _run_cli("auth_not_required_but_gated.py", k="authentication")
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-011"}, result.stdout
    assert "session/new failed with -32000" in result.stdout, result.stdout


def test_not_required_status_lets_session_new_through():
    """`conforming_full.py` reports `not_required` and creates a session."""
    result = _run_cli("conforming_full.py", k="authentication")
    statuses = _table_statuses(result.stdout)
    assert statuses.get("ACP-AUTH-011") == "PASS", result.stdout
    assert statuses.get("ACP-AUTH-012") == "SKIPPED", result.stdout
    assert statuses.get("ACP-AUTH-009") == "SKIPPED", result.stdout


def test_authenticated_status_without_accounts_warns_auth_012_only():
    """`auth_authenticated_no_accounts.py` reports `authenticated` with `accounts: []`."""
    result = _run_cli("auth_authenticated_no_accounts.py")
    assert result.returncode == 0, result.stdout + result.stderr
    assert _output_fail_ids(result.stdout) == {"ACP-AUTH-012"}, result.stdout
    assert "no accounts" in result.stdout, result.stdout


_ADVISORY_SESSION_TESTS = "test_prompt_meta_field_is_accepted or test_full_exchange_has_no_unknown_root_keys"


def test_gated_by_auth_marks_mandatory_rows_but_not_advisory_rows(tmp_path):
    """`gated_by_auth.py` without `--auth-method`: the setup `session/new` of every session-dependent
    test answers `-32000`. The MANDATORY ACP-SESSION-001 SKIPs with `AUTH-GATED:` and blocks the verdict;
    the ADVISORY ACP-META-001 and ACP-SCHEMA-002 SKIP for the same reason without the marker."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth.py",
        k=f"test_session_new_succeeds_with_a_unique_session_id or {_ADVISORY_SESSION_TESTS}",
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id, marked in (("ACP-SESSION-001", True), ("ACP-META-001", False), ("ACP-SCHEMA-002", False)):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == marked, f"{req_id}: {message}"
        assert "-32000" in message and "--auth-method" in message, f"{req_id}: {message}"


def test_gated_by_auth_advisory_probe_skips_route_through_the_shared_helper(tmp_path):
    """`gated_by_auth.py` without `--auth-method`: ACP-ERROR-002 and ACP-META-002 send their own
    `session/new` (no shared setup helper) and get `-32000`. Both are ADVISORY, so they SKIP unmarked, with
    the `--auth-method` hint `skip_if_auth_required` gives, and the verdict stays unblocked."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth.py",
        k="test_invalid_params_yield_invalid_params_error or test_emitted_w3c_trace_meta_keys_are_well_formed",
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id in ("ACP-ERROR-002", "ACP-META-002"):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert "AUTH-GATED:" not in message, f"{req_id}: {message}"
        assert "session/new returned -32000" in message and "--auth-method" in message, f"{req_id}: {message}"
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]


def test_gated_by_auth_advisory_rows_alone_do_not_block_the_verdict(tmp_path):
    """The same run, scoped to the ADVISORY rows only: every one SKIPs on the setup `-32000`, and none
    carries the marker, so `blocked_by_auth` stays false."""
    report_path = tmp_path / "report.json"
    result = _run_cli("gated_by_auth.py", k=_ADVISORY_SESSION_TESTS, report_json=str(report_path))
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    assert {by_id[i]["status"] for i in ("ACP-META-001", "ACP-SCHEMA-002")} == {"SKIPPED"}, result.stdout
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]


def test_gated_by_auth_login_failure_in_an_advisory_row_does_not_block_the_verdict(tmp_path):
    """`gated_by_auth_login_never_answers.py` with `--auth-method`: the embedded login times out. The
    ADVISORY ACP-META-001 SKIPs with the login reason but without the marker, so the run is not blocked."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "gated_by_auth_login_never_answers.py",
        k="test_prompt_meta_field_is_accepted",
        auth_method="tck",
        report_json=str(report_path),
        startup_timeout="1",
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    assert by_id["ACP-META-001"]["status"] == "SKIPPED", result.stdout
    message = by_id["ACP-META-001"]["tests"][0]["message"]
    assert "AUTH-GATED:" not in message and "interactive" in message, message
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]


@pytest.mark.parametrize(
    ("tests", "marked"),
    [
        # a CAPABILITY row opens the shared subagents connection, an ADVISORY row replays its SKIP
        (
            ("test_child_session_traffic_follows_its_announcement", "test_child_task_is_not_a_user_message"),
            {"ACP-SUBAGENT-001": True, "ACP-SUBAGENT-011": False},
        ),
        # an ADVISORY row opens it, a CAPABILITY row replays its SKIP
        (
            ("test_child_task_is_not_a_user_message", "test_subagent_messages_validate_against_the_schema"),
            {"ACP-SUBAGENT-011": False, "ACP-SUBAGENT-015": True},
        ),
    ],
)
def test_gated_by_auth_shared_connection_skip_is_marked_per_row_not_per_opener(tests, marked, tmp_path):
    """`gated_by_auth.py` without `--auth-method`: the subagents connection's setup `session/new`
    answers `-32000` once, and every row on that connection re-raises the SKIP. Each row gets the
    `AUTH-GATED:` marker its own tier calls for, whichever row opened the connection, and a marked
    row sets `blocked_by_auth`."""
    report_path = tmp_path / "report.json"
    result = _run_cli("gated_by_auth.py", k=" or ".join(tests), report_json=str(report_path))
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id, is_marked in marked.items():
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == is_marked, f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]


def test_session_methods_require_auth_full_run_has_no_fail_and_marks_capability_skips(tmp_path):
    """A full (unscoped) run against `session_methods_require_auth.py` without `--auth-method`: the
    rows that need the gated `session/list`/`session/close`/`session/load`/`session/resume` SKIP
    instead of FAILing on the `-32000` (error.mdx:34). CAPABILITY rows carry `AUTH-GATED:`, ADVISORY
    ones do not, so the verdict is NOT CONFORMANT solely through `blocked_by_auth`, never through a
    FAIL."""
    report_path = tmp_path / "report.json"
    result = _run_cli("session_methods_require_auth.py", report_json=str(report_path))
    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert not fails, f"{fails}:\n{result.stdout}"
    report = json.loads(report_path.read_text())
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]
    assert report["verdict"]["conformant"] is False, report["verdict"]
    assert "blocked by authentication" in result.stdout, result.stdout
    by_id = {r["id"]: r for r in report["requirements"]}
    marked = (
        "ACP-LIST-001",
        "ACP-LIST-002",
        "ACP-LOAD-001",
        "ACP-LOAD-002",
        "ACP-RESUME-001",
        "ACP-RESUME-002",
        "ACP-CLOSE-001",
    )
    unmarked = ("ACP-LIST-003", "ACP-LOAD-003", "ACP-CLOSE-003")
    for req_id in (*marked, *unmarked):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = " ".join(test["message"] or "" for test in by_id[req_id]["tests"])
        assert "-32000" in message, f"{req_id}: {message}"
        assert ("AUTH-GATED:" in message) == (req_id in marked), f"{req_id}: {message}"

_GATED_GROUPS = [
    ("session/delete", "delete", ("ACP-DELETE-001", "ACP-DELETE-003"), ("ACP-DELETE-002",)),
    ("session/archive,session/unarchive", "archive", ("ACP-ARCHIVE-003", "ACP-ARCHIVE-005"), ()),
    ("session/set_mode", "mode", ("ACP-MODES-002",), ()),
    ("session/set_config_option", "config", ("ACP-CONFIG-002",), ()),
    ("session/fork", "fork", ("ACP-FORK-001", "ACP-CURSOR-003"), ("ACP-FORK-003",)),
    ("session/rewind", "rewind", ("ACP-REWIND-001", "ACP-REWIND-002"), ()),
    ("session/set_title", "title", ("ACP-TITLE-003",), ("ACP-TITLE-001",)),
    ("session/prompt", "prompt", ("ACP-PROMPT-001", "ACP-PROMPTCAP-001"), ("ACP-META-001", "ACP-ERROR-003")),
]
"""`(gated methods, -k scope, rows that SKIP with AUTH-GATED:, rows that SKIP without it)`."""


@pytest.mark.parametrize(("methods", "scope", "marked", "unmarked"), _GATED_GROUPS)
def test_gated_session_method_skips_instead_of_failing(monkeypatch, tmp_path, methods, scope, marked, unmarked):
    """`methods_require_auth_full.py` (`conforming_full.py` that answers the methods in
    `TCK_FIXTURE_GATED_METHODS` with `-32000`), run without `--auth-method` on the tests that probe
    them: no row FAILs, the named CAPABILITY/MANDATORY rows SKIP with `AUTH-GATED:` and the ADVISORY
    ones without it, and `blocked_by_auth` is set."""
    monkeypatch.setenv("TCK_FIXTURE_GATED_METHODS", methods)
    report_path = tmp_path / "report.json"
    result = _run_cli(
        "methods_require_auth_full.py", k=scope, cancel_prompt="__hang__", report_json=str(report_path)
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    fails = sorted(req_id for req_id, req in by_id.items() if req["status"] == "FAIL")
    assert not fails, f"{fails}:\n{result.stdout}"
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]
    for req_id in (*marked, *unmarked):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = " ".join(test["message"] or "" for test in by_id[req_id]["tests"])
        assert "-32000" in message, f"{req_id}: {message}"
        assert ("AUTH-GATED:" in message) == (req_id in marked), f"{req_id}: {message}"
