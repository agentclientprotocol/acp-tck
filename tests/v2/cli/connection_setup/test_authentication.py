"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_authentication.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

import pytest

from .._runner import FIXTURES_DIR_V2, _run_cli, _table_statuses


def test_login_method_not_found_fails_auth_003_only():
    """`login_method_not_found.py` advertises `authMethods` but answers `auth/login` with
    `-32601`, which an agent advertising `authMethods` MUST NOT do."""
    result = _run_cli(
        FIXTURES_DIR_V2,
        "login_method_not_found.py",
        protocol_version=2,
        k="authentication",
        auth_method="tck",
    )
    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-003"}, result.stdout


def test_gated_by_auth_without_auth_method_is_blocked_by_auth():
    """`gated_by_auth.py` always errors `session/new` with `-32000` unless `auth/login` with
    methodId `"tck"` has already succeeded on the connection. Without `--auth-method`, every
    session-dependent test SKIPs with the `AUTH-GATED:` marker (via `skip_if_auth_gated()`),
    which forces `verdict.blocked_by_auth == true` and exit code 1 -- even though zero
    requirements actually FAILed; they were simply never exercised. Mirrors v1's
    `gated_by_auth.py` self-test."""
    result = _run_cli(FIXTURES_DIR_V2, "gated_by_auth.py", protocol_version=2)
    assert result.returncode != 0, result.stdout + result.stderr

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == set(), f"expected zero FAILs (the agent is merely never exercised): {result.stdout}"
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert "blocked by auth" in result.stdout.lower() or "auth-gated" in result.stdout.lower(), result.stdout


def test_login_that_never_answers_skips_auth_gated_and_blocks_the_verdict(tmp_path):
    """`gated_by_auth_login_never_answers.py` never answers `auth/login` (an interactive login
    that stays pending). `connected_agent`'s embedded login times out, which SKIPs with the
    `AUTH-GATED:` marker and a hint instead of FAILing, and blocks the verdict like any other
    auth gate. Mirrors v1's self-test."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth_login_never_answers.py",
        protocol_version=2,
        k="test_session_new_returns_unique_string_id",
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


def test_gated_by_auth_with_auth_method_is_conformant():
    """The same `gated_by_auth.py` fixture, run with `--auth-method tck`: `connected_agent`'s
    auto-login step (`_helpers.py`) authenticates before any session-dependent test ever calls
    `session/new`, so the gate never fires and the run is fully CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "gated_by_auth.py", protocol_version=2, auth_method="tck")
    assert result.returncode == 0, result.stdout + result.stderr

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == set(), result.stdout
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout


def test_terminal_auth_unadvertised_fails_auth_002_only():
    """`terminal_auth_unadvertised.py` advertises a `type: "terminal"` authMethods entry on every
    connection, including the default one that never advertises `capabilities.auth.terminal` --
    FAILs exactly `ACP-AUTH-002` within its `-k` scope. It has no `args`/`env` fields at all, so it cannot also trip
    `ACP-AUTH-006` (which only runs when a terminal entry actually appears on the dedicated
    terminal-capable connection -- and this fixture happens to also advertise it there, but with
    a well-formed descriptor)."""
    result = _run_cli(FIXTURES_DIR_V2, "terminal_auth_unadvertised.py", protocol_version=2, k="authentication")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-002"}, result.stdout
    for req_id in ("ACP-AUTH-001", "ACP-AUTH-206", "ACP-AUTH-006"):
        assert statuses.get(req_id) == "PASS", f"{req_id}: {result.stdout}"
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout


def test_duplicate_method_id_fails_auth_001_only():
    """`duplicate_method_id.py` advertises two `authMethods` entries sharing the same
    `methodId` -- FAILs exactly `ACP-AUTH-001` within its `-k` scope, which is MANDATORY (`authentication.mdx:54`), so
    the run is NOT CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "duplicate_method_id.py", protocol_version=2, k="authentication")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-001"}, result.stdout
    for req_id in ("ACP-AUTH-002", "ACP-AUTH-206"):
        assert statuses.get(req_id) == "PASS", f"{req_id}: {result.stdout}"
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout


def test_custom_auth_type_unprefixed_fails_auth_206_only():
    """`custom_auth_type_unprefixed.py` advertises an authMethods entry whose `type` is
    `"sso"` -- neither a defined value nor `_`-prefixed -- FAILs exactly `ACP-AUTH-206` within its `-k` scope
    (MANDATORY, new in v2)."""
    result = _run_cli(FIXTURES_DIR_V2, "custom_auth_type_unprefixed.py", protocol_version=2, k="authentication")
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-206"}, result.stdout
    for req_id in ("ACP-AUTH-001", "ACP-AUTH-002"):
        assert statuses.get(req_id) == "PASS", f"{req_id}: {result.stdout}"
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout


def test_advertises_auth_but_logout_errors_fails_auth_004_only_with_allow_logout():
    """`advertises_auth_but_logout_errors.py` implements `auth/login` normally but always errors
    on `auth/logout`. Run with `--auth-method tck --allow-logout` (both required to actually
    exercise `auth/logout` at all) -- FAILs exactly `ACP-AUTH-004` within its `-k` scope."""
    result = _run_cli(
        FIXTURES_DIR_V2,
        "advertises_auth_but_logout_errors.py",
        protocol_version=2,
        k="authentication",
        auth_method="tck",
        allow_logout=True,
    )
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-004"}, result.stdout
    assert statuses.get("ACP-AUTH-003") == "PASS", result.stdout
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout


def test_advertises_auth_but_logout_errors_skips_auth_004_without_allow_logout():
    """The same fixture, without `--allow-logout`: `auth/logout` is never called at all, so
    `ACP-AUTH-004` SKIPs (its documented, diagnosable reason) rather than FAILing. Scoped with
    `-k authentication`, so the exit code/overall verdict text are not asserted (scoping leaves
    other MANDATORY ids `NOT_TESTED`, which flips the verdict by design)."""
    result = _run_cli(
        FIXTURES_DIR_V2,
        "advertises_auth_but_logout_errors.py",
        protocol_version=2,
        k="authentication",
        auth_method="tck",
    )

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == set(), result.stdout
    assert statuses.get("ACP-AUTH-004") == "SKIPPED", result.stdout


def test_logout_not_idempotent_fails_auth_211_only():
    """`logout_not_idempotent.py` answers a second `auth/logout` (no authenticated state left)
    with an error. Run with `--auth-method tck --allow-logout`, only the ADVISORY `ACP-AUTH-211`
    FAILs; `ACP-AUTH-004` PASSes, since the TCK's login gives the first logout state to end. The
    second revoking test logs in again after the first one's logout and still works."""
    fails, statuses, out, _ = _auth_fixture_run(
        "logout_not_idempotent.py", auth_method="tck", allow_logout=True
    )
    assert fails == {"ACP-AUTH-211"}, out
    assert statuses.get("ACP-AUTH-004") == "PASS", out


def test_logout_not_idempotent_skips_logout_rows_without_a_tck_login():
    """Without `--auth-method` the fixture's first logout has no state to end and errors: the
    standalone path of `ACP-AUTH-004` SKIPs on any error but `-32601`, and `ACP-AUTH-211` SKIPs
    since the first logout did not succeed."""
    fails, statuses, out, _ = _auth_fixture_run("logout_not_idempotent.py", allow_logout=True)
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-004") == "SKIPPED", out
    assert statuses.get("ACP-AUTH-211") == "SKIPPED", out


def test_logout_method_not_found_fails_auth_004_standalone():
    """`-32601` on the standalone logout still FAILs `ACP-AUTH-004` (the MUST to implement it)."""
    fails, statuses, out, _ = _auth_fixture_run("logout_method_not_found.py", allow_logout=True)
    assert fails == {"ACP-AUTH-004"}, out
    assert statuses.get("ACP-AUTH-211") == "SKIPPED", out


def test_terminal_env_duplicate_names_warns_auth_213_only():
    """`terminal_env_duplicate_names.py` only advertises its `type: "terminal"` authMethods entry
    to a connection that itself advertises `capabilities.auth.terminal` -- so it never trips
    `ACP-AUTH-002` (the default connection sees no `authMethods` at all) -- but that entry's
    `env` array has two entries sharing the same `name`. Uniqueness is only a SHOULD
    (`authentication.mdx:208-209`, the last entry wins), so exactly the ADVISORY `ACP-AUTH-213`
    FAILs (a WARN) and the shape row `ACP-AUTH-006` PASSes; the verdict stays CONFORMANT.
    `ACP-AUTH-001`/`206` bind to `agent_initialize_result`, which connects with the default (no
    `auth.terminal`) capabilities, so they see no `authMethods` at all and SKIP rather than PASS."""
    result = _run_cli(FIXTURES_DIR_V2, "terminal_env_duplicate_names.py", protocol_version=2, k="authentication")

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-213"}, result.stdout
    assert statuses.get("ACP-AUTH-006") == "PASS", result.stdout
    assert statuses.get("ACP-AUTH-002") == "PASS", result.stdout
    for req_id in ("ACP-AUTH-001", "ACP-AUTH-206"):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}: {result.stdout}"


def test_terminal_env_duplicate_names_full_run_is_conformant_with_a_warning():
    """A full run (no `-k`): the only FAIL is the ADVISORY `ACP-AUTH-213`, so the verdict is
    CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "terminal_env_duplicate_names.py", protocol_version=2)
    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-213"}, result.stdout
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout


def _auth_fixture_run(fixture: str, **kwargs):
    """`-k authentication` run; returns `(fails, statuses, stdout, result)`."""
    result = _run_cli(FIXTURES_DIR_V2, fixture, protocol_version=2, k="authentication", **kwargs)
    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    return fails, statuses, result.stdout, result


def test_login_advertised_agent_method_invalid_params_fails_auth_003_only():
    """`login_advertised_agent_method_invalid_params.py` answers `-32602` to `auth/login` for its
    advertised `type: "agent"` method: FAILs exactly `ACP-AUTH-003` within its `-k` scope. An unadvertised id is still
    rejected `-32602`, so `ACP-AUTH-208`/`210` PASS."""
    fails, statuses, out, result = _auth_fixture_run(
        "login_advertised_agent_method_invalid_params.py", auth_method="tck"
    )
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-003"}, out
    assert "-32602" in out, out
    for req_id in ("ACP-AUTH-208", "ACP-AUTH-210"):
        assert statuses.get(req_id) == "PASS", f"{req_id}: {out}"


def test_login_accepts_unadvertised_method_fails_auth_208_only():
    """`login_accepts_unadvertised_method.py` answers `{}` for an unadvertised `methodId`: FAILs
    exactly `ACP-AUTH-208`; `ACP-AUTH-210` SKIPs (nothing was rejected, so no code to judge)."""
    fails, statuses, out, result = _auth_fixture_run("login_accepts_unadvertised_method.py")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-208"}, out
    assert statuses.get("ACP-AUTH-210") == "SKIPPED", out


def test_login_unadvertised_method_wrong_code_fails_auth_210_advisory_only():
    """`login_unadvertised_method_wrong_code.py` rejects the unadvertised id with `-32000`:
    `ACP-AUTH-208` PASSes, `ACP-AUTH-210` FAILs, and being ADVISORY it leaves the run's
    exit code at 0 apart from the scoping (`-k authentication` leaves MANDATORY ids unexercised),
    so only the per-id statuses are asserted."""
    fails, statuses, out, _result = _auth_fixture_run("login_unadvertised_method_wrong_code.py")
    assert fails == {"ACP-AUTH-210"}, out
    assert statuses.get("ACP-AUTH-208") == "PASS", out


def test_auth_status_auth_required_fails_auth_007_only():
    """`auth_status_auth_required.py` answers `auth/status` with `-32000`; with no `state` to judge,
    `ACP-AUTH-008` SKIPs."""
    fails, statuses, out, result = _auth_fixture_run("auth_status_auth_required.py")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-007"}, out
    assert statuses.get("ACP-AUTH-008") == "SKIPPED", out
    assert "-32000" in out, out


def test_auth_status_missing_state_fails_auth_007_only():
    fails, statuses, out, result = _auth_fixture_run("auth_status_missing_state.py")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-007"}, out
    assert statuses.get("ACP-AUTH-008") == "SKIPPED", out


def test_auth_status_unreserved_state_fails_auth_008_only():
    """`state: "logged_in"` is schema-valid (open enum, so `ACP-AUTH-007` PASSes) but neither
    defined nor `_`-prefixed."""
    fails, statuses, out, result = _auth_fixture_run("auth_status_unreserved_state.py")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-008"}, out
    assert statuses.get("ACP-AUTH-007") == "PASS", out
    assert "logged_in" in out, out


def test_auth_status_is_judged_unauthenticated_even_with_auth_method():
    """`gated_by_auth_with_status.py` is unauthenticated until `auth/login`: ACP-AUTH-007/008 PASS
    both without `--auth-method` and with `--auth-method tck`, whose login the first (unauthenticated)
    `auth/status` probe never performs. Scoped with `-k auth_status` to those tests only."""
    for auth_method in (None, "tck"):
        result = _run_cli(
            FIXTURES_DIR_V2,
            "gated_by_auth_with_status.py",
            protocol_version=2,
            k="auth_status",
            auth_method=auth_method,
        )
        statuses = _table_statuses(result.stdout)
        assert statuses.get("ACP-AUTH-007") == "PASS", result.stdout
        assert statuses.get("ACP-AUTH-008") == "PASS", result.stdout


def test_auth_status_errors_after_login_fails_auth_007_only():
    """`auth_status_errors_after_login.py` answers `auth/status` until `auth/login` succeeds, then
    rejects it with `-32000`. With `--auth-method tck` the post-login probe FAILs `ACP-AUTH-007`
    (the first probe passes); without a login that probe has nothing to run after, and the
    fixture's session probe passes."""
    fails, statuses, out, result = _auth_fixture_run("auth_status_errors_after_login.py", auth_method="tck")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-007"}, out
    assert "after auth/login" in out, out
    fails, statuses, out, _ = _auth_fixture_run("auth_status_errors_after_login.py")
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-007") == "PASS", out


def test_auth_status_rejects_after_session_fails_auth_007_only():
    """`auth_status_rejects_after_session.py` answers `auth/status` until a session exists, then
    rejects it with `-32000`: only the probe after `session/new` FAILs `ACP-AUTH-007`."""
    fails, _statuses, out, result = _auth_fixture_run("auth_status_rejects_after_session.py")
    assert result.returncode != 0
    assert fails == {"ACP-AUTH-007"}, out
    assert "after session/new" in out, out


def test_login_without_status_update_warns_auth_009_only():
    """`auth_status_no_update_after_login.py` changes its status on `auth/login` but never says so:
    an ADVISORY failure, so the full run stays CONFORMANT. Without `--auth-method` the row SKIPs."""
    result = _run_cli(
        FIXTURES_DIR_V2,
        "auth_status_no_update_after_login.py",
        protocol_version=2,
        auth_method="tck",
        cancel_prompt="__hang__",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    fails = {req_id for req_id, status in _table_statuses(result.stdout).items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-009"}, result.stdout
    assert "no auth/status_update carrying the new snapshot" in result.stdout, result.stdout
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout

    _fails, statuses, out, _ = _auth_fixture_run("auth_status_no_update_after_login.py")
    assert statuses.get("ACP-AUTH-009") == "SKIPPED", out


def test_login_with_status_update_passes_auth_009():
    """`gated_by_auth_with_status.py` reports `unauthenticated`, then sends the update after
    `auth/login`: ACP-AUTH-009 PASSes with `--auth-method tck` and SKIPs without it. One update
    only, so ACP-AUTH-010 SKIPs. `authenticated` is never reported on a fresh connection and
    `not_required` never, so ACP-AUTH-011/012 SKIP."""
    fails, statuses, out, _ = _auth_fixture_run("gated_by_auth_with_status.py", auth_method="tck")
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-009") == "PASS", out
    for req_id in ("ACP-AUTH-010", "ACP-AUTH-011", "ACP-AUTH-012"):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}: {out}"

    _fails, statuses, out, _ = _auth_fixture_run("gated_by_auth_with_status.py")
    assert statuses.get("ACP-AUTH-009") == "SKIPPED", out


def test_duplicate_status_updates_warn_auth_010_only():
    """`auth_status_duplicate_updates.py` sends the update for `auth/login` twice; the full run
    stays CONFORMANT (ADVISORY) and ACP-AUTH-009 still PASSes."""
    result = _run_cli(
        FIXTURES_DIR_V2,
        "auth_status_duplicate_updates.py",
        protocol_version=2,
        auth_method="tck",
        cancel_prompt="__hang__",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-AUTH-010"}, result.stdout
    assert statuses.get("ACP-AUTH-009") == "PASS", result.stdout


def test_distinct_status_updates_pass_auth_010():
    """`auth_status_updates_distinct.py` sends two different updates (after `initialize` and after
    `auth/login`): ACP-AUTH-010 PASSes with `--auth-method tck` and SKIPs without it (one update
    only, nothing to compare)."""
    fails, statuses, out, _ = _auth_fixture_run("auth_status_updates_distinct.py", auth_method="tck")
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-010") == "PASS", out
    assert statuses.get("ACP-AUTH-009") == "PASS", out

    _fails, statuses, out, _ = _auth_fixture_run("auth_status_updates_distinct.py")
    assert statuses.get("ACP-AUTH-010") == "SKIPPED", out


def test_not_required_but_gated_warns_auth_011_only_within_its_scope():
    """`auth_not_required_but_gated.py` reports `not_required` but gates `session/new` with
    `-32000`. The same `-32000` makes the session-dependent tests SKIP with `AUTH-GATED:`, so the
    run is scoped to the authentication tests."""
    fails, _statuses, out, _ = _auth_fixture_run("auth_not_required_but_gated.py")
    assert fails == {"ACP-AUTH-011"}, out
    assert "session/new failed with -32000" in out, out


def test_not_required_status_lets_session_new_through():
    """`conforming_full.py` reports `not_required` and creates a session: ACP-AUTH-011 PASSes.
    ACP-AUTH-009/012 SKIP (no `unauthenticated` start, never `authenticated` on a fresh
    connection), as does ACP-AUTH-010 (the one login update is nothing to compare)."""
    fails, statuses, out, _ = _auth_fixture_run("conforming_full.py", auth_method="tck")
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-011") == "PASS", out
    for req_id in ("ACP-AUTH-009", "ACP-AUTH-010", "ACP-AUTH-012"):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}: {out}"


def test_authenticated_status_without_accounts_warns_auth_012_only():
    """`auth_status_authenticated_no_accounts.py` reports `authenticated` with no `accounts`."""
    fails, statuses, out, _ = _auth_fixture_run("auth_status_authenticated_no_accounts.py")
    assert fails == {"ACP-AUTH-012"}, out
    assert "lists no accounts" in out, out
    assert statuses.get("ACP-AUTH-011") == "SKIPPED", out


def test_repeated_login_that_fails_warns_auth_212_only():
    """`auth_login_repeat_fails.py` answers a second `auth/login` with an error. Only
    ADVISORY ACP-AUTH-212 FAILs; without `--auth-method` it SKIPs."""
    fails, statuses, out, _ = _auth_fixture_run("auth_login_repeat_fails.py", auth_method="tck")
    assert fails == {"ACP-AUTH-212"}, out
    assert statuses.get("ACP-AUTH-003") == "PASS", out
    assert "did not return a result" in out, out

    fails, statuses, out, _ = _auth_fixture_run("auth_login_repeat_fails.py")
    assert fails == set(), out
    assert statuses.get("ACP-AUTH-212") == "SKIPPED", out


def test_repeated_login_that_changes_status_warns_auth_212_only():
    """`auth_login_repeat_changes_status.py` answers the repeat with a result but its
    `auth/status` snapshot differs afterwards."""
    fails, _statuses, out, _ = _auth_fixture_run("auth_login_repeat_changes_status.py", auth_method="tck")
    assert fails == {"ACP-AUTH-212"}, out
    assert "changed the auth/status snapshot" in out, out


def test_repeated_login_passes_auth_212_on_conforming_full():
    """`conforming_full.py` is idempotent: the repeat succeeds and the snapshot stays."""
    _fails, statuses, out, _ = _auth_fixture_run("conforming_full.py", auth_method="tck")
    assert statuses.get("ACP-AUTH-212") == "PASS", out


_ADVISORY_SESSION_TESTS = "test_meta_field_on_prompt_is_accepted or test_full_exchange_has_no_unknown_root_keys"


def test_gated_by_auth_marks_mandatory_rows_but_not_advisory_rows(tmp_path):
    """`gated_by_auth.py` without `--auth-method`: the setup `session/new` of every session-dependent
    test answers `-32000`. The CAPABILITY ACP-SESSION-001 SKIPs with `AUTH-GATED:` and blocks the verdict;
    the ADVISORY ACP-META-001 and ACP-SCHEMA-002 SKIP for the same reason without the marker."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth.py",
        protocol_version=2,
        k=f"test_session_new_returns_unique_string_id or {_ADVISORY_SESSION_TESTS}",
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


def test_gated_by_auth_advisory_rows_alone_do_not_block_the_verdict(tmp_path):
    """The same run, scoped to the ADVISORY rows only: every one SKIPs on the setup `-32000`, and none
    carries the marker, so `blocked_by_auth` stays false."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth.py",
        protocol_version=2,
        k=_ADVISORY_SESSION_TESTS,
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    assert {by_id[i]["status"] for i in ("ACP-META-001", "ACP-SCHEMA-002")} == {"SKIPPED"}, result.stdout
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]


def test_gated_by_auth_login_failure_in_an_advisory_row_does_not_block_the_verdict(tmp_path):
    """`gated_by_auth_login_never_answers.py` with `--auth-method`: the embedded login times out. The
    ADVISORY ACP-META-001 SKIPs with the login reason but without the marker, so the run is not blocked."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth_login_never_answers.py",
        protocol_version=2,
        k="test_meta_field_on_prompt_is_accepted",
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


def test_a_minus_32000_to_the_advisory_mcp_probe_alone_does_not_block_the_verdict(tmp_path):
    """`mcp_duplicate_names_requires_auth.py` answers `-32000` only to `session/new` with duplicate
    MCP server names, the request ACP-MCP-204 (ADVISORY) alone sends. The row SKIPs without
    `AUTH-GATED:` (before the tier rule it carried it and forced NOT CONFORMANT by itself)."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "mcp_duplicate_names_requires_auth.py",
        protocol_version=2,
        k="test_new_session_with_duplicate_mcp_server_names_is_rejected or test_session_new_returns_unique_string_id",
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    assert by_id["ACP-MCP-204"]["status"] == "SKIPPED", result.stdout
    message = by_id["ACP-MCP-204"]["tests"][0]["message"]
    assert "-32000" in message and "AUTH-GATED:" not in message, message
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]
    assert by_id["ACP-SESSION-001"]["status"] == "PASS", result.stdout


@pytest.mark.parametrize(
    ("tests", "marked"),
    [
        # a CAPABILITY row opens the shared subagents connection, an ADVISORY row replays its SKIP
        (
            ("test_child_session_traffic_follows_its_announcement", "test_child_task_is_not_a_user_message"),
            {"ACP-SUBAGENT-001": True, "ACP-SUBAGENT-011": False},
        ),
        # an ADVISORY row opens the shared item-controls turn, a CAPABILITY row replays its SKIP
        (
            ("test_final_tool_call_request_gets_invalid_params", "test_unknown_tool_call_request_is_rejected"),
            {"ACP-TOOLCANCEL-205": False, "ACP-TOOLCANCEL-206": True},
        ),
    ],
)
def test_gated_by_auth_shared_connection_skip_is_marked_per_row_not_per_opener(tests, marked, tmp_path):
    """`gated_by_auth.py` without `--auth-method`: the shared connection's setup `session/new`
    answers `-32000` once, and every row on that connection re-raises the SKIP. Each row gets the
    `AUTH-GATED:` marker its own tier calls for, whichever row opened the connection, and a marked
    row sets `blocked_by_auth`."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "gated_by_auth.py",
        protocol_version=2,
        k=" or ".join(tests),
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id, is_marked in marked.items():
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == is_marked, f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
    assert report["verdict"]["blocked_by_auth"] is True, report["verdict"]


def test_advisory_session_method_gated_by_auth_skips_unmarked_and_names_the_method(tmp_path):
    """`session_methods_require_auth.py` answers `session/list` and `session/close` with `-32000`. Their
    ADVISORY rows (ACP-LIST-210, ACP-CLOSE-003) SKIP with the hint, naming the method that was gated (not
    `session/new`) and without `AUTH-GATED:`, so the verdict is not blocked."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "session_methods_require_auth.py",
        protocol_version=2,
        k="test_list_sessions_most_recent_activity_first or test_close_unknown_session_succeeds",
        report_json=str(report_path),
    )
    report = json.loads(report_path.read_text())
    by_id = {r["id"]: r for r in report["requirements"]}
    for req_id, method in (("ACP-LIST-210", "session/list"), ("ACP-CLOSE-003", "session/close")):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert "AUTH-GATED:" not in message, f"{req_id}: {message}"
        assert f"{method} returned -32000" in message and "--auth-method" in message, f"{req_id}: {message}"
    assert report["verdict"]["blocked_by_auth"] is False, report["verdict"]


def test_session_methods_require_auth_full_run_has_no_fail_and_marks_capability_skips(tmp_path):
    """A full (unscoped) run against `session_methods_require_auth.py` without `--auth-method`: the
    rows that need the gated `session/list`/`session/close` SKIP instead of FAILing on the `-32000`
    (authentication.mdx:197). CAPABILITY rows carry `AUTH-GATED:`, ADVISORY ones do not, so the verdict
    is NOT CONFORMANT solely through `blocked_by_auth`, never through a FAIL."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2,
        "session_methods_require_auth.py",
        protocol_version=2,
        report_json=str(report_path),
    )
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
        "ACP-LIST-003",
        "ACP-LIST-203",
        "ACP-LIST-204",
        "ACP-LIST-205",
        "ACP-CLOSE-001",
        "ACP-CLOSE-002",
        "ACP-CLOSE-203",
    )
    unmarked = ("ACP-LIST-207", "ACP-LIST-210", "ACP-CLOSE-003")
    for req_id in (*marked, *unmarked):
        assert by_id[req_id]["status"] == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = " ".join(test["message"] or "" for test in by_id[req_id]["tests"])
        assert "-32000" in message, f"{req_id}: {message}"
        assert ("AUTH-GATED:" in message) == (req_id in marked), f"{req_id}: {message}"

_GATED_GROUPS = [
    ("session/delete", "delete", ("ACP-DELETE-001", "ACP-DELETE-003", "ACP-DELETE-204"), ("ACP-DELETE-002",)),
    ("session/archive,session/unarchive", "archive", ("ACP-ARCHIVE-003", "ACP-ARCHIVE-201"), ()),
    ("session/resume", "resume", ("ACP-RESUME-001", "ACP-RESUME-202"), ("ACP-RESUME-216",)),
    ("session/fork", "fork", ("ACP-FORK-001", "ACP-FORK-003", "ACP-CURSOR-003"), ()),
    ("session/rewind", "rewind", ("ACP-REWIND-001", "ACP-REWIND-002"), ()),
    ("session/set_config_option", "config", ("ACP-CONFIG-002", "ACP-CONFIG-207"), ("ACP-CONFIG-211",)),
    ("tool_call/cancel", "tool_call", ("ACP-TOOLCANCEL-201", "ACP-TOOLCANCEL-212"), ("ACP-TOOLCANCEL-207",)),
    ("terminal/cancel", "terminal", ("ACP-TERMCANCEL-201", "ACP-TERMCANCEL-212"), ("ACP-TERMCANCEL-207",)),
    ("session/prompt", "prompt", ("ACP-PROMPT-201", "ACP-PROMPTCAP-001", "ACP-ERROR-003"), ("ACP-META-001",)),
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
        FIXTURES_DIR_V2,
        "methods_require_auth_full.py",
        protocol_version=2,
        k=scope,
        cancel_prompt="__hang__",
        report_json=str(report_path),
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
