# Impact: v1 `docs/protocol/v1/draft/session-titles.mdx` (new page), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (checkout `agent-client-protocol-2`, read-only; base 3ea94133); acp-rust-sdk @ dd927ca4 (2026-12-14); acp-python-sdk @ 9770e8bf (2026-12-14); acp-tck working tree on `spec-update-6cfd016`.
**Confidence:** high for the rule inventory and citations; medium for two tier calls (keyword-less sentences) and for the `data.sessionId` reading, both flagged as decisions.

## Answer

The page is new and stable (docs.json: `protocol/v1/session-titles` under "Protocol > v1"; `rfds/session-set-title` under "Completed"). Every rule on it is classified below. The gate is a real `initialize` marker, `agentCapabilities.sessionCapabilities.title` (session-titles.mdx:32-49; stable `schema/v1/schema.json#/$defs/SessionCapabilities`). The docs state all the rules, so the RFD tier cap does not apply. The Completed RFD is secondary context only.

| Category | Count | Items |
|---|---|---|
| unchanged | 0 | the page is new |
| citation-only | 0 | |
| changed | 1 ledger | v1.toml:604-607 set_title entry: its "Deferred unstable" reason and Draft RFD citation are stale. Delete it, or narrow it if TITLE-006 is declined. |
| removed | 0 | |
| new requirement | 5 recommended + 2 optional | ACP-TITLE-001 (unknown session, `-32002`), 002 (`""`, `-32602`), 003 (an inactive existing session is not answered `-32002`), 004 (success result shape, CAPABILITY), 005 (`session/list` reports the stored title, CAPABILITY). Optional: 006 (no generated title replaces a set title, FAIL-only), 007 (rename during a turn does not break the turn). |
| new deliberate non-requirement | 0 if 006 and 007 are accepted; otherwise 1 or 2 | fallback ledger texts are given below |
| no action (client rule, pure MAY, or descriptive) | 9 | listed below |

**Decisions for the user:**
1. **Tiers for keyword-less sentences.** Recommended:
   - Success-path contracts are CAPABILITY: TITLE-004 (result shape) and TITLE-005 (list reflects the title). This follows the ACP-CLOSE-001, ACP-DELETE-001 and ACP-DELETE-003 precedent, where keyword-less "on success responds with ..." and "no longer appear in future `session/list` results" sentences are CAPABILITY.
   - Error-code rules are ADVISORY: TITLE-001, 002 and 003. This follows ACP-ERROR-007 ("no RFC keyword, so ADVISORY") and the umbrella SHOULD at error.mdx:53.
   - The alternative is ADVISORY for all of them.
2. **TITLE-001 and `data.sessionId`.** Recommended: assert it, as ACP-ERROR-003 and 004 do. The row is ADVISORY either way. The reasoning is under TITLE-001.
3. **TITLE-003** (inactive session). Recommended: add it. It is cheap, gated, and FAILs only on `-32002`.
4. **TITLE-006** (generated-title protection as a FAIL-only check that needs a prompt turn). Recommended: add it and delete the ledger entry. If declined, keep a narrowed ledger entry (text below).
5. **TITLE-007** (set_title during a turn). Optional, low value. If declined, add the ledger entry below.

## New requirements (proposed)

Shared rules for every TITLE test:
- Each test is gated on `agentCapabilities.sessionCapabilities.title` (`@pytest.mark.capability(...)`). session-titles.mdx:49 says Clients **MUST NOT** call the method when the capability is omitted or `null`, so the TCK never probes an unadvertised `session/set_title`.
- `-32000` SKIPs with `AUTH-GATED:`, as in the existing error rows.
- Titles are `_tck`/nonce strings such as `TCK title <8 hex>`, already in normalized form: no edge whitespace, no line breaks, short.

### ACP-TITLE-001: unknown session gets `-32002` (ADVISORY, capability None, test gated)

- **Text:** "`session/set_title` for a `sessionId` the agent never issued gets error `-32002` with `data.sessionId` set to the requested id, not a silent create-and-succeed. Only callable when `sessionCapabilities.title` is advertised; the test is gated on it. A `-32000` reply SKIPs."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:103; docs/protocol/v1/draft/error.mdx:53,57; schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest`
- **Deciding text:**
  - session-titles.mdx:103: "A session that does not exist gets `-32002` (Resource not found)."
  - error.mdx:57: "`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on the connection. A session that does not exist gets `-32002`."
  - Schema description: "A session that does not exist gets `-32002`."
- **Observation:**
  - Send `{sessionId: "tck-never-created-session", title: "TCK title …"}` with a valid title, so title validation cannot fire first.
  - Wrong code → FAIL. Success → FAIL. Report the code and data problems together, using the existing `test_errors.py` helper (lines 60-80).
- **`data.sessionId` reasoning:**
  - error.mdx:53 states the general SHOULD: "names a session that does not exist or is not active … **SHOULD** respond with `-32002` and set `data.sessionId`".
  - error.mdx:57 sits under the same "Unknown sessions" heading. Its "exception" covers the activity condition only ("has to exist, but it doesn't have to be active"). A nonexistent session therefore still falls under line 53.
  - The v1 Rust model's helper for this case sets the field: `Error::session_not_found(id)` → `data: {"sessionId": id}` (agent-client-protocol-schema/src/v1/error.rs:220-225).
  - Against this: session-titles.mdx:103 and the schema description name only the code.
  - Neither reference SDK implements a set_title agent, so neither settles the question. Rust: no handler in `src/agent-client-protocol-test/src/testy/v1.rs`. Python: `src/acp/interfaces.py:304-305` is the abstract method only.
  - If the user prefers the narrow reading, assert the code only and say so in the row.
- **Tier:** ADVISORY under either reading (keyword-less "gets", plus the line-53 SHOULD).

### ACP-TITLE-002: empty title gets `-32602` (ADVISORY, test gated)

- **Text:** "On a session the agent has just renamed successfully on this connection, `session/set_title` with `title: \"\"` gets error `-32602`. A success, or any other code, is an ADVISORY FAIL. SKIPs when the preliminary rename with a valid title fails, because the agent MAY refuse to rename that session at all."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:99,104,105; docs/protocol/v1/draft/error.mdx:47; schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest`
- **Deciding text:**
  - :104: "A title the Agent doesn't accept gets `-32602` (Invalid params) … A title that is empty after normalization always gets this error."
  - Schema `title`: "including one that is empty after normalization, gets `-32602`".
  - `""` is empty under any normalization. The :99 examples (trim, collapse, truncate) only shrink a title.
- **Why the preliminary rename:** :105 lets the agent refuse "a session that isn't saved", with an unspecified code. A fresh `session/new` session may be unsaved, so a bare `""` probe could get a refusal code and false-FAIL.
- **Not probed:** other rejections. :104 says "Agents choose their own rules for a valid title". A whitespace-only title is not probed either, because trimming is only a MAY.
- **Tier:** ADVISORY ("always gets" carries no RFC keyword; ERROR-007 precedent). The error unit's proposal is confirmed, adjusted only to add the rename precondition.

### ACP-TITLE-003: existing, inactive session is not answered `-32002` (ADVISORY, test gated; recommended)

- **Text:** "`session/set_title` on a session that exists but is not active on the connection (created, then closed, and still returned by `session/list`) is not answered with `-32002`. Success or any other error is accepted, because the agent MAY refuse a session it can't safely update. Needs `sessionCapabilities.close` and `.list` as well; SKIPs without them, or when the closed session is not listed."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:69-72,105; docs/protocol/v1/draft/error.mdx:53,57`
- **Deciding text:**
  - :70-71: "It doesn't have to be active on this connection, so Clients can rename sessions they found through `session/list`."
  - error.mdx:57: "The session has to exist, but it doesn't have to be active".
- **Observation:**
  1. `session/new`, then `session/close` (SKIP if the close fails).
  2. Page `session/list` filtered by the session's `cwd`. SKIP if the id is absent, since then its existence is unproven.
  3. Send `session/set_title`. FAIL only on `-32002`.
- **Tier:** ADVISORY. It is a negative error-code claim, and :105 lets the agent refuse with any other code.

### ACP-TITLE-004: successful result shape (CAPABILITY, `agentCapabilities.sessionCapabilities.title`)

- **Text:** "`session/set_title` with a valid title on a session created on this connection either fails with an error (the agent MAY refuse; the test SKIPs) or succeeds with a result that validates against `SetSessionTitleResponse`: a string `title` that is not empty. The stored title may differ from the requested one (normalization is a MAY), so equality is not asserted."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:6,79,91-95,99,104; schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest; schema/v1/schema.unstable.json#/$defs/SetSessionTitleResponse`
- **Deciding text:**
  - :6: "The Agent stores the new title with the session and returns the title it stored."
  - :79: "The Agent responds once it has stored the title. If it can't store the title, it returns an error instead."
  - :91: `title` is `required`. The schema has `required: ["title"]`, `type: string`.
  - :99: "The response carries the normalized title."
- **Why `""` in a success is a FAIL:** :104 says a title that is empty after normalization always gets an error, so a success can never carry `title: ""`.
- **Tier:** CAPABILITY. This follows the ACP-CLOSE-001 precedent ("On success, the Agent responds with an empty result object", session-setup.mdx:346, also keyword-less) and ACP-DELETE-001.
- **Optional INFORMATIONAL note:** the test can put the requested and stored titles in its PASS message. It must not assert them equal.

### ACP-TITLE-005: `session/list` reports the stored title, and a later rename replaces it (CAPABILITY, `agentCapabilities.sessionCapabilities.title`)

- **Text:** "After a successful `session/set_title`, and a second successful one with a different title, the session's entry in a subsequent `session/list` (all pages, filtered by its `cwd`) carries `title` equal to the stored title from the last successful response. Also needs `sessionCapabilities.list`; SKIPs without it, when the first rename fails, or when the session is not listed. If the second rename errors, the first stored title is the expected one."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:111,117; docs/protocol/v1/draft/session-list.mdx:150-152`
- **Deciding text:**
  - :117: "If the Agent supports `session/list`, later results include the stored title. An Agent can support `session/set_title` without supporting `session/list`."
  - :111: "These rules don't block later renames. Another `session/set_title` … replaces the title as usual."
- **FAIL conditions:** the entry is listed without `title`, or with a different one.
- **Why there is no generated-title race:** no prompt is sent, so nothing could generate a title.
- **Tier:** CAPABILITY. This follows ACP-DELETE-003 (session-delete.mdx:85, keyword-less "Deleted sessions no longer appear in future `session/list` results"), which is CAPABILITY gated on `delete` and SKIPs without `list`.

### ACP-TITLE-006 (optional, recommended): a set title is not replaced by a generated one (ADVISORY, test gated)

- **Text:** "After `session/set_title` succeeds, the agent SHOULD NOT replace the title with one it generates, and SHOULD discard one it was generating. The test sends `session/prompt` and, without waiting for its response, `session/set_title`. After both responses and a quiet drain, FAILs if a later `session_info_update` for the session carries a non-null `title` different from the stored one, or if `session/list` (when advertised) reports a different title. A clean run only shows that no replacement was seen. SKIPs when `session/set_title` fails."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:8,109-112,116`
- **Deciding text:**
  - :109: "After `session/set_title` succeeds, the Agent **SHOULD NOT** replace the title with one it generates."
  - :110: "If the Agent is generating a title when `session/set_title` succeeds, it **SHOULD** discard the generated title."
  - :8: "Agents also title sessions themselves, for example by generating a title from the first prompt."
- **Why a FAIL is sound:** the TCK sends nothing else that could rename the session, so a different later title can only come from the agent (:111 names `/rename` as the only other source, and the TCK never sends it).
- **Notes:**
  - An update that repeats the stored title is fine (:116 MAY).
  - Only updates whose position in the transcript is after the set_title response count.
  - `title: null` (clear, session-list.mdx:204) is not counted. It is not "a title it generates".
- **Why this is not "unobservable":** the ledger reason "when an agent generates titles is internal, so a clean window proves nothing" is true of a PASS, not of a FAIL. A replacement is client-visible, so under docs/requirements.md ("a rule that becomes observable … belongs in a row that can SKIP") a FAIL-only ADVISORY row is preferable to a ledger entry.
- **Cost:** one prompt turn, as other v1 tests already need.
- **Fallback ledger entry if declined:**

```toml
[[not_requirement]]
citation = "docs/protocol/v1/draft/session-titles.mdx:109-110 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "After `session/set_title` succeeds the agent SHOULD NOT replace the title with one it generates, and SHOULD discard a title it was generating at that moment."
reason = "Deferred: a replacement would be visible as a later `session_info_update` or `session/list` title, but only after a prompt turn on an agent that generates titles; a run with no replacement proves nothing, so the check is FAIL-only and not yet written."
```

### ACP-TITLE-007 (optional, low value): renaming during a turn does not break the turn (ADVISORY, test gated)

- **Text:** "When the `session/set_title` response arrives before the `session/prompt` response (the rename landed mid-turn), the prompt still completes with a result whose `stopReason` is not `cancelled`. SKIPs when the turn ended first or the rename failed."
- **Citation:** `docs/protocol/v1/draft/session-titles.mdx:112`
- **Deciding text:** :112: "Clients **MAY** call `session/set_title` while a prompt turn is in progress. Setting the title doesn't affect the turn."
- **Limits:** "Doesn't affect" has no client-visible definition beyond the turn finishing normally, so the assertion is narrow. It can share the transcript with TITLE-006.
- **Fallback ledger entry if declined:**

```toml
[[not_requirement]]
citation = "docs/protocol/v1/draft/session-titles.mdx:112 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "A `session/set_title` received while a prompt turn is in progress doesn't affect the turn."
reason = "Not judgeable beyond the turn completing normally: 'affect' has no client-visible definition, and whether the rename reached the agent mid-turn is a race the client cannot force on a real agent."
```

## Changed: ledger `session/set_title` (spec-tracker/maps/v1.toml:604-607)

- **Old:**
  - citation `docs/rfds/session-set-title.mdx:178-179 (Draft RFD); docs/protocol/v1/draft/error.mdx:70; schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest`
  - reason "Deferred unstable method …"
- **Stale at the target:**
  - The method is stable: schema/v1/meta.json lists `session_set_title`, the stable `schema/v1/schema.json` has the `$defs`, and changelog 1.37.0 says "stabilize session titles".
  - The RFD is Completed.
  - error.mdx:70 is gone; its content is now at error.mdx:47,57.
  - The docs state every clause: session-titles.mdx:103,104,109,110.
- **Action:**
  - If TITLE-001, 002 and 006 are accepted, delete the entry in the same change that adds the rows (docs/requirements.md: "add the row and delete its ledger entry in the same change").
  - If TITLE-006 is declined, replace the entry with the narrowed fallback above. Its error-code clauses move into rows.

## No action (classified, no row, no ledger)

| Rule | Citation | Why |
|---|---|---|
| Clients MUST NOT call set_title unless `sessionCapabilities.title` is advertised; `{}` means supported | session-titles.mdx:49; overview.mdx:164-170; initialization.mdx:447-453 | Client rule. The TCK obeys it by gating every TITLE test. The capability's shape is already covered by schema validation of `initialize` (ACP-SCHEMA-*). Do not add set_title to any unadvertised-method probe. |
| Titles are reported through `session/list` and `session_info_update` whether or not the capability is advertised | session-titles.mdx:51; initialization.mdx:450-452 | Descriptive. `SessionInfo.title` is optional (session-list.mdx:150-152). |
| `sessionId` and `title` are required and `title` is non-null | session-titles.mdx:69-77 | Client request shape. A malformed request falls under the generic `-32602` rule (error.mdx:47), which ACP-ERROR-002 already samples. |
| Clients SHOULD display the stored title | session-titles.mdx:92-94 | Client rule. |
| Agents MAY normalize | session-titles.mdx:99 | Pure MAY. It shapes TITLE-002 and 004 (no equality assertion). |
| Agents choose their own validity rules | session-titles.mdx:104 | No probe is possible beyond `""` (TITLE-002). |
| Agents MAY refuse an unsafe session, with a message saying why | session-titles.mdx:105 | Pure MAY. It drives the SKIPs in TITLE-002, 003 and 004. |
| Agent MAY send `session_info_update` with the stored title; the requesting Client SHOULD NOT rely on it | session-titles.mdx:116 | Pure MAY plus a client rule. v1 differs from v2 here: v2 `session-list.mdx` makes it a SHOULD (ACP-LIST-208, v2 only; RFD :186 says "The v1 guide keeps the **MAY**"). Do not copy LIST-208 to v1. |
| set_title is possible without `session/list` | session-titles.mdx:117 (2nd sentence) | Not a rule. TITLE-003 and 005 SKIP without `list` rather than infer it. |

## Test impact

- **`src/tck/v1/requirements.py`:**
  - Add ACP-TITLE-001..005, plus 006 and 007 if accepted.
  - Citations use `schema/v1/schema.unstable.json#/$defs/SetSessionTitle{Request,Response}`. These exist in the vendored schema already (src/tck/v1/schema/schema.unstable.json:4240, :8298), and the re-vendor refreshes their descriptions, which still say "**UNSTABLE**".
  - No row text should say "Unstable".
- **Tests:**
  - TITLE-004 and 005 belong in `src/tck/v1/conformance/test_session_capabilities.py`, next to the DELETE and CLOSE tests.
  - TITLE-001, 002 and 003 belong in `test_errors.py`, which can reuse `_UNKNOWN_SESSION_ID` and the code-plus-`data.sessionId` helper. A new `test_session_titles.py` holding all of them also fits.
  - TITLE-006 and 007 need a prompt turn and the `session_info_update` filtering that v2's `_set_title` helper uses (src/tck/v2/conformance/test_session_capabilities.py:1308-1340). That helper is design inspiration only; re-derive it for v1.
- **Fixtures (`tests/fixtures/agents/v1/_base.py`):**
  - Add `"session/set_title": "title"` to `_SESSION_CAPABILITY_KEYS` (:26-34), so `_gate_unadvertised` covers it.
  - Add a `session/set_title` handler: `-32002` with `data.sessionId` for unknown ids, `-32602` for an empty title after trimming, store and echo the title, and expose it in `session/list`.
  - `conforming_full.py` must advertise `title`.
  - `_handle_close` pops the session (:737-740), so TITLE-003 SKIPs against the fixtures unless a fixture keeps closed sessions listed. That is acceptable, but a dedicated fixture would let TITLE-003 PASS somewhere.
- **Defect fixtures, one per row:**
  - unknown session → success or a wrong code;
  - accepts `""`;
  - result `{}` or `title: ""`;
  - list keeps the old or first title;
  - `-32002` for a closed but listed session;
  - (006) emits a `session_info_update` with a generated title after the rename.
- **CLI expectations:**
  - Id sets in `tests/v1/cli/_expectations.py` and `tests/v1/cli/connection_setup/test_initialize.py`.
  - Fixture docstrings with FAIL sets.
- **README:**
  - The v1 "What is covered" lifecycle line (README.md:283-285) should gain `session/set_title`. The v2 section already lists it at :337.
- **`spec-tracker/maps/v1.toml`:** delete or narrow the set_title entry (:604-607).

## Discrepancies

1. **`data.sessionId` for set_title's `-32002`.**
   - error.mdx:53's SHOULD and the Rust model helper (error.rs:220-225) imply it.
   - session-titles.mdx:103 and the `SetSessionTitleRequest` description name only the code.
   - This is not a contradiction, but the docs do not say it directly. See decision 2.
2. **Python SDK still marks v1 `set_session_title` unstable.** `src/acp/interfaces.py:304` has `@param_model(..., unstable=True)`. The spec and the Rust SDK treat it as stable (acp-rust-sdk md/features.md:148-152). This is an SDK lag with no TCK impact.
3. **Rust SDK features.md says titles are "stable in schema 1.24"** (md/features.md:148). The spec changelog stabilizes them in 1.37.0. This is probably a different version line (the SDK's own schema crate numbering) and has no TCK impact.
4. **v1 vs v2 notification tier.**
   - v1 session-titles.mdx:116: MAY.
   - The v2 docs (per ACP-LIST-208 and RFD session-set-title.mdx:186): SHOULD.
   - This is intentional upstream ("The v1 guide keeps the **MAY**").

## Open questions

- **Rule B coordination with v2.** v2 still carries the same combined set_title ledger entry (spec-tracker/maps/v2.toml:946). If the v2 session-titles unit adds rows for the same rules, they must reuse the ids ACP-TITLE-001..007 chosen here, or the two units must agree on numbering first.
- **Overlap with the v1 error unit.** The error unit (impact-v1-error.md) proposed TITLE-001..003 and the ledger split. This report supersedes those proposals: same ids, with TITLE-002 adjusted (rename precondition) and TITLE-001 asserting `data.sessionId`. Only one unit's edits should land.
- **Unadvertised-method probes.** If any existing v1 test calls capability-gated methods without the capability to check `-32601` (error.mdx:43), it should not be extended to `session/set_title`, because session-titles.mdx:49 is a client MUST NOT. Whether the existing probes for other methods conflict with similar client MUST NOTs is outside this unit.
