# v1 spec change inventory: 3ea94133 -> 6cfd016a

**Sources checked:** `agent-client-protocol` (spec) at `6cfd016aa671d049c7ae35a0354f09b68168050c` (main HEAD, 2026-12-11, `git pull --ff-only`: already up to date; 228 commits since base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`). TCK repo at branch `spec-update-6cfd016`: `docs/spec-updates.md`, `spec-tracker/maps/v1.toml`, `src/tck/v1/requirements.py`, `src/tck/v1/schema/VENDORED.md`. Reference SDKs not consulted (inventory only).
**Confidence:** high for the inventory (tool output reproduced verbatim, cross-checked with `git diff` and `docs/docs.json`); medium for the "editorial vs substantive" labels on individual hunks, which are my reading and should be confirmed by the per-doc impact researchers.

## Answer

`spec-impact` ran cleanly (exit 0, empty stderr). It reports 62 changed files (19 v1 draft docs, 6 `schema/v1/` files, 37 RFDs), 382 doc hunks, 15 added / 0 removed / 70 changed `$defs`, 85 requirement rows and 37 ledger entries with a citation inside a change, and **"Core hit: yes, escalate"**. Of the 70 changed `$defs`, only 11 changed structurally; the other 59 changed in description text only (my check, stripping `description`/`title`).

The update is dominated by: (a) five features promoted unstable -> stable in the v1 schema (plan operations, subagent sessions, speed config category, authentication status, session titles), so doc text drops "(unstable)" / "Draft only"; (b) a docs-wide sweep that capitalizes requirement keywords where a rule is meant (`fc697836`, #2901) and adds an RFC 2119 paragraph to `overview.mdx`; (c) two new draft pages (`session-fork.mdx`, `session-titles.mdx`); (d) new unstable wire surface: `session/rewind` + `session_rewound`, `quota/status` + `quota/status_update`, error codes `-32003`/`-32004`, `mcp/message` attribution fields; (e) RFD stage moves.

**Tracked RFDs for v1: exactly one, `docs/rfds/session-options.mdx`** (Draft -> Preview, changed). It needs its own impact researcher. No `requirements.py` row cites it (the `ACP-OPTIONS-*` rows cite `session-config-options.mdx`), so under "docs take precedence" it is secondary context.

**Depth recommendation: escalated diff mode** (see "Depth" below), not a full audit.

## 1. spec-impact output

Verbatim in Appendix A (1386 lines). Summary line from the tool:

- Changed files: 62 (19 draft docs, 6 schema files, 37 RFDs); doc hunks: 382.
- `$defs`: 15 added, 0 removed, 70 changed; closure: 22.
- Links into changed docs: 567.
- Tracked RFDs: 1 (1 changed); stage moves: 26.
- Affected entries: 85 requirements, 37 ledger entries.
- Core hit: yes, escalate (`overview.mdx`, `extensibility.mdx`, `initialization.mdx`, `session-setup.mdx` > `(intro)`, `prompt-turn.mdx` > `Session updates` and `Stop reasons`, `error.mdx`; `$defs/ErrorCode`, `SessionUpdate`, `AgentCapabilities`, `ClientCapabilities`).

Added `$defs` (15): `CursorRewindCapabilities`, `QuotaCapabilities`, `QuotaMeter`, `QuotaMeterId`, `QuotaMeterStatus`, `QuotaPool`, `QuotaPoolId`, `QuotaPoolState`, `QuotaStatusRequest`, `QuotaStatusResponse`, `QuotaStatusUpdateNotification`, `RewindSessionRequest`, `RewindSessionResponse`, `SessionRewindCapabilities`, `SessionRewound`.

**Structural** `$def` changes (11; my check ignoring `description`/`title`):

| `$def` | Structural change |
|---|---|
| `AgentCapabilities` | new optional `quota` (`QuotaCapabilities`) |
| `ClientSessionCapabilities` | new optional `rewind` (`SessionRewindCapabilities`) |
| `CursorCapabilities` | new optional `rewind` (`CursorRewindCapabilities`) |
| `ErrorCode` | new members `-32003` (Quota exceeded), `-32004` (Overloaded) |
| `SessionUpdate` | new `session_rewound` variant (`SessionRewound`) |
| `ClientRequest`, `AgentResponse`, `AgentNotification` | wiring for `session/rewind`, `quota/status`, `quota/status_update` |
| `MessageMcpRequest` | new optional nullable `sessionId`, `toolCallId`; `if toolCallId then required sessionId` |
| `InitialSessionConfigOption`, `SetSessionConfigOptionRequest` | added `not: {type: const "boolean", required: [type]}` on the id-valued variant (changelog 1.35.0: "reject string payloads for v1 boolean config setters") |

All other changed `$defs` (59, e.g. `Plan*`, `Auth*`, `Subagent*`, `SessionMessage*`, `SessionInfo`, `StopReason`, `Error`, `McpServer`, `NewSessionRequest`, `ForkSessionRequest`) are description-only. So most of the 85 affected requirement rows are hit only because of a description edit or the `$ref` closure; the impact researchers should triage those quickly.

## 2. Changelog and RFD status changes

### `schema/v1/CHANGELOG.md` (base was at 1.32.0; `Cargo.toml` version 1.32.0 -> **1.38.0**)

- **1.38.0** (2026-12-11): Added (unstable) `session/rewind` and `session_rewound` (#3112), `url` on quota pools (#3108). Other: align session options docs before stabilization (#3111); name `-32800` Request cancelled in cancellation docs (#3105); describe `session/fork` on its own draft page (#3100).
- **1.37.0** (2026-12-09): Added (unstable) ACP error codes for MCP-over-ACP binding failures (#3093); **stabilize session titles** (#3090). Other: fix session options capability path and RFD anchor (#3085); recommend a cursor on `session/fork` (#3084); clarify optional arrays for session options (#3080).
- **1.36.1** (2026-12-07): Other: wire names and anchors in Rust capability docs (#3043).
- **1.36.0** (2026-12-07): Added **stabilize authentication status** (#3071); (unstable) `quota/status` method and `quota/status_update` notification (#3069); **stabilize speed config option category** (#2997). Other: Rust SDK role builders (#3056); require the `cancelled` stop reason in Rust cancellation docs (#3042).
- **1.35.0** (2026-11-23): Added (unstable) attribute `mcp/message` requests to a session and tool call (#2988). Fixed: reject string payloads for v1 boolean config setters (#2981).
- **1.34.1** (2026-11-21): Other: reorder protocol pages, rename Cancellation (#2964).
- **1.34.0** (2026-11-20): Added **stabilize subagent sessions** (#2939), **stabilize plan operations** (#2898). Other: remove remaining text on malformed-value handling (#2946, #2891); write requirement keywords in capitals where a rule is meant (#2901); describe parent work after the prompt response for subagents (#2896).
- **1.33.0** (2026-11-18): Added (unstable) session cursors and `cursorId` on `session/fork` (#2843). Other: subagents pages for v2 and the v1 draft (#2849).

`meta.json` (stable) gains `session/set_title`, `auth/status` (agent methods) and `auth/status_update` (client method). `meta.unstable.json` gains `session/rewind`, `quota/status` (agent) and `quota/status_update` (client). New methods: `session/rewind`, `quota/status`, `quota/status_update` (all unstable); `session/set_title`, `auth/status`, `auth/status_update` moved to the stable meta.

### RFD file changes in range

Added: `quotas-and-limits`, `session-rewind`, `token-usage`. Removed: `end-turn-token-usage` (replaced by `token-usage`). Modified: 34 others (listed in Appendix A section 1). Notable: `session-options` (Preview move, wording tightened to "MUST send an array if included"), `get-auth-state`, `plan-operations`, `session-set-title`, `speed-config-category`, `subagents` (all now Completed), `mcp-over-acp`, `proxy-chains`, `session-fork`, `session-cursors`.

## 3. RFD stages (nearest enclosing `docs/docs.json` group)

I recomputed stages from `docs/docs.json` at both commits (matches `spec-impact` section 7). Unlisted -> not in `docs.json` at that commit. Unmoved RFDs (all same at base and target) are grouped.

**Moved (26):**

| RFD | Base | Target | Cited by v1 registry / map? |
|---|---|---|---|
| `get-auth-state` | Draft | **Completed** | yes: `ACP-AUTH-007/008`, ledger (auth/status), labelled `(Draft RFD)` |
| `session-set-title` | Draft | **Completed** | yes: ledger (`session/set_title`), `(Draft RFD)` |
| `speed-config-category` | Draft | **Completed** | no row |
| `plan-operations` | Preview | **Completed** | yes: `ACP-PLAN-003`, `(Preview RFD)` |
| `subagents` | Preview | **Completed** | yes: ~19 `ACP-SUBAGENT-*`/`ACP-CLIENTCAP-007` rows and ~25 ledger entries, `(Preview RFD)` |
| `session-options` | Draft | **Preview** | not cited (docs cited) |
| `quotas-and-limits` | - | Draft | no |
| `session-rewind` | - | Draft | no |
| `token-usage` | - | Draft | no |
| `end-turn-token-usage` | Draft | removed | no |
| `rfds/v2/*` (16 pages: background-work, client-filesystem-terminal-capabilities, diff-file-states, enum-variant-extension, idempotency-keys, message-updates, meta-patches, overview, permission-requests, plan-variants, prompt, required-session-methods, session-replay-complete, session-resume-replay, terminal-output, tool-call-updates) | Draft | Preview | n/a: v2 only, not v1 |

**Unmoved:** Completed: acp-agent-registry, additional-directories, auth-methods, boolean-config-option, client-system-prompt, elicitation, introduce-rfd-process, logout-method, message-id, meta-propagation, model-config-category, request-cancellation, rust-sdk-v1, session-close, session-compaction, session-config-options, session-delete, session-info-update, session-list, session-notices, session-resume, session-usage, tool-call-name. Draft: agent-skills, custom-llm-endpoint, mcp-over-acp, prompt-suggestions, proxy-chains, session-archive, session-cursors, session-fork, session-status, streamable-http-websocket-transport. No stage: `about`, `updates`. Nothing is Preview at target outside `session-options` and `rfds/v2/*` (no Active stage exists).

**Tracked set for v1 (Preview at target, applies to v1):** only `docs/rfds/session-options.mdx`. Its wire shapes (`SessionOptionsRequest/Response`, `configOptions` on setup requests, `sessionCapabilities.options`) are in v1's unstable schema. Changed in range: yes (`22` lines, the wording changes quoted in section 2) and moved Draft -> Preview. Subagents and plan-operations were tracked at base (Preview) but are Completed at target, so they are no longer tracked; the docs now carry their rules.

**Stage-label refresh needed at re-vendor** (per `docs/spec-updates.md` "Re-vendor" step 4): `requirements.py`/`v1.toml` labels `(Draft RFD)` -> `(Completed RFD)` for `get-auth-state` and `session-set-title`; `(Preview RFD)` -> `(Completed RFD)` for `plan-operations` and `subagents`. Labels that stay correct: `proxy-chains`, `session-archive`, `session-status` (Draft). For each relabelled citation, re-check whether the docs now state the rule and move the docs citation first (`authentication.mdx#Authentication status`, `agent-plan.mdx`, `subagents.mdx`, new `session-titles.mdx`).

## 4. Changed areas (one line each)

**Docs (v1 draft; 19 of 25 files; unchanged: `content`, `security`, `session-modes`, `slash-commands`, `terminals`, `transports`)**

| Doc | Core? | Summary of change (my reading; hunks in Appendix A section 2) |
|---|---|---|
| `overview.mdx` | core | Adds an RFC 2119 keyword paragraph; lists stable `session/list`, `session/resume`, `session/close`, `session/delete`, `auth/status`, `session/set_config_option`, `session/set_title` and `auth/status_update`; "Subagent sessions" loses "(unstable)", adds "Session rewinds (unstable)". |
| `extensibility.mdx` | core | Keyword capitalization only: Clients **MAY** propagate `_meta` fields; receivers **SHOULD** answer unknown custom methods with `-32601`. |
| `initialization.mdx` | core | Subagents capability moves from unstable to stable; new `session.rewind` client capability (unstable); agent `quota` (unstable), `providers`, `acp`, `mcpCapabilities`, `sessionCapabilities` entries documented; `auth.status` and `session.title` become stable; `session.list/resume/close` listed; plan-ops capability wording; keyword capitals. |
| `session-setup.mdx` | core (`(intro)` only) | Editorial link fixes and keyword capitals; stdio MCP server `env` is now `required`. |
| `prompt-turn.mdx` | core (`Session updates`, `Stop reasons`) | `subagent_update`, `session_message*`, `plan_update`, `plan_removed` rows lose "Draft only"; "Session-directed messages" loses "(unstable)"; cursor `rewind` capability added; malformed-capabilities sentence removed; `session/fork` cursor text moved to `session-fork.mdx`; "Agent MUST specify the corresponding StopReason" capitalized. |
| `error.mdx` | core | Senders SHOULD use codes outside the reserved ranges; `session/set_title` rejected title gets `-32602`, missing session `-32002` (not required to be active); `session/options` unknown session `-32002`; new `-32003` Quota exceeded (cites Draft RFD), `-32004` Overloaded and `-32002` for `mcp/message` (cite Draft RFD); child-session paragraph loses "Draft only". |
| `cancellation.mdx` | no | Title renamed "Request Cancellation"; `-32800` named "Request cancelled" (was "Cancelled"). |
| `agent-plan.mdx` | no | Plan operations stabilized: omitted or `null` `plan` capability -> Agent MUST use `plan` update for structured checklists; rewritten full-replacement rule for `plan`/`items`; `plan_removed` text consolidated; "(unstable)" gone. |
| `authentication.mdx` | no | New section "Authentication status" (`auth/status`, states, accounts, `auth/status_update`) replaces RFD-only text (about 205 new lines); logout keyword capitals. |
| `session-config-options.mdx` | no | Speed category stabilized; `session/options` / initial `configOptions` wording now "if included MUST send an array; omit or `[]`" (was "omitted and null equivalent"); boolean gating restated as MUST NOT on `clientCapabilities.session.configOptions.boolean`; applied-in-order rule reworded. |
| `session-fork.mdx` | no (new) | New unstable page: `sessionCapabilities.fork`, forking at a cursor and without, new session, errors. Content moved out of `prompt-turn.mdx` and the RFD. |
| `session-titles.mdx` | no (new) | New stable page: `sessionCapabilities.title`, `session/set_title`, normalization, errors, generated titles, `session_info_update`. |
| `subagents.mdx` | no | Stabilized; "Draft only" banner removed; new "After the parent's prompt response" section (parent work after `session/prompt` returns, `session/cancel` cancels it, no confirmation response); late-response rule split into SHOULD NOT restart + MUST NOT permit a new task; load/resume child `config_option_update` before the response is historical; `mcp/message` for a child; links to `session-fork.mdx`. |
| `tool-calls.mdx` | no | "Sessions" content item stabilized; `session` reference MUST already be known; message from parent to child is not reported via tool call. |
| `session-list.mdx` | no | Link fixes; mentions `session/set_title` when `sessionCapabilities.title` advertised; example cwd edit. |
| `session-delete.mdx` | no | Link fix; "Agents **MAY** implement soft or hard delete". |
| `file-system.mdx` | no | Link fixes only (`/protocol/v1/...` -> `/protocol/v1/draft/...`). |
| `elicitation.mdx` | no | One word: "It **MUST** use another safe flow or fail the operation". |
| `schema.mdx` | generated | Generated from the schema; follows the `$def` changes (1438 changed lines). Not an impact unit; its hunks are reached through the per-doc and schema clusters. |

**`$def` clusters**

| Cluster | `$defs` | Nature |
|---|---|---|
| Quota (new, unstable) | `Quota*` (11), `AgentCapabilities.quota`, `ErrorCode` `-32003`/`-32004` | new methods/notification/capability, no registry rows today |
| Rewind (new, unstable) | `RewindSessionRequest/Response`, `SessionRewound`, `SessionRewindCapabilities`, `CursorRewindCapabilities`, `CursorCapabilities.rewind`, `ClientSessionCapabilities.rewind`, `SessionUpdate` | new method + update, no registry rows today; ties to cursors (`ACP-CURSOR-*`, `ACP-CLIENTCAP-009`) |
| MCP attribution (unstable) | `MessageMcpRequest` (+`sessionId`/`toolCallId`), `MessageMcpResponse` (desc) | structural; only ledger rows touch MCP-over-ACP |
| Auth status (now stable) | `AuthState`, `AuthAccount`, `AuthStatus*`, `AgentAuthCapabilities`, `AuthCapabilities` | description-only (unstable markers removed) |
| Plan operations (now stable) | `Plan*`, `PlanCapabilities`, `PlanId`, `PlanItems`, `PlanMarkdown`, `PlanRemoved`, `PlanUpdate*` | description-only |
| Subagents (now stable) | `Subagent*`, `SessionMessage*`, `SessionReference`, `StateUpdate`, `IdleStateUpdate`, `UnknownStateUpdate`, `ToolCallContent`, `Terminal` | description-only |
| Session titles / config | `SetSessionTitle*`, `SessionTitleCapabilities`, `SessionConfigOptionCategory` (speed), `SessionOptions*`, `InitialSessionConfigOption`, `SetSessionConfigOptionRequest` | description-only except the boolean `not` clause on the two config-value defs |
| Error / protocol | `Error`, `ErrorCode`, `ErrorStopReason`, `CancelRequestNotification` | `ErrorCode` structural; the rest description |
| Setup requests | `NewSessionRequest`, `LoadSessionRequest`, `ResumeSessionRequest`, `ForkSessionRequest`, `McpServer` | description-only |

### Core docs touched (per `spec-tracker/maps/v1.toml`)

`overview.mdx`, `extensibility.mdx`, `initialization.mdx`, `session-setup.mdx` > `(intro)`, `prompt-turn.mdx` > `Session updates` and `Stop reasons` (not `Cancellation`), `error.mdx`. `transports.mdx` is untouched. Core `$defs` hit: `ErrorCode`, `SessionUpdate`, `AgentCapabilities` (and `ClientCapabilities`, description-only); `ContentBlock` untouched. TCK code that implements these (from the map `code` lists): `src/tck/common/plugin.py`, `src/tck/v1/validation.py`, `src/tck/v1/protocol.py`, `src/tck/v1/conformance/{test_jsonrpc,test_prompt,test_extensibility,test_initialize,test_prompt_capabilities,test_session,test_cancel,test_diagnostics,test_informational,test_errors,test_session_capabilities,_helpers}.py`.

### Requirement ids with a citation inside a change (85; full text in Appendix A section 6)

By driving doc (an id can sit under several):

- **error.mdx / extensibility.mdx / cancellation.mdx:** `ACP-ERROR-002,003,004,007,008`, `ACP-LIST-003`, `ACP-SUBAGENT-018`; `ACP-JSONRPC-004,005`, `ACP-EXT-001`, `ACP-META-001`; `ACP-JSONRPC-006,007`; also `ACP-JSONRPC-002`, `ACP-ERROR-001`, `ACP-SCHEMA-001,002` (schema-only hits).
- **initialization.mdx:** `ACP-INIT-001,004`, `ACP-AUTH-002,006,007`, `ACP-CLIENTCAP-004,005,007,008,009`, `ACP-CONFIG-003`, `ACP-PLAN-002`, `ACP-SUGGEST-001`.
- **session-setup.mdx:** `ACP-SESSION-001,002,003`, `ACP-LOAD-001,003`, `ACP-RESUME-001`, `ACP-CLOSE-001,002`, `ACP-ADDDIRS-001`, `ACP-SUGGEST-004`.
- **prompt-turn.mdx:** `ACP-PROMPT-001,002`, `ACP-CLIENTCAP-006,007,008,009`, `ACP-CURSOR-001,002,003`, `ACP-SUBAGENT-009`.
- **agent-plan.mdx:** `ACP-CLIENTCAP-006`, `ACP-PLAN-002,003,004`.
- **authentication.mdx:** `ACP-AUTH-004,005,007,008`.
- **session-config-options.mdx:** `ACP-CONFIG-001,002,003`, `ACP-OPTIONS-001,002,003,004,005,006,008,009,010`.
- **session-list.mdx:** `ACP-LIST-001,004`, `ACP-ARCHIVE-001,002`.
- **subagents.mdx / tool-calls.mdx:** `ACP-SUBAGENT-001..009,011..020` (19 rows), `ACP-CLIENTCAP-007`.
- **file-system.mdx:** `ACP-CLIENTCAP-001` (link fix only).

Ledger entries inside a change (37): 7 auth-status entries (`get-auth-state` RFD, now Completed, and docs `authentication.mdx`), 1 elicitation form-mode, 1 initial config option order, 2 plan (`agent-plan.mdx:53`, `:171`), 1 unrecognized error code (`error.mdx:37`), 1 `x-deserialize-default-on-null`, 1 `session/set_title` (cites Draft->Completed RFD), 1 `proxy/initialize` (Draft `proxy-chains`, unchanged stage), about 21 subagents entries (RFD now Completed; docs `subagents.mdx`, `prompt-turn.mdx` hunks). Two worth flagging: the late-response ledger entry ("MUST NOT") now has docs text split into SHOULD NOT / MUST NOT (`subagents.mdx:470` area); the plan "falls back" ledger entry now reads "or sends `null`".

## 5. Depth recommendation

**Escalated diff mode; no full audit.** Reasons:

1. The tool's core-hit rule fires (6 core doc sections, 3 core `$defs`). Per `docs/spec-updates.md`, that means re-checking every area that depends on a core doc, not just hunks.
2. The core changes are, as I read them, **additive or keyword-capitalization**: new error codes (`-32003`, `-32004`), new capabilities (`quota`, `session.rewind`), RFC 2119 boilerplate, stabilization wording. I found no removed or weakened core rule. That limits transitive risk to rows that restate core rules, and the unchanged docs (`content`, `security`, `session-modes`, `slash-commands`, `terminals`, `transports`) depend on them only additively.
3. 19 of 25 v1 draft docs changed anyway, so diff mode already reads almost all of the version; a full audit would add only the six unchanged docs, which have no hunks and only link-fan-out (`security` -> authentication/elicitation, `terminals`).
4. Risks the researchers must check explicitly because a hunk-only read misses them: (a) the keyword sweep (`fc697836`, `bde1e35f`) can retier a row whose text was lowercase `may`/`should` before: look at `ACP-JSONRPC-004/005` (ADVISORY, "SHOULD" now), `ACP-EXT-001`, `ACP-META-001`, and rows citing `session-setup.mdx` additional directories/system prompt; (b) removal of "malformed value" handling text (`#2891`/`#2946`, prompt-turn capability sentence) and the "omitted and `null` are equivalent" -> "if included MUST be an array" change for `session/options`/`configOptions` (`ACP-OPTIONS-*`, ledger `x-deserialize-default-on-null`); (c) five features moved unstable -> stable: the registry rows stay capability-gated, but "Unstable feature." prose in descriptions (152 occurrences of "unstable" in `requirements.py`) and README "(unstable)" labels for subagents need re-reading; (d) whether `session-titles.mdx`/`authentication.mdx`/`agent-plan.mdx`/`subagents.mdx` now state rules the RFD-cited rows took from the RFD (docs govern; tier cap no longer applies once the docs state the rule, so some `CAPABILITY`/`ADVISORY` tiers could change - a decision to confirm).

If the orchestrator prefers a full audit anyway, it adds only the six unchanged docs, and the first-run `rfd_audit` rule is already satisfied (marker is `3ea94133...`). After the `session-options` audit lands, bump `rfd_audit` to `6cfd016a...` in `spec-tracker/maps/v1.toml`.

## 6. Proposed impact-research units

One unit per affected doc; the tracked RFD is separate. Suggested order: core first.

| # | Unit | Doc / RFD | Rows and ledger to re-check | Notes |
|---|---|---|---|---|
| 1 | overview | `docs/protocol/v1/draft/overview.mdx` (core) | `ACP-JSONRPC-*`, `ACP-SCHEMA-*`; dependents | new RFC 2119 paragraph affects tier reading of every doc |
| 2 | extensibility | `extensibility.mdx` (core) | `ACP-JSONRPC-004/005`, `ACP-EXT-001`, `ACP-META-001` | keyword capitals only |
| 3 | initialization | `initialization.mdx` (core) | `ACP-INIT-*`, `ACP-CLIENTCAP-*`, `ACP-AUTH-002/006/007`, `ACP-CONFIG-003`, `ACP-PLAN-002`, `ACP-SUGGEST-001` | new `quota`, `session.rewind`; unstable->stable moves; also the new capabilities with no rows (decide: row vs ledger vs nothing) |
| 4 | error | `error.mdx` (core) | `ACP-ERROR-*`, `ACP-LIST-003`, `ACP-SUBAGENT-018`, unrecognized-code ledger, set_title ledger | `-32003`/`-32004` come from Draft RFDs (tier cap); `-32602`/`-32002` for `set_title` now in docs |
| 5 | session-setup | `session-setup.mdx` (core intro; rest changed too) | `ACP-SESSION-*`, `ACP-LOAD-*`, `ACP-RESUME-001`, `ACP-CLOSE-*`, `ACP-ADDDIRS-001`, `ACP-SUGGEST-004` | `env` now required on stdio MCP servers (`ACP-SESSION-003`) |
| 6 | prompt-turn | `prompt-turn.mdx` (core sections) | `ACP-PROMPT-*`, `ACP-CURSOR-*`, `ACP-CLIENTCAP-006..009`, `ACP-SUBAGENT-009` | session rewind references (`session-rewind` Draft RFD as context); fork text moved to unit 11 |
| 7 | agent-plan | `agent-plan.mdx` | `ACP-PLAN-*`, `ACP-CLIENTCAP-006`, 2 plan ledger entries | `plan-operations` RFD now Completed: re-point citations to docs |
| 8 | authentication | `authentication.mdx` | `ACP-AUTH-004/005/007/008`, 7 auth-status ledger entries | big new doc section replaces `get-auth-state` RFD citations |
| 9 | cancellation | `cancellation.mdx` | `ACP-JSONRPC-006/007` | rename + `-32800` name; likely citation-only |
| 10 | session-config-options | `session-config-options.mdx` | `ACP-CONFIG-*`, `ACP-OPTIONS-001..010`, initial-config ledger | `not boolean` schema clause, array-if-included rule, speed stable |
| 11 | session-fork (new) | `session-fork.mdx` | `ACP-CURSOR-003` and any fork probes in `requirements.py` (fork at cursor, errors) | page is new: classify its rules; `session-fork`/`session-cursors` RFDs are Draft |
| 12 | session-titles (new) | `session-titles.mdx` | set_title ledger entry; no row exists | `-32602`, `-32002`, "SHOULD NOT replace" rules; decide row vs ledger |
| 13 | subagents | `subagents.mdx` | `ACP-SUBAGENT-*`, `ACP-CLIENTCAP-007`, ~21 subagent ledger entries | largest: Completed RFD, new "After the parent's prompt response" section, late-response split, `mcp/message` for a child |
| 14 | tool-calls | `tool-calls.mdx` | `ACP-SUBAGENT-002`, `ACP-CLIENTCAP-007` | small |
| 15 | session-list | `session-list.mdx` | `ACP-LIST-*`, `ACP-ARCHIVE-*` | link/mention of `session/set_title` |
| 16 | editorial batch | `file-system.mdx`, `session-delete.mdx`, `elicitation.mdx` | `ACP-CLIENTCAP-001`, elicitation form-mode ledger entry | one-line changes; may share one researcher if the orchestrator allows (the brief says one per doc, so listed as an option) |
| R1 | tracked RFD | `docs/rfds/session-options.mdx` (Preview, moved + changed) | `ACP-OPTIONS-*` secondary context | docs govern; check RFD-only rules and the "array if included" MUST |

Not units: `schema.mdx` (generated); Draft RFDs (`session-rewind`, `quotas-and-limits`, `token-usage`, `mcp-over-acp`, `session-cursors`, `session-fork`, `proxy-chains`), cited only where nothing else states the rule, handled inside units 3, 4, 6, 11, 13 respectively; the 16 `rfds/v2/*` moves (v2 scope).

## Details: surprises and flags for the orchestrator

- Schema version jump: v1 schema crate 1.32.0 -> 1.38.0 (six releases). `schema.unstable.json` is still the superset, so TCK vendoring keeps the same files, but the *stable* schema now includes plan ops, subagents, speed, auth status, titles.
- Stable `meta.json` gained `session/set_title`, `auth/status`, `auth/status_update`.
- New unstable methods with no TCK coverage and no docs unit of their own: `session/rewind` (+`session_rewound`), `quota/status` (+`quota/status_update`). The mock client (`docs/mock-client.md`) may need to tolerate an agent-sent `quota/status_update` and `session_rewound`; I did not check.
- The `ErrorCode` set grew; check the `src/tck/v1/protocol.py` error-code table and any "known codes" assertions in `test_errors.py`/`ACP-ERROR-*`.
- The docs stage/"Draft RFD" wording inside `error.mdx` (`-32003` cites Quota RFD, `-32004` and `mcp/message` `-32002` cite MCP-over-ACP RFD): both RFDs are Draft, so per the tier rule they are not requirement sources unless nothing else states the rule.
- The tool needed no flags beyond those in the brief; no failures. Output also saved to `/tmp/spec-impact-v1.txt` (not part of the repo).

## Requirements
Not applicable to this inventory (no protocol question researched); requirement-level findings come from the impact units.

## Testability notes
Not applicable.

## Discrepancies
- `spec-impact` section 7 (and the policy) lists tracked RFDs as "Preview at target (not `rfds/v2/*`)"; consistent with my recomputation from `docs/docs.json`. No tool/own-calculation conflict found.
- `docs/spec-updates.md` describes the report as listing "ledger entries whose citations fall inside a change"; the tool also lists ledger entries that cite a changed RFD with untouched cited lines (21 of the 37 have no overlap at all). Those are false positives for "inside a change" but still need the stage-label refresh.

## Open questions
- Should the new unstable surface (`session/rewind`, `quota/status`) get TCK rows now, or ledger entries? Decision for the plan step, informed by units 3, 4 and 6.
- Retiering after the stabilizations and keyword sweep (e.g. `CAPABILITY`/`ADVISORY` rows that were capped only because the rule lived in a Preview RFD): needs user confirmation in the plan step.
- Whether README "What is covered" needs "(unstable)" labels removed for subagents (`README.md:298`, `:331`): route to the programmer slices.

---

## Appendix A: verbatim `spec-impact` output

Command: `uv run --package spec-tracker spec-impact 3ea94133bb4e7cfdb1105df75660ff83e66acf62 6cfd016aa671d049c7ae35a0354f09b68168050c --version v1 --spec-repo /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` (exit 0, stderr empty).

`````text
# Spec impact (v1): `3ea94133bb4e` -> `6cfd016aa671`

Base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target `6cfd016aa671d049c7ae35a0354f09b68168050c`. Scope: `docs/protocol/v1/draft/`, `schema/v1/`, `docs/rfds/`.

## 1. Changed files

- modified: `docs/protocol/v1/draft/agent-plan.mdx`
- modified: `docs/protocol/v1/draft/authentication.mdx`
- modified: `docs/protocol/v1/draft/cancellation.mdx`
- modified: `docs/protocol/v1/draft/elicitation.mdx`
- modified: `docs/protocol/v1/draft/error.mdx`
- modified: `docs/protocol/v1/draft/extensibility.mdx`
- modified: `docs/protocol/v1/draft/file-system.mdx`
- modified: `docs/protocol/v1/draft/initialization.mdx`
- modified: `docs/protocol/v1/draft/overview.mdx`
- modified: `docs/protocol/v1/draft/prompt-turn.mdx`
- modified: `docs/protocol/v1/draft/schema.mdx`
- modified: `docs/protocol/v1/draft/session-config-options.mdx`
- modified: `docs/protocol/v1/draft/session-delete.mdx`
- added: `docs/protocol/v1/draft/session-fork.mdx`
- modified: `docs/protocol/v1/draft/session-list.mdx`
- modified: `docs/protocol/v1/draft/session-setup.mdx`
- added: `docs/protocol/v1/draft/session-titles.mdx`
- modified: `docs/protocol/v1/draft/subagents.mdx`
- modified: `docs/protocol/v1/draft/tool-calls.mdx`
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
- modified: `schema/v1/CHANGELOG.md`
- modified: `schema/v1/Cargo.toml`
- modified: `schema/v1/meta.json`
- modified: `schema/v1/meta.unstable.json`
- modified: `schema/v1/schema.json`
- modified: `schema/v1/schema.unstable.json`

## 2. Doc hunks -> sections

Base-side sections for removed or modified text, target-side for pure additions.

### `docs/protocol/v1/draft/agent-plan.mdx` (modified)

- `-6,1 +6,1` (base): `(intro)`
- `-8,1 +8,1` (base): `(intro)`
- `-10,1 +10,1` (base): `(intro)`
- `-53,1 +53,1` (base): `Plan operations`
- `-55,5 +55,1` (base): `Plan operations`
- `-109,1 +105,1` (base): `Plan operations > Markdown plans`
- `-117,3 +113,1` (base): `Plan operations > Markdown plans`
- `-123,2 +116,0` (base): `Plan operations > Removing plans`
- `-171,3 +163,1` (base): `Updating plans`

### `docs/protocol/v1/draft/authentication.mdx` (modified)

- `-10,1 +10,2` (base): `(intro)`
- `-185,1 +186,1` (base): `Terminal authentication`
- `-199,1 +200,1` (base): `Logging out`
- `-227,1 +228,1` (base): `Active sessions`
- `-231,1 +232,1` (base): `Active sessions`
- `-232,0 +234,205` (target): `Active sessions` | `Authentication status` | `Authentication status > Querying the status` | `Authentication status > States` | `Authentication status > Accounts` | `Authentication status > Status updates`

### `docs/protocol/v1/draft/cancellation.mdx` (modified)

- `-2,1 +2,1` (base): `(intro)`
- `-22,1 +22,1` (base): ``$/cancel_request` notification`
- `-37,1 +37,1` (base): `Internal cancellation`
- `-66,1 +66,1` (base): `Example: cascading cancellation flow`

### `docs/protocol/v1/draft/elicitation.mdx` (modified)

- `-111,1 +111,1` (base): `Creating an elicitation > Form mode`

### `docs/protocol/v1/draft/error.mdx` (modified)

- `-37,1 +37,1` (base): `Error codes`
- `-47,1 +47,1` (base): `Common cases > Invalid parameters`
- `-49,1 +49,1` (base): `Common cases > Invalid parameters`
- `-57,1 +57,3` (base): `Common cases > Unknown sessions`
- `-68,0 +71,1` (target): `Unstable features`
- `-70,1 +73,3` (base): `Unstable features`

### `docs/protocol/v1/draft/extensibility.mdx` (modified)

- `-37,1 +37,1` (base): `The `_meta` field`
- `-84,1 +84,1` (base): `Extension methods > Custom requests`

### `docs/protocol/v1/draft/file-system.mdx` (modified)

- `-10,1 +10,1` (base): `Checking support`
- `-50,2 +50,3` (base): `Reading files`
- `-96,2 +97,3` (base): `Writing files`

### `docs/protocol/v1/draft/initialization.mdx` (modified)

- `-125,1 +125,1` (base): `Capabilities > Client capabilities > Terminal authentication`
- `-175,4 +175,3` (base): `Capabilities > Client capabilities > Plan operations`
- `-186,1 +185,1` (base): `Capabilities > Client capabilities > Plan operations`
- `-197,1 +196,1` (base): `Capabilities > Client capabilities > Boolean config options`
- `-215,1 +214,1` (base): `Capabilities > Client capabilities > Session compaction`
- `-232,1 +231,1` (base): `Capabilities > Client capabilities > Session notices`
- `-243,0 +243,14` (target): `Capabilities > Client capabilities > Subagents`
- `-254,1 +267,1` (base): `Capabilities > Client capabilities > Prompt suggestions (unstable)`
- `-294,1 +307,1` (base): `Capabilities > Client capabilities > Session cursors (unstable)`
- `-306,1 +319,1` (base): `Capabilities > Client capabilities > Subagents (unstable)`
- `-308,6 +321,7` (base): `Capabilities > Client capabilities > Subagents (unstable)`
- `-316,2 +330,2` (base): `Capabilities > Client capabilities > Subagents (unstable)`
- `-333,0 +348,10` (target): `Capabilities > Agent capabilities`
- `-337,0 +362,14` (target): `Capabilities > Agent capabilities`
- `-368,0 +407,6` (target): `Capabilities > Agent capabilities > MCP capabilities`
- `-377,4 +421,2` (base): `Capabilities > Agent capabilities > Authentication capabilities`
- `-392,0 +435,6` (target): `Capabilities > Agent capabilities > Session capabilities`
- `-398,0 +447,8` (target): `Capabilities > Agent capabilities > Session capabilities`
- `-437,2 +493,2` (base): `Capabilities > Agent capabilities > Session capabilities`
- `-440,3 +496,14` (base): `Capabilities > Agent capabilities > Session capabilities`
- `-446,1 +513,1` (base): `Capabilities > Agent capabilities > Session capabilities`

### `docs/protocol/v1/draft/overview.mdx` (modified)

- `-7,0 +8,2` (target): `(intro)`
- `-56,1 +58,1` (base): `Agent > Baseline methods`
- `-91,0 +94,34` (target): `Agent > Optional methods`
- `-100,0 +137,9` (target): `Agent > Optional methods`
- `-108,0 +154,18` (target): `Agent > Optional methods`
- `-210,0 +274,9` (target): `Client > Notifications`
- `-222,0 +295,3` (target): `Client > Notifications`
- `-224,0 +300,1` (target): `Client > Notifications`
- `-227,1 +303,1` (base): `Client > Notifications`

### `docs/protocol/v1/draft/prompt-turn.mdx` (modified)

- `-14,23 +14,23` (base): `Session updates`
- `-42,1 +42,1` (base): `Session updates > Session-directed messages (unstable)`
- `-44,1 +44,1` (base): `Session updates > Session-directed messages (unstable)`
- `-101,3 +101,3` (base): `Session updates > Session-directed messages (unstable)`
- `-305,1 +305,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session notices`
- `-343,2 +343,2` (base): `The prompt turn lifecycle > 3. Agent reports output > Session notices`
- `-358,1 +358,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session notices`
- `-407,1 +407,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Prompt suggestions (unstable)`
- `-425,1 +425,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Prompt suggestions (unstable)`
- `-436,1 +436,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session compaction`
- `-489,1 +489,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session compaction`
- `-559,1 +559,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session compaction`
- `-561,1 +561,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session compaction`
- `-629,2 +629,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-632,3 +631,4` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-638,8 +638,8` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-656,1 +656,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-659,1 +659,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-682,20 +682,1` (base): `The prompt turn lifecycle > 3. Agent reports output > Session cursors (unstable)`
- `-817,1 +798,1` (base): `Stop reasons`

### `docs/protocol/v1/draft/schema.mdx` (modified)

- `-13,1 +13,1` (base): `Agent`
- `-16,1 +16,1` (base): `Agent`
- `-21,3 +21,1` (base): `Agent > auth/status`
- `-25,1 +23,3` (base): `Agent > auth/status`
- `-27,2 +27,1` (base): `Agent > auth/status`
- `-32,4 +30,0` (base): `Agent > auth/status > AuthStatusRequest`
- `-38,1 +33,7` (base): `Agent > auth/status > AuthStatusRequest`
- `-40,2 +41,1` (base): `Agent > auth/status > AuthStatusRequest`
- `-58,1 +58,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-60,1 +60,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-62,1 +62,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-77,1 +77,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-80,2 +80,2` (base): `Agent > auth/status > AuthStatusResponse`
- `-85,1 +85,1` (base): `Agent > auth/status > AuthStatusResponse`
- `-87,2 +87,2` (base): `Agent > auth/status > AuthStatusResponse`
- `-237,1 +237,1` (base): `Agent > initialize > InitializeResponse`
- `-505,0 +506,67` (target): `Agent > providers/set > SetProviderResponse` | `Agent > quota/status` | `Agent > quota/status > QuotaStatusRequest` | `Agent > quota/status > QuotaStatusResponse`
- `-581,1 +648,3` (base): `Agent > session/cancel`
- `-614,1 +683,1` (base): `Agent > session/close`
- `-715,1 +784,1` (base): `Agent > session/fork`
- `-717,3 +786,2` (base): `Agent > session/fork`
- `-721,1 +789,1` (base): `Agent > session/fork`
- `-723,1 +791,3` (base): `Agent > session/fork`
- `-733,2 +803,2` (base): `Agent > session/fork > ForkSessionRequest`
- `-736,1 +806,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-751,1 +821,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-763,1 +833,6` (base): `Agent > session/fork > ForkSessionRequest`
- `-765,2 +840,2` (base): `Agent > session/fork > ForkSessionRequest`
- `-768,9 +843,7` (base): `Agent > session/fork > ForkSessionRequest`
- `-787,1 +860,6` (base): `Agent > session/fork > ForkSessionRequest`
- `-790,2 +868,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-806,1 +883,1` (base): `Agent > session/fork > ForkSessionRequest`
- `-821,0 +899,3` (target): `Agent > session/fork > ForkSessionResponse`
- `-953,1 +1033,1` (base): `Agent > session/load > LoadSessionRequest`
- `-957,1 +1037,1` (base): `Agent > session/load > LoadSessionRequest`
- `-966,1 +1046,5` (base): `Agent > session/load > LoadSessionRequest`
- `-968,2 +1052,2` (base): `Agent > session/load > LoadSessionRequest`
- `-971,6 +1055,6` (base): `Agent > session/load > LoadSessionRequest`
- `-991,1 +1075,1` (base): `Agent > session/load > LoadSessionRequest`
- `-1061,1 +1145,1` (base): `Agent > session/new > NewSessionRequest`
- `-1073,1 +1157,5` (base): `Agent > session/new > NewSessionRequest`
- `-1075,2 +1163,2` (base): `Agent > session/new > NewSessionRequest`
- `-1078,8 +1166,7` (base): `Agent > session/new > NewSessionRequest`
- `-1177,1 +1264,1` (base): `Agent > session/options > SessionOptionsRequest`
- `-1179,1 +1266,2` (base): `Agent > session/options > SessionOptionsRequest`
- `-1192,2 +1280,3` (base): `Agent > session/options > SessionOptionsRequest`
- `-1208,2 +1297,2` (base): `Agent > session/options > SessionOptionsResponse`
- `-1355,1 +1444,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1359,1 +1448,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1368,1 +1457,5` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1370,2 +1463,2` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1373,6 +1466,6` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1393,1 +1486,1` (base): `Agent > session/resume > ResumeSessionRequest`
- `-1426,0 +1520,84` (target): `Agent > session/resume > ResumeSessionResponse` | `Agent > session/rewind` | `Agent > session/rewind > RewindSessionRequest` | `Agent > session/rewind > RewindSessionResponse`
- `-1520,1 +1697,1` (base): `Agent > session/set_mode`
- `-1572,4 +1748,0` (base): `Agent > session/set_title`
- `-1578,1 +1751,1` (base): `Agent > session/set_title`
- `-1580,2 +1753,2` (base): `Agent > session/set_title`
- `-1585,4 +1757,0` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1593,2 +1762,2` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1596,2 +1765,4` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1612,1 +1783,1` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1617,4 +1788,3` (base): `Agent > session/set_title > SetSessionTitleRequest`
- `-1626,4 +1795,0` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1631,0 +1798,2` (target): `Agent > session/set_title > SetSessionTitleResponse`
- `-1647,1 +1815,1` (base): `Agent > session/set_title > SetSessionTitleResponse`
- `-1789,1 +1957,1` (base): `Client`
- `-1798,3 +1966,1` (base): `Client > auth/status_update`
- `-1802,1 +1968,1` (base): `Client > auth/status_update`
- `-1804,1 +1970,1` (base): `Client > auth/status_update`
- `-1808,1 +1974,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1810,1 +1976,3` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1812,1 +1980,3` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1814,3 +1984,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1831,1 +1999,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1834,2 +2002,2` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1839,1 +2007,1` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-1841,2 +2009,2` (base): `Client > auth/status_update > AuthStatusUpdateNotification`
- `-2035,1 +2203,1` (base): `Client > elicitation/create > CreateElicitationRequest`
- `-2159,1 +2327,1` (base): `Client > elicitation/create > CreateElicitationResponse`
- `-2315,0 +2484,8` (target): `Client > mcp/message > MessageMcpRequest`
- `-2342,0 +2519,21` (target): `Client > mcp/message > MessageMcpRequest`
- `-2352,1 +2549,1` (base): `Client > mcp/message > MessageMcpResponse`
- `-2354,2 +2551,2` (base): `Client > mcp/message > MessageMcpResponse`
- `-2388,0 +2586,43` (target): `Client > mcp/message > MessageMcpResponse` | `Client > quota/status_update` | `Client > quota/status_update > QuotaStatusUpdateNotification`
- `-2959,1 +3199,1` (base): `Protocol Level`
- `-2961,1 +3201,1` (base): `Protocol Level`
- `-2984,1 +3224,1` (base): `Protocol Level > $/cancel_request`
- `-2986,1 +3226,1` (base): `Protocol Level > $/cancel_request`
- `-2992,1 +3232,1` (base): `Protocol Level > $/cancel_request > CancelRequestNotification`
- `-3030,1 +3270,1` (base): `AgentAuthCapabilities`
- `-3034,3 +3274,1` (base): `AgentAuthCapabilities`
- `-3038,4 +3276,3` (base): `AgentAuthCapabilities`
- `-3098,1 +3335,13` (base): `AgentCapabilities`
- `-3162,5 +3411,1` (base): `AuthAccount`
- `-3169,3 +3414,6` (base): `AuthAccount`
- `-3186,1 +3434,1` (base): `AuthAccount`
- `-3188,1 +3436,1` (base): `AuthAccount`
- `-3190,1 +3438,1` (base): `AuthAccount`
- `-3194,2 +3442,2` (base): `AuthAccount`
- `-3207,2 +3455,2` (base): `AuthAccount`
- `-3246,1 +3494,1` (base): `AuthCapabilities`
- `-3248,1 +3496,1` (base): `AuthCapabilities`
- `-3403,1 +3651,1` (base): `AuthState`
- `-3405,1 +3653,1` (base): `AuthState`
- `-3407,1 +3655,1` (base): `AuthState`
- `-3421,1 +3669,1` (base): `AuthState`
- `-3425,1 +3673,1` (base): `AuthState`
- `-3439,3 +3687,1` (base): `AuthStatusCapabilities`
- `-3443,1 +3689,2` (base): `AuthStatusCapabilities`
- `-3445,1 +3692,1` (base): `AuthStatusCapabilities`
- `-3558,1 +3805,1` (base): `BooleanConfigOptionCapabilities`
- `-3655,1 +3902,1` (base): `ClientCapabilities`
- `-3657,6 +3904,2` (base): `ClientCapabilities`
- `-3673,5 +3916,1` (base): `ClientCapabilities`
- `-3681,1 +3920,1` (base): `ClientCapabilities`
- `-3683,0 +3923,2` (target): `ClientCapabilities`
- `-3710,1 +3951,1` (base): `ClientSessionCapabilities`
- `-3727,1 +3968,1` (base): `ClientSessionCapabilities`
- `-3734,1 +3975,1` (base): `ClientSessionCapabilities`
- `-3745,1 +3986,1` (base): `ClientSessionCapabilities`
- `-3747,0 +3989,11` (target): `ClientSessionCapabilities`
- `-4400,3 +4651,0` (base): `CursorCapabilities`
- `-4420,1 +4669,8` (base): `CursorCapabilities`
- `-4460,1 +4716,1` (base): `CursorForkCapabilities`
- `-4516,0 +4773,25` (target): `CursorRewindCapabilities`
- `-4653,1 +4934,1` (base): `ElicitationCapabilities`
- `-4660,1 +4941,1` (base): `ElicitationCapabilities`
- `-4694,1 +4975,1` (base): `ElicitationFormCapabilities`
- `-5069,1 +5350,1` (base): `ElicitationPropertySchema`
- `-5132,1 +5413,1` (base): `ElicitationSchema`
- `-5193,1 +5474,1` (base): `ElicitationUrlCapabilities`
- `-5415,1 +5696,1` (base): `Error`
- `-5418,1 +5699,1` (base): `Error`
- `-5424,1 +5705,1` (base): `Error`
- `-5475,2 +5756,7` (base): `ErrorCode`
- `-5479,1 +5765,3` (base): `ErrorStopReason`
- `-5484,0 +5773,8` (target): `ErrorCode` | `ErrorStopReason`
- `-5527,1 +5823,1` (base): `FileSystemCapabilities`
- `-5579,1 +5875,1` (base): `IdleStateUpdate`
- `-5581,1 +5877,1` (base): `IdleStateUpdate`
- `-5595,1 +5891,1` (base): `IdleStateUpdate`
- `-5769,1 +6065,1` (base): `Implementation`
- `-5789,2 +6085,2` (base): `InitialSessionConfigOption`
- `-5937,1 +6233,1` (base): `LogoutCapabilities`
- `-6041,1 +6337,1` (base): `McpServer`
- `-6072,1 +6368,1` (base): `McpServer`
- `-6107,1 +6403,1` (base): `McpServer`
- `-6607,5 +6903,1` (base): `Plan`
- `-6630,2 +6922,2` (base): `Plan`
- `-6637,4 +6928,0` (base): `PlanCapabilities`
- `-6732,4 +7019,0` (base): `PlanId`
- `-6742,4 +7025,0` (base): `PlanItems`
- `-6763,2 +7043,2` (base): `PlanItems`
- `-6773,5 +7053,1` (base): `PlanMarkdown`
- `-6792,1 +7068,1` (base): `PlanMarkdown`
- `-6797,2 +7073,2` (base): `PlanMarkdown`
- `-6808,4 +7083,0` (base): `PlanRemoved`
- `-6827,1 +7099,1` (base): `PlanRemoved`
- `-6832,4 +7103,0` (base): `PlanUpdate`
- `-6851,1 +7119,1` (base): `PlanUpdate`
- `-6856,4 +7123,0` (base): `PlanUpdateContent`
- `-6880,2 +7144,2` (base): `PlanUpdateContent`
- `-6895,1 +7159,1` (base): `PlanUpdateContent`
- `-6908,1 +7172,1` (base): `PlanUpdateContent`
- `-6913,2 +7177,2` (base): `PlanUpdateContent`
- `-7020,1 +7284,1` (base): `PromptSuggestionsAudioCapabilities`
- `-7043,1 +7307,1` (base): `PromptSuggestionsCapabilities`
- `-7064,1 +7328,1` (base): `PromptSuggestionsCapabilities`
- `-7071,1 +7335,1` (base): `PromptSuggestionsCapabilities`
- `-7079,1 +7343,1` (base): `PromptSuggestionsCapabilities`
- `-7091,1 +7355,1` (base): `PromptSuggestionsEmbeddedContextCapabilities`
- `-7115,1 +7379,1` (base): `PromptSuggestionsImageCapabilities`
- `-7165,2 +7429,1` (base): `PromptSuggestionsUpdate`
- `-7250,1 +7513,1` (base): `ProviderInfo`
- `-7264,1 +7527,25` (base): `ProvidersCapabilities`
- `-7278,0 +7566,243` (target): `QuotaMeter` | `QuotaMeterId` | `QuotaMeterStatus` | `QuotaPool` | `QuotaPoolId` | `QuotaPoolState`
- `-7456,1 +7986,1` (base): `SessionAdditionalDirectoriesCapabilities`
- `-7482,1 +8012,1` (base): `SessionArchiveCapabilities`
- `-7534,4 +8063,0` (base): `SessionCancelCapabilities`
- `-7540,1 +8066,1` (base): `SessionCancelCapabilities`
- `-7583,1 +8109,1` (base): `SessionCapabilities`
- `-7599,1 +8125,1` (base): `SessionCapabilities`
- `-7607,1 +8133,1` (base): `SessionCapabilities`
- `-7614,1 +8140,1` (base): `SessionCapabilities`
- `-7625,1 +8151,1` (base): `SessionCapabilities`
- `-7632,1 +8158,1` (base): `SessionCapabilities`
- `-7643,1 +8169,1` (base): `SessionCapabilities`
- `-7651,1 +8177,1` (base): `SessionCapabilities`
- `-7662,1 +8188,1` (base): `SessionCapabilities`
- `-7669,1 +8195,1` (base): `SessionCapabilities`
- `-7673,3 +8199,1` (base): `SessionCapabilities`
- `-7677,1 +8201,2` (base): `SessionCapabilities`
- `-7679,5 +8204,2` (base): `SessionCapabilities`
- `-7691,1 +8213,1` (base): `SessionCloseCapabilities`
- `-7829,6 +8351,1` (base): `SessionConfigOptionCategory`
- `-7865,1 +8382,1` (base): `SessionConfigOptionsCapabilities`
- `-7982,1 +8499,1` (base): `SessionDeleteCapabilities`
- `-8005,1 +8522,1` (base): `SessionForkCapabilities`
- `-8048,1 +8565,1` (base): `SessionInfo`
- `-8109,1 +8626,1` (base): `SessionListCapabilities`
- `-8126,4 +8642,0` (base): `SessionMessage`
- `-8180,4 +8692,0` (base): `SessionMessageChunk`
- `-8271,1 +8780,1` (base): `SessionOptionsCapabilities`
- `-8289,4 +8797,0` (base): `SessionReference`
- `-8321,1 +8826,1` (base): `SessionResumeCapabilities`
- `-8335,0 +8841,65` (target): `SessionRewindCapabilities` | `SessionRewound`
- `-8381,1 +8951,1` (base): `SessionStatusCapabilities`
- `-8400,1 +8970,1` (base): `SessionSystemPromptCapabilities`
- `-8445,1 +9015,1` (base): `SessionSystemPromptModeCapabilities`
- `-8454,1 +9024,1` (base): `SessionSystemPromptOverrideCapabilities`
- `-8472,3 +9042,1` (base): `SessionTitleCapabilities`
- `-8476,1 +9044,1` (base): `SessionTitleCapabilities`
- `-8478,2 +9046,1` (base): `SessionTitleCapabilities`
- `-8625,1 +9192,1` (base): `SessionUpdate`
- `-8628,1 +9195,1` (base): `SessionUpdate`
- `-8676,1 +9243,1` (base): `SessionUpdate`
- `-8679,1 +9246,1` (base): `SessionUpdate`
- `-8715,2 +9282,2` (base): `SessionUpdate`
- `-8727,5 +9294,2` (base): `SessionUpdate`
- `-8744,1 +9308,1` (base): `SessionUpdate`
- `-8754,5 +9318,2` (base): `SessionUpdate`
- `-8771,1 +9332,1` (base): `SessionUpdate`
- `-9055,2 +9616,1` (base): `SessionUpdate`
- `-9103,1 +9663,1` (base): `SessionUpdate`
- `-9107,0 +9668,32` (target): `SessionUpdate`
- `-9110,0 +9703,5` (target): `SessionUpdate`
- `-9123,1 +9720,1` (base): `SessionUpdate`
- `-9185,4 +9781,0` (base): `SessionUpdate`
- `-9191,0 +9785,5` (target): `SessionUpdate`
- `-9243,1 +9841,1` (base): `SessionUpdate`
- `-9245,1 +9843,2` (base): `SessionUpdate`
- `-9247,1 +9846,1` (base): `SessionUpdate`
- `-9272,4 +9870,0` (base): `StateUpdate`
- `-9302,1 +9897,1` (base): `StateUpdate`
- `-9317,1 +9912,1` (base): `StateUpdate`
- `-9523,1 +10118,1` (base): `StopReason`
- `-9652,4 +10246,0` (base): `SubagentCapabilities`
- `-9658,1 +10249,1` (base): `SubagentCapabilities`
- `-9675,4 +10265,0` (base): `SubagentSessionCapabilities`
- `-9688,4 +10275,4` (base): `SubagentSessionCapabilities`
- `-9693,4 +10280,14` (base): `SubagentSessionCapabilities`
- `-9701,4 +10297,0` (base): `SubagentUpdate`
- `-9741,1 +10334,1` (base): `SubagentUpdate`
- `-9882,1 +10475,1` (base): `Terminal`
- `-10044,1 +10637,1` (base): `ToolCall`
- `-10047,1 +10640,1` (base): `ToolCall`
- `-10126,1 +10719,1` (base): `ToolCallContent`
- `-10151,1 +10744,1` (base): `ToolCallContent`
- `-10153,1 +10746,2` (base): `ToolCallContent`
- `-10155,1 +10749,1` (base): `ToolCallContent`
- `-10278,1 +10872,1` (base): `ToolCallUpdate`
- `-10281,1 +10875,1` (base): `ToolCallUpdate`
- `-10347,4 +10940,0` (base): `UnknownStateUpdate`

### `docs/protocol/v1/draft/session-config-options.mdx` (modified)

- `-222,7 +222,7` (base): `Option categories`
- `-234,1 +234,1` (base): `Option categories > Speed options (unstable)`
- `-296,3 +296,3` (base): `Setting a config option > From the Client`
- `-475,1 +475,1` (base): `Options before a session exists (unstable)`
- `-498,2 +498,3` (base): `Options before a session exists (unstable) > Querying options`
- `-535,1 +536,1` (base): `Options before a session exists (unstable) > Querying options`
- `-541,1 +542,3` (base): `Options before a session exists (unstable) > Initial values`
- `-559,1 +562,1` (base): `Options before a session exists (unstable) > Initial values`
- `-583,1 +586,1` (base): `Relationship to session modes`

### `docs/protocol/v1/draft/session-delete.mdx` (modified)

- `-8,1 +8,1` (base): `(intro)`
- `-88,1 +88,1` (base): `Semantics`

### `docs/protocol/v1/draft/session-fork.mdx` (added)

- `-0,0 +1,130` (target): `(intro)` | `Checking support` | `Forking a session` | `The new session` | `The fork point` | `The fork point > Forking at a cursor` | `The fork point > Forking without a cursor` | `Errors`

### `docs/protocol/v1/draft/session-list.mdx` (modified)

- `-10,1 +10,1` (base): `(intro)`
- `-63,1 +63,3` (base): `Checking support`
- `-114,1 +116,1` (base): `Listing sessions`
- `-155,1 +157,1` (base): `Listing sessions`
- `-179,1 +181,1` (base): `Updating session metadata`
- `-210,1 +212,2` (base): `Updating session metadata`
- `-225,1 +228,1` (base): `Interaction with other session methods`

### `docs/protocol/v1/draft/session-setup.mdx` (modified)

- `-6,1 +6,1` (base): `(intro)`
- `-8,1 +8,1` (base): `(intro)`
- `-146,1 +146,1` (base): `Loading sessions > Loading a session`
- `-150,1 +150,1` (base): `Loading sessions > Loading a session`
- `-343,1 +343,1` (base): `Closing active sessions > Closing a session`
- `-390,1 +390,1` (base): `Additional workspace roots`
- `-430,1 +430,1` (base): `System prompt`
- `-515,1 +515,1` (base): `MCP servers > Transport types > Stdio transport`

### `docs/protocol/v1/draft/session-titles.mdx` (added)

- `-0,0 +1,117` (target): `(intro)` | `Checking support` | `Setting a title` | `Normalization` | `Errors` | `Generated titles` | `Reporting the new title`

### `docs/protocol/v1/draft/subagents.mdx` (modified)

- `-6,2 +5,0` (base): `(intro)`
- `-59,1 +57,1` (base): `Checking support`
- `-61,1 +59,1` (base): `Checking support`
- `-94,1 +92,1` (base): `Announcing a child session`
- `-95,0 +94,1` (target): `Announcing a child session`
- `-97,1 +96,1` (base): `Announcing a child session`
- `-158,0 +158,2` (target): `Announcing a child session > What the Agent exposes`
- `-224,1 +225,1` (base): `Child session updates`
- `-278,1 +279,1` (base): `Messages between sessions`
- `-318,1 +319,1` (base): `Messages between sessions > Session references in tool calls`
- `-406,1 +407,8` (base): `Work state`
- `-470,1 +478,1` (base): `Cancellation > Pending requests`
- `-484,1 +492,1` (base): `Forking the parent (unstable)`
- `-522,1 +530,1` (base): `Loading and resuming > What the Agent sends`

### `docs/protocol/v1/draft/tool-calls.mdx` (modified)

- `-133,2 +133,1` (base): `Updating`
- `-337,1 +336,1` (base): `Content > Sessions (unstable)`
- `-339,1 +338,1` (base): `Content > Sessions (unstable)`
- `-350,1 +349,1` (base): `Content > Sessions (unstable)`
- `-358,3 +357,3` (base): `Content > Sessions (unstable)`


## 3. Core hits

- `docs/protocol/v1/draft/overview.mdx` (whole doc): `-7,0 +8,2`, `-56,1 +58,1`, `-91,0 +94,34`, `-100,0 +137,9`, `-108,0 +154,18`, `-210,0 +274,9`, `-222,0 +295,3`, `-224,0 +300,1`, `-227,1 +303,1`; code: `src/tck/v1/conformance/test_jsonrpc.py`, `src/tck/v1/conformance/test_prompt.py`, `src/tck/v1/validation.py`
- `docs/protocol/v1/draft/extensibility.mdx` (whole doc): `-37,1 +37,1`, `-84,1 +84,1`; code: `src/tck/v1/conformance/test_extensibility.py`, `src/tck/v1/conformance/test_jsonrpc.py`, `src/tck/v1/validation.py`
- `docs/protocol/v1/draft/initialization.mdx` (whole doc): `-125,1 +125,1`, `-175,4 +175,3`, `-186,1 +185,1`, `-197,1 +196,1`, `-215,1 +214,1`, `-232,1 +231,1`, `-243,0 +243,14`, `-254,1 +267,1`, `-294,1 +307,1`, `-306,1 +319,1`, `-308,6 +321,7`, `-316,2 +330,2`, `-333,0 +348,10`, `-337,0 +362,14`, `-368,0 +407,6`, `-377,4 +421,2`, `-392,0 +435,6`, `-398,0 +447,8`, `-437,2 +493,2`, `-440,3 +496,14`, `-446,1 +513,1`; code: `src/tck/common/plugin.py`, `src/tck/v1/conformance/test_initialize.py`, `src/tck/v1/conformance/test_prompt_capabilities.py`, `src/tck/v1/conformance/_helpers.py`
- `docs/protocol/v1/draft/session-setup.mdx` (section `(intro)`): `-6,1 +6,1`, `-8,1 +8,1`; code: `src/tck/v1/conformance/test_session.py`, `src/tck/v1/conformance/_helpers.py`
- `docs/protocol/v1/draft/prompt-turn.mdx` (section `Session updates`): `-14,23 +14,23`, `-42,1 +42,1`, `-44,1 +44,1`, `-101,3 +101,3`; code: `src/tck/v1/conformance/test_prompt.py`, `src/tck/v1/conformance/test_cancel.py`, `src/tck/v1/conformance/_helpers.py`
- `docs/protocol/v1/draft/prompt-turn.mdx` (section `Stop reasons`): `-817,1 +798,1`; code: `src/tck/v1/conformance/test_prompt.py`, `src/tck/v1/conformance/test_cancel.py`, `src/tck/v1/conformance/_helpers.py`
- `docs/protocol/v1/draft/error.mdx` (whole doc): `-37,1 +37,1`, `-47,1 +47,1`, `-49,1 +49,1`, `-57,1 +57,3`, `-68,0 +71,1`, `-70,1 +73,3`; code: `src/tck/v1/protocol.py`, `src/tck/v1/conformance/test_jsonrpc.py`, `src/tck/v1/conformance/test_diagnostics.py`, `src/tck/v1/conformance/test_informational.py`, `src/tck/v1/conformance/test_errors.py`, `src/tck/v1/conformance/test_session_capabilities.py`, `src/tck/v1/conformance/_helpers.py`

## 4. Schema

`$defs` compared between base and target `schema/v1/schema.unstable.json` (`(root)` = everything outside `$defs`).

- Added: `CursorRewindCapabilities`, `QuotaCapabilities`, `QuotaMeter`, `QuotaMeterId`, `QuotaMeterStatus`, `QuotaPool`, `QuotaPoolId`, `QuotaPoolState`, `QuotaStatusRequest`, `QuotaStatusResponse`, `QuotaStatusUpdateNotification`, `RewindSessionRequest`, `RewindSessionResponse`, `SessionRewindCapabilities`, `SessionRewound`
- Removed: none
- Changed: `(root)`, `AgentAuthCapabilities`, `AgentCapabilities`, `AgentNotification`, `AgentResponse`, `AuthAccount`, `AuthCapabilities`, `AuthState`, `AuthStatusCapabilities`, `AuthStatusRequest`, `AuthStatusResponse`, `AuthStatusUpdateNotification`, `CancelRequestNotification`, `ClientCapabilities`, `ClientNotification`, `ClientRequest`, `ClientSessionCapabilities`, `CreateElicitationRequest`, `CreateElicitationResponse`, `CursorCapabilities`, `ElicitationPropertySchema`, `ElicitationSchema`, `Error`, `ErrorCode`, `ErrorStopReason`, `FileSystemCapabilities`, `ForkSessionRequest`, `ForkSessionResponse`, `IdleStateUpdate`, `Implementation`, `InitialSessionConfigOption`, `InitializeResponse`, `LoadSessionRequest`, `McpServer`, `MessageMcpRequest`, `MessageMcpResponse`, `NewSessionRequest`, `Plan`, `PlanCapabilities`, `PlanId`, `PlanItems`, `PlanMarkdown`, `PlanRemoved`, `PlanUpdate`, `PlanUpdateContent`, `PromptSuggestionsUpdate`, `ProviderInfo`, `ResumeSessionRequest`, `SessionCancelCapabilities`, `SessionCapabilities`, `SessionConfigOptionCategory`, `SessionInfo`, `SessionMessage`, `SessionMessageChunk`, `SessionOptionsRequest`, `SessionOptionsResponse`, `SessionReference`, `SessionTitleCapabilities`, `SessionUpdate`, `SetSessionConfigOptionRequest`, `SetSessionTitleRequest`, `SetSessionTitleResponse`, `StateUpdate`, `StopReason`, `SubagentCapabilities`, `SubagentSessionCapabilities`, `SubagentUpdate`, `Terminal`, `ToolCallContent`, `UnknownStateUpdate`
- `$ref` closure (22 defs that transitively reference a changed def):
  - `AgentRequest` -> `CreateElicitationRequest`, `ElicitationPropertySchema`, `ElicitationSchema`, `MessageMcpRequest`, `SessionReference`, `Terminal`, `ToolCallContent`
  - `ClientResponse` -> `CreateElicitationResponse`, `Error`, `ErrorCode`, `MessageMcpResponse`
  - `ConfigOptionUpdate` -> `SessionConfigOptionCategory`
  - `CursorUpdate` -> `CursorCapabilities`, `CursorRewindCapabilities`
  - `ElicitationFormMode` -> `ElicitationPropertySchema`, `ElicitationSchema`
  - `InitializeProxyRequest` -> `AuthCapabilities`, `ClientCapabilities`, `ClientSessionCapabilities`, `FileSystemCapabilities`, `Implementation`, `PlanCapabilities`, `SessionRewindCapabilities`, `SubagentCapabilities`
  - `InitializeProxyResponse` -> `AgentAuthCapabilities`, `AgentCapabilities`, `AuthStatusCapabilities`, `Implementation`, `InitializeResponse`, `QuotaCapabilities`, `SessionCapabilities`, `SessionTitleCapabilities`
  - `InitializeRequest` -> `AuthCapabilities`, `ClientCapabilities`, `ClientSessionCapabilities`, `FileSystemCapabilities`, `Implementation`, `PlanCapabilities`, `SessionRewindCapabilities`, `SubagentCapabilities`
  - `ListProvidersResponse` -> `ProviderInfo`
  - `ListSessionsResponse` -> `SessionInfo`
  - `LoadSessionResponse` -> `SessionConfigOptionCategory`
  - `NewSessionResponse` -> `SessionConfigOptionCategory`
  - `PromptResponse` -> `StopReason`
  - `ProxyRequest` -> `AuthCapabilities`, `ClientCapabilities`, `ClientSessionCapabilities`, `FileSystemCapabilities`, `Implementation`, `PlanCapabilities`, `SessionRewindCapabilities`, `SubagentCapabilities`
  - `ProxyResponse` -> `AgentAuthCapabilities`, `AgentCapabilities`, `AuthStatusCapabilities`, `Error`, `ErrorCode`, `Implementation`, `InitializeResponse`, `QuotaCapabilities` and 2 more
  - `RequestPermissionRequest` -> `SessionReference`, `Terminal`, `ToolCallContent`
  - `ResumeSessionResponse` -> `SessionConfigOptionCategory`
  - `SessionConfigOption` -> `SessionConfigOptionCategory`
  - `SessionNotification` -> `CursorCapabilities`, `CursorRewindCapabilities`, `Error`, `ErrorCode`, `ErrorStopReason`, `IdleStateUpdate`, `Plan`, `PlanId` and 19 more
  - `SetSessionConfigOptionResponse` -> `SessionConfigOptionCategory`
  - `ToolCall` -> `SessionReference`, `Terminal`, `ToolCallContent`
  - `ToolCallUpdate` -> `SessionReference`, `Terminal`, `ToolCallContent`
- Core `$defs` hit: `ErrorCode` (changed directly); `SessionUpdate` (changed directly); `AgentCapabilities` (changed directly); `ClientCapabilities` (changed directly)

## 5. Link fan-out

Docs under `docs/protocol/v1/draft/` at target that link to a changed doc.

### `docs/protocol/v1/draft/agent-plan.mdx`

- `docs/protocol/v1/draft/initialization.mdx:183` `#plan-operations` (changed section)
- `docs/protocol/v1/draft/overview.mdx:292`
- `docs/protocol/v1/draft/prompt-turn.mdx:24`
- `docs/protocol/v1/draft/prompt-turn.mdx:25` `#plan-operations` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:26` `#removing-plans` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:251`
- `docs/protocol/v1/draft/schema.mdx:6905`
- `docs/protocol/v1/draft/schema.mdx:6950` `#plan-entries` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:6981` `#plan-entries` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:7002` `#plan-entries` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:9267`
- `docs/protocol/v1/draft/subagents.mdx:225`

### `docs/protocol/v1/draft/authentication.mdx`

- `docs/protocol/v1/draft/error.mdx:34`
- `docs/protocol/v1/draft/initialization.mdx:129`
- `docs/protocol/v1/draft/initialization.mdx:416` `#logging-out` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:421` `#authentication-status` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:425`
- `docs/protocol/v1/draft/overview.mdx:133` `#logging-out` (changed section)
- `docs/protocol/v1/draft/overview.mdx:142` `#authentication-status` (changed section)
- `docs/protocol/v1/draft/overview.mdx:279` `#status-updates` (changed section)
- `docs/protocol/v1/draft/schema.mdx:27` `#querying-the-status` (changed section)
- `docs/protocol/v1/draft/schema.mdx:41` `#querying-the-status` (changed section)
- `docs/protocol/v1/draft/schema.mdx:62` `#querying-the-status` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1970` `#status-updates` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1984` `#status-updates` (changed section)
- `docs/protocol/v1/draft/schema.mdx:3419` `#accounts` (changed section)
- `docs/protocol/v1/draft/schema.mdx:3655` `#states` (changed section)
- `docs/protocol/v1/draft/schema.mdx:3692` `#authentication-status` (changed section)
- `docs/protocol/v1/draft/security.mdx:66` `#launch-safety` (unchanged section)
- `docs/protocol/v1/draft/session-setup.mdx:10`

### `docs/protocol/v1/draft/cancellation.mdx`

- `docs/protocol/v1/draft/error.mdx:33`
- `docs/protocol/v1/draft/schema.mdx:3226`
- `docs/protocol/v1/draft/schema.mdx:3232`
- `docs/protocol/v1/draft/subagents.mdx:477`

### `docs/protocol/v1/draft/elicitation.mdx`

- `docs/protocol/v1/draft/initialization.mdx:168`
- `docs/protocol/v1/draft/overview.mdx:259`
- `docs/protocol/v1/draft/overview.mdx:270` `#url-completion` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:2019` `#url-completion` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:2048`
- `docs/protocol/v1/draft/security.mdx:70`
- `docs/protocol/v1/draft/subagents.mdx:474` `#responses` (unchanged section)

### `docs/protocol/v1/draft/error.mdx`

- `docs/protocol/v1/draft/overview.mdx:320`
- `docs/protocol/v1/draft/session-fork.mdx:127` `#unstable-features` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:359` `#unknown-sessions` (changed section)

### `docs/protocol/v1/draft/extensibility.mdx`

- `docs/protocol/v1/draft/initialization.mdx:115` `#advertising-custom-capabilities` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:334`
- `docs/protocol/v1/draft/overview.mdx:342`
- `docs/protocol/v1/draft/schema.mdx:52`
- `docs/protocol/v1/draft/schema.mdx:73`
- `docs/protocol/v1/draft/schema.mdx:120`
- `docs/protocol/v1/draft/schema.mdx:141`
- `docs/protocol/v1/draft/schema.mdx:176`
- `docs/protocol/v1/draft/schema.mdx:212`
- `docs/protocol/v1/draft/schema.mdx:263`
- `docs/protocol/v1/draft/schema.mdx:280`
- `docs/protocol/v1/draft/schema.mdx:313`
- `docs/protocol/v1/draft/schema.mdx:358`
- `docs/protocol/v1/draft/schema.mdx:382`
- `docs/protocol/v1/draft/schema.mdx:412`
- `docs/protocol/v1/draft/schema.mdx:433`
- `docs/protocol/v1/draft/schema.mdx:468`
- `docs/protocol/v1/draft/schema.mdx:502`
- `docs/protocol/v1/draft/schema.mdx:539`
- `docs/protocol/v1/draft/schema.mdx:563`
- `docs/protocol/v1/draft/schema.mdx:608`
- `docs/protocol/v1/draft/schema.mdx:632`
- `docs/protocol/v1/draft/schema.mdx:669`
- `docs/protocol/v1/draft/schema.mdx:705`
- `docs/protocol/v1/draft/schema.mdx:725`
- `docs/protocol/v1/draft/schema.mdx:751`
- `docs/protocol/v1/draft/schema.mdx:771`
- `docs/protocol/v1/draft/schema.mdx:817`
- `docs/protocol/v1/draft/schema.mdx:911`
- `docs/protocol/v1/draft/schema.mdx:951`
- `docs/protocol/v1/draft/schema.mdx:986`
- `docs/protocol/v1/draft/schema.mdx:1029`
- `docs/protocol/v1/draft/schema.mdx:1096`
- `docs/protocol/v1/draft/schema.mdx:1141`
- `docs/protocol/v1/draft/schema.mdx:1205`
- `docs/protocol/v1/draft/schema.mdx:1260`
- `docs/protocol/v1/draft/schema.mdx:1309`
- `docs/protocol/v1/draft/schema.mdx:1359`
- `docs/protocol/v1/draft/schema.mdx:1397`
- `docs/protocol/v1/draft/schema.mdx:1440`
- `docs/protocol/v1/draft/schema.mdx:1507`
- `docs/protocol/v1/draft/schema.mdx:1568`
- `docs/protocol/v1/draft/schema.mdx:1600`
- `docs/protocol/v1/draft/schema.mdx:1622`
- `docs/protocol/v1/draft/schema.mdx:1682`
- `docs/protocol/v1/draft/schema.mdx:1719`
- `docs/protocol/v1/draft/schema.mdx:1742`
- `docs/protocol/v1/draft/schema.mdx:1779`
- `docs/protocol/v1/draft/schema.mdx:1809`
- `docs/protocol/v1/draft/schema.mdx:1854`
- `docs/protocol/v1/draft/schema.mdx:1881`
- `docs/protocol/v1/draft/schema.mdx:1927`
- `docs/protocol/v1/draft/schema.mdx:1951`
- `docs/protocol/v1/draft/schema.mdx:1995`
- `docs/protocol/v1/draft/schema.mdx:2036`
- `docs/protocol/v1/draft/schema.mdx:2069`
- `docs/protocol/v1/draft/schema.mdx:2275`
- `docs/protocol/v1/draft/schema.mdx:2370`
- `docs/protocol/v1/draft/schema.mdx:2405`
- `docs/protocol/v1/draft/schema.mdx:2437`
- `docs/protocol/v1/draft/schema.mdx:2463`
- `docs/protocol/v1/draft/schema.mdx:2501`
- `docs/protocol/v1/draft/schema.mdx:2619`
- `docs/protocol/v1/draft/schema.mdx:2660`
- `docs/protocol/v1/draft/schema.mdx:2686`
- `docs/protocol/v1/draft/schema.mdx:2725`
- `docs/protocol/v1/draft/schema.mdx:2766`
- `docs/protocol/v1/draft/schema.mdx:2811`
- `docs/protocol/v1/draft/schema.mdx:2847`
- `docs/protocol/v1/draft/schema.mdx:2870`
- `docs/protocol/v1/draft/schema.mdx:2897`
- `docs/protocol/v1/draft/schema.mdx:2920`
- `docs/protocol/v1/draft/schema.mdx:2962`
- `docs/protocol/v1/draft/schema.mdx:2985`
- `docs/protocol/v1/draft/schema.mdx:3009`
- `docs/protocol/v1/draft/schema.mdx:3032`
- `docs/protocol/v1/draft/schema.mdx:3127`
- `docs/protocol/v1/draft/schema.mdx:3176`
- `docs/protocol/v1/draft/schema.mdx:3243`
- `docs/protocol/v1/draft/schema.mdx:3263`
- `docs/protocol/v1/draft/schema.mdx:3300`
- `docs/protocol/v1/draft/schema.mdx:3370`
- `docs/protocol/v1/draft/schema.mdx:3396`
- `docs/protocol/v1/draft/schema.mdx:3430`
- `docs/protocol/v1/draft/schema.mdx:3488`
- `docs/protocol/v1/draft/schema.mdx:3522`
- `docs/protocol/v1/draft/schema.mdx:3560`
- `docs/protocol/v1/draft/schema.mdx:3591`
- `docs/protocol/v1/draft/schema.mdx:3629`
- `docs/protocol/v1/draft/schema.mdx:3703`
- `docs/protocol/v1/draft/schema.mdx:3720`
- `docs/protocol/v1/draft/schema.mdx:3748`
- `docs/protocol/v1/draft/schema.mdx:3768`
- `docs/protocol/v1/draft/schema.mdx:3788`
- `docs/protocol/v1/draft/schema.mdx:3816`
- `docs/protocol/v1/draft/schema.mdx:3835`
- `docs/protocol/v1/draft/schema.mdx:3875`
- `docs/protocol/v1/draft/schema.mdx:3946`
- `docs/protocol/v1/draft/schema.mdx:4135`
- `docs/protocol/v1/draft/schema.mdx:4155`
- `docs/protocol/v1/draft/schema.mdx:4192`
- `docs/protocol/v1/draft/schema.mdx:4220`
- `docs/protocol/v1/draft/schema.mdx:4254`
- `docs/protocol/v1/draft/schema.mdx:4285`
- `docs/protocol/v1/draft/schema.mdx:4330`
- `docs/protocol/v1/draft/schema.mdx:4359`
- `docs/protocol/v1/draft/schema.mdx:4386`
- `docs/protocol/v1/draft/schema.mdx:4412`
- `docs/protocol/v1/draft/schema.mdx:4445`
- `docs/protocol/v1/draft/schema.mdx:4471`
- `docs/protocol/v1/draft/schema.mdx:4497`
- `docs/protocol/v1/draft/schema.mdx:4523`
- `docs/protocol/v1/draft/schema.mdx:4549`
- `docs/protocol/v1/draft/schema.mdx:4575`
- `docs/protocol/v1/draft/schema.mdx:4663`
- `docs/protocol/v1/draft/schema.mdx:4698`
- `docs/protocol/v1/draft/schema.mdx:4727`
- `docs/protocol/v1/draft/schema.mdx:4763`
- `docs/protocol/v1/draft/schema.mdx:4794`
- `docs/protocol/v1/draft/schema.mdx:4815`
- `docs/protocol/v1/draft/schema.mdx:4887`
- `docs/protocol/v1/draft/schema.mdx:4927`
- `docs/protocol/v1/draft/schema.mdx:4988`
- `docs/protocol/v1/draft/schema.mdx:5074`
- `docs/protocol/v1/draft/schema.mdx:5152`
- `docs/protocol/v1/draft/schema.mdx:5204`
- `docs/protocol/v1/draft/schema.mdx:5256`
- `docs/protocol/v1/draft/schema.mdx:5296`
- `docs/protocol/v1/draft/schema.mdx:5403`
- `docs/protocol/v1/draft/schema.mdx:5487`
- `docs/protocol/v1/draft/schema.mdx:5560`
- `docs/protocol/v1/draft/schema.mdx:5586`
- `docs/protocol/v1/draft/schema.mdx:5612`
- `docs/protocol/v1/draft/schema.mdx:5643`
- `docs/protocol/v1/draft/schema.mdx:5672`
- `docs/protocol/v1/draft/schema.mdx:5801`
- `docs/protocol/v1/draft/schema.mdx:5809`
- `docs/protocol/v1/draft/schema.mdx:5817`
- `docs/protocol/v1/draft/schema.mdx:5834`
- `docs/protocol/v1/draft/schema.mdx:5863`
- `docs/protocol/v1/draft/schema.mdx:6023`
- `docs/protocol/v1/draft/schema.mdx:6054`
- `docs/protocol/v1/draft/schema.mdx:6097`
- `docs/protocol/v1/draft/schema.mdx:6156`
- `docs/protocol/v1/draft/schema.mdx:6244`
- `docs/protocol/v1/draft/schema.mdx:6261`
- `docs/protocol/v1/draft/schema.mdx:6346`
- `docs/protocol/v1/draft/schema.mdx:6377`
- `docs/protocol/v1/draft/schema.mdx:6413`
- `docs/protocol/v1/draft/schema.mdx:6445`
- `docs/protocol/v1/draft/schema.mdx:6484`
- `docs/protocol/v1/draft/schema.mdx:6524`
- `docs/protocol/v1/draft/schema.mdx:6550`
- `docs/protocol/v1/draft/schema.mdx:6576`
- `docs/protocol/v1/draft/schema.mdx:6616`
- `docs/protocol/v1/draft/schema.mdx:6660`
- `docs/protocol/v1/draft/schema.mdx:6685`
- `docs/protocol/v1/draft/schema.mdx:6811`
- `docs/protocol/v1/draft/schema.mdx:6858`
- `docs/protocol/v1/draft/schema.mdx:6916`
- `docs/protocol/v1/draft/schema.mdx:6940`
- `docs/protocol/v1/draft/schema.mdx:6961`
- `docs/protocol/v1/draft/schema.mdx:7037`
- `docs/protocol/v1/draft/schema.mdx:7064`
- `docs/protocol/v1/draft/schema.mdx:7095`
- `docs/protocol/v1/draft/schema.mdx:7115`
- `docs/protocol/v1/draft/schema.mdx:7138`
- `docs/protocol/v1/draft/schema.mdx:7168`
- `docs/protocol/v1/draft/schema.mdx:7216`
- `docs/protocol/v1/draft/schema.mdx:7258`
- `docs/protocol/v1/draft/schema.mdx:7295`
- `docs/protocol/v1/draft/schema.mdx:7321`
- `docs/protocol/v1/draft/schema.mdx:7367`
- `docs/protocol/v1/draft/schema.mdx:7390`
- `docs/protocol/v1/draft/schema.mdx:7422`
- `docs/protocol/v1/draft/schema.mdx:7464`
- `docs/protocol/v1/draft/schema.mdx:7501`
- `docs/protocol/v1/draft/schema.mdx:7538`
- `docs/protocol/v1/draft/schema.mdx:7562`
- `docs/protocol/v1/draft/schema.mdx:7587`
- `docs/protocol/v1/draft/schema.mdx:7721`
- `docs/protocol/v1/draft/schema.mdx:7869`
- `docs/protocol/v1/draft/schema.mdx:7909`
- `docs/protocol/v1/draft/schema.mdx:7975`
- `docs/protocol/v1/draft/schema.mdx:8000`
- `docs/protocol/v1/draft/schema.mdx:8024`
- `docs/protocol/v1/draft/schema.mdx:8077`
- `docs/protocol/v1/draft/schema.mdx:8102`
- `docs/protocol/v1/draft/schema.mdx:8224`
- `docs/protocol/v1/draft/schema.mdx:8265`
- `docs/protocol/v1/draft/schema.mdx:8375`
- `docs/protocol/v1/draft/schema.mdx:8424`
- `docs/protocol/v1/draft/schema.mdx:8450`
- `docs/protocol/v1/draft/schema.mdx:8510`
- `docs/protocol/v1/draft/schema.mdx:8533`
- `docs/protocol/v1/draft/schema.mdx:8561`
- `docs/protocol/v1/draft/schema.mdx:8612`
- `docs/protocol/v1/draft/schema.mdx:8637`
- `docs/protocol/v1/draft/schema.mdx:8730`
- `docs/protocol/v1/draft/schema.mdx:8762`
- `docs/protocol/v1/draft/schema.mdx:8792`
- `docs/protocol/v1/draft/schema.mdx:8815`
- `docs/protocol/v1/draft/schema.mdx:8837`
- `docs/protocol/v1/draft/schema.mdx:8894`
- `docs/protocol/v1/draft/schema.mdx:8962`
- `docs/protocol/v1/draft/schema.mdx:8982`
- `docs/protocol/v1/draft/schema.mdx:9008`
- `docs/protocol/v1/draft/schema.mdx:9036`
- `docs/protocol/v1/draft/schema.mdx:9057`
- `docs/protocol/v1/draft/schema.mdx:9081`
- `docs/protocol/v1/draft/schema.mdx:9111`
- `docs/protocol/v1/draft/schema.mdx:9141`
- `docs/protocol/v1/draft/schema.mdx:9171`
- `docs/protocol/v1/draft/schema.mdx:9224`
- `docs/protocol/v1/draft/schema.mdx:9276`
- `docs/protocol/v1/draft/schema.mdx:9304`
- `docs/protocol/v1/draft/schema.mdx:9328`
- `docs/protocol/v1/draft/schema.mdx:9351`
- `docs/protocol/v1/draft/schema.mdx:9376`
- `docs/protocol/v1/draft/schema.mdx:9399`
- `docs/protocol/v1/draft/schema.mdx:9422`
- `docs/protocol/v1/draft/schema.mdx:9448`
- `docs/protocol/v1/draft/schema.mdx:9606`
- `docs/protocol/v1/draft/schema.mdx:9681`
- `docs/protocol/v1/draft/schema.mdx:9715`
- `docs/protocol/v1/draft/schema.mdx:10160`
- `docs/protocol/v1/draft/schema.mdx:10185`
- `docs/protocol/v1/draft/schema.mdx:10329`
- `docs/protocol/v1/draft/schema.mdx:10407`
- `docs/protocol/v1/draft/schema.mdx:10488`
- `docs/protocol/v1/draft/schema.mdx:10508`
- `docs/protocol/v1/draft/schema.mdx:10540`
- `docs/protocol/v1/draft/schema.mdx:10563`
- `docs/protocol/v1/draft/schema.mdx:10591`
- `docs/protocol/v1/draft/schema.mdx:10616`
- `docs/protocol/v1/draft/schema.mdx:10674`
- `docs/protocol/v1/draft/schema.mdx:10697`
- `docs/protocol/v1/draft/schema.mdx:10730`
- `docs/protocol/v1/draft/schema.mdx:10758`
- `docs/protocol/v1/draft/schema.mdx:10795`
- `docs/protocol/v1/draft/schema.mdx:10853`
- `docs/protocol/v1/draft/schema.mdx:10977`
- `docs/protocol/v1/draft/schema.mdx:11001`
- `docs/protocol/v1/draft/schema.mdx:11054`
- `docs/protocol/v1/draft/session-list.mdx:157`
- `docs/protocol/v1/draft/session-list.mdx:213`

### `docs/protocol/v1/draft/file-system.mdx`

- `docs/protocol/v1/draft/initialization.mdx:143`
- `docs/protocol/v1/draft/overview.mdx:205` `#reading-files` (changed section)
- `docs/protocol/v1/draft/overview.mdx:213` `#writing-files` (changed section)
- `docs/protocol/v1/draft/security.mdx:12`
- `docs/protocol/v1/draft/security.mdx:69` `#security` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:263`
- `docs/protocol/v1/draft/tool-calls.mdx:10`

### `docs/protocol/v1/draft/initialization.mdx`

- `docs/protocol/v1/draft/agent-plan.mdx:10` `#plan-operations` (changed section)
- `docs/protocol/v1/draft/authentication.mdx:7`
- `docs/protocol/v1/draft/content.mdx:55` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/content.mdx:88` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/content.mdx:124` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/elicitation.mdx:27` `#client-capabilities` (changed section)
- `docs/protocol/v1/draft/file-system.mdx:10` `#client-capabilities` (changed section)
- `docs/protocol/v1/draft/overview.mdx:58`
- `docs/protocol/v1/draft/overview.mdx:339`
- `docs/protocol/v1/draft/prompt-turn.mdx:8`
- `docs/protocol/v1/draft/prompt-turn.mdx:200` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:200`
- `docs/protocol/v1/draft/prompt-turn.mdx:405` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:405` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v1/draft/schema.mdx:103`
- `docs/protocol/v1/draft/schema.mdx:157`
- `docs/protocol/v1/draft/schema.mdx:165`
- `docs/protocol/v1/draft/schema.mdx:201`
- `docs/protocol/v1/draft/schema.mdx:3289` `#agent-capabilities` (changed section)
- `docs/protocol/v1/draft/schema.mdx:3864` `#client-capabilities` (changed section)
- `docs/protocol/v1/draft/schema.mdx:5823` `#file-system` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:7205` `#prompt-capabilities` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:8091` `#session-capabilities` (changed section)
- `docs/protocol/v1/draft/session-delete.mdx:8`
- `docs/protocol/v1/draft/session-fork.mdx:10`
- `docs/protocol/v1/draft/session-list.mdx:10`
- `docs/protocol/v1/draft/session-setup.mdx:8`
- `docs/protocol/v1/draft/terminals.mdx:10` `#client-capabilities` (changed section)

### `docs/protocol/v1/draft/overview.mdx`

- `docs/protocol/v1/draft/initialization.mdx:6` `#client` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:6` `#agent` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:6` `#client` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:6` `#agent` (changed section)
- `docs/protocol/v1/draft/schema.mdx:2353` `#client` (changed section)
- `docs/protocol/v1/draft/schema.mdx:2420` `#client` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:6` `#client` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:6` `#agent` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:6` `#agent` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:6` `#client` (changed section)

### `docs/protocol/v1/draft/prompt-turn.mdx`

- `docs/protocol/v1/draft/agent-plan.mdx:8` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/cancellation.mdx:26` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/cancellation.mdx:42` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/content.mdx:10` `#1-user-message` (unchanged section)
- `docs/protocol/v1/draft/content.mdx:11` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:220` `#session-compaction` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:238` `#session-notices` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:297` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:314` `#session-cursors-unstable` (changed section)
- `docs/protocol/v1/draft/overview.mdx:80` `#1-user-message` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:178` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:287` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/overview.mdx:297` `#session-usage-updates` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:298` `#session-notices` (changed section)
- `docs/protocol/v1/draft/overview.mdx:299` `#session-compaction` (changed section)
- `docs/protocol/v1/draft/overview.mdx:301` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v1/draft/overview.mdx:302` `#session-cursors-unstable` (changed section)
- `docs/protocol/v1/draft/overview.mdx:341`
- `docs/protocol/v1/draft/schema.mdx:652` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:658` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:1340`
- `docs/protocol/v1/draft/schema.mdx:1348` `#1-user-message` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:1386` `#4-check-for-completion` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:2706` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/schema.mdx:2714` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/schema.mdx:7848` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:9067` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/schema.mdx:9788` `#session-directed-messages` (changed section)
- `docs/protocol/v1/draft/schema.mdx:9846` `#session-directed-messages` (changed section)
- `docs/protocol/v1/draft/schema.mdx:10090` `#stop-reasons` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:112` `#session-cursors-unstable` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:128` `#session-cursors-unstable` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:139` `#session-compaction` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:144` `#session-notices` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:150` `#prompt-suggestions-unstable` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:152` `#session-cursors-unstable` (changed section)
- `docs/protocol/v1/draft/session-setup.mdx:343` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/slash-commands.mdx:6`
- `docs/protocol/v1/draft/subagents.mdx:57` `#session-directed-messages` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:279` `#session-directed-messages` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:366` `#stop-reasons` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:443` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:466` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:474` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:544` `#session-notices` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:550` `#session-usage-updates` (unchanged section)
- `docs/protocol/v1/draft/tool-calls.mdx:6`
- `docs/protocol/v1/draft/tool-calls.mdx:8` `#3-agent-reports-output` (changed section)
- `docs/protocol/v1/draft/tool-calls.mdx:195` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/tool-calls.mdx:211` `#cancellation` (unchanged section)
- `docs/protocol/v1/draft/tool-calls.mdx:359` `#session-directed-messages` (changed section)

### `docs/protocol/v1/draft/schema.mdx`

- `docs/protocol/v1/draft/authentication.mdx:131` `#authmethod` (unchanged section)
- `docs/protocol/v1/draft/authentication.mdx:438` `#authstatusresponse` (changed section)
- `docs/protocol/v1/draft/cancellation.mdx:22` `#errorcode` (changed section)
- `docs/protocol/v1/draft/elicitation.mdx:193` `#elicitation%2Fcreate` (changed section)
- `docs/protocol/v1/draft/overview.mdx:55` `#initialize` (changed section)
- `docs/protocol/v1/draft/overview.mdx:63` `#authenticate` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:70` `#session%2Fnew` (changed section)
- `docs/protocol/v1/draft/overview.mdx:78` `#session%2Fprompt` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:88` `#session%2Fload` (changed section)
- `docs/protocol/v1/draft/overview.mdx:96` `#session%2Flist` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:104` `#session%2Fresume` (changed section)
- `docs/protocol/v1/draft/overview.mdx:113` `#session%2Fclose` (changed section)
- `docs/protocol/v1/draft/overview.mdx:122` `#session%2Fdelete` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:130` `#logout` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:139` `#auth%2Fstatus` (changed section)
- `docs/protocol/v1/draft/overview.mdx:148` `#session%2Fset_mode` (changed section)
- `docs/protocol/v1/draft/overview.mdx:157` `#session%2Fset_config_option` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:166` `#session%2Fset_title` (changed section)
- `docs/protocol/v1/draft/overview.mdx:176` `#session%2Fcancel` (changed section)
- `docs/protocol/v1/draft/overview.mdx:191` `#session%2Frequest_permission` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:203` `#fs%2Fread_text_file` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:211` `#fs%2Fwrite_text_file` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:219` `#terminal%2Fcreate` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:227` `#terminal%2Foutput` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:234` `#terminal%2Frelease` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:242` `#terminal%2Fwait_for_exit` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:250` `#terminal%2Fkill` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:257` `#elicitation%2Fcreate` (changed section)
- `docs/protocol/v1/draft/overview.mdx:267` `#elicitation%2Fcomplete` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:276` `#auth%2Fstatus_update` (changed section)
- `docs/protocol/v1/draft/overview.mdx:285` `#session%2Fupdate` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:38` `#sessionupdate` (changed section)
- `docs/protocol/v1/draft/session-modes.mdx:83` `#session%2Fset_mode` (changed section)

### `docs/protocol/v1/draft/session-config-options.mdx`

- `docs/protocol/v1/draft/error.mdx:71` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:202`
- `docs/protocol/v1/draft/overview.mdx:161` `#from-the-client` (changed section)
- `docs/protocol/v1/draft/overview.mdx:295` `#from-the-agent` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:29` `#from-the-agent` (unchanged section)
- `docs/protocol/v1/draft/session-modes.mdx:8`
- `docs/protocol/v1/draft/session-setup.mdx:456` `#options-before-a-session-exists-unstable` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:270` `#from-the-agent` (unchanged section)

### `docs/protocol/v1/draft/session-delete.mdx`

- `docs/protocol/v1/draft/error.mdx:55`
- `docs/protocol/v1/draft/initialization.mdx:442`
- `docs/protocol/v1/draft/overview.mdx:124`
- `docs/protocol/v1/draft/session-list.mdx:63`
- `docs/protocol/v1/draft/subagents.mdx:488`

### `docs/protocol/v1/draft/session-fork.mdx`

- `docs/protocol/v1/draft/initialization.mdx:494`
- `docs/protocol/v1/draft/prompt-turn.mdx:633`
- `docs/protocol/v1/draft/prompt-turn.mdx:682` `#forking-at-a-cursor` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:492`

### `docs/protocol/v1/draft/session-list.mdx`

- `docs/protocol/v1/draft/error.mdx:72` `#archived-sessions-unstable` (unchanged section)
- `docs/protocol/v1/draft/initialization.mdx:436`
- `docs/protocol/v1/draft/initialization.mdx:460` `#archived-sessions-unstable` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:98`
- `docs/protocol/v1/draft/overview.mdx:296` `#updating-session-metadata` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:30` `#updating-session-metadata` (changed section)
- `docs/protocol/v1/draft/session-titles.mdx:8`
- `docs/protocol/v1/draft/session-titles.mdx:8` `#updating-session-metadata` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:139` `#updating-session-metadata` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:438`

### `docs/protocol/v1/draft/session-setup.mdx`

- `docs/protocol/v1/draft/error.mdx:49` `#system-prompt` (changed section)
- `docs/protocol/v1/draft/error.mdx:55` `#closing-active-sessions` (changed section)
- `docs/protocol/v1/draft/file-system.mdx:50` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/file-system.mdx:97` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/file-system.mdx:127` `#workspace-root-security` (unchanged section)
- `docs/protocol/v1/draft/initialization.mdx:339` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:474` `#system-prompt` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:500` `#resuming-sessions` (unchanged section)
- `docs/protocol/v1/draft/initialization.mdx:507` `#closing-active-sessions` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:543`
- `docs/protocol/v1/draft/overview.mdx:73` `#creating-a-session` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:90` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/overview.mdx:107` `#resuming-sessions` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:116` `#closing-active-sessions` (changed section)
- `docs/protocol/v1/draft/overview.mdx:340`
- `docs/protocol/v1/draft/prompt-turn.mdx:8`
- `docs/protocol/v1/draft/prompt-turn.mdx:40` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:195` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:565` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:674` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1010` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1018` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1124`
- `docs/protocol/v1/draft/schema.mdx:1130` `#creating-a-session` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:1194` `#creating-a-session` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:6330` `#mcp-servers` (changed section)
- `docs/protocol/v1/draft/schema.mdx:8544` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/security.mdx:37` `#workspace-root-security` (unchanged section)
- `docs/protocol/v1/draft/security.mdx:51` `#system-prompt` (changed section)
- `docs/protocol/v1/draft/security.mdx:65` `#workspace-root-security` (unchanged section)
- `docs/protocol/v1/draft/security.mdx:67` `#security` (unchanged section)
- `docs/protocol/v1/draft/session-config-options.mdx:17`
- `docs/protocol/v1/draft/session-fork.mdx:63` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/session-fork.mdx:65` `#working-directory` (unchanged section)
- `docs/protocol/v1/draft/session-fork.mdx:65` `#mcp-servers` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:65` `#additional-workspace-roots` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:65` `#system-prompt` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:65` `#initial-config-option-values-unstable` (unchanged section)
- `docs/protocol/v1/draft/session-fork.mdx:99` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/session-list.mdx:228` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/session-list.mdx:259` `#closing-active-sessions` (changed section)
- `docs/protocol/v1/draft/session-modes.mdx:17`
- `docs/protocol/v1/draft/subagents.mdx:233` `#working-directory` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:263` `#workspace-root-security` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:483` `#closing-active-sessions` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:508` `#loading-sessions` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:508` `#resuming-sessions` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:536` `#loading-a-session` (changed section)
- `docs/protocol/v1/draft/terminals.mdx:54` `#session-id` (unchanged section)
- `docs/protocol/v1/draft/terminals.mdx:288` `#workspace-root-security` (unchanged section)
- `docs/protocol/v1/draft/tool-calls.mdx:387` `#workspace-root-security` (unchanged section)

### `docs/protocol/v1/draft/session-titles.mdx`

- `docs/protocol/v1/draft/error.mdx:57` `#errors` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:448`
- `docs/protocol/v1/draft/overview.mdx:168`
- `docs/protocol/v1/draft/schema.mdx:1768` `#setting-a-title` (changed section)
- `docs/protocol/v1/draft/schema.mdx:1798` `#setting-a-title` (changed section)
- `docs/protocol/v1/draft/schema.mdx:9046` `#checking-support` (changed section)
- `docs/protocol/v1/draft/session-list.mdx:65`

### `docs/protocol/v1/draft/subagents.mdx`

- `docs/protocol/v1/draft/error.mdx:59`
- `docs/protocol/v1/draft/error.mdx:59` `#restricted-methods` (unchanged section)
- `docs/protocol/v1/draft/initialization.mdx:253`
- `docs/protocol/v1/draft/overview.mdx:300`
- `docs/protocol/v1/draft/prompt-turn.mdx:19`
- `docs/protocol/v1/draft/prompt-turn.mdx:105`
- `docs/protocol/v1/draft/prompt-turn.mdx:113` `#messages-from-a-parent-to-a-child` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:717` `#usage-and-cost` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:3923`
- `docs/protocol/v1/draft/schema.mdx:5893` `#work-state` (changed section)
- `docs/protocol/v1/draft/schema.mdx:9706`
- `docs/protocol/v1/draft/schema.mdx:9914` `#work-state` (changed section)
- `docs/protocol/v1/draft/session-fork.mdx:130` `#forking-the-parent-unstable` (changed section)
- `docs/protocol/v1/draft/tool-calls.mdx:339`

### `docs/protocol/v1/draft/tool-calls.mdx`

- `docs/protocol/v1/draft/content.mdx:12`
- `docs/protocol/v1/draft/overview.mdx:195` `#requesting-permission` (unchanged section)
- `docs/protocol/v1/draft/overview.mdx:291`
- `docs/protocol/v1/draft/prompt-turn.mdx:22` `#creating` (unchanged section)
- `docs/protocol/v1/draft/prompt-turn.mdx:23` `#updating` (changed section)
- `docs/protocol/v1/draft/prompt-turn.mdx:786`
- `docs/protocol/v1/draft/schema.mdx:2641` `#requesting-permission` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:2649` `#requesting-permission` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:4876` `#content` (changed section)
- `docs/protocol/v1/draft/schema.mdx:10605`
- `docs/protocol/v1/draft/schema.mdx:10660` `#content` (changed section)
- `docs/protocol/v1/draft/schema.mdx:10749` `#sessions` (changed section)
- `docs/protocol/v1/draft/schema.mdx:10784` `#following-the-agent` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:10814` `#status` (unchanged section)
- `docs/protocol/v1/draft/schema.mdx:10842` `#updating` (changed section)
- `docs/protocol/v1/draft/schema.mdx:10895` `#creating` (unchanged section)
- `docs/protocol/v1/draft/security.mdx:68` `#security` (unchanged section)
- `docs/protocol/v1/draft/session-modes.mdx:178` `#requesting-permission` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:59` `#sessions` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:92` `#sessions` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:183` `#requesting-permission` (unchanged section)
- `docs/protocol/v1/draft/subagents.mdx:319` `#sessions` (changed section)
- `docs/protocol/v1/draft/terminals.mdx:115`

### `docs/rfds/auth-methods.mdx`

- `docs/protocol/v1/draft/authentication.mdx:133`

### `docs/rfds/get-auth-state.mdx`

- `docs/protocol/v1/draft/authentication.mdx:438`

### `docs/rfds/mcp-over-acp.mdx`

- `docs/protocol/v1/draft/error.mdx:74` `#binding-failures` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:410`
- `docs/protocol/v1/draft/schema.mdx:2490` `#session-and-tool-call-attribution` (changed section)
- `docs/protocol/v1/draft/subagents.mdx:158` `#session-and-tool-call-attribution` (changed section)

### `docs/rfds/proxy-chains.mdx`

- `docs/protocol/v1/draft/schema.mdx:3077`
- `docs/protocol/v1/draft/schema.mdx:3112`
- `docs/protocol/v1/draft/schema.mdx:3161`

### `docs/rfds/quotas-and-limits.mdx`

- `docs/protocol/v1/draft/error.mdx:73` `#quota-exceeded-error` (changed section)
- `docs/protocol/v1/draft/initialization.mdx:370`

### `docs/rfds/session-cursors.mdx`

- `docs/protocol/v1/draft/schema.mdx:4431`
- `docs/protocol/v1/draft/schema.mdx:4652`
- `docs/protocol/v1/draft/schema.mdx:4742`
- `docs/protocol/v1/draft/schema.mdx:4842`
- `docs/protocol/v1/draft/schema.mdx:8491`

### `docs/rfds/session-fork.mdx`

- `docs/protocol/v1/draft/session-fork.mdx:8`

### `docs/rfds/session-options.mdx`

- `docs/protocol/v1/draft/initialization.mdx:481`
- `docs/protocol/v1/draft/session-config-options.mdx:475`

### `docs/rfds/session-rewind.mdx`

- `docs/protocol/v1/draft/initialization.mdx:330`
- `docs/protocol/v1/draft/overview.mdx:303`
- `docs/protocol/v1/draft/prompt-turn.mdx:634`
- `docs/protocol/v1/draft/schema.mdx:1557`
- `docs/protocol/v1/draft/schema.mdx:8857`
- `docs/protocol/v1/draft/schema.mdx:8883`

### `docs/rfds/speed-config-category.mdx`

- `docs/protocol/v1/draft/session-config-options.mdx:236`


## 6. Affected entries

- ACP-JSONRPC-002: `#/$defs/Error`: `Error` changed
- ACP-JSONRPC-004: `docs/protocol/v1/draft/extensibility.mdx:84-96` overlaps hunk `-84,1 +84,1`
- ACP-JSONRPC-005: `docs/protocol/v1/draft/extensibility.mdx:84-96` overlaps hunk `-84,1 +84,1`
- ACP-JSONRPC-006: `#/anyOf/2/properties/params/anyOf/0`: `(root)` changed; `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed
- ACP-JSONRPC-007: `docs/protocol/v1/draft/cancellation.mdx:16-22` overlaps hunk `-22,1 +22,1`; `#/$defs/CancelRequestNotification`: `CancelRequestNotification` changed; `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-INIT-001: `#/$defs/InitializeResponse`: `InitializeResponse` changed
- ACP-INIT-004: `#/$defs/Implementation`: `Implementation` changed
- ACP-SCHEMA-001: `#/anyOf/0`: `(root)` changed
- ACP-SESSION-001: `#/$defs/NewSessionResponse`: `NewSessionResponse` in $ref closure of `SessionConfigOptionCategory`
- ACP-SESSION-002: `#/$defs/NewSessionResponse`: `NewSessionResponse` in $ref closure of `SessionConfigOptionCategory`
- ACP-SESSION-003: `docs/protocol/v1/draft/session-setup.mdx:501-526` overlaps hunk `-515,1 +515,1`; `#/$defs/McpServer`: `McpServer` changed
- ACP-PROMPT-001: `#/$defs/PromptResponse`: `PromptResponse` in $ref closure of `StopReason`; `#/$defs/StopReason`: `StopReason` changed
- ACP-PROMPT-002: `#/$defs/SessionNotification`: `SessionNotification` in $ref closure of `CursorCapabilities`, `CursorRewindCapabilities`, `Error`, `ErrorCode`, `ErrorStopReason`, `IdleStateUpdate`, `Plan`, `PlanId` and 19 more
- ACP-LOAD-001: `docs/protocol/v1/draft/session-setup.mdx:110-210` overlaps hunk `-146,1 +146,1`, `-150,1 +150,1`; `#/$defs/AgentCapabilities/properties/loadSession`: `AgentCapabilities` changed; `#/$defs/LoadSessionResponse`: `LoadSessionResponse` in $ref closure of `SessionConfigOptionCategory`; `#/$defs/LoadSessionRequest`: `LoadSessionRequest` changed
- ACP-LOAD-003: `#/$defs/LoadSessionResponse`: `LoadSessionResponse` in $ref closure of `SessionConfigOptionCategory`
- ACP-RESUME-001: `#/$defs/ResumeSessionRequest`: `ResumeSessionRequest` changed; `#/$defs/ResumeSessionResponse`: `ResumeSessionResponse` in $ref closure of `SessionConfigOptionCategory`
- ACP-LIST-001: `#/$defs/ListSessionsResponse`: `ListSessionsResponse` in $ref closure of `SessionInfo`; `#/$defs/SessionInfo`: `SessionInfo` changed
- ACP-LIST-003: `docs/protocol/v1/draft/error.mdx:47` overlaps hunk `-47,1 +47,1`
- ACP-LIST-004: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-ARCHIVE-001: `#/$defs/SessionCapabilities/properties/archive`: `SessionCapabilities` changed
- ACP-ARCHIVE-002: `#/$defs/SessionInfo/properties/archived`: `SessionInfo` changed
- ACP-CLOSE-001: `docs/protocol/v1/draft/session-setup.mdx:338-353` overlaps hunk `-343,1 +343,1`
- ACP-CLOSE-002: `docs/protocol/v1/draft/session-setup.mdx:342-344` overlaps hunk `-343,1 +343,1`
- ACP-ADDDIRS-001: `docs/protocol/v1/draft/session-setup.mdx:363-392` overlaps hunk `-390,1 +390,1`; `#/$defs/NewSessionRequest/properties/additionalDirectories`: `NewSessionRequest` changed
- ACP-CONFIG-001: `#/$defs/SessionConfigOption`: `SessionConfigOption` in $ref closure of `SessionConfigOptionCategory`
- ACP-CONFIG-002: `#/$defs/SetSessionConfigOptionRequest`: `SetSessionConfigOptionRequest` changed; `#/$defs/SetSessionConfigOptionResponse`: `SetSessionConfigOptionResponse` in $ref closure of `SessionConfigOptionCategory`
- ACP-CONFIG-003: `docs/protocol/v1/draft/session-config-options.mdx:535` overlaps hunk `-535,1 +536,1`; `docs/protocol/v1/draft/initialization.mdx:189-198` overlaps hunk `-197,1 +196,1`; `#/$defs/SessionConfigOption/oneOf/1`: `SessionConfigOption` in $ref closure of `SessionConfigOptionCategory`; `#/$defs/SessionOptionsResponse`: `SessionOptionsResponse` changed
- ACP-OPTIONS-001: `docs/protocol/v1/draft/session-config-options.mdx:475` overlaps hunk `-475,1 +475,1`; `docs/protocol/v1/draft/session-config-options.mdx:479-500` overlaps hunk `-498,2 +498,3`; `docs/protocol/v1/draft/session-config-options.mdx:511-535` overlaps hunk `-535,1 +536,1`; `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed; `#/$defs/SessionOptionsResponse`: `SessionOptionsResponse` changed
- ACP-OPTIONS-002: `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed
- ACP-OPTIONS-003: `#/$defs/SessionOptionsRequest/properties/sessionId`: `SessionOptionsRequest` changed
- ACP-OPTIONS-009: `#/$defs/SessionOptionsRequest`: `SessionOptionsRequest` changed
- ACP-OPTIONS-004: `docs/protocol/v1/draft/session-config-options.mdx:475` overlaps hunk `-475,1 +475,1`; `docs/protocol/v1/draft/session-config-options.mdx:541` overlaps hunk `-541,1 +542,3`; `#/$defs/InitialSessionConfigOption`: `InitialSessionConfigOption` changed; `#/$defs/NewSessionRequest/properties/configOptions`: `NewSessionRequest` changed
- ACP-OPTIONS-005: `docs/protocol/v1/draft/session-config-options.mdx:475` overlaps hunk `-475,1 +475,1`; `docs/protocol/v1/draft/session-config-options.mdx:541` overlaps hunk `-541,1 +542,3`; `#/$defs/NewSessionRequest/properties/configOptions`: `NewSessionRequest` changed
- ACP-OPTIONS-006: `docs/protocol/v1/draft/session-config-options.mdx:475` overlaps hunk `-475,1 +475,1`; `docs/protocol/v1/draft/session-config-options.mdx:541` overlaps hunk `-541,1 +542,3`; `#/$defs/InitialSessionConfigOption`: `InitialSessionConfigOption` changed
- ACP-OPTIONS-008: `docs/protocol/v1/draft/session-config-options.mdx:541` overlaps hunk `-541,1 +542,3`
- ACP-OPTIONS-010: `docs/protocol/v1/draft/session-config-options.mdx:559` overlaps hunk `-559,1 +562,1`
- ACP-AUTH-002: `docs/protocol/v1/draft/initialization.mdx:123-127` overlaps hunk `-125,1 +125,1`
- ACP-AUTH-004: `docs/protocol/v1/draft/authentication.mdx:196-219` overlaps hunk `-199,1 +200,1`; `#/$defs/AgentAuthCapabilities`: `AgentAuthCapabilities` changed
- ACP-AUTH-005: `#/$defs/InitializeResponse/properties/authMethods`: `InitializeResponse` changed
- ACP-AUTH-006: `docs/protocol/v1/draft/initialization.mdx:123-127` overlaps hunk `-125,1 +125,1`
- ACP-AUTH-007: `docs/protocol/v1/draft/initialization.mdx:376-380` overlaps hunk `-377,4 +421,2`; cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AgentAuthCapabilities/properties/status`: `AgentAuthCapabilities` changed; `#/$defs/AuthStatusRequest`: `AuthStatusRequest` changed; `#/$defs/AuthStatusResponse`: `AuthStatusResponse` changed
- ACP-AUTH-008: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AuthState`: `AuthState` changed
- ACP-CLIENTCAP-001: `docs/protocol/v1/draft/file-system.mdx:10` overlaps hunk `-10,1 +10,1`; `#/$defs/FileSystemCapabilities`: `FileSystemCapabilities` changed
- ACP-CLIENTCAP-004: `docs/protocol/v1/draft/initialization.mdx:228-234` overlaps hunk `-232,1 +231,1`
- ACP-CLIENTCAP-005: `docs/protocol/v1/draft/initialization.mdx:210-216` overlaps hunk `-215,1 +214,1`
- ACP-CLIENTCAP-006: `docs/protocol/v1/draft/agent-plan.mdx:10` overlaps hunk `-10,1 +10,1`; `docs/protocol/v1/draft/agent-plan.mdx:53` overlaps hunk `-53,1 +53,1`; `docs/protocol/v1/draft/prompt-turn.mdx:25-26` overlaps hunk `-14,23 +14,23`; `#/$defs/PlanCapabilities`: `PlanCapabilities` changed
- ACP-CLIENTCAP-007: `docs/protocol/v1/draft/subagents.mdx:61` overlaps hunk `-61,1 +59,1`; `docs/protocol/v1/draft/initialization.mdx:308-314` overlaps hunk `-308,6 +321,7`; `docs/protocol/v1/draft/prompt-turn.mdx:19-21` overlaps hunk `-14,23 +14,23`; `docs/protocol/v1/draft/prompt-turn.mdx:44` overlaps hunk `-44,1 +44,1`; `docs/protocol/v1/draft/tool-calls.mdx:358` overlaps hunk `-358,3 +357,3`; `docs/rfds/subagents.mdx:663-664` overlaps hunk `-664,2 +662,1`; `#/$defs/SubagentCapabilities`: `SubagentCapabilities` changed; `#/$defs/SessionReference`: `SessionReference` changed
- ACP-CLIENTCAP-008: `docs/protocol/v1/draft/prompt-turn.mdx:35` overlaps hunk `-14,23 +14,23`; `docs/protocol/v1/draft/initialization.mdx:244-256` overlaps hunk `-254,1 +267,1`; `#/$defs/PromptSuggestionsUpdate`: `PromptSuggestionsUpdate` changed
- ACP-CLIENTCAP-009: `docs/protocol/v1/draft/prompt-turn.mdx:36` overlaps hunk `-14,23 +14,23`; `docs/protocol/v1/draft/initialization.mdx:289-297` overlaps hunk `-294,1 +307,1`; `#/$defs/CursorUpdate`: `CursorUpdate` in $ref closure of `CursorCapabilities`, `CursorRewindCapabilities`
- ACP-SUBAGENT-001: `docs/protocol/v1/draft/subagents.mdx:90-97` overlaps hunk `-94,1 +92,1`, `-95,0 +94,1`, `-97,1 +96,1`; `docs/rfds/subagents.mdx:189-193` overlaps hunk `-192,2 +191,0`; `#/$defs/SubagentUpdate`: `SubagentUpdate` changed
- ACP-SUBAGENT-002: `docs/protocol/v1/draft/subagents.mdx:94` overlaps hunk `-94,1 +92,1`; `docs/protocol/v1/draft/tool-calls.mdx:349-352` overlaps hunk `-350,1 +349,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-003: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-004: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-005: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-006: `docs/protocol/v1/draft/schema.mdx:9741` overlaps hunk `-9741,1 +10334,1`; `docs/rfds/subagents.mdx:298-308` overlaps hunk `-303,1 +301,1`; `#/$defs/SubagentUpdate/properties/cwd`: `SubagentUpdate` changed; `#/$defs/SubagentUpdate/properties/additionalDirectories`: `SubagentUpdate` changed
- ACP-SUBAGENT-007: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-008: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-009: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `docs/protocol/v1/draft/prompt-turn.mdx:98-102` overlaps hunk `-101,3 +101,3`
- ACP-SUBAGENT-011: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-012: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-013: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-014: `docs/rfds/subagents.mdx:392-419` overlaps hunk `-399,1 +397,1`
- ACP-SUBAGENT-015: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/SubagentUpdate`: `SubagentUpdate` changed; `#/$defs/StateUpdate`: `StateUpdate` changed; `#/$defs/SessionMessage`: `SessionMessage` changed; `#/$defs/SessionMessageChunk`: `SessionMessageChunk` changed; `#/$defs/SessionReference`: `SessionReference` changed
- ACP-SUBAGENT-016: `docs/protocol/v1/draft/schema.mdx:9694` overlaps hunk `-9693,4 +10280,14`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/SubagentSessionCapabilities/properties/cancel`: `SubagentSessionCapabilities` changed
- ACP-SUBAGENT-017: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-018: `docs/protocol/v1/draft/error.mdx:57` overlaps hunk `-57,1 +57,3`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-019: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ACP-SUBAGENT-020: `#/$defs/StateUpdate`: `StateUpdate` changed; `#/$defs/IdleStateUpdate`: `IdleStateUpdate` changed
- ACP-PLAN-002: `docs/protocol/v1/draft/agent-plan.mdx:57` overlaps hunk `-55,5 +55,1`; `docs/protocol/v1/draft/initialization.mdx:172-179` overlaps hunk `-175,4 +175,3`; `#/$defs/PlanCapabilities`: `PlanCapabilities` changed
- ACP-PLAN-003: `docs/protocol/v1/draft/agent-plan.mdx:112-117` overlaps hunk `-117,3 +113,1`; cites changed RFD `docs/rfds/plan-operations.mdx` (cited lines untouched); `#/$defs/PlanMarkdown/properties/path`: `PlanMarkdown` changed
- ACP-PLAN-004: `docs/protocol/v1/draft/agent-plan.mdx:55` overlaps hunk `-55,5 +55,1`; `docs/protocol/v1/draft/agent-plan.mdx:108-117` overlaps hunk `-109,1 +105,1`, `-117,3 +113,1`; `#/$defs/SessionUpdate`: `SessionUpdate` changed
- ACP-SUGGEST-001: `docs/protocol/v1/draft/initialization.mdx:250-255` overlaps hunk `-254,1 +267,1`
- ACP-SUGGEST-004: `docs/protocol/v1/draft/prompt-turn.mdx:425` overlaps hunk `-425,1 +425,1`; `docs/protocol/v1/draft/session-setup.mdx:150` overlaps hunk `-150,1 +150,1`; `#/$defs/PromptSuggestionsUpdate`: `PromptSuggestionsUpdate` changed
- ACP-CURSOR-001: `#/$defs/CursorUpdate`: `CursorUpdate` in $ref closure of `CursorCapabilities`, `CursorRewindCapabilities`
- ACP-CURSOR-002: `docs/protocol/v1/draft/prompt-turn.mdx:656-657` overlaps hunk `-656,1 +656,1`
- ACP-CURSOR-003: `docs/protocol/v1/draft/prompt-turn.mdx:698-701` overlaps hunk `-682,20 +682,1`; `#/$defs/ForkSessionRequest/properties/cursorId`: `ForkSessionRequest` changed
- ACP-EXT-001: `docs/protocol/v1/draft/extensibility.mdx:84` overlaps hunk `-84,1 +84,1`
- ACP-META-001: `docs/protocol/v1/draft/extensibility.mdx:37-43` overlaps hunk `-37,1 +37,1`
- ACP-ERROR-001: `#/$defs/Error/properties/message`: `Error` changed
- ACP-ERROR-002: `docs/protocol/v1/draft/error.mdx:45-47` overlaps hunk `-47,1 +47,1`; `#/$defs/ErrorCode`: `ErrorCode` changed; `#/$defs/NewSessionRequest`: `NewSessionRequest` changed
- ACP-ERROR-003: `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-ERROR-004: `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-ERROR-007: `docs/protocol/v1/draft/error.mdx:45-47` overlaps hunk `-47,1 +47,1`
- ACP-ERROR-008: `docs/protocol/v1/draft/error.mdx:37` overlaps hunk `-37,1 +37,1`; `#/$defs/ErrorCode`: `ErrorCode` changed
- ACP-SCHEMA-002: `#/$defs/Error`: `Error` changed
- ledger `Calling `auth/status` MUST NOT modify any agent state.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `An agent that supports `auth/status` SHOULD advertise `auth.status` in `agentCapabilities`.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `Agents SHOULD list the accounts and credentials they have configured in `auth/status` `accounts`, and SHOULD mark the ones in effect with `active: true`.`: `docs/rfds/get-auth-state.mdx:309` overlaps hunk `-309,1 +309,1`
- ledger ``auth/status` `accounts` MUST NOT include secrets.`: `docs/rfds/get-auth-state.mdx:309` overlaps hunk `-309,1 +309,1`
- ledger `An `AuthAccount` `description` MUST NOT contain credentials.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched); `#/$defs/AuthAccount/properties/description`: `AuthAccount` changed
- ledger `Agents SHOULD keep `auth/status` fast, answering `unknown` and sending `auth/status_update` later rather than blocking, and SHOULD return `unknown` rather than guess.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `Agents SHOULD send `auth/status_update` when their status changes (including after `authenticate` or `logout`), and only when it differs from the last one sent on the connection.`: cites changed RFD `docs/rfds/get-auth-state.mdx` (cited lines untouched)
- ledger `Form mode MUST NOT be used to request secrets or credentials that grant access or authorize transactions, sensitive interactions MUST use URL mode, and an Agent whose Client does not support URL mode MUST NOT fall back to form mode.`: `docs/protocol/v1/draft/elicitation.mdx:105-111` overlaps hunk `-111,1 +111,1`
- ledger `The agent applies initial config option entries in list order, each checked against the option set as it stands at that point, on top of a restored session's configuration or the fork's starting configuration.`: `docs/protocol/v1/draft/session-config-options.mdx:559` overlaps hunk `-559,1 +562,1`
- ledger ``content` on `tool_call_update` replaces the whole array, so an Agent that sends new content includes the tool call's session references again.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When a tool addresses a session by a name or another handle, the Agent adds a `session` reference only if it can resolve the handle to a known session, and does not guess the session (MUST NOT, Preview RFD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `If the Client omits `plan`, the Agent falls back to the existing `plan` update (MUST).`: `docs/protocol/v1/draft/agent-plan.mdx:53` overlaps hunk `-53,1 +53,1`
- ledger `The agent MUST send the complete list of plan entries, with their current status, in each `plan` update and in each item-based `plan_update`.`: `docs/protocol/v1/draft/agent-plan.mdx:171` overlaps hunk `-171,3 +163,1`; `docs/protocol/v1/draft/agent-plan.mdx:173` overlaps hunk `-171,3 +163,1`
- ledger `Receivers MUST treat an unrecognized error code as a generic failure.`: `docs/protocol/v1/draft/error.mdx:37` overlaps hunk `-37,1 +37,1`
- ledger `Agents treat a `null` in a client-authored list field marked `x-deserialize-default-on-null` as the default.`: `#/$defs/NewSessionRequest/properties/mcpServers`: `NewSessionRequest` changed
- ledger `An Agent reports a child directory that differs from the parent's before it sends child traffic that depends on it (MUST), and does not expose a child whose directories it cannot determine as sharing the parent's workspace (SHOULD NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents report the narrowest directories a child needs (SHOULD), send current directory values after reconnecting when they differ (SHOULD), and report a new value or `null` when a child's directory no longer exists (MUST).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent does not guess a child's parentage, and does not temporarily announce a nested child under the root, whether live or when a replay cannot reconstruct the association truthfully (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent that keeps an operation unexposed does not later move an already-issued interaction to a different session, and once a child is exposed its new interactions use the child's session ID rather than falling back to the root (MUST NOT / MUST).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `After announcing a child the Agent sends its events automatically, without waiting for another Client request, and with no `session/attach`, `session/subscribe` or per-child opt-in.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent reports each side of a session-directed message only when it can observe that side, and does not manufacture an incoming entry from an outgoing one.`: `docs/protocol/v1/draft/prompt-turn.mdx:102-104` overlaps hunk `-101,3 +101,3`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When the Agent observes a child's foreground work starting, resuming or stopping it reports `running` or `idle` in the parent's `subagent_update.state` (MUST), reports `requires_action` while observed work is blocked on user action (SHOULD), and includes `stopReason` when the reason for stopping is known (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When the Agent can no longer observe a child's foreground work, including when it stops tracking a child that may still be working, it reports the `unknown` state on the parent's `subagent_update.state` (MUST), and not merely because the child has been quiet; it does not invent a final status for the child's unfinished tool calls or terminals (MUST NOT), and sends new `capabilities` if one is no longer available.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/UnknownStateUpdate`: `UnknownStateUpdate` changed
- ledger `Closing a parent session cancels all of its active descendant work, background children included, and releases the associated active resources, without requiring a new terminal-state notification.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `A late response still resolves its original request, but the Agent does not use it to restart cancelled or otherwise abandoned work, or to authorize a new assignment to the same child (MUST NOT).`: `docs/protocol/v1/draft/subagents.mdx:470` overlaps hunk `-470,1 +478,1`; `docs/rfds/subagents.mdx:1198-1200` overlaps hunk `-1198,5 +1199,5`
- ledger `Replay (v1 `session/load` with history) does not reissue recorded permission, elicitation or other Agent-to-Client requests (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `When replaying a recorded directed message the Agent does not invent either participant ID, and does not reinterpret its content as an ordinary message to or from the human user (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `The Agent does not manufacture a failure, cancellation or permanent orphan outcome for a child solely because the persisted history lacks a final update or a runtime could not be restored (MUST NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `A session-directed message's `messageId` is unique within the enclosing session's transcript and identifies that entry, not a shared message or either participant.`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched); `#/$defs/SessionMessage/properties/messageId`: `SessionMessage` changed
- ledger `In v1 an Agent passes an explicit `cwd` on a child's `terminal/create` request, even though the Client uses the child's effective `cwd` when it is omitted (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents report a child's configuration with `config_option_update` on the child after the announcement, again on every change, and for a restored child after a load or resume, when it is available (SHOULD).`: `docs/protocol/v1/draft/subagents.mdx:522` overlaps hunk `-522,1 +530,1`
- ledger `If forking a parent copies child history, the Agent remaps the copied session IDs consistently in the participant fields of `session_message` and in `session` tool call content, including references to the forked root (MUST).`: `docs/protocol/v1/draft/subagents.mdx:484-490` overlaps hunk `-484,1 +492,1`; cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `An Agent does not report an outgoing view of a session-directed message for a send it knows failed before the message left the sender (SHOULD NOT).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents supply each `senderMessageId` / `recipientMessageId` reference once they know it (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `Agents retain or reconstruct child identity, associations and ACP-visible conversation data where practical (SHOULD).`: cites changed RFD `docs/rfds/subagents.mdx` (cited lines untouched)
- ledger `After a successful `session/set_title` the agent SHOULD NOT replace the title with one it generates automatically, and SHOULD discard a title it was generating; a session that does not exist gets `-32002` and a title the agent rejects gets `-32602`.`: cites changed RFD `docs/rfds/session-set-title.mdx` (cited lines untouched); `docs/protocol/v1/draft/error.mdx:70` overlaps hunk `-70,1 +73,3`; `#/$defs/SetSessionTitleRequest`: `SetSessionTitleRequest` changed
- ledger `Agents receive `initialize` and are terminal; only a conductor sends `proxy/initialize`, and `proxy/successor` is exchanged only between a conductor and its proxies.`: cites changed RFD `docs/rfds/proxy-chains.mdx` (cited lines untouched)

## 7. RFD stages

Stage = nearest stage group in `docs/docs.json` (Draft, Active, Preview, Completed), read at base and at target. Tracked = Preview at target (not `rfds/v2/*`); Completed RFDs are never tracked.

Full RFD audit marker (`rfd_audit` in the spec map): `3ea94133bb4e7cfdb1105df75660ff83e66acf62`.

Tracked at target:

- `docs/rfds/session-options.mdx` (Preview; changed, moved from Draft)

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

- Changed files: 62 (19 draft docs, 6 schema files, 37 RFDs); doc hunks: 382.
- `$defs`: 15 added, 0 removed, 70 changed; closure: 22.
- Links into changed docs: 567.
- Tracked RFDs: 1 (1 changed); stage moves: 26.
- Affected entries: 85 requirements, 37 ledger entries.
- Core hit: **yes, escalate** (`docs/protocol/v1/draft/overview.mdx`; `docs/protocol/v1/draft/extensibility.mdx`; `docs/protocol/v1/draft/initialization.mdx`; `docs/protocol/v1/draft/session-setup.mdx` > `(intro)`; `docs/protocol/v1/draft/prompt-turn.mdx` > `Session updates`; `docs/protocol/v1/draft/prompt-turn.mdx` > `Stop reasons`; `docs/protocol/v1/draft/error.mdx`; `$defs/ErrorCode`; `$defs/SessionUpdate`; `$defs/AgentCapabilities`; `$defs/ClientCapabilities`)
`````
