"""Meta-tests over `tck.v2.requirements.REGISTRY`: shape invariants, plus a two-way check against
every `@pytest.mark.requirement(...)` used under `src/tck/v2/conformance/` (import the modules
and inspect `pytestmark` directly -- no grep). Mirrors `tests/v1/test_registry.py`.

See `tck.v2.requirements`'s module docstring for the id convention, and `ACP-CLOSE-002`'s row
text for why it reuses `ACP-CANCEL-208`'s test instead of adding a second probe.
"""

from __future__ import annotations

import importlib
import json
import pkgutil
import re
from pathlib import Path
from typing import Any

import pytest

from tck.common.requirements import Tier
from tck.v2.protocol import SCHEMA_DIR, SCHEMA_REVISION
from tck.v2 import requirements as req_module
from tck.v2.requirements import REGISTRY

_ID_PATTERN = re.compile(r"^ACP-[A-Z]+(?:-[A-Z]+)*-\d{3}$")
_SPEC_REVISION_PATTERN = re.compile(r"@ [0-9a-f]{40}$")


def test_ids_are_unique_and_well_formed():
    ids = list(REGISTRY)
    assert len(ids) == len(set(ids)), "duplicate requirement ids in REGISTRY"
    for req_id, requirement in REGISTRY.items():
        assert req_id == requirement.id
        assert _ID_PATTERN.match(req_id), f"{req_id!r} does not match ACP-<AREA>-<NNN>"


def test_registry_has_exactly_the_expected_requirements():
    """Notable non-obvious ids: `ACP-PATCH-202` and the re-worded `ACP-PROMPT-001` are
    deliberately not registered -- duplicates of `ACP-PROMPT-201`/`ACP-PROMPT-203` and
    `ACP-STATE-203` respectively. `ACP-AUTH-004` is CAPABILITY-tier with an inferred gate -- v2
    has no logout capability marker. See `tck.v2.requirements`'s module docstring
    for the full id-namespacing rationale."""
    assert set(REGISTRY) == {
        "ACP-INIT-001",
        "ACP-INIT-003",
        "ACP-INIT-201",
        "ACP-INIT-202",
        "ACP-INIT-004",
        "ACP-INIT-204",
        "ACP-INIT-205",
        "ACP-INIT-206",
        "ACP-INIT-207",
        "ACP-INIT-208",
        "ACP-ERROR-005",
        "ACP-INIT-210",
        "ACP-INIT-211",
        "ACP-INIT-212",
        "ACP-INIT-213",
        "ACP-INIT-214",
        "ACP-SCHEMA-001",
        "ACP-SESSION-001",
        "ACP-SESSION-002",
        "ACP-PROMPT-002",
        "ACP-SUBAGENT-001",
        "ACP-SUBAGENT-002",
        "ACP-SUBAGENT-003",
        "ACP-SUBAGENT-004",
        "ACP-SUBAGENT-005",
        "ACP-SUBAGENT-006",
        "ACP-SUBAGENT-007",
        "ACP-SUBAGENT-008",
        "ACP-SUBAGENT-009",
        "ACP-SUBAGENT-011",
        "ACP-SUBAGENT-012",
        "ACP-SUBAGENT-013",
        "ACP-SUBAGENT-014",
        "ACP-SUBAGENT-016",
        "ACP-SUBAGENT-017",
        "ACP-SUBAGENT-201",
        "ACP-SUBAGENT-202",
        "ACP-SUBAGENT-203",
        "ACP-SUBAGENT-204",
        "ACP-SUBAGENT-205",
        "ACP-SUBAGENT-206",
        "ACP-SUBAGENT-207",
        "ACP-SUBAGENT-018",
        "ACP-SUBAGENT-019",
        "ACP-PROMPT-201",
        "ACP-PROMPT-203",
        "ACP-STATE-201",
        "ACP-STATE-202",
        "ACP-STATE-203",
        "ACP-PROMPTCAP-001",
        "ACP-PROMPTCAP-002",
        "ACP-PROMPTCAP-003",
        "ACP-PROMPT-003",
        "ACP-PROMPT-207",
        "ACP-PROMPT-209",
        "ACP-PROMPT-211",
        "ACP-PROMPT-212",
        "ACP-PROMPT-213",
        "ACP-PROMPT-214",
        "ACP-PROMPT-215",
        "ACP-PROMPT-216",
        "ACP-PROMPT-217",
        "ACP-PROMPT-218",
        "ACP-PROMPT-219",
        "ACP-PROMPTCAP-201",
        "ACP-PROMPTCAP-202",
        "ACP-PROMPT-220",
        "ACP-STATE-204",
        "ACP-STATE-205",
        "ACP-STATE-206",
        "ACP-STATE-207",
        "ACP-STATE-208",
        "ACP-STATE-209",
        "ACP-STATE-210",
        "ACP-STATE-211",
        "ACP-PERM-201",
        "ACP-PERM-202",
        "ACP-PERM-203",
        "ACP-PERM-001",
        "ACP-PERM-002",
        "ACP-PERM-204",
        "ACP-PERM-205",
        "ACP-PERM-206",
        "ACP-CLIENTCAP-003",
        "ACP-CLIENTCAP-008",
        "ACP-CLIENTCAP-202",
        "ACP-CLIENTCAP-203",
        "ACP-CLIENTCAP-010",
        "ACP-CLIENTCAP-011",
        "ACP-SUGGEST-001",
        "ACP-SUGGEST-002",
        "ACP-SUGGEST-003",
        "ACP-SUGGEST-004",
        "ACP-CURSOR-001",
        "ACP-CURSOR-002",
        "ACP-CURSOR-003",
        "ACP-CURSOR-004",
        "ACP-REWIND-001",
        "ACP-REWIND-002",
        "ACP-REWIND-003",
        "ACP-REWIND-004",
        "ACP-QUOTA-001",
        "ACP-QUOTA-003",
        "ACP-STATUS-001",
        "ACP-OPTIONS-001",
        "ACP-OPTIONS-002",
        "ACP-OPTIONS-003",
        "ACP-OPTIONS-004",
        "ACP-OPTIONS-005",
        "ACP-OPTIONS-006",
        "ACP-OPTIONS-007",
        "ACP-OPTIONS-008",
        "ACP-OPTIONS-009",
        "ACP-OPTIONS-010",
        "ACP-OPTIONS-011",
        "ACP-OPTIONS-012",
        "ACP-OPTIONS-201",
        "ACP-INFO-CONCURRENT-201",
        "ACP-INFO-BACKGROUND-201",
        "ACP-INFO-BACKGROUND-202",
        "ACP-TRANSPORT-001",
        "ACP-TRANSPORT-002",
        "ACP-TRANSPORT-203",
        "ACP-JSONRPC-001",
        "ACP-JSONRPC-002",
        "ACP-JSONRPC-003",
        "ACP-JSONRPC-004",
        "ACP-JSONRPC-005",
        "ACP-JSONRPC-202",
        "ACP-JSONRPC-203",
        "ACP-BATCH-209",
        "ACP-CANCEL-001",
        "ACP-CANCEL-002",
        "ACP-CANCEL-203",
        "ACP-CANCEL-204",
        "ACP-CANCEL-205",
        "ACP-CANCEL-206",
        "ACP-CANCEL-207",
        "ACP-CANCEL-208",
        "ACP-CANCEL-209",
        "ACP-JSONRPC-006",
        "ACP-CANCEL-211",
        "ACP-JSONRPC-007",
        "ACP-CANCEL-213",
        "ACP-CANCEL-214",
        "ACP-CANCEL-215",
        "ACP-CANCEL-216",
        "ACP-CANCEL-217",
        "ACP-INFO-CANCEL-201",
        "ACP-SESSION-203",
        "ACP-SESSION-204",
        "ACP-SESSION-206",
        "ACP-SESSION-207",
        "ACP-SESSION-208",
        "ACP-SESSION-209",
        "ACP-SESSION-210",
        "ACP-RESUME-001",
        "ACP-RESUME-202",
        "ACP-RESUME-002",
        "ACP-RESUME-204",
        "ACP-RESUME-205",
        "ACP-RESUME-206",
        "ACP-RESUME-207",
        "ACP-RESUME-208",
        "ACP-RESUME-209",
        "ACP-RESUME-210",
        "ACP-RESUME-212",
        "ACP-RESUME-213",
        "ACP-RESUME-214",
        "ACP-RESUME-216",
        "ACP-RESUME-217",
        "ACP-RESUME-218",
        "ACP-RESUME-219",
        "ACP-RESUME-220",
        "ACP-RESUME-221",
        "ACP-RESUME-222",
        "ACP-RESUME-223",
        "ACP-RESUME-224",
        "ACP-RESUME-225",
        "ACP-RESUME-226",
        "ACP-LIST-001",
        "ACP-LIST-002",
        "ACP-LIST-203",
        "ACP-LIST-204",
        "ACP-LIST-205",
        "ACP-LIST-003",
        "ACP-LIST-005",
        "ACP-LIST-004",
        "ACP-LIST-207",
        "ACP-LIST-208",
        "ACP-LIST-209",
        "ACP-LIST-210",
        "ACP-CLOSE-001",
        "ACP-CLOSE-002",
        "ACP-CLOSE-203",
        "ACP-CLOSE-204",
        "ACP-CLOSE-205",
        "ACP-CLOSE-206",
        "ACP-CLOSE-003",
        "ACP-TITLE-001",
        "ACP-TITLE-002",
        "ACP-TITLE-003",
        "ACP-TITLE-004",
        "ACP-TITLE-005",
        "ACP-TITLE-006",
        "ACP-TITLE-007",
        "ACP-TITLE-201",
        "ACP-DELETE-001",
        "ACP-DELETE-003",
        "ACP-DELETE-002",
        "ACP-DELETE-204",
        "ACP-DELETE-205",
        "ACP-ARCHIVE-002",
        "ACP-ARCHIVE-003",
        "ACP-ARCHIVE-004",
        "ACP-ARCHIVE-005",
        "ACP-ARCHIVE-006",
        "ACP-ARCHIVE-201",
        "ACP-ADDDIRS-001",
        "ACP-ADDDIRS-202",
        "ACP-ADDDIRS-203",
        "ACP-ADDDIRS-204",
        "ACP-FORK-005",
        "ACP-FORK-006",
        "ACP-FORK-007",
        "ACP-FORK-001",
        "ACP-FORK-002",
        "ACP-FORK-003",
        "ACP-FORK-204",
        "ACP-FORK-205",
        "ACP-FORK-206",
        "ACP-SYSPROMPT-001",
        "ACP-SYSPROMPT-202",
        "ACP-SYSPROMPT-002",
        "ACP-SYSPROMPT-003",
        "ACP-MCP-201",
        "ACP-MCP-202",
        "ACP-MCP-203",
        "ACP-MCP-204",
        "ACP-MCP-205",
        "ACP-SESSION-006",
        "ACP-CONFIG-201",
        "ACP-CONFIG-002",
        "ACP-CONFIG-203",
        "ACP-CONFIG-001",
        "ACP-CONFIG-206",
        "ACP-CONFIG-207",
        "ACP-CONFIG-208",
        "ACP-CONFIG-209",
        "ACP-CONFIG-210",
        "ACP-CONFIG-211",
        "ACP-CONFIG-212",
        "ACP-CONFIG-213",
        "ACP-CONFIG-214",
        "ACP-CONFIG-215",
        "ACP-CONFIG-216",
        "ACP-COMMANDS-201",
        "ACP-COMMANDS-202",
        "ACP-AUTH-001",
        "ACP-AUTH-002",
        "ACP-AUTH-004",
        "ACP-AUTH-003",
        "ACP-AUTH-005",
        "ACP-AUTH-206",
        "ACP-AUTH-006",
        "ACP-AUTH-213",
        "ACP-AUTH-208",
        "ACP-AUTH-007",
        "ACP-AUTH-008",
        "ACP-AUTH-210",
        "ACP-AUTH-211",
        "ACP-AUTH-009",
        "ACP-AUTH-010",
        "ACP-AUTH-011",
        "ACP-AUTH-012",
        "ACP-AUTH-212",
        "ACP-PATCH-201",
        "ACP-PATCH-203",
        "ACP-PATCH-204",
        "ACP-PATCH-205",
        "ACP-PLAN-003",
        "ACP-PATCH-206",
        "ACP-PATCH-207",
        "ACP-PATCH-208",
        "ACP-PATCH-209",
        "ACP-PATCH-210",
        "ACP-PATCH-211",
        "ACP-PATCH-212",
        "ACP-PATCH-213",
        "ACP-PATCH-214",
        "ACP-PATCH-215",
        "ACP-PATCH-216",
        "ACP-PATCH-217",
        "ACP-CONTENT-201",
        "ACP-CONTENT-202",
        "ACP-TOOLCANCEL-201",
        "ACP-TOOLCANCEL-202",
        "ACP-TOOLCANCEL-203",
        "ACP-TOOLCANCEL-204",
        "ACP-TOOLCANCEL-205",
        "ACP-TOOLCANCEL-206",
        "ACP-TOOLCANCEL-207",
        "ACP-TOOLCANCEL-208",
        "ACP-TOOLCANCEL-209",
        "ACP-TOOLCANCEL-210",
        "ACP-TOOLCANCEL-211",
        "ACP-TOOLCANCEL-212",
        "ACP-TERMCANCEL-201",
        "ACP-TERMCANCEL-202",
        "ACP-TERMCANCEL-203",
        "ACP-TERMCANCEL-204",
        "ACP-TERMCANCEL-205",
        "ACP-TERMCANCEL-206",
        "ACP-TERMCANCEL-207",
        "ACP-TERMCANCEL-208",
        "ACP-TERMCANCEL-209",
        "ACP-TERMCANCEL-210",
        "ACP-TERMCANCEL-211",
        "ACP-TERMCANCEL-212",
        "ACP-ENUM-201",
        "ACP-ENUM-203",
        "ACP-ENUM-204",
        "ACP-META-001",
        "ACP-META-201",
        "ACP-META-002",
        "ACP-META-204",
        "ACP-EXT-001",
        "ACP-EXT-002",
        "ACP-EXT-202",
        "ACP-EXT-203",
        "ACP-EXT-204",
        "ACP-ERROR-001",
        "ACP-ERROR-003",
        "ACP-ERROR-004",
        "ACP-ERROR-006",
        "ACP-ERROR-008",
        "ACP-ERROR-204",
        "ACP-SHUTDOWN-001",
        "ACP-SCHEMA-002",
        "ACP-STDERR-001",
        "ACP-INFO-PARSE-001",
        "ACP-INFO-INVALIDREQ-001",
    }


def test_advisory_tier_is_exactly_these_ids():
    """Pins the ADVISORY set: without this, the registry meta-tests would only check shape
    invariants and never actual tier membership, so a re-tiering mistake could silently regress
    without any test catching it."""
    assert {req.id for req in REGISTRY.values() if req.tier is Tier.ADVISORY} == {
        "ACP-AUTH-005",
        "ACP-AUTH-213",
        "ACP-AUTH-210",
        "ACP-AUTH-211",
        "ACP-AUTH-009",
        "ACP-AUTH-010",
        "ACP-AUTH-011",
        "ACP-AUTH-012",
        "ACP-AUTH-212",
        "ACP-QUOTA-003",
        "ACP-PERM-206",
        "ACP-ADDDIRS-204",
        "ACP-BATCH-209",
        "ACP-SUBAGENT-011",
        "ACP-SUBAGENT-012",
        "ACP-SUBAGENT-013",
        "ACP-SUBAGENT-014",
        "ACP-SUBAGENT-201",
        "ACP-SUBAGENT-207",
        "ACP-SUBAGENT-018",
        "ACP-CLOSE-204",
        "ACP-CLOSE-003",
        "ACP-CONFIG-211",
        "ACP-CONFIG-212",
        "ACP-CONFIG-213",
        "ACP-DELETE-002",
        "ACP-ENUM-204",
        "ACP-ERROR-001",
        "ACP-ERROR-008",
        "ACP-ERROR-204",
        "ACP-EXT-002",
        "ACP-EXT-202",
        "ACP-EXT-203",
        "ACP-JSONRPC-005",
        "ACP-JSONRPC-203",
        "ACP-META-001",
        "ACP-META-201",
        "ACP-META-204",
        "ACP-MCP-201",
        "ACP-MCP-202",
        "ACP-MCP-204",
        "ACP-MCP-205",
        "ACP-SESSION-006",
        "ACP-PATCH-208",
        "ACP-PATCH-209",
        "ACP-PATCH-211",
        "ACP-PATCH-212",
        "ACP-PATCH-216",
        "ACP-CONTENT-201",
        "ACP-CONTENT-202",
        "ACP-TOOLCANCEL-205",
        "ACP-TERMCANCEL-205",
        "ACP-TOOLCANCEL-207",
        "ACP-TERMCANCEL-207",
        "ACP-TOOLCANCEL-209",
        "ACP-TERMCANCEL-209",
        "ACP-TOOLCANCEL-211",
        "ACP-TERMCANCEL-211",
        "ACP-RESUME-214",
        "ACP-RESUME-216",
        "ACP-SCHEMA-002",
        "ACP-SESSION-206",
        "ACP-SESSION-207",
        "ACP-SESSION-209",
        "ACP-LIST-207",
        "ACP-LIST-208",
        "ACP-LIST-209",
        "ACP-LIST-210",
        "ACP-TITLE-002",
        "ACP-TITLE-006",
        "ACP-TITLE-007",
        "ACP-TITLE-201",
        "ACP-SHUTDOWN-001",
        "ACP-STATE-209",
        "ACP-STATE-210",
        "ACP-STATE-211",
        "ACP-STATE-204",
        "ACP-SUGGEST-004",
        "ACP-RESUME-222",
        "ACP-PROMPT-216",
        "ACP-PROMPT-220",
        "ACP-CURSOR-004",
        "ACP-FORK-005",
        "ACP-OPTIONS-007",
        "ACP-OPTIONS-008",
        "ACP-OPTIONS-009",
    }


def test_informational_tier_is_exactly_these_ids():
    """Pins the INFORMATIONAL set -- see `test_advisory_tier_is_exactly_these_ids` above.
    `ACP-CANCEL-204` is here (not ADVISORY): it is always SKIPped, never PASS/FAIL, so it belongs
    in the record-only tier."""
    assert {req.id for req in REGISTRY.values() if req.tier is Tier.INFORMATIONAL} == {
        "ACP-CANCEL-204",
        "ACP-INFO-BACKGROUND-201",
        "ACP-INFO-BACKGROUND-202",
        "ACP-INFO-CANCEL-201",
        "ACP-INFO-CONCURRENT-201",
        "ACP-INFO-INVALIDREQ-001",
        "ACP-INFO-PARSE-001",
        "ACP-OPTIONS-010",
        "ACP-OPTIONS-201",
        "ACP-STDERR-001",
    }


def test_capability_field_set_iff_capability_tier():
    for requirement in REGISTRY.values():
        if requirement.tier is Tier.CAPABILITY:
            assert requirement.capability, f"{requirement.id} is CAPABILITY but has no capability path"
        else:
            assert requirement.capability is None, (
                f"{requirement.id} is tier {requirement.tier.value}, not CAPABILITY, but has "
                f"capability={requirement.capability!r}"
            )


def test_text_and_citation_are_non_empty():
    for requirement in REGISTRY.values():
        assert requirement.text.strip(), f"{requirement.id} has empty text"
        assert requirement.citation.strip(), f"{requirement.id} has empty citation"


def test_citation_mentions_a_spec_revision_hash():
    for requirement in REGISTRY.values():
        assert _SPEC_REVISION_PATTERN.search(requirement.citation), (
            f"{requirement.id}'s citation does not end in '@ <40-hex-char spec revision>': "
            f"{requirement.citation!r}"
        )
        assert SCHEMA_REVISION in requirement.citation, (
            f"{requirement.id}'s citation is not pinned to tck.v2.protocol.SCHEMA_REVISION: "
            f"{requirement.citation!r}"
        )


def test_get_raises_helpful_key_error_for_unknown_id():
    with pytest.raises(KeyError, match="not a registered requirement id"):
        req_module.get("ACP-NOPE-999")


def test_get_returns_the_registered_requirement():
    any_id = next(iter(REGISTRY))
    assert req_module.get(any_id) is REGISTRY[any_id]


def _requirement_ids_used_in_conformance_tests() -> set[str]:
    import tck.v2.conformance as conformance_pkg

    used: set[str] = set()
    for module_info in pkgutil.iter_modules(conformance_pkg.__path__, conformance_pkg.__name__ + "."):
        leaf_name = module_info.name.rsplit(".", 1)[-1]
        if not leaf_name.startswith("test_"):
            continue
        module = importlib.import_module(module_info.name)
        for name, obj in vars(module).items():
            if not name.startswith("test_") or not callable(obj):
                continue
            for mark in getattr(obj, "pytestmark", []):
                if mark.name == "requirement":
                    used.update(mark.args)
    return used


def test_every_requirement_marker_id_exists_in_the_registry():
    used_ids = _requirement_ids_used_in_conformance_tests()
    unknown = used_ids - set(REGISTRY)
    assert not unknown, f"@pytest.mark.requirement id(s) not in REGISTRY: {sorted(unknown)}"


def test_every_registry_id_is_referenced_by_at_least_one_test():
    used_ids = _requirement_ids_used_in_conformance_tests()
    missing = set(REGISTRY) - used_ids
    assert not missing, f"REGISTRY id(s) with no @pytest.mark.requirement anywhere: {sorted(missing)}"


def test_cli_selftest_tier_sets_match_the_registry():
    """v2 twin of `tests/v1/test_registry.py::test_cli_selftest_tier_sets_match_the_registry`:
    `tests/v2/cli/_expectations.py` hand-maintains `_MANDATORY_IDS`/`_CAPABILITY_IDS`, which must
    mirror `REGISTRY`'s own `Tier` field exactly -- otherwise a tier misclassification could go
    unnoticed."""
    from .cli import _expectations

    by_tier: dict[Tier, set[str]] = {tier: set() for tier in Tier}
    for req_id, requirement in REGISTRY.items():
        by_tier[requirement.tier].add(req_id)

    assert _expectations._MANDATORY_IDS == by_tier[Tier.MANDATORY], (
        _expectations._MANDATORY_IDS ^ by_tier[Tier.MANDATORY]
    )
    assert _expectations._CAPABILITY_IDS == by_tier[Tier.CAPABILITY], (
        _expectations._CAPABILITY_IDS ^ by_tier[Tier.CAPABILITY]
    )


# --- schema citations ------------------------------------------------------------------------

# A pointer counts when its file is `schema/v2/schema.unstable.json` or a bare
# `schema.unstable.json`; pointers into another version's schema are skipped.
_POINTER_PATTERN = re.compile(r"(?:\bschema/(v\d+)/)?schema\.unstable\.json#(/[^\s`'\"),;]*)")


def _schema_pointers(text: str) -> list[str]:
    return [
        pointer.rstrip(".")
        for cited_version, pointer in _POINTER_PATTERN.findall(text)
        if cited_version in ("", "v2")
    ]


def _resolve_pointer(document: Any, pointer: str) -> Any:
    """RFC 6901 resolution; raises `KeyError`/`IndexError`/`ValueError` if it does not resolve."""
    node = document
    for raw in pointer.split("/")[1:]:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict):
            node = node[token]
        elif isinstance(node, list):
            if not token.isdigit() or (token != "0" and token.startswith("0")):
                raise ValueError(f"bad array index {token!r}")
            node = node[int(token)]
        else:
            raise KeyError(token)
    return node


_REPO_ROOT = Path(__file__).resolve().parents[2]
_V2_SOURCE_DIRS = (
    _REPO_ROOT / "src" / "tck" / "v2",
    _REPO_ROOT / "tests" / "v2",
    _REPO_ROOT / "tests" / "fixtures" / "agents" / "v2",
)
# Any mention of the stable file names; `schema.unstable.json` does not match.
_STABLE_NAME_PATTERN = re.compile(r"\b(?:schema|meta)\.json\b")


def _v2_source_files() -> list[Path]:
    this_file = Path(__file__).resolve()
    return sorted(
        path
        for root in _V2_SOURCE_DIRS
        for path in root.rglob("*.py")
        if path.resolve() != this_file and "__pycache__" not in path.parts
    )


def _schema_pointers_by_source() -> dict[str, list[str]]:
    sources = {
        f"{req_id} citation": requirement.citation for req_id, requirement in REGISTRY.items()
    }
    for path in _v2_source_files():
        sources[str(path.relative_to(_REPO_ROOT))] = path.read_text()
    return {name: _schema_pointers(text) for name, text in sources.items()}


def _unresolved_pointers(pointers_by_source: dict[str, list[str]], schema: Any) -> list[str]:
    bad = []
    for source, pointers in pointers_by_source.items():
        for pointer in pointers:
            try:
                _resolve_pointer(schema, pointer)
            except (KeyError, IndexError, ValueError):
                bad.append(f"{source}: {pointer}")
    return bad


def test_schema_citation_pointers_resolve_in_the_vendored_schema():
    schema = json.loads((SCHEMA_DIR / "schema.unstable.json").read_text())
    pointers_by_source = _schema_pointers_by_source()
    assert sum(len(v) for v in pointers_by_source.values()) > 50, "pointer extraction found too few"
    assert not _unresolved_pointers(pointers_by_source, schema)


# A root `anyOf`/`oneOf`/`allOf` index names a branch by position, so a schema refresh that
# reorders or inserts a branch silently repoints the citation (as happened to
# the transport and batch rows' `#/anyOf/3/items`). Cite the `$defs` name instead.
_POSITIONAL_ROOT_POINTER = re.compile(r"^/(?:anyOf|oneOf|allOf)/\d")


def _positional_root_pointers(pointers_by_source: dict[str, list[str]]) -> list[str]:
    return [
        f"{source}: {pointer}"
        for source, pointers in pointers_by_source.items()
        for pointer in pointers
        if _POSITIONAL_ROOT_POINTER.match(pointer)
    ]


def test_no_citation_pointer_names_a_root_branch_by_position():
    assert not _positional_root_pointers(_schema_pointers_by_source())


def test_positional_root_pointer_is_reported():
    pointers = {
        "x": ["/anyOf/3/items", "/oneOf/0", "/$defs/RequestPermissionOutcome/anyOf/2", "/anyOf", "/$defs/RequestId"]
    }
    assert _positional_root_pointers(pointers) == ["x: /anyOf/3/items", "x: /oneOf/0"]


def test_unresolvable_pointer_is_reported():
    schema = json.loads((SCHEMA_DIR / "schema.unstable.json").read_text())
    broken = {
        "x": ["/$defs/IdleStateUpdate", "/$defs/NoSuchDef", "/$defs/IdleStateUpdate/anyOf/99"]
    }
    assert _unresolved_pointers(broken, schema) == [
        "x: /$defs/NoSuchDef",
        "x: /$defs/IdleStateUpdate/anyOf/99",
    ]


def test_no_v2_source_mentions_the_stable_schema_files():
    offenders = [
        str(path.relative_to(_REPO_ROOT))
        for path in _v2_source_files()
        if _STABLE_NAME_PATTERN.search(path.read_text())
    ]
    assert not offenders, f"v2 files mention stable schema.json/meta.json: {offenders}"
    for requirement in REGISTRY.values():
        assert not _STABLE_NAME_PATTERN.search(requirement.citation), requirement.id


# Prose citations point at the draft doc tree, matching the draft schema.
_NON_DRAFT_DOCS_PATTERN = re.compile(r"docs/protocol/v2/(?!draft/)")


def test_no_v2_source_cites_the_non_draft_docs_tree():
    offenders = [
        str(path.relative_to(_REPO_ROOT))
        for path in _v2_source_files()
        if _NON_DRAFT_DOCS_PATTERN.search(path.read_text())
    ]
    assert not offenders, f"v2 files cite docs/protocol/v2/ outside draft/: {offenders}"
    for requirement in REGISTRY.values():
        assert not _NON_DRAFT_DOCS_PATTERN.search(requirement.citation), requirement.id
        assert not _NON_DRAFT_DOCS_PATTERN.search(requirement.text), requirement.id


def _tests_with_marker(name: str) -> dict[str, list[Any]]:
    import tck.v2.conformance as conformance_pkg

    found: dict[str, list[Any]] = {}
    for module_info in pkgutil.iter_modules(conformance_pkg.__path__, conformance_pkg.__name__ + "."):
        if not module_info.name.rsplit(".", 1)[-1].startswith("test_"):
            continue
        module = importlib.import_module(module_info.name)
        for test_name, obj in vars(module).items():
            if test_name.startswith("test_") and callable(obj):
                for mark in getattr(obj, "pytestmark", []):
                    if mark.name == name:
                        found.setdefault(test_name, []).append(mark)
    return found


def test_every_logout_test_carries_the_revokes_marker_and_nothing_else_does():
    """Logout takes credentials away from later tests, so it must be ordered last; only tests
    that revoke something other tests rely on carry `revokes`."""
    logout_tests = {
        test_name
        for test_name, marks in _tests_with_marker("requirement").items()
        if {"ACP-AUTH-004", "ACP-AUTH-211"} & {req_id for mark in marks for req_id in mark.args}
    }
    assert logout_tests, "no test is bound to ACP-AUTH-004"
    revoking = _tests_with_marker("revokes")
    assert set(revoking) == logout_tests
    for marks in revoking.values():
        assert [(m.args, bool(m.kwargs.get("reason"))) for m in marks] == [(("auth",), True)]
