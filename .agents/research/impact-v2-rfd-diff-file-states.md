# Impact: v2 tracked RFD `docs/rfds/v2/diff-file-states.mdx` (3ea94133 -> 6cfd016a), full audit

**Sources checked:** agent-client-protocol (checkout `agent-client-protocol-2`) @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (main HEAD, 2026-12-11; base `3ea94133`). Read: the whole RFD at target and its diff; `docs/docs.json` at both revisions (stage); `docs/protocol/v2/draft/tool-calls.mdx:626-759` at target (Diffs section) and base `:613-624`; `schema/v2/schema.unstable.json` `$defs` `Diff`, `DiffChange`, `DiffPathChange`, `DiffPathPairChange`, `DiffPatch`, `DiffPatchFormat`, `DiffFileType` at target. TCK: `src/tck/v2/requirements.py` (ACP-PATCH-213/214/215, ACP-ENUM-201), `spec-tracker/maps/v2.toml:751-754`, `src/tck/v2/validation.py:32-38`, vendored `src/tck/v2/schema/schema.unstable.json` (`Diff.changes`). Related doc audit: `.agents/research/impact-v2-tool-calls.md`. Reference SDKs not consulted: every rule is explicit in the docs/schema.
**Confidence:** high. The RFD is short. Every agent rule it states is also in the v2 draft docs and schema. Nothing in the TCK cites it.

## Answer

- **Stage:** Draft at base (`docs/docs.json` "Draft > v2" group, base `:208-210`). **Preview** at target: group "Preview" > "v2" (`docs/docs.json:225-241` @ 6cfd016a), and RFD `:215` "2026-11-20: Moved to Preview with the other v2 RFDs."
- **Content change in range:** one new rule, RFD `:73` "Agents MUST include at least one entry in `changes`." (+ revision history `:215-216`). All other RFD line numbers are unchanged.
- **Rules stated only in the RFD: 0.** Every agent-binding rule in the RFD is also stated in `tool-calls.mdx` and/or the schema. Docs govern, so the tier cap does not apply.
- **Rows/ledger entries citing this RFD: 0.** `grep -rn "diff-file"` over `src/`, `spec-tracker/`, `docs/`, `tests/` returns nothing. **No `(Preview RFD)` relabel is needed.**
- Counts: unchanged 6 (all docs-backed and covered), new 0 (the one new rule is covered by schema validation; see the decision below), new ledger 0, removed 0, retier 0, citation changes 0 (nothing cites the RFD).
- **Decision (shared with tool-calls D4, not new):** the new `changes` minimum. Recommend no new row. After the re-vendor, `minItems: 1` makes ACP-PROMPT-002 / ACP-PERM-201 FAIL an empty `changes`. Optionally, ACP-PATCH-213 can add RFD `:73 (Preview RFD)` as secondary context. I recommend against it, because the docs state the rule fully.
- **Doc/RFD conflicts: none.** The docs are a strict superset of the RFD (details under Discrepancies).

## Rule-by-rule audit (agent-binding rules in the RFD at target)

| # | RFD rule (target line) | Also in v2 docs/schema? (primary citation) | Covering row / ledger | Classification |
|---|---|---|---|---|
| R1 | `:73` "Agents MUST include at least one entry in `changes`." (**new in range**) | Yes. `tool-calls.mdx:631` "Agents **MUST** include at least one entry in `changes`."; schema `#/$defs/Diff/properties/changes` `minItems: 1`, description "Agents MUST include at least one entry." (both new in range) | Schema validation: ACP-PROMPT-002 (every `session/update` validates) and ACP-PERM-201 (`subject.toolCall.content`), once the re-vendor brings in `minItems` (the vendored schema has no `minItems` on `Diff.changes` today). `validation.py:37-38` does not honour `x-deserialize-skip-invalid-items`, which does not matter here: an empty array violates `minItems` directly. | unchanged in TCK terms. Docs-backed MANDATORY-level MUST, already reached via schema. Same as tool-calls D4. |
| R2 | `:73-75` "`patch`, when present, ... MUST be consistent with `changes`." | Yes. `tool-calls.mdx:631-633` "...**MUST** be consistent with `changes`: it describes only those paths and operations."; schema `#/$defs/Diff` description | ACP-PATCH-214 (path half: every patch path equals a `changes` `path`/`oldPath`) | unchanged. Operation half: see Open questions (pre-existing, docs-stated, not RFD-only). |
| R3 | `:79-81` every `git_patch` path MUST be absolute, incl. `rename from/to`, `copy from/to`, and MUST NOT carry an `a/`/`b/` prefix | Yes. `tool-calls.mdx:670-673`; schema `#/$defs/DiffPatchFormat` (`git_patch` branch description) | ACP-PATCH-214 | unchanged |
| R4 | `:82-84` otherwise paths follow Git: `/dev/null` for the missing side, Git quoting (no keyword) | Yes. `tool-calls.mdx:673-676` (adds: once unquoted, the path is the same native absolute string as the matching `changes` entry); schema `DiffPatchFormat` | ACP-PATCH-214 (unquotes, accepts `/dev/null`) | unchanged (no keyword; already part of the row's test) |
| R5 | `:84-85` "Surrounding commit metadata and email envelopes MUST NOT be included." | Yes. `tool-calls.mdx:677`; schema `DiffPatchFormat` | ACP-PATCH-215 | unchanged |
| R6 | `:85` "Agents SHOULD provide `patch` whenever feasible." (restated `:146`) | Yes. `tool-calls.mdx:633-634,664-665`; schema `Diff`/`Diff.patch` descriptions | Ledger `v2.toml:751-754` ("Agents SHOULD provide a diff's `patch` whenever feasible", not decidable). The tool-calls unit remaps it to `:633,634,664`. | unchanged. Reason still valid; it does not rest on a TCK choice. |
| R7 | `:115-116` `add`/`delete`/`modify` use `path`; `move`/`copy` use `oldPath` and `path`; "All paths in protocol payloads are absolute." | Yes. `tool-calls.mdx:631` ("affected absolute paths"), `:704-710` (`oldPath` "Required for `move` and `copy`"); schema `DiffPathChange.required = [path]`, `DiffPathPairChange.required = [oldPath, path]` | Required fields: ACP-PROMPT-002 / ACP-PERM-201 (schema). Absoluteness: ACP-PATCH-213 (`AbsolutePath` is a bare string). | unchanged |

Statements in the RFD that are **not agent rules** (no row or ledger needed):

- `:77` "The patch format should be `git_patch`": lowercase design prose, not an RFC 2119 keyword. The docs `:669` call `git_patch` "the only ACP-defined value" and allow custom `_` formats (`:678`, judged by ACP-ENUM-201).
- `:107-113`, `:118-126`: the operation and file-type sets. "should describe ... when known" and "should carry a MIME type when known" are lowercase design prose. The docs `:712-720` make both fields plainly "Optional", and the schema says omitted/`null` = unknown. Custom operations/file types MUST begin with `_` (docs `:699-700`, `:714-715`), which ACP-ENUM-201 already covers.
- `:85-86`, `:104-105`: clients MUST handle an omitted or `null` patch; omitted equals `null`. These are client-side or semantic (schema `anyOf` with null).
- `:149`: preserve custom/future operations where the receiver can safely do so. This is an implementation-plan item for receivers (in practice clients; docs `:700-701` "Clients show an operation they don't recognize generically").
- `:156-211` (FAQ): informative. `:202-204` "Text modifications should normally use `patch`" is lowercase and is covered by the R6 ledger entry. `:174-178` (the `git diff --src-prefix` recipe) is guidance and matches docs `:680-684`.

## Stage-label refresh

None. No `requirements.py` row and no `v2.toml` ledger entry cites `docs/rfds/v2/diff-file-states.mdx` at any stage. None of the other `rfds/v2/*` pages is cited in either file either (grep `rfds/v2` returns nothing).

## Test impact

None from this unit. The R1 effect (an empty `changes` FAILs schema validation after the re-vendor) is already listed in the tool-calls report's Test impact (D4): check that no conforming v2 fixture emits `"changes": []`.

## Discrepancies

None between the RFD and the docs/schema. The docs are a strict superset of the RFD. They add the following, and none of it contradicts the RFD:

- path uniqueness across `changes`, and a move/copy plus edit as a single entry (`tool-calls.mdx:638-639`; enforced by ACP-PATCH-213);
- "it describes only those paths and operations" as the meaning of "consistent" (`:633`);
- native path strings, including Windows paths with `\`, and quoting applied to the full path (`:676`, `:684`);
- custom patch formats/operations/file types MUST begin with `_`, and clients treat an unknown format as an omitted patch (`:678`, `:699-701`, `:714-715`);
- `fileType`/`mimeType` describe the file *after* the operation (for `delete`, the deleted file) (`:712-720`). The RFD `:118-126` does not say which side.

The RFD and the docs/schema agree word for word on the new R1 MUST (RFD `:73`, `tool-calls.mdx:631`, schema `Diff.changes`).

## Open questions

- **Operation half of "consistent with `changes`" (pre-existing, docs-stated; route to the tool-calls owner/orchestrator, not a spec-update change):** `tool-calls.mdx:633` "it describes only those paths and operations". ACP-PATCH-214 judges only paths. A `git_patch` section whose Git headers state a different operation than its `changes` entry is judged by no row or ledger entry. Two examples: `new file mode` / `deleted file mode` / `rename from` against a `modify` entry, or `rename from/to` against a `copy` entry. The tool-calls report maps `:631-633` to PATCH-213/214/215 without separating this half. A passive check is feasible, as an extension of ACP-PATCH-214 or a new CAPABILITY `capabilities.session` row. So is a ledger entry if header-to-operation mapping is judged too fuzzy (Git `similarity index` / copy detection). This is not caused by this range: the base text `:615-617` already said it.
