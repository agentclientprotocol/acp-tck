# Impact: v1 `docs/protocol/v1/draft/session-delete.mdx` (diff mode)

**Checked:** agent-client-protocol-2 @ 6cfd016aa671 (base 3ea94133bb4e). Confidence: high (two-line doc diff, schema defs for delete byte-identical across the range).

## Answer

No registry or ledger change needed. Counts: unchanged 3 rows (`ACP-DELETE-001`, `-002`, `-003`), citation-only 0 (line numbers did not shift), changed text/tier/gate 0, removed 0, new 0, new non-requirement 0.

The doc diff is two single-line edits, with no line shifts, so every `path:line` citation stays correct:

- `:8` (intro): link `/protocol/v1/initialization` -> `/protocol/v1/draft/initialization`. Editorial.
- `:88` (Semantics): "Agents may implement soft delete or hard delete" -> "Agents **MAY** implement soft delete or hard delete". RFC 2119 keyword sweep. It is an explicit MAY with a storage-design statement ("ACP only specifies the user-facing session-list behavior") that is unobservable from the client. No row cites `:88`, and none should be added.

No user decision is needed. Nothing under this doc is retiered.

## Rules in the doc at target (classification)

Doc: `docs/protocol/v1/draft/session-delete.mdx`; lines are the same at base and target.

| Line | Rule (quote) | Tier in spec | Registry / ledger | Class |
|---|---|---|---|---|
| 8, 35, 52 | Clients MUST complete initialization and verify `sessionCapabilities.delete` before calling; "omitted or `null` ... Clients **MUST NOT** attempt to call `session/delete`" | client MUST / MUST NOT, gate | Client-side obligation. The gate is `ACP-DELETE-001/003`'s `capability` field, which means the TCK does not call `session/delete` when the capability is absent. Not a row. | unchanged |
| 52 | `{}` means the method is supported | capability marker | Registry `capability="agentCapabilities.sessionCapabilities.delete"` | unchanged |
| 56-81 (`:69-81` cited) | `session/delete` with `sessionId` succeeds with an empty result `{}` | agent behavior, capability-conditional | `ACP-DELETE-001` (CAPABILITY) | unchanged |
| 85 | "Deleted sessions no longer appear in future `session/list` results." | statement of fact, capability-conditional | `ACP-DELETE-003` (CAPABILITY, also needs `list`; SKIPs without it) | unchanged |
| 86 | "Deleting an already-deleted session, or a session that never existed, **SHOULD** succeed silently." | SHOULD | `ACP-DELETE-002` (ADVISORY, `capability=None`; the test is gated, see below) | unchanged |
| 87 | "Clients **SHOULD** treat a `-32002` response to `session/delete` as a successful delete." | client SHOULD | Not a row. Folded into `ACP-DELETE-001/003` text ("a `-32002` answer counts as a successful delete"). | unchanged |
| 88 | "Agents **MAY** implement soft delete or hard delete." | MAY (was lowercase "may") | none | unchanged in effect (keyword capitalised only; unobservable, so no row and no ledger entry) |
| 89 | `session/load` on a deleted session is implementation-defined | MAY/impl-defined | none | unchanged |
| 90 | Deleting an active session is implementation-defined | impl-defined | cited by `ACP-DELETE-001/003`; the test closes the session first when `close` is advertised | unchanged |

Citations that touch this doc, all at the right lines for the target:

- `src/tck/v1/requirements.py:518` (`ACP-DELETE-001`): `session-delete.mdx:69-81,85,87,90` plus schema `DeleteSessionRequest/Response`.
- `src/tck/v1/requirements.py:531` (`ACP-DELETE-002`): `session-delete.mdx:86`.
- `src/tck/v1/requirements.py:544` (`ACP-DELETE-003`): `session-delete.mdx:85,87,90`.
- `src/tck/v1/conformance/test_session_capabilities.py:259,262,295,346` and `tests/fixtures/agents/v1/delete_answers_not_found.py:6`: comments citing `:90` and `:87`. They are still correct.
- `spec-tracker/maps/v1.toml`: no entry cites `session-delete` (grep for "delete" and "session-delete" found nothing). No ledger entry is affected.

## Dependent core and linked docs (checked)

- `initialization.mdx:441-445` (`delete` capability: "Omitted or `null` both mean ... does not advertise support. Supplying an empty object means ... supports"): unchanged in range, consistent with `session-delete.mdx:52`.
- `overview.mdx:121-125` lists `session/delete` as a stable method (new in range, with "requires `agentCapabilities.sessionCapabilities.delete`"). This is documentation of the existing method, with no new rule.
- `error.mdx:55` (unchanged in range): "Closing or deleting a session that does not exist still succeeds." It reads as a plain statement, while `session-delete.mdx:86` says SHOULD. This pre-dates the range (`error.mdx:55` is unchanged), and the tier of `ACP-DELETE-002` (ADVISORY) matches the stricter doc sentence's keyword. `ACP-CLOSE-003` cites `error.mdx:55` as well and is also ADVISORY. Same treatment, so there is no change.
- Schema `DeleteSessionRequest`, `DeleteSessionResponse`, `SessionDeleteCapabilities` in `schema/v1/schema.unstable.json`: byte-identical at base and target (compared the `$defs`). No shape or nullability change.
- Completed RFD `docs/rfds/session-delete.mdx`: unchanged in range, stage Completed (`docs/docs.json:265` area). It says the same about soft or hard delete, with a lowercase "may". The docs govern. The RFD is not tracked and is not cited by any row.

## Test impact

None. No tests, fixtures, or CLI expectations change. If the spec re-vendor requires a "last verified spec revision" bump, that is handled by the re-vendor slice and not by this doc.

## Discrepancies

None new. One pre-existing item: `error.mdx:55` states that deleting a nonexistent session "still succeeds" without a keyword, while `session-delete.mdx:86` says SHOULD. The registry follows the SHOULD (ADVISORY). Not changed by this range.

## Open questions

None for this unit.
