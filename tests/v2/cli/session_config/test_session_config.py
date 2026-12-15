"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_session_config.py`: each runs
fixture agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

import json

from .._runner import FIXTURES_DIR_V2, _fails, _fails_for, _full_run, _recorded, _run_cli, _table_statuses


def test_conforming_options_pass_non_vacuously_and_conforming_skips():
    """`conforming_full.py` advertises `options` and `mcp.stdio`, so ACP-OPTIONS-001/002/003/009/012 PASS
    (009 reconnects on one connection), and ACP-CONFIG-001/210, ACP-COMMANDS-201 and ACP-CLIENTCAP-203
    stay PASS with the `session/options` result judged; `conforming.py` advertises nothing and SKIPs
    the five ACP-OPTIONS rows."""
    scope = "test_session_options or test_session_config or test_slash_commands or test_client_capabilities"
    full = _table_statuses(_run_cli(FIXTURES_DIR_V2, "conforming_full.py", protocol_version=2, k=scope).stdout)
    assert [full[f"ACP-OPTIONS-{n:03}"] for n in (1, 2, 3, 9, 12)] == ["PASS"] * 5, full
    for req_id in ("ACP-CONFIG-001", "ACP-CONFIG-210", "ACP-COMMANDS-201", "ACP-CLIENTCAP-203"):
        assert full[req_id] == "PASS", full
    plain = _table_statuses(_run_cli(FIXTURES_DIR_V2, "conforming.py", protocol_version=2, k=scope).stdout)
    assert {plain[f"ACP-OPTIONS-{n:03}"] for n in (1, 2, 3, 9, 12)} == {"SKIPPED"}, plain


def test_config_set_omits_changed_option_fails_config_002_only():
    """`config_set_omits_changed_option.py` advertises two independent `configOptions` entries
    but `session/set_config_option` replies with a list missing the option it just changed --
    FAILs exactly `ACP-CONFIG-002` within its `-k` scope. `ACP-CONFIG-001`/`201`/`203`/`206` are unaffected."""
    result = _run_cli(
        FIXTURES_DIR_V2, "config_set_omits_changed_option.py", protocol_version=2, k="session_config"
    )
    assert result.returncode != 0

    statuses = _table_statuses(result.stdout)
    fails = {req_id for req_id, status in statuses.items() if status == "FAIL"}
    assert fails == {"ACP-CONFIG-002"}, result.stdout
    for req_id in ("ACP-CONFIG-201", "ACP-CONFIG-203", "ACP-CONFIG-001", "ACP-CONFIG-206"):
        assert statuses.get(req_id) == "PASS", f"{req_id}: {result.stdout}"
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout


_CONFIG_K = "session_config"
_CONFIG_RULE_IDS = {
    f"ACP-CONFIG-{n}"
    for n in ("001", "002", "201", "203", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216")
}


def _config_fixture_run(fixture: str, k: str = _CONFIG_K) -> tuple[set[str], dict[str, str], str]:
    fails, statuses, out = _fails_for(fixture, k)
    return fails, statuses, out


def test_config_set_unknown_id_accepted_fails_config_207_only():
    """The fixture answers an unadvertised `configId` with success (FAILs exactly
    `ACP-CONFIG-207` within `-k session_config`); it has one option, so `ACP-CONFIG-209` has
    nothing to observe through and SKIPs."""
    fails, statuses, out = _config_fixture_run("config_set_unknown_id_accepted.py")
    assert fails == {"ACP-CONFIG-207"}, out
    assert statuses.get("ACP-CONFIG-208") == "PASS", out
    assert statuses.get("ACP-CONFIG-209") == "SKIPPED", out


def test_config_set_invalid_value_wrong_code_fails_config_208_only():
    """One option only, so `ACP-CONFIG-209` has nothing to observe through and SKIPs rather
    than passing vacuously."""
    fails, statuses, out = _config_fixture_run("config_set_invalid_value_wrong_code.py")
    assert fails == {"ACP-CONFIG-208"}, out
    assert statuses.get("ACP-CONFIG-207") == "PASS", out
    assert statuses.get("ACP-CONFIG-209") == "SKIPPED", out


def test_config_set_invalid_value_mutates_fails_config_209_only():
    fails, statuses, out = _config_fixture_run("config_set_invalid_value_mutates.py")
    assert fails == {"ACP-CONFIG-209"}, out
    assert statuses.get("ACP-CONFIG-207") == "PASS", out
    assert statuses.get("ACP-CONFIG-208") == "PASS", out


def test_config_duplicate_select_values_fails_config_210_only():
    fails, statuses, out = _config_fixture_run("config_duplicate_select_values.py")
    assert fails == {"ACP-CONFIG-210"}, out
    assert statuses.get("ACP-CONFIG-201") == "PASS", out
    assert statuses.get("ACP-CONFIG-001") == "PASS", out


def test_config_set_no_update_notification_fails_config_211_only():
    """No update at all, so there is nothing for `ACP-CONFIG-212` to order: it SKIPs."""
    fails, statuses, out = _config_fixture_run("config_set_no_update_notification.py")
    assert fails == {"ACP-CONFIG-211"}, out
    assert statuses.get("ACP-CONFIG-212") == "SKIPPED", out


def test_config_update_after_response_fails_config_212_only():
    fails, statuses, out = _config_fixture_run("config_update_after_response.py")
    assert fails == {"ACP-CONFIG-212"}, out
    assert statuses.get("ACP-CONFIG-211") == "PASS", out


def test_conforming_full_passes_every_config_rule():
    """`conforming_full.py` advertises a select and a boolean option, so every config rule PASSes.
    It asks for permission in every turn, so the turn `ACP-CONFIG-216` changes an option during is
    still in flight when the request goes out."""
    result = _run_cli(
        FIXTURES_DIR_V2, "conforming_full.py", protocol_version=2, k=_CONFIG_K
    )
    statuses = _table_statuses(result.stdout)
    for req_id in _CONFIG_RULE_IDS:
        assert statuses.get(req_id) == "PASS", f"{req_id}: {result.stdout}"


def test_conforming_agent_without_config_options_skips_the_new_config_rows():
    """`conforming.py` advertises no `configOptions`: the rows judging them SKIP, never FAIL."""
    statuses = _table_statuses(
        _run_cli(FIXTURES_DIR_V2, "conforming.py", protocol_version=2, k=_CONFIG_K).stdout
    )
    for req_id in ("ACP-CONFIG-213", "ACP-CONFIG-214", "ACP-CONFIG-215", "ACP-CONFIG-216"):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}: {statuses}"


def test_config_duplicate_config_id_fails_config_214_only():
    fails, statuses, out = _config_fixture_run("config_duplicate_config_id.py")
    assert fails == {"ACP-CONFIG-214"}, out
    assert statuses.get("ACP-CONFIG-201") == "PASS", out
    assert statuses.get("ACP-CONFIG-210") == "PASS", out


def test_config_duplicate_group_id_fails_config_214_only():
    """Every value is distinct, so `ACP-CONFIG-210` PASSes; the shape is schema-valid."""
    fails, statuses, out = _config_fixture_run("config_duplicate_group_id.py")
    assert fails == {"ACP-CONFIG-214"}, out
    assert statuses.get("ACP-CONFIG-201") == "PASS", out
    assert statuses.get("ACP-CONFIG-210") == "PASS", out


def test_config_custom_type_unprefixed_fails_config_215_only():
    """The schema's open `other` branch accepts `slider`, so `ACP-CONFIG-201` PASSes, and the
    open-enum row `ACP-ENUM-201` does not scan option types (`-k` adds `test_enums` to prove it)."""
    fails, statuses, out = _config_fixture_run("config_custom_type_unprefixed.py", "session_config or test_enums")
    assert fails == {"ACP-CONFIG-215"}, out
    assert statuses.get("ACP-CONFIG-201") == "PASS", out
    assert statuses.get("ACP-ENUM-201") == "PASS", out


def test_config_set_string_boolean_accepted_fails_config_208_only():
    fails, statuses, out = _config_fixture_run("config_set_string_boolean_accepted.py")
    assert fails == {"ACP-CONFIG-208"}, out
    assert statuses.get("ACP-CONFIG-207") == "PASS", out
    assert statuses.get("ACP-CONFIG-209") == "PASS", out


def test_config_set_retry_differs_is_an_advisory_finding_only():
    """`ACP-CONFIG-213` is ADVISORY: its FAIL leaves a full run CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "config_set_retry_differs.py", protocol_version=2)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CONFORMANT" in result.stdout, result.stdout
    assert _fails(_table_statuses(result.stdout)) == {"ACP-CONFIG-213"}, result.stdout


def test_config_set_during_turn_passes_config_216_non_vacuously(tmp_path):
    """`config_set_during_turn.py` holds the TCK's mid-turn prompt until the request is answered, so
    the response always lands mid-turn: every config row PASSes and the row records it."""
    statuses, by_id, out = _full_run("config_set_during_turn.py", tmp_path, k=_CONFIG_K, timeout="3")
    for req_id in _CONFIG_RULE_IDS:
        assert statuses.get(req_id) == "PASS", f"{req_id}: {out}"
    assert _recorded(by_id, "ACP-CONFIG-216") == {"acp_tck_config_set_answered_before_turn_end": "True"}


def test_config_set_rejected_during_turn_fails_config_216_only():
    """The set succeeds once the turn is over, so only `ACP-CONFIG-216` FAILs, and as a CAPABILITY
    row it makes the verdict NOT CONFORMANT."""
    result = _run_cli(FIXTURES_DIR_V2, "config_set_rejected_during_turn.py", protocol_version=2, timeout="3")
    assert result.returncode != 0
    assert "VERDICT: NOT CONFORMANT" in result.stdout, result.stdout
    assert _fails(_table_statuses(result.stdout)) == {"ACP-CONFIG-216"}, result.stdout


def test_config_set_requiring_auth_skips_216_with_the_marker_and_213_without(tmp_path):
    """`config_set_requires_auth.py` answers every set with `-32000`: the CAPABILITY row
    `ACP-CONFIG-216` SKIPs with `AUTH-GATED:` (it blocks the verdict), the ADVISORY row
    `ACP-CONFIG-213` without it."""
    report_path = tmp_path / "report.json"
    result = _run_cli(
        FIXTURES_DIR_V2, "config_set_requires_auth.py", protocol_version=2, k=_CONFIG_K, timeout="3",
        report_json=str(report_path),
    )
    statuses = _table_statuses(result.stdout)
    by_id = {r["id"]: r for r in json.loads(report_path.read_text())["requirements"]}
    for req_id, marked in (("ACP-CONFIG-213", False), ("ACP-CONFIG-216", True)):
        assert statuses.get(req_id) == "SKIPPED", f"{req_id}:\n{result.stdout}"
        message = by_id[req_id]["tests"][0]["message"]
        assert ("AUTH-GATED:" in message) == marked, f"{req_id}: {message}"
        assert "-32000" in message, f"{req_id}: {message}"
