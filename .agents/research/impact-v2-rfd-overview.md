# Impact: tracked RFD `docs/rfds/v2/overview.mdx` ("ACP v2 Proposal") for v2, 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol (`/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`) @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, checkout HEAD), diffed against base `3ea94133`. TCK registry `src/tck/v2/requirements.py` and ledger `spec-tracker/maps/v2.toml` on branch `spec-update-6cfd016`. Sibling step-4 reports read only to avoid duplicate proposals (`impact-v2-error.md`, `-initialization.md`, `-overview.md`, `-session-setup.md`, `-session-list.md`, `-security.md`). Reference SDKs not consulted (no rule here relies on behaviour the docs leave implicit).
**Confidence:** high. Every agent rule in the RFD was matched to a target docs/schema line by grep and read in place; no TCK row or ledger entry cites this RFD (grep of `src/`, `tests/`, `docs/`, `spec-tracker/`, `README.md`).

## Answer

- **Stage:** Draft at base, **Preview** at target (`docs/docs.json:225-249`: group "Preview" > "v2", `root: rfds/v2/overview`). Changed in range (+41/-14). The RFD is a tracking umbrella: a change list plus rollout notes. Its revision history says it "Moved to Preview with the fifteen RFDs this one tracks" (`docs/rfds/v2/overview.mdx:161`).
- **Rows/ledger entries citing this RFD: 0.** No stage label needs refreshing.
- **Agent rules the RFD states: 37** (listed below). **Every normative one is also stated in the v2 draft docs or schema**, so docs govern and the tier cap does not apply to any of them. Counts:
  - unchanged (docs-stated, a row or ledger entry already covers it): **27**
  - docs-stated, covered, but another unit already proposes a change (retier, new code assertion, citation move): **4** (INIT-215 retier, SYSPROMPT-002/003 code, MCP stdio `command`, null-id request)
  - docs-stated, **no row or ledger entry, and no sibling report claims it**: **1 pair**: `configId` and `groupId` uniqueness (new docs MUSTs at target). Owner: the v2 `session-config-options` doc unit (no report yet). Proposed below as a cross-reference, not decided here.
  - RFD-only: **3**, none needing a row: the lowercase "should expose mode-like ... state through Session Config Options" (`:60`), the "Agents can serve v2 to any Client that requests it" permission (`:140`), and SDK/schema-publishing notes (`:134-138`). Proposal: **nothing** (reasons below).
  - new: 0 from this unit. new deliberate non-requirement: 0.
- **Delegated to child RFDs** (not audited here): 15 `rfds/v2/*` RFDs (`:31-45`), plus non-v2 RFDs linked from the change list: `rfds/subagents` (Completed at target), `rfds/session-config-options` (Completed), `rfds/message-id` (Completed), `rfds/streamable-http-websocket-transport` (Draft; explicitly out of v2 scope, `:51`).
- **Decisions for the user:** none originate in this unit. Two discrepancies are recorded (docs govern): the RFD's broader `systemPrompt` `-32602` wording, and the RFD's "Require ..." framing of the MCP `name`/`command` rules where neither text puts a keyword on the Agent's rejection.

## Rows and ledger entries that cite this RFD

None. `grep -rn "rfds/v2"` over `src/ tests/ docs/ spec-tracker/ README.md cross-check/` finds only the stage-rule examples in `docs/requirements.md:135` and `docs/spec-updates.md:43` (see Open questions) and spec-tracker unit tests with synthetic paths.

## Agent rules in the RFD, mapped to docs and rows

Line numbers are `docs/rfds/v2/overview.mdx` at `6cfd016a`. Docs paths are under `docs/protocol/v2/draft/` at `6cfd016a`. "Covered by" names the existing v2 row or ledger entry; citation line moves in those rows belong to the doc units that own them.

### A. Docs-stated, covered, unchanged by this unit (27)

| # | RFD line | Rule (RFD) | Docs/schema at target (governs) | Covered by |
|---|---|---|---|---|
| 1 | 59 | Remove modes API (`modes`, `session/set_mode`, `current_mode_update`, `SessionMode*`) | v2 unstable schema has no `SessionMode*`/`current_mode*` (0 matches); no v2 draft doc mentions them | ENUM-201 (agent-emitted open-enum values are defined or `_`-prefixed) + PROMPT-002 schema validation would flag a `current_mode_update`; a stray `modes` key in a result is an unknown extra property (schema has no `additionalProperties: false`), harmless |
| 2 | 61 | Remove Client fs/terminal surface | delegated: `rfds/v2/client-filesystem-terminal-capabilities` | CLIENTCAP-202 (agent->client methods are in the v2 set) |
| 3 | 62 | Remove `pattern` from elicitation string properties | `schema/v2/schema.unstable.json#/$defs/StringPropertySchema` has no `pattern` | nothing to test: removal only, schema stays open to extra keys |
| 4 | 71 | Message IDs required on streamed chunks | `#/$defs/ContentChunk` `required: [messageId, content]` | PATCH-201 |
| 5 | 75 | No JSON-RPC batches; receivers reject an array with `-32600` | `transports.mdx:67` ("Senders **MUST NOT** send a JSON array ..., and receivers reject one with a single `-32600`") | TRANSPORT-001 (MANDATORY, agent never sends an array), BATCH-209 (ADVISORY; receiver half has no keyword in either text) |
| 6 | 76 | Request ID string or integer, never `null` | `overview.mdx:17-18`; `schema.mdx:9059` | JSONRPC-002, JSONRPC-202 |
| 7 | 77 | `-32601` for an unimplemented or unadvertised method | `error.mdx:44` (**MUST**) | JSONRPC-004, ERROR-006 |
| 8 | 77 | `-32002` for a session that does not exist or is not active | `error.mdx:56` (**MUST**) | ERROR-003 (+ FORK-203, DELETE-205, OPTIONS-003 for named methods) |
| 9 | 77 | `-32600` for a request other than `initialize` before initialization | `error.mdx:66` (**MUST**) | ERROR-005 |
| 10 | 77 | `-32602` for an invalid `session/list` cursor | `session-list.mdx:159` ("Agents **MUST** return `-32602` if the cursor is invalid"); `error.mdx:50` | LIST-003 |
| 11 | 90 | Reject `initialize` with `-32022` when no supported version is at or below the request, with versions in `data` | `initialization.mdx` (version negotiation); `#/$defs/Error` `if code == -32022 then data required` | INIT-205, INIT-207 |
| 12 | 99 | Ignore a `$/cancel_request` for an unknown or answered ID | `cancellation.mdx:34` (**MUST** ignore, **MUST NOT** send a second response) | JSONRPC-006, CANCEL-211 |
| 13 | 72 | Prompts during active work are inserted or held, not rejected | delegated: `rfds/v2/prompt` | PROMPT-209 |
| 14 | 84 | `availableCommands`/`configOptions` in setup responses; `configOptions` a non-null array | `#/$defs/NewSessionResponse/properties/configOptions` ("Senders MUST use an array, not `null`", `type: array`) | SESSION-001, CONFIG-201, CONFIG-203, COMMANDS-201 (schema validation) |
| 15 | 85 | Notices, compaction, boolean config options need no Client capability | `extensibility.mdx:36`; `schema.mdx:7688` | nothing to test; no v2 test or mock client gates on the removed markers (grep of `src/tck/v2`, `tests/v2`) |
| 16 | 86 | Agent handles an unknown elicitation `action` as `cancel` | `elicitation.mdx:247` (**MUST**) | ledger `v2.toml:455-458` (Deferred; its citation `elicitation.mdx:197` moves; elicitation unit) |
| 17 | 87 | Exactly one of `sessionId`/`requestId` on `elicitation/create` | `elicitation.mdx:77-78` (**MUST**) | ledger `v2.toml:445-448` (Deferred; citation moves; elicitation unit) |
| 18 | 89 | Schema tightening (non-empty `prompt`, elicitation `requestedSchema` shape, non-empty permission `options`) | schema; `prompt-lifecycle.mdx:330` | PERM-201 (options `minItems: 1`), schema-validation rows; the `prompt` half binds Clients (Agents **MAY** reject, `prompt-lifecycle.mdx:330`) |
| 19 | 91 | `type` discriminator on `session/set_config_option` values; `configId`/`groupId` names | schema `SetSessionConfigOptionRequest`, `SessionConfigOption` | CONFIG-201, CONFIG-208 |
| 20 | 92-93 | `usage_update` `used`/`size`/`cost` and `compaction_update.status` are patch fields | `#/$defs/UsageUpdate`, `#/$defs/CompactionUpdate` | schema-validation rows (PROMPT-002 etc.) follow the re-vendored schema; no row asserts the old required fields |
| 21 | 94 | `mcpServers` optional on setup requests | schema (`mcpServers` not required); `session-setup.mdx:641` | SESSION-001, SESSION-203 |
| 22 | 95 | Cancel a deleted session's work as if closed | `session-delete.mdx:95` (**MUST**) | DELETE-204 |
| 23 | 97 | Reject a prompt with an unadvertised content type with `-32602` | `prompt-lifecycle.mdx:332` (**MUST**) | PROMPT-211, PROMPTCAP-201 |
| 24 | 98 | Unique command names, `methodId`, permission `optionId`, select `value` | `slash-commands.mdx:101,189`; `authentication.mdx:54`; `tool-calls.mdx:362`; `session-config-options.mdx:131` (all **MUST**) | COMMANDS-201, AUTH-001, PERM-202, CONFIG-210 (for `configId`/`groupId` see C) |
| 25 | 103 | Non-empty `authMethods` => Agent **MUST** implement `auth/login` and `auth/logout` | `authentication.mdx:53-54` (**MUST**) | AUTH-003, AUTH-004 (`inferred:authMethods`) |
| 26 | 101-111 | Capability cleanup: single `capabilities`, required `info`, `session` optional, baseline session methods when `session` present, object support markers, terminal auth `env` array | schema; `initialization.mdx`; baseline methods delegated to `rfds/v2/required-session-methods` | INIT-004, INIT-204, ERROR-006, SESSION/LIST/RESUME/CLOSE rows, the `env` row at `requirements.py:4125` |
| 27 | 113-116 | MCP: no SSE, explicit `session.mcp.stdio`, `type` discriminator, HTTP | `session-setup.mdx:636` (**MUST** reject unsupported transport incl. `sse` with `-32602`), `:645-647` | MCP-201, MCP-202, MCP-203 |

Rules 13 and the other entries pointing at child RFDs (`:63-70`, `:72-74`, `:78`, `:80-83`) are listed under "Delegated" below; they are not counted twice.

### B. Docs-stated, covered, with a change already proposed by another unit (4)

No new proposal from this unit; recorded so the merge sees the RFD agrees.

| RFD line | Rule | Docs at target | Row | Owner and proposal |
|---|---|---|---|---|
| 77 | Reject an `initialize` repeated after another request with `-32600` | `error.mdx:66` ("They **MUST** also reject an `initialize` repeated after another request with `-32600`") | INIT-213 (MANDATORY), INIT-215 (ADVISORY) | error + initialization units: retier INIT-215 to MANDATORY. The RFD states the same rule with no keyword ("Agents also reject ..."); docs govern. |
| 77 | `-32602` for a `systemPrompt` the Agent cannot accept | `session-setup.mdx:569` (MUST error; MUST `-32602` "When the cause is the value itself"); `error.mdx:52` | SYSPROMPT-002, SYSPROMPT-003 | session-setup + error units: assert `-32602`. See Discrepancy D1 for scope. |
| 117 | Server `name` unique in `mcpServers`; stdio `command` absolute; Agents reject either with `-32602` | `session-setup.mdx:639` ("Each server `name` **MUST** be unique ... Agents reject duplicates with `-32602`"), `:660-661` | MCP-204 (ADVISORY); `command`: none yet | session-setup unit: keep MCP-204 ADVISORY, add MCP-205 (ADVISORY). See D2. |
| 76 | (receiver side) a message with `method` and `id: null` is rejected with `-32600` | `overview.mdx:20` (no keyword) | none yet | overview-doc unit: add JSONRPC-203 (ADVISORY). The RFD only states the sender rule. |

Also already proposed by another unit and stated in the RFD's change list:

- `:68` "If the user selects `reject_once` or `reject_always`, the Agent **MUST NOT** perform the requested operation." Docs: `tool-calls.mdx:350-352` and `security.mdx:12` (both **MUST NOT**, both new at target). No row today. The security unit proposes `ACP-PERM-205` (CAPABILITY `capabilities.session`, mirror of PERM-203 with the `reject_once` mock policy) and a Deferred ledger entry for `reject_always`. The RFD agrees; the permission-requests RFD unit owns the RFD side.

### C. Docs-stated, no row and no sibling claim (1 pair)

`:98` "Require identifiers to be unique within their list: ... config option, value, and group IDs."

- Docs at target: `session-config-options.mdx:96-97` "Identifier for this configuration option. **MUST** be unique within `configOptions`." and `:155` "Each `groupId` **MUST** be unique within the option." Both are **new at target** (base `session-config-options.mdx` had only the `value` uniqueness sentence, base `:129`).
- Registry: CONFIG-210 covers `value` uniqueness only (`requirements.py:3676`). No row or ledger entry asserts `configId` or `groupId` uniqueness (grep for `unique|distinct|pairwise|configId|groupId`).
- Cross-reference for the v2 `session-config-options` doc unit (it decides): a CAPABILITY row gated `inferred:configOptions` (docs-stated MUST on an opt-in-by-behaviour feature, the same gate as CONFIG-210), checked wherever CONFIG-201/203/206 already read `configOptions`. Observation: within one `configOptions` list every `configId` is distinct, and within one `select` option every `groupId` is distinct. Vacuous (SKIP) when no config options or no groups are seen. Proposed id: next free `ACP-CONFIG-2xx` (CONFIG-213 is already proposed for retry by the overview-doc unit, so 214 if both land). It could also be folded into CONFIG-210 as one "IDs unique" row; rule B allows either, since all three are the same sentence family.

### D. RFD-only statements (3): proposal "nothing"

| RFD line | Statement | Tier-cap result | Proposal and reason |
|---|---|---|---|
| 60 | "Agents should expose mode-like and model-related state through Session Config Options instead of dedicated mode or model selector APIs." | lowercase "should", not an RFC keyword (the upstream keyword sweep left it lowercase); at most ADVISORY | **Nothing.** The v2 docs only describe it (`session-config-options.mdx:6`: "Options can cover modes, models, ..."). Whether an Agent *has* mode-like state is internal and cannot be observed, so no row can test it. The checkable half (no dedicated modes API) is already enforced through the schema (A1). A ledger entry is not warranted: the sentence carries no keyword, and the ledger records rules the spec states (`docs/requirements.md`, ledger section). |
| 140 | "Agents can serve v2 to any Client that requests it, because version negotiation decides what each connection speaks." | a permission (MAY) | **Nothing.** Pure MAY; negotiation itself is covered by INIT-201/202/205. |
| 134-138 | Rust schema gives no cross-version conversion; SDKs expose v2 opt-in; both schemas published | not Agent rules | **Nothing.** |

## Delegated to the child RFDs (not audited here)

The RFD lists these as the v2 Preview scope (`:31-47`) and summarises each in the change list. Each has its own researcher:

| Child RFD (all Preview at target) | Change-list line(s) |
|---|---|
| `rfds/v2/prompt` | 72, 73, 74 (insertion ack, `state_update`, `unknown`, error stop reason) |
| `rfds/v2/enum-variant-extension` | 78 |
| `rfds/v2/client-filesystem-terminal-capabilities` | 61 |
| `rfds/v2/plan-variants` | 64 |
| `rfds/v2/tool-call-updates` | 65, 66 |
| `rfds/v2/message-updates` | 69 |
| `rfds/v2/permission-requests` | 68 |
| `rfds/v2/required-session-methods` | 108 |
| `rfds/v2/session-resume-replay` | 109 |
| `rfds/v2/diff-file-states` | 67 |
| `rfds/v2/terminal-output` | 63 |
| `rfds/v2/meta-patches` | 70 |
| `rfds/v2/background-work` | 63 (`terminal/cancel`), 80 |
| `rfds/v2/session-replay-complete` | 81 |
| `rfds/v2/idempotency-keys` | 83 |

Non-v2 RFDs linked: `rfds/subagents` (`:49`, `:82`; Completed at target, so the v2 rows/ledger labelled `(Preview RFD)` need `(Completed RFD)`, which is the subagents unit's job), `rfds/session-config-options` (`:60`, Completed), `rfds/message-id` (`:71`, Completed), `rfds/streamable-http-websocket-transport` (`:51`, Draft, out of v2 scope).

Wording changes in range that touch delegated rules (for those units to check against their rows): `:81` "A replay that ends without it and without a successful response is truncated" (was "A resume that ends without it delivered a truncated replay"); `:83` idempotency now "return the original `messageId` for a recorded insertion ... If the Agent has forgotten the key, a retry is a new submission" (was "insert at most one user message for a key in a session"); `:63` terminal output now has the opt-in `terminal/cancel` control.

## Test impact

None from this unit. No row, test, fixture or CLI expectation cites or depends on this RFD. The changes listed in B and C belong to the units named there.

## Discrepancies

- **D1 (systemPrompt error code scope).** RFD `:77` lists "`-32602` for a `systemPrompt` the Agent cannot accept" as a requirement. Docs `session-setup.mdx:569` require an error for any `systemPrompt` the Agent cannot apply, but require `-32602` only "When the cause is the value itself, such as an unadvertised mode, an unsupported content block type, or content that exceeds its limits". `error.mdx:52` lists the same three causes. Docs govern: a non-value failure (for example an internal error while applying a valid prompt) need not be `-32602`. The SYSPROMPT-002/003 probes are value causes, so the session-setup unit's proposal is unaffected.
- **D2 (MCP `name`/`command` framing).** RFD `:117` puts the rules under "Require ..." and says "Agents reject either with `-32602`". Docs `session-setup.mdx:639,660-661` put the MUST on the value (the Client) and state the Agent's rejection with no keyword. Neither text puts a keyword on the Agent, so MCP-204 stays ADVISORY and the proposed MCP-205 is ADVISORY. This is not a conflict, but a reader of the RFD alone might expect CAPABILITY.
- **D3 (minor, keyword case).** RFD `:60` keeps a lowercase "should" after the upstream RFC 2119 sweep capitalised keywords in the docs. Treated as non-normative (D, row 1).

No conflict where the RFD and the docs state opposite behaviour.

## Open questions

- **`configId`/`groupId` uniqueness (C)** needs an owner. The v2 `session-config-options` doc report does not exist yet in `.agents/research/`. Route it there, or to the orchestrator if that unit is already closed.
- **Stale docs example.** `docs/requirements.md:135` and `docs/spec-updates.md:43` give "`rfds/v2/*` in 'Draft > v2'" as the example of a nested stage. At target the group is "Preview > v2" (`docs/docs.json:225-249`). The rule is still right, but the example is now wrong, and the RFD stage labels it implies would be wrong too. This is a docs-currency fix for the slice that updates `docs/` in this spec update.
- `rfd_audit` in `spec-tracker/maps/v2.toml:28` is `3ea94133`. Once all 16 `rfds/v2/*` units and `rfds/session-options` are done, the orchestrator should bump it to `6cfd016a` (this unit found no row or ledger change to make for the overview).
