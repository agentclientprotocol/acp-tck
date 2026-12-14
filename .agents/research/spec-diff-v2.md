# Change inventory: v2 (Draft) spec update `3ea94133` -> `6cfd016a`

**Sources checked:** `agent-client-protocol` (spec checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`) at `6cfd016aa671d049c7ae35a0354f09b68168050c` (main HEAD, 2026-12-11; `git pull --ff-only` said "Already up to date"), base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`. 228 commits in the range. Reference SDKs and the A2A TCK were not consulted (inventory only).
**Confidence:** high for the facts (tool output, `git diff`, `docs/docs.json`, schema JSON compared programmatically). The one-line area summaries are from the hunk/section lists plus sampled diffs, not full reads of every doc; the impact researchers read each doc whole.

## Answer

- **v2's schema version changed: `2.0.0-alpha.16` -> `2.0.0-beta.7`** (`schema/v2/Cargo.toml`, 14 changelog releases between: alpha.17, beta.1 ... beta.7). Under `docs/spec-updates.md` step 3 this **mandates a full audit** of v2.
- Every one of the 22 `docs/protocol/v2/draft/*.mdx` pages changed (two are new: `session-fork.mdx`, `session-titles.mdx`), so diff mode and "every doc" cover the same set of docs here. `prompt-lifecycle.mdx` and 7 other core docs/sections are hit (escalate).
- 17 RFDs are tracked for v2 (Preview at target); **all 17 were Draft at base and all 17 changed**, so none has been audited before. `rfd_audit` in `v2.toml` is already `3ea94133` but that only covered the then-Preview RFDs (`plan-operations`, `subagents`), both now Completed.
- New v2 wire surface: `session/rewind` + `session_rewound` update + `session.rewind` Client capability + `cursor.rewind`; `quota/status` + `quota/status_update` + `quota` Agent capability + `-32003`/`-32004` error codes. **No method or `$def` removed.** New methods are only in the unstable schema.
- Whole v2 protocol group moved to a Preview tag in `docs/docs.json` ("move ACP v2 to Preview", #2961); the `draft/` page tree is unchanged and still pairs with the unstable schema.

## 1. `spec-impact` output

Full verbatim output is in [Appendix A](#appendix-a-full-spec-impact-output) (2699 lines; the tool exited 0, no failure). Summary line from the tool:

- Changed files: 65 (22 draft docs, 6 schema files, 37 RFDs); doc hunks: 1209.
- `$defs`: 16 added, 0 removed, 244 changed; `$ref` closure: 9. (My own check: only **30** of the 244 changed `$defs` differ once `description`/`title` are stripped; the rest are wording-only. See section 2.)
- Links into changed docs: 826. Tracked RFDs: 17 (17 changed); stage moves: 26.
- Affected entries: **245 requirements, 60 ledger entries** (of 296 `Requirement(` rows and 152 ledger entries in the v2 registry/map).
- Core hit: **yes, escalate** (details in section 4).

Tool wart to fix in maps: the note under "3. Core hits" says `overview.mdx` section address `Communication Model` matches no heading at target; the heading is now `Communication model` (case change). `spec-tracker/maps/v2.toml:145` must be updated to the new spelling (the tool otherwise still reported its hunk). No other map section address was reported unmatched.

## 2. Schema version, changelog, vendored-schema shape changes

**Version:** `schema/v2/Cargo.toml` `version = "2.0.0-alpha.16"` -> `"2.0.0-beta.7"`. `src/tck/v2/schema/VENDORED.md` says `2.0.0-alpha.16` at base. Verdict: **changed (alpha -> beta).**

**`schema/v2/CHANGELOG.md` entries added in base..target** (`git diff` of that file; the alpha.16 entry and below are unchanged except an `alpha.1` link fix):

- **2.0.0-beta.7** (2026-12-11): Added: `session/rewind` and `session_rewound` update (#3112); `url` on quota pools (#3108). Other: `session/fork` described on its own draft page (#3100).
- **2.0.0-beta.6** (2026-12-09): Added: ACP error codes for MCP-over-ACP binding failures (#3093); **stabilize session titles** (#3090). Fixed: `usage_update` `used`/`size` become patch fields (#3091). Other: recommend a cursor on `session/fork` (#3084); optional arrays for session options (#3080).
- **2.0.0-beta.5** (2026-12-07): Added: **stabilize authentication status** (#3071); `quota/status` method and `quota/status_update` notification (#3069); **stabilize speed config option category** (#2997).
- **2.0.0-beta.4** (2026-11-23): Added: attribute `mcp/message` requests to a session and tool call (#2988). Other: plain text vs Markdown clarifications (#2978).
- **2.0.0-beta.3** (2026-11-21): Other: say which description fields may contain Markdown (#2974).
- **2.0.0-beta.2** (2026-11-21): Other: reorder protocol pages, rename Cancellation (#2964).
- **2.0.0-beta.1** (2026-11-20): Added: **validate wire envelopes by method and direction** (#2932); **stabilize plan operations** (#2898); `compaction_update.status` becomes a patch field (#2922). Fixed: elicitation scope/item discriminators enforced (#2931); `usage_update._meta` is a metadata patch (#2933); two schema limits enforced in Rust types (#2921); `systemPrompt` content needs at least one block (#2912). Other (behavioural wording, ~25 items): "move ACP v2 to Preview" (#2961), cancellation scoped to foreground work (#2929), explicit permission rejection binding (#2930), unknown state required for any session (#2945), a cancelled child covered by `cancelled` (#2943), `x-state`/`x-scope` hints (#2937), prompt retry after reconnect (#2926), `replay_complete` guarantees (#2927), required abandoned-request cancel (#2950), absolute stdio MCP command (#2878), unique `configId`/`groupId` (#2889), `session/list` order and stable `cwd` (#2882), failed permission request is not approval (#2883), new session's non-idle state sent after the response (#2871), malformed-value handling text removed (#2891, #2946), requirement keywords capitalised (#2901, #2904, #2957), and others.
- **2.0.0-alpha.17** (2026-11-18): Added: remove `pattern` from elicitation string properties (#2864); `idempotencyKey` on `session/prompt` (#2847); session cursors and `cursorId` on `session/fork` (#2843). Fixed: diff needs at least one change (#2858). Other: tool call status rules as Agent rules (#2859); Agents must cancel abandoned requests (#2852); subagents pages for v2 (#2849).

**Vendored-schema structural changes** (programmatic compare of `schema/v2/schema.unstable.json`, base vs target, ignoring `description`/`title`). These are what the re-vendor slice must check against `src/tck/v2/protocol.py` / `validation.py` (VENDORED.md step 5):

- **Root level (new keys):** `allOf` (a JSON-RPC `Envelope` with `oneOf` request/notification/response/error shapes plus per-method validation) and `x-methods` (per-method request/result `$ref` map, agent/client). The top-level `anyOf` branch layout is unchanged. `meta.unstable.json` adds `agentMethods.session_rewind = "session/rewind"`, `agentMethods.quota_status = "quota/status"`, `clientMethods.quota_status_update = "quota/status_update"` (`schema/v2/meta.unstable.json:14-39`).
- **Added `$defs` (16):** `CursorRewindCapabilities`, `QuotaCapabilities`, `QuotaExceededErrorData`, `QuotaMeter`, `QuotaMeterId`, `QuotaMeterStatus`, `QuotaPool`, `QuotaPoolId`, `QuotaPoolState`, `QuotaStatusRequest`, `QuotaStatusResponse`, `QuotaStatusUpdateNotification`, `RewindSessionRequest`, `RewindSessionResponse`, `SessionRewindCapabilities`, `SessionRewound`. Removed: none.
- **Structurally changed `$defs` (30):**
  - Error model: `ErrorCode` gains `-32003` (Quota exceeded) and `-32004` (Overloaded); `ErrorData` gains a `QuotaExceeded` branch; `Error` gains an `if code == -32022 then data required, UnsupportedProtocolVersionErrorData` rule.
  - Capabilities: `AgentCapabilities.quota`, `ClientSessionCapabilities.rewind`, `CursorCapabilities.rewind`.
  - Patch/required changes: `UsageUpdate` (`used`/`size` nullable, `required` removed), `CompactionUpdate` (`status` nullable/optional).
  - New constraints: `Diff.changes minItems 1`, `SystemPrompt.content minItems 1`, `StringPropertySchema` loses `pattern`, `ElicitationSessionScope`/`ElicitationRequestScope`/`TitledMultiSelectItems` get `propertyNames` exclusions, `MessageMcpRequest` gains `sessionId`/`toolCallId` with an `if/then`.
  - New `x-state`/`x-scope` hint keys on: `RequestPermissionRequest`, `CreateElicitationRequest`, `AuthStatusResponse`, `NewSessionResponse`, `ForkSessionResponse`, `ResumeSessionResponse`, `SetSessionConfigOptionResponse`, `SetSessionTitleResponse`, `UpdateSessionNotification`, `CompleteElicitationNotification`, `AuthStatusUpdateNotification`, `SessionUpdate`.
  - Union membership: `AgentResponse`, `AgentNotification`, `ClientRequest`, `SessionUpdate` (new rewind/quota variants).
- The other 214 "changed" `$defs` differ only in description text (capitalised Agent/Client, requirement keywords, Markdown/plain-text notes).

**Methods:** added `session/rewind` (Client->Agent, gated by Client `session.rewind` + cursor `capabilities.rewind`), `quota/status` (Client->Agent, gated by Agent `quota`), `quota/status_update` (Agent->Client). Removed: none. Stabilised into the stable v2 schema (no longer "unstable" in docs, still in the unstable file): plan operations, authentication status (`auth/status`, `auth/status_update`), session titles (`session/set_title`), speed config category.

## 3. RFD stages at base and target

Stage = nearest enclosing sidebar group in `docs/docs.json` named Draft/Preview/Completed (`docs/docs.json` at each commit; I recomputed it independently and it matches the tool's section 7). Upstream moved the whole `rfds/v2` group (with root `rfds/v2/overview`) and `rfds/session-options` out of Draft into a new Preview group.

**Stage moves, 26 (from the tool, confirmed):**

| RFD | Base | Target | Changed in range | Cited by v2 rows/ledger today |
|---|---|---|---|---|
| `rfds/session-options` | Draft | **Preview** | yes (22) | no |
| `rfds/v2/overview` (group root) | Draft | **Preview** | yes (55) | no |
| `rfds/v2/prompt` | Draft | **Preview** | yes (60) | no |
| `rfds/v2/enum-variant-extension` | Draft | **Preview** | yes (8) | no |
| `rfds/v2/client-filesystem-terminal-capabilities` | Draft | **Preview** | yes (1) | no |
| `rfds/v2/plan-variants` | Draft | **Preview** | yes (22) | no |
| `rfds/v2/tool-call-updates` | Draft | **Preview** | yes (1) | no |
| `rfds/v2/message-updates` | Draft | **Preview** | yes (3) | no |
| `rfds/v2/permission-requests` | Draft | **Preview** | yes (12) | no |
| `rfds/v2/required-session-methods` | Draft | **Preview** | yes (1) | no |
| `rfds/v2/session-resume-replay` | Draft | **Preview** | yes (3) | no |
| `rfds/v2/diff-file-states` | Draft | **Preview** | yes (4) | no |
| `rfds/v2/terminal-output` | Draft | **Preview** | yes (1) | no |
| `rfds/v2/meta-patches` | Draft | **Preview** | yes (1) | no |
| `rfds/v2/background-work` | Draft | **Preview** | yes (29) | no |
| `rfds/v2/session-replay-complete` | Draft | **Preview** | yes (53) | no |
| `rfds/v2/idempotency-keys` | Draft | **Preview** | yes (112) | no |
| `rfds/subagents` | Preview | **Completed** | yes (79) | **28 rows** labelled `(Preview RFD)` + 18 ledger entries |
| `rfds/plan-operations` | Preview | **Completed** | yes (25) | `ACP-PLAN-003` (`(Preview RFD)`) |
| `rfds/get-auth-state` | Draft | **Completed** | yes (19) | `ACP-AUTH-007` (`(Draft RFD)`) + 7 ledger entries |
| `rfds/session-set-title` | Draft | **Completed** | yes (47) | `ACP-LIST-208` (`(Draft RFD)`) + 1 ledger entry |
| `rfds/speed-config-category` | Draft | **Completed** | yes (24) | no |
| `rfds/quotas-and-limits` | (new) | Draft | new (906 lines) | no |
| `rfds/session-rewind` | (new) | Draft | new (322 lines) | no |
| `rfds/token-usage` | (new) | Draft | new (513 lines) | no |
| `rfds/end-turn-token-usage` | Draft | removed (redirects to `rfds/token-usage`, `docs/docs.json` redirect) | removed (165 lines) | no (only a map comment at `v2.toml:45`) |

All other RFD stages are unchanged (Draft stays Draft, Completed stays Completed). Changed-but-not-moved RFDs: Draft `mcp-over-acp` (126), `proxy-chains` (10), `session-fork` (156), `session-cursors` (21); Completed `auth-methods`, `boolean-config-option`, `elicitation`, `rust-sdk-v1`, `session-compaction`, `session-usage`, `updates`.

**Tracked RFDs for v2 (Preview at target, 17; all apply to v2):** the 16 `rfds/v2/*` pages above (incl. the group root `overview`) and `rfds/session-options` (its wire shapes `SessionOptionsRequest/Response/Capabilities` are in v2's unstable schema; note it is **also tracked for v1** per the same rule). All 17 **changed** in base..target and **moved Draft->Preview**; none was audited before. Never tracked despite changes: Completed RFDs above, including the ones that moved to Completed (`subagents`, `plan-operations`, `get-auth-state`, `session-set-title`, `speed-config-category`).

**Stage-label refresh needed (re-vendor step 4):** `(Preview RFD)` citations of `rfds/subagents.mdx` (28 rows, 18 ledger entries) and `rfds/plan-operations.mdx` (`ACP-PLAN-003`) -> `(Completed RFD)`; `(Draft RFD)` citations of `rfds/get-auth-state.mdx` (`ACP-AUTH-007`, ledger lines `v2.toml:399-429`) and `rfds/session-set-title.mdx` (`ACP-LIST-208`, ledger `v2.toml:945`) -> `(Completed RFD)`. Per policy, check whether the docs now state each rule and move the docs citation first (subagents has a draft doc page; auth status and set_title now have docs sections: `authentication.mdx` "Authentication status", new `session-titles.mdx`). Other cited Draft RFDs keep their label: `session-archive`, `session-status`, `session-fork`, `proxy-chains`; `session-config-options` stays Completed.

## 4. Areas changed, core docs, affected requirement ids and ledger entries

### One line per changed doc (draft tree), with diffstat lines

- `agent-plan.mdx` (34): plan operations stabilised; "Unstable plan operations" section dissolved into the page; Markdown plans, removing plans, plan entries wording.
- `authentication.mdx` (255): new "Authentication status" section (+212: `auth/status`, states, accounts, status updates) now stable; Terminal auth and failures wording.
- `cancellation.mdx` (28) **core**: title -> "Request Cancellation"; `$/cancel_request` example; `-32800` named "Request cancelled"; `session/cancel` rule: MUST send final updates then `idle`/`cancelled` before new foreground work, listed background work may keep reporting; links to `tool_call/cancel`/`terminal/cancel`; internal-cancellation text drops "LLM context limit".
- `content.mdx` (46) **core**: new "Plain text and Markdown" section; content type wording.
- `elicitation.mdx` (104): scope/discriminator rules, form/URL mode additions, responses and URL completion additions.
- `error.mdx` (21) **core**: `message` plain text; senders SHOULD use codes outside reserved ranges; `tool_call/cancel`/`terminal/cancel` answer `-32602` (not `-32601`) for an item without `capabilities.cancel`, and `-32002` for unknown sessions; `session/options` `-32002`; `session/set_title` moved to its own page; new `-32003` Quota exceeded and `-32004` Overloaded; `mcp/message` `-32002`; repeated `initialize` MUST be rejected `-32600`.
- `extensibility.mdx` (40) **core**: capability-required rules (14-line hunk), `_meta` patches, unknown-fields wording.
- `initialization.mdx` (89) **core**: Agents MUST reject pre-init requests; protocol version range 0..65535; Client MAY repeat `initialize` with a lower version it supports or close; new Client `session.rewind` and Agent `quota` capabilities; `auth.status` and `session.title` stabilised; `session/fork` link to new page; config-option/`set_config_option` rule scoped to Client-created/resumed sessions; plain-text `Implementation.title`.
- `overview.mdx` (141) **core**: RFC 2119 sentence; heading `Communication Model` -> `Communication model`; `method`+`id:null` rejected with `-32600`; optional methods `auth/status`, `session/set_title`, `tool_call/cancel`, `terminal/cancel`; new "Retrying requests" section (idempotency table incl. `session/rewind`, `quota/status`, `quota/status_update`); unstable-feature table rows for rewind/quota.
- `prompt-lifecycle.mdx` (246) **core**: entity IDs, prompts during active work, prompt retry (`idempotencyKey`) wording, `usage_update` fields become patch fields, cursors section (fork-at-cursor text moved to new `session-fork.mdx`; rewind accepts cursors), end-turn token usage trimmed, state sections ("Waiting for user action" +14, initial-state sync), Cancellation section rewritten.
- `schema.mdx` (3036): generated from the schema; not a research unit (see section 6).
- `security.mdx` (10): trust model and URI wording.
- `session-config-options.mdx` (64): initial state, optional arrays, option categories (speed stabilised), "options before a session exists" (`session/options` `-32002`), `systemPrompt`-adjacent wording.
- `session-delete.mdx` (7): Semantics +1 line.
- `session-fork.mdx` (new, 137): `session/fork` on its own page: checking support, new session, fork point, cursor.
- `session-list.mdx` (22): listing order/`cwd` stability, metadata updates, archived sessions.
- `session-setup.mdx` (80) **core (4 sections)**: lifecycle, initial session state, resuming (replay, `replay_complete`, child sessions), closing active sessions (+2), MCP stdio absolute command.
- `session-titles.mdx` (new, 123): `session/set_title` stabilised: support, normalization, errors, generated titles, `session_info_update`.
- `slash-commands.mdx` (44): available commands, input, skills wording.
- `subagents.mdx` (40): child announcement, cancellation, pending requests, resuming.
- `tool-calls.mdx` (129): permission requests/options (`x-scope`), cancelling tool calls/terminals, diffs (+21, diff file states), sessions content.
- `transports.mdx` (24) **core**: stdio and shutdown wording (MUST capitalisation), no batches, custom transports.

### Core docs and `$defs` touched (per `spec-tracker/maps/v2.toml`)

- `prompt-lifecycle.mdx`: 15 core sections hit: `(intro)`, `Session updates > (intro)`, `Session updates > Entity IDs`, `Foreground and background work`, `Prompt lifecycle > (intro)`, `1. User message`, `2. Prompt accepted`, `3. Agent reports output > (intro)`, `3. Agent reports output > Message IDs`, `4. Report completion > (intro)`, `5. Tool invocation and status reporting`, `Stop reasons`, `Failures`, `Session states`, `Cancellation`. (Not hit: `6. Continue conversation`.)
- Whole-doc core: `extensibility.mdx`, `initialization.mdx`, `error.mdx`, `cancellation.mdx`, `content.mdx`, `transports.mdx`.
- `session-setup.mdx` sections: `Session lifecycle`, `Initial session state`, `Resuming sessions`, `Closing active sessions`.
- `overview.mdx` section `Communication Model` (renamed, map needs update).
- Core `$defs` changed: `ErrorCode`, `Error`, `SessionUpdate`, `ContentBlock`, `AgentCapabilities`, `ClientCapabilities` (all but `RequestId` of the seven). Of these, only `ErrorCode`, `Error`, `SessionUpdate`, `AgentCapabilities` are structural; `ContentBlock` and `ClientCapabilities` are description-only.

### Requirement ids with a citation inside a change (245 of 296)

Full per-id reasons are in Appendix A section 6. Ids, grouped as the tool printed them:

```
ACP-INIT-001 ACP-INIT-201 ACP-INIT-003 ACP-INIT-202 ACP-INIT-205 ACP-INIT-206 ACP-ERROR-005 ACP-INIT-213 ACP-INIT-215 ACP-INIT-214 ACP-INIT-004 ACP-INIT-204 ACP-SCHEMA-001
ACP-SESSION-001 ACP-SESSION-002 ACP-PROMPT-002
ACP-SUBAGENT-001..009 ACP-SUBAGENT-011..014 ACP-SUBAGENT-016..019 ACP-SUBAGENT-201..207
ACP-PROMPT-201 ACP-PROMPT-203 ACP-PROMPT-003 ACP-PROMPT-209 ACP-PROMPT-211 ACP-PROMPT-212 ACP-PROMPT-215 ACP-PROMPT-218 ACP-PROMPT-220
ACP-STATE-201..210
ACP-PROMPTCAP-001 ACP-PROMPTCAP-002 ACP-PROMPTCAP-003 ACP-PROMPTCAP-201 ACP-PROMPTCAP-202
ACP-PERM-002 ACP-PERM-201 ACP-PERM-202 ACP-PERM-203 ACP-PERM-204
ACP-CLIENTCAP-003 ACP-CLIENTCAP-008 ACP-CLIENTCAP-202 ACP-CLIENTCAP-203
ACP-SUGGEST-001 ACP-SUGGEST-002 ACP-SUGGEST-004
ACP-CURSOR-001..004 ACP-INFO-CONCURRENT-201 ACP-INFO-BACKGROUND-202 ACP-INFO-CANCEL-201
ACP-CANCEL-001 ACP-CANCEL-002 ACP-CANCEL-203 ACP-CANCEL-205..209 ACP-CANCEL-211 ACP-CANCEL-213 ACP-CANCEL-214
ACP-JSONRPC-001 ACP-JSONRPC-002 ACP-JSONRPC-003 ACP-JSONRPC-006 ACP-JSONRPC-007 ACP-JSONRPC-202 ACP-TRANSPORT-001 ACP-BATCH-209
ACP-SESSION-006 ACP-SESSION-203 ACP-SESSION-204 ACP-SESSION-206..209
ACP-RESUME-001 ACP-RESUME-002 ACP-RESUME-202 ACP-RESUME-204..210 ACP-RESUME-213 ACP-RESUME-214 ACP-RESUME-217..221 ACP-RESUME-223 ACP-RESUME-224 ACP-RESUME-226
ACP-LIST-001 ACP-LIST-003 ACP-LIST-004 ACP-LIST-203 ACP-LIST-205 ACP-LIST-207 ACP-LIST-208 ACP-LIST-209
ACP-CLOSE-001 ACP-CLOSE-002 ACP-CLOSE-003 ACP-CLOSE-204..206 ACP-DELETE-001 ACP-DELETE-002 ACP-DELETE-204 ACP-DELETE-205
ACP-ARCHIVE-002 ACP-ARCHIVE-003 ACP-ARCHIVE-005 ACP-ARCHIVE-201 ACP-ADDDIRS-001 ACP-ADDDIRS-202..204 ACP-FORK-201 ACP-FORK-202 ACP-FORK-205 ACP-FORK-206
ACP-SYSPROMPT-001 ACP-SYSPROMPT-002 ACP-SYSPROMPT-003 ACP-SYSPROMPT-202 ACP-MCP-201..204
ACP-CONFIG-001 ACP-CONFIG-002 ACP-CONFIG-201 ACP-CONFIG-203 ACP-CONFIG-206..212
ACP-OPTIONS-001..006 ACP-OPTIONS-008..011 ACP-OPTIONS-201 ACP-COMMANDS-201 ACP-COMMANDS-202
ACP-AUTH-001..008 ACP-AUTH-206 ACP-AUTH-208 ACP-AUTH-211
ACP-PATCH-201 ACP-PATCH-203..205 ACP-PATCH-208 ACP-PATCH-210..216 ACP-PLAN-003
ACP-TOOLCANCEL-201..204 ACP-TOOLCANCEL-206 ACP-TOOLCANCEL-208 ACP-TOOLCANCEL-210 ACP-TERMCANCEL-201..204 ACP-TERMCANCEL-206 ACP-TERMCANCEL-208 ACP-TERMCANCEL-210
ACP-ENUM-201 ACP-ENUM-203 ACP-ENUM-204 ACP-META-001 ACP-META-201..203
ACP-ERROR-001 ACP-ERROR-003 ACP-ERROR-004 ACP-ERROR-006 ACP-ERROR-008 ACP-ERROR-204 ACP-STDERR-001 ACP-INFO-PARSE-001 ACP-INFO-INVALIDREQ-001
```

(Ranges abbreviate only consecutive-in-the-tool-output ids that the tool listed; the exact list is the `- ACP-...` lines of Appendix A section 6, which is authoritative. Note "affected" includes rows that merely cite a changed `$def` or a changed RFD whose cited lines are untouched, e.g. all `ACP-SUBAGENT-*` rows cite `rfds/subagents.mdx`, which changed elsewhere.)

### Ledger entries inside a change (60 of 152)

Listed verbatim at the end of Appendix A section 6 (`- ledger ...` lines). Rough clusters: prompt-lifecycle (held prompts, background work, entity IDs, idempotency, cursors); initialization/transports/session-setup (in-flight `initialize`, connection end, stdin EOF); extensibility/error; `auth/status` entries citing `rfds/get-auth-state.mdx` (RFD now Completed, docs now state the rules); elicitation; replay/close/system prompt/archive/skills/config options; icon, multi-user and permission-option names; tool-call/terminal/cancellation; subagent child rules citing `rfds/subagents.mdx` (RFD now Completed); `session/status`, `session/set_title`, `proxy/initialize`, `providers/list` headers. Each researcher re-checks that no ledger `reason` rests on a TCK choice, per `docs/spec-updates.md`.

## 5. New areas with no current v2 requirements

- **Session rewind** (`session/rewind`, `session_rewound`, Client `session.rewind`, cursor `capabilities.rewind`): docs touch points `initialization.mdx`, `prompt-lifecycle.mdx` (cursors), `overview.mdx` (retry table, unstable table), `extensibility.mdx`; RFD `rfds/session-rewind.mdx` (Draft, new) and `rfds/session-cursors.mdx` (Draft, changed). Draft RFD, so cite only where docs don't state the rule.
- **Quotas and limits** (`quota/status`, `quota/status_update`, Agent `quota`, `-32003`, `-32004`): docs touch points `initialization.mdx`, `overview.mdx`, `error.mdx`; RFD `rfds/quotas-and-limits.mdx` (Draft, new, 906 lines). No dedicated draft doc page.
- **Session titles** and **authentication status** are now documented as stable draft pages (new `session-titles.mdx`; `authentication.mdx` section): existing rows/ledger entries that cited their RFDs can now cite docs.
- **Session fork** has its own new page (`session-fork.mdx`); `rfds/session-fork.mdx` and `session-cursors.mdx` changed (Draft).

## 6. Recommendation on depth

**Full audit of v2.** Reasons: (1) v2 schema version changed `2.0.0-alpha.16` -> `2.0.0-beta.7` (mandatory trigger); (2) core hit on 15 `prompt-lifecycle.mdx` sections plus 6 whole-doc core docs, 4 `session-setup.mdx` sections, and 4 core `$defs`; (3) all 22 draft docs changed, so diff mode would not narrow anything; (4) 17 tracked RFDs are newly tracked and unaudited, and the first-run rule applies to them; (5) the schema root gained `allOf`/`x-methods` and per-def `x-state`/`x-scope`, which `validation.py` parses structurally.

**Proposed impact-research units** (one per affected doc; each tracked RFD separate):

Doc units (21; `schema.mdx` is generated and has no unit: its changes follow from the schema, covered by the re-vendor checks and the area researchers):

1. `prompt-lifecycle.mdx` (heavy, core; recommend Opus; consider asking for the two halves reported separately: the core sections vs the standalone features: session-directed messages, notices, suggestions, compaction, cursors/rewind, usage)
2. `initialization.mdx` (core, includes new capabilities `session.rewind`, `quota`)
3. `session-setup.mdx` (core sections + system prompt, MCP servers, additional roots)
4. `error.mdx` (core, includes `-32003`/`-32004`)
5. `cancellation.mdx` (core)
6. `extensibility.mdx` (core)
7. `content.mdx` (core)
8. `transports.mdx` (core)
9. `overview.mdx` (core; first fix the map section address; includes the new "Retrying requests" section outside the mapped sections)
10. `tool-calls.mdx`
11. `subagents.mdx` (also relabel Preview->Completed RFD citations)
12. `authentication.mdx` (auth status now stable; ledger entries citing `get-auth-state`)
13. `session-titles.mdx` (new)
14. `session-fork.mdx` (new)
15. `session-list.mdx`
16. `session-config-options.mdx`
17. `elicitation.mdx`
18. `slash-commands.mdx`
19. `agent-plan.mdx`
20. `session-delete.mdx` (7-line diff)
21. `security.mdx` (10-line diff)

Tracked-RFD units (17, each separate, all Draft->Preview, none audited before; apply tier cap and docs-precedence rules): `rfds/v2/overview`, `rfds/v2/prompt`, `rfds/v2/enum-variant-extension`, `rfds/v2/client-filesystem-terminal-capabilities`, `rfds/v2/plan-variants`, `rfds/v2/tool-call-updates`, `rfds/v2/message-updates`, `rfds/v2/permission-requests`, `rfds/v2/required-session-methods`, `rfds/v2/session-resume-replay`, `rfds/v2/diff-file-states`, `rfds/v2/terminal-output`, `rfds/v2/meta-patches`, `rfds/v2/background-work`, `rfds/v2/session-replay-complete`, `rfds/v2/idempotency-keys`, `rfds/session-options` (shared with v1; coordinate with the v1 inventory). The 1-line-diff ones (`client-filesystem-terminal-capabilities`, `required-session-methods`, `terminal-output`, `meta-patches`, `tool-call-updates`) may be paired in one researcher if the orchestrator wants fewer units, but they still need a full read.

Additional non-doc units the orchestrator may want (not asked, my suggestion):
- **New-feature unit:** session rewind + quotas (Draft RFDs `session-rewind`, `quotas-and-limits`, `session-cursors`, `token-usage`) deciding what, if anything, to add (Draft RFD: cite only where docs are silent).
- **Re-vendor check unit (for the programmer slice, not research):** `protocol.py`/`validation.py` against the new root `allOf`/`x-methods`, `x-state`/`x-scope`, `Error` `-32022` `if/then`, `ErrorCode` additions, `UsageUpdate`/`CompactionUpdate` shape changes, and fixing the map's `Communication Model` address; relabel RFD stages (section 3).

Counts: 21 doc units + 17 RFD units = 38, plus optional new-feature unit.

## Testability notes

Not applicable to an inventory; each unit's report will classify tiers. One inventory-level observation: `session/rewind` and `quota/status` are capability-gated by new `initialize` markers (`session.rewind` on the Client, `quota` on the Agent), so a TCK test for either could only run when the Agent advertises `quota` (for rewind, the Agent only sees `session.rewind` if the TCK advertises it as a Client; that gating choice is for the new-feature researcher to examine against the ledger rule that a reason must not rest on a TCK choice).

## Discrepancies

- `overview.mdx` heading renamed `Communication Model` -> `Communication model`; `spec-tracker/maps/v2.toml:145` still uses the old address (tool note, section 3 of Appendix A).
- The tool's schema line says "244 changed `$defs`", which overstates structural change: only 30 differ beyond description/title (my compare). Do not treat all 244 as semantic changes.
- `docs/docs.json` now tags the v2 protocol group "Preview" while the pages keep the `draft/` path and the unstable schema still carries the "Draft: In Progress and May Change" group; `docs/requirements.md` says citations use the draft tree, which is still correct. No conflict, but the "v2 (Draft)" wording in TCK docs/`VENDORED.md` ("v2 is Draft") is now stale relative to upstream's Preview label; for the orchestrator to decide.

## Open questions

- Is the stage label for the v2 protocol itself ("Draft" in `VENDORED.md`, README, CLAUDE.md) to be changed to Preview? (Routing: orchestrator/user; not an RFD stage.)
- `session-options` is tracked for both versions: which inventory/researcher owns it? Suggest the v1 and v2 runs each audit it against their own schema.
- Whether the new-feature work (rewind, quotas) is in scope for this update or deferred.

---

## Appendix A: full `spec-impact` output

Command: `uv run --package spec-tracker spec-impact 3ea94133bb4e7cfdb1105df75660ff83e66acf62 6cfd016aa671d049c7ae35a0354f09b68168050c --version v2 --spec-repo /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` (exit 0). Verbatim:

````markdown
# Spec impact (v2): `3ea94133bb4e` -> `6cfd016aa671`

Base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target `6cfd016aa671d049c7ae35a0354f09b68168050c`. Scope: `docs/protocol/v2/draft/`, `schema/v2/`, `docs/rfds/`.

## 1. Changed files

- modified: `docs/protocol/v2/draft/agent-plan.mdx`
- modified: `docs/protocol/v2/draft/authentication.mdx`
- modified: `docs/protocol/v2/draft/cancellation.mdx`
- modified: `docs/protocol/v2/draft/content.mdx`
- modified: `docs/protocol/v2/draft/elicitation.mdx`
- modified: `docs/protocol/v2/draft/error.mdx`
- modified: `docs/protocol/v2/draft/extensibility.mdx`
- modified: `docs/protocol/v2/draft/initialization.mdx`
- modified: `docs/protocol/v2/draft/overview.mdx`
- modified: `docs/protocol/v2/draft/prompt-lifecycle.mdx`
- modified: `docs/protocol/v2/draft/schema.mdx`
- modified: `docs/protocol/v2/draft/security.mdx`
- modified: `docs/protocol/v2/draft/session-config-options.mdx`
- modified: `docs/protocol/v2/draft/session-delete.mdx`
- added: `docs/protocol/v2/draft/session-fork.mdx`
- modified: `docs/protocol/v2/draft/session-list.mdx`
- modified: `docs/protocol/v2/draft/session-setup.mdx`
- added: `docs/protocol/v2/draft/session-titles.mdx`
- modified: `docs/protocol/v2/draft/slash-commands.mdx`
- modified: `docs/protocol/v2/draft/subagents.mdx`
- modified: `docs/protocol/v2/draft/tool-calls.mdx`
- modified: `docs/protocol/v2/draft/transports.mdx`
- modified: `docs/rfds/auth-methods.mdx`
- modified: `docs/rfds/boolean-config-option.mdx`
- modified: `docs/rfds/elicitation.mdx`
- removed: `docs/rfds/end-turn-token-usage.mdx`
- modified: `docs/rfds/get-auth-state.mdx`
- modified: `docs/rfds/mcp-over-acp.mdx`
- modified: `docs/rfds/plan-operations.mdx`
- modified: `docs/rfds/proxy-chains.mdx`
- added: `docs/rfds/quotas-and-limits.mdx`
- modified: `docs/rfds/rust-sdk-v1.mdx`
- modified: `docs/rfds/session-compaction.mdx`
- modified: `docs/rfds/session-cursors.mdx`
- modified: `docs/rfds/session-fork.mdx`
- modified: `docs/rfds/session-options.mdx`
- added: `docs/rfds/session-rewind.mdx`
- modified: `docs/rfds/session-set-title.mdx`
- modified: `docs/rfds/session-usage.mdx`
- modified: `docs/rfds/speed-config-category.mdx`
- modified: `docs/rfds/subagents.mdx`
- added: `docs/rfds/token-usage.mdx`
- modified: `docs/rfds/updates.mdx`
- modified: `docs/rfds/v2/background-work.mdx`
- modified: `docs/rfds/v2/client-filesystem-terminal-capabilities.mdx`
- modified: `docs/rfds/v2/diff-file-states.mdx`
- modified: `docs/rfds/v2/enum-variant-extension.mdx`
- modified: `docs/rfds/v2/idempotency-keys.mdx`
- modified: `docs/rfds/v2/message-updates.mdx`
- modified: `docs/rfds/v2/meta-patches.mdx`
- modified: `docs/rfds/v2/overview.mdx`
- modified: `docs/rfds/v2/permission-requests.mdx`
- modified: `docs/rfds/v2/plan-variants.mdx`
- modified: `docs/rfds/v2/prompt.mdx`
- modified: `docs/rfds/v2/required-session-methods.mdx`
- modified: `docs/rfds/v2/session-replay-complete.mdx`
- modified: `docs/rfds/v2/session-resume-replay.mdx`
- modified: `docs/rfds/v2/terminal-output.mdx`
- modified: `docs/rfds/v2/tool-call-updates.mdx`
- modified: `schema/v2/CHANGELOG.md`
- modified: `schema/v2/Cargo.toml`
- modified: `schema/v2/meta.json`
- modified: `schema/v2/meta.unstable.json`
- modified: `schema/v2/schema.json`
- modified: `schema/v2/schema.unstable.json`

## 2. Doc hunks -> sections

Base-side sections for removed or modified text, target-side for pure additions.

### `docs/protocol/v2/draft/agent-plan.mdx` (modified)

- `-6,1 +6,1` (base): `(intro)`
- `-8,1 +8,1` (base): `(intro)`
- `-10,1 +10,1` (base): `(intro)`
- `-12,1 +12,1` (base): `(intro)`
- `-67,12 +66,0` (base): `Unstable plan operations`
- `-101,1 +89,3` (base): `Unstable plan operations > Markdown plans`
- `-109,3 +99,1` (base): `Unstable plan operations > Markdown plans`
- `-133,1 +121,1` (base): `Removing plans`
- `-146,1 +134,3` (base): `Plan entries`

### `docs/protocol/v2/draft/authentication.mdx` (modified)

- `-10,1 +10,3` (base): `(intro)`
- `-51,2 +53,2` (base): `Advertising authentication`
- `-59,1 +61,1` (base): `Advertising authentication`
- `-89,1 +91,1` (base): `Advertising authentication > Authentication method types`
- `-99,0 +102,2` (target): `Advertising authentication > Authentication method types`
- `-193,3 +197,3` (base): `Agent-handled authentication`
- `-204,2 +208,2` (base): `Terminal authentication`
- `-209,1 +213,1` (base): `Terminal authentication`
- `-215,1 +219,1` (base): `Terminal authentication`
- `-228,1 +232,1` (base): `Authentication failures during session work`
- `-232,1 +236,1` (base): `Authentication failures during session work`
- `-238,1 +242,1` (base): `Authentication failures during session work`
- `-240,2 +244,1` (base): `Authentication failures during session work`
- `-248,1 +251,1` (base): `Logging out`
- `-278,2 +281,2` (base): `Active sessions`
- `-283,0 +287,212` (target): `Active sessions` | `Authentication status` | `Authentication status > Querying the status` | `Authentication status > States` | `Authentication status > Accounts` | `Authentication status > Status updates`

### `docs/protocol/v2/draft/cancellation.mdx` (modified)

- `-2,1 +2,1` (base): `(intro)`
- `-14,1 +14,11` (base): ``$/cancel_request` notification`
- `-29,1 +39,1` (base): ``$/cancel_request` notification`
- `-35,1 +45,1` (base): ``$/cancel_request` notification`
- `-43,3 +53,3` (base): ``$/cancel_request` notification`
- `-54,1 +64,1` (base): `Internal cancellation`
- `-58,1 +68,1` (base): `Internal cancellation`

### `docs/protocol/v2/draft/content.mdx` (modified)

- `-13,0 +14,14` (target): `Plain text and Markdown`
- `-24,1 +38,1` (base): `Content types`
- `-28,1 +42,1` (base): `Content types`
- `-32,1 +46,1` (base): `Content types > Text content`
- `-44,1 +58,2` (base): `Content types > Text content`
- `-60,1 +75,1` (base): `Content types > Image content`
- `-93,1 +108,1` (base): `Content types > Audio content`
- `-131,1 +146,1` (base): `Content types > Embedded resource`
- `-140,1 +155,1` (base): `Content types > Embedded resource`
- `-146,1 +161,2` (base): `Content types > Embedded resource`
- `-155,1 +171,1` (base): `Content types > Embedded resource`
- `-204,1 +220,1` (base): `Content types > Resource link`
- `-212,1 +228,1` (base): `Content types > Resource link`
- `-216,1 +232,2` (base): `Content types > Resource link`
- `-221,1 +238,2` (base): `Content types > Resource link`

### `docs/protocol/v2/draft/elicitation.mdx` (modified)

- `-66,0 +67,10` (target): `Creating an elicitation`
- `-68,1 +78,6` (base): `Creating an elicitation`
- `-70,5 +85,10` (base): `Creating an elicitation`
- `-128,0 +149,4` (target): `Creating an elicitation > Form mode`
- `-132,7 +156,7` (base): `Creating an elicitation > Form mode`
- `-140,2 +164,3` (base): `Creating an elicitation > Form mode`
- `-143,0 +169,2` (target): `Creating an elicitation > Form mode`
- `-147,1 +174,1` (base): `Creating an elicitation > Form mode`
- `-151,2 +178,1` (base): `Creating an elicitation > Form mode`
- `-181,0 +208,9` (target): `Creating an elicitation > URL mode`
- `-196,0 +232,15` (target): `Responses`
- `-201,1 +251,1` (base): `Responses`
- `-218,0 +269,12` (target): `Responses > URL completion`
- `-252,1 +314,1` (base): `URL security`
- `-271,1 +333,1` (base): `URL security`

### `docs/protocol/v2/draft/error.mdx` (modified)

- `-9,1 +9,1` (base): `(intro)`
- `-38,1 +38,1` (base): `Error codes`
- `-45,0 +46,2` (target): `Common cases > Unknown methods`
- `-48,1 +50,1` (base): `Common cases > Invalid parameters`
- `-50,1 +52,1` (base): `Common cases > Invalid parameters`
- `-56,1 +58,3` (base): `Common cases > Unknown sessions`
- `-62,1 +66,1` (base): `Common cases > Requests before initialization`
- `-67,0 +72,1` (target): `Unstable features`
- `-69,1 +73,0` (base): `Unstable features`
- `-70,0 +75,3` (target): `Unstable features`

### `docs/protocol/v2/draft/extensibility.mdx` (modified)

- `-16,1 +16,1` (base): `Experimental features and negotiation`
- `-26,1 +26,1` (base): `Experimental features and negotiation > When a capability is required`
- `-31,14 +31,14` (base): `Experimental features and negotiation > When a capability is required`
- `-77,1 +77,1` (base): `The `_meta` field`
- `-100,1 +100,1` (base): `The `_meta` field`
- `-111,1 +111,1` (base): `The `_meta` field > Metadata patches`
- `-162,1 +162,1` (base): `Unknown object fields`

### `docs/protocol/v2/draft/initialization.mdx` (modified)

- `-90,1 +90,1` (base): `Before initialization completes`
- `-98,1 +98,1` (base): `Protocol version`
- `-106,1 +106,1` (base): `Protocol version > Version negotiation`
- `-108,1 +108,1` (base): `Protocol version > Version negotiation`
- `-133,1 +133,1` (base): `Protocol version > Version negotiation`
- `-137,1 +137,1` (base): `Protocol version > Version negotiation > Repeating initialization`
- `-141,1 +141,1` (base): `Protocol version > Version negotiation > Repeating initialization`
- `-149,1 +149,1` (base): `Capabilities`
- `-177,1 +177,1` (base): `Capabilities > Client capabilities > Terminal authentication`
- `-213,1 +213,1` (base): `Capabilities > Client capabilities > Session (unstable)`
- `-260,1 +260,2` (base): `Capabilities > Client capabilities > Session (unstable)`
- `-270,0 +272,11` (target): `Capabilities > Client capabilities > Session (unstable)`
- `-289,4 +301,4` (base): `Capabilities > Agent capabilities`
- `-301,0 +314,7` (target): `Capabilities > Agent capabilities`
- `-312,2 +331,3` (base): `Capabilities > Agent capabilities > Session capabilities`
- `-333,0 +354,8` (target): `Capabilities > Agent capabilities > Session capabilities`
- `-343,3 +371,3` (base): `Capabilities > Agent capabilities > Session capabilities`
- `-361,8 +388,0` (base): `Capabilities > Agent capabilities > Session capabilities`
- `-390,1 +410,1` (base): `Capabilities > Agent capabilities > Session prompt capabilities`
- `-457,2 +477,2` (base): `Implementation information`
- `-462,3 +482,4` (base): `Implementation information`

### `docs/protocol/v2/draft/overview.mdx` (modified)

- `-8,1 +8,3` (base): `Communication Model`
- `-17,0 +20,1` (target): `Communication model`
- `-28,1 +31,1` (base): `Message flow`
- `-37,1 +40,1` (base): `Message flow`
- `-44,1 +47,1` (base): `Message flow`
- `-125,0 +129,9` (target): `Agent > Optional methods`
- `-144,0 +157,25` (target): `Agent > Optional methods`
- `-158,1 +195,1` (base): `Client`
- `-193,0 +231,9` (target): `Client > Notifications`
- `-212,2 +258,3` (base): `Client > Notifications`
- `-219,0 +267,55` (target): `Retrying requests`
- `-257,13 +359,12` (base): `Unstable features`

### `docs/protocol/v2/draft/prompt-lifecycle.mdx` (modified)

- `-6,1 +6,1` (base): `(intro)`
- `-33,1 +33,1` (base): `Session updates`
- `-72,1 +72,5` (base): `Session updates > Entity IDs`
- `-78,1 +82,1` (base): `Session updates > Session-directed messages`
- `-136,3 +140,3` (base): `Session updates > Session-directed messages`
- `-196,1 +200,1` (base): `Foreground and background work > Background work`
- `-214,4 +218,4` (base): `Foreground and background work > Background work`
- `-262,5 +266,10` (base): `Prompt lifecycle`
- `-331,1 +340,1` (base): `Prompt lifecycle > 1. User message`
- `-376,0 +386,8` (target): `Prompt lifecycle > 2. Prompt accepted`
- `-384,1 +401,3` (base): `Prompt lifecycle > 2. Prompt accepted`
- `-390,1 +409,1` (base): `Prompt lifecycle > 2. Prompt accepted`
- `-392,1 +411,1` (base): `Prompt lifecycle > 2. Prompt accepted`
- `-400,1 +419,1` (base): `Prompt lifecycle > 2. Prompt accepted > Prompts during active work`
- `-404,1 +423,1` (base): `Prompt lifecycle > 2. Prompt accepted > Prompts during active work`
- `-419,1 +438,1` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-455,1 +474,1` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-463,1 +482,1` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-467,1 +486,3` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-469,1 +490,1` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-471,1 +492,1` (base): `Prompt lifecycle > 2. Prompt accepted > Retrying a prompt`
- `-479,1 +500,1` (base): `Prompt lifecycle > 3. Agent reports output`
- `-496,1 +517,1` (base): `Prompt lifecycle > 3. Agent reports output`
- `-569,1 +590,1` (base): `Prompt lifecycle > 3. Agent reports output > Message IDs`
- `-583,1 +604,1` (base): `Prompt lifecycle > 3. Agent reports output > Message IDs`
- `-646,2 +667,2` (base): `Prompt lifecycle > 3. Agent reports output > Session notices`
- `-687,1 +708,1` (base): `Prompt lifecycle > 3. Agent reports output > Session notices`
- `-691,2 +712,2` (base): `Prompt lifecycle > 3. Agent reports output > Session notices`
- `-695,1 +716,1` (base): `Prompt lifecycle > 3. Agent reports output > Session notices`
- `-701,1 +722,1` (base): `Prompt lifecycle > 3. Agent reports output > Session notices`
- `-750,1 +771,1` (base): `Prompt lifecycle > 3. Agent reports output > Prompt suggestions (unstable)`
- `-768,1 +789,1` (base): `Prompt lifecycle > 3. Agent reports output > Prompt suggestions (unstable)`
- `-772,3 +793,3` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-799,3 +820,6` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-817,1 +841,1` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-824,1 +848,1` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-849,1 +873,1` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-880,1 +904,1` (base): `Prompt lifecycle > 3. Agent reports output > Session compaction`
- `-916,3 +940,3` (base): `Prompt lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-959,2 +983,1` (base): `Prompt lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-962,3 +985,4` (base): `Prompt lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-971,2 +995,2` (base): `Prompt lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-1001,20 +1025,1` (base): `Prompt lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-1053,1 +1058,5` (base): `Prompt lifecycle > 3. Agent reports output > Session usage updates`
- `-1059,1 +1068,1` (base): `Prompt lifecycle > 4. Report completion`
- `-1078,1 +1087,1` (base): `Prompt lifecycle > 4. Report completion`
- `-1109,2 +1118,1` (base): `Prompt lifecycle > 4. Report completion > End-turn token usage (unstable)`
- `-1137,2 +1145,1` (base): `Prompt lifecycle > 5. Tool invocation and status reporting`
- `-1169,1 +1176,1` (base): `Prompt lifecycle > 5. Tool invocation and status reporting`
- `-1209,1 +1216,1` (base): `Stop reasons`
- `-1236,1 +1243,1` (base): `Stop reasons`
- `-1269,1 +1276,1` (base): `Failures`
- `-1271,1 +1278,1` (base): `Failures`
- `-1308,4 +1315,5` (base): `Session states`
- `-1326,0 +1335,1` (target): `Session states > Initial state and synchronization`
- `-1354,1 +1363,1` (base): `Session states > State transitions`
- `-1374,0 +1384,14` (target): `Session states > Waiting for user action`
- `-1389,1 +1412,1` (base): `Session states > Work boundaries and local commands`
- `-1420,1 +1443,1` (base): `Session states > Lifecycle examples`
- `-1426,1 +1449,3` (base): `Session states > Lifecycle examples`
- `-1446,1 +1471,1` (base): `Cancellation`
- `-1460,5 +1485,1` (base): `Cancellation`
- `-1466,2 +1487,3` (base): `Cancellation`
- `-1478,3 +1500,1` (base): `Cancellation`

### `docs/protocol/v2/draft/schema.mdx` (modified)

- `-9,1 +9,3` (base): `(intro)`
- `-14,1 +16,1` (base): `Agent`
- `-17,1 +19,1` (base): `Agent`
- `-22,1 +24,1` (base): `Agent > auth/login`
- `-29,2 +31,2` (base): `Agent > auth/login`
- `-32,2 +34,2` (base): `Agent > auth/login`
- `-35,1 +37,1` (base): `Agent > auth/login`
- `-52,1 +54,1` (base): `Agent > auth/login > LoginAuthRequest`
- `-73,1 +75,1` (base): `Agent > auth/login > LoginAuthResponse`
- `-91,1 +93,1` (base): `Agent > auth/logout`
- `-109,1 +111,1` (base): `Agent > auth/logout > LogoutAuthRequest`
- `-126,1 +128,1` (base): `Agent > auth/logout > LogoutAuthResponse`
- `-137,3 +139,1` (base): `Agent > auth/status`
- `-141,1 +141,3` (base): `Agent > auth/status`
- `-143,2 +145,1` (base): `Agent > auth/status`
- `-148,4 +148,0` (base): `Agent > auth/status > AuthStatusRequest`
- `-154,1 +151,2` (base): `Agent > auth/status > AuthStatusRequest`
- `-156,2 +154,6` (base): `Agent > auth/status > AuthStatusRequest`
- `-164,1 +166,1` (base): `Agent > auth/status > AuthStatusRequest`
- `-174,1 +176,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-176,1 +178,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-178,1 +180,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-185,1 +187,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-193,1 +195,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-196,2 +198,2` (base): `Agent > auth/status > AuthStatusResponse`
- `-201,1 +203,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-203,2 +205,2` (base): `Agent > auth/status > AuthStatusResponse`
- `-210,1 +212,1` (base): `Agent > initialize`
- `-215,1 +217,1` (base): `Agent > initialize`
- `-218,1 +220,1` (base): `Agent > initialize`
- `-221,1 +223,1` (base): `Agent > initialize`
- `-229,1 +231,1` (base): `Agent > initialize > InitializeRequest`
- `-238,1 +240,1` (base): `Agent > initialize > InitializeRequest`
- `-246,1 +248,1` (base): `Agent > initialize > InitializeRequest`
- `-255,1 +257,1` (base): `Agent > initialize > InitializeRequest`
- `-262,1 +264,1` (base): `Agent > initialize > InitializeResponse`
- `-271,1 +273,1` (base): `Agent > initialize > InitializeResponse`
- `-279,1 +281,1` (base): `Agent > initialize > InitializeResponse`
- `-281,1 +283,1` (base): `Agent > initialize > InitializeResponse`
- `-283,1 +285,1` (base): `Agent > initialize > InitializeResponse`
- `-287,1 +289,1` (base): `Agent > initialize > InitializeResponse`
- `-296,2 +298,2` (base): `Agent > initialize > InitializeResponse`
- `-300,1 +302,1` (base): `Agent > initialize > InitializeResponse`
- `-326,1 +328,1` (base): `Agent > mcp/message > MessageMcpNotification`
- `-369,1 +371,1` (base): `Agent > providers/disable > DisableProviderRequest`
- `-393,1 +395,1` (base): `Agent > providers/disable > DisableProviderResponse`
- `-408,1 +410,1` (base): `Agent > providers/list`
- `-423,1 +425,1` (base): `Agent > providers/list > ListProvidersRequest`
- `-444,1 +446,1` (base): `Agent > providers/list > ListProvidersResponse`
- `-479,1 +481,1` (base): `Agent > providers/set > SetProviderRequest`
- `-516,1 +518,62` (base): `Agent > providers/set > SetProviderResponse`
- `-521,0 +585,6` (target): `Agent > quota/status > QuotaStatusResponse`
- `-533,1 +602,1` (base): `Agent > session/archive`
- `-555,1 +624,1` (base): `Agent > session/archive > ArchiveSessionRequest`
- `-579,1 +648,1` (base): `Agent > session/archive > ArchiveSessionResponse`
- `-590,1 +659,3` (base): `Agent > session/cancel`
- `-603,5 +674,6` (base): `Agent > session/cancel`
- `-615,4 +686,0` (base): `Agent > session/cancel`
- `-623,1 +691,2` (base): `Agent > session/cancel > CancelSessionNotification`
- `-632,1 +701,1` (base): `Agent > session/cancel > CancelSessionNotification`
- `-658,1 +727,2` (base): `Agent > session/close > CloseSessionRequest`
- `-670,1 +740,1` (base): `Agent > session/close > CloseSessionRequest`
- `-679,1 +749,1` (base): `Agent > session/close > CloseSessionRequest`
- `-699,1 +769,1` (base): `Agent > session/close > CloseSessionResponse`
- `-712,1 +782,1` (base): `Agent > session/delete`
- `-725,1 +795,1` (base): `Agent > session/delete > DeleteSessionRequest`
- `-745,1 +815,1` (base): `Agent > session/delete > DeleteSessionResponse`
- `-762,1 +832,1` (base): `Agent > session/fork`
- `-764,3 +834,2` (base): `Agent > session/fork`
- `-768,1 +837,1` (base): `Agent > session/fork`
- `-770,1 +839,3` (base): `Agent > session/fork`
- `-780,2 +851,2` (base): `Agent > session/fork > ForkSessionRequest`
- `-790,1 +861,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-798,1 +869,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-810,1 +881,8` (base): `Agent > session/fork > ForkSessionRequest`
- `-812,2 +890,3` (base): `Agent > session/fork > ForkSessionRequest`
- `-815,9 +894,3` (base): `Agent > session/fork > ForkSessionRequest`
- `-834,1 +907,6` (base): `Agent > session/fork > ForkSessionRequest`
- `-837,2 +915,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-853,1 +930,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-868,0 +946,3` (target): `Agent > session/fork > ForkSessionResponse`
- `-874,1 +954,1` (base): `Agent > session/fork > ForkSessionResponse`
- `-882,1 +962,1` (base): `Agent > session/fork > ForkSessionResponse`
- `-885,1 +965,1` (base): `Agent > session/fork > ForkSessionResponse`
- `-893,1 +973,1` (base): `Agent > session/fork > ForkSessionResponse`
- `-904,1 +984,1` (base): `Agent > session/list`
- `-906,1 +986,1` (base): `Agent > session/list`
- `-917,1 +997,1` (base): `Agent > session/list > ListSessionsRequest`
- `-948,0 +1029,1` (target): `Agent > session/list > ListSessionsRequest`
- `-961,1 +1042,1` (base): `Agent > session/list > ListSessionsResponse`
- `-974,0 +1056,3` (target): `Agent > session/list > ListSessionsResponse`
- `-980,1 +1064,1` (base): `Agent > session/new`
- `-984,1 +1068,1` (base): `Agent > session/new`
- `-986,3 +1070,3` (base): `Agent > session/new`
- `-990,1 +1074,1` (base): `Agent > session/new`
- `-1005,1 +1089,1` (base): `Agent > session/new > NewSessionRequest`
- `-1013,1 +1097,1` (base): `Agent > session/new > NewSessionRequest`
- `-1025,1 +1109,1` (base): `Agent > session/new > NewSessionRequest`
- `-1027,2 +1111,3` (base): `Agent > session/new > NewSessionRequest`
- `-1030,8 +1115,10` (base): `Agent > session/new > NewSessionRequest`
- `-1044,1 +1131,1` (base): `Agent > session/new > NewSessionRequest`
- `-1062,0 +1150,3` (target): `Agent > session/new > NewSessionResponse`
- `-1070,1 +1160,1` (base): `Agent > session/new > NewSessionResponse`
- `-1078,1 +1168,1` (base): `Agent > session/new > NewSessionResponse`
- `-1081,1 +1171,1` (base): `Agent > session/new > NewSessionResponse`
- `-1089,1 +1179,1` (base): `Agent > session/new > NewSessionResponse`
- `-1109,1 +1199,1` (base): `Agent > session/options`
- `-1132,1 +1222,1` (base): `Agent > session/options > SessionOptionsRequest`
- `-1140,1 +1230,1` (base): `Agent > session/options > SessionOptionsRequest`
- `-1142,1 +1232,2` (base): `Agent > session/options > SessionOptionsRequest`
- `-1174,1 +1265,1` (base): `Agent > session/options > SessionOptionsResponse`
- `-1185,1 +1276,1` (base): `Agent > session/options > SessionOptionsResponse`
- `-1197,1 +1288,1` (base): `Agent > session/options > SessionOptionsResponse`
- `-1212,1 +1303,1` (base): `Agent > session/prompt`
- `-1228,1 +1319,1` (base): `Agent > session/prompt > PromptRequest`
- `-1239,1 +1330,1` (base): `Agent > session/prompt > PromptRequest`
- `-1247,2 +1338,1` (base): `Agent > session/prompt > PromptRequest`
- `-1254,3 +1344,9` (base): `Agent > session/prompt > PromptRequest`
- `-1273,1 +1369,1` (base): `Agent > session/prompt > PromptRequest`
- `-1278,1 +1374,1` (base): `Agent > session/prompt > PromptRequest`
- `-1293,1 +1389,1` (base): `Agent > session/prompt > PromptResponse`
- `-1306,1 +1402,1` (base): `Agent > session/prompt > PromptResponse`
- `-1319,1 +1415,1` (base): `Agent > session/prompt > PromptResponse`
- `-1329,2 +1425,2` (base): `Agent > session/resume`
- `-1345,1 +1441,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1353,1 +1449,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1357,1 +1453,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1366,1 +1462,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1368,2 +1464,3` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1371,8 +1468,3` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1380,2 +1472,8` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1399,1 +1497,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1401,2 +1499,2` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1404,1 +1502,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1418,1 +1516,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1430,1 +1528,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1441,1 +1539,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1449,1 +1547,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1452,1 +1550,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1457,1 +1555,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1460,1 +1558,1` (base): `Agent > session/resume > ResumeSessionResponse`
- `-1464,0 +1563,84` (target): `Agent > session/resume > ResumeSessionResponse` | `Agent > session/rewind` | `Agent > session/rewind > RewindSessionRequest` | `Agent > session/rewind > RewindSessionResponse`
- `-1474,1 +1656,4` (base): `Agent > session/set_config_option > SetSessionConfigOptionRequest`
- `-1485,1 +1670,1` (base): `Agent > session/set_config_option > SetSessionConfigOptionRequest`
- `-1571,1 +1756,1` (base): `Agent > session/set_config_option > SetSessionConfigOptionResponse`
- `-1585,4 +1769,0` (base): `Agent > session/set_title`
- `-1591,1 +1772,1` (base): `Agent > session/set_title`
- `-1593,2 +1774,2` (base): `Agent > session/set_title`
- `-1598,4 +1778,0` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1606,2 +1783,5` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1609,2 +1789,1` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1617,1 +1796,1` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1625,1 +1804,1` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1628,1 +1807,1` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1630,4 +1809,3` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1639,4 +1816,0` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1644,0 +1819,2` (target): `Agent > session/set_title > SetSessionTitleResponse`
- `-1650,1 +1826,1` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1658,1 +1834,1` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1660,1 +1836,1` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1674,1 +1850,1` (base): `Agent > session/status`
- `-1686,1 +1862,1` (base): `Agent > session/status > SessionStatusRequest`
- `-1695,1 +1871,1` (base): `Agent > session/status > SessionStatusRequest`
- `-1722,1 +1898,1` (base): `Agent > session/status > SessionStatusResponse`
- `-1733,2 +1909,2` (base): `Agent > session/status > SessionStatusResponse`
- `-1755,1 +1931,1` (base): `Agent > session/unarchive`
- `-1768,1 +1944,1` (base): `Agent > session/unarchive > UnarchiveSessionRequest`
- `-1778,1 +1954,1` (base): `Agent > session/unarchive > UnarchiveSessionRequest`
- `-1802,1 +1978,1` (base): `Agent > session/unarchive > UnarchiveSessionResponse`
- `-1840,1 +2016,1` (base): `Agent > terminal/cancel > CancelTerminalRequest`
- `-1863,1 +2039,1` (base): `Agent > terminal/cancel > CancelTerminalResponse`
- `-1900,1 +2076,1` (base): `Agent > tool_call/cancel > CancelToolCallRequest`
- `-1923,1 +2099,1` (base): `Agent > tool_call/cancel > CancelToolCallResponse`
- `-1933,1 +2109,1` (base): `Client`
- `-1942,3 +2118,1` (base): `Client > auth/status_update`
- `-1946,1 +2120,1` (base): `Client > auth/status_update`
- `-1948,1 +2122,1` (base): `Client > auth/status_update`
- `-1952,1 +2126,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1954,1 +2128,3` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1956,1 +2132,3` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1958,3 +2136,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1967,1 +2143,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1975,1 +2151,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1978,2 +2154,2` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1983,1 +2159,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1985,2 +2161,2` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1999,1 +2175,1` (base): `Client > elicitation/complete > CompleteElicitationNotification`
- `-2008,1 +2184,1` (base): `Client > elicitation/complete > CompleteElicitationNotification`
- `-2028,1 +2204,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2030,1 +2206,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2035,1 +2211,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2041,1 +2217,2` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2051,1 +2228,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2059,1 +2236,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2065,1 +2242,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2123,1 +2300,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2189,1 +2366,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2248,1 +2425,1` (base): `Client > elicitation/create > CreateElicitationResponse`
- `-2255,1 +2432,1` (base): `Client > elicitation/create > CreateElicitationResponse`
- `-2314,1 +2491,1` (base): `Client > elicitation/create > CreateElicitationResponse`
- `-2346,0 +2524,8` (target): `Client > mcp/message > MessageMcpRequest`
- `-2352,1 +2537,1` (base): `Client > mcp/message > MessageMcpRequest`
- `-2371,0 +2557,21` (target): `Client > mcp/message > MessageMcpRequest`
- `-2381,1 +2587,1` (base): `Client > mcp/message > MessageMcpResponse`
- `-2383,2 +2589,2` (base): `Client > mcp/message > MessageMcpResponse`
- `-2394,1 +2600,1` (base): `Client > mcp/message > MessageMcpResponse`
- `-2415,1 +2621,1` (base): `Client > mcp/message > MessageMcpResponse`
- `-2429,0 +2636,43` (target): `Client > mcp/message > MessageMcpResponse` | `Client > quota/status_update` | `Client > quota/status_update > QuotaStatusUpdateNotification`
- `-2435,3 +2684,3` (base): `Client > session/request_permission`
- `-2439,2 +2688,2` (base): `Client > session/request_permission`
- `-2442,0 +2692,6` (target): `Client > session/request_permission`
- `-2449,1 +2704,1` (base): `Client > session/request_permission > RequestPermissionRequest`
- `-2458,1 +2713,1` (base): `Client > session/request_permission > RequestPermissionRequest`
- `-2466,0 +2722,1` (target): `Client > session/request_permission > RequestPermissionRequest`
- `-2487,1 +2743,1` (base): `Client > session/request_permission > RequestPermissionRequest`
- `-2503,1 +2759,1` (base): `Client > session/request_permission > RequestPermissionResponse`
- `-2517,1 +2773,1` (base): `Client > session/update`
- `-2523,4 +2779,3` (base): `Client > session/update`
- `-2532,1 +2787,1` (base): `Client > session/update > UpdateSessionNotification`
- `-2543,1 +2798,1` (base): `Client > session/update > UpdateSessionNotification`
- `-2583,1 +2838,1` (base): `Proxy > proxy/initialize > InitializeProxyRequest`
- `-2585,1 +2840,1` (base): `Proxy > proxy/initialize > InitializeProxyRequest`
- `-2635,1 +2890,1` (base): `Proxy > proxy/successor > ProxySuccessorNotification`
- `-2684,1 +2939,1` (base): `Proxy > proxy/successor > ProxySuccessorRequest`
- `-2711,1 +2966,1` (base): `Protocol Level`
- `-2713,1 +2968,1` (base): `Protocol Level`
- `-2715,6 +2970,4` (base): `Protocol Level`
- `-2736,1 +2989,1` (base): `Protocol Level > $/cancel_request`
- `-2741,1 +2994,1` (base): `Protocol Level > $/cancel_request`
- `-2747,1 +3000,1` (base): `Protocol Level > $/cancel_request > CancelRequestNotification`
- `-2754,1 +3007,1` (base): `Protocol Level > $/cancel_request > CancelRequestNotification`
- `-2777,1 +3030,1` (base): `AgentAuthCapabilities`
- `-2788,1 +3041,1` (base): `AgentAuthCapabilities`
- `-2796,3 +3049,1` (base): `AgentAuthCapabilities`
- `-2800,4 +3051,3` (base): `AgentAuthCapabilities`
- `-2809,1 +3059,1` (base): `AgentCapabilities`
- `-2811,1 +3061,1` (base): `AgentCapabilities`
- `-2821,1 +3071,1` (base): `AgentCapabilities`
- `-2829,1 +3079,1` (base): `AgentCapabilities`
- `-2831,1 +3081,1` (base): `AgentCapabilities`
- `-2842,1 +3092,12` (base): `AgentCapabilities`
- `-2844,2 +3105,3` (base): `AgentCapabilities`
- `-2849,1 +3111,1` (base): `AgentCapabilities`
- `-2851,2 +3113,2` (base): `AgentCapabilities`
- `-2861,1 +3123,1` (base): `AgentMessage`
- `-2880,1 +3142,1` (base): `AgentMessage`
- `-2899,1 +3161,1` (base): `AgentThought`
- `-2918,1 +3180,1` (base): `AgentThought`
- `-2937,1 +3199,1` (base): `Annotations`
- `-2944,1 +3206,1` (base): `Annotations`
- `-2966,1 +3228,1` (base): `Annotations`
- `-2987,1 +3249,1` (base): `AudioContent`
- `-2995,1 +3257,1` (base): `AudioContent`
- `-3012,5 +3274,1` (base): `AuthAccount`
- `-3019,3 +3277,6` (base): `AuthAccount`
- `-3028,1 +3289,1` (base): `AuthAccount`
- `-3036,1 +3297,1` (base): `AuthAccount`
- `-3038,1 +3299,1` (base): `AuthAccount`
- `-3040,1 +3301,1` (base): `AuthAccount`
- `-3044,2 +3305,2` (base): `AuthAccount`
- `-3057,2 +3318,2` (base): `AuthAccount`
- `-3082,1 +3343,1` (base): `AuthMethod`
- `-3088,1 +3349,1` (base): `AuthMethod`
- `-3096,1 +3357,1` (base): `AuthMethod`
- `-3099,0 +3361,1` (target): `AuthMethod`
- `-3105,3 +3367,3` (base): `AuthMethod`
- `-3113,1 +3375,1` (base): `AuthMethod`
- `-3130,1 +3392,1` (base): `AuthMethod`
- `-3138,0 +3401,1` (target): `AuthMethod`
- `-3147,1 +3410,1` (base): `AuthMethod`
- `-3163,1 +3426,1` (base): `AuthMethod`
- `-3173,1 +3436,1` (base): `AuthMethod`
- `-3198,1 +3461,1` (base): `AuthMethodAgent`
- `-3206,0 +3470,1` (target): `AuthMethodAgent`
- `-3215,1 +3479,1` (base): `AuthMethodAgent`
- `-3228,1 +3492,1` (base): `AuthMethodTerminal`
- `-3230,1 +3494,1` (base): `AuthMethodTerminal`
- `-3232,1 +3496,1` (base): `AuthMethodTerminal`
- `-3239,1 +3503,1` (base): `AuthMethodTerminal`
- `-3247,1 +3511,1` (base): `AuthMethodTerminal`
- `-3250,0 +3515,1` (target): `AuthMethodTerminal`
- `-3256,3 +3521,3` (base): `AuthMethodTerminal`
- `-3264,1 +3529,1` (base): `AuthMethodTerminal`
- `-3269,1 +3534,1` (base): `AuthState`
- `-3271,1 +3536,1` (base): `AuthState`
- `-3273,1 +3538,1` (base): `AuthState`
- `-3287,1 +3552,1` (base): `AuthState`
- `-3291,1 +3556,1` (base): `AuthState`
- `-3305,3 +3570,1` (base): `AuthStatusCapabilities`
- `-3309,1 +3572,2` (base): `AuthStatusCapabilities`
- `-3311,1 +3575,1` (base): `AuthStatusCapabilities`
- `-3318,1 +3582,1` (base): `AuthStatusCapabilities`
- `-3328,1 +3592,1` (base): `AvailableCommand`
- `-3340,1 +3604,1` (base): `AvailableCommand`
- `-3348,0 +3613,1` (target): `AvailableCommand`
- `-3357,1 +3622,1` (base): `AvailableCommand`
- `-3382,1 +3647,1` (base): `AvailableCommand`
- `-3390,0 +3656,1` (target): `AvailableCommand`
- `-3393,1 +3659,1` (base): `AvailableCommand`
- `-3422,1 +3688,1` (base): `AvailableCommand`
- `-3430,0 +3697,1` (target): `AvailableCommand`
- `-3433,1 +3700,1` (base): `AvailableCommand`
- `-3459,1 +3726,1` (base): `AvailableCommandInput`
- `-3467,1 +3734,2` (base): `AvailableCommandInput`
- `-3483,1 +3751,1` (base): `AvailableCommandInput`
- `-3511,1 +3779,1` (base): `AvailableCommandsUpdate`
- `-3519,1 +3787,1` (base): `AvailableCommandsUpdate`
- `-3531,1 +3799,1` (base): `BackgroundSubagent`
- `-3551,1 +3819,1` (base): `BackgroundTerminal`
- `-3571,1 +3839,1` (base): `BackgroundToolCall`
- `-3589,1 +3857,2` (base): `BackgroundWork`
- `-3602,1 +3871,1` (base): `BackgroundWork`
- `-3627,1 +3896,1` (base): `BackgroundWork`
- `-3651,1 +3920,1` (base): `BackgroundWork`
- `-3701,1 +3970,1` (base): `BlobResourceContents`
- `-3736,1 +4005,1` (base): `BooleanPropertySchema`
- `-3750,1 +4019,1` (base): `BooleanPropertySchema`
- `-3756,1 +4025,1` (base): `BooleanPropertySchema`
- `-3771,1 +4040,1` (base): `CancelledPermissionOutcome`
- `-3781,1 +4050,1` (base): `ClientAuthCapabilities`
- `-3783,3 +4052,3` (base): `ClientAuthCapabilities`
- `-3792,1 +4061,1` (base): `ClientAuthCapabilities`
- `-3800,1 +4069,1` (base): `ClientAuthCapabilities`
- `-3802,4 +4071,4` (base): `ClientAuthCapabilities`
- `-3811,1 +4080,1` (base): `ClientCapabilities`
- `-3813,1 +4082,1` (base): `ClientCapabilities`
- `-3823,1 +4092,1` (base): `ClientCapabilities`
- `-3831,2 +4100,2` (base): `ClientCapabilities`
- `-3835,1 +4104,1` (base): `ClientCapabilities`
- `-3840,2 +4109,2` (base): `ClientCapabilities`
- `-3843,1 +4112,1` (base): `ClientCapabilities`
- `-3852,1 +4121,1` (base): `ClientCapabilities`
- `-3854,2 +4123,2` (base): `ClientCapabilities`
- `-3866,1 +4135,1` (base): `ClientSessionCapabilities`
- `-3868,2 +4137,2` (base): `ClientSessionCapabilities`
- `-3877,1 +4146,1` (base): `ClientSessionCapabilities`
- `-3885,1 +4154,1` (base): `ClientSessionCapabilities`
- `-3887,2 +4156,2` (base): `ClientSessionCapabilities`
- `-3894,2 +4163,2` (base): `ClientSessionCapabilities`
- `-3897,0 +4167,7` (target): `ClientSessionCapabilities`
- `-3911,1 +4187,1` (base): `Command`
- `-3919,0 +4196,1` (target): `Command`
- `-3928,1 +4205,1` (base): `Command`
- `-3943,1 +4220,1` (base): `CommandPermissionSubject`
- `-3969,1 +4246,1` (base): `CommandsCapabilities`
- `-3971,2 +4248,2` (base): `CommandsCapabilities`
- `-3980,1 +4257,1` (base): `CommandsCapabilities`
- `-3990,3 +4267,3` (base): `CommandsCapabilities`
- `-4004,2 +4281,2` (base): `CommandsSkillCapabilities`
- `-4012,1 +4289,1` (base): `CommandsSkillCapabilities`
- `-4066,1 +4343,1` (base): `CompactionSummaryChunk`
- `-4086,2 +4363,3` (base): `CompactionUpdate`
- `-4096,1 +4374,1` (base): `CompactionUpdate`
- `-4110,1 +4388,1` (base): `CompactionUpdate`
- `-4112,1 +4390,1` (base): `CompactionUpdate`
- `-4113,0 +4392,4` (target): `CompactionUpdate`
- `-4128,1 +4410,1` (base): `ConfigOptionUpdate`
- `-4148,1 +4430,1` (base): `Content`
- `-4170,1 +4452,1` (base): `ContentBlock`
- `-4180,1 +4462,2` (base): `ContentBlock`
- `-4187,1 +4470,1` (base): `ContentBlock`
- `-4195,1 +4478,1` (base): `ContentBlock`
- `-4201,1 +4484,1` (base): `ContentBlock`
- `-4218,1 +4501,1` (base): `ContentBlock`
- `-4226,1 +4509,1` (base): `ContentBlock`
- `-4263,1 +4546,1` (base): `ContentBlock`
- `-4271,1 +4554,1` (base): `ContentBlock`
- `-4295,1 +4578,1` (base): `ContentBlock`
- `-4300,1 +4583,1` (base): `ContentBlock`
- `-4308,1 +4591,1` (base): `ContentBlock`
- `-4314,1 +4597,2` (base): `ContentBlock`
- `-4320,1 +4604,1` (base): `ContentBlock`
- `-4332,1 +4616,1` (base): `ContentBlock`
- `-4343,1 +4627,1` (base): `ContentBlock`
- `-4371,1 +4655,1` (base): `ContentBlock`
- `-4379,1 +4663,1` (base): `ContentBlock`
- `-4407,1 +4691,1` (base): `ContentBlock`
- `-4435,1 +4719,1` (base): `ContentBlock`
- `-4464,1 +4748,1` (base): `ContentChunk`
- `-4492,1 +4776,1` (base): `Cost`
- `-4529,1 +4813,1` (base): `CursorAnchor`
- `-4550,1 +4834,1` (base): `CursorAnchor`
- `-4555,1 +4839,1` (base): `CursorAnchor`
- `-4576,1 +4860,1` (base): `CursorAnchor`
- `-4581,1 +4865,1` (base): `CursorAnchor`
- `-4607,1 +4891,1` (base): `CursorAnchor`
- `-4633,1 +4917,1` (base): `CursorAnchor`
- `-4659,1 +4943,1` (base): `CursorAnchor`
- `-4740,3 +5023,0` (base): `CursorCapabilities`
- `-4750,1 +5031,1` (base): `CursorCapabilities`
- `-4760,1 +5041,8` (base): `CursorCapabilities`
- `-4778,1 +5066,1` (base): `CursorCompactionAnchor`
- `-4800,1 +5088,1` (base): `CursorForkCapabilities`
- `-4807,1 +5095,1` (base): `CursorForkCapabilities`
- `-4843,1 +5131,1` (base): `CursorMessageAnchor`
- `-4856,0 +5145,25` (target): `CursorRewindCapabilities`
- `-4870,1 +5183,1` (base): `CursorToolCallAnchor`
- `-4907,1 +5220,1` (base): `CursorUpdate`
- `-4952,1 +5265,1` (base): `Diff`
- `-4960,1 +5273,1` (base): `Diff`
- `-4977,1 +5290,1` (base): `DiffChange`
- `-4985,1 +5298,1` (base): `DiffChange`
- `-5177,1 +5490,1` (base): `DiffPatch`
- `-5277,1 +5590,1` (base): `ElicitationCapabilities`
- `-5284,1 +5597,1` (base): `ElicitationCapabilities`
- `-5292,1 +5605,1` (base): `ElicitationCapabilities`
- `-5295,1 +5608,1` (base): `ElicitationCapabilities`
- `-5299,1 +5612,1` (base): `ElicitationCapabilities`
- `-5301,2 +5614,2` (base): `ElicitationCapabilities`
- `-5344,1 +5657,1` (base): `ElicitationFormCapabilities`
- `-5351,1 +5664,1` (base): `ElicitationFormCapabilities`
- `-5361,1 +5674,1` (base): `ElicitationFormMode`
- `-5435,1 +5748,1` (base): `ElicitationPropertySchema`
- `-5449,1 +5762,1` (base): `ElicitationPropertySchema`
- `-5487,8 +5799,0` (base): `ElicitationPropertySchema`
- `-5497,1 +5802,1` (base): `ElicitationPropertySchema`
- `-5515,1 +5820,1` (base): `ElicitationPropertySchema`
- `-5529,1 +5834,1` (base): `ElicitationPropertySchema`
- `-5547,1 +5852,1` (base): `ElicitationPropertySchema`
- `-5565,1 +5870,1` (base): `ElicitationPropertySchema`
- `-5579,1 +5884,1` (base): `ElicitationPropertySchema`
- `-5597,1 +5902,1` (base): `ElicitationPropertySchema`
- `-5615,1 +5920,1` (base): `ElicitationPropertySchema`
- `-5629,1 +5934,1` (base): `ElicitationPropertySchema`
- `-5635,1 +5940,1` (base): `ElicitationPropertySchema`
- `-5653,1 +5958,1` (base): `ElicitationPropertySchema`
- `-5667,1 +5972,1` (base): `ElicitationPropertySchema`
- `-5692,1 +5997,1` (base): `ElicitationPropertySchema`
- `-5711,1 +6016,1` (base): `ElicitationPropertySchema`
- `-5758,1 +6063,1` (base): `ElicitationSchema`
- `-5766,1 +6071,1` (base): `ElicitationSchema`
- `-5772,1 +6077,1` (base): `ElicitationSchema`
- `-5781,1 +6086,1` (base): `ElicitationSchema`
- `-5805,1 +6110,1` (base): `ElicitationSessionScope`
- `-5827,1 +6132,1` (base): `ElicitationUrlCapabilities`
- `-5834,1 +6139,1` (base): `ElicitationUrlCapabilities`
- `-5844,1 +6149,1` (base): `ElicitationUrlMode`
- `-5907,1 +6212,1` (base): `EmbeddedResource`
- `-5915,1 +6220,1` (base): `EmbeddedResource`
- `-5936,1 +6241,1` (base): `EmbeddedResourceResource`
- `-5950,1 +6255,1` (base): `EmbeddedResourceResource`
- `-5968,1 +6273,1` (base): `EmbeddedResourceResource`
- `-6006,1 +6311,1` (base): `EnumOption`
- `-6017,1 +6322,1` (base): `EnumOption`
- `-6023,1 +6328,1` (base): `EnumOption`
- `-6035,1 +6340,1` (base): `EnvVariable`
- `-6064,1 +6369,1` (base): `Error`
- `-6076,2 +6381,2` (base): `Error`
- `-6132,3 +6437,2` (base): `ErrorCode`
- `-6136,1 +6440,1` (base): `ErrorData`
- `-6138,1 +6442,1` (base): `ErrorData`
- `-6140,1 +6444,1` (base): `ErrorData`
- `-6142,2 +6446,3` (base): `ErrorData`
- `-6145,1 +6450,1` (base): `ErrorData`
- `-6147,2 +6452,21` (base): `ErrorData`
- `-6171,1 +6495,1` (base): `ErrorData`
- `-6184,0 +6509,38` (target): `ErrorData`
- `-6198,1 +6560,1` (base): `ErrorStopReason`
- `-6206,2 +6567,0` (base): `ExtNotification`
- `-6214,2 +6573,0` (base): `ExtRequest`
- `-6222,2 +6579,0` (base): `ExtResponse`
- `-6236,1 +6592,1` (base): `HttpHeader`
- `-6259,1 +6615,1` (base): `Icon`
- `-6274,1 +6630,1` (base): `Icon`
- `-6277,1 +6633,1` (base): `Icon`
- `-6283,3 +6639,5` (base): `Icon`
- `-6342,2 +6700,1` (base): `IdleStateUpdate`
- `-6345,1 +6702,1` (base): `IdleStateUpdate`
- `-6352,1 +6709,1` (base): `IdleStateUpdate`
- `-6365,1 +6722,1` (base): `IdleStateUpdate`
- `-6373,1 +6730,1` (base): `IdleStateUpdate`
- `-6385,2 +6742,3` (base): `IdleStateUpdate`
- `-6406,1 +6764,1` (base): `IdleStateUpdate`
- `-6418,1 +6776,1` (base): `IdleStateUpdate`
- `-6431,1 +6789,1` (base): `IdleStateUpdate`
- `-6443,5 +6801,6` (base): `IdleStateUpdate`
- `-6475,1 +6834,1` (base): `IdleStateUpdate`
- `-6526,1 +6885,1` (base): `ImageContent`
- `-6534,1 +6893,1` (base): `ImageContent`
- `-6559,1 +6918,1` (base): `Implementation`
- `-6568,1 +6927,1` (base): `Implementation`
- `-6576,2 +6935,2` (base): `Implementation`
- `-6580,4 +6939,2` (base): `Implementation`
- `-6585,1 +6942,2` (base): `Implementation`
- `-6610,1 +6968,1` (base): `InitialSessionConfigOption`
- `-6693,1 +7051,1` (base): `IntegerPropertySchema`
- `-6707,1 +7065,1` (base): `IntegerPropertySchema`
- `-6725,1 +7083,1` (base): `IntegerPropertySchema`
- `-6739,1 +7097,1` (base): `LlmProtocol`
- `-6783,1 +7141,1` (base): `McpAcpCapabilities`
- `-6790,1 +7148,1` (base): `McpAcpCapabilities`
- `-6800,1 +7158,1` (base): `McpCapabilities`
- `-6807,1 +7165,1` (base): `McpCapabilities`
- `-6821,2 +7179,2` (base): `McpCapabilities`
- `-6828,2 +7186,2` (base): `McpCapabilities`
- `-6835,2 +7193,2` (base): `McpCapabilities`
- `-6867,1 +7225,1` (base): `McpHttpCapabilities`
- `-6874,1 +7232,1` (base): `McpHttpCapabilities`
- `-6896,1 +7254,1` (base): `McpServer`
- `-6911,1 +7269,1` (base): `McpServer`
- `-6923,1 +7281,4` (base): `McpServer`
- `-6951,1 +7312,1` (base): `McpServer`
- `-6959,1 +7320,4` (base): `McpServer`
- `-6983,1 +7347,1` (base): `McpServer`
- `-6994,1 +7358,4` (base): `McpServer`
- `-7001,1 +7368,4` (base): `McpServer`
- `-7017,1 +7387,1` (base): `McpServer`
- `-7052,1 +7422,1` (base): `McpServerAcp`
- `-7060,1 +7430,4` (base): `McpServerAcp`
- `-7092,1 +7465,1` (base): `McpServerHttp`
- `-7104,1 +7477,4` (base): `McpServerHttp`
- `-7122,1 +7498,1` (base): `McpServerStdio`
- `-7133,1 +7509,4` (base): `McpServerStdio`
- `-7140,1 +7519,4` (base): `McpServerStdio`
- `-7147,1 +7529,1` (base): `McpStdioCapabilities`
- `-7154,1 +7536,1` (base): `McpStdioCapabilities`
- `-7172,1 +7554,1` (base): `MessageId`
- `-7190,1 +7572,1` (base): `MultiSelectItems`
- `-7232,1 +7614,1` (base): `MultiSelectItems`
- `-7255,1 +7637,1` (base): `MultiSelectPropertySchema`
- `-7269,1 +7651,1` (base): `MultiSelectPropertySchema`
- `-7294,1 +7676,1` (base): `MultiSelectPropertySchema`
- `-7304,1 +7686,1` (base): `Notice`
- `-7306,1 +7688,1` (base): `Notice`
- `-7315,1 +7697,1` (base): `Notice`
- `-7373,1 +7755,1` (base): `NumberPropertySchema`
- `-7387,1 +7769,1` (base): `NumberPropertySchema`
- `-7405,1 +7787,1` (base): `NumberPropertySchema`
- `-7420,1 +7802,1` (base): `PermissionOption`
- `-7428,1 +7810,1` (base): `PermissionOption`
- `-7431,1 +7813,1` (base): `PermissionOption`
- `-7447,1 +7829,3` (base): `PermissionOptionKind`
- `-7489,1 +7873,1` (base): `PlanEntry`
- `-7497,0 +7882,1` (target): `PlanEntry`
- `-7518,1 +7903,1` (base): `PlanEntryPriority`
- `-7522,1 +7907,1` (base): `PlanEntryPriority`
- `-7526,1 +7911,1` (base): `PlanEntryPriority`
- `-7587,1 +7972,1` (base): `PlanItems`
- `-7597,2 +7982,2` (base): `PlanItems`
- `-7607,5 +7992,1` (base): `PlanMarkdown`
- `-7618,1 +7999,1` (base): `PlanMarkdown`
- `-7626,1 +8007,1` (base): `PlanMarkdown`
- `-7631,2 +8012,3` (base): `PlanMarkdown`
- `-7641,4 +8022,0` (base): `PlanRemoved`
- `-7652,1 +8030,1` (base): `PlanRemoved`
- `-7660,1 +8038,1` (base): `PlanRemoved`
- `-7672,1 +8050,1` (base): `PlanUpdate`
- `-7680,1 +8058,1` (base): `PlanUpdate`
- `-7695,1 +8073,1` (base): `PlanUpdateContent`
- `-7705,2 +8083,2` (base): `PlanUpdateContent`
- `-7720,5 +8098,1` (base): `PlanUpdateContent`
- `-7729,1 +8103,1` (base): `PlanUpdateContent`
- `-7737,1 +8111,1` (base): `PlanUpdateContent`
- `-7742,2 +8116,3` (base): `PlanUpdateContent`
- `-7763,1 +8138,1` (base): `PlanUpdateContent`
- `-7789,1 +8164,1` (base): `PromptAudioCapabilities`
- `-7796,1 +8171,1` (base): `PromptAudioCapabilities`
- `-7806,1 +8181,1` (base): `PromptCapabilities`
- `-7808,1 +8183,1` (base): `PromptCapabilities`
- `-7811,1 +8186,1` (base): `PromptCapabilities`
- `-7815,1 +8190,1` (base): `PromptCapabilities`
- `-7824,1 +8199,1` (base): `PromptCapabilities`
- `-7834,2 +8209,2` (base): `PromptCapabilities`
- `-7844,2 +8219,2` (base): `PromptCapabilities`
- `-7851,2 +8226,2` (base): `PromptCapabilities`
- `-7862,3 +8237,3` (base): `PromptCapabilities`
- `-7872,1 +8247,1` (base): `PromptEmbeddedContextCapabilities`
- `-7879,1 +8254,1` (base): `PromptEmbeddedContextCapabilities`
- `-7891,1 +8266,1` (base): `PromptImageCapabilities`
- `-7898,1 +8273,1` (base): `PromptImageCapabilities`
- `-7914,2 +8289,2` (base): `PromptSkillCapabilities`
- `-7922,1 +8297,1` (base): `PromptSkillCapabilities`
- `-7932,2 +8307,2` (base): `PromptSkillCapabilities`
- `-7946,1 +8321,1` (base): `PromptSkillInlineCapabilities`
- `-7954,1 +8329,1` (base): `PromptSkillInlineCapabilities`
- `-7975,1 +8350,1` (base): `PromptSuggestion`
- `-8005,1 +8380,1` (base): `PromptSuggestionsAudioCapabilities`
- `-8012,1 +8387,1` (base): `PromptSuggestionsAudioCapabilities`
- `-8028,3 +8403,3` (base): `PromptSuggestionsCapabilities`
- `-8038,1 +8413,1` (base): `PromptSuggestionsCapabilities`
- `-8048,2 +8423,2` (base): `PromptSuggestionsCapabilities`
- `-8055,2 +8430,2` (base): `PromptSuggestionsCapabilities`
- `-8063,2 +8438,2` (base): `PromptSuggestionsCapabilities`
- `-8076,1 +8451,1` (base): `PromptSuggestionsEmbeddedContextCapabilities`
- `-8084,1 +8459,1` (base): `PromptSuggestionsEmbeddedContextCapabilities`
- `-8100,1 +8475,1` (base): `PromptSuggestionsImageCapabilities`
- `-8107,1 +8482,1` (base): `PromptSuggestionsImageCapabilities`
- `-8139,1 +8514,1` (base): `PromptSuggestionsUpdate`
- `-8150,2 +8525,1` (base): `PromptSuggestionsUpdate`
- `-8182,1 +8556,1` (base): `ProviderCurrentConfig`
- `-8222,1 +8596,1` (base): `ProviderInfo`
- `-8238,1 +8612,1` (base): `ProviderInfo`
- `-8250,1 +8624,229` (base): `ProvidersCapabilities`
- `-8252,1 +8854,2` (base): `ProvidersCapabilities`
- `-8259,1 +8862,1` (base): `ProvidersCapabilities`
- `-8264,0 +8868,84` (target): `QuotaPool` | `QuotaPoolId` | `QuotaPoolState`
- `-8271,1 +8958,1` (base): `ReplayComplete`
- `-8273,3 +8960,6` (base): `ReplayComplete`
- `-8277,3 +8967,3` (base): `ReplayComplete`
- `-8288,1 +8978,1` (base): `ReplayComplete`
- `-8298,1 +8988,1` (base): `ReplayFrom`
- `-8310,1 +9000,1` (base): `ReplayFrom`
- `-8359,1 +9049,1` (base): `ReplayFromStart`
- `-8393,1 +9083,1` (base): `RequestPermissionOutcome`
- `-8396,2 +9086,2` (base): `RequestPermissionOutcome`
- `-8406,1 +9096,1` (base): `RequestPermissionOutcome`
- `-8421,1 +9111,1` (base): `RequestPermissionOutcome`
- `-8423,2 +9113,4` (base): `RequestPermissionOutcome`
- `-8429,1 +9121,1` (base): `RequestPermissionOutcome`
- `-8437,1 +9129,1` (base): `RequestPermissionOutcome`
- `-8454,1 +9146,1` (base): `RequestPermissionOutcome`
- `-8484,1 +9176,1` (base): `RequestPermissionSubject`
- `-8512,1 +9204,1` (base): `RequestPermissionSubject`
- `-8545,1 +9237,1` (base): `RequestPermissionSubject`
- `-8571,1 +9263,1` (base): `RequiresActionStateUpdate`
- `-8580,1 +9272,1` (base): `RequiresActionStateUpdate`
- `-8593,1 +9285,1` (base): `RequiresActionStateUpdate`
- `-8608,1 +9300,1` (base): `ResourceLink`
- `-8616,1 +9308,1` (base): `ResourceLink`
- `-8622,1 +9314,2` (base): `ResourceLink`
- `-8628,1 +9321,1` (base): `ResourceLink`
- `-8640,1 +9333,1` (base): `ResourceLink`
- `-8651,1 +9344,1` (base): `ResourceLink`
- `-8695,1 +9388,1` (base): `RunningStateUpdate`
- `-8708,1 +9401,1` (base): `RunningStateUpdate`
- `-8716,1 +9409,1` (base): `SelectedPermissionOutcome`
- `-8723,1 +9416,1` (base): `SelectedPermissionOutcome`
- `-8731,1 +9424,1` (base): `SelectedPermissionOutcome`
- `-8738,2 +9431,2` (base): `SessionAdditionalDirectoriesCapabilities`
- `-8748,1 +9441,1` (base): `SessionAdditionalDirectoriesCapabilities`
- `-8764,1 +9457,1` (base): `SessionArchiveCapabilities`
- `-8772,1 +9465,1` (base): `SessionArchiveCapabilities`
- `-8818,1 +9511,1` (base): `SessionCancelCapabilities`
- `-8825,1 +9518,1` (base): `SessionCancelCapabilities`
- `-8835,1 +9528,1` (base): `SessionCapabilities`
- `-8837,1 +9530,1` (base): `SessionCapabilities`
- `-8841,1 +9534,1` (base): `SessionCapabilities`
- `-8852,1 +9545,1` (base): `SessionCapabilities`
- `-8860,1 +9553,1` (base): `SessionCapabilities`
- `-8862,2 +9555,2` (base): `SessionCapabilities`
- `-8866,1 +9559,1` (base): `SessionCapabilities`
- `-8875,1 +9568,1` (base): `SessionCapabilities`
- `-8877,2 +9570,2` (base): `SessionCapabilities`
- `-8883,1 +9576,1` (base): `SessionCapabilities`
- `-8885,2 +9578,2` (base): `SessionCapabilities`
- `-8894,1 +9587,1` (base): `SessionCapabilities`
- `-8896,2 +9589,2` (base): `SessionCapabilities`
- `-8901,1 +9594,1` (base): `SessionCapabilities`
- `-8903,1 +9596,1` (base): `SessionCapabilities`
- `-8912,1 +9605,1` (base): `SessionCapabilities`
- `-8914,2 +9607,2` (base): `SessionCapabilities`
- `-8920,1 +9613,1` (base): `SessionCapabilities`
- `-8922,1 +9615,1` (base): `SessionCapabilities`
- `-8932,1 +9625,1` (base): `SessionCapabilities`
- `-8934,2 +9627,2` (base): `SessionCapabilities`
- `-8939,1 +9632,1` (base): `SessionCapabilities`
- `-8941,2 +9634,2` (base): `SessionCapabilities`
- `-8946,1 +9639,1` (base): `SessionCapabilities`
- `-8948,1 +9641,2` (base): `SessionCapabilities`
- `-8950,7 +9644,2` (base): `SessionCapabilities`
- `-8993,1 +9682,1` (base): `SessionConfigOption`
- `-9007,1 +9696,1` (base): `SessionConfigOption`
- `-9010,0 +9700,1` (target): `SessionConfigOption`
- `-9016,1 +9706,1` (base): `SessionConfigOption`
- `-9070,1 +9760,1` (base): `SessionConfigOption`
- `-9115,6 +9805,1` (base): `SessionConfigOptionCategory`
- `-9169,1 +9854,1` (base): `SessionConfigSelectGroup`
- `-9177,1 +9862,1` (base): `SessionConfigSelectGroup`
- `-9180,1 +9865,1` (base): `SessionConfigSelectGroup`
- `-9195,1 +9880,1` (base): `SessionConfigSelectOption`
- `-9203,0 +9889,1` (target): `SessionConfigSelectOption`
- `-9209,1 +9895,1` (base): `SessionConfigSelectOption`
- `-9239,1 +9925,1` (base): `SessionDeleteCapabilities`
- `-9246,1 +9932,1` (base): `SessionDeleteCapabilities`
- `-9262,1 +9948,1` (base): `SessionForkCapabilities`
- `-9269,1 +9955,1` (base): `SessionForkCapabilities`
- `-9279,1 +9965,1` (base): `SessionId`
- `-9282,1 +9968,1` (base): `SessionId`
- `-9297,1 +9983,1` (base): `SessionInfo`
- `-9305,1 +9991,1` (base): `SessionInfo`
- `-9330,1 +10016,1` (base): `SessionInfo`
- `-9360,1 +10046,1` (base): `SessionInfoUpdate`
- `-9371,1 +10057,1` (base): `SessionInfoUpdate`
- `-9395,1 +10081,1` (base): `SessionMessage`
- `-9453,1 +10139,1` (base): `SessionMessageChunk`
- `-9480,1 +10166,1` (base): `SessionNotFoundErrorData`
- `-9499,1 +10185,1` (base): `SessionOptionsCapabilities`
- `-9507,1 +10193,1` (base): `SessionOptionsCapabilities`
- `-9520,1 +10206,1` (base): `SessionReference`
- `-9530,1 +10216,1` (base): `SessionReference`
- `-9540,0 +10227,72` (target): `SessionRewindCapabilities` | `SessionRewound`
- `-9586,1 +10344,1` (base): `SessionStatusCapabilities`
- `-9593,1 +10351,1` (base): `SessionStatusCapabilities`
- `-9603,1 +10361,1` (base): `SessionSystemPromptCapabilities`
- `-9605,1 +10363,1` (base): `SessionSystemPromptCapabilities`
- `-9613,1 +10371,1` (base): `SessionSystemPromptCapabilities`
- `-9621,1 +10379,1` (base): `SessionSystemPromptCapabilities`
- `-9623,1 +10381,1` (base): `SessionSystemPromptCapabilities`
- `-9629,1 +10387,1` (base): `SessionSystemPromptModeCapabilities`
- `-9631,1 +10389,1` (base): `SessionSystemPromptModeCapabilities`
- `-9639,1 +10397,1` (base): `SessionSystemPromptModeCapabilities`
- `-9647,1 +10405,1` (base): `SessionSystemPromptModeCapabilities`
- `-9649,3 +10407,3` (base): `SessionSystemPromptModeCapabilities`
- `-9659,2 +10417,2` (base): `SessionSystemPromptOverrideCapabilities`
- `-9667,1 +10425,1` (base): `SessionSystemPromptOverrideCapabilities`
- `-9677,1 +10435,1` (base): `SessionTitleCapabilities`
- `-9679,3 +10437,1` (base): `SessionTitleCapabilities`
- `-9683,2 +10439,1` (base): `SessionTitleCapabilities`
- `-9691,1 +10446,1` (base): `SessionTitleCapabilities`
- `-9715,1 +10470,1` (base): `SessionUpdate`
- `-9744,1 +10499,1` (base): `SessionUpdate`
- `-9750,1 +10505,1` (base): `SessionUpdate`
- `-9774,1 +10529,1` (base): `SessionUpdate`
- `-9779,1 +10534,1` (base): `SessionUpdate`
- `-9805,1 +10560,1` (base): `SessionUpdate`
- `-9807,1 +10562,1` (base): `SessionUpdate`
- `-9814,1 +10569,1` (base): `SessionUpdate`
- `-9838,1 +10593,1` (base): `SessionUpdate`
- `-9843,1 +10598,1` (base): `SessionUpdate`
- `-9869,1 +10624,1` (base): `SessionUpdate`
- `-9871,1 +10626,1` (base): `SessionUpdate`
- `-9878,1 +10633,1` (base): `SessionUpdate`
- `-9920,1 +10675,1` (base): `SessionUpdate`
- `-9933,1 +10688,1` (base): `SessionUpdate`
- `-9951,1 +10706,1` (base): `SessionUpdate`
- `-9964,1 +10719,1` (base): `SessionUpdate`
- `-9975,1 +10730,1` (base): `SessionUpdate`
- `-9987,2 +10742,3` (base): `SessionUpdate`
- `-10010,1 +10766,1` (base): `SessionUpdate`
- `-10022,1 +10778,1` (base): `SessionUpdate`
- `-10035,1 +10791,1` (base): `SessionUpdate`
- `-10047,5 +10803,6` (base): `SessionUpdate`
- `-10079,1 +10836,1` (base): `SessionUpdate`
- `-10129,1 +10886,1` (base): `SessionUpdate`
- `-10142,1 +10899,1` (base): `SessionUpdate`
- `-10161,1 +10918,1` (base): `SessionUpdate`
- `-10174,1 +10931,1` (base): `SessionUpdate`
- `-10221,1 +10978,1` (base): `SessionUpdate`
- `-10248,1 +11005,1` (base): `SessionUpdate`
- `-10270,1 +11027,1` (base): `SessionUpdate`
- `-10278,1 +11035,1` (base): `SessionUpdate`
- `-10285,1 +11042,1` (base): `SessionUpdate`
- `-10289,1 +11046,1` (base): `SessionUpdate`
- `-10292,1 +11049,1` (base): `SessionUpdate`
- `-10302,1 +11059,2` (base): `SessionUpdate`
- `-10306,1 +11064,1` (base): `SessionUpdate`
- `-10320,1 +11078,1` (base): `SessionUpdate`
- `-10325,1 +11083,1` (base): `SessionUpdate`
- `-10372,1 +11130,1` (base): `SessionUpdate`
- `-10377,1 +11135,1` (base): `SessionUpdate`
- `-10408,1 +11166,1` (base): `SessionUpdate`
- `-10416,1 +11174,1` (base): `SessionUpdate`
- `-10426,4 +11183,0` (base): `SessionUpdate`
- `-10435,1 +11189,1` (base): `SessionUpdate`
- `-10443,1 +11197,1` (base): `SessionUpdate`
- `-10458,1 +11212,1` (base): `SessionUpdate`
- `-10466,1 +11220,1` (base): `SessionUpdate`
- `-10481,1 +11235,1` (base): `SessionUpdate`
- `-10504,1 +11258,1` (base): `SessionUpdate`
- `-10518,1 +11272,1` (base): `SessionUpdate`
- `-10536,3 +11290,6` (base): `SessionUpdate`
- `-10540,1 +11297,1` (base): `SessionUpdate`
- `-10552,1 +11309,1` (base): `SessionUpdate`
- `-10554,0 +11312,2` (target): `SessionUpdate`
- `-10558,1 +11317,1` (base): `SessionUpdate`
- `-10560,0 +11320,2` (target): `SessionUpdate`
- `-10572,1 +11333,1` (base): `SessionUpdate`
- `-10577,1 +11338,1` (base): `SessionUpdate`
- `-10612,1 +11373,1` (base): `SessionUpdate`
- `-10626,1 +11387,1` (base): `SessionUpdate`
- `-10631,1 +11392,1` (base): `SessionUpdate`
- `-10632,0 +11394,4` (target): `SessionUpdate`
- `-10647,1 +11412,1` (base): `SessionUpdate`
- `-10677,1 +11442,1` (base): `SessionUpdate`
- `-10704,1 +11469,1` (base): `SessionUpdate`
- `-10718,2 +11483,1` (base): `SessionUpdate`
- `-10739,1 +11503,1` (base): `SessionUpdate`
- `-10773,0 +11538,36` (target): `SessionUpdate`
- `-10781,1 +11581,1` (base): `SessionUpdate`
- `-10792,1 +11592,1` (base): `SessionUpdate`
- `-10816,0 +11617,1` (target): `SessionUpdate`
- `-10837,1 +11638,1` (base): `SessionUpdate`
- `-10854,1 +11655,1` (base): `SessionUpdate`
- `-10912,1 +11713,1` (base): `SessionUpdate`
- `-10940,1 +11741,1` (base): `SessionUpdate`
- `-10981,1 +11782,1` (base): `Skill`
- `-10989,0 +11791,1` (target): `Skill`
- `-10992,1 +11794,1` (base): `Skill`
- `-11034,1 +11836,1` (base): `SkillReference`
- `-11053,1 +11855,1` (base): `StateUpdate`
- `-11055,1 +11857,1` (base): `StateUpdate`
- `-11057,1 +11859,1` (base): `StateUpdate`
- `-11059,1 +11861,1` (base): `StateUpdate`
- `-11072,1 +11874,1` (base): `StateUpdate`
- `-11084,1 +11886,1` (base): `StateUpdate`
- `-11086,1 +11888,1` (base): `StateUpdate`
- `-11100,1 +11902,1` (base): `StateUpdate`
- `-11113,1 +11915,1` (base): `StateUpdate`
- `-11131,1 +11933,1` (base): `StateUpdate`
- `-11144,1 +11946,1` (base): `StateUpdate`
- `-11155,1 +11957,1` (base): `StateUpdate`
- `-11167,2 +11969,3` (base): `StateUpdate`
- `-11190,1 +11993,1` (base): `StateUpdate`
- `-11202,1 +12005,1` (base): `StateUpdate`
- `-11215,1 +12018,1` (base): `StateUpdate`
- `-11227,5 +12030,6` (base): `StateUpdate`
- `-11259,1 +12063,1` (base): `StateUpdate`
- `-11309,1 +12113,1` (base): `StateUpdate`
- `-11322,1 +12126,1` (base): `StateUpdate`
- `-11341,1 +12145,1` (base): `StateUpdate`
- `-11354,1 +12158,1` (base): `StateUpdate`
- `-11419,1 +12223,1` (base): `StringFormat`
- `-11432,1 +12236,1` (base): `StringMultiSelectItems`
- `-11455,1 +12259,1` (base): `StringPropertySchema`
- `-11469,1 +12273,1` (base): `StringPropertySchema`
- `-11507,8 +12310,0` (base): `StringPropertySchema`
- `-11517,1 +12313,1` (base): `StringPropertySchema`
- `-11537,1 +12333,1` (base): `SubagentSessionCapabilities`
- `-11545,1 +12341,1` (base): `SubagentSessionCapabilities`
- `-11547,1 +12343,1` (base): `SubagentSessionCapabilities`
- `-11560,1 +12356,1` (base): `SubagentUpdate`
- `-11562,1 +12358,1` (base): `SubagentUpdate`
- `-11579,2 +12375,2` (base): `SubagentUpdate`
- `-11592,1 +12388,1` (base): `SubagentUpdate`
- `-11603,1 +12399,1` (base): `SubagentUpdate`
- `-11627,0 +12424,1` (target): `SubagentUpdate`
- `-11645,1 +12442,1` (base): `SubagentUpdate`
- `-11666,1 +12463,1` (base): `SystemPrompt`
- `-11695,1 +12492,1` (base): `SystemPromptMode`
- `-11736,1 +12533,1` (base): `Terminal`
- `-11746,1 +12543,1` (base): `Terminal`
- `-11761,1 +12558,1` (base): `TerminalAuthCapabilities`
- `-11770,1 +12567,1` (base): `TerminalAuthCapabilities`
- `-11782,1 +12579,1` (base): `TerminalCancelCapabilities`
- `-11789,1 +12586,1` (base): `TerminalCancelCapabilities`
- `-11801,3 +12597,0` (base): `TerminalCapabilities`
- `-11811,1 +12605,1` (base): `TerminalCapabilities`
- `-11821,1 +12615,1` (base): `TerminalCapabilities`
- `-11828,1 +12622,1` (base): `TerminalExitStatus`
- `-11838,1 +12632,1` (base): `TerminalExitStatus`
- `-11852,1 +12646,1` (base): `TerminalExitStatus`
- `-11860,1 +12654,1` (base): `TerminalId`
- `-11873,1 +12667,1` (base): `TerminalOutput`
- `-11889,1 +12683,1` (base): `TerminalOutputChunk`
- `-11896,1 +12690,1` (base): `TerminalOutputChunk`
- `-11916,1 +12710,1` (base): `TerminalSize`
- `-11923,1 +12717,1` (base): `TerminalSize`
- `-11931,1 +12725,1` (base): `TerminalSize`
- `-11940,1 +12734,1` (base): `TerminalSize`
- `-11951,1 +12745,1` (base): `TerminalUpdate`
- `-11964,1 +12758,1` (base): `TerminalUpdate`
- `-12013,1 +12807,1` (base): `TextCommandInput`
- `-12021,1 +12815,2` (base): `TextCommandInput`
- `-12033,1 +12828,1` (base): `TextContent`
- `-12041,1 +12836,1` (base): `TextContent`
- `-12047,1 +12842,1` (base): `TextContent`
- `-12059,1 +12854,1` (base): `TextResourceContents`
- `-12073,1 +12868,1` (base): `TextResourceContents`
- `-12084,1 +12879,1` (base): `TitledMultiSelectItems`
- `-12091,1 +12886,1` (base): `TitledMultiSelectItems`
- `-12106,1 +12901,1` (base): `ToolCallCancelCapabilities`
- `-12113,1 +12908,1` (base): `ToolCallCancelCapabilities`
- `-12125,3 +12919,0` (base): `ToolCallCapabilities`
- `-12135,1 +12927,1` (base): `ToolCallCapabilities`
- `-12145,1 +12937,1` (base): `ToolCallCapabilities`
- `-12167,1 +12959,1` (base): `ToolCallContent`
- `-12190,1 +12982,1` (base): `ToolCallContent`
- `-12198,1 +12990,1` (base): `ToolCallContent`
- `-12218,1 +13010,1` (base): `ToolCallContent`
- `-12223,1 +13015,1` (base): `ToolCallContent`
- `-12246,1 +13038,1` (base): `ToolCallContent`
- `-12270,1 +13062,1` (base): `ToolCallContent`
- `-12302,1 +13094,1` (base): `ToolCallContentChunk`
- `-12327,2 +13119,2` (base): `ToolCallLocation`
- `-12337,1 +13129,1` (base): `ToolCallLocation`
- `-12364,1 +13156,1` (base): `ToolCallPermissionSubject`
- `-12431,1 +13223,1` (base): `ToolCallUpdate`
- `-12439,1 +13231,1` (base): `ToolCallUpdate`
- `-12449,1 +13241,1` (base): `ToolCallUpdate`
- `-12471,1 +13263,1` (base): `ToolCallUpdate`
- `-12479,1 +13271,1` (base): `ToolCallUpdate`
- `-12486,1 +13278,1` (base): `ToolCallUpdate`
- `-12490,1 +13282,1` (base): `ToolCallUpdate`
- `-12493,1 +13285,1` (base): `ToolCallUpdate`
- `-12500,1 +13292,2` (base): `ToolCallUpdate`
- `-12504,1 +13297,1` (base): `ToolCallUpdate`
- `-12518,1 +13311,1` (base): `ToolKind`
- `-12580,4 +13373,4` (base): `UnknownStateUpdate`
- `-12588,2 +13381,2` (base): `UnknownStateUpdate`
- `-12596,1 +13389,1` (base): `UnknownStateUpdate`
- `-12609,1 +13402,1` (base): `UnknownStateUpdate`
- `-12626,1 +13419,1` (base): `UnsupportedProtocolVersionErrorData`
- `-12653,1 +13446,1` (base): `Usage`
- `-12706,0 +13500,4` (target): `UsageUpdate`
- `-12712,3 +13509,6` (base): `UsageUpdate`
- `-12716,1 +13516,1` (base): `UsageUpdate`
- `-12725,1 +13525,1` (base): `UsageUpdate`
- `-12727,0 +13528,2` (target): `UsageUpdate`
- `-12731,1 +13533,1` (base): `UsageUpdate`
- `-12733,0 +13536,2` (target): `UsageUpdate`
- `-12759,1 +13563,1` (base): `UserMessage`

### `docs/protocol/v2/draft/security.mdx` (modified)

- `-8,1 +8,1` (base): `Trust Model`
- `-12,1 +12,1` (base): `Trust Model`
- `-36,1 +36,1` (base): `URIs and remote resources`
- `-39,0 +40,1` (target): `URIs and remote resources`
- `-59,1 +60,1` (base): `Intermediaries`
- `-80,1 +80,0` (base): `Unstable features`

### `docs/protocol/v2/draft/session-config-options.mdx` (modified)

- `-3,1 +3,1` (base): `(intro)`
- `-10,1 +10,1` (base): `Initial state`
- `-96,1 +96,2` (base): `Initial state > SessionConfigOption`
- `-100,1 +101,1` (base): `Initial state > SessionConfigOption`
- `-104,1 +105,2` (base): `Initial state > SessionConfigOption`
- `-131,2 +133,1` (base): `Initial state > SessionConfigOption`
- `-142,1 +143,1` (base): `Initial state > SessionConfigSelectOption`
- `-146,1 +147,1` (base): `Initial state > SessionConfigSelectOption`
- `-151,2 +152,2` (base): `Initial state > Grouped select options`
- `-154,1 +155,1` (base): `Initial state > Grouped select options`
- `-199,7 +200,7` (base): `Option categories`
- `-213,1 +214,1` (base): `Option categories > Speed options (unstable)`
- `-237,1 +238,1` (base): `Default values and graceful degradation`
- `-249,1 +250,3` (base): `Setting a config option`
- `-311,1 +314,1` (base): `Setting a config option > From the Client`
- `-375,1 +378,1` (base): `Setting a config option > From the Client`
- `-482,1 +485,1` (base): `Options before a session exists (unstable)`
- `-505,2 +508,3` (base): `Options before a session exists (unstable) > Querying options`
- `-555,1 +559,3` (base): `Options before a session exists (unstable) > Initial values`
- `-572,1 +578,1` (base): `Options before a session exists (unstable) > Initial values`

### `docs/protocol/v2/draft/session-delete.mdx` (modified)

- `-93,3 +93,4` (base): `Semantics`

### `docs/protocol/v2/draft/session-fork.mdx` (added)

- `-0,0 +1,137` (target): `(intro)` | `Checking support` | `Forking a session` | `The new session` | `The fork point` | `The fork point > Forking at a cursor` | `The fork point > Forking without a cursor` | `Errors`

### `docs/protocol/v2/draft/session-list.mdx` (modified)

- `-35,1 +35,1` (base): `(intro)`
- `-42,1 +42,3` (base): `(intro)`
- `-96,1 +98,1` (base): `Listing sessions`
- `-112,1 +114,1` (base): `Listing sessions`
- `-130,1 +132,1` (base): `Listing sessions`
- `-152,1 +154,1` (base): `Pagination`
- `-188,1 +190,1` (base): `Updating session metadata`
- `-247,3 +249,3` (base): `Archived sessions (unstable)`

### `docs/protocol/v2/draft/session-setup.mdx` (modified)

- `-10,1 +10,1` (base): `(intro)`
- `-48,1 +48,1` (base): `Session lifecycle`
- `-57,1 +57,1` (base): `Session lifecycle`
- `-103,1 +103,1` (base): `Initial session state`
- `-105,1 +105,1` (base): `Initial session state`
- `-138,1 +138,1` (base): `Initial session state`
- `-196,3 +195,0` (base): `Resuming sessions`
- `-213,0 +211,3` (target): `Resuming sessions`
- `-235,2 +235,3` (base): `Resuming sessions > Replay contents`
- `-239,2 +239,0` (base): `Resuming sessions > Replay contents`
- `-268,1 +267,1` (base): `Resuming sessions > Replay contents`
- `-297,1 +296,1` (base): `Resuming sessions > Replay contents`
- `-299,3 +298,3` (base): `Resuming sessions > Replay contents`
- `-341,1 +340,1` (base): `Resuming sessions > Replay contents`
- `-380,1 +379,1` (base): `Resuming sessions > Replay complete`
- `-384,1 +383,3` (base): `Resuming sessions > Replay complete`
- `-396,7 +397,7` (base): `Resuming sessions > Replay complete`
- `-415,1 +416,1` (base): `Resuming sessions > Replay complete > Child sessions`
- `-420,1 +421,1` (base): `Resuming sessions > Replay complete > Child sessions`
- `-480,1 +481,1` (base): `Closing active sessions`
- `-496,0 +498,2` (target): `Closing active sessions`
- `-524,1 +527,1` (base): `Additional workspace roots`
- `-565,2 +568,2` (base): `System prompt`
- `-634,1 +637,1` (base): `MCP servers`
- `-657,1 +660,2` (base): `MCP servers > Transport types > Stdio transport`
- `-660,1 +664,1` (base): `MCP servers > Transport types > Stdio transport`
- `-774,1 +778,1` (base): `MCP servers > Checking transport support`

### `docs/protocol/v2/draft/session-titles.mdx` (added)

- `-0,0 +1,123` (target): `(intro)` | `Checking support` | `Setting a title` | `Normalization` | `Errors` | `Generated titles` | `Reporting the new title`

### `docs/protocol/v2/draft/slash-commands.mdx` (modified)

- `-6,1 +6,1` (base): `(intro)`
- `-39,2 +39,1` (base): `Advertising commands > Initial commands`
- `-43,1 +42,1` (base): `Advertising commands > Initial commands`
- `-101,2 +100,3` (base): `Advertising commands > AvailableCommand`
- `-106,1 +106,1` (base): `Advertising commands > AvailableCommand`
- `-113,1 +113,1` (base): `Advertising commands > AvailableCommand`
- `-120,1 +120,2` (base): `Advertising commands > AvailableCommandInput`
- `-123,1 +124,1` (base): `Advertising commands > AvailableCommandInput`
- `-150,1 +151,1` (base): `Running commands`
- `-187,5 +188,5` (base): `Skills (unstable)`
- `-195,3 +196,4` (base): `Skills (unstable)`
- `-208,1 +210,1` (base): `Skills (unstable)`
- `-254,1 +256,1` (base): `Skills (unstable) > Invoking a skill`

### `docs/protocol/v2/draft/subagents.mdx` (modified)

- `-73,1 +73,1` (base): `Announcing a child session`
- `-76,0 +77,1` (target): `Announcing a child session`
- `-78,1 +79,1` (base): `Announcing a child session`
- `-87,2 +88,2` (base): `Announcing a child session`
- `-92,2 +93,3` (base): `Announcing a child session`
- `-97,1 +99,1` (base): `Announcing a child session`
- `-140,0 +143,2` (target): `Announcing a child session > What the Agent exposes`
- `-210,1 +214,1` (base): `Child session updates`
- `-360,1 +364,1` (base): `Work state > Unknown state`
- `-400,1 +404,1` (base): `Cancellation`
- `-405,1 +409,1` (base): `Cancellation`
- `-407,1 +411,1` (base): `Cancellation`
- `-419,2 +423,2` (base): `Cancellation > Pending requests`
- `-434,1 +438,1` (base): `Forking the parent (unstable)`
- `-463,3 +467,3` (base): `Resuming > What the Client keeps`

### `docs/protocol/v2/draft/tool-calls.mdx` (modified)

- `-12,1 +12,1` (base): `(intro)`
- `-42,1 +42,2` (base): `Reporting`
- `-108,1 +109,1` (base): `Reporting`
- `-204,2 +205,3` (base): `Streaming content`
- `-221,1 +223,1` (base): `Requesting permission`
- `-249,2 +251,3` (base): `Requesting permission`
- `-254,3 +257,4` (base): `Requesting permission`
- `-309,1 +313,1` (base): `Requesting permission`
- `-318,1 +322,1` (base): `Requesting permission`
- `-341,0 +346,2` (target): `Requesting permission`
- `-343,7 +349,6` (base): `Requesting permission`
- `-361,1 +366,1` (base): `Requesting permission > Permission options`
- `-365,1 +370,1` (base): `Requesting permission > Permission options`
- `-372,1 +377,1` (base): `Requesting permission > Permission options`
- `-375,0 +381,1` (target): `Requesting permission > Permission options`
- `-385,1 +391,1` (base): `Requesting permission > Security`
- `-421,1 +427,1` (base): `Status`
- `-423,1 +429,1` (base): `Status`
- `-427,1 +433,1` (base): `Status > Cancelling tool calls`
- `-458,1 +464,1` (base): `Status > Cancelling tool calls`
- `-533,1 +539,1` (base): `Content > Display-only terminals`
- `-546,2 +552,2` (base): `Content > Display-only terminals`
- `-576,4 +582,2` (base): `Content > Display-only terminals`
- `-600,1 +604,13` (base): `Content > Display-only terminals > Cancelling terminals`
- `-606,1 +622,1` (base): `Content > Display-only terminals > Cancelling terminals`
- `-615,1 +631,1` (base): `Content > Diffs`
- `-672,4 +688,2` (base): `Content > Diffs`
- `-708,0 +723,21` (target): `Content > Diffs`
- `-741,1 +776,1` (base): `Content > Sessions`
- `-749,3 +784,3` (base): `Content > Sessions`
- `-760,1 +795,1` (base): `Following the Agent`

### `docs/protocol/v2/draft/transports.mdx` (modified)

- `-3,1 +3,1` (base): `(intro)`
- `-8,1 +8,1` (base): `(intro)`
- `-10,1 +10,1` (base): `(intro)`
- `-12,1 +12,1` (base): `(intro)`
- `-18,2 +18,2` (base): `stdio`
- `-22,3 +22,3` (base): `stdio`
- `-45,1 +45,1` (base): `stdio > Shutdown`
- `-67,1 +67,1` (base): `No batches`
- `-71,1 +71,1` (base): `Custom transports`


## 3. Core hits

- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `(intro)`): `-6,1 +6,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Session updates > (intro)`): `-33,1 +33,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Session updates > Entity IDs`): `-72,1 +72,5`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Foreground and background work`): `-196,1 +200,1`, `-214,4 +218,4`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Prompt lifecycle > (intro)`): `-262,5 +266,10`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `1. User message`): `-331,1 +340,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `2. Prompt accepted`): `-376,0 +386,8`, `-384,1 +401,3`, `-390,1 +409,1`, `-392,1 +411,1`, `-400,1 +419,1`, `-404,1 +423,1`, `-419,1 +438,1`, `-455,1 +474,1`, `-463,1 +482,1`, `-467,1 +486,3`, `-469,1 +490,1`, `-471,1 +492,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `3. Agent reports output > (intro)`): `-479,1 +500,1`, `-496,1 +517,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `3. Agent reports output > Message IDs`): `-569,1 +590,1`, `-583,1 +604,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `4. Report completion > (intro)`): `-1059,1 +1068,1`, `-1078,1 +1087,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `5. Tool invocation and status reporting`): `-1137,2 +1145,1`, `-1169,1 +1176,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Stop reasons`): `-1209,1 +1216,1`, `-1236,1 +1243,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Failures`): `-1269,1 +1276,1`, `-1271,1 +1278,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Session states`): `-1308,4 +1315,5`, `-1326,0 +1335,1`, `-1354,1 +1363,1`, `-1374,0 +1384,14`, `-1389,1 +1412,1`, `-1420,1 +1443,1`, `-1426,1 +1449,3`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx` (section `Cancellation`): `-1446,1 +1471,1`, `-1460,5 +1485,1`, `-1466,2 +1487,3`, `-1478,3 +1500,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_cancel.py`, `src/tck/v2/conformance/test_patches.py`, `src/tck/v2/conformance/test_permission.py`, `src/tck/v2/conformance/test_idempotency.py`
- `docs/protocol/v2/draft/extensibility.mdx` (whole doc): `-16,1 +16,1`, `-26,1 +26,1`, `-31,14 +31,14`, `-77,1 +77,1`, `-100,1 +100,1`, `-111,1 +111,1`, `-162,1 +162,1`; code: `src/tck/v2/conformance/test_extensibility.py`, `src/tck/v2/conformance/test_enums.py`, `src/tck/v2/open_enums.py`, `src/tck/v2/validation.py`
- `docs/protocol/v2/draft/initialization.mdx` (whole doc): `-90,1 +90,1`, `-98,1 +98,1`, `-106,1 +106,1`, `-108,1 +108,1`, `-133,1 +133,1`, `-137,1 +137,1`, `-141,1 +141,1`, `-149,1 +149,1`, `-177,1 +177,1`, `-213,1 +213,1`, `-260,1 +260,2`, `-270,0 +272,11`, `-289,4 +301,4`, `-301,0 +314,7`, `-312,2 +331,3`, `-333,0 +354,8`, `-343,3 +371,3`, `-361,8 +388,0`, `-390,1 +410,1`, `-457,2 +477,2`, `-462,3 +482,4`; code: `src/tck/common/plugin.py`, `src/tck/v2/conformance/test_initialize.py`, `src/tck/v2/conformance/test_prompt_capabilities.py`, `src/tck/v2/conformance/_helpers.py`
- `docs/protocol/v2/draft/session-setup.mdx` (section `Session lifecycle`): `-48,1 +48,1`, `-57,1 +57,1`; code: `src/tck/v2/conformance/test_session.py`, `src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/_helpers.py`
- `docs/protocol/v2/draft/session-setup.mdx` (section `Initial session state`): `-103,1 +103,1`, `-105,1 +105,1`, `-138,1 +138,1`; code: `src/tck/v2/conformance/test_session.py`, `src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/_helpers.py`
- `docs/protocol/v2/draft/session-setup.mdx` (section `Resuming sessions`): `-196,3 +195,0`, `-213,0 +211,3`, `-235,2 +235,3`, `-239,2 +239,0`, `-268,1 +267,1`, `-297,1 +296,1`, `-299,3 +298,3`, `-341,1 +340,1`, `-380,1 +379,1`, `-384,1 +383,3`, `-396,7 +397,7`, `-415,1 +416,1`, `-420,1 +421,1`; code: `src/tck/v2/conformance/test_session.py`, `src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/_helpers.py`
- `docs/protocol/v2/draft/session-setup.mdx` (section `Closing active sessions`): `-480,1 +481,1`, `-496,0 +498,2`; code: `src/tck/v2/conformance/test_session.py`, `src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/_helpers.py`
- `docs/protocol/v2/draft/error.mdx` (whole doc): `-9,1 +9,1`, `-38,1 +38,1`, `-45,0 +46,2`, `-48,1 +50,1`, `-50,1 +52,1`, `-56,1 +58,3`, `-62,1 +66,1`, `-67,0 +72,1`, `-69,1 +73,0`, `-70,0 +75,3`; code: `src/tck/v2/protocol.py`, `src/tck/v2/conformance/test_jsonrpc.py`, `src/tck/v2/conformance/test_diagnostics.py`, `src/tck/v2/conformance/test_informational.py`, `src/tck/v2/conformance/test_errors.py`, `src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/validation.py`
- `docs/protocol/v2/draft/cancellation.mdx` (whole doc): `-2,1 +2,1`, `-14,1 +14,11`, `-29,1 +39,1`, `-35,1 +45,1`, `-43,3 +53,3`, `-54,1 +64,1`, `-58,1 +68,1`; code: `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_cancel.py`
- `docs/protocol/v2/draft/content.mdx` (whole doc): `-13,0 +14,14`, `-24,1 +38,1`, `-28,1 +42,1`, `-32,1 +46,1`, `-44,1 +58,2`, `-60,1 +75,1`, `-93,1 +108,1`, `-131,1 +146,1`, `-140,1 +155,1`, `-146,1 +161,2`, `-155,1 +171,1`, `-204,1 +220,1`, `-212,1 +228,1`, `-216,1 +232,2`, `-221,1 +238,2`; code: `src/tck/v2/conformance/test_prompt.py`, `src/tck/v2/conformance/test_prompt_capabilities.py`
- `docs/protocol/v2/draft/overview.mdx` (section `Communication Model`): `-8,1 +8,3`; code: `src/tck/v2/conformance/test_jsonrpc.py`, `src/tck/v2/conformance/test_diagnostics.py`, `src/tck/v2/validation.py`
- `docs/protocol/v2/draft/transports.mdx` (whole doc): `-3,1 +3,1`, `-8,1 +8,1`, `-10,1 +10,1`, `-12,1 +12,1`, `-18,2 +18,2`, `-22,3 +22,3`, `-45,1 +45,1`, `-67,1 +67,1`, `-71,1 +71,1`; code: `src/tck/common/harness`, `src/tck/v2/conformance/test_transport.py`, `src/tck/v2/conformance/test_batch.py`, `src/tck/v2/conformance/test_diagnostics.py`, `src/tck/v2/validation.py`
- note: `docs/protocol/v2/draft/overview.mdx` section `Communication Model` at target: section address 'Communication Model' matches no heading; headings: ['Communication model', 'Message flow', 'Agent', 'Baseline methods', 'Optional methods', 'Notifications', 'Client', 'Baseline methods', 'Optional methods', 'Notifications', 'Request cancellation', 'Retrying requests', 'Argument requirements', 'Error handling', 'Conventions', 'Extensibility', 'Unstable features', 'Next steps']

## 4. Schema

`$defs` compared between base and target `schema/v2/schema.unstable.json` (`(root)` = everything outside `$defs`).

- Added: `CursorRewindCapabilities`, `QuotaCapabilities`, `QuotaExceededErrorData`, `QuotaMeter`, `QuotaMeterId`, `QuotaMeterStatus`, `QuotaPool`, `QuotaPoolId`, `QuotaPoolState`, `QuotaStatusRequest`, `QuotaStatusResponse`, `QuotaStatusUpdateNotification`, `RewindSessionRequest`, `RewindSessionResponse`, `SessionRewindCapabilities`, `SessionRewound`
- Removed: none
- Changed: `(root)`, `AgentAuthCapabilities`, `AgentCapabilities`, `AgentMessage`, `AgentNotification`, `AgentRequest`, `AgentResponse`, `AgentThought`, `Annotations`, `ArchiveSessionRequest`, `ArchiveSessionResponse`, `AudioContent`, `AuthAccount`, `AuthMethod`, `AuthMethodAgent`, `AuthMethodTerminal`, `AuthState`, `AuthStatusCapabilities`, `AuthStatusRequest`, `AuthStatusResponse`, `AuthStatusUpdateNotification`, `AvailableCommand`, `AvailableCommandInput`, `AvailableCommandsUpdate`, `BackgroundSubagent`, `BackgroundTerminal`, `BackgroundToolCall`, `BackgroundWork`, `BlobResourceContents`, `BooleanPropertySchema`, `CancelRequestNotification`, `CancelSessionNotification`, `CancelTerminalRequest`, `CancelTerminalResponse`, `CancelToolCallRequest`, `CancelToolCallResponse`, `CancelledPermissionOutcome`, `ClientAuthCapabilities`, `ClientCapabilities`, `ClientNotification`, `ClientRequest`, `ClientSessionCapabilities`, `CloseSessionRequest`, `CloseSessionResponse`, `Command`, `CommandPermissionSubject`, `CommandsCapabilities`, `CommandsSkillCapabilities`, `CompactionSummaryChunk`, `CompactionUpdate`, `CompleteElicitationNotification`, `ConfigOptionUpdate`, `Content`, `ContentBlock`, `ContentChunk`, `Cost`, `CreateElicitationRequest`, `CreateElicitationResponse`, `CursorAnchor`, `CursorCapabilities`, `CursorCompactionAnchor`, `CursorForkCapabilities`, `CursorMessageAnchor`, `CursorToolCallAnchor`, `CursorUpdate`, `DeleteSessionRequest`, `DeleteSessionResponse`, `Diff`, `DiffChange`, `DiffPatch`, `DisableProviderRequest`, `DisableProviderResponse`, `ElicitationCapabilities`, `ElicitationFormCapabilities`, `ElicitationFormMode`, `ElicitationPropertySchema`, `ElicitationRequestScope`, `ElicitationSchema`, `ElicitationSessionScope`, `ElicitationUrlCapabilities`, `ElicitationUrlMode`, `EmbeddedResource`, `EnumOption`, `EnvVariable`, `Error`, `ErrorCode`, `ErrorData`, `ErrorStopReason`, `ExtNotification`, `ExtRequest`, `ExtResponse`, `ForkSessionRequest`, `ForkSessionResponse`, `HttpHeader`, `Icon`, `IdleStateUpdate`, `ImageContent`, `Implementation`, `InitialSessionConfigOption`, `InitializeProxyRequest`, `InitializeRequest`, `InitializeResponse`, `IntegerPropertySchema`, `ListProvidersRequest`, `ListProvidersResponse`, `ListSessionsRequest`, `ListSessionsResponse`, `LlmProtocol`, `LoginAuthRequest`, `LoginAuthResponse`, `LogoutAuthRequest`, `LogoutAuthResponse`, `McpAcpCapabilities`, `McpCapabilities`, `McpHttpCapabilities`, `McpServer`, `McpServerAcp`, `McpServerHttp`, `McpServerStdio`, `McpStdioCapabilities`, `MessageId`, `MessageMcpNotification`, `MessageMcpRequest`, `MessageMcpResponse`, `MultiSelectPropertySchema`, `NewSessionRequest`, `NewSessionResponse`, `Notice`, `NumberPropertySchema`, `PermissionOption`, `PermissionOptionKind`, `PlanEntry`, `PlanEntryPriority`, `PlanItems`, `PlanMarkdown`, `PlanRemoved`, `PlanUpdate`, `PlanUpdateContent`, `PromptAudioCapabilities`, `PromptCapabilities`, `PromptEmbeddedContextCapabilities`, `PromptImageCapabilities`, `PromptRequest`, `PromptResponse`, `PromptSkillCapabilities`, `PromptSkillInlineCapabilities`, `PromptSuggestion`, `PromptSuggestionsAudioCapabilities`, `PromptSuggestionsCapabilities`, `PromptSuggestionsEmbeddedContextCapabilities`, `PromptSuggestionsImageCapabilities`, `PromptSuggestionsUpdate`, `ProviderCurrentConfig`, `ProviderInfo`, `ProvidersCapabilities`, `ProxySuccessorNotification`, `ProxySuccessorRequest`, `ReplayComplete`, `ReplayFrom`, `ReplayFromStart`, `RequestPermissionOutcome`, `RequestPermissionRequest`, `RequestPermissionResponse`, `RequestPermissionSubject`, `RequiresActionStateUpdate`, `ResourceLink`, `ResumeSessionRequest`, `ResumeSessionResponse`, `RunningStateUpdate`, `SelectedPermissionOutcome`, `SessionAdditionalDirectoriesCapabilities`, `SessionArchiveCapabilities`, `SessionCancelCapabilities`, `SessionCapabilities`, `SessionConfigOption`, `SessionConfigOptionCategory`, `SessionConfigSelectGroup`, `SessionConfigSelectOption`, `SessionDeleteCapabilities`, `SessionForkCapabilities`, `SessionId`, `SessionInfo`, `SessionInfoUpdate`, `SessionMessage`, `SessionMessageChunk`, `SessionNotFoundErrorData`, `SessionOptionsCapabilities`, `SessionOptionsRequest`, `SessionOptionsResponse`, `SessionReference`, `SessionStatusCapabilities`, `SessionStatusRequest`, `SessionStatusResponse`, `SessionSystemPromptCapabilities`, `SessionSystemPromptModeCapabilities`, `SessionSystemPromptOverrideCapabilities`, `SessionTitleCapabilities`, `SessionUpdate`, `SetProviderRequest`, `SetProviderResponse`, `SetSessionConfigOptionRequest`, `SetSessionConfigOptionResponse`, `SetSessionTitleRequest`, `SetSessionTitleResponse`, `Skill`, `SkillReference`, `StateUpdate`, `StringFormat`, `StringMultiSelectItems`, `StringPropertySchema`, `SubagentSessionCapabilities`, `SubagentUpdate`, `SystemPrompt`, `SystemPromptMode`, `Terminal`, `TerminalAuthCapabilities`, `TerminalCancelCapabilities`, `TerminalCapabilities`, `TerminalExitStatus`, `TerminalId`, `TerminalOutput`, `TerminalOutputChunk`, `TerminalSize`, `TerminalUpdate`, `TextCommandInput`, `TextContent`, `TextResourceContents`, `TitledMultiSelectItems`, `ToolCallCancelCapabilities`, `ToolCallCapabilities`, `ToolCallContent`, `ToolCallContentChunk`, `ToolCallLocation`, `ToolCallPermissionSubject`, `ToolCallUpdate`, `ToolKind`, `UnarchiveSessionRequest`, `UnarchiveSessionResponse`, `UnknownStateUpdate`, `UnsupportedProtocolVersionErrorData`, `UpdateSessionNotification`, `Usage`, `UsageUpdate`, `UserMessage`
- `$ref` closure (9 defs that transitively reference a changed def):
  - `ClientResponse` -> `CancelledPermissionOutcome`, `CreateElicitationResponse`, `Error`, `ErrorCode`, `ErrorData`, `ExtResponse`, `MessageMcpResponse`, `QuotaExceededErrorData` and 8 more
  - `EmbeddedResourceResource` -> `BlobResourceContents`, `TextResourceContents`
  - `InitializeProxyResponse` -> `AgentAuthCapabilities`, `AgentCapabilities`, `AuthMethod`, `AuthMethodAgent`, `AuthMethodTerminal`, `AuthStatusCapabilities`, `EnvVariable`, `Implementation` and 24 more
  - `MultiSelectItems` -> `EnumOption`, `StringMultiSelectItems`, `TitledMultiSelectItems`
  - `ProxyNotification` -> `ProxySuccessorNotification`
  - `ProxyRequest` -> `ClientAuthCapabilities`, `ClientCapabilities`, `ClientSessionCapabilities`, `CommandsCapabilities`, `CommandsSkillCapabilities`, `ElicitationCapabilities`, `ElicitationFormCapabilities`, `ElicitationUrlCapabilities` and 10 more
  - `ProxyResponse` -> `AgentAuthCapabilities`, `AgentCapabilities`, `AuthMethod`, `AuthMethodAgent`, `AuthMethodTerminal`, `AuthStatusCapabilities`, `EnvVariable`, `Error` and 33 more
  - `SessionConfigSelect` -> `SessionConfigSelectGroup`, `SessionConfigSelectOption`
  - `SessionConfigSelectOptions` -> `SessionConfigSelectGroup`, `SessionConfigSelectOption`
- Core `$defs` hit: `ErrorCode` (changed directly); `Error` (changed directly); `SessionUpdate` (changed directly); `ContentBlock` (changed directly); `AgentCapabilities` (changed directly); `ClientCapabilities` (changed directly)

## 5. Link fan-out

Docs under `docs/protocol/v2/draft/` at target that link to a changed doc.

### `docs/protocol/v2/draft/agent-plan.mdx`

- `docs/protocol/v2/draft/content.mdx:21` `#plan-entries` (changed section)
- `docs/protocol/v2/draft/content.mdx:21` `#markdown-plans` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:37`
- `docs/protocol/v2/draft/overview.mdx:250`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:32`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:33` `#removing-plans` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:560`
- `docs/protocol/v2/draft/schema.mdx:7866` `#plan-entries` (changed section)
- `docs/protocol/v2/draft/schema.mdx:7898` `#plan-entries` (changed section)
- `docs/protocol/v2/draft/schema.mdx:7928` `#plan-entries` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11161`
- `docs/protocol/v2/draft/security.mdx:40` `#markdown-plans` (changed section)

### `docs/protocol/v2/draft/authentication.mdx`

- `docs/protocol/v2/draft/content.mdx:22` `#authentication-method-types` (changed section)
- `docs/protocol/v2/draft/content.mdx:24` `#accounts` (changed section)
- `docs/protocol/v2/draft/elicitation.mdx:333` `#agent-handled-authentication` (changed section)
- `docs/protocol/v2/draft/error.mdx:34`
- `docs/protocol/v2/draft/initialization.mdx:180`
- `docs/protocol/v2/draft/initialization.mdx:302` `#authentication-status` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:468`
- `docs/protocol/v2/draft/overview.mdx:85` `#logging-out` (changed section)
- `docs/protocol/v2/draft/overview.mdx:134` `#authentication-status` (changed section)
- `docs/protocol/v2/draft/overview.mdx:236` `#status-updates` (changed section)
- `docs/protocol/v2/draft/schema.mdx:37`
- `docs/protocol/v2/draft/schema.mdx:145` `#querying-the-status` (changed section)
- `docs/protocol/v2/draft/schema.mdx:159` `#querying-the-status` (changed section)
- `docs/protocol/v2/draft/schema.mdx:180` `#querying-the-status` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2122` `#status-updates` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2136` `#status-updates` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3282` `#accounts` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3538` `#states` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3575` `#authentication-status` (changed section)
- `docs/protocol/v2/draft/security.mdx:69` `#launch-safety` (unchanged section)
- `docs/protocol/v2/draft/session-setup.mdx:10`

### `docs/protocol/v2/draft/cancellation.mdx`

- `docs/protocol/v2/draft/authentication.mdx:195`
- `docs/protocol/v2/draft/elicitation.mdx:289`
- `docs/protocol/v2/draft/error.mdx:33`
- `docs/protocol/v2/draft/extensibility.mdx:168`
- `docs/protocol/v2/draft/overview.mdx:265`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:350`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:424`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:432`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:477`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1471`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1477`
- `docs/protocol/v2/draft/schema.mdx:2994`
- `docs/protocol/v2/draft/schema.mdx:3000`
- `docs/protocol/v2/draft/session-setup.mdx:405`
- `docs/protocol/v2/draft/subagents.mdx:421`
- `docs/protocol/v2/draft/tool-calls.mdx:330`

### `docs/protocol/v2/draft/content.mdx`

- `docs/protocol/v2/draft/agent-plan.mdx:90` `#plain-text-and-markdown` (changed section)
- `docs/protocol/v2/draft/agent-plan.mdx:135` `#plain-text-and-markdown` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:336`
- `docs/protocol/v2/draft/initialization.mdx:410`
- `docs/protocol/v2/draft/initialization.mdx:435` `#skill-reference-unstable` (unchanged section)
- `docs/protocol/v2/draft/overview.mdx:247`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:334`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:764`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:849`
- `docs/protocol/v2/draft/schema.mdx:4455`
- `docs/protocol/v2/draft/slash-commands.mdx:218` `#skill-reference-unstable` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:43` `#plain-text-and-markdown` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:206` `#text-content` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:476`

### `docs/protocol/v2/draft/elicitation.mdx`

- `docs/protocol/v2/draft/authentication.mdx:183`
- `docs/protocol/v2/draft/cancellation.mdx:56` `#session-cancellation` (unchanged section)
- `docs/protocol/v2/draft/content.mdx:24` `#form-mode` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:34` `#checking-support` (unchanged section)
- `docs/protocol/v2/draft/initialization.mdx:194`
- `docs/protocol/v2/draft/overview.mdx:216`
- `docs/protocol/v2/draft/overview.mdx:227` `#url-completion` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:188`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1477` `#session-cancellation` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:2171` `#url-completion` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2200`
- `docs/protocol/v2/draft/schema.mdx:2221`
- `docs/protocol/v2/draft/security.mdx:60` `#creating-an-elicitation` (changed section)
- `docs/protocol/v2/draft/security.mdx:73` `#user-interaction-requirements` (unchanged section)
- `docs/protocol/v2/draft/security.mdx:73` `#url-security` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:477` `#session-cancellation` (unchanged section)
- `docs/protocol/v2/draft/subagents.mdx:419` `#session-cancellation` (unchanged section)

### `docs/protocol/v2/draft/error.mdx`

- `docs/protocol/v2/draft/elicitation.mdx:59` `#unknown-methods` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:90` `#requests-before-initialization` (changed section)
- `docs/protocol/v2/draft/overview.mdx:335`
- `docs/protocol/v2/draft/schema.mdx:10159` `#unknown-sessions` (changed section)
- `docs/protocol/v2/draft/session-delete.mdx:94` `#unknown-sessions` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:134` `#unstable-features` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:52` `#unknown-sessions` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:496` `#unknown-sessions` (changed section)
- `docs/protocol/v2/draft/session-titles.mdx:109` `#unknown-sessions` (changed section)

### `docs/protocol/v2/draft/extensibility.mdx`

- `docs/protocol/v2/draft/content.mdx:38` `#advertising-custom-capabilities` (unchanged section)
- `docs/protocol/v2/draft/initialization.mdx:156` `#unknown-object-fields` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:158` `#advertising-custom-capabilities` (unchanged section)
- `docs/protocol/v2/draft/initialization.mdx:162` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/overview.mdx:353`
- `docs/protocol/v2/draft/overview.mdx:357` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/overview.mdx:379`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:47` `#enum-and-tagged-union-variants` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:129` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:332` `#advertising-custom-capabilities` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:599` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:669` `#enum-and-tagged-union-variants` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:671` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:795` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:911` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:942` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:974` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1008` `#enum-and-tagged-union-variants` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1062` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1120` `#experimental-features-and-negotiation` (changed section)
- `docs/protocol/v2/draft/schema.mdx:58`
- `docs/protocol/v2/draft/schema.mdx:79`
- `docs/protocol/v2/draft/schema.mdx:115`
- `docs/protocol/v2/draft/schema.mdx:132`
- `docs/protocol/v2/draft/schema.mdx:170`
- `docs/protocol/v2/draft/schema.mdx:191`
- `docs/protocol/v2/draft/schema.mdx:244`
- `docs/protocol/v2/draft/schema.mdx:277`
- `docs/protocol/v2/draft/schema.mdx:333`
- `docs/protocol/v2/draft/schema.mdx:375`
- `docs/protocol/v2/draft/schema.mdx:399`
- `docs/protocol/v2/draft/schema.mdx:429`
- `docs/protocol/v2/draft/schema.mdx:450`
- `docs/protocol/v2/draft/schema.mdx:485`
- `docs/protocol/v2/draft/schema.mdx:522`
- `docs/protocol/v2/draft/schema.mdx:559`
- `docs/protocol/v2/draft/schema.mdx:583`
- `docs/protocol/v2/draft/schema.mdx:628`
- `docs/protocol/v2/draft/schema.mdx:652`
- `docs/protocol/v2/draft/schema.mdx:705`
- `docs/protocol/v2/draft/schema.mdx:753`
- `docs/protocol/v2/draft/schema.mdx:773`
- `docs/protocol/v2/draft/schema.mdx:799`
- `docs/protocol/v2/draft/schema.mdx:819`
- `docs/protocol/v2/draft/schema.mdx:865`
- `docs/protocol/v2/draft/schema.mdx:958`
- `docs/protocol/v2/draft/schema.mdx:1001`
- `docs/protocol/v2/draft/schema.mdx:1046`
- `docs/protocol/v2/draft/schema.mdx:1093`
- `docs/protocol/v2/draft/schema.mdx:1164`
- `docs/protocol/v2/draft/schema.mdx:1226`
- `docs/protocol/v2/draft/schema.mdx:1269`
- `docs/protocol/v2/draft/schema.mdx:1334`
- `docs/protocol/v2/draft/schema.mdx:1406`
- `docs/protocol/v2/draft/schema.mdx:1445`
- `docs/protocol/v2/draft/schema.mdx:1543`
- `docs/protocol/v2/draft/schema.mdx:1611`
- `docs/protocol/v2/draft/schema.mdx:1643`
- `docs/protocol/v2/draft/schema.mdx:1674`
- `docs/protocol/v2/draft/schema.mdx:1760`
- `docs/protocol/v2/draft/schema.mdx:1800`
- `docs/protocol/v2/draft/schema.mdx:1830`
- `docs/protocol/v2/draft/schema.mdx:1875`
- `docs/protocol/v2/draft/schema.mdx:1902`
- `docs/protocol/v2/draft/schema.mdx:1958`
- `docs/protocol/v2/draft/schema.mdx:1982`
- `docs/protocol/v2/draft/schema.mdx:2020`
- `docs/protocol/v2/draft/schema.mdx:2043`
- `docs/protocol/v2/draft/schema.mdx:2080`
- `docs/protocol/v2/draft/schema.mdx:2103`
- `docs/protocol/v2/draft/schema.mdx:2147`
- `docs/protocol/v2/draft/schema.mdx:2188`
- `docs/protocol/v2/draft/schema.mdx:2232`
- `docs/protocol/v2/draft/schema.mdx:2436`
- `docs/protocol/v2/draft/schema.mdx:2542`
- `docs/protocol/v2/draft/schema.mdx:2605`
- `docs/protocol/v2/draft/schema.mdx:2626`
- `docs/protocol/v2/draft/schema.mdx:2669`
- `docs/protocol/v2/draft/schema.mdx:2717`
- `docs/protocol/v2/draft/schema.mdx:2763`
- `docs/protocol/v2/draft/schema.mdx:2802`
- `docs/protocol/v2/draft/schema.mdx:2894`
- `docs/protocol/v2/draft/schema.mdx:2943`
- `docs/protocol/v2/draft/schema.mdx:3011`
- `docs/protocol/v2/draft/schema.mdx:3045`
- `docs/protocol/v2/draft/schema.mdx:3075`
- `docs/protocol/v2/draft/schema.mdx:3149` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3187` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3210`
- `docs/protocol/v2/draft/schema.mdx:3253`
- `docs/protocol/v2/draft/schema.mdx:3293`
- `docs/protocol/v2/draft/schema.mdx:3353`
- `docs/protocol/v2/draft/schema.mdx:3396`
- `docs/protocol/v2/draft/schema.mdx:3465`
- `docs/protocol/v2/draft/schema.mdx:3507`
- `docs/protocol/v2/draft/schema.mdx:3586`
- `docs/protocol/v2/draft/schema.mdx:3608`
- `docs/protocol/v2/draft/schema.mdx:3651`
- `docs/protocol/v2/draft/schema.mdx:3730`
- `docs/protocol/v2/draft/schema.mdx:3783`
- `docs/protocol/v2/draft/schema.mdx:3803`
- `docs/protocol/v2/draft/schema.mdx:3823`
- `docs/protocol/v2/draft/schema.mdx:3843`
- `docs/protocol/v2/draft/schema.mdx:3875`
- `docs/protocol/v2/draft/schema.mdx:3900`
- `docs/protocol/v2/draft/schema.mdx:3924`
- `docs/protocol/v2/draft/schema.mdx:3974`
- `docs/protocol/v2/draft/schema.mdx:4009`
- `docs/protocol/v2/draft/schema.mdx:4044`
- `docs/protocol/v2/draft/schema.mdx:4065`
- `docs/protocol/v2/draft/schema.mdx:4096`
- `docs/protocol/v2/draft/schema.mdx:4150`
- `docs/protocol/v2/draft/schema.mdx:4191`
- `docs/protocol/v2/draft/schema.mdx:4224`
- `docs/protocol/v2/draft/schema.mdx:4261`
- `docs/protocol/v2/draft/schema.mdx:4293`
- `docs/protocol/v2/draft/schema.mdx:4348`
- `docs/protocol/v2/draft/schema.mdx:4381` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:4414`
- `docs/protocol/v2/draft/schema.mdx:4434`
- `docs/protocol/v2/draft/schema.mdx:4474`
- `docs/protocol/v2/draft/schema.mdx:4505`
- `docs/protocol/v2/draft/schema.mdx:4550`
- `docs/protocol/v2/draft/schema.mdx:4587`
- `docs/protocol/v2/draft/schema.mdx:4659`
- `docs/protocol/v2/draft/schema.mdx:4695`
- `docs/protocol/v2/draft/schema.mdx:4753`
- `docs/protocol/v2/draft/schema.mdx:4780`
- `docs/protocol/v2/draft/schema.mdx:4817`
- `docs/protocol/v2/draft/schema.mdx:4843`
- `docs/protocol/v2/draft/schema.mdx:4869`
- `docs/protocol/v2/draft/schema.mdx:4895`
- `docs/protocol/v2/draft/schema.mdx:4921`
- `docs/protocol/v2/draft/schema.mdx:4947`
- `docs/protocol/v2/draft/schema.mdx:5035`
- `docs/protocol/v2/draft/schema.mdx:5070`
- `docs/protocol/v2/draft/schema.mdx:5099`
- `docs/protocol/v2/draft/schema.mdx:5135`
- `docs/protocol/v2/draft/schema.mdx:5166`
- `docs/protocol/v2/draft/schema.mdx:5187`
- `docs/protocol/v2/draft/schema.mdx:5227` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:5269`
- `docs/protocol/v2/draft/schema.mdx:5302`
- `docs/protocol/v2/draft/schema.mdx:5494`
- `docs/protocol/v2/draft/schema.mdx:5601`
- `docs/protocol/v2/draft/schema.mdx:5668`
- `docs/protocol/v2/draft/schema.mdx:5752`
- `docs/protocol/v2/draft/schema.mdx:5824`
- `docs/protocol/v2/draft/schema.mdx:5874`
- `docs/protocol/v2/draft/schema.mdx:5924`
- `docs/protocol/v2/draft/schema.mdx:5962`
- `docs/protocol/v2/draft/schema.mdx:6067`
- `docs/protocol/v2/draft/schema.mdx:6143`
- `docs/protocol/v2/draft/schema.mdx:6216`
- `docs/protocol/v2/draft/schema.mdx:6245`
- `docs/protocol/v2/draft/schema.mdx:6277`
- `docs/protocol/v2/draft/schema.mdx:6315`
- `docs/protocol/v2/draft/schema.mdx:6344`
- `docs/protocol/v2/draft/schema.mdx:6476`
- `docs/protocol/v2/draft/schema.mdx:6499`
- `docs/protocol/v2/draft/schema.mdx:6519`
- `docs/protocol/v2/draft/schema.mdx:6569`
- `docs/protocol/v2/draft/schema.mdx:6575`
- `docs/protocol/v2/draft/schema.mdx:6581`
- `docs/protocol/v2/draft/schema.mdx:6596`
- `docs/protocol/v2/draft/schema.mdx:6619`
- `docs/protocol/v2/draft/schema.mdx:6713`
- `docs/protocol/v2/draft/schema.mdx:6889`
- `docs/protocol/v2/draft/schema.mdx:6931`
- `docs/protocol/v2/draft/schema.mdx:6972`
- `docs/protocol/v2/draft/schema.mdx:7055`
- `docs/protocol/v2/draft/schema.mdx:7152`
- `docs/protocol/v2/draft/schema.mdx:7169`
- `docs/protocol/v2/draft/schema.mdx:7236`
- `docs/protocol/v2/draft/schema.mdx:7273`
- `docs/protocol/v2/draft/schema.mdx:7316`
- `docs/protocol/v2/draft/schema.mdx:7351`
- `docs/protocol/v2/draft/schema.mdx:7426`
- `docs/protocol/v2/draft/schema.mdx:7469`
- `docs/protocol/v2/draft/schema.mdx:7502`
- `docs/protocol/v2/draft/schema.mdx:7540`
- `docs/protocol/v2/draft/schema.mdx:7576`
- `docs/protocol/v2/draft/schema.mdx:7618`
- `docs/protocol/v2/draft/schema.mdx:7641`
- `docs/protocol/v2/draft/schema.mdx:7701`
- `docs/protocol/v2/draft/schema.mdx:7759`
- `docs/protocol/v2/draft/schema.mdx:7806`
- `docs/protocol/v2/draft/schema.mdx:7877`
- `docs/protocol/v2/draft/schema.mdx:7976`
- `docs/protocol/v2/draft/schema.mdx:8003`
- `docs/protocol/v2/draft/schema.mdx:8034`
- `docs/protocol/v2/draft/schema.mdx:8054`
- `docs/protocol/v2/draft/schema.mdx:8077`
- `docs/protocol/v2/draft/schema.mdx:8107`
- `docs/protocol/v2/draft/schema.mdx:8175`
- `docs/protocol/v2/draft/schema.mdx:8203`
- `docs/protocol/v2/draft/schema.mdx:8258`
- `docs/protocol/v2/draft/schema.mdx:8277`
- `docs/protocol/v2/draft/schema.mdx:8301`
- `docs/protocol/v2/draft/schema.mdx:8333`
- `docs/protocol/v2/draft/schema.mdx:8354`
- `docs/protocol/v2/draft/schema.mdx:8391`
- `docs/protocol/v2/draft/schema.mdx:8417`
- `docs/protocol/v2/draft/schema.mdx:8463`
- `docs/protocol/v2/draft/schema.mdx:8486`
- `docs/protocol/v2/draft/schema.mdx:8518`
- `docs/protocol/v2/draft/schema.mdx:8560`
- `docs/protocol/v2/draft/schema.mdx:8600`
- `docs/protocol/v2/draft/schema.mdx:8637`
- `docs/protocol/v2/draft/schema.mdx:8661`
- `docs/protocol/v2/draft/schema.mdx:8686`
- `docs/protocol/v2/draft/schema.mdx:8732`
- `docs/protocol/v2/draft/schema.mdx:8866`
- `docs/protocol/v2/draft/schema.mdx:8982`
- `docs/protocol/v2/draft/schema.mdx:9004`
- `docs/protocol/v2/draft/schema.mdx:9053`
- `docs/protocol/v2/draft/schema.mdx:9100`
- `docs/protocol/v2/draft/schema.mdx:9125`
- `docs/protocol/v2/draft/schema.mdx:9180`
- `docs/protocol/v2/draft/schema.mdx:9208`
- `docs/protocol/v2/draft/schema.mdx:9276`
- `docs/protocol/v2/draft/schema.mdx:9304`
- `docs/protocol/v2/draft/schema.mdx:9392`
- `docs/protocol/v2/draft/schema.mdx:9420`
- `docs/protocol/v2/draft/schema.mdx:9445`
- `docs/protocol/v2/draft/schema.mdx:9469`
- `docs/protocol/v2/draft/schema.mdx:9522`
- `docs/protocol/v2/draft/schema.mdx:9549`
- `docs/protocol/v2/draft/schema.mdx:9686`
- `docs/protocol/v2/draft/schema.mdx:9858`
- `docs/protocol/v2/draft/schema.mdx:9884`
- `docs/protocol/v2/draft/schema.mdx:9936`
- `docs/protocol/v2/draft/schema.mdx:9959`
- `docs/protocol/v2/draft/schema.mdx:9987`
- `docs/protocol/v2/draft/schema.mdx:10053` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10088` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10144`
- `docs/protocol/v2/draft/schema.mdx:10170`
- `docs/protocol/v2/draft/schema.mdx:10197`
- `docs/protocol/v2/draft/schema.mdx:10220`
- `docs/protocol/v2/draft/schema.mdx:10252`
- `docs/protocol/v2/draft/schema.mdx:10287`
- `docs/protocol/v2/draft/schema.mdx:10355`
- `docs/protocol/v2/draft/schema.mdx:10375`
- `docs/protocol/v2/draft/schema.mdx:10401`
- `docs/protocol/v2/draft/schema.mdx:10429`
- `docs/protocol/v2/draft/schema.mdx:10450`
- `docs/protocol/v2/draft/schema.mdx:10475`
- `docs/protocol/v2/draft/schema.mdx:10512` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10539`
- `docs/protocol/v2/draft/schema.mdx:10576` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10603`
- `docs/protocol/v2/draft/schema.mdx:10640` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10679`
- `docs/protocol/v2/draft/schema.mdx:10710`
- `docs/protocol/v2/draft/schema.mdx:10890`
- `docs/protocol/v2/draft/schema.mdx:10922`
- `docs/protocol/v2/draft/schema.mdx:10983`
- `docs/protocol/v2/draft/schema.mdx:11012` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11090` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11140`
- `docs/protocol/v2/draft/schema.mdx:11170`
- `docs/protocol/v2/draft/schema.mdx:11193`
- `docs/protocol/v2/draft/schema.mdx:11216`
- `docs/protocol/v2/draft/schema.mdx:11239`
- `docs/protocol/v2/draft/schema.mdx:11265` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11297` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11342`
- `docs/protocol/v2/draft/schema.mdx:11380` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11417`
- `docs/protocol/v2/draft/schema.mdx:11446`
- `docs/protocol/v2/draft/schema.mdx:11473`
- `docs/protocol/v2/draft/schema.mdx:11510` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11556`
- `docs/protocol/v2/draft/schema.mdx:11588` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11662` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11718`
- `docs/protocol/v2/draft/schema.mdx:11786`
- `docs/protocol/v2/draft/schema.mdx:11840`
- `docs/protocol/v2/draft/schema.mdx:11906`
- `docs/protocol/v2/draft/schema.mdx:11937`
- `docs/protocol/v2/draft/schema.mdx:12117`
- `docs/protocol/v2/draft/schema.mdx:12149`
- `docs/protocol/v2/draft/schema.mdx:12240`
- `docs/protocol/v2/draft/schema.mdx:12263`
- `docs/protocol/v2/draft/schema.mdx:12337`
- `docs/protocol/v2/draft/schema.mdx:12395` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12467`
- `docs/protocol/v2/draft/schema.mdx:12547`
- `docs/protocol/v2/draft/schema.mdx:12571`
- `docs/protocol/v2/draft/schema.mdx:12590`
- `docs/protocol/v2/draft/schema.mdx:12609`
- `docs/protocol/v2/draft/schema.mdx:12636`
- `docs/protocol/v2/draft/schema.mdx:12671`
- `docs/protocol/v2/draft/schema.mdx:12695`
- `docs/protocol/v2/draft/schema.mdx:12721`
- `docs/protocol/v2/draft/schema.mdx:12765` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12811`
- `docs/protocol/v2/draft/schema.mdx:12832`
- `docs/protocol/v2/draft/schema.mdx:12858`
- `docs/protocol/v2/draft/schema.mdx:12890`
- `docs/protocol/v2/draft/schema.mdx:12912`
- `docs/protocol/v2/draft/schema.mdx:12931`
- `docs/protocol/v2/draft/schema.mdx:12963`
- `docs/protocol/v2/draft/schema.mdx:12986`
- `docs/protocol/v2/draft/schema.mdx:13019`
- `docs/protocol/v2/draft/schema.mdx:13042`
- `docs/protocol/v2/draft/schema.mdx:13099`
- `docs/protocol/v2/draft/schema.mdx:13133`
- `docs/protocol/v2/draft/schema.mdx:13160`
- `docs/protocol/v2/draft/schema.mdx:13248` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13393`
- `docs/protocol/v2/draft/schema.mdx:13423`
- `docs/protocol/v2/draft/schema.mdx:13450`
- `docs/protocol/v2/draft/schema.mdx:13516` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13570` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/security.mdx:45` `#enum-and-tagged-union-variants` (unchanged section)
- `docs/protocol/v2/draft/session-list.mdx:138`
- `docs/protocol/v2/draft/session-list.mdx:200` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:330` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:117` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:115` `#metadata-patches` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:557` `#metadata-patches` (changed section)

### `docs/protocol/v2/draft/initialization.mdx`

- `docs/protocol/v2/draft/authentication.mdx:7`
- `docs/protocol/v2/draft/content.mdx:80` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/content.mdx:113` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/content.mdx:149` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/content.mdx:263` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/elicitation.mdx:27` `#client-capabilities` (changed section)
- `docs/protocol/v2/draft/error.mdx:36` `#version-negotiation` (changed section)
- `docs/protocol/v2/draft/error.mdx:66` `#before-initialization-completes` (changed section)
- `docs/protocol/v2/draft/error.mdx:74` `#agent-capabilities` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:35` `#agent-capabilities` (changed section)
- `docs/protocol/v2/draft/overview.mdx:70`
- `docs/protocol/v2/draft/overview.mdx:282` `#version-negotiation` (changed section)
- `docs/protocol/v2/draft/overview.mdx:361` `#agent-capabilities` (changed section)
- `docs/protocol/v2/draft/overview.mdx:375`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:10`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:332` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:332`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:769` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:769` `#session-unstable` (changed section)
- `docs/protocol/v2/draft/schema.mdx:225`
- `docs/protocol/v2/draft/schema.mdx:233`
- `docs/protocol/v2/draft/schema.mdx:266`
- `docs/protocol/v2/draft/schema.mdx:3064` `#agent-capabilities` (changed section)
- `docs/protocol/v2/draft/schema.mdx:4085` `#client-capabilities` (changed section)
- `docs/protocol/v2/draft/schema.mdx:8192` `#session-prompt-capabilities` (changed section)
- `docs/protocol/v2/draft/schema.mdx:9538` `#session-capabilities` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13412` `#version-negotiation` (changed section)
- `docs/protocol/v2/draft/session-delete.mdx:8`
- `docs/protocol/v2/draft/session-fork.mdx:10`
- `docs/protocol/v2/draft/session-list.mdx:10`
- `docs/protocol/v2/draft/session-setup.mdx:8`
- `docs/protocol/v2/draft/slash-commands.mdx:174` `#session-prompt-capabilities` (changed section)

### `docs/protocol/v2/draft/overview.mdx`

- `docs/protocol/v2/draft/initialization.mdx:6` `#client` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:6` `#agent` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:6` `#agent` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:438` `#retrying-requests` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:6` `#client` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:6` `#agent` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:6` `#agent` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:6` `#client` (changed section)
- `docs/protocol/v2/draft/transports.mdx:45` `#retrying-requests` (changed section)

### `docs/protocol/v2/draft/prompt-lifecycle.mdx`

- `docs/protocol/v2/draft/agent-plan.mdx:8` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/authentication.mdx:246` `#failures` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:45` `#cancellation` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:50` `#state-transitions` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:71` `#cancellation` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:71` `#stop-reasons` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:71` `#2-prompt-accepted` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:75` `#cancellation` (changed section)
- `docs/protocol/v2/draft/content.mdx:10` `#1-user-message` (changed section)
- `docs/protocol/v2/draft/content.mdx:11` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/content.mdx:24` `#session-notices` (changed section)
- `docs/protocol/v2/draft/elicitation.mdx:106` `#waiting-for-user-action` (changed section)
- `docs/protocol/v2/draft/elicitation.mdx:283` `#cancellation` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:36` `#session-notices` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:36` `#session-compaction` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:38` `#end-turn-token-usage-unstable` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:39` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:41` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:111` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:243` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:100` `#1-user-message` (changed section)
- `docs/protocol/v2/draft/overview.mdx:189` `#cancellation` (changed section)
- `docs/protocol/v2/draft/overview.mdx:245` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/overview.mdx:254` `#session-compaction` (changed section)
- `docs/protocol/v2/draft/overview.mdx:255` `#session-notices` (changed section)
- `docs/protocol/v2/draft/overview.mdx:257` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:259` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:288` `#retrying-a-prompt` (changed section)
- `docs/protocol/v2/draft/overview.mdx:369` `#end-turn-token-usage-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:377`
- `docs/protocol/v2/draft/schema.mdx:687` `#cancellation` (changed section)
- `docs/protocol/v2/draft/schema.mdx:694` `#cancellation` (changed section)
- `docs/protocol/v2/draft/schema.mdx:1315`
- `docs/protocol/v2/draft/schema.mdx:1323` `#1-user-message` (changed section)
- `docs/protocol/v2/draft/schema.mdx:1358` `#retrying-a-prompt` (changed section)
- `docs/protocol/v2/draft/schema.mdx:1395` `#2-prompt-accepted` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2783` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2791` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/schema.mdx:3860` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:6685` `#retrying-a-prompt` (changed section)
- `docs/protocol/v2/draft/schema.mdx:6724` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:6732` `#stop-reasons` (changed section)
- `docs/protocol/v2/draft/schema.mdx:7690` `#session-notices` (changed section)
- `docs/protocol/v2/draft/schema.mdx:9091` `#cancellation` (changed section)
- `docs/protocol/v2/draft/schema.mdx:9287` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:9403` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10460` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10690` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10721` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10732` `#stop-reasons` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10901` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10933` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11892` `#session-states` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11917` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11948` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:11959` `#stop-reasons` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12128` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12160` `#background-work` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13404` `#background-work` (changed section)
- `docs/protocol/v2/draft/security.mdx:22` `#session-directed-messages` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:119` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:135` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:57` `#prompts-during-active-work` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:57` `#retrying-a-prompt` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:188` `#background-work` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:226` `#session-compaction` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:236` `#session-notices` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:237` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:291` `#entity-ids` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:296` `#entity-ids` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:336` `#session-cursors-unstable` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:393` `#session-notices` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:426` `#session-states` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:432` `#background-work` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:476` `#cancellation` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:477` `#background-work` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:481` `#prompts-during-active-work` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:481` `#2-prompt-accepted` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:778` `#session-notices` (changed section)
- `docs/protocol/v2/draft/slash-commands.mdx:6`
- `docs/protocol/v2/draft/slash-commands.mdx:153` `#2-prompt-accepted` (changed section)
- `docs/protocol/v2/draft/slash-commands.mdx:160` `#work-boundaries-and-local-commands` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:15` `#session-directed-messages` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:75` `#background-work` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:200` `#entity-ids` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:260` `#session-directed-messages` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:317` `#session-states` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:360` `#background-work` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:364` `#session-states` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:390` `#cancellation` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:404` `#cancellation` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:413` `#cancellation` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:419` `#cancellation` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:444` `#background-work` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:491` `#session-notices` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:496` `#session-usage-updates` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:6`
- `docs/protocol/v2/draft/tool-calls.mdx:8` `#3-agent-reports-output` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:126` `#background-work` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:211` `#waiting-for-user-action` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:272` `#background-work` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:272` `#cancellation` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:330` `#cancellation` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:429` `#cancellation` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:429` `#background-work` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:591` `#background-work` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:786` `#session-directed-messages` (changed section)
- `docs/protocol/v2/draft/transports.mdx:45` `#retrying-a-prompt` (changed section)

### `docs/protocol/v2/draft/schema.mdx`

- `docs/protocol/v2/draft/authentication.mdx:157` `#authmethod` (changed section)
- `docs/protocol/v2/draft/authentication.mdx:498` `#authstatusresponse` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:39` `#errorcode` (changed section)
- `docs/protocol/v2/draft/elicitation.mdx:335` `#elicitation%2Fcreate` (changed section)
- `docs/protocol/v2/draft/overview.mdx:67` `#initialize` (changed section)
- `docs/protocol/v2/draft/overview.mdx:75` `#auth%2Flogin` (changed section)
- `docs/protocol/v2/draft/overview.mdx:82` `#auth%2Flogout` (changed section)
- `docs/protocol/v2/draft/overview.mdx:90` `#session%2Fnew` (changed section)
- `docs/protocol/v2/draft/overview.mdx:98` `#session%2Fprompt` (changed section)
- `docs/protocol/v2/draft/overview.mdx:106` `#session%2Flist` (changed section)
- `docs/protocol/v2/draft/overview.mdx:113` `#session%2Fresume` (changed section)
- `docs/protocol/v2/draft/overview.mdx:121` `#session%2Fclose` (changed section)
- `docs/protocol/v2/draft/overview.mdx:131` `#auth%2Fstatus` (changed section)
- `docs/protocol/v2/draft/overview.mdx:141` `#session%2Fset_config_option` (changed section)
- `docs/protocol/v2/draft/overview.mdx:151` `#session%2Fdelete` (changed section)
- `docs/protocol/v2/draft/overview.mdx:159` `#session%2Fset_title` (changed section)
- `docs/protocol/v2/draft/overview.mdx:167` `#tool_call%2Fcancel` (changed section)
- `docs/protocol/v2/draft/overview.mdx:175` `#terminal%2Fcancel` (changed section)
- `docs/protocol/v2/draft/overview.mdx:186` `#session%2Fcancel` (changed section)
- `docs/protocol/v2/draft/overview.mdx:202` `#session%2Frequest_permission` (changed section)
- `docs/protocol/v2/draft/overview.mdx:214` `#elicitation%2Fcreate` (changed section)
- `docs/protocol/v2/draft/overview.mdx:224` `#elicitation%2Fcomplete` (changed section)
- `docs/protocol/v2/draft/overview.mdx:233` `#auth%2Fstatus_update` (changed section)
- `docs/protocol/v2/draft/overview.mdx:242` `#session%2Fupdate` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:45` `#sessionupdate` (changed section)

### `docs/protocol/v2/draft/security.mdx`

- `docs/protocol/v2/draft/content.mdx:24` `#rendering-agent-content` (unchanged section)
- `docs/protocol/v2/draft/content.mdx:30` `#rendering-agent-content` (unchanged section)
- `docs/protocol/v2/draft/content.mdx:30` `#uris-and-remote-resources` (changed section)
- `docs/protocol/v2/draft/overview.mdx:374`

### `docs/protocol/v2/draft/session-config-options.mdx`

- `docs/protocol/v2/draft/content.mdx:22`
- `docs/protocol/v2/draft/error.mdx:72` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:331` `#setting-a-config-option` (changed section)
- `docs/protocol/v2/draft/overview.mdx:145` `#from-the-client` (changed section)
- `docs/protocol/v2/draft/overview.mdx:253` `#from-the-agent` (unchanged section)
- `docs/protocol/v2/draft/overview.mdx:366` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:35` `#from-the-agent` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:1663` `#setting-a-config-option` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13352`
- `docs/protocol/v2/draft/session-list.mdx:166` `#from-the-agent` (unchanged section)
- `docs/protocol/v2/draft/session-setup.mdx:110`
- `docs/protocol/v2/draft/session-setup.mdx:599` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v2/draft/slash-commands.mdx:44` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:252` `#from-the-agent` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:70`

### `docs/protocol/v2/draft/session-delete.mdx`

- `docs/protocol/v2/draft/error.mdx:58`
- `docs/protocol/v2/draft/extensibility.mdx:33`
- `docs/protocol/v2/draft/initialization.mdx:349`
- `docs/protocol/v2/draft/overview.mdx:153`
- `docs/protocol/v2/draft/session-list.mdx:42`
- `docs/protocol/v2/draft/session-setup.mdx:48`

### `docs/protocol/v2/draft/session-fork.mdx`

- `docs/protocol/v2/draft/initialization.mdx:371`
- `docs/protocol/v2/draft/overview.mdx:362`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:987`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1025` `#forking-at-a-cursor` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:438`

### `docs/protocol/v2/draft/session-list.mdx`

- `docs/protocol/v2/draft/error.mdx:73` `#archived-sessions-unstable` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:367` `#archived-sessions-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:108`
- `docs/protocol/v2/draft/overview.mdx:364` `#archived-sessions-unstable` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:36` `#updating-session-metadata` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:531`
- `docs/protocol/v2/draft/session-titles.mdx:8`
- `docs/protocol/v2/draft/session-titles.mdx:8` `#updating-session-metadata` (changed section)
- `docs/protocol/v2/draft/session-titles.mdx:122` `#updating-session-metadata` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:124` `#updating-session-metadata` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:385`

### `docs/protocol/v2/draft/session-setup.mdx`

- `docs/protocol/v2/draft/elicitation.mdx:298` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/error.mdx:52` `#system-prompt` (changed section)
- `docs/protocol/v2/draft/error.mdx:56` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/error.mdx:58` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:400` `#system-prompt` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:495`
- `docs/protocol/v2/draft/overview.mdx:93` `#creating-a-session` (unchanged section)
- `docs/protocol/v2/draft/overview.mdx:116` `#resuming-sessions` (changed section)
- `docs/protocol/v2/draft/overview.mdx:124` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/overview.mdx:286` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/overview.mdx:307` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/overview.mdx:317` `#resuming-sessions` (changed section)
- `docs/protocol/v2/draft/overview.mdx:376`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:10`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:41` `#replay-complete` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:49` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:229` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:325` `#session-id` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:401` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:405` `#resuming-sessions` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:411` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:474` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:789` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:926` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1017` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1335` `#initial-session-state` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1342` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:1076`
- `docs/protocol/v2/draft/schema.mdx:1082` `#creating-a-session` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:1153` `#creating-a-session` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:1532` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:7257` `#mcp-servers` (changed section)
- `docs/protocol/v2/draft/schema.mdx:8971` `#replay-complete` (changed section)
- `docs/protocol/v2/draft/schema.mdx:9970` `#session-id` (unchanged section)
- `docs/protocol/v2/draft/security.mdx:39` `#workspace-root-security` (unchanged section)
- `docs/protocol/v2/draft/security.mdx:54` `#system-prompt` (changed section)
- `docs/protocol/v2/draft/security.mdx:68` `#workspace-root-security` (unchanged section)
- `docs/protocol/v2/draft/security.mdx:70` `#security` (unchanged section)
- `docs/protocol/v2/draft/session-config-options.mdx:10` `#initial-session-state` (changed section)
- `docs/protocol/v2/draft/session-config-options.mdx:393` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/session-config-options.mdx:590` `#initial-session-state` (changed section)
- `docs/protocol/v2/draft/session-delete.mdx:95` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:69` `#session-id` (unchanged section)
- `docs/protocol/v2/draft/session-fork.mdx:71` `#working-directory` (unchanged section)
- `docs/protocol/v2/draft/session-fork.mdx:71` `#mcp-servers` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:71` `#additional-workspace-roots` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:71` `#system-prompt` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:71` `#initial-config-option-values-unstable` (unchanged section)
- `docs/protocol/v2/draft/session-fork.mdx:99` `#initial-session-state` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:103` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:105` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/session-fork.mdx:109` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:164` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:209` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:218` `#resuming-sessions` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:249` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/session-titles.mdx:76` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/slash-commands.mdx:12` `#initial-session-state` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:222` `#working-directory` (unchanged section)
- `docs/protocol/v2/draft/subagents.mdx:383` `#session-lifecycle` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:429` `#closing-active-sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:454` `#resuming-sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:467` `#child-sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:474` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/subagents.mdx:484` `#replay-contents` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:490` `#child-sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:492` `#replay-complete` (changed section)
- `docs/protocol/v2/draft/tool-calls.mdx:346` `#current-state-synchronization` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:814` `#workspace-root-security` (unchanged section)
- `docs/protocol/v2/draft/transports.mdx:43` `#session-lifecycle` (changed section)

### `docs/protocol/v2/draft/session-titles.mdx`

- `docs/protocol/v2/draft/error.mdx:60` `#errors` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:355`
- `docs/protocol/v2/draft/overview.mdx:161`
- `docs/protocol/v2/draft/schema.mdx:1789` `#setting-a-title` (changed section)
- `docs/protocol/v2/draft/schema.mdx:1819` `#setting-a-title` (changed section)
- `docs/protocol/v2/draft/schema.mdx:10439` `#checking-support` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:44`

### `docs/protocol/v2/draft/slash-commands.mdx`

- `docs/protocol/v2/draft/content.mdx:22`
- `docs/protocol/v2/draft/content.mdx:253` `#skills-unstable` (changed section)
- `docs/protocol/v2/draft/content.mdx:270` `#invoking-a-skill` (changed section)
- `docs/protocol/v2/draft/extensibility.mdx:40` `#skills-unstable` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:267` `#skills-unstable` (changed section)
- `docs/protocol/v2/draft/overview.mdx:252` `#advertising-commands` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:34`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:352` `#running-commands` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:485` `#running-commands` (changed section)
- `docs/protocol/v2/draft/security.mdx:28`
- `docs/protocol/v2/draft/session-setup.mdx:110`
- `docs/protocol/v2/draft/subagents.mdx:216`

### `docs/protocol/v2/draft/subagents.mdx`

- `docs/protocol/v2/draft/content.mdx:22`
- `docs/protocol/v2/draft/error.mdx:62`
- `docs/protocol/v2/draft/error.mdx:62` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/overview.mdx:251`
- `docs/protocol/v2/draft/overview.mdx:378`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:24`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:76` `#announcing-a-child-session` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:151` `#messages-from-a-parent-to-a-child` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:196` `#work-state` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1064` `#usage-and-cost` (unchanged section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1243` `#cancellation` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1295` `#work-state` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1473` `#cancellation` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12326` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/schema.mdx:12381`
- `docs/protocol/v2/draft/session-config-options.mdx:252` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/session-delete.mdx:96` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/session-fork.mdx:137` `#forking-the-parent-unstable` (changed section)
- `docs/protocol/v2/draft/session-list.mdx:6`
- `docs/protocol/v2/draft/session-setup.mdx:53`
- `docs/protocol/v2/draft/session-setup.mdx:53` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/session-setup.mdx:413` `#replayed-child-history` (unchanged section)
- `docs/protocol/v2/draft/session-setup.mdx:417` `#resuming` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:432` `#resuming` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:477` `#closing-the-parent` (unchanged section)
- `docs/protocol/v2/draft/session-setup.mdx:498` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:463` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:619` `#restricted-methods` (unchanged section)
- `docs/protocol/v2/draft/tool-calls.mdx:766`

### `docs/protocol/v2/draft/tool-calls.mdx`

- `docs/protocol/v2/draft/cancellation.mdx:45` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/cancellation.mdx:45` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/content.mdx:12`
- `docs/protocol/v2/draft/content.mdx:22` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/error.mdx:46` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/error.mdx:46` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/overview.mdx:169` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/overview.mdx:178` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/overview.mdx:206` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/overview.mdx:248`
- `docs/protocol/v2/draft/overview.mdx:249` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:28` `#streaming-content` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:29` `#reporting` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:30` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:31` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:188` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:194` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:195` `#status` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1173` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1204`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1471` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1471` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:1475` `#status` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2009` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2069` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2698` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/schema.mdx:2706` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/schema.mdx:5258` `#content` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12598` `#cancelling-terminals` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12920` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/schema.mdx:12949` `#content` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13122` `#following-the-agent` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13178` `#status` (changed section)
- `docs/protocol/v2/draft/schema.mdx:13234`
- `docs/protocol/v2/draft/schema.mdx:13314` `#reporting` (changed section)
- `docs/protocol/v2/draft/security.mdx:12` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/security.mdx:71` `#security` (changed section)
- `docs/protocol/v2/draft/security.mdx:72` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/security.mdx:72` `#diffs` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:226` `#display-only-terminals` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:389` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:74` `#sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:168` `#requesting-permission` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:300` `#sessions` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:378` `#cancelling-tool-calls` (changed section)
- `docs/protocol/v2/draft/subagents.mdx:378` `#display-only-terminals` (changed section)

### `docs/protocol/v2/draft/transports.mdx`

- `docs/protocol/v2/draft/overview.mdx:24` `#no-batches` (changed section)
- `docs/protocol/v2/draft/security.mdx:64` `#custom-transports` (changed section)

### `docs/rfds/auth-methods.mdx`

- `docs/protocol/v2/draft/authentication.mdx:159`

### `docs/rfds/get-auth-state.mdx`

- `docs/protocol/v2/draft/authentication.mdx:498`

### `docs/rfds/mcp-over-acp.mdx`

- `docs/protocol/v2/draft/error.mdx:76` `#binding-failures` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:464`
- `docs/protocol/v2/draft/overview.mdx:368`
- `docs/protocol/v2/draft/schema.mdx:2530` `#session-and-tool-call-attribution` (changed section)
- `docs/protocol/v2/draft/session-setup.mdx:637`
- `docs/protocol/v2/draft/subagents.mdx:143` `#session-and-tool-call-attribution` (changed section)

### `docs/rfds/proxy-chains.mdx`

- `docs/protocol/v2/draft/overview.mdx:370`
- `docs/protocol/v2/draft/schema.mdx:2844`
- `docs/protocol/v2/draft/schema.mdx:2879`
- `docs/protocol/v2/draft/schema.mdx:2928`

### `docs/rfds/quotas-and-limits.mdx`

- `docs/protocol/v2/draft/error.mdx:75` `#quota-exceeded-error` (changed section)
- `docs/protocol/v2/draft/initialization.mdx:315`
- `docs/protocol/v2/draft/overview.mdx:367`

### `docs/rfds/session-cursors.mdx`

- `docs/protocol/v2/draft/schema.mdx:4803`
- `docs/protocol/v2/draft/schema.mdx:5024`
- `docs/protocol/v2/draft/schema.mdx:5114`
- `docs/protocol/v2/draft/schema.mdx:5213`

### `docs/rfds/session-fork.mdx`

- `docs/protocol/v2/draft/overview.mdx:362`
- `docs/protocol/v2/draft/session-fork.mdx:8`

### `docs/rfds/session-options.mdx`

- `docs/protocol/v2/draft/initialization.mdx:377`
- `docs/protocol/v2/draft/overview.mdx:366`
- `docs/protocol/v2/draft/session-config-options.mdx:485`

### `docs/rfds/session-rewind.mdx`

- `docs/protocol/v2/draft/extensibility.mdx:42`
- `docs/protocol/v2/draft/initialization.mdx:279`
- `docs/protocol/v2/draft/overview.mdx:260`
- `docs/protocol/v2/draft/overview.mdx:363`
- `docs/protocol/v2/draft/prompt-lifecycle.mdx:988`
- `docs/protocol/v2/draft/schema.mdx:1600`
- `docs/protocol/v2/draft/schema.mdx:10241`
- `docs/protocol/v2/draft/schema.mdx:10276`

### `docs/rfds/speed-config-category.mdx`

- `docs/protocol/v2/draft/session-config-options.mdx:216`


## 6. Affected entries

- ACP-INIT-001: `#/$defs/InitializeResponse`: `InitializeResponse` changed
- ACP-INIT-201: `#/$defs/InitializeResponse/properties/protocolVersion`: `InitializeResponse` changed
- ACP-INIT-003: `docs/protocol/v2/draft/initialization.mdx:108` overlaps hunk `-108,1 +108,1`
- ACP-INIT-202: `docs/protocol/v2/draft/initialization.mdx:108` overlaps hunk `-108,1 +108,1`
- ACP-INIT-205: `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-INIT-206: `docs/protocol/v2/draft/initialization.mdx:108` overlaps hunk `-108,1 +108,1`
- ACP-ERROR-005: `docs/protocol/v2/draft/error.mdx:62` overlaps hunk `-62,1 +66,1`; `docs/protocol/v2/draft/initialization.mdx:90` overlaps hunk `-90,1 +90,1`
- ACP-INIT-213: `docs/protocol/v2/draft/error.mdx:62` overlaps hunk `-62,1 +66,1`
- ACP-INIT-215: `docs/protocol/v2/draft/error.mdx:62` overlaps hunk `-62,1 +66,1`
- ACP-INIT-214: `#/$defs/InitializeRequest/properties/capabilities`: `InitializeRequest` changed
- ACP-INIT-004: `#/$defs/InitializeResponse/properties/info`: `InitializeResponse` changed; `#/$defs/InitializeResponse/required`: `InitializeResponse` changed; `#/$defs/Implementation`: `Implementation` changed
- ACP-INIT-204: `#/$defs/AgentCapabilities`: `AgentCapabilities` changed; `#/$defs/SessionCapabilities`: `SessionCapabilities` changed
- ACP-SCHEMA-001: cites all of `docs/protocol/v2/draft/initialization.mdx`, which changed; `#/anyOf`: `(root)` changed
- ACP-SESSION-001: `#/$defs/NewSessionRequest/required`: `NewSessionRequest` changed; `#/$defs/NewSessionResponse/required`: `NewSessionResponse` changed
- ACP-SESSION-002: `#/$defs/SessionId`: `SessionId` changed
- ACP-PROMPT-002: `#/$defs/UpdateSessionNotification/required`: `UpdateSessionNotification` changed; `#/$defs/SessionUpdate`: `SessionUpdate` changed; `#/$defs/SubagentUpdate`: `SubagentUpdate` changed
- ACP-SUBAGENT-001: `docs/protocol/v2/draft/subagents.mdx:70-78` overlaps hunk `-73,1 +73,1`, `-76,0 +77,1`, `-78,1 +79,1`; `docs/rfds/subagents.mdx:189-193` overlaps hunk `-192,2 +191,0`; `#/$defs/SubagentUpdate`: `SubagentUpdate` changed
- ACP-SUBAGENT-002: `docs/protocol/v2/draft/tool-calls.mdx:740-742` overlaps hunk `-741,1 +776,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-003: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-004: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-005: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-006: `docs/protocol/v2/draft/schema.mdx:11603` overlaps hunk `-11603,1 +12399,1`; `docs/rfds/subagents.mdx:298-308` overlaps hunk `-303,1 +301,1`; `#/$defs/SubagentUpdate/properties/cwd`: `SubagentUpdate` changed; `#/$defs/SubagentUpdate/properties/additionalDirectories`: `SubagentUpdate` changed
- ACP-SUBAGENT-007: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-008: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-009: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `docs/protocol/v2/draft/prompt-lifecycle.mdx:133-137` overlaps hunk `-136,3 +140,3`
- ACP-SUBAGENT-011: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-012: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-013: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-014: `docs/rfds/subagents.mdx:392-419` overlaps hunk `-399,1 +397,1`
- ACP-SUBAGENT-201: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/SubagentUpdate`: `SubagentUpdate` changed
- ACP-SUBAGENT-016: `docs/protocol/v2/draft/subagents.mdx:398-402` overlaps hunk `-400,1 +404,1`; `docs/protocol/v2/draft/schema.mdx:11545` overlaps hunk `-11545,1 +12341,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/SubagentSessionCapabilities/properties/cancel`: `SubagentSessionCapabilities` changed
- ACP-SUBAGENT-017: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-018: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-019: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-202: `docs/protocol/v2/draft/subagents.mdx:405` overlaps hunk `-405,1 +409,1`; `docs/protocol/v2/draft/subagents.mdx:407` overlaps hunk `-407,1 +411,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`; `docs/rfds/subagents.mdx:1119-1131` overlaps hunk `-1126,0 +1124,4`; `docs/rfds/subagents.mdx:1482-1494` overlaps hunk `-1492,3 +1515,3`
- ACP-SUBAGENT-203: `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-SUBAGENT-204: `docs/protocol/v2/draft/subagents.mdx:405` overlaps hunk `-405,1 +409,1`; `docs/protocol/v2/draft/subagents.mdx:419` overlaps hunk `-419,2 +423,2`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-SUBAGENT-205: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-206: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1209` overlaps hunk `-1209,1 +1216,1`; `#/$defs/IdleStateUpdate/properties/stopReason`: `IdleStateUpdate` changed
- ACP-SUBAGENT-207: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1059` overlaps hunk `-1059,1 +1068,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1209` overlaps hunk `-1209,1 +1216,1`; `#/$defs/IdleStateUpdate/properties/stopReason`: `IdleStateUpdate` changed
- ACP-PROMPT-201: `#/$defs/PromptResponse/required`: `PromptResponse` changed; `#/$defs/MessageId`: `MessageId` changed
- ACP-PROMPT-203: `#/$defs/UserMessage`: `UserMessage` changed; `#/$defs/ContentChunk`: `ContentChunk` changed
- ACP-STATE-201: `docs/protocol/v2/draft/prompt-lifecycle.mdx:477-480` overlaps hunk `-479,1 +500,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1353-1355` overlaps hunk `-1354,1 +1363,1`; `#/$defs/StateUpdate`: `StateUpdate` changed
- ACP-STATE-202: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1059` overlaps hunk `-1059,1 +1068,1`
- ACP-STATE-203: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1059` overlaps hunk `-1059,1 +1068,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1078` overlaps hunk `-1078,1 +1087,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1209` overlaps hunk `-1209,1 +1216,1`; `#/$defs/IdleStateUpdate/properties/stopReason`: `IdleStateUpdate` changed; `#/$defs/IdleStateUpdate/anyOf/6`: `IdleStateUpdate` changed
- ACP-STATE-204: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1059` overlaps hunk `-1059,1 +1068,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1209` overlaps hunk `-1209,1 +1216,1`; `#/$defs/IdleStateUpdate`: `IdleStateUpdate` changed
- ACP-STATE-205: `#/$defs/RequiresActionStateUpdate`: `RequiresActionStateUpdate` changed
- ACP-STATE-206: `docs/protocol/v2/draft/prompt-lifecycle.mdx:213-214` overlaps hunk `-214,4 +218,4`; `#/$defs/IdleStateUpdate/properties/background`: `IdleStateUpdate` changed; `#/$defs/RunningStateUpdate/properties/background`: `RunningStateUpdate` changed
- ACP-STATE-207: `docs/protocol/v2/draft/prompt-lifecycle.mdx:216` overlaps hunk `-214,4 +218,4`; `#/$defs/BackgroundWork`: `BackgroundWork` changed
- ACP-STATE-208: `docs/protocol/v2/draft/prompt-lifecycle.mdx:216` overlaps hunk `-214,4 +218,4`; `#/$defs/TerminalUpdate/properties/exitStatus`: `TerminalUpdate` changed
- ACP-STATE-209: `docs/protocol/v2/draft/prompt-lifecycle.mdx:215-216` overlaps hunk `-214,4 +218,4`
- ACP-STATE-210: `docs/protocol/v2/draft/prompt-lifecycle.mdx:196` overlaps hunk `-196,1 +200,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:215` overlaps hunk `-214,4 +218,4`
- ACP-PROMPT-003: `#/$defs/PromptRequest/properties/prompt`: `PromptRequest` changed; `#/$defs/ResourceLink`: `ResourceLink` changed
- ACP-PROMPT-209: `docs/protocol/v2/draft/prompt-lifecycle.mdx:400` overlaps hunk `-400,1 +419,1`
- ACP-PROMPT-211: `docs/protocol/v2/draft/content.mdx:24` overlaps hunk `-24,1 +38,1`; `#/$defs/ContentBlock`: `ContentBlock` changed
- ACP-PROMPT-212: `docs/protocol/v2/draft/prompt-lifecycle.mdx:455` overlaps hunk `-455,1 +474,1`; `#/$defs/PromptRequest/properties/idempotencyKey`: `PromptRequest` changed
- ACP-PROMPT-215: `docs/protocol/v2/draft/prompt-lifecycle.mdx:400-404` overlaps hunk `-400,1 +419,1`, `-404,1 +423,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`
- ACP-PROMPT-218: `docs/protocol/v2/draft/prompt-lifecycle.mdx:467` overlaps hunk `-467,1 +486,3`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:471` overlaps hunk `-471,1 +492,1`
- ACP-PROMPT-220: `#/$defs/SkillReference`: `SkillReference` changed
- ACP-PROMPTCAP-001: `docs/protocol/v2/draft/initialization.mdx:386-411` overlaps hunk `-390,1 +410,1`; `#/$defs/PromptCapabilities`: `PromptCapabilities` changed; `#/$defs/ImageContent`: `ImageContent` changed
- ACP-PROMPTCAP-002: `docs/protocol/v2/draft/initialization.mdx:386-411` overlaps hunk `-390,1 +410,1`; `#/$defs/PromptCapabilities`: `PromptCapabilities` changed; `#/$defs/AudioContent`: `AudioContent` changed
- ACP-PROMPTCAP-003: `docs/protocol/v2/draft/initialization.mdx:386-411` overlaps hunk `-390,1 +410,1`; `#/$defs/PromptCapabilities`: `PromptCapabilities` changed; `#/$defs/EmbeddedResource`: `EmbeddedResource` changed
- ACP-PROMPTCAP-201: `docs/protocol/v2/draft/content.mdx:24` overlaps hunk `-24,1 +38,1`; `docs/protocol/v2/draft/initialization.mdx:386-411` overlaps hunk `-390,1 +410,1`; `#/$defs/PromptCapabilities`: `PromptCapabilities` changed; `#/$defs/PromptSkillCapabilities`: `PromptSkillCapabilities` changed; `#/$defs/ContentBlock`: `ContentBlock` changed
- ACP-PROMPTCAP-202: `#/$defs/SkillReference/properties/name`: `SkillReference` changed
- ACP-PERM-201: `docs/protocol/v2/draft/tool-calls.mdx:244-278` overlaps hunk `-249,2 +251,3`, `-254,3 +257,4`; `docs/protocol/v2/draft/tool-calls.mdx:356-374` overlaps hunk `-361,1 +366,1`, `-365,1 +370,1`, `-372,1 +377,1`; `#/$defs/RequestPermissionRequest/required`: `RequestPermissionRequest` changed; `#/$defs/RequestPermissionRequest/properties/options`: `RequestPermissionRequest` changed; `#/$defs/PermissionOption/required`: `PermissionOption` changed
- ACP-PERM-202: `#/$defs/PermissionOption/properties/optionId`: `PermissionOption` changed; `#/$defs/CommandPermissionSubject`: `CommandPermissionSubject` changed
- ACP-PERM-203: `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`
- ACP-PERM-002: `docs/protocol/v2/draft/tool-calls.mdx:346-347` overlaps hunk `-343,7 +349,6`; `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`; `#/$defs/SelectedPermissionOutcome`: `SelectedPermissionOutcome` changed
- ACP-PERM-204: `docs/protocol/v2/draft/tool-calls.mdx:348-349` overlaps hunk `-343,7 +349,6`; `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`; `#/$defs/RequestPermissionOutcome/anyOf/2`: `RequestPermissionOutcome` changed
- ACP-CLIENTCAP-003: `#/$defs/CreateElicitationRequest`: `CreateElicitationRequest` changed
- ACP-CLIENTCAP-202: `schema/v2/meta.unstable.json:29-39` overlaps hunk `-35,1 +37,2`
- ACP-CLIENTCAP-008: `docs/protocol/v2/draft/initialization.mdx:206-215` overlaps hunk `-213,1 +213,1`; `docs/protocol/v2/draft/extensibility.mdx:39` overlaps hunk `-31,14 +31,14`; `#/$defs/PromptSuggestionsUpdate`: `PromptSuggestionsUpdate` changed
- ACP-CLIENTCAP-203: `docs/protocol/v2/draft/initialization.mdx:254-261` overlaps hunk `-260,1 +260,2`; `docs/protocol/v2/draft/extensibility.mdx:40` overlaps hunk `-31,14 +31,14`; `#/$defs/Skill`: `Skill` changed
- ACP-SUGGEST-001: `#/$defs/PromptSuggestion`: `PromptSuggestion` changed
- ACP-SUGGEST-002: `#/$defs/PromptSuggestion`: `PromptSuggestion` changed
- ACP-SUGGEST-004: `docs/protocol/v2/draft/prompt-lifecycle.mdx:768` overlaps hunk `-768,1 +789,1`; `docs/protocol/v2/draft/session-setup.mdx:236` overlaps hunk `-235,2 +235,3`; `#/$defs/PromptSuggestionsUpdate`: `PromptSuggestionsUpdate` changed
- ACP-CURSOR-001: `docs/protocol/v2/draft/session-setup.mdx:341` overlaps hunk `-341,1 +340,1`; `#/$defs/CursorUpdate`: `CursorUpdate` changed
- ACP-CURSOR-002: `docs/protocol/v2/draft/prompt-lifecycle.mdx:966-975` overlaps hunk `-971,2 +995,2`; `#/$defs/CursorAnchor`: `CursorAnchor` changed
- ACP-CURSOR-003: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1017-1020` overlaps hunk `-1001,20 +1025,1`; `#/$defs/ForkSessionRequest/properties/cursorId`: `ForkSessionRequest` changed
- ACP-CURSOR-004: `docs/protocol/v2/draft/session-setup.mdx:340-341` overlaps hunk `-341,1 +340,1`
- ACP-INFO-CONCURRENT-201: `docs/protocol/v2/draft/prompt-lifecycle.mdx:400-404` overlaps hunk `-400,1 +419,1`, `-404,1 +423,1`
- ACP-INFO-BACKGROUND-202: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`
- ACP-CANCEL-001: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1460-1467` overlaps hunk `-1460,5 +1485,1`, `-1466,2 +1487,3`; `docs/protocol/v2/draft/cancellation.mdx:43-46` overlaps hunk `-43,3 +53,3`; `docs/protocol/v2/draft/schema.mdx:603-607` overlaps hunk `-603,5 +674,6`
- ACP-CANCEL-002: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1478` overlaps hunk `-1478,3 +1500,1`; `docs/protocol/v2/draft/schema.mdx:615-617` overlaps hunk `-615,4 +686,0`
- ACP-CANCEL-203: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`; `#/$defs/IdleStateUpdate/anyOf/4`: `IdleStateUpdate` changed
- ACP-CANCEL-205: `#/$defs/ClientNotification/properties/params/anyOf/0/anyOf/0`: `ClientNotification` changed; `#/$defs/CancelSessionNotification`: `CancelSessionNotification` changed
- ACP-CANCEL-206: `#/$defs/CancelSessionNotification`: `CancelSessionNotification` changed
- ACP-CANCEL-207: `#/$defs/IdleStateUpdate/anyOf/6`: `IdleStateUpdate` changed
- ACP-CANCEL-208: `docs/protocol/v2/draft/session-setup.mdx:474-480` overlaps hunk `-480,1 +481,1`
- ACP-CANCEL-209: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1426` overlaps hunk `-1426,1 +1449,3`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1460-1464` overlaps hunk `-1460,5 +1485,1`; `docs/protocol/v2/draft/cancellation.mdx:42-45` overlaps hunk `-43,3 +53,3`; `#/$defs/RequestPermissionOutcome`: `RequestPermissionOutcome` changed; `#/$defs/CancelledPermissionOutcome`: `CancelledPermissionOutcome` changed
- ACP-JSONRPC-006: `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-CANCEL-211: `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-JSONRPC-007: `docs/protocol/v2/draft/cancellation.mdx:26-29` overlaps hunk `-29,1 +39,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:404-405` overlaps hunk `-404,1 +423,1`
- ACP-CANCEL-213: `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-CANCEL-214: `docs/protocol/v2/draft/prompt-lifecycle.mdx:404` overlaps hunk `-404,1 +423,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`; `#/$defs/CancelSessionNotification`: `CancelSessionNotification` changed
- ACP-INFO-CANCEL-201: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1466-1467` overlaps hunk `-1466,2 +1487,3`; `docs/protocol/v2/draft/cancellation.mdx:45-46` overlaps hunk `-43,3 +53,3`
- ACP-TRANSPORT-001: `docs/protocol/v2/draft/transports.mdx:23` overlaps hunk `-22,3 +22,3`; `docs/protocol/v2/draft/transports.mdx:67` overlaps hunk `-67,1 +67,1`; `#/anyOf`: `(root)` changed
- ACP-JSONRPC-001: `#/$defs/AgentResponse`: `AgentResponse` changed
- ACP-JSONRPC-002: `docs/protocol/v2/draft/error.mdx:6-10` overlaps hunk `-9,1 +9,1`; `#/$defs/AgentResponse`: `AgentResponse` changed
- ACP-JSONRPC-003: `#/$defs/MessageMcpNotification`: `MessageMcpNotification` changed
- ACP-JSONRPC-202: `docs/protocol/v2/draft/overview.mdx:15-19` overlaps hunk `-17,0 +20,1`; `#/$defs/AgentRequest`: `AgentRequest` changed
- ACP-BATCH-209: `docs/protocol/v2/draft/transports.mdx:65-67` overlaps hunk `-67,1 +67,1`
- ACP-SESSION-203: `#/$defs/NewSessionRequest/properties/mcpServers`: `NewSessionRequest` changed; `#/$defs/NewSessionRequest/required`: `NewSessionRequest` changed
- ACP-SESSION-204: `#/$defs/NewSessionRequest/properties/cwd`: `NewSessionRequest` changed
- ACP-SESSION-209: `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`
- ACP-SESSION-206: `docs/protocol/v2/draft/session-setup.mdx:105` overlaps hunk `-105,1 +105,1`
- ACP-SESSION-207: `docs/protocol/v2/draft/session-setup.mdx:105` overlaps hunk `-105,1 +105,1`
- ACP-SESSION-208: `docs/protocol/v2/draft/session-setup.mdx:138` overlaps hunk `-138,1 +138,1`; `#/$defs/NewSessionResponse`: `NewSessionResponse` changed
- ACP-RESUME-001: `#/$defs/ResumeSessionRequest`: `ResumeSessionRequest` changed; `#/$defs/ResumeSessionResponse`: `ResumeSessionResponse` changed
- ACP-RESUME-202: `docs/protocol/v2/draft/session-setup.mdx:232-237` overlaps hunk `-235,2 +235,3`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:644-654` overlaps hunk `-646,2 +667,2`
- ACP-RESUME-002: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-RESUME-204: `#/$defs/PromptResponse/properties/messageId`: `PromptResponse` changed
- ACP-RESUME-205: `docs/protocol/v2/draft/subagents.mdx:463-465` overlaps hunk `-463,3 +467,3`
- ACP-RESUME-206: `#/$defs/ResumeSessionResponse`: `ResumeSessionResponse` changed
- ACP-RESUME-207: `#/$defs/ResumeSessionRequest/properties/replayFrom`: `ResumeSessionRequest` changed; `#/$defs/ReplayFrom/anyOf/1`: `ReplayFrom` changed
- ACP-RESUME-208: `#/$defs/ResumeSessionRequest/properties/replayFrom`: `ResumeSessionRequest` changed
- ACP-RESUME-209: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/UpdateSessionNotification`: `UpdateSessionNotification` changed
- ACP-RESUME-210: `docs/protocol/v2/draft/session-setup.mdx:138` overlaps hunk `-138,1 +138,1`; `#/$defs/ResumeSessionResponse`: `ResumeSessionResponse` changed
- ACP-RESUME-213: `#/$defs/BackgroundWork`: `BackgroundWork` changed
- ACP-RESUME-214: `#/$defs/SessionInfoUpdate`: `SessionInfoUpdate` changed
- ACP-RESUME-217: `docs/protocol/v2/draft/prompt-lifecycle.mdx:214` overlaps hunk `-214,4 +218,4`; `#/$defs/IdleStateUpdate/properties/background`: `IdleStateUpdate` changed
- ACP-RESUME-218: `docs/protocol/v2/draft/session-setup.mdx:379-380` overlaps hunk `-380,1 +379,1`; `#/$defs/ReplayComplete`: `ReplayComplete` changed
- ACP-RESUME-219: `#/$defs/ReplayComplete`: `ReplayComplete` changed
- ACP-RESUME-220: `docs/protocol/v2/draft/session-setup.mdx:232-236` overlaps hunk `-235,2 +235,3`; `docs/protocol/v2/draft/session-setup.mdx:239` overlaps hunk `-239,2 +239,0`; `docs/protocol/v2/draft/session-setup.mdx:384` overlaps hunk `-384,1 +383,3`
- ACP-RESUME-221: `#/$defs/ReplayComplete`: `ReplayComplete` changed
- ACP-RESUME-223: `docs/protocol/v2/draft/session-setup.mdx:412-418` overlaps hunk `-415,1 +416,1`; `docs/protocol/v2/draft/subagents.mdx:463-465` overlaps hunk `-463,3 +467,3`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/ReplayComplete`: `ReplayComplete` changed
- ACP-RESUME-224: `docs/rfds/subagents.mdx:1255-1261` overlaps hunk `-1257,3 +1258,4`; `#/$defs/BackgroundWork`: `BackgroundWork` changed
- ACP-RESUME-226: `docs/protocol/v2/draft/subagents.mdx:463-465` overlaps hunk `-463,3 +467,3`; `docs/protocol/v2/draft/session-setup.mdx:297` overlaps hunk `-297,1 +296,1`
- ACP-LIST-001: `#/$defs/ListSessionsResponse`: `ListSessionsResponse` changed
- ACP-LIST-203: `#/$defs/ListSessionsRequest/properties/cwd`: `ListSessionsRequest` changed
- ACP-LIST-205: `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`; `#/$defs/ListSessionsRequest/properties/cwd`: `ListSessionsRequest` changed
- ACP-LIST-003: `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`; `#/$defs/ListSessionsRequest/properties/cursor`: `ListSessionsRequest` changed
- ACP-LIST-004: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-LIST-207: `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`
- ACP-LIST-208: `docs/protocol/v2/draft/initialization.mdx:361-366` overlaps hunk `-361,8 +388,0`; `docs/rfds/session-set-title.mdx:156` overlaps hunk `-156,1 +155,1`; `#/$defs/SetSessionTitleResponse`: `SetSessionTitleResponse` changed
- ACP-LIST-209: `docs/protocol/v2/draft/initialization.mdx:361-366` overlaps hunk `-361,8 +388,0`; `#/$defs/SetSessionTitleResponse`: `SetSessionTitleResponse` changed
- ACP-CLOSE-001: `docs/protocol/v2/draft/session-setup.mdx:474-490` overlaps hunk `-480,1 +481,1`; `#/$defs/CloseSessionRequest`: `CloseSessionRequest` changed; `#/$defs/CloseSessionResponse`: `CloseSessionResponse` changed
- ACP-CLOSE-002: `docs/protocol/v2/draft/prompt-lifecycle.mdx:392` overlaps hunk `-392,1 +411,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1460-1463` overlaps hunk `-1460,5 +1485,1`
- ACP-CLOSE-204: `docs/protocol/v2/draft/session-setup.mdx:480` overlaps hunk `-480,1 +481,1`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:392` overlaps hunk `-392,1 +411,1`
- ACP-CLOSE-205: `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-CLOSE-206: `docs/protocol/v2/draft/session-setup.mdx:480` overlaps hunk `-480,1 +481,1`; `#/$defs/CloseSessionRequest`: `CloseSessionRequest` changed
- ACP-CLOSE-003: `docs/protocol/v2/draft/error.mdx:56` overlaps hunk `-56,1 +58,3`
- ACP-DELETE-001: `docs/protocol/v2/draft/session-delete.mdx:95` overlaps hunk `-93,3 +93,4`; `#/$defs/DeleteSessionResponse`: `DeleteSessionResponse` changed
- ACP-DELETE-002: `docs/protocol/v2/draft/error.mdx:56` overlaps hunk `-56,1 +58,3`
- ACP-DELETE-204: `docs/protocol/v2/draft/session-delete.mdx:95` overlaps hunk `-93,3 +93,4`; `docs/protocol/v2/draft/session-setup.mdx:480` overlaps hunk `-480,1 +481,1`
- ACP-DELETE-205: `docs/protocol/v2/draft/session-delete.mdx:94` overlaps hunk `-93,3 +93,4`; `docs/protocol/v2/draft/error.mdx:56` overlaps hunk `-56,1 +58,3`
- ACP-ARCHIVE-002: `#/$defs/SessionInfo/properties/archived`: `SessionInfo` changed
- ACP-ARCHIVE-003: `#/$defs/ArchiveSessionResponse`: `ArchiveSessionResponse` changed; `#/$defs/UnarchiveSessionResponse`: `UnarchiveSessionResponse` changed
- ACP-ARCHIVE-005: `#/$defs/ArchiveSessionRequest`: `ArchiveSessionRequest` changed; `#/$defs/UnarchiveSessionRequest`: `UnarchiveSessionRequest` changed
- ACP-ARCHIVE-201: `docs/protocol/v2/draft/session-list.mdx:247` overlaps hunk `-247,3 +249,3`; `docs/protocol/v2/draft/session-setup.mdx:480` overlaps hunk `-480,1 +481,1`; `#/$defs/ArchiveSessionRequest`: `ArchiveSessionRequest` changed
- ACP-ADDDIRS-001: `docs/protocol/v2/draft/session-setup.mdx:497-526` overlaps hunk `-524,1 +527,1`; `#/$defs/NewSessionRequest/properties/additionalDirectories`: `NewSessionRequest` changed
- ACP-ADDDIRS-202: `docs/protocol/v2/draft/session-setup.mdx:524` overlaps hunk `-524,1 +527,1`; `#/$defs/ResumeSessionRequest/properties/additionalDirectories`: `ResumeSessionRequest` changed
- ACP-ADDDIRS-203: `#/$defs/NewSessionRequest/properties/additionalDirectories`: `NewSessionRequest` changed
- ACP-ADDDIRS-204: `#/$defs/NewSessionRequest/properties/additionalDirectories`: `NewSessionRequest` changed
- ACP-FORK-201: `docs/protocol/v2/draft/initialization.mdx:342-346` overlaps hunk `-343,3 +371,3`; `#/$defs/ForkSessionResponse`: `ForkSessionResponse` changed; `#/$defs/ForkSessionResponse/properties/sessionId`: `ForkSessionResponse` changed; `#/$defs/SessionCapabilities/properties/fork`: `SessionCapabilities` changed
- ACP-FORK-202: `docs/rfds/session-fork.mdx:67` overlaps hunk `-66,2 +64,1`
- ACP-FORK-205: `#/$defs/ForkSessionResponse`: `ForkSessionResponse` changed
- ACP-FORK-206: `#/$defs/IdleStateUpdate/properties/background`: `IdleStateUpdate` changed
- ACP-SYSPROMPT-001: `#/$defs/SystemPromptMode/anyOf/0`: `SystemPromptMode` changed
- ACP-SYSPROMPT-202: `#/$defs/SessionSystemPromptModeCapabilities`: `SessionSystemPromptModeCapabilities` changed
- ACP-SYSPROMPT-002: `docs/protocol/v2/draft/session-setup.mdx:566` overlaps hunk `-565,2 +568,2`; `#/$defs/SystemPromptMode`: `SystemPromptMode` changed
- ACP-SYSPROMPT-003: `docs/protocol/v2/draft/session-setup.mdx:566` overlaps hunk `-565,2 +568,2`; `#/$defs/SystemPrompt/properties/content`: `SystemPrompt` changed
- ACP-MCP-201: `docs/protocol/v2/draft/session-setup.mdx:644-696` overlaps hunk `-657,1 +660,2`, `-660,1 +664,1`; `docs/protocol/v2/draft/session-setup.mdx:770-774` overlaps hunk `-774,1 +778,1`; `#/$defs/McpServerStdio`: `McpServerStdio` changed
- ACP-MCP-202: `#/$defs/McpServerHttp`: `McpServerHttp` changed
- ACP-MCP-203: `docs/protocol/v2/draft/session-setup.mdx:634` overlaps hunk `-634,1 +637,1`; `#/$defs/McpServer`: `McpServer` changed
- ACP-MCP-204: `docs/protocol/v2/draft/session-setup.mdx:774` overlaps hunk `-774,1 +778,1`; `#/$defs/NewSessionRequest/properties/mcpServers`: `NewSessionRequest` changed
- ACP-SESSION-006: `#/$defs/EnvVariable`: `EnvVariable` changed; `#/$defs/HttpHeader`: `HttpHeader` changed
- ACP-CONFIG-201: `docs/protocol/v2/draft/session-config-options.mdx:93-154` overlaps hunk `-96,1 +96,2`, `-100,1 +101,1`, `-104,1 +105,2`, `-131,2 +133,1`, `-142,1 +143,1`, `-146,1 +147,1`, `-151,2 +152,2`, `-154,1 +155,1`; `#/$defs/SessionConfigOption`: `SessionConfigOption` changed; `#/$defs/SessionConfigOptionCategory`: `SessionConfigOptionCategory` changed; `#/$defs/SessionConfigSelectOptions`: `SessionConfigSelectOptions` in $ref closure of `SessionConfigSelectGroup`, `SessionConfigSelectOption`; `#/$defs/SessionConfigSelectOption`: `SessionConfigSelectOption` changed; `#/$defs/SessionConfigSelectGroup`: `SessionConfigSelectGroup` changed; `#/$defs/SessionConfigSelectGroup/properties/options`: `SessionConfigSelectGroup` changed; `#/$defs/SessionConfigSelect`: `SessionConfigSelect` in $ref closure of `SessionConfigSelectGroup`, `SessionConfigSelectOption`
- ACP-CONFIG-002: `docs/protocol/v2/draft/session-config-options.mdx:249` overlaps hunk `-249,1 +250,3`; `docs/protocol/v2/draft/initialization.mdx:312-313` overlaps hunk `-312,2 +331,3`; `#/$defs/SetSessionConfigOptionRequest`: `SetSessionConfigOptionRequest` changed; `#/$defs/SetSessionConfigOptionResponse`: `SetSessionConfigOptionResponse` changed
- ACP-CONFIG-203: `docs/protocol/v2/draft/session-setup.mdx:138` overlaps hunk `-138,1 +138,1`; `#/$defs/ResumeSessionResponse/properties/configOptions`: `ResumeSessionResponse` changed
- ACP-CONFIG-001: `docs/protocol/v2/draft/session-config-options.mdx:125-133` overlaps hunk `-131,2 +133,1`; `#/$defs/SessionConfigSelect`: `SessionConfigSelect` in $ref closure of `SessionConfigSelectGroup`, `SessionConfigSelectOption`
- ACP-CONFIG-206: `#/$defs/ConfigOptionUpdate`: `ConfigOptionUpdate` changed
- ACP-CONFIG-207: `docs/protocol/v2/draft/session-config-options.mdx:249` overlaps hunk `-249,1 +250,3`; `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`; `#/$defs/SetSessionConfigOptionRequest`: `SetSessionConfigOptionRequest` changed
- ACP-CONFIG-208: `docs/protocol/v2/draft/session-config-options.mdx:249` overlaps hunk `-249,1 +250,3`; `docs/protocol/v2/draft/error.mdx:48` overlaps hunk `-48,1 +50,1`; `#/$defs/SetSessionConfigOptionRequest`: `SetSessionConfigOptionRequest` changed
- ACP-CONFIG-209: `docs/protocol/v2/draft/session-config-options.mdx:249` overlaps hunk `-249,1 +250,3`; `#/$defs/SetSessionConfigOptionRequest`: `SetSessionConfigOptionRequest` changed
- ACP-CONFIG-210: `docs/protocol/v2/draft/session-config-options.mdx:125-133` overlaps hunk `-131,2 +133,1`; `#/$defs/SessionConfigSelect`: `SessionConfigSelect` in $ref closure of `SessionConfigSelectGroup`, `SessionConfigSelectOption`
- ACP-CONFIG-211: `#/$defs/ConfigOptionUpdate`: `ConfigOptionUpdate` changed
- ACP-CONFIG-212: `#/$defs/ConfigOptionUpdate`: `ConfigOptionUpdate` changed
- ACP-OPTIONS-001: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`; `docs/protocol/v2/draft/session-config-options.mdx:486-512` overlaps hunk `-505,2 +508,3`; `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed; `#/$defs/SessionOptionsResponse`: `SessionOptionsResponse` changed
- ACP-OPTIONS-002: `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed
- ACP-OPTIONS-003: `docs/protocol/v2/draft/error.mdx:66-70` overlaps hunk `-67,0 +72,1`, `-69,1 +73,0`; `#/$defs/SessionOptionsRequest/properties/sessionId`: `SessionOptionsRequest` changed
- ACP-OPTIONS-009: `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed
- ACP-OPTIONS-004: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`; `docs/protocol/v2/draft/session-config-options.mdx:555` overlaps hunk `-555,1 +559,3`; `#/$defs/InitialSessionConfigOption`: `InitialSessionConfigOption` changed; `#/$defs/NewSessionRequest/properties/configOptions`: `NewSessionRequest` changed
- ACP-OPTIONS-005: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`; `docs/protocol/v2/draft/session-config-options.mdx:555` overlaps hunk `-555,1 +559,3`; `#/$defs/NewSessionRequest/properties/configOptions`: `NewSessionRequest` changed
- ACP-OPTIONS-006: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`; `docs/protocol/v2/draft/session-config-options.mdx:555` overlaps hunk `-555,1 +559,3`; `#/$defs/InitialSessionConfigOption`: `InitialSessionConfigOption` changed
- ACP-OPTIONS-008: `docs/protocol/v2/draft/session-setup.mdx:100-103` overlaps hunk `-103,1 +103,1`; `docs/protocol/v2/draft/session-setup.mdx:105` overlaps hunk `-105,1 +105,1`
- ACP-OPTIONS-010: `docs/protocol/v2/draft/session-config-options.mdx:555` overlaps hunk `-555,1 +559,3`; `docs/protocol/v2/draft/session-config-options.mdx:572` overlaps hunk `-572,1 +578,1`
- ACP-OPTIONS-011: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`
- ACP-OPTIONS-201: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`; `#/$defs/InitialSessionConfigOption`: `InitialSessionConfigOption` changed
- ACP-COMMANDS-201: `docs/protocol/v2/draft/slash-commands.mdx:37-43` overlaps hunk `-39,2 +39,1`, `-43,1 +42,1`; `docs/protocol/v2/draft/slash-commands.mdx:91-113` overlaps hunk `-101,2 +100,3`, `-106,1 +106,1`, `-113,1 +113,1`; `docs/protocol/v2/draft/slash-commands.mdx:186-192` overlaps hunk `-187,5 +188,5`; `#/$defs/AvailableCommand`: `AvailableCommand` changed; `#/$defs/Command`: `Command` changed; `#/$defs/Skill`: `Skill` changed; `#/$defs/AvailableCommandsUpdate`: `AvailableCommandsUpdate` changed
- ACP-COMMANDS-202: `#/$defs/Skill`: `Skill` changed; `#/$defs/PromptSkillCapabilities`: `PromptSkillCapabilities` changed
- ACP-AUTH-001: `docs/protocol/v2/draft/authentication.mdx:51` overlaps hunk `-51,2 +53,2`; `#/$defs/AuthMethod`: `AuthMethod` changed
- ACP-AUTH-002: `#/$defs/AuthMethodTerminal`: `AuthMethodTerminal` changed; `#/$defs/ClientAuthCapabilities`: `ClientAuthCapabilities` changed; `#/$defs/TerminalAuthCapabilities`: `TerminalAuthCapabilities` changed
- ACP-AUTH-004: `docs/protocol/v2/draft/authentication.mdx:51-52` overlaps hunk `-51,2 +53,2`; `docs/protocol/v2/draft/authentication.mdx:247-249` overlaps hunk `-248,1 +251,1`; `#/$defs/LogoutAuthRequest`: `LogoutAuthRequest` changed; `#/$defs/LogoutAuthResponse`: `LogoutAuthResponse` changed; `#/$defs/AgentAuthCapabilities`: `AgentAuthCapabilities` changed
- ACP-AUTH-003: `docs/protocol/v2/draft/authentication.mdx:51-53` overlaps hunk `-51,2 +53,2`; `#/$defs/LoginAuthRequest/required`: `LoginAuthRequest` changed; `#/$defs/LoginAuthResponse`: `LoginAuthResponse` changed
- ACP-AUTH-005: `docs/protocol/v2/draft/schema.mdx:990` overlaps hunk `-990,1 +1074,1`; `docs/protocol/v2/draft/authentication.mdx:193` overlaps hunk `-193,3 +197,3`
- ACP-AUTH-206: `docs/protocol/v2/draft/authentication.mdx:87-89` overlaps hunk `-89,1 +91,1`; `#/$defs/AuthMethod`: `AuthMethod` changed
- ACP-AUTH-006: `docs/protocol/v2/draft/authentication.mdx:203-205` overlaps hunk `-204,2 +208,2`; `#/$defs/AuthMethodTerminal/properties/env`: `AuthMethodTerminal` changed; `#/$defs/EnvVariable`: `EnvVariable` changed
- ACP-AUTH-208: `#/$defs/LoginAuthRequest`: `LoginAuthRequest` changed
- ACP-AUTH-007: `docs/protocol/v2/draft/schema.mdx:143-144` overlaps hunk `-143,2 +145,1`; `docs/protocol/v2/draft/initialization.mdx:288-292` overlaps hunk `-289,4 +301,4`; `docs/protocol/v2/draft/authentication.mdx:193` overlaps hunk `-193,3 +197,3`; cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AuthStatusRequest`: `AuthStatusRequest` changed; `#/$defs/AuthStatusResponse`: `AuthStatusResponse` changed; `#/$defs/AgentAuthCapabilities/properties/status`: `AgentAuthCapabilities` changed
- ACP-AUTH-008: `#/$defs/AuthState`: `AuthState` changed
- ACP-AUTH-211: `#/$defs/LogoutAuthResponse`: `LogoutAuthResponse` changed
- ACP-PATCH-201: `#/$defs/ContentChunk`: `ContentChunk` changed; `#/$defs/UserMessage`: `UserMessage` changed; `#/$defs/AgentMessage`: `AgentMessage` changed; `#/$defs/AgentThought`: `AgentThought` changed
- ACP-PATCH-203: `docs/protocol/v2/draft/prompt-lifecycle.mdx:384` overlaps hunk `-384,1 +401,3`
- ACP-PATCH-204: `#/$defs/ToolCallUpdate`: `ToolCallUpdate` changed; `#/$defs/ToolCallContentChunk`: `ToolCallContentChunk` changed; `#/$defs/TerminalOutput`: `TerminalOutput` changed; `#/$defs/TerminalExitStatus`: `TerminalExitStatus` changed
- ACP-PATCH-205: `#/$defs/PlanUpdateContent`: `PlanUpdateContent` changed
- ACP-PLAN-003: `docs/protocol/v2/draft/agent-plan.mdx:104-109` overlaps hunk `-109,3 +99,1`; cites changed RFD `docs/rfds/plan-operations.mdx` (cited lines untouched); `#/$defs/PlanMarkdown/properties/path`: `PlanMarkdown` changed
- ACP-PATCH-208: `docs/protocol/v2/draft/tool-calls.mdx:41-54` overlaps hunk `-42,1 +42,2`
- ACP-PATCH-210: `docs/protocol/v2/draft/tool-calls.mdx:102-108` overlaps hunk `-108,1 +109,1`; `docs/protocol/v2/draft/tool-calls.mdx:421` overlaps hunk `-421,1 +427,1`; `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`
- ACP-PATCH-211: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1271` overlaps hunk `-1271,1 +1278,1`; `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`
- ACP-PATCH-212: `docs/protocol/v2/draft/tool-calls.mdx:600` overlaps hunk `-600,1 +604,13`; `#/$defs/ToolCallCapabilities`: `ToolCallCapabilities` changed; `#/$defs/TerminalCapabilities`: `TerminalCapabilities` changed
- ACP-PATCH-213: `docs/protocol/v2/draft/tool-calls.mdx:615` overlaps hunk `-615,1 +631,1`; `#/$defs/DiffChange`: `DiffChange` changed
- ACP-PATCH-214: `docs/protocol/v2/draft/tool-calls.mdx:615-617` overlaps hunk `-615,1 +631,1`; `#/$defs/DiffPatch`: `DiffPatch` changed
- ACP-PATCH-215: `#/$defs/DiffPatch`: `DiffPatch` changed
- ACP-PATCH-216: `docs/protocol/v2/draft/tool-calls.mdx:578-579` overlaps hunk `-576,4 +582,2`
- ACP-TOOLCANCEL-201: `docs/protocol/v2/draft/tool-calls.mdx:458` overlaps hunk `-458,1 +464,1`; `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed; `#/$defs/CancelToolCallResponse`: `CancelToolCallResponse` changed
- ACP-TOOLCANCEL-202: `docs/protocol/v2/draft/tool-calls.mdx:423` overlaps hunk `-423,1 +429,1`; `docs/protocol/v2/draft/tool-calls.mdx:458` overlaps hunk `-458,1 +464,1`; `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TOOLCANCEL-204: `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TOOLCANCEL-206: `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TOOLCANCEL-208: `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TOOLCANCEL-210: `docs/protocol/v2/draft/tool-calls.mdx:458-459` overlaps hunk `-458,1 +464,1`; `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TOOLCANCEL-203: `docs/protocol/v2/draft/tool-calls.mdx:456-458` overlaps hunk `-458,1 +464,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/CancelToolCallRequest`: `CancelToolCallRequest` changed
- ACP-TERMCANCEL-201: `docs/protocol/v2/draft/tool-calls.mdx:600-604` overlaps hunk `-600,1 +604,13`; `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed; `#/$defs/CancelTerminalResponse`: `CancelTerminalResponse` changed
- ACP-TERMCANCEL-202: `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-TERMCANCEL-204: `docs/protocol/v2/draft/tool-calls.mdx:600` overlaps hunk `-600,1 +604,13`; `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-TERMCANCEL-206: `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-TERMCANCEL-208: `docs/protocol/v2/draft/tool-calls.mdx:600` overlaps hunk `-600,1 +604,13`; `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-TERMCANCEL-210: `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-TERMCANCEL-203: `docs/protocol/v2/draft/tool-calls.mdx:600-604` overlaps hunk `-600,1 +604,13`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/CancelTerminalRequest`: `CancelTerminalRequest` changed
- ACP-ENUM-201: `docs/protocol/v2/draft/tool-calls.mdx:372` overlaps hunk `-372,1 +377,1`; `docs/protocol/v2/draft/slash-commands.mdx:113` overlaps hunk `-113,1 +113,1`; `#/$defs/BackgroundWork`: `BackgroundWork` changed; `#/$defs/CursorAnchor`: `CursorAnchor` changed; `#/$defs/PermissionOptionKind`: `PermissionOptionKind` changed; `#/$defs/RequestPermissionSubject`: `RequestPermissionSubject` changed
- ACP-ENUM-203: `#/$defs/RequestPermissionOutcome/anyOf/2`: `RequestPermissionOutcome` changed
- ACP-ENUM-204: `#/$defs/EmbeddedResourceResource`: `EmbeddedResourceResource` in $ref closure of `BlobResourceContents`, `TextResourceContents`
- ACP-META-001: `docs/protocol/v2/draft/extensibility.mdx:77` overlaps hunk `-77,1 +77,1`; `docs/protocol/v2/draft/extensibility.mdx:100-105` overlaps hunk `-100,1 +100,1`
- ACP-META-201: `#/$defs/UpdateSessionNotification/properties/_meta`: `UpdateSessionNotification` changed
- ACP-META-202: `docs/protocol/v2/draft/extensibility.mdx:77` overlaps hunk `-77,1 +77,1`; `#/$defs/PromptRequest/properties/_meta`: `PromptRequest` changed
- ACP-META-203: `docs/protocol/v2/draft/extensibility.mdx:100-103` overlaps hunk `-100,1 +100,1`; `docs/protocol/v2/draft/extensibility.mdx:111-118` overlaps hunk `-111,1 +111,1`
- ACP-ERROR-001: `docs/protocol/v2/draft/error.mdx:6-10` overlaps hunk `-9,1 +9,1`; `#/$defs/Error`: `Error` changed
- ACP-ERROR-003: `docs/protocol/v2/draft/error.mdx:54-56` overlaps hunk `-56,1 +58,3`; `docs/protocol/v2/draft/session-setup.mdx:48-52` overlaps hunk `-48,1 +48,1`; `#/$defs/SessionNotFoundErrorData`: `SessionNotFoundErrorData` changed
- ACP-ERROR-004: `docs/protocol/v2/draft/error.mdx:54-56` overlaps hunk `-56,1 +58,3`; `docs/protocol/v2/draft/session-setup.mdx:48-52` overlaps hunk `-48,1 +48,1`; `#/$defs/SessionNotFoundErrorData`: `SessionNotFoundErrorData` changed
- ACP-ERROR-006: `docs/protocol/v2/draft/session-config-options.mdx:482` overlaps hunk `-482,1 +485,1`
- ACP-ERROR-008: `docs/protocol/v2/draft/error.mdx:38` overlaps hunk `-38,1 +38,1`; `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-ERROR-204: `docs/protocol/v2/draft/transports.mdx:24` overlaps hunk `-22,3 +22,3`; `#/$defs/AgentResponse`: `AgentResponse` changed
- ACP-STDERR-001: `docs/protocol/v2/draft/transports.mdx:22` overlaps hunk `-22,3 +22,3`
- ACP-INFO-PARSE-001: `docs/protocol/v2/draft/transports.mdx:24` overlaps hunk `-22,3 +22,3`
- ACP-INFO-INVALIDREQ-001: `docs/protocol/v2/draft/transports.mdx:24` overlaps hunk `-22,3 +22,3`
- ledger `Held prompts are inserted in the order they were received.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:400` overlaps hunk `-400,1 +419,1`
- ledger `When the Agent knows a tool call's work continues after the call returns control to the model, it keeps that tool call non-final and lists it (SHOULD), and it does not list housekeeping it starts on its own (SHOULD NOT).`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:196` overlaps hunk `-196,1 +200,1`
- ledger `When the Agent knows finished work starts follow-up foreground work, it reports `running` no later than the snapshot that removes the item (SHOULD).`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:217` overlaps hunk `-214,4 +218,4`
- ledger `The Agent does not reuse an entity ID for a different entity of the same type within a session, including the `messageId` of session-directed messages (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `A retry of a recorded `idempotencyKey` starts no second round of work for the message; whether it continues work that stopped before it finished is up to the Agent.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:455` overlaps hunk `-455,1 +474,1`
- ledger `Agents SHOULD store the idempotency key in the same step as the message, for example as part of the message's ID.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:469` overlaps hunk `-469,1 +490,1`
- ledger `With a cursor the Agent issued, `session/fork` does not act at a different position: the new session's history is the source session's history before the cursor.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1001-1002` overlaps hunk `-1001,20 +1025,1`
- ledger `A request other than `initialize` that is sent while `initialize` is in flight (sent, not yet answered) is rejected with `-32600`.`: `docs/protocol/v2/draft/initialization.mdx:90` overlaps hunk `-90,1 +90,1`
- ledger `When the connection ends, an agent treats the requests it sent that have no response as failed.`: `docs/protocol/v2/draft/transports.mdx:45` overlaps hunk `-45,1 +45,1`
- ledger `At the end of the connection (stdin EOF), the agent's sessions stop being active.`: `docs/protocol/v2/draft/session-setup.mdx:57` overlaps hunk `-57,1 +57,1`
- ledger `Agents SHOULD support stdio whenever possible, and an agent that implements a custom transport MUST preserve the JSON-RPC message format, message order and lifecycle requirements.`: `docs/protocol/v2/draft/transports.mdx:10` overlaps hunk `-10,1 +10,1`; `docs/protocol/v2/draft/transports.mdx:71` overlaps hunk `-71,1 +71,1`
- ledger `Implementations MUST NOT infer peer support from their own schema selection, generated types or local feature flags, and senders of informational additions MUST NOT depend on feature-specific presentation, acknowledgement or action.`: `docs/protocol/v2/draft/extensibility.mdx:16-19` overlaps hunk `-16,1 +16,1`; `docs/protocol/v2/draft/extensibility.mdx:26` overlaps hunk `-26,1 +26,1`
- ledger `A malformed value for a discriminator the receiver recognizes MUST NOT be treated as an unknown variant.`: `docs/protocol/v2/draft/extensibility.mdx:162` overlaps hunk `-162,1 +162,1`
- ledger `Receivers MUST treat an unrecognized error code as a generic failure.`: `docs/protocol/v2/draft/error.mdx:38` overlaps hunk `-38,1 +38,1`
- ledger `Calling `auth/status` MUST NOT modify any agent state.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `docs/protocol/v2/draft/schema.mdx:144` overlaps hunk `-143,2 +145,1`
- ledger `An agent that supports `auth/status` SHOULD advertise `auth.status` in `agentCapabilities`.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `Agents SHOULD list the accounts and credentials they have configured in `auth/status` `accounts`, and SHOULD mark the ones in effect with `active: true`.`: `docs/rfds/get-auth-state.mdx:309` overlaps hunk `-309,1 +309,1`
- ledger ``auth/status` `accounts` MUST NOT include secrets.`: `docs/rfds/get-auth-state.mdx:309` overlaps hunk `-309,1 +309,1`
- ledger `An `AuthAccount` `description` MUST NOT contain credentials.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AuthAccount/properties/description`: `AuthAccount` changed
- ledger `Agents SHOULD keep `auth/status` fast, answering `unknown` and sending `auth/status_update` later rather than blocking, and SHOULD return `unknown` rather than guess.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `Agents that advertise `auth.status` SHOULD send `auth/status_update` when their status changes (including after `auth/login` or `auth/logout`), and only when it differs from the last one sent on the connection.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AuthStatusUpdateNotification`: `AuthStatusUpdateNotification` changed
- ledger `Exactly one of `sessionId` or `requestId` is present in an elicitation request, a `requestId` names a pending Client-to-Agent request on the same connection, and the Agent cancels pending request-scoped elicitations before it responds to that request.`: `docs/protocol/v2/draft/elicitation.mdx:67-74` overlaps hunk `-68,1 +78,6`, `-70,5 +85,10`
- ledger `Form mode MUST NOT request secrets and sensitive interactions use URL mode without falling back to form, credentials obtained through URL mode never travel over ACP or sit in the URL, and URL completion is bound to the user and connection that started it.`: `docs/protocol/v2/draft/elicitation.mdx:271` overlaps hunk `-271,1 +333,1`
- ledger `Agents SHOULD preserve the IDs of the other replayed entities (agent and thought message IDs, `toolCallId`, `terminalId`, `planId`, `compactionId`) across replay when possible.`: `docs/protocol/v2/draft/session-setup.mdx:297` overlaps hunk `-297,1 +296,1`
- ledger `Closing, deleting or archiving an active session frees its resources, and closing also stops the session's background work and its child sessions, at any depth.`: `docs/protocol/v2/draft/session-delete.mdx:95` overlaps hunk `-93,3 +93,4`; `docs/protocol/v2/draft/session-list.mdx:247` overlaps hunk `-247,3 +249,3`
- ledger ``append` SHOULD get system-level precedence, `override` replaces the agent's default instructions without changing tools, MCP servers, permissions or configuration, and a changed `systemPrompt` on `session/resume` or `session/fork` SHOULD be applied.`: `docs/protocol/v2/draft/session-setup.mdx:565` overlaps hunk `-565,2 +568,2`
- ledger ``session/unarchive` never loads or resumes a session.`: `docs/protocol/v2/draft/session-list.mdx:248` overlaps hunk `-247,3 +249,3`
- ledger `Archive state persists across connections and restarts, and closing, loading or resuming a session does not change it.`: `docs/protocol/v2/draft/session-list.mdx:249` overlaps hunk `-247,3 +249,3`
- ledger `An Agent that has a shorter description of a skill meant for users SHOULD send that one as the entry's `description`.`: `docs/protocol/v2/draft/slash-commands.mdx:194-197` overlaps hunk `-195,3 +196,4`
- ledger `An Agent treats each `skill` block as the user explicitly invoking that skill for the prompt, and reports the block as part of the inserted user message in `user_message` and in replay.`: `docs/protocol/v2/draft/slash-commands.mdx:254` overlaps hunk `-254,1 +256,1`
- ledger `Every config option's `currentValue` is the value the agent uses, and agents MUST be able to operate with it even if the client does not support, display or recognize the option.`: `docs/protocol/v2/draft/session-config-options.mdx:237` overlaps hunk `-237,1 +238,1`
- ledger `The agent applies initial config option entries in list order, each checked against the option set as it stands at that point, on top of a restored session's configuration or the fork's starting configuration, and on `session/resume` before it replays history and before it responds.`: `docs/protocol/v2/draft/session-config-options.mdx:572` overlaps hunk `-572,1 +578,1`
- ledger `An icon `src` an agent emits MUST be an `https:` or `data:` URI.`: `#/$defs/Icon/properties/src`: `Icon` changed
- ledger `An agent serving more than one user SHOULD scope `session/list`, every request that names a session, permission requests and elicitations to the user that owns the session, treating another user's session as nonexistent.`: `docs/protocol/v2/draft/security.mdx:59` overlaps hunk `-59,1 +60,1`
- ledger `An agent serving more than one user SHOULD authorize `cwd`, `additionalDirectories` and `mcpServers` against the requesting user, and SHOULD NOT launch stdio MCP servers that user is not permitted to run.`: `docs/protocol/v2/draft/security.mdx:59` overlaps hunk `-59,1 +60,1`
- ledger `Agents SHOULD NOT give a permission option a `name` that contradicts its `kind`.`: `docs/protocol/v2/draft/tool-calls.mdx:385` overlaps hunk `-385,1 +391,1`
- ledger `An Agent that sends new `content` on a `tool_call_update` includes the session references again, because `content` replaces the whole array, and when a tool addresses a session by a name or another handle it adds a reference only if it can resolve the handle to a known session, without guessing.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Cancelling a terminal stops the process but does not release it: its output remains available for display and replay, and it does not change the foreground state or the status of any tool call that references it.`: `docs/protocol/v2/draft/tool-calls.mdx:606` overlaps hunk `-606,1 +622,1`
- ledger `On internal cancellation (the LLM context limit is reached, an internal timeout fires, resources run out), the executing party SHOULD send the same response it would send for `$/cancel_request`.`: `docs/protocol/v2/draft/cancellation.mdx:58` overlaps hunk `-58,1 +68,1`
- ledger `After cancellation completes, or once the work has ended, Agents SHOULD ignore late responses and URL completions rather than use them to resume the work.`: `docs/protocol/v2/draft/cancellation.mdx:43` overlaps hunk `-43,3 +53,3`
- ledger ``session/cancel` does not cover work in the latest `background` list or its permission requests, which keep running, and the Agent MAY stop background activity it does not list.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1446` overlaps hunk `-1446,1 +1471,1`
- ledger `An Agent reports a child directory that differs from the parent's before it sends child traffic that depends on it (MUST), and does not expose a child whose directories it cannot determine as sharing the parent's workspace (SHOULD NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents report the narrowest directories a child needs (SHOULD), send current directory values after reconnecting when they differ (SHOULD), and report a new value or `null` when a child's directory no longer exists (MUST).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent does not guess a child's parentage, and does not temporarily announce a nested child under the root, whether live or when a replay cannot reconstruct the association truthfully (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent that keeps an operation unexposed does not later move an already-issued interaction to a different session, and once a child is exposed its new interactions use the child's session ID rather than falling back to the root (MUST NOT / MUST).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `After announcing a child the Agent sends its events automatically, without waiting for another Client request, and with no `session/attach`, `session/subscribe` or per-child opt-in.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent reports each side of a session-directed message only when it can observe that side, and does not manufacture an incoming entry from an outgoing one.`: `docs/protocol/v2/draft/prompt-lifecycle.mdx:137-139` overlaps hunk `-136,3 +140,3`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When the Agent can no longer observe a child's foreground work, including when it stops tracking a child that may still be working, it reports the `unknown` state as a `state_update` on the child's own stream, mirrored on the parent association (MUST), and not merely because the child has been quiet; it does not invent a final status for the child's unfinished tool calls, terminals or `background` list (MUST NOT), and sends new `capabilities` if one is no longer available.`: `docs/protocol/v2/draft/subagents.mdx:360` overlaps hunk `-360,1 +364,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/UnknownStateUpdate`: `UnknownStateUpdate` changed
- ledger `Closing a parent session stops the work of all its descendants, background children included, and frees their active resources, without requiring a final update for each child.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `A late response still resolves its original request, but the Agent does not use it to restart cancelled or otherwise abandoned work, or to authorize a new assignment to the same child (MUST NOT).`: `docs/protocol/v2/draft/subagents.mdx:420` overlaps hunk `-419,2 +423,2`; `docs/rfds/subagents.mdx:1198-1200` overlaps hunk `-1198,5 +1199,5`
- ledger `Replay (v2 `session/resume` with history) does not reissue recorded permission, elicitation or other Agent-to-Client requests (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When replaying a recorded directed message the Agent does not invent either participant ID, and does not reinterpret its content as an ordinary message to or from the human user (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `The Agent does not manufacture a failure, cancellation or permanent orphan outcome for a child solely because the persisted history lacks a final update or a runtime could not be restored (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent does not report an outgoing view of a session-directed message for a send it knows failed before the message left the sender (SHOULD NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents supply each `senderMessageId` / `recipientMessageId` reference once they know it (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents retain or reconstruct child identity, associations and ACP-visible conversation data where practical (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger ``session/status` answers an unknown session with `-32002` and the requested `sessionId` in `data`, reports an archived session as `saved`, and MUST NOT have side effects.`: `#/$defs/SessionStatusRequest`: `SessionStatusRequest` changed
- ledger `After a successful `session/set_title` the agent SHOULD NOT replace the title with one it generates automatically, and SHOULD discard a title it was generating; a session that does not exist gets `-32002` and a title the agent rejects gets `-32602`.`: `docs/protocol/v2/draft/error.mdx:69` overlaps hunk `-69,1 +73,0`; cites changed RFD `docs/rfds/session-set-title.mdx` (cited lines untouched); `#/$defs/SetSessionTitleRequest`: `SetSessionTitleRequest` changed
- ledger `Agents receive `initialize` and are terminal; only a conductor sends `proxy/initialize`, and `proxy/successor` is exchanged only between a conductor and its proxies.`: `docs/protocol/v2/draft/overview.mdx:269` overlaps hunk `-257,13 +359,12`; cites changed RFD `docs/rfds/proxy-chains.mdx` (cited lines untouched); `#/$defs/ProxyRequest`: `ProxyRequest` in $ref closure of `ClientAuthCapabilities`, `ClientCapabilities`, `ClientSessionCapabilities`, `CommandsCapabilities`, `CommandsSkillCapabilities`, `ElicitationCapabilities`, `ElicitationFormCapabilities`, `ElicitationUrlCapabilities` and 10 more
- ledger `Agents SHOULD NOT return provider `headers` from `providers/list`.`: `#/$defs/ProviderInfo`: `ProviderInfo` changed

## 7. RFD stages

Stage = nearest stage group in `docs/docs.json` (Draft, Active, Preview, Completed), read at base and at target. Tracked = Preview at target (all RFDs); Completed RFDs are never tracked.

Full RFD audit marker (`rfd_audit` in the spec map): `3ea94133bb4e7cfdb1105df75660ff83e66acf62`.

Tracked at target:

- `docs/rfds/session-options.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/background-work.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/client-filesystem-terminal-capabilities.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/diff-file-states.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/enum-variant-extension.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/idempotency-keys.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/message-updates.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/meta-patches.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/overview.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/permission-requests.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/plan-variants.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/prompt.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/required-session-methods.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/session-replay-complete.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/session-resume-replay.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/terminal-output.mdx` (Preview; changed, moved from Draft)
- `docs/rfds/v2/tool-call-updates.mdx` (Preview; changed, moved from Draft)

Stage moves (base -> target):

- `docs/rfds/get-auth-state.mdx`: Draft -> Completed
- `docs/rfds/plan-operations.mdx`: Preview -> Completed
- `docs/rfds/quotas-and-limits.mdx`: not listed -> Draft
- `docs/rfds/session-options.mdx`: Draft -> Preview
- `docs/rfds/session-rewind.mdx`: not listed -> Draft
- `docs/rfds/session-set-title.mdx`: Draft -> Completed
- `docs/rfds/speed-config-category.mdx`: Draft -> Completed
- `docs/rfds/subagents.mdx`: Preview -> Completed
- `docs/rfds/token-usage.mdx`: not listed -> Draft
- `docs/rfds/v2/background-work.mdx`: Draft -> Preview
- `docs/rfds/v2/client-filesystem-terminal-capabilities.mdx`: Draft -> Preview
- `docs/rfds/v2/diff-file-states.mdx`: Draft -> Preview
- `docs/rfds/v2/enum-variant-extension.mdx`: Draft -> Preview
- `docs/rfds/v2/idempotency-keys.mdx`: Draft -> Preview
- `docs/rfds/v2/message-updates.mdx`: Draft -> Preview
- `docs/rfds/v2/meta-patches.mdx`: Draft -> Preview
- `docs/rfds/v2/overview.mdx`: Draft -> Preview
- `docs/rfds/v2/permission-requests.mdx`: Draft -> Preview
- `docs/rfds/v2/plan-variants.mdx`: Draft -> Preview
- `docs/rfds/v2/prompt.mdx`: Draft -> Preview
- `docs/rfds/v2/required-session-methods.mdx`: Draft -> Preview
- `docs/rfds/v2/session-replay-complete.mdx`: Draft -> Preview
- `docs/rfds/v2/session-resume-replay.mdx`: Draft -> Preview
- `docs/rfds/v2/terminal-output.mdx`: Draft -> Preview
- `docs/rfds/v2/tool-call-updates.mdx`: Draft -> Preview
- `docs/rfds/end-turn-token-usage.mdx`: Draft -> not listed

## Summary

- Changed files: 65 (22 draft docs, 6 schema files, 37 RFDs); doc hunks: 1209.
- `$defs`: 16 added, 0 removed, 244 changed; closure: 9.
- Links into changed docs: 826.
- Tracked RFDs: 17 (17 changed); stage moves: 26.
- Affected entries: 245 requirements, 60 ledger entries.
- Core hit: **yes, escalate** (`docs/protocol/v2/draft/prompt-lifecycle.mdx` > `(intro)`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Session updates > (intro)`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Session updates > Entity IDs`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Foreground and background work`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Prompt lifecycle > (intro)`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `1. User message`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `2. Prompt accepted`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `3. Agent reports output > (intro)`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `3. Agent reports output > Message IDs`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `4. Report completion > (intro)`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `5. Tool invocation and status reporting`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Stop reasons`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Failures`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Session states`; `docs/protocol/v2/draft/prompt-lifecycle.mdx` > `Cancellation`; `docs/protocol/v2/draft/extensibility.mdx`; `docs/protocol/v2/draft/initialization.mdx`; `docs/protocol/v2/draft/session-setup.mdx` > `Session lifecycle`; `docs/protocol/v2/draft/session-setup.mdx` > `Initial session state`; `docs/protocol/v2/draft/session-setup.mdx` > `Resuming sessions`; `docs/protocol/v2/draft/session-setup.mdx` > `Closing active sessions`; `docs/protocol/v2/draft/error.mdx`; `docs/protocol/v2/draft/cancellation.mdx`; `docs/protocol/v2/draft/content.mdx`; `docs/protocol/v2/draft/overview.mdx` > `Communication Model`; `docs/protocol/v2/draft/transports.mdx`; `$defs/ErrorCode`; `$defs/Error`; `$defs/SessionUpdate`; `$defs/ContentBlock`; `$defs/AgentCapabilities`; `$defs/ClientCapabilities`)
````
