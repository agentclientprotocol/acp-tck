# Impact: v2 `docs/protocol/v2/draft/security.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** `agent-client-protocol-2` @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (base `3ea94133`); TCK `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `docs/requirements.md`. Reference SDKs not consulted (no runtime-behaviour question; every rule is stated in prose).
**Depth:** full audit (every rule in the 81-line doc, every registry row and ledger entry citing it).
**Confidence:** high.

## Answer

The registry has **no row** that cites `security.mdx`. Its only footprint is 7 ledger entries in `spec-tracker/maps/v2.toml` (lines 678-705, 954-957).

| Category | Count |
|---|---|
| unchanged | 2 ledger entries (`:13` info, `:81` provider headers) |
| citation-only change | 4 ledger entries (`:40`->`:41`, `:44`->`:45`, `:49,50,51`->`:50,51,52`, second `:59`->`:60`) |
| changed text | 1 ledger entry (first `:59` entry, re-cited `:60`, loses "and elicitations") |
| removed | 0 |
| new requirement (row) | 1 proposed: `ACP-PERM-205` (reject_once MUST NOT perform), shared with the tool-calls unit |
| new deliberate non-requirement | 2 proposed ledger entries (reject_always half; elicitation bind MUST) |
| new rule, bound to clients only (leave out of ledger) | 1 (Markdown plan `path`) |

Decisions for the user:
1. Add `ACP-PERM-205` (selected `reject_once` -> the subject tool call is never `completed`). `security.mdx:12` and `tool-calls.mdx:350-352` state the same rule, so one row serves both units. The orchestrator must dedupe with the tool-calls impact report.
2. Accept the two new ledger entries below (the `reject_always` half, and the multi-user elicitation `MUST` bind).
3. Confirm the Markdown plan `path` rule is left out of the ledger (it binds Clients only, `docs/requirements.md:152`).

## Requirements (full rule list of the doc at target, classified)

| # | Rule (target line) | Binds | Registry / ledger status | Classification |
|---|---|---|---|---|
| 1 | `:10` Agent runs with its process permissions; ACP does not sandbox | statement | none | unchanged, not a rule |
| 2 | `:11` Treat Agent-authored strings/URIs/paths as untrusted | Clients (guidance, no keyword) | none | unchanged |
| 3 | `:12` Agent **MUST NOT** perform the operation after a `reject_once`/`reject_always` selection | Agent | none | **new** (replaces the removed "advisory" sentence) |
| 4 | `:13` Implementations **SHOULD NOT** use `info` for security decisions; Clients **SHOULD** identify the Agent from launch config | Impl/Client | ledger `:13` | citation unchanged (line `:13` untouched) |
| 5 | `:21-29` Rendering rules (SHOULD / SHOULD NOT / MAY) | Clients | none | unchanged except heading/anchor; client-bound, leave out |
| 6 | `:35,37,38,39` URI fetch rules | Clients | none | unchanged text; client-bound, leave out |
| 7 | `:36` Icon `src` is the only URI a Client **MAY** fetch without user action; MUSTs on `https:`/`data:`, no credentials, redirects, PNG/JPEG | Clients | none (ledger entry on schema `Icon/properties/src` is agent-side and unrelated) | text change `may`->**MAY** only (keyword sweep); client-bound, leave out |
| 8 | `:40` Clients **SHOULD NOT** read a Markdown plan `path` outside the root set without user action | Clients | none (was at base `:80` under "Unstable features", never in ledger) | moved/stabilized; client-bound, leave out |
| 9 | `:41` Agents **SHOULD** apply root set and fetch rules to URIs in prompts | Agent | ledger (was `:40`) | citation-only change |
| 10 | `:45` Implementations **SHOULD NOT** put credentials in `_meta` | Impl | ledger (was `:44`) | citation-only change |
| 11 | `:46` IDs are not credentials | statement | none | unchanged |
| 12 | `:50,51,52` Agents SHOULD treat content as data; request permission before off-machine send / writing control files | Agent | ledger (was `:49,50,51`) | citation-only change |
| 13 | `:53,54` Clients SHOULD NOT act on Agent-authored text; system prompt weight; Agents MAY reject | Clients / MAY | none | unchanged, leave out |
| 14 | `:58,59` Intermediary rules | Clients / intermediaries | none | unchanged, leave out |
| 15 | `:60` multi-user Agent SHOULD scope `session/list`, session-naming requests and permission requests; `-32002` / not listed / delete no-op | Agent | ledger `:59` (first entry) | **changed text** |
| 16 | `:60` multi-user Agent **MUST** bind each elicitation to the receiving connection and the verified user | Agent | none (elicitation.mdx:99-101 / base :79-81 also has no ledger entry) | **new at this doc** (was a SHOULD "scope ... elicitations to the user"); elicitation.mdx text unchanged |
| 17 | `:60` multi-user Agent SHOULD authorize `cwd`/`additionalDirectories`/`mcpServers`; SHOULD NOT launch unpermitted stdio MCP servers | Agent | ledger `:59` (second entry) | citation-only change |
| 18 | `:64` Custom transports SHOULD document security considerations | Transport authors | none | unchanged, leave out |
| 19 | `:77` Residual risk (statement) | statement | none | "an Agent can act without asking" still there; unchanged |
| 20 | `:81` Agents **SHOULD NOT** return provider `headers` from `providers/list` | Agent | ledger (`:81`) | unchanged: line number is still `:81` (+1 from the insert at `:40`, -1 from the removal) |

Heading renames: `## Trust Model` -> `## Trust model` (anchor `#trust-model`, same slug). No registry/ledger citation uses an anchor into this doc, so nothing breaks. Inbound links to `security.mdx` from `content.mdx` (`#rendering-agent-content`, `#uris-and-remote-resources`) and `overview.mdx:374` are anchors that still exist.

## Details

### New rule 3: honoring a rejection (`security.mdx:12`)
Quote: "The Agent enforces [permission decisions](/protocol/v2/draft/tool-calls#requesting-permission). If the user selects a `reject_once` or `reject_always` option, the Agent **MUST NOT** perform the requested operation. A Client cannot prevent a malicious Agent from acting without permission."
- Replaces base `:12`: "Permission requests are advisory: the Agent performs operations and is responsible for honoring the user's decision."
- Docs-stated MUST, not RFD-only, so the tier cap does not apply. It is the same rule as `tool-calls.mdx:350-352` (new at target): "If the selected option's `kind` is `reject_once` or `reject_always`, the Agent **MUST NOT** perform the requested operation" and `tool-calls.mdx:381` "Both reject kinds deny the current operation." Secondary context: `rfds/v2/permission-requests.mdx` "Honoring the decision" section (Preview RFD, added in range; includes a test sketch with a marker file).
- At base no docs rule said this for a *selected* reject; only the `cancelled` rule (`tool-calls.mdx:344`, base :340) and the unknown-option / unknown-outcome rules existed, which is what `ACP-PERM-203/002/204` cover.

### Proposed new row `ACP-PERM-205` (shared with the tool-calls unit)
- Tier: `CAPABILITY`, `capability="capabilities.session"` (same gate as `ACP-PERM-203`); the rule only applies when the agent sends a permission request, which is itself a MAY, so SKIP when none with a `tool_call` subject is observed. Not `MANDATORY`.
- Text: after the mock client answers a `session/request_permission` whose `subject` is a `tool_call` X with `selected` naming the offered `reject_once` option, the agent never reports X `completed` later in the turn. SKIPPED when no such request is observed, or when the agent offered no `reject_once` option (the mock client then sends `session/cancel` and answers `cancelled`, recorded in `permission_cancels`; no rule requires offering one, `docs/mock-client.md:70`).
- Citation: `docs/protocol/v2/draft/security.mdx:12; docs/protocol/v2/draft/tool-calls.mdx:350-352,381` (tool-calls lines to be confirmed by the tool-calls unit), `schema/v2/schema.unstable.json#/$defs/SelectedPermissionOutcome`, `#/$defs/PermissionOptionKind`, plus `rfds/v2/permission-requests.mdx` (Preview RFD) as secondary.
- Observation: mirror `test_declined_permission_tool_call_not_completed` (`src/tck/v2/conformance/test_permission.py:143`) with the existing `reject_once` mock-client policy (`src/tck/v2/conformance/_helpers.py:2052-2099`, `docs/mock-client.md:56-57`) through `_assert_denied_tool_call_not_completed`. Same caveat as `ACP-PERM-203`: "performed" is judged by the proxy "never reported `completed`"; a `failed`/`cancelled`/silent outcome is accepted.
- Limit: only the `command` subject and operations with no tool call are unjudged (existing rows share this restriction).

### Ledger entry: `reject_always` half (proposed new)
Statement: "If the user selects a `reject_always` option, the Agent MUST NOT perform the requested operation, and the remembered rejection keeps denying later matching requests in scope."
Citation: `docs/protocol/v2/draft/security.mdx:12; docs/protocol/v2/draft/tool-calls.mdx:350-352,381-384`.
Reason (real blocker, not a TCK choice): "Unsafe: selecting `reject_always` persists a standing deny in the operator's own agent, and the TCK cannot undo it." This matches the reasoning already in `docs/mock-client.md:62`. `ACP-PERM-205` covers `reject_once`. Alternative if the user dislikes a ledger entry: fold the `reject_always` caveat into the row text. Do not rest the reason on "the TCK never picks it".

### Ledger changes (7 existing entries)
Pin: each stays `@ 3ea94133...` until the pin bump step; only line numbers are remapped (`spec-impact --fix` handles them; "Needs review" for the `:59` entries since they overlap a changed hunk).

| Ledger entry (statement start) | Old cite | New cite | Change |
|---|---|---|---|
| "Implementations SHOULD NOT use `info` ..." (`v2.toml:679`) | `security.mdx:13` | `:13` | none |
| "Agents SHOULD apply the root set and the client fetch rules to URIs in prompts." (`:684`) | `:40` | `:41` | citation-only (the new Markdown plan line inserts at `:40`) |
| "Implementations SHOULD NOT put credentials in `_meta` ..." (`:689`) | `:44` | `:45` | citation-only |
| "Agents SHOULD treat embedded resources ..." (`:694`) | `:49,50,51` | `:50,51,52` | citation-only; reason mentions `security.mdx:15`, still `:15`, no edit |
| "An agent serving more than one user SHOULD scope `session/list`, every request that names a session, permission requests and elicitations ..." (`:699`) | `:59` | `:60` | **statement**: drop "and elicitations". New: "... SHOULD scope `session/list`, every request that names a session, and permission requests to the user that owns the session, treating another user's session as nonexistent." Reason ("ACP has no user identity on the wire, so a client cannot present as a second user") still holds. |
| "An agent serving more than one user SHOULD authorize `cwd` ..." (`:704`) | `:59` | `:60` | citation-only |
| "Agents SHOULD NOT return provider `headers` ..." (`:955`) | `:81` | `:81` | none (line count net zero before it); cite text "security.mdx:81" still correct |

### New ledger entry: elicitation bind MUST
Statement: "An Agent serving more than one user MUST bind each elicitation to the receiving connection and the verified user."
Citation: `docs/protocol/v2/draft/security.mdx:60; docs/protocol/v2/draft/elicitation.mdx:99-101`.
Tier: capability-conditional (multi-user agents); MUST (docs-stated).
Reason: "Out of scope: ACP has no user identity on the wire, so a client cannot present as a second user; and how an Agent stores elicitation state is internal, so binding to a connection is not observable from the client." Note: `elicitation.mdx:99-101` (base `:79-81`) already stated this MUST at base with no ledger entry (the `v2.toml:451` entry covers only URL completion binding, `elicitation.mdx:333`). The elicitation unit should decide whether to add its own entry; coordinate to avoid two entries for one rule (prefer one entry citing both lines).

### Markdown plan `path` rule (`:40`): no ledger entry
Quote: "Clients **SHOULD NOT** read a [Markdown plan's](...#markdown-plans) `path` outside the session's root set without user action." Binds Clients, so per `docs/requirements.md:152` it is left out of the ledger. It moved from "Unstable features" (base `:80`) into "URIs and remote resources": a stabilization signal for Markdown plans. `ACP-PLAN-003` (`requirements.py:4290-4308`) still says "Unstable feature: conditional on at least one markdown `plan_update` ..." and cites `agent-plan.mdx`/`plan-operations.mdx` (Preview/Completed RFD per range). Whether Markdown plans are now stable is an `agent-plan.mdx` unit question; flagged in Open questions. This doc's `## Unstable features` section still exists and now holds only the provider `headers` bullet.

## Testability notes
- Rule 3: observable with the existing `reject_once` mock-client policy and tool-call tracking (see `ACP-PERM-205`). Conforming agent: after a `reject_once` selection reports the tool call `failed`/`cancelled`/not at all. Non-conforming: reports it `completed` (a fixture like `proceeds_after_cancelled_permission.py` adapted to treat `reject_once` as approval would FAIL).
- `reject_always`: unobservable safely (persistent state), ledger.
- Multi-user scoping, `cwd`/MCP authorization, elicitation binding: out of scope, no user identity on the wire.
- Client-bound rules (rendering, URI fetch, plan `path`, intermediaries, transports docs): not agent conformance; left out per `docs/requirements.md:152`.

## Test impact
- New `ACP-PERM-205` needs: a registry row; a test in `src/tck/v2/conformance/test_permission.py`; a failing fixture agent under `tests/fixtures/agents/v2/` (approves on `reject_once`) and an entry in the `tests/v2/cli/tool_calls/test_permission.py` fixture table (`:70-74`) and `_expectations.py`; `tests/v2/cli/conforming_agents` expectations (conforming fixtures must PASS or SKIP the new id; `asks_permission.py` should PASS it if it offers `reject_once`, else SKIP); any hard-coded id counts or `README.md` "What is covered" text if present. Also `docs/mock-client.md` needs no change.
- Ledger edits: remap lines in `spec-tracker/maps/v2.toml`; reword the first `:59` entry; add the two new entries; `tests/v2/test_registry.py` checks citation pins and pointers (pin stays until bump).
- No existing test or fixture cites `security.mdx` (`grep` of `src/tck/v2`, `tests`, `docs`: only `spec-tracker/maps/v2.toml`).

## Discrepancies
- `security.mdx:12` / `tool-calls.mdx:350-352` (docs) vs `rfds/v2/permission-requests.mdx` "Honoring the decision" (Preview RFD): consistent; docs govern.
- The ledger's first `:59` statement still says "permission requests and elicitations", which no longer matches `security.mdx:60` (elicitations now a MUST).
- Schema: `RequestPermissionOutcome` carries no text for this rule; the MUST is prose only. Not checked in reference SDKs (not needed).
- The `Icon.src` ledger entry (schema-cited, "MUST be an `https:` or `data:` URI") is tied to security.mdx:36 in spirit; the `may`->`MAY` change there does not alter it.

## Open questions
- `tool-calls.mdx` unit: confirm final line numbers for the `reject_*` MUST (`:350-352`) and `:381`, and that only one `ACP-PERM-205` row is created.
- `elicitation.mdx` unit: ledger gap for `elicitation.mdx:99-101` (bind MUST, unchanged text, never ledgered); merge with my proposed entry.
- `agent-plan.mdx` unit: the Markdown plan rule left "Unstable features" here; are Markdown plans now stable, which would retier/re-text `ACP-PLAN-003`'s "Unstable feature" wording?
