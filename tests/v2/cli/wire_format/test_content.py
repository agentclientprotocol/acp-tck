"""End-to-end CLI tests for the rows of `src/tck/v2/conformance/test_content.py`: each runs fixture
agents through `acp-tck` and checks the summary table."""

from __future__ import annotations

from .._runner import FIXTURES_DIR_V2, _fails_for, _run_cli, _table_statuses

_CONTENT_K = "test_content"


def test_icon_sizes_malformed_fails_content_201_only():
    """`icon_sizes_malformed.py` lists an icon `sizes` entry of `"large"`: the ADVISORY
    `ACP-CONTENT-201` FAILs alone (the block is schema-valid), so the verdict stays CONFORMANT in
    the whole suite; `ACP-CONTENT-202` SKIPs, having no `lastModified` to judge."""
    fails, statuses, out = _fails_for("icon_sizes_malformed.py", _CONTENT_K)
    assert fails == {"ACP-CONTENT-201"}, out
    assert "'large'" in out, out
    assert statuses["ACP-CONTENT-202"] == "SKIPPED", out


def test_last_modified_not_iso_fails_content_202_only():
    fails, statuses, out = _fails_for("last_modified_not_iso.py", _CONTENT_K)
    assert fails == {"ACP-CONTENT-202"}, out
    assert "'yesterday'" in out, out
    assert statuses["ACP-CONTENT-201"] == "SKIPPED", out


def test_emits_content_hints_passes_both_rows_and_enum_201():
    """Positive control: well-formed icon `sizes` and `lastModified` are really observed, so both
    rows PASS rather than SKIP; the `light` theme and `user` audience keep `ACP-ENUM-201` PASSing."""
    result = _run_cli(
        FIXTURES_DIR_V2, "emits_content_hints.py", protocol_version=2, k=f"{_CONTENT_K} or test_enums"
    )
    statuses = _table_statuses(result.stdout)
    assert {r for r, s in statuses.items() if s == "FAIL"} == set(), result.stdout
    for req_id in ("ACP-CONTENT-201", "ACP-CONTENT-202", "ACP-ENUM-201"):
        assert statuses[req_id] == "PASS", f"{req_id}:\n{result.stdout}"


def test_conforming_agent_skips_both_content_rows():
    """`conforming.py` sends no icon `sizes` and no `lastModified`."""
    _fails, statuses, out = _fails_for("conforming.py", _CONTENT_K)
    assert statuses["ACP-CONTENT-201"] == "SKIPPED", out
    assert statuses["ACP-CONTENT-202"] == "SKIPPED", out
