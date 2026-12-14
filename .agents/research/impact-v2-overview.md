# Impact: v2 `docs/protocol/v2/draft/overview.mdx` (core), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (base
`3ea94133bb4e7cfdb1105df75660ff83e66acf62`), read-only; acp-tck @ branch `spec-update-6cfd016` (e44fea0).
Reference SDKs not consulted: every rule below is stated in the docs.
**Confidence:** high for citations and classifications; medium for the proposed new rows (tier and probe design
are proposals for the user to decide).

All `overview.mdx:N` below are target line numbers in `docs/protocol/v2/draft/overview.mdx` unless marked "base".

## Answer

Registry rows citing the doc: 12. Ledger entries: 2. Core-doc map entry: 1.

| Category | Count | Items |
|---|---|---|
| unchanged | 0 rows | (every citing row needs at least a line shift) |
| citation-only change | 12 rows + 2 ledger | CANCEL-205, JSONRPC-001, -002, -003, -202, -005, BATCH-209, LIST-204, PLAN-003, EXT-001, ERROR-001, ERROR-006; ledger `overview.mdx:239`, ledger proxy chains `overview.mdx:269` |
| changed text/tier/gate | 0 in this doc's rows | ERROR-006 *probe set* is a decision (D2). Stale "Unstable" prose in rows owned by other units is flagged below |
| removed | 0 | |
| new | 1 recommended + 3 candidates | JSONRPC-203 (null-id request), CONFIG-213 (set_config_option retry), title retry, AUTH login retry |
| new deliberate non-requirement | 2 (+1 deferred, to coordinate) | "no effect beyond the first" for idempotent/read-only requests; "Not retried" notifications are not resent; (session/rewind retry, Deferred) |
| map fix | 1 | `spec-tracker/maps/v2.toml:145` `"Communication Model"` -> `"Communication model"`; propose adding `"Retrying requests"` |

**Decisions for the user:**

- **D1.** Add `ACP-JSONRPC-203` (ADVISORY): a message with `method` and `id: null` gets `-32600` with `id: null`,
  not silence. The probe breaks a client MUST on purpose. Recommended.
- **D2.** Extend ACP-ERROR-006's probe set (MANDATORY, error.mdx:44) with `auth/status` (no
  `capabilities.auth.status`) and `session/set_title` (no `capabilities.session.title`). Both are now stable optional
  methods (overview.mdx:129-135, 157-163). Coordinate with the error.mdx and session-titles units.
- **D3.** Retry-table rows: which of CONFIG-213, the title retry, and the AUTH login retry to add. All would be
  ADVISORY, since the table uses no RFC keyword for agent behaviour.
- **D4.** v2 "Draft" wording: upstream now tags the v2 protocol group **Preview**. The TCK still cites the hidden
  draft tree, so the suite's target is unchanged. Statements that "v2 is Draft" are now inaccurate (list below).

## Citation-only changes

Line map, base -> target: base <=17: +2; base 18-124: +3; base 126-144: +12; base 145-193: +37; base 214-219: +47;
base >=220: +102; base 257-269 (unstable table, 13 lines) -> 359-370 (12 lines).

| Id / entry | Old (base) | New (target) | Check |
|---|---|---|---|
| ACP-CANCEL-205 | `overview.mdx:13,151-153,231` | `overview.mdx:15,188-190,333` | same text |
| ACP-JSONRPC-001 | `:15-17,237` | `:17-19,339` | same text |
| ACP-JSONRPC-002 | `:15-17,229-230` | `:17-19,331-332` | same text |
| ACP-JSONRPC-003 | `:10,231` | `:12,333` | same text |
| ACP-JSONRPC-202 | `:15-19` | `:17-19,22` | Use `17-19,22`, not `17-22`, so the new receiver sentence at :20 (for JSONRPC-203) stays out of this sender row |
| ACP-JSONRPC-005 | `:225-231` | `:327-333` | same text ("Error handling") |
| ACP-BATCH-209 | `:21` | `:24` | same text |
| ACP-LIST-204 | `:222` | `:324` | same text ("Argument requirements") |
| ACP-PLAN-003 | `:222` | `:324` | Overview part only. See the stale-prose note below |
| ACP-EXT-001 | `:227` | `:329` | same text |
| ACP-ERROR-001 | `:227-231` | `:329-333` | same text |
| ACP-ERROR-006 | `:60,141-142` | `:63,153-154` | same text (`session/*` need `capabilities.session`; `session/delete` needs `session.delete`). If D2 is taken, add `:129-135,157-163` |
| ledger `v2.toml:357` (null equivalence) | `overview.mdx:239` | `overview.mdx:341` | same text |
| ledger `v2.toml:950` (proxy chains) | `overview.mdx:269; docs/rfds/proxy-chains.mdx:235,236,304,305 (Draft RFD)` | `overview.mdx:370; docs/rfds/proxy-chains.mdx:235,236,307,308 (Draft RFD)` | Table row unchanged. RFD still Draft (docs.json). RFD lines 304-305 moved to 307-308 with the same text |

Map: `spec-tracker/maps/v2.toml:145` must read `"Communication model"` (heading at overview.mdx:10). The re-vendor
slice fixes this. **Proposal:** add `"Retrying requests"` to the `sections` list. It holds cross-cutting rules
that prompt-lifecycle, tool-calls, session-setup and session-delete restate, which is the map's stated reason for
core sections. Optionally also add `"Agent > Optional methods"`, which now carries the capability gates ERROR-006
relies on.

## Audit of every rule in the doc (target)

| Lines | Rule | Classification |
|---|---|---|
| 8 | RFC 2119/8174 keywords apply "when, and only when, they appear in all capitals", in the protocol pages **and schema descriptions** | New framing statement, not a row. It confirms the TCK's existing practice that a declarative without a keyword is ADVISORY. It also makes all-caps keywords in schema `description`s normative. The orchestrator should tell schema-facing units: a MUST that appears only in a `description` is MANDATORY-eligible. Optional: cite `overview.mdx:8` in `docs/requirements.md` as the basis for the "no RFC keyword" convention |
| 12-15 | JSON-RPC 2.0; notifications get no response | unchanged (JSONRPC-003, CANCEL-205) |
| 17-19 | request ids string/int, never null; error `id: null` only if undeterminable | unchanged (JSONRPC-002, -202) |
| **20** | "A receiver rejects a message that has a `method` and an `id` of `null` with `-32600` (Invalid request) and `id: null`. It does not treat the message as a notification." | **new**: JSONRPC-203 (below) |
| 22 | each side picks ids; MUST NOT reuse a pending id | unchanged (JSONRPC-202) |
| 24 | no batches | unchanged (BATCH-209; transports unit) |
| 26-55 | Message flow (headings now sentence case) | unchanged, no rows (illustrative) |
| 63 | non-empty `authMethods` => MUST implement `auth/login` and `auth/logout`; `session/*` need `capabilities.session` | unchanged (ERROR-006; AUTH rows cite authentication.mdx) |
| 65-125 | baseline method list | unchanged |
| 129-135 | **new** optional `auth/status` "(requires the `auth.status` capability)" | Moved from the unstable table (base :265) into the optional methods. The feature stabilized (commit d122e487). No new row of its own (authentication unit). Feeds D2 |
| 138-155 | `session/set_config_option`, `session/delete` | unchanged |
| 157-163 | **new** optional `session/set_title` "(requires the `session.title` capability)" | Moved from the unstable table (base :264). Stabilized (ad189164). Session-titles unit. Feeds D2 |
| 165-180 | **new** `tool_call/cancel`, `terminal/cancel` "(required when the Agent advertises `capabilities.cancel` on a tool call / terminal)" | Listing only. The rules live in tool-calls.mdx (TOOLCANCEL-*, TERMCANCEL-*, gate `inferred:toolCallCancel` / `inferred:terminalCancel`). Unchanged. Optional extra citation `overview.mdx:165-180` on TOOLCANCEL-201 / TERMCANCEL-201 |
| 184-191 | `session/cancel` notification | unchanged (CANCEL-205) |
| 195 | "agents" -> "Agents" | cosmetic |
| 199-218 | Client `session/request_permission`, `elicitation/create` | unchanged (client-side) |
| 231-238 | **new** Client notification `auth/status_update` | Listing only. Rules are in authentication.mdx (ledger `v2.toml:430` covers "SHOULD send ... when status changes"). No change here |
| 240-261 | `session/update` kinds, now including "unstable session rewinds" (`/rfds/session-rewind`, Draft RFD) | Listing only. Schema validation already covers the shape. See open question Q2 |
| 265 | `$/cancel_request` either side | unchanged (cancellation unit) |
| **267-320** | **new "Retrying requests"** | Audited in its own section below |
| 324 | absolute native paths, not URIs (MUST) | unchanged (LIST-204, PLAN-003, others) |
| 325 | line numbers 1-based | unchanged. Schema enforces it (`ToolCallLocation.line` has `minimum: 1`), so the schema rows cover it |
| 329-335 | error handling | unchanged (JSONRPC-002/-005, ERROR-001, EXT-001) |
| 339-343 | camelCase / snake_case / envelope; null equivalence; `_` enum fallbacks | unchanged (schema validation; ledger :341; ENUM rows) |
| 347-353 | extensibility summary | unchanged |
| 357-370 | unstable features table | **Changed.** Removed: Session titles, Auth status, Plan operations (all stabilized; the RFDs `session-set-title`, `get-auth-state`, `plan-operations` are now Completed). Added: Session rewind (Client `session.rewind`, Draft RFD) and Quota (Agent `quota`, `-32003`, Draft RFD). Session fork now has a draft page. Session options now also cover `configOptions` on `session/fork`. Only the proxy-chains ledger entry cites this table here (citation-only). See stale prose below |

### Stale "Unstable" prose (owned by other units, flagged only)

The overview no longer lists session titles, auth status or plan operations as unstable. These rows still say
"Unstable feature" or cite the RFD as Draft/Preview:

- `ACP-LIST-208` (`src/tck/v2/requirements.py:2884`, also `docs/rfds/session-set-title.mdx:156 (Draft RFD)`, which is
  now Completed) and `ACP-LIST-209` (:2906): session-titles / session-list units.
- `ACP-PLAN-003` (:4298 "Unstable feature", and `docs/rfds/plan-operations.mdx:64,196 (Preview RFD)`, which is now
  Completed): agent-plan unit.
- Ledger `v2.toml:946`: the `session/set_title` entry's reason is "Deferred unstable method", which no longer holds
  now that the method is stable. Session-titles unit.

## Retrying requests (overview.mdx:267-320): per-rule audit

Framing (:269-276): four classes. Agent-relevant meanings: Idempotent (:273) "Sending the request again with the
same parameters has no effect beyond the first. ... The response reports current state." Keyed (:274) "The Agent
recognizes retries while it retains the key." Not retried (:276) "The sender doesn't send it again." The only
keywords are **MAY**s, and they grant the *sender* permission to retry. No sentence about the agent's answer has a
keyword, so every agent-side rule derived from this section is at most **ADVISORY** (per :8).

| Line | Method / rule | Agent-side content | Classification |
|---|---|---|---|
| 282 | `initialize` | repeat before the first other request; latest successful one applies | unchanged: restates initialization (INIT-210/211/215). Optional secondary citation |
| 283 | `auth/login` Idempotent | "Leads to the same authenticated state. The Agent may show the user a second login flow." | **new candidate** AUTH-212 (D3) |
| 284 | `auth/logout` | "Succeeds when the authenticated state has already ended." | covered by ACP-AUTH-211. Its primary SHOULD is authentication.mdx:276 at target; the row cites :273, so the authentication unit should fix it. Optional secondary citation `overview.mdx:284` |
| 285, 290, 299 | `auth/status`, `session/list`, `session/status`, `session/options`, `providers/list`, `quota/status` read-only | no side effects | **new ledger** L1 (with :273). `auth/status` and `session/status` are already ledgered (v2.toml:400, :940) |
| 286 | `session/new` Duplicating | Agent can discard a session that was never prompted | no agent obligation (MAY-like, session-setup) |
| 287 | `session/resume` | "Synchronizes the session again" | covered by ACP-RESUME-216 (session-setup.mdx). Optional secondary citation |
| 288 | `session/prompt` Keyed | | prompt-lifecycle "Retrying a prompt" unit (IDEM rows at requirements.py:1236-1346) |
| 289 | `session/set_config_option` | "Sets the same value and returns the complete current options." | **new candidate** CONFIG-213 (D3). The only source is this table: session-config-options.mdx has no retry sentence |
| 291 | `session/close` | "Succeeds." | covered by ACP-CLOSE-003 |
| 292 | `session/delete` | "Succeeds. A Client treats `-32002` as a successful delete." | covered by ACP-DELETE-002 (error.mdx:58 SHOULD) |
| 293 | `session/set_title` | "Sets the same value again." | **new candidate** title retry (D3) |
| 294 | `tool_call/cancel`, `terminal/cancel` | no second effect; after final/exit the retry gets `-32602` | covered by TOOLCANCEL-210/211, TERMCANCEL-210/211 (tool-calls.mdx). Consistent |
| 295 | `session/fork` Duplicating (Draft only) | | no agent obligation |
| 296 | `session/rewind` (Draft only) | a retry after it took effect gets `-32602` | **coordinate** (Q2). Proposed Deferred ledger L3 |
| 297 | `session/archive`/`unarchive` (Draft only) | "Succeeds." | covered by ACP-ARCHIVE-005 |
| 298 | `providers/set`/`disable` (Draft only) | "Sets the same value again." | folded into L1. Calling `providers/set` is unsafe on a real agent (the same reason as ledger v2.toml:957) |
| 300-301, 309 | `mcp/message`, `proxy/*` | defined by MCP / the carried message | out of scope (existing ledger v2.toml:950 for proxies; MCP-over-ACP rows) |
| 307-308 | agent-sent `session/request_permission`, `elicitation/create` Idempotent | The **agent** MAY resend. After connection loss the agent "reestablishes or resolves" pending requests (session-setup) | Pure MAY on the agent: no row or ledger (`docs/requirements.md:151`). Mock-client note: a re-sent permission request with the same params must be answered like any other. Reconnect is session-setup's (stdio has no second connection) |
| 315-316 | `session/cancel`, `$/cancel_request` Not retried | "Receivers ignore a request ID that is unknown or already answered." | client rule / covered by ACP-CANCEL-211, ACP-JSONRPC-006 (cancellation.mdx) |
| 317-320 | agent-sent `session/update`, `elicitation/complete`, `auth/status_update`, `quota/status_update` Not retried | the sender doesn't send it again | **new ledger** L2 |

"**Draft only.**" in these rows marks features of the unstable schema. The TCK verifies against that schema, so
these rows apply to the TCK under their features' gates.

## New rows (proposals)

### ACP-JSONRPC-203 (recommended, D1)

- **Text:** "A message that has a `method` and `id: null` is rejected with exactly one error response with code
  `-32600` and `id: null`. It is not treated as a notification (silence FAILs) or as a request (a result, or an
  error with another code, FAILs). ADVISORY: the receiver sentence carries no RFC keyword. The probe breaks the
  client MUST that request ids are never `null` (overview.mdx:17) on purpose, because the docs define the agent's
  answer to exactly this message."
- **Tier:** ADVISORY, capability None. Same reasoning as ACP-BATCH-209 (receiver clause without a keyword).
- **Citation:** `docs/protocol/v2/draft/overview.mdx:17-20; docs/protocol/v2/draft/error.mdx:29;
  schema/v2/schema.unstable.json#/$defs/RequestId`.
- **Observation:** after `initialize`, send raw `{"jsonrpc":"2.0","id":null,"method":"_tck/null_id","params":{}}`.
  Using a `_`-prefixed method keeps the probe universal and harmless: a receiver that treats the message as a
  request answers `-32601` (wrong code, FAIL), and one that treats it as a notification stays silent (FAIL).
  Collect replies for one per-response timeout. Then confirm the connection still works (ACP-JSONRPC-005 judges
  that). The probe does not overlap ACP-INFO-INVALIDREQ-001, which sends `{"foo":"bar"}`. That INFO row's text
  can stay, optionally noting that the null-id case is now defined.
- **Upstream intent:** commit f8cbc45e ("say how a receiver handles a request with a null ID", #2875) says this
  "matches ... what the TypeScript and Rust SDKs already do on v2 connections". Python SDK behaviour was not
  checked.

### ACP-CONFIG-213 (candidate, D3)

- **Text:** "`session/set_config_option` sent again with the same parameters after a successful one succeeds and
  returns the complete current options with the option at the same value: the second response's
  `(configId, currentValue)` pairs equal the first's. SKIPs when no `configOptions` are advertised, the first set
  fails, or a `config_option_update` arrives between the two calls."
- **Tier:** ADVISORY. Citation `overview.mdx:273,289`, plus session-config-options.mdx for the response shape.
- **Observation:** choose a value different from `currentValue` (so the first call is a real change), send it
  twice, and compare. Reuse ACP-CONFIG-209's option-picking helpers.

### Title retry (candidate, D3; prefix to agree with the session-titles unit, e.g. `ACP-LIST-210`)

- **Text:** "`session/set_title` sent twice with the same title on a fresh session succeeds both times, and the
  second response's `title` equals the first's. SKIPs without `capabilities.session.title` or when the first call
  fails."
- **Tier:** ADVISORY. Citation `overview.mdx:273,293; schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse`.

### ACP-AUTH-212 (candidate, D3; risky)

- **Text:** "A second `auth/login` with the same `methodId` right after a successful one succeeds (same
  authenticated state). SKIPs without `--auth-method` or when the first login fails."
- **Tier:** ADVISORY. Citation `overview.mdx:273,283`.
- **Caveat:** the same table cell says "The Agent may show the user a second login flow", so the probe can trigger
  a second interactive flow in an unattended run. If that risk is unacceptable, use ledger "Deferred: may require
  a second interactive user login", not a TCK-choice reason.

## New deliberate non-requirements (proposed ledger entries, `spec-tracker/maps/v2.toml`)

- **L1.**
  `citation = "docs/protocol/v2/draft/overview.mdx:273,285,290,298,299 @ 6cfd016a..."`
  `statement = "An idempotent request sent again with the same parameters has no effect beyond the first, and read-only requests (`auth/status`, `session/list`, `session/status`, `session/options`, `providers/list`, `quota/status`) have none."`
  `reason = "Not observable in general: a client cannot enumerate the agent's state to show that a repeat changed nothing. The observable answers to repeats are rows (ACP-CLOSE-003, ACP-DELETE-002, ACP-ARCHIVE-005, ACP-AUTH-211, ACP-RESUME-216, ACP-TOOLCANCEL-210/211, ACP-TERMCANCEL-210/211, plus any D3 rows). Repeating `providers/set`/`providers/disable` needs a persistent configuration change, which is unsafe on a real agent."`
- **L2.**
  `citation = "docs/protocol/v2/draft/overview.mdx:276,317-320 @ ..."`
  `statement = "Notifications are not retried: the Agent does not send a `session/update`, `elicitation/complete`, `auth/status_update` or `quota/status_update` again."`
  `reason = "Not decidable: a resent notification is wire-identical to a legitimate new one with the same content (upserts repeat state, and chunks can legitimately repeat text)."`
- **L3 (coordinate with the session-rewind owner, Q2).**
  `citation = "docs/protocol/v2/draft/overview.mdx:296,363 @ ..."`
  `statement = "A `session/rewind` retried after it took effect gets `-32602`, because the rewind invalidated its cursor."`
  `reason = "Deferred: `session/rewind` is described only by the Draft RFD `rfds/session-rewind` (untracked) and has no draft page defining a successful rewind, which this answer requires first."`
  Drop this if the rewind owner proposes a row instead.

## v2 "Preview" label (changelog #2961)

- Upstream commit 2d9c2c26 ("docs: move ACP v2 to Preview") changed `docs/docs.json` for the `v2` protocol group
  from `"tag": "Draft"` to `"tag": "Preview"` (`docs/docs.json:129-130` target). It also moved the `rfds/v2/*`
  group to Preview and started the v2 schema's beta releases (`schema/v2/Cargo.toml:3` `version = "2.0.0-beta.7"`).
  The commit message says: "Preview carries no stability contract. v2 is ready to build on and is not frozen."
  The Rust schema crate says "This version is in Preview and can still change"
  (`agent-client-protocol-schema/src/version.rs:26`).
- The pages the TCK cites, `docs/protocol/v2/draft/*`, are still in the hidden group
  `"Draft: In Progress and May Change"` (`docs/docs.json:157-159`). The TCK still verifies against
  `schema.unstable.json`. This mirrors v1, where the TCK also targets the draft tree and unstable schema of a
  released version. **So what the TCK checks is unchanged. Only how the docs describe it is now inaccurate.**
- **Recommended wording:** "v2 is in Preview upstream (schema `2.0.0-beta.N`). The TCK checks the v2 *draft* pages
  and the unstable schema, which may still change."
- **Hits to update** (docs-current rule):
  - `src/tck/v2/schema/VENDORED.md:6-8` ("**v2 is Draft** (schema version `2.0.0-alpha.16` ...)"); the version
    also changes in the re-vendor slice;
  - `docs/development.md:15` ("ACP v2 (Draft)");
  - `CLAUDE.md:8` ("`src/tck/v2/` (Draft)");
  - `src/tck/__init__.py:32` (CLI help "2 is the Draft ...");
  - module docstrings `src/tck/v2/__init__.py:1`, `src/tck/v2/plugin.py:1`, `src/tck/v2/protocol.py:1`;
  - `README.md:19` ("tracks a draft version of the protocol") is still literally true, since the suite tracks the
    draft tree. Optionally clarify it as "the draft pages of v2, which is in Preview upstream".
- This does not change RFD stage handling. In `docs/spec-updates.md:43` the example "`rfds/v2/*` pages in
  'Draft > v2'" is stale: they are now under "Preview > v2". That belongs to the RFD-tracking units / spec-updates
  doc owner.

## Test impact

- Citation strings: 12 rows in `src/tck/v2/requirements.py` (lines 1890, 2101, 2116, 2141, 2172, 2186, 2205,
  2799, 4304, 4988, 5130, 5178) and 2 ledger entries (`v2.toml:357`, `:950`), plus the commit pin. No test logic
  changes for these.
- `spec-tracker/maps/v2.toml:145` section rename. Optionally add the `"Retrying requests"` section.
- D1: new test in `src/tck/v2/conformance/test_jsonrpc.py`, which needs a raw-send helper (`agent.send_raw` exists;
  see test_informational.py:129). Fixtures: the v2 conforming agent (`tests/fixtures/agents/v2/conforming.py`)
  must answer null-id requests with `-32600`/`id: null`. Add a non-conforming fixture variant (silent, or
  `-32601`). README "What is covered" for v2 gains a line.
- D2: `_OTHER_GATED` in `src/tck/v2/conformance/test_errors.py:153-160`, the ERROR-006 row text, and the docstring.
  The v2 conforming fixture must answer `-32601` for unadvertised `auth/status` / `session/set_title`.
- D3: new tests in the config / session-list / auth test modules. Fixture support: idempotent set_config_option
  and set_title, and a second login.
- v2 wording: docs and docstrings only.

## Discrepancies

1. Retry table, `auth/login` (:283): the class is "Idempotent" ("no effect beyond the first", :273), but the cell
   allows "a second login flow". This is an internal tension and the reason AUTH-212 is risky.
2. Retry table, `tool_call/cancel`/`terminal/cancel` (:294) and `session/rewind` (:296): classed Idempotent ("The
   response reports current state"), yet a retry after the fact gets an error (`-32602`). This matches tool-calls.mdx
   and the existing TOOLCANCEL/TERMCANCEL-210/211 rows. It is a wording tension, not a conflict.
3. `session/delete` (:292) "Succeeds" while clients treat `-32002` as success. This matches error.mdx:58 (agent
   SHOULD succeed) and ACP-DELETE-002. No conflict.
4. A docs page links to a Draft RFD for behaviour (`session_rewound` at :260, the rewind retry at :296, the rewind
   unstable row at :363), and no draft page defines rewind.
5. ACP-AUTH-211 cites `authentication.mdx:273`, but the "SHOULD respond with the same empty result" sentence is at
   :276 at target. Authentication unit.

## Open questions

- **Q1.** For the error.mdx unit: ERROR-006 also omits `session/status` (`session.status`) and the new
  `quota/status` (`quota`). Both are capability-gated and read-only, so they are safe probes under error.mdx:44.
  Was the omission deliberate?
- **Q2.** For the session-rewind / prompt-lifecycle owner: rewind is gated on a **Client** capability
  (`session.rewind`, overview.mdx:363). The TCK client never advertises it. Does any row catch an agent that sends
  `session_rewound`, or answers `session/rewind`, without that client capability? Also decide L3 vs a row.
- **Q3.** For the session-titles unit: since titles are stable, should the set_title `-32002`/`-32602` answers in
  ledger v2.toml:946 become rows? Its "Deferred unstable method" premise is gone.
- **Q4.** For the orchestrator: whether to add `"Retrying requests"` (and `"Agent > Optional methods"`) to the
  core-doc sections in `spec-tracker/maps/v2.toml`.
