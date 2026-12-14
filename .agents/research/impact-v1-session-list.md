# Impact: v1 `docs/protocol/v1/draft/session-list.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol-2 @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (base `3ea94133`); registry `src/tck/v1/requirements.py`; ledger `spec-tracker/maps/v1.toml`. Reference SDKs not consulted (no runtime-behaviour ambiguity).
**Confidence:** high. The hunks are small and fully read; the whole doc was read.
**Depth:** diff mode (whole doc classified, focus on hunks and on rules depending on changed docs).

## Answer

Behaviourally nothing changed in this doc. All 7 hunks are links (5), an example `cwd` string (1), and one new informational `<Note>` sentence mentioning `session/set_title` (1). No requirement is added, removed, retiered or re-gated.

- unchanged (text/tier/gate): 10 registry rows (`ACP-PROMPT-004` as far as its session-list part, `ACP-LIST-001..003`, `ACP-ARCHIVE-001..006`), `ACP-LIST-004` (cites subagents, not this doc), and 6 ledger entries.
- citation-only change: the same 10 rows plus 6 ledger entries. All line numbers shift by +2 (+3 after line 211), plus `error.mdx` line shifts. Tables below.
- changed text/tier/gate: 0. Removed: 0.
- new: 0 required; 1 optional candidate (`ACP-LIST-005`, decision D1) triggered by an upstream keyword-sweep edit to the `SessionInfo` schema.
- new deliberate non-requirement: 0 required. The new `set_title` sentence is an informational "can" and states no rule; set_title rows belong to the session-titles researcher.

**Decisions for the user:** D1 only (whether to add `ACP-LIST-005`; recommendation: add it, low cost, CAPABILITY, can SKIP).

## Hunks (target vs base)

| Hunk (base -> target) | Section | Change | Rule impact |
|---|---|---|---|
| 10 -> 10 | intro | `/protocol/v1/initialization` -> `/protocol/v1/draft/initialization` | none (link). The sentence "Clients **MUST** first complete the initialization phase" is a client obligation, unchanged |
| 63 -> 63-65 | Checking support, `<Note>` | adds: "If it advertises `sessionCapabilities.title`, Clients can rename sessions with [`session/set_title`](/protocol/v1/draft/session-titles)." (`session-list.mdx:63-65`) | informational; "can", not MUST/SHOULD. Target exists: `session-titles.mdx` is new in range |
| 114 -> 116 | Listing sessions, example | second example session `cwd` `/home/user/another-project` -> `/home/user/project` (`:116`) | none (example only; makes all three examples match the `cwd` filter) |
| 155 -> 157 | SessionInfo `_meta` | link to `/protocol/v1/draft/extensibility` | none |
| 179 -> 181 | Updating session metadata | links to `draft/slash-commands`, `draft/session-modes` | none |
| 210 -> 212 | Updating session metadata `_meta` | link + reflow | none |
| 225 -> 228 | Interaction | link to `draft/session-setup#loading-sessions` | none; anchor still exists at target (spec-impact lists it as a changed section in session-setup, owned by that researcher) |

Anchors other docs use into this doc are intact: `#updating-session-metadata` (session-titles.mdx:8 links it, overview, prompt-turn, subagents) and `#archived-sessions-unstable` (error.mdx:72, initialization.mdx:460). No section was renamed.

## Whole-doc rule classification (target line numbers)

| Rule (quote) | Tier | Status | Registry / ledger |
|---|---|---|---|
| Clients MUST complete initialization / verify `sessionCapabilities.list` / MUST NOT call `session/list` without it (`:10`, `:37`, `:54`) | MUST (client obligation) | unchanged | not an agent rule; the TCK obeys it by gating `ACP-LIST-*` on the capability |
| `additionalDirectories` on `SessionInfo`: agent "**MAY** include"; "Clients **MUST NOT** merge" (`:56-58`, `:141-147`) | MAY / client MUST NOT | unchanged | no row, no ledger (pre-existing gap; see D1) |
| Request `params` all optional; `{}` returns first page (`:84`) | MUST (via `:96`) | unchanged | `ACP-LIST-001` |
| "Agent **MUST** respond with a list of sessions and optional pagination metadata" (`:96`) | MUST, capability:list | unchanged | `ACP-LIST-001` |
| `cwd` filter: "Only sessions with a matching `cwd` are returned" (`:86-89`) | MUST (descriptive) | unchanged | `ACP-LIST-002` covers only the "no match -> `[]`" half; the positive half is not tested (v2 has `ACP-LIST-203` for it) |
| `SessionInfo.cwd`: "Always an absolute path" (`:138-139`) | MUST, capability:list | unchanged | `ACP-PROMPT-004` |
| "When no sessions match, the Agent **MUST** return an empty `sessions` array" (`:168`) | MUST | unchanged | `ACP-LIST-002` |
| Pagination: Clients MUST treat missing `nextCursor` as end; MUST treat cursors as opaque (`:174-175`) | MUST (client) | unchanged | client obligations; `ACP-LIST-004` pages with unmodified cursors |
| "Agents **SHOULD** return `-32602` if the cursor is invalid" (`:176`) | SHOULD | unchanged | `ACP-LIST-003` (ADVISORY) |
| "Agents **SHOULD** enforce reasonable page sizes internally" (`:177`) | SHOULD | unchanged | ledger (not observable) |
| `session_info_update`: all fields optional, omitted unchanged, `title`/`updatedAt` null clears (`:201-209`) | descriptive MUST | unchanged | no row, no ledger (pre-existing; agent must be induced to emit it, so it is mostly unobservable) |
| `session/list` "does **not** restore or modify" sessions (`:224-228`) | descriptive | unchanged | ledger |
| Archive: Agents advertising `archive` MUST also advertise `list`; Clients MUST NOT use any of it unless advertised (`:232`) | MUST, capability:archive | unchanged | `ACP-ARCHIVE-001` |
| `archive`/`unarchive` take `sessionId`, return empty result; filter table (`:234-253`) | MUST | unchanged | `ACP-ARCHIVE-003` |
| "Agents **MUST** reject a value they don't support with `-32602`" (`:255`) | MUST | unchanged | `ACP-ARCHIVE-004` |
| Filter combines with `cwd`, applies before pagination; clients keep values across pages (`:255`) | descriptive / client | unchanged | ledger |
| "Agents that advertise the capability **MUST** include a boolean `archived` on every listed session" (`:257`) | MUST, capability:archive | unchanged | `ACP-ARCHIVE-002` |
| Archive of a loaded session cancels work and closes it, no `close` capability needed (`:259`) | MUST (descriptive) | unchanged | ledger (deferred) |
| Clients SHOULD unarchive before `session/load`/`resume`; Agents MAY reject load/resume of archived (`:260`) | SHOULD / MAY | unchanged | partly ledger (`:170` reason), no row |
| Archive state persists across connections/restarts (`:261`) | descriptive | unchanged | ledger (deferred) |
| `session/status` reports archived as `saved` (`:262`) | descriptive | unchanged | ledger (deferred; target is `docs/rfds/session-status` Draft RFD) |
| Archive/unarchive idempotent; nonexistent session `-32002` (`:263`) | MUST | unchanged | `ACP-ARCHIVE-005` |
| Deleted sessions excluded from every filter value; unarchive does not restore (`:264`) | MUST | unchanged | `ACP-ARCHIVE-006` |

## Citation-only changes: registry rows

New text is unchanged for all of these; only `citation=_cite(...)` lines change. The `@ 3ea94133` revision stamps move with the update process.

| Id | Old citation | New citation (6cfd016a) |
|---|---|---|
| `ACP-PROMPT-004` (session-list part) | `session-list.mdx:136-137` | `session-list.mdx:138-139` (`SessionInfo.cwd` "Always an absolute path") |
| `ACP-LIST-001` | `:82,94` | `:84,96` |
| `ACP-LIST-002` | `:84-87,166` | `:86-89,168` |
| `ACP-LIST-003` | `session-list.mdx:174; error.mdx:47` | `session-list.mdx:176; error.mdx:47` (error.mdx line 47 keeps the "invalid `session/list` cursor" sentence; the line only gained a trailing `set_title` sentence) |
| `ACP-ARCHIVE-001` | `:229` | `:232` |
| `ACP-ARCHIVE-002` | `:254` | `:257` |
| `ACP-ARCHIVE-003` | `:231,244-250; session-archive.mdx:112 (Draft RFD)` | `:234,247-253; session-archive.mdx:112 (Draft RFD)` (RFD file unchanged in range, still Draft) |
| `ACP-ARCHIVE-004` | `:252` | `:255` |
| `ACP-ARCHIVE-005` | `session-list.mdx:260; error.mdx:69` | `session-list.mdx:263; error.mdx:72` (error.mdx gained lines above it: set_title paragraph, `session/options` bullet) |
| `ACP-ARCHIVE-006` | `:261; session-archive.mdx:112 (Draft RFD)` | `:264; session-archive.mdx:112 (Draft RFD)` |

`ACP-LIST-004` cites `subagents.mdx:430` and `rfds/subagents.mdx` (Preview RFD at base, Completed at target); it does not cite this doc, so it belongs to the subagents researcher. Not re-derived here.

All schema pointers these rows use still resolve at `schema/v1/schema.unstable.json`: `ListSessionsRequest`, `ListSessionsResponse`, `SessionArchiveFilter`, `ArchiveSessionRequest/Response`, `UnarchiveSessionRequest/Response` are byte-identical between base and target. `SessionInfo` has one change (see Discrepancies); its `archived` property is unchanged.

## Citation-only changes: ledger entries (`spec-tracker/maps/v1.toml`)

| Toml line | Statement (short) | Old citation | New citation |
|---|---|---|---|
| 155 | Agents SHOULD enforce reasonable page sizes | `session-list.mdx:175` | `:177` |
| 160 | `session/list` only discovers sessions | `:221` | `:224` |
| 165 | `archived` filter combines with `cwd`, before pagination | `:252` | `:255` |
| 170 | Archive state persists across connections/restarts | `:258` | `:261`; the reason text embeds "(line 257)" for the MAY-reject sentence, now `:260` |
| 595 | `session/archive` of loaded session cancels work | `:256` | `:259` |
| 600 | `session/status` reports archived as `saved`, `-32002` | `session-list.mdx:259; error.mdx:68; session-status.mdx:126,130 (Draft RFD)` | `session-list.mdx:262; error.mdx:70; session-status.mdx:126,130 (Draft RFD)` (RFD unchanged, still Draft) |

Reasons for all six remain valid: the text of each rule is unchanged and no TCK capability changed. Entry 170's reason says "a follow-up SKIPpable row can cover it" (load/resume half); unchanged by this update.

## New / changed / removed

- Changed text, tier or capability gate: none.
- Removed: none.
- New required: none.
- New deliberate non-requirement: none required. The `<Note>` at `session-list.mdx:63-65` ("Clients can rename sessions with `session/set_title`") is permissive prose; the testable rules live in `session-titles.mdx` and `error.mdx:47,54-56` and are the session-titles researcher's.

### D1 (optional): `ACP-LIST-005`, `SessionInfo.additionalDirectories` entries are absolute

- Trigger: the same-range keyword sweep changed the `SessionInfo.additionalDirectories` schema description from "Each path must be absolute." to "Each path **MUST** be absolute." (`schema/v1/schema.unstable.json#/$defs/SessionInfo/properties/additionalDirectories`, description). The doc text at `session-list.mdx:141-147` is silent on absoluteness, so the schema is the only source and the sweep makes it an explicit MUST. This rule existed before (lowercase) and was never a row.
- Proposed: id `ACP-LIST-005`; tier CAPABILITY; capability `agentCapabilities.sessionCapabilities.additionalDirectories` (also needs `list`; SKIP without it).
  Text: "Every `additionalDirectories` entry present on a `SessionInfo` in a `session/list` result is an absolute path (POSIX `/...`, a Windows drive path, or a UNC path). The field may be omitted (MAY); omitted passes."
  Citation: `schema/v1/schema.unstable.json#/$defs/SessionInfo/properties/additionalDirectories; docs/protocol/v1/draft/session-list.mdx:141-147`.
- Observation: needs an agent that lists a session for which it holds additional roots. The TCK already issues `session/new` with an absolute `additionalDirectories` entry for `ACP-SESSION-*` (`requirements.py:693-697`); then `session/list` (cwd filter) and check any returned `additionalDirectories` of that session, plus every other entry in the page. SKIP when the field is absent everywhere (agent chose not to report; MAY) or list does not return the session. A relative entry is a FAIL.
- If rejected: record an explicit non-decision; do not add a ledger entry resting on "the TCK does not do X".
- Mirror: v2 has `ACP-LIST-204` for `cwd`; a v2 analogue is for the v2 researcher to derive separately.

## Test impact

- `src/tck/v1/requirements.py`: citation strings of the 10 rows above (and the `@ revision` stamps via the update tooling). No row text, tier or capability changes.
- `spec-tracker/maps/v1.toml`: 6 ledger citations (and the line reference inside entry 170's reason).
- Tests/fixtures/CLI expectations: no behavioural change, so `tests/v1/cli/_expectations.py` and the archive/list fixtures (`tests/fixtures/agents/v1/archive_*`, `list_ignores_bad_cursor.py`, `delete_*`) need no change, unless D1 is accepted: then a new `ACP-LIST-005` expectation, a conforming-fixture behaviour (report absolute `additionalDirectories`) and one violating fixture (relative entry), plus the README "What is covered" count/wording if it lists list rows.
- Docs: nothing in `docs/` or README is stale because of this doc alone.

## Discrepancies

- Spec doc vs schema (non-conflicting): `session-list.mdx:141-147` does not say additionalDirectories entries must be absolute; the schema does (now MUST). Not a conflict; relevant only to D1.
- `ACP-ARCHIVE-003`/`-006` rest on a Draft RFD (`session-archive.mdx:112`, "Agents that advertise `archive` **MUST** support all three values") while the doc (`:255`) only says an unsupported value MUST be rejected with `-32602`; the doc table (`:247-253`) lists three values without saying an archive-advertising agent must support all. Pre-existing, unchanged by this update; those rows already FAIL on the RFD rule, which the docs-precedence rule would normally cap. Flag for the orchestrator only if a retier pass covers Draft-RFD-backed rows.
- Registry citation `error.mdx:69` for `ACP-ARCHIVE-005` was line 69 at base too (the archive bullet), so it was correct, now 72.
- None found between spec docs, schema and the SDKs for the rules in this doc.

## Open questions

- Session-titles researcher: `error.mdx:47` and `error.mdx:54-56` now give `session/set_title` error rules (`-32602` rejected title, `-32002` unknown session, need not be active); `session-titles.mdx:8,51` states `session/list` and `session_info_update` report titles regardless of `sessionCapabilities.title`. Possible interplay with `ACP-LIST-*`: none needed from this doc.
- Pre-existing coverage gaps in this doc (not caused by the update, so not classified as new): positive `cwd` filter (`:86-89`), `session_info_update` field semantics (`:201-209`), `additionalDirectories` reporting (`:141-147`, D1). Orchestrator decides whether to route them to a later round.
- The Archived sessions section is still headed "(unstable)" and archive remains unstable (rows cite `schema.unstable.json`); nothing in this doc was stabilized in range.
