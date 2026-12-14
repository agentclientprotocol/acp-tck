# Impact: v2 `docs/protocol/v2/draft/session-list.mdx` (3ea94133 -> 6cfd016a), full audit

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target) vs
`3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base), docs + `schema/v2/schema.unstable.json` `$defs`;
acp-tck `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, v2 conformance tests and fixture
`tests/fixtures/agents/v2/_base.py`. Reference SDKs not consulted (no rule here relies on behaviour the
spec leaves implicit).
**Confidence:** high. The doc diff is small (8 hunks), the upstream commits explain each one, and the
schema changes are description-only.

Upstream commits in range touching the doc: `24bfeed8` (list order, `cwd` kept across pages), `ee0bab2e`
(example cwd), `fc697836` (RFC 2119 capitals), `3257723d` ("The draft text for archived sessions named a
`close` capability and 'loading', which do not exist"), `c9fef684` (plain text), `ad189164` (session
titles stabilised, link to `session/set_title`).

**Line map base -> target:** lines 1-42 unchanged; base line N >= 43 -> target N+2.

## Answer

| Category | Count | Items |
|---|---|---|
| citation-only change (text, tier, gate unchanged) | 16 rows + 5 ledger entries | every `ACP-LIST-*` / `ACP-ARCHIVE-*` row citing this doc except `ACP-LIST-004`, plus `ACP-RESUME-202`; ledger 518, 560, 565, 570, 940 |
| unchanged, session-list citation stays | 1 row | `ACP-LIST-004` (line 6). Its other citations shift; see table |
| changed text (ledger text must follow) | 2 ledger entries | `session/unarchive` "never loads or resumes" -> "never resumes"; archive state "Closing, loading, or resuming" -> "Closing or resuming" |
| changed text, no TCK impact | 3 | `ACP-ARCHIVE-201`'s cited bullet drops "This does not require the `close` capability"; line 35 `may` -> **MAY**; `title` "in plain text" |
| removed | 0 | |
| new requirement | 1 (+1 pre-existing gap) | SHOULD order sessions by most recent activity (new, ADVISORY); `SessionInfo.additionalDirectories` entries absolute (pre-existing, now a capitalised schema MUST) |
| new deliberate non-requirement | 0 | the other new rule ("Clients keep the same `cwd` when following `nextCursor`") binds clients, so no ledger entry per `docs/requirements.md:151-152` |

Decisions for the user:

1. **Add `ACP-LIST-210` (ADVISORY)**, "sessions with the most recent activity first", judged on
   `updatedAt` when present? (Recommended; it is observable. See New.)
2. **Add a row for absolute `SessionInfo.additionalDirectories` entries** (`ACP-LIST-211`, CAPABILITY
   `capabilities.session`), or fold it into `ACP-LIST-204`, or leave it? The rule is not new in range
   (base already had overview.mdx:222 MUST and schema lowercase "must"). The schema now says **MUST**.
   Full-audit depth surfaces it as an uncovered rule.

## Citation-only changes (rows)

All targets are `docs/protocol/v2/draft/session-list.mdx` at 6cfd016a unless stated. Cross-doc
citations in the same rows are listed for convenience. Their owners (error, overview, session-setup,
subagents researchers) are authoritative.

| Row | Old session-list citation | New | Other citations in the row (old -> new) |
|---|---|---|---|
| ACP-LIST-001 | `:10,76,111` | `:10,78,113` | schema `ListSessionsResponse` (description-only change: `sessions` gains the ordering SHOULD) |
| ACP-LIST-002 | `:148` | `:150` | none |
| ACP-LIST-203 | `:63-69` | `:65-71` | schema `ListSessionsRequest/properties/cwd` (description adds "Clients keep the same value when following `nextCursor`") |
| ACP-LIST-204 | `:118-120` | `:120-122` | `overview.mdx:222` -> `overview.mdx:324` (same sentence, verified) |
| ACP-LIST-205 | `:64-65` | `:66-67` | `error.mdx:48` -> `error.mdx:50` (sentence extended with set_title, the cited part is unchanged) |
| ACP-LIST-003 | `:157` | `:159` | `error.mdx:48` -> `:50` |
| ACP-LIST-004 | `:6` | `:6` (unchanged) | `subagents.mdx:381` -> `:385` (same sentence); `docs/rfds/subagents.mdx:1098-1100 (Preview RFD)` -> `:1095-1097 (Completed RFD)` (stage move; verified text at 1095-1097) |
| ACP-LIST-207 | `:64-65` | `:66-67` | `error.mdx:48` -> `:50` |
| ACP-LIST-208 | `:162-165` | `:164-167` | **owned by the session-titles researcher.** The text is unchanged here. `initialization.mdx:361-366` was removed upstream and the Draft RFD is now Completed. |
| ACP-LIST-209 | `:163-165` | `:165-167` | **owned by the session-titles researcher.** `session-config-options.mdx:392-394` is still the duplicate-before-response SHOULD (target line ~395-397, owner to confirm) |
| ACP-RESUME-202 | `:204-205` | `:206-207` | "Agents typically send this notification after the first meaningful exchange" is unchanged. The other citations belong to the session-setup/prompt-lifecycle owners. |
| ACP-ARCHIVE-002 | `:245` | `:247` | schema `SessionInfo/properties/archived` unchanged |
| ACP-ARCHIVE-003 | `:222,237-241` | `:224,239-243` | `docs/rfds/session-archive.mdx:112 (Draft RFD)`: RFD unchanged in range, still Draft (`docs/docs.json:207-216`) |
| ACP-ARCHIVE-004 | `:243` | `:245` | `error.mdx:68` -> `:73` |
| ACP-ARCHIVE-005 | `:251` | `:253` | `error.mdx:54,68` -> `:56,73` |
| ACP-ARCHIVE-006 | `:252` | `:254` | session-archive RFD `:112 (Draft RFD)` unchanged |
| ACP-ARCHIVE-201 | `:247` | `:249` | `session-setup.mdx:478,480` -> `:479,481` (verified, same sentences). The cited bullet lost "This does not require the `close` capability." In v2 `session/close` is baseline (`initialization.mdx:291,324` list it with the core methods), so the row text, which never mentions a `close` gate, is unaffected. |

Every tier and gate above is unchanged. "Archived sessions (unstable)" is still unstable (heading, line 220).

## Citation-only / changed-text ledger entries (`spec-tracker/maps/v2.toml`)

| Ledger line | Statement | Change |
|---|---|---|
| 518 | Closing, deleting or archiving an active session frees its resources... | `session-list.mdx:247` -> `:249`. The removed "does not require the `close` capability" sentence is not part of the statement. Other cites belong to their owners (`session-setup.mdx:476` -> `:477`, verified). |
| 560 | Agents SHOULD enforce reasonable page sizes internally. | `:158` -> `:160`, text unchanged |
| 565 | Agents SHOULD send a `session_info_update` on each connection... | `:162` -> `:164`, text unchanged. The reason names `session/set_title`, which is now stable; its wording ("on an agent that advertises it") still holds. Coordinate with the session-titles researcher if `ACP-LIST-208` changes. |
| 570 | `archived` filter combines with `cwd`, before pagination; clients keep `cwd`/`archived` | `:243` -> `:245`, text unchanged (target line 245 is the same three sentences) |
| 575 | `session/unarchive` never loads or resumes a session. | **changed text**: `:248` -> `:250`. The statement must become "`session/unarchive` never resumes a session." Spec: "`session/unarchive` never resumes a session." (`:250`). The schema `UnarchiveSessionRequest` description changed the same way. Reason ("Deferred: ...archive (which closes it), unarchive it and then show it is still not active") still holds. |
| 580 | Archive state persists across connections and restarts, and closing, loading or resuming a session does not change it. | **changed text**: `:249` -> `:251`. The statement must drop "loading". Spec: "Archive state persists across connections and restarts. Closing or resuming a session does not change it." (`:251`). The reason cites "(line 248)" for the MAY-reject-resume rule, which becomes line 250. |
| 940 | `session/status` ... reports an archived session as `saved` ... | `session-list.mdx:250` -> `:252`, text unchanged. Other cites belong to the error owner (`error.mdx:67` -> `:71`). The session-status RFD is unchanged and still Draft. |

## Changed text with no TCK impact

- **Line 35**: "Agents that also advertise `session.additionalDirectories` may include" -> "**MAY**". A pure
  MAY. No row and no ledger entry, per `docs/requirements.md:151-152`. Line 125 already said **MAY**.
- **Line 132 / 190** `title` "in plain text". Line 132 also changes "May be auto-generated from the first
  prompt" to "The Agent can generate it from the first prompt", which is non-normative either way. Per
  `content.mdx:16` the only rule is the client one, "Clients **SHOULD NOT** render plain-text fields as
  Markdown". Any string is valid plain text, so nothing binds the agent. No row and no ledger entry.
  Schema `SessionInfo.title` / `SessionInfoUpdate.title` descriptions changed the same way.
- **Line 42-44** Note adds the `session/set_title` link: informational.
- **Line 98** example `cwd` corrected to match the filter: no rule.
- **Line 249**: "This does not require the `close` capability." removed. The capability never existed in
  v2, per commit `3257723d`. See `ACP-ARCHIVE-201` above.

## New requirements

### N1. `ACP-LIST-210` (proposed): sessions ordered by most recent activity

- **Spec:** `session-list.mdx:114`: "Array of session information objects. Agents **SHOULD** return the
  sessions with the most recent activity first." The same sentence is in the schema
  `#/$defs/ListSessionsResponse/properties/sessions` description. `updatedAt` is "RFC 3339 timestamp of
  the last activity in the session" (`:134-136`, schema `SessionInfo/properties/updatedAt`,
  `format: date-time`).
- **Tier:** ADVISORY (a docs SHOULD), `capability=None` (the same convention as `ACP-LIST-207`/`-208`).
- **Text (draft):** "`session/list` returns sessions with the most recent activity first: across the
  `params: {}` result (following `nextCursor` for at most N pages), no entry with an `updatedAt` is
  preceded by an entry whose `updatedAt` is strictly older. Entries without `updatedAt` are not judged.
  SKIPs when fewer than two entries carry a parseable `updatedAt`."
- **Citation:** `docs/protocol/v2/draft/session-list.mdx:114,134-136;
  schema/v2/schema.unstable.json#/$defs/ListSessionsResponse/properties/sessions`.
- **Observation:** a pure response check, with no side effects. Parse RFC 3339 into an aware datetime
  and compare instants, not strings, because offsets can differ. Ties pass. Check order across followed
  pages, since "first" is global. The test may improve its chances by creating two sessions (and
  prompting the second) first, but must not rely on them appearing (see `ACP-LIST-203`'s note that no
  statement guarantees a new session is listed). A malformed `updatedAt` is skipped: the schema has
  `x-deserialize-default-on-error`.
- **Caveat:** "most recent activity" is judged through `updatedAt`. An agent whose `updatedAt` does not
  track what it sorts by could be falsely flagged. That is acceptable for an ADVISORY row: the spec
  defines `updatedAt` as last activity, so a mismatch is itself the violation.

### N2. `ACP-LIST-211` (proposed, decision): `SessionInfo.additionalDirectories` entries are absolute

- **Not new in range.** Base already had overview.mdx:222 "All file paths in the protocol **MUST** be
  absolute" and the schema said "Each path must be absolute". At the target, the schema
  `#/$defs/SessionInfo/properties/additionalDirectories` says "Each path **MUST** be absolute" (RFC
  keyword sweep). The items are `$ref AbsolutePath`, a plain `string`, so schema validation in
  `ACP-LIST-001` does not catch a relative entry. Overview `:324` still holds the general MUST.
  session-list.mdx itself (`:123-129`) does not restate absoluteness.
- **Coverage today:** none. `ACP-LIST-204` checks `cwd` only.
- **Tier/gate:** CAPABILITY `capabilities.session`, mirroring `ACP-LIST-204`. Overview is a core doc
  MUST, and the field is reported only by agents that advertise `session.additionalDirectories`
  (`:123-125`). Gating on `capabilities.session.additionalDirectories` instead is defensible, but it
  would let a non-advertising agent that sends relative entries pass silently. The test SKIPs when no
  listed entry carries a non-empty `additionalDirectories`.
- **Alternative:** extend `ACP-LIST-204` to "every returned `SessionInfo.cwd`, and every entry of
  `SessionInfo.additionalDirectories` when present, is an absolute path". That needs no new id, but the
  row could no longer SKIP on its own.
- **Citation:** `docs/protocol/v2/draft/overview.mdx:324; docs/protocol/v2/draft/session-list.mdx:123-129;
  schema/v2/schema.unstable.json#/$defs/SessionInfo/properties/additionalDirectories`.

## New deliberate non-requirements

None. The other new rule, `:154` "Clients keep the same `cwd` when following `nextCursor`" (also in the
schema `ListSessionsRequest/properties/cwd`), binds clients. Ledger entries are agent-side only
(`docs/requirements.md:151-152`). The TCK already complies: `_list_view`
(`src/tck/v2/conformance/test_session_capabilities.py:1822-1842`) and `_listed_ids`
(`test_session_options.py:68-83`) pass the same `cwd` on every page, and `ACP-LIST-004` pages with
`params: {}`.

## Full-audit coverage of every rule in the doc (target lines)

| Line | Rule | Coverage |
|---|---|---|
| 6 | list does not return child sessions | ACP-LIST-004 |
| 10 | Clients MUST initialize first | client rule |
| 10 | `capabilities.session` agents MUST support `session/list` | ACP-LIST-001 |
| 35-37, 123-126 | MAY report `additionalDirectories` | pure MAY |
| 63 | empty `params` returns first page | ACP-LIST-001 |
| 66-67 | relative `cwd` rejected with `-32602` | ACP-LIST-205 / -207 |
| 67-71 | same-directory match, subdirectories excluded, MAY normalize | ACP-LIST-203 |
| 68-69 | session with filter dir only in `additionalDirectories` doesn't match | not asserted. ACP-LIST-203's per-entry `cwd` equality check implies it (such an entry's `cwd` differs from the filter) |
| 78 | MUST respond with list | ACP-LIST-001 |
| 114 | SHOULD most-recent-first | **N1** |
| 117-122 | `sessionId`/`cwd` required, `cwd` absolute | ACP-LIST-001 (schema), ACP-LIST-204 |
| 123-129 | additional roots: complete list; Clients MUST NOT merge | client rule; absoluteness is **N2** |
| 131-139 | title / updatedAt / `_meta` shapes | ACP-LIST-001 (schema) |
| 144-148 | `nextCursor` omitted == null | client-side semantics |
| 150 | MUST empty array on no match | ACP-LIST-002 |
| 154, 156-158 | client pagination rules, keep `cwd` | client rules |
| 159 | MUST `-32602` on invalid cursor | ACP-LIST-003 |
| 160 | SHOULD reasonable page size | ledger 560 |
| 164-167 | SHOULD `session_info_update`, ordering as `config_option_update` | ACP-LIST-208/209 (titles owner), ledger 565 |
| 187-201 | update field patch semantics | `_meta` patch semantics are the extensibility owner's. Not a session-list row today. Unchanged except "plain text". |
| 203-207 | `sessionId`/`cwd`/`additionalDirectories` not in update | schema (`SessionInfoUpdate` has no such properties); cited by ACP-RESUME-202 for context |
| 209-210 | updates on each active connection | ledger 565 |
| 214 | list does not restore or modify sessions | not asserted and no ledger entry. Unchanged in range. A pre-existing gap, probably not observable as pass/fail beyond the side-effect-free check every list test implicitly makes. Flagged as an open question, not proposed. |
| 222 | Clients MUST NOT use archive unless advertised | client rule (TCK gates on `capabilities.session.archive`) |
| 224, 239-243 | archive hides / unarchive returns, empty results, filter table | ACP-ARCHIVE-003 |
| 245 | MUST `-32602` unsupported filter value | ACP-ARCHIVE-004 |
| 245 | combines with `cwd`, before pagination | ledger 570 |
| 247 | MUST boolean `archived` on every entry | ACP-ARCHIVE-002 |
| 249 | archive of active session = close semantics | ACP-ARCHIVE-201, ledger 518 |
| 250 | unarchive never resumes; Client SHOULD unarchive first; Agent MAY reject resume | ledger 575 (text change); the client SHOULD and the MAY need no entry |
| 251 | archive state persistence | ledger 580 (text change) |
| 252 | `session/status` reports archived as `saved` | ledger 940 |
| 253 | idempotent archive/unarchive; unknown -> `-32002` | ACP-ARCHIVE-005 |
| 254 | deleted excluded from every filter | ACP-ARCHIVE-006 |

## Test impact

- **Citation remaps only** for every existing row and ledger entry above. No existing test assertion
  changes. `tests/v2/test_registry.py` checks citations resolve and carry the pinned commit, so it needs
  the re-vendored schema (`src/tck/v2/schema/schema.unstable.json`) to still contain every cited pointer.
  It does: all pointers are unchanged.
- **Ledger 575/580**: change the statement text only.
- **N1 (if accepted):** a new test in `src/tck/v2/conformance/test_session_capabilities.py` near the
  `session/list` block (around lines 1154-1303), and registry ids in `tests/v2/test_registry.py:206-215`
  (and the ADVISORY list around `:399-401`). The conforming fixture (`tests/fixtures/agents/v2/_base.py`,
  `_handle_list_sessions`, around line 847) emits no `updatedAt`, so the row would SKIP on it. Either add
  ordered `updatedAt` to the fixture and record the outcome in `tests/v2/cli/_expectations.py`, or add a
  `lists_oldest_first.py` failing fixture. The CLI expectations need the new id.
- **N2 (if accepted):** the fixture emits no `additionalDirectories` in `SessionInfo`, so it SKIPs. Add
  a fixture variant reporting a relative entry for the FAIL path.
- **README "What is covered"**: needs an update only if N1/N2 add rows.

## Discrepancies

None between docs and schema: every doc change in range has a matching schema description change (order
SHOULD, `cwd` kept across pages, plain-text titles, unarchive "never resumes"). The doc and schema
`ArchiveSessionRequest` agree. The Draft session-archive RFD is unchanged and still contains the
"MUST support all three values" rule (`docs/rfds/session-archive.mdx:112`) that ACP-ARCHIVE-003/006
rely on. The docs neither restate nor contradict it (pre-existing, unchanged).

## Open questions

- Line 214 ("does **not** restore or modify them") has neither a row nor a ledger entry. Pre-existing, so
  it is out of this range's delta. The orchestrator may want a ledger entry ("Not observable: absence of
  side effects cannot be enumerated from a client", the same reasoning as ledger 940's `session/status`
  half) to close the audit gap.
- Line 68-69 "with it in `additionalDirectories` don't match" is only implicitly covered by
  ACP-LIST-203. Its text could mention it on the next touch, with no behaviour change.
- ACP-LIST-208/209 and ledger 565: hand to the session-titles researcher (Completed RFD, removed
  `initialization.mdx:361-366`, "Unstable feature" wording now stale since `session.title` is stable).
