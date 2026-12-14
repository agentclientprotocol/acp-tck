# Plan draft: spec update 3ea94133 -> 6cfd016a (v1 + v2)

**Inputs consolidated:** 57 `impact-v{1,2}-*.md` reports, `impact-new-surface.md`, `spec-diff-v{1,2}.md`, `state.md`,
`docs/spec-updates.md`, `docs/requirements.md`, the registries and maps at branch `spec-update-6cfd016`.
Source names below drop the `impact-` prefix and `.md` (for example `v2-error` = `impact-v2-error.md`).
**Confidence:** high for the dedup and id resolution, which I checked against the current registries (free numbers
verified). Medium for the forced/optional split on borderline items. Each one is marked, and the user can move it.

Legend: **F** = forced by the spec update (a retier, a removal, a rule that is now false, a new MUST/SHOULD, a stale
premise). **O** = optional, a gap that predates this range and that the full audits surfaced. "rec" = the
researchers' recommendation, after dedup.

---

## 1. Mechanical changes: the re-vendor slices (no semantic change)

Recommendation: **two re-vendor slices, R1 (v1) and R2 (v2), run in parallel.** R2 owns every file that both versions
share (README, CLAUDE.md, AGENTS.md, `docs/*`), so R1 touches only v1-owned files. Both must land before any other
slice starts.

### 1a. Done by the tooling (`spec-impact --fix`, then the vendor step)

| Item | v1 | v2 |
|---|---|---|
| `.mdx` line remaps in `requirements.py` + map | yes | yes |
| Vendor schema + `VENDORED.md` + `SCHEMA_REVISION` | 1.32.0 -> 1.38.0 | 2.0.0-alpha.16 -> 2.0.0-beta.7 |
| Derived tables (`AGENT_METHODS`, `CLIENT_METHODS`, `CLIENT_NOTIFICATIONS`, `ERROR_CODES` += -32003/-32004) | automatic | automatic |

### 1b. NOT covered by `--fix`: must be done by hand in R1/R2

| Item | v1 (R1) | v2 (R2) | Source |
|---|---|---|---|
| "Needs review" citations inside hunks | subagents rows `:61`, `:90-97`, `:470`, `:484-490`, `:522`, RFD `189-193`, `663-664`, `1198-1200`; initialization `:308-314 -> :245-251`; SCO `:535`, `:541`, `:559`; CLOSE-002 prompt-turn `855,862,866 -> 836,843,847`; CURSOR-001 `707-708` | elicitation ledger L3 `:67-77`, L4 `:271`; security `:59` entries; everything in `v2-session-setup` §2 tables | v1-subagents, v1-initialization, v1-session-config-options, v1-session-setup, v2-elicitation, v2-security |
| Schema/meta line ranges | none found (grep) | ACP-CLIENTCAP-202 `meta.unstable.json:29-39 -> :31-39` | v2-extensibility |
| Inline line numbers in row **text** | none | SUBAGENT-202 `:1448`, SUBAGENT-207 `:1209`, PATCH-211, TERMCANCEL-210 | v2-prompt-lifecycle, v2-tool-calls |
| Line numbers inside ledger **reasons** | session-list entry ~170 | `v2.toml:495` `(prompt-lifecycle.mdx:1026)` -> `:1031`; 3 slash-commands reasons | v1-session-list, v2-prompt-lifecycle, v2-slash-commands |
| Prose line refs in docstrings/messages/fixtures | `subagents.mdx` map (~40 refs: `_child_cancel.py`, `_helpers.py`, `test_subagents.py`, `test_subagent_controls.py`, `tests/v1/test_run_prompt.py`, `tests/v1/cli/subagents/test_subagent_controls.py`, 6 fixtures); `prompt-turn.mdx:851 -> :832` (`_helpers.py:448,568,580`, `tests/v1/test_run_prompt.py:334`, `perm_only_reject_always.py:5`); `overview.mdx:242 -> :318` (`test_jsonrpc.py:182`, 2 fixtures); `tool-calls.mdx:249 -> :248` (`test_permissions.py:12`) | ~127 `prompt-lifecycle.mdx`, ~128 `tool-calls.mdx`, ~70 `session-setup.mdx`, ~50 `subagents.mdx` (+~20 fixtures), plus auth, cancellation, content, error, session-delete, slash-commands, SCO fixtures, `test_patches.py:172,190`, `_base.py:1067`, `_base.py:90-94,919-920`, `test_idempotency.py` (each report's Test impact lists them with base -> target maps) | all Test-impact sections |
| `docs/mock-client.md` line refs | `:80` (v1 half), **done in R2** | `:101,104` | v1-prompt-turn, v1-subagents |
| "(Preview RFD)" in failure messages, and tests asserting it | `_helpers.py:1139,1146,1168,1309` -> "(Completed RFD)"; **`tests/v1/test_subagent_helpers.py:488,633` assert the old text**; docstrings `_helpers.py:881,1093` ("Preview Subagents RFD") | `_helpers.py:1051,1058,1080` **and `:1666`** (the report missed `:1666`; my grep found it); docstring `_helpers.py:1005` | v1-subagents, v2-subagents, own grep |
| RFD stage relabels | get-auth-state Draft->Completed (AUTH-007/008, auth ledger `v1.toml:175-205`); session-set-title Draft->Completed (ledger `:604-607`, but D28 rewrites that entry); plan-operations Preview->Completed (PLAN-003, line `196 -> 190`); subagents Preview->Completed (21 row citations incl. LIST-004, ~25 ledger entries). Move the docs citation first: AUTH-007 -> `authentication.mdx`, SUBAGENT-018 read-only clause -> schema | subagents (28 rows, 18 ledger); plan-operations (PLAN-003 `196 -> 190`); get-auth-state (AUTH-007, ledger `v2.toml:399-429`); session-set-title (LIST-208 -> primary `session-titles.mdx:122`, ledger `:945`). Draft labels that stay: session-archive, session-status, session-fork, proxy-chains | spec-diff-v1 §3, spec-diff-v2 §3 |
| "Unstable" prose for stabilized features (keep the `schema.unstable.json` pointers) | rows CLIENTCAP-006, CLIENTCAP-007, PLAN-002 (CONFIG-003 handled below); `test_plan.py:6,66,71`; `test_authentication.py:2`; `_helpers.py:698,875,1190,1269/1270`; fixtures `emits_plan_update_unadvertised.py:2`, `emits_subagent_update_unadvertised.py:2` | rows PLAN-003, AUTH-007 ("Unstable method."), LIST-208, LIST-209; `test_authentication.py:3,293,324`; `test_session_capabilities.py:3,1305` | v1-initialization, v1-prompt-turn, v2-initialization, v2-session-titles, v2-agent-plan |
| README "Subagents (unstable)" | `README.md:298`, **done in R2** | `README.md:331` | v1-subagents, v2-subagents |
| Map fixes | `rfd_audit` -> `6cfd016a…` (`v1.toml:27`) | `rfd_audit` -> `6cfd016a…` (`v2.toml:28`); `v2.toml:145` "Communication Model" -> "Communication model"; optional: add "Retrying requests" (and "Agent > Optional methods") to the overview core sections (rec add, v2-overview Q4) | v1-rfd-session-options, v2-rfd-overview, v2-overview |
| `protocol.py` / validation pins | `protocol.py:136` `ERROR_CODES` docstring | `SESSION_UPDATE_KIND += "session_rewound"` (`protocol.py:81-110`; until then ACP-ENUM-201 FAILs a legitimate rewind); comment `:30-31` and docstring `:341`; `tests/v2/test_validation.py:330-335` pin 9 -> 11 codes, docstring `error.mdx:26-36,75-76`. Check `validation.py` against the new root `allOf`/`x-methods`, `x-state`/`x-scope`, `Error` `-32022` if/then, and the now-optional `UsageUpdate`/`CompactionUpdate` fields (transports says the dispatch is unaffected) | v1-error, new-surface, v2-error, v2-transports, v2-prompt-lifecycle |
| Stale "Draft > v2" examples | (R2) | `docs/requirements.md:135`, `docs/spec-updates.md:43` -> "Preview > v2" | v2-rfd-overview, v2-rfd-idempotency-keys, v2-rfd-required-session-methods |
| v2 "Draft" vs upstream "Preview" wording (what the TCK checks is unchanged) | n/a | `src/tck/v2/schema/VENDORED.md:6-8`, `docs/development.md:15`, `CLAUDE.md:8`, **`AGENTS.md:8`** (the report missed it), `src/tck/__init__.py:32` (CLI help), `src/tck/v2/__init__.py:1`, `src/tck/v2/plugin.py:1`, `src/tck/v2/protocol.py:1`; optional `README.md:19`. Wording (v2-overview): "v2 is in Preview upstream (schema `2.0.0-beta.N`). The TCK checks the v2 *draft* pages and the unstable schema, which may still change." | v2-overview D4, own grep |

### 1c. Pure text fixes: placement rule

**In re-vendor:** an edit that is checked by diffing against the spec, needs no decision, and only deletes or relabels.
That covers line refs, stage labels, "Unstable" prose, Draft/Preview wording, and the now-false "upstream
discrepancy" notes listed here:

- v1: the stale "upstream discrepancy" text in ACP-CONFIG-003 and ACP-OPTIONS-006, plus the `test_initial_config.py:12-15`
  docstring. Fixed upstream in `e2224625` (v1-session-config-options, v1-rfd-session-options).
- v2: the resolved RFD-discrepancy note in ACP-LIST-208 (v2-session-titles). The discrepancy sentence in the reason
  of elicitation ledger L7 (v2-elicitation).
- v1 + v2: ACP-ERROR-008 text "+`-32003`/`-32004`" (D2). The derived `ERROR_CODES` changes in this slice anyway, so
  the text should follow. Confirm D2 first.
- Optional cosmetics: lowercase quoted "should" -> **SHOULD** (ACP-JSONRPC-004, ACP-EXT-001, `test_jsonrpc.py:90`,
  `test_extensibility.py:22`; v1-extensibility). "Invalid Request" -> "Invalid request" (ACP-BATCH-209,
  `test_batch.py:5`; v2-transports). Re-cite the `_advertises_cancel` docstring to `x-deserialize-default-on-error`
  (v2-rfd-background-work).

**In area slices:** row text that restates a rule in new words. ACP-CURSOR-003 (both versions), ACP-CANCEL-001,
ACP-STATE-208/210, ACP-CONFIG-002, ACP-CLOSE-206, ACP-MCP-203/204, ACP-CURSOR-001, ACP-RESUME-218, the ACP-AUTH-005
parenthetical, ACP-INFO-CANCEL-201, ACP-SUBAGENT-001/204, and the ACP-OPTIONS-003 v2 note (it goes with D34). Also
every ledger statement or reason rewrite. Ledger work goes to the ledger slices L1/L2 (§4).

---

## 2. Requirement changes that need user decisions

Free numbers checked against the current registries. v2 has no PERM-001, CLIENTCAP-010/011, OPTIONS-012, LIST-005,
or any TITLE/REWIND/QUOTA ids.

### Id collisions resolved

| Collision | Resolution |
|---|---|
| reject_once row: v2-security `ACP-PERM-205` vs v2-tool-calls `ACP-PERM-001` | **ACP-PERM-001** for reject_once in v2. It is the same rule as v1 PERM-001, so rule B applies. **ACP-PERM-205** = "an error response is not approval" (v2-only). The reject_always half goes to the ledger (from v2-security). |
| `ACP-LIST-210`: session-list ordering vs overview title retry | v2-session-titles supersedes the overview's title proposals. Title retry = **ACP-TITLE-201**, and **ACP-LIST-210** = "most recent activity first". |
| v2 `ACP-LIST-211` (absolute `SessionInfo.additionalDirectories`) vs v1 `ACP-LIST-005` | Same rule, so rule B gives **ACP-LIST-005** in both versions. Drop 211. |
| `ACP-CONFIG-213/214/215` | 213 = set_config_option retry (overview, with the quiet-period change from v2-session-config-options C1). 214 = configId/groupId uniqueness (this absorbs v2-rfd-overview's `CONFIG-2xx`). 215 = custom option types start with `_`. |
| TITLE ids: v1-error TITLE-001..003, v2-error N3, overview title retry and ERROR-006 D2 | Superseded by v1-session-titles and v2-session-titles. Shared **TITLE-001..007**, v2-only **TITLE-201** (retry) and **TITLE-202** (rejecting `""` at all). |
| Rewind gate rows: v1/v2 initialization N1/N2, v2-extensibility D3 `CLIENTCAP-2xx`, v1 prompt-turn candidate, v2-overview L3 | From new-surface: shared **ACP-CLIENTCAP-010/011** and **ACP-REWIND-001..004**. Drop the `2xx` ids and the overview's L3. |
| Cancellation: v2-cancellation `CANCEL-215` (ordering) vs v2-prompt-lifecycle N1 `CANCEL-2xx` (later prompt not rejected) and PL ledger L2 (ordering "partly unobservable") | These are two different rules in the same scenario. **ACP-CANCEL-215** = the observable ordering consequence (from cancellation). **ACP-CANCEL-216** = the post-cancel prompt is not rejected or cancelled (PL N1). PL L2 is narrowed to the unobservable remainder (agent-initiated and background follow-up work). The researchers disagree; see D17. |
| `-32003`/`-32004` ledger | One `-32003` entry per version, with new-surface wording. It replaces v1-error's entry and v2-error L1. v2-error L2 (`-32004`) is dropped because it binds the provider. |
| `mcp/message` | new-surface ledger entry 7 (per version) subsumes the v1-subagents NL1 and v2-subagents new ledger entries. **v2-error N5 (row) is dropped**: the agent only receives the `mcp/message` *notification* (schema `x-methods`). The ERROR-006 `mcp/message` probe idea (v2-error OQ2) is moot. |
| Fork: v1 FORK-001..005 vs v2 FORK-201..206 and v2 proposal FORK-207 | v1 FORK-001/002/003 = v2 FORK-201/202/203, and v1 FORK-005 = v2's proposed 207. **Create the v2 end-cursor row as ACP-FORK-005** (not 207). In the id-alignment step, propose renaming v2 201->001, 202->002, 203->003 (none appear in `cross-check/run.sh`). v1 FORK-004 is v1-only. |
| AUTH ids | **AUTH-009..012** shared. **AUTH-213** v2-only (v1 `env` is a string map, so there is no uniqueness counterpart). |
| Optional PL N3 (in_progress after grant), N2 (error field), signal row, content rows | Provisional: **ACP-PERM-206**, **ACP-STATE-211**, **ACP-PATCH-217**, **ACP-CONTENT-201/202** (a new area). Only used if the user picks "row". |

### 2(a) Changes the spec update forces

| # | Ver | Id | Change | Tier / gate | Rec | Src | Flags |
|---|---|---|---|---|---|---|---|
| **Init / errors / JSON-RPC** |||||||
| D1 | v2 | INIT-215 | retier: `error.mdx:66` now says **MUST** `-32600` for a late `initialize`; keep INIT-213 separate | ADVISORY -> MANDATORY | yes | v2-error, v2-initialization | `late_initialize_wrong_code.py` run becomes NON-CONFORMANT; cross-check re-observe |
| D2 | v1, v2 | ERROR-008 | text: ACP-defined codes include `-32003`/`-32004` (the table already grows at re-vendor) | unchanged | yes (in re-vendor) | v1-error, v2-error | none |
| D3 | v2 | ERROR-006 | add unadvertised probes `auth/status`, `session/set_title`, `quota/status` (`error.mdx:44` MUST) | MANDATORY | yes | v2-overview D2, v2-session-titles D6, new-surface 4 | **v1 declined the analogue** (v1-session-titles OQ: client MUST NOT, and v1 ERROR-006 is a SHOULD). MANDATORY cross-check risk. Conforming fixtures must answer `-32601` |
| D4 | v2 | TOOLCANCEL-212, TERMCANCEL-212 | unknown session -> `-32002` + `data.sessionId`; a `-32602` answer FAILs | CAPABILITY `inferred:toolCallCancel` / `inferred:terminalCancel` | yes | v2-error N1/N2, v2-tool-calls D6 | none |
| D5 | v2 | JSONRPC-203 | `method` + `id: null` -> one `-32600` with `id: null` (new `overview.mdx:17-20`) | ADVISORY | yes | v2-overview D1 | new raw-send probe |
| **Session setup (v2)** |||||||
| D6 | v2 | RESUME-220 | also judge `session_info_update`/`usage_update`/`config_option_update`/`available_commands_update` before `replay_complete`; add "after a quiet period" to the text | CAPABILITY (unchanged) | yes (alt: a separate ADVISORY row on the `:235` SHOULD NOT) | v2-session-setup D1, v2-rfd-session-replay-complete | cross-check may move |
| D7 | v2 | MCP-201, MCP-202 | retier: dead server -> `session/new` **SHOULD** succeed; "tell the user" goes to the ledger | INFORMATIONAL -> ADVISORY | yes | v2-session-setup D2 | CLI INFORMATIONAL sets move. Verdict unaffected |
| D8 | v2 | SYSPROMPT-002/003 | assert `-32602` (target `:569` MUST) | CAPABILITY (unchanged) | yes | v2-session-setup D3, v2-error D2 | cross-check: other codes now FAIL. v1 stays RECOMMENDED (see D63) |
| D9 | v2 | SESSION-210 | a non-idle new session's `state_update` comes after the `session/new` response | CAPABILITY `capabilities.session` | yes | v2-session-setup D4 | new fixtures |
| D10 | v2 | MCP-205 | relative stdio `command` -> `-32602` | ADVISORY (one row; alt: CAPABILITY rejection + ADVISORY code) | one ADVISORY row | v2-session-setup D5 | `_base.py` `_setup_rejection` changes |
| **Prompt lifecycle / cancellation (v2)** |||||||
| D11 | v2 | CANCEL-215 | the cancelled idle precedes the new prompt's turn end (never skipped or merged) | CAPABILITY `capabilities.session` | yes | v2-cancellation D1 | **disagrees with PL** (PL proposes ledger L2 instead). Rec: row for the observable consequence + narrowed L2 |
| D12 | v2 | CANCEL-216 | a `session/prompt` after `session/cancel` is not rejected or cancelled (never `-32800`) | CAPABILITY `capabilities.session` | yes; same scenario and test as D11 | v2-prompt-lifecycle D2, v2-rfd-prompt S1 | cross-check: SDK "cancelling" flags. SDK wire-order hypothesis unverified |
| D13 | v2 | STATE-208 | finalize-before-removal MUST is now conditional: keep the tier, reword the rationale | CAPABILITY (alt ADVISORY) | keep + reword | v2-prompt-lifecycle D1 | none |
| D14 | v2 | STATE-210 | drop the "visible housekeeping fails" caveat (`test_background.py:298`) | unchanged | yes | v2-prompt-lifecycle D4 | none |
| **Tool calls / permissions / security (v2)** |||||||
| D15 | v2 | PERM-001 (shared) | a selected `reject_once` is not performed (explicit MUST, `tool-calls.mdx:350-352`) | CAPABILITY `capabilities.session` | yes | v2-tool-calls D1, v2-security 1, v2-rfd-permission-requests 1 | `perm_only_reject_always.py` must SKIP |
| D16 | v2 | PERM-205 | an error response to `session/request_permission` is not approval (new `:346` MUST) | CAPABILITY `capabilities.session` | yes | v2-tool-calls D2 | needs a new mock-client error policy (infra) |
| D17 | v2 | (ledger) / PATCH-217 | `exitStatus.signal` conventional-name SHOULD (newly keyworded) | ledger, or ADVISORY passive row | ledger | v2-tool-calls D3, v2-rfd-terminal-output | none |
| D18 | v2 | none | `Diff.changes` `minItems: 1`: no new row (PROMPT-002/PERM-201 catch it via the schema) | none | no row | v2-tool-calls D4, v2-rfd-diff-file-states | check that no conforming fixture emits `"changes": []` |
| **Authentication** |||||||
| D19 | v2 | AUTH-006 / **AUTH-213** | `env` name uniqueness is MUST -> SHOULD: keep 006 for the shape, new 213 for uniqueness | 006 MANDATORY; 213 ADVISORY | split | v2-authentication 1 | `terminal_env_duplicate_names.py`: expect `{AUTH-213}`, run becomes CONFORMANT |
| D20 | v1, v2 | AUTH-007 | no retier (docs MUST behind a real gate); drop the RFD citation (alt: relabel Completed) | CAPABILITY | drop RFD | v1/v2-authentication | none |
| D21 | v1, v2 | AUTH-008 | no retier; add the docs citation (v1 ADVISORY vs v2 CAPABILITY predates this range) | unchanged | confirm | v1/v2-authentication | per-version tier difference |
| D22 | v1, v2 | ledger "SHOULD advertise `auth.status`" (v1 L2, v2 S2) | **remove** (omission now defines non-support) | none | remove | v1/v2-authentication | none |
| D23 | v1, v2 | **AUTH-009** (+opt **AUTH-010**) | replaces the stale "SHOULD send `auth/status_update` on change" ledger (v1 L7, v2 S7): update after `authenticate`/`auth/login`; 010 = no duplicate updates | ADVISORY | add 009; 010 optional | v1/v2-authentication | conforming fixtures must send the update after login (infra) |
| D24 | v1, v2 | **AUTH-012** | replaces the wrong-at-target "list configured accounts" ledger (v1 L3, v2 S3): `authenticated` implies a listed, active account | ADVISORY | add | v1/v2-authentication | none |
| D25 | v2 | (AUTH-212) | login-retry row from the overview: **no row**, ledger N2 "Deferred: may need a second interactive login" | none | ledger | v2-authentication 7, v2-overview D3 | none |
| D26 | v2 | ledger E1/E2/E3/E6 | reasons rest on a TCK choice or are stale: E1/E2 -> "Deferred" (URL elicitation), rewrite E3 and E6 | none | rewrite | v2-authentication 6 | E3 is a policy violation today |
| **Session titles / list** |||||||
| D27 | v1, v2 | **TITLE-001..005** (shared), **TITLE-201/202** (v2) | session titles are stable, so the set_title ledger's "Deferred unstable" premise is gone. 001 unknown session `-32002` (+`data.sessionId`); 002 `""` -> `-32602` (code); 003 an inactive existing session is not `-32002`; 004 success result shape; 005 `session/list` reports the title; 201 retry returns the same title; 202 rejecting `""` at all | **v1:** 001/002/003 ADVISORY, 004/005 CAPABILITY `agentCapabilities.sessionCapabilities.title`. **v2:** 001 CAPABILITY (`error.mdx:56` MUST), 002 ADVISORY, 202 CAPABILITY, 003 CAPABILITY, 004/005 CAPABILITY, 201 ADVISORY, all `capabilities.session.title` | as listed | v1-session-titles, v2-session-titles | **v1/v2 tier disagreement on 001/003** (v1 error SHOULD vs v2 MUST; rule B allows it, user confirms). v2 `conforming_full` must store titles or TITLE-005 FAILs. Existing set_title fixtures must keep their FAIL sets |
| D28 | v1, v2 | **TITLE-006** + set_title ledger | a generated title doesn't replace a set title (FAIL-only, needs a turn); **delete** the ledger (else narrow it) | ADVISORY | add + delete ledger | v1-session-titles 4, v2-session-titles D4 | none |
| D29 | v2 | **LIST-210** | sessions are listed most recent activity first (new SHOULD), judged on `updatedAt` | ADVISORY, none | yes | v2-session-list 1 | the fixture emits no `updatedAt`, so it SKIPs |
| D30 | v1 (F) / v2 (O) | **LIST-005** (shared) | `SessionInfo.additionalDirectories` entries are absolute | v1 CAPABILITY `…sessionCapabilities.additionalDirectories`; v2 CAPABILITY `capabilities.session` | add both | v1-session-list D1, v2-session-list 2 | **classification differs**: v1 says it was triggered by the keyword sweep, v2 says it predates the range |
| **Config options** |||||||
| D31 | v2 | **CONFIG-214** | `configId` unique within `configOptions`, `groupId` unique within an option (new MUSTs, #2889) | CAPABILITY `inferred:configOptions` | yes; CONFIG-210 carriers (wider set optional) | v2-session-config-options 1, v2-rfd-overview | none |
| D32 | v2 | **CONFIG-213** | `session/set_config_option` retry returns the same `(configId,currentValue)` pairs (wait a quiet period; SKIP only on a differing update) | ADVISORY | yes | v2-overview D3, v2-session-config-options C1 | none |
| D33 | v2 (+v1?) | **OPTIONS-012** (shared) | `session/options` for an existing, inactive session succeeds (`error.mdx:72` "only has to exist", new) | v2 CAPABILITY `capabilities.session.options` | yes for v2. For v1 the same new text exists (`error.mdx:71`) but no v1 unit proposed a row | v2-session-config-options 4, v2-error N4, v1-error OQ | the v1 row needs row-level research or the user's OK |
| D34 | v2 | OPTIONS-003 | assert `data.sessionId` (the discrepancy is fixed upstream) and drop the note | CAPABILITY | yes | v2-error D3, v2-session-config-options 3 | none |
| D35 | v1 | OPTIONS-003 | keep (it asserts an error, not the code); record the docs-vs-Preview-RFD MUST discrepancy | unchanged | keep | v1-rfd-session-options 1 | optional ADVISORY code check = D62 |
| D36 | v1 | OPTIONS-004 | 3rd probe: `type: boolean` + string value -> `-32602`, on a boolean-advertising connection (the schema now rejects it, #2981) | CAPABILITY | yes | v1-session-config-options 1 | cross-check: re-observe Rust agents |
| D37 | v2 | OPTIONS-201 | the RFD is now Preview: (a) keep INFORMATIONAL + RFD as secondary context; (b) promote and assert `-32602` | INFORMATIONAL / CAPABILITY | (a) | v2-rfd-session-options D1 | none |
| **Fork / cursors** |||||||
| D38 | v1, v2 | CURSOR-003 | "(a whole-session fork)" -> "(a fork at a position the agent chooses)" + citations; reword the `fork_ignores_cursor_id.py` docstrings | unchanged | yes | v1-session-fork 1, v1-prompt-turn 2, v2-session-fork | none |
| D39 | v1 | **FORK-001** | `session/fork` without `cursorId` succeeds (new MUST NOT reject, #3084). Strictness: any error FAILs, `-32000` SKIPs (alt: comparative) | CAPABILITY `agentCapabilities.sessionCapabilities.fork` | yes, strict | v1-session-fork 3 | **`options_fork_always_fails.py` now FAILs FORK-001** |
| D40 | v1 | **FORK-004** | fork SHOULD also advertise `loadSession` (was RFD-only, now in the docs) | ADVISORY | yes | v1-session-fork | v1-only |
| D41 | v1, v2 | **FORK-005** (shared; v2 not 207) | announce an end-of-session fork cursor before the prompt response (new SHOULD) | ADVISORY | yes | v1-session-fork, v2-session-fork 1 | fixtures: `_cursors.py` must announce an `after` cursor (infra). v2 `forks_without_cursors.py` WARNs |
| D42 | v1, v2 | fork ledger | v1 N1..N5 / v2 NL1..NL4, plus the corrected v2 fork-at-cursor reason. **Disagreement:** no-cursor inheritance and "latest position" are "Deferred" in v1 but "not observable" in v2 | none | pick one answer for both. Lean: v2's reasons (cursor-id scope, hedge), re-derived for v1 | v1-session-fork 6, v2-session-fork 4-6 | none |
| **Subagents** |||||||
| D43 | v2 | SUBAGENT-202 | require `stopReason: "cancelled"` on each cascaded descendant's idle | CAPABILITY `inferred:subagentCancel` | yes | v2-subagents D1, v2-prompt-lifecycle OQ | new violator fixture; cross-check |
| D44 | v1, v2 | SUBAGENT-007/008 (+v2 009 MUST half) | stay RFD-only (now a Completed RFD): keep capped, relabel, record the basis (alt ADVISORY) | CAPABILITY `inferred:subagents` | keep | v1-subagents D1, v2-subagents D2 | none |
| D45 | v1 | SUBAGENT-002 | replay exemption: keep and relabel Completed + record the discrepancy (alt drop: stricter) | unchanged | keep | v1-subagents D2 | dropping it may FAIL agents that pass today and move cross-check |
| D46 | v1 | CLIENTCAP-007 | the `session`-content clause stays MANDATORY; drop the "Preview RFD" wording | MANDATORY | keep | v1-initialization 2 | none |
| **New surface (rewind, quota, codes, mcp/message)** |||||||
| D47 | v1, v2 | **CLIENTCAP-010/011** | no `session_rewound` / no cursor `capabilities.rewind` without the client's `session.rewind` (docs MUST NOT) | v1 MANDATORY none; v2 CAPABILITY `capabilities.session` | yes (this is the minimum) | new-surface | vacuous for agents that don't rewind |
| D48 | v1, v2 | **REWIND-001..004** | scope: unknown/non-rewind cursor -> `-32602`; `session_rewound` before success; reuse -> `-32602`; no updates for removed entities | CAPABILITY `inferred:sessionRewind` | user's call (new-surface minimum leaves them out) | new-surface 1 | needs a rewind connection (infra) + 6 defect fixtures |
| D49 | v1, v2 | gate name | `inferred:sessionRewind` (add it to the `docs/requirements.md` gate list) | none | yes, if D48 | new-surface 2 | none |
| D50 | v1, v2 | **QUOTA-001/002/003** | scope: `quota/status` works when advertised; no update without `quota`; no duplicate snapshot | 001 CAPABILITY `quota`; 002 ADVISORY (tier confirm: Draft-RFD MUST, no gate fits); 003 ADVISORY, optional | user's call | new-surface 1, 3 | none |
| D51 | v1, v2 | ledger: 7 new-surface entries per version | `-32003`, quota snapshot content, unrequested rewind, rewind during a turn, background work, every rewind reported, `mcp/message` attribution | none | add | new-surface | entry 7 replaces the subagents units' entries |
| **Content / extensibility / plans** |||||||
| D52 | v2 | META-202 | **remove** row + `test_non_object_meta_on_prompt_is_treated_as_omitted` (malformed-value basis deleted upstream) | none | remove | v2-extensibility D1 | `test_registry.py:321,376` |
| D53 | v2 | ledger Icon `src` | **remove** (the emitter MUST is gone from the schema) | none | remove | v2-content 4 | none |
| D54 | v2 | (ledger) / CONTENT-201 | icon `sizes` "SHOULD be `WxH` or `any`" (newly capitalized, schema only) | ADVISORY passive row, or ledger | researcher gave none | v2-content N2 | none |
| D55 | v1, v2 | ledger plan "markdown `content` is the complete plan" | new docs+schema text | none | add | v1-agent-plan 1, v2-agent-plan L1 | none |
| D56 | v1 | docs/requirements.md § Tiers | add a sentence for the RFC 8174 rule (all caps only, applies to schema descriptions too) | none | yes | v1-overview 1 | docs-only |

### 2(b) Optional pre-existing gaps the full audits surfaced

| # | Ver | Id | Change | Tier / gate | Rec | Src |
|---|---|---|---|---|---|---|
| D57 | v2 | ERROR-006 | also probe `session/status` (overview Q1 asks whether leaving it out was deliberate) | MANDATORY | ask | v2-overview Q1 |
| D58 | v1 | ERROR-006 | widen to stable `set_title`/`auth/status` and unstable `quota/status`/`providers/list` | ADVISORY (v1) | no | v1-session-titles OQ, new-surface OQ3 |
| D59 | v1, v2 | AUTH-011 | `not_required` but `session/new` -> `-32000` | ADVISORY | optional | v1/v2-authentication |
| D60 | v1, v2 | AUTH-007 | widen to "`auth/status` at any time after `initialize`" | CAPABILITY | optional | v1/v2-authentication |
| D61 | v1, v2 | AUTH-013 (new) | unadvertised `auth/status_update` passive negative (no RFC keyword) | ADVISORY | not proposed | v1/v2-authentication OQ |
| D62 | v1 | OPTIONS-003 | additionally check the `-32002` code | ADVISORY | optional | v1-rfd-session-options 1 |
| D63 | v1 | SYSPROMPT-002 | ADVISORY check of the `-32602` code (RECOMMENDED since base) | ADVISORY | optional | v1-error OQ |
| D64 | v1 | FORK-002, FORK-003 | the new session is active (CAPABILITY via `prompt-turn.mdx:721`, alt ADVISORY); unknown source -> `-32002` (ADVISORY). Rules existed before, now on the new page; v2 has 202/203 | as stated | add (matches v2) | v1-session-fork 2, 4 |
| D65 | v2 | FORK-201 | add a `cursorId: null` probe | CAPABILITY | yes | v2-session-fork 2 |
| D66 | v2 | SUBAGENT-018 | add a child `session/fork` probe when fork is advertised | ADVISORY | optional | v2-session-fork 7 |
| D67 | v1, v2 | TITLE-007 | rename during a turn doesn't break it (else a ledger entry) | ADVISORY | no -> ledger | v1/v2-session-titles |
| D68 | v2 | CONFIG-215 | custom option `type` starts with `_` (precedent: CANCEL-207) | CAPABILITY `inferred:configOptions` | yes | v2-session-config-options 2 |
| D69 | v2 | CONFIG-208 | add a boolean-type/string-value probe (the v2 schema was already strict) | CAPABILITY | yes | v2-session-config-options 6 |
| D70 | v2 | (C2) | `set_config_option` during an in-flight turn succeeds; tier undecided (SDK check pending) | CAPABILITY or ADVISORY | optional | v2-session-config-options C2 |
| D71 | v1, v2 | OPTIONS | `sessionId: null` == omitted; explicit `[]` accepted (v2 C3) | CAPABILITY | follow-up | v1-rfd-session-options OQ, v2-rfd-session-options OQ2, v2-SCO C3 |
| D72 | v2 | STATE-211 | idle `stopReason: "error"` carries `error` (SHOULD), SKIP-able (or ledger) | ADVISORY | optional | v2-prompt-lifecycle D3, v2-rfd-prompt S2 |
| D73 | v2 | PERM-206 | `in_progress` after a permission grant (SHOULD) (or ledger) | ADVISORY | optional | v2-prompt-lifecycle D3 |
| D74 | v2 | ENUM-201 | extend to agent-authored `ContentBlock.type` (+opt `audience`, icon `theme`) | CAPABILITY (unchanged) | yes | v2-content N1 |
| D75 | v2 | CONTENT-202 | `annotations.lastModified` is ISO 8601 (no keyword): row, ledger, or nothing | ADVISORY | optional | v2-content N3 |
| D76 | v2 | COMMANDS-201 | require `input.type` `"text"` or `_` (alt: COMMANDS-203), and make the test check `type` via the open-enum helper | CAPABILITY `inferred:availableCommands` | extend + fix the test | v2-slash-commands D1/D2 |
| D77 | v2 | PATCH-205 | FAILs an empty `planId` with no spec text behind it: keep, or narrow to "present string" | unchanged | ask | v2-agent-plan 3 |
| D78 | v1, v2 | CLIENTCAP-006 | add a probe with `clientCapabilities.plan: null` | MANDATORY | optional | v1-agent-plan 3 |
| D79 | v1 | META-002 | reserved trace-context keys: ADVISORY row, ledger, or nothing | ADVISORY | ask | v1-extensibility 2 |
| D80 | v2 | META-001 | stays ADVISORY (`Clients MAY` binds clients) | ADVISORY | keep | v2-extensibility D2 |
| D81 | v2 | DELETE-206 | close after delete | ADVISORY | **no** (CLOSE-003 covers it) | v2-session-delete 1 |
| D82 | v2 | SUBAGENT-002 | gate -> `capabilities.session` (no verdict change) | CAPABILITY | leave | v2-tool-calls D5 |
| D83 | v2 | RESUME-002 / RESUME-222 / G1-G2 | `replayFrom: null` probe; child extension; replay tightenings | CAPABILITY | follow-up | v2-rfd-session-resume-replay OQ1, v2-session-setup, v2-rfd-session-replay-complete |
| D84 | v2 | PROMPT-212/217 | idempotency O1 (`null` key accepted) and O2 (fork variant) | CAPABILITY | follow-up | v2-rfd-idempotency-keys |
| D85 | v2 | PERM-002 | cross-request `optionId` probe; positive-control design gap | n/a | follow-up | v2-rfd-permission-requests 2 |
| D86 | v2 | PATCH-214 / locations | `git_patch` operation half; `locations[].path` absolute | CAPABILITY | follow-up | v2-rfd-diff-file-states OQ, v2-tool-calls OQ |
| D87 | v2 | INIT-212 | lower-version repeat probe | n/a | **defer**: blocked upstream (see §5) | v2-initialization 3 |
| D88 | v1 | JSONRPC-001 | add the `overview.mdx:12-14` citation | MANDATORY | optional | v1-overview 2 |
| D89 | v1 | CURSOR-003 | probe a real cursor from another session or a rewind-only cursor (`-32602`) | MANDATORY | follow-up | v1-session-fork OQ2-3, v1-prompt-turn OQ |

### Fixture and cross-check impact summary

- **A currently passing or conforming fixture changes verdict:** v2 `late_initialize_wrong_code.py` (D1 -> NON-CONFORMANT); v2
  `terminal_env_duplicate_names.py` (D19 -> CONFORMANT, expected `{AUTH-213}`); v1 `options_fork_always_fails.py` (D39,
  new FAIL); v2 `forks_without_cursors.py` (D41 WARN); v2 `conforming_full.py` (D27 FAIL unless `_base` stores
  titles; D41 WARN unless `_cursors.py` adds an end cursor); v2 set_title fixtures (`set_title_no_info_update.py`,
  `set_title_info_update_after_response.py`) must keep their exact FAIL sets once the TITLE rows run.
- **Cross-check baselines may move:** D1 (MANDATORY), D3 (MANDATORY probes), D6, D8, D12, D27 (v2 CAPABILITY), D15/D16,
  D31, D36, D39, D43, D47 (v1 MANDATORY, only if an agent rewinds); D45 only if dropped.

---

## 3. Ledger-only changes

**No decision needed** (they follow the spec text; slices L1/L2, or `--fix` in re-vendor):

- Citation remaps and pin bumps, done by the tooling.
- Statements that follow changed text:
  - v1:
    - agent-plan "falls back" / "complete list" (v1-agent-plan);
    - subagents late-response split, plus the L1/L2/L15 stage words (v1-subagents).
  - v2:
    - session-list `unarchive` "never resumes" and archive state "Closing or resuming" (v2-session-list);
    - subagents unknown-state mirror SHOULD and late-response SHOULD NOT (v2-subagents);
    - prompt-lifecycle housekeeping clause and UUIDv5 example (v2-prompt-lifecycle, v2-rfd-idempotency-keys);
    - elicitation L3 (new MUST NOT `toolCallId` with `requestId`) (v2-elicitation);
    - security first `:59` entry drops "and elicitations" (v2-security);
    - internal-cancellation entry drops "LLM context limit" (v2-cancellation);
    - session-delete entry widened to inactive sessions (v2-session-delete 2).
- Stale reasons, corrected:
  - v2 session-setup ledger[30] (v2-session-setup);
  - v2 fork-at-cursor entry, with the new `session-fork.mdx:105` basis (v2-prompt-lifecycle B.4, v2-session-fork 4);
  - v2 subagents fork entry that names v1's gate, plus 2 other reasons (v2-subagents);
  - v2 tool-calls rewrites `:391`, `:622`, `:788-791` (v2-tool-calls);
  - v1 `x-deserialize-default-on-null` reason tightening, optional (v1-session-config-options).
- Merges:
  - add the fork citation to the existing cursor-acceptance entry, both versions (v1 N2, v2 NL2);
  - v2 elicitation N4 -> L5 and N6 -> L4.

**Needs a decision** (each one is a ledger addition or removal):

| Kind | Items (source) |
|---|---|
| Removals | v1/v2 "SHOULD advertise `auth.status`" (D22); v2 Icon `src` (D53); v1/v2 set_title entry (D28); v1/v2 auth L3/L7, S3/S7 if rows are adopted (D23/D24) |
| New, forced by the update | new-surface 7 per version (D51); v2 overview L1 (idempotent/read-only repeats) and L2 (notifications not retried) (v2-overview); v2 prompt-lifecycle L1 (`unknown` when observability is lost) and L2 narrowed (D11); v2 session-setup L1 "tell the user" (D7); v2 tool-calls L1 (connection ends before answer), L2 (unknown/custom selected kind), L3 signal (D17); v2 security `reject_always` half + multi-user elicitation bind MUST (**merged with v2-elicitation N2**); v2 elicitation N1 (new shape text); v2 authentication N1 (state/accounts semantics), N2 (login retry, D25); v1 authentication state-semantics entry; v1 prompt-turn N1/N2 (sweep made MUST/SHOULD); v1 subagents NL2 (cancelling post-response parent work); plan "markdown content" (D55); fork entries (D42); v2 TITLE L1 (error message explains why), L2 (response title plain text) |
| New, pre-existing gaps | v2 prompt-lifecycle L3-L7; v2 session-setup L2-L5; v2 SCO L1 (priority order), L3 (categories not required); v2 elicitation N3, N5; v2 agent-plan L2/L3; v2 session-list line 214; v2 tool-calls L4 (`:17` SHOULD report tool calls); v2 transports widen (`:73`); v2 meta-patches O1 (`params._meta` placement); v1 cancellation internal SHOULD; v1 session-setup notices-not-replayed; v1 elicitation widen to the new MUST; v1 tool-calls parent->child message; v1 authentication merge L4/L5 (cosmetic) |
| Plain-text family (decide once for all) | v2 init `Implementation.title`; v2 SCO L2 names; v2 error L3 `message`; v2 auth N3 labels; v2 TITLE L2. Researchers split; most say optional, no keyword |
| v1/v2 disagreement | `planId` unique within the session: v1 N2 says add, v2 says don't record (v1/v2-agent-plan) |
| Recommended "nothing" | v2 enum-variant R12, terminal-output R12, tool-call-updates R7, rfd-overview RFD-only lines; v1 file-system client rules (the ledger excludes client rules) |

---

## 4. Slice plan

### Hot spots (shared files) and ownership

| Hot spot | Owner, so only one slice touches it at a time |
|---|---|
| `src/tck/v{1,2}/requirements.py`, `tests/v{1,2}/cli/_expectations.py`, `tests/v{1,2}/test_registry.py` | re-vendor (mechanical) -> then **area slices strictly one after another, per version** |
| `spec-tracker/maps/v{1,2}.toml` | re-vendor -> **one ledger slice per version (L1, L2)** that does all ledger work. Area slices do not touch maps |
| `src/tck/v{1,2}/conformance/_helpers.py`, `_subagents_connection.py`, `src/tck/common/harness/*`, `src/tck/v{1,2}/plugin.py`, `src/tck/v{1,2}/protocol.py`, `src/tck/v{1,2}/validation.py`, `tests/fixtures/agents/v{1,2}/{_base,_cursors,conforming,conforming_full}.py`, `docs/mock-client.md`, `docs/requirements.md` | re-vendor -> **infra slices I1 then I2 (serial)**. Area slices add only new defect-fixture files and test modules. If an area slice needs an infra change, it escalates |
| `README.md`, `docs/*` (other than the above), `CLAUDE.md`, `AGENTS.md` | R2 (mechanical) -> final **docs slice D**. Area slices report their README delta in their handoff |
| `cross-check/run.sh`, `.github/workflows/ci.yml` | id-alignment X -> cross-check C |

Note: `test_every_registry_id_is_referenced_by_at_least_one_test` (`tests/v2/test_registry.py:500`, same in v1)
**blocks a "register every row up front" slice**. That is why rows must land together with their tests, and why
registry edits run as a per-version serial chain.

### Sequence

```
Phase 1 (parallel):   R1 (v1 re-vendor)  ||  R2 (v2 re-vendor + all shared-file wording)
Phase 2 (parallel):   [I1 -> I2]  ||  L1 (v1 map)  ||  L2 (v2 map)
Phase 3 (waves):      v1 chain V1-a..V1-e (serial)  ||  v2 chain V2-a..V2-k (serial)
Phase 4 (serial):     X  id alignment (both versions)
Phase 5 (serial):     C  cross-check refresh
Phase 6 (serial):     D  docs/README sweep
```

Waves in phase 3 pair one v1 slice with one v2 slice. Their file sets are always disjoint (separate packages, test
trees, and fixture trees). Wave 1: V1-a || V2-a ... Wave 5: V1-e || V2-e, then V2-f..V2-k alone.

**Option B (faster, riskier):** I2 also inserts per-area comment anchors into `requirements.py`, each
`_expectations.py` set, and the `test_registry.py` lists. v2 area slices whose non-hot-spot files are disjoint
(marked "∥-ok" below) could then run in pairs, each inserting only under its own anchor. Recommend A. B saves about
3 serial steps on the v2 chain.

### Slices and their files

| Slice | Serial? | Implements | Files |
|---|---|---|---|
| **R1** v1 re-vendor | first; ∥ R2 | §1 v1 column; D2 (v1) | `src/tck/v1/schema/*`, `src/tck/v1/protocol.py`, `src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, `src/tck/v1/conformance/*.py` (docstrings/messages only), `tests/v1/test_subagent_helpers.py`, `tests/v1/test_run_prompt.py`, `tests/v1/cli/subagents/test_subagent_controls.py`, `tests/fixtures/agents/v1/*.py` (docstrings only) |
| **R2** v2 re-vendor | first; ∥ R1 | §1 v2 column + all shared wording; D2 (v2) | `src/tck/v2/schema/*`, `src/tck/v2/{protocol,requirements,__init__,plugin}.py`, `src/tck/v2/validation.py` (only if the checks flag it), `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/*.py` (prose), `tests/v2/test_validation.py`, `tests/v2/**` and `tests/fixtures/agents/v2/*.py` (prose), `src/tck/__init__.py`, `README.md` (`:19` opt, `:298`, `:331`), `CLAUDE.md`, `AGENTS.md`, `docs/development.md`, `docs/requirements.md:135`, `docs/spec-updates.md:43`, `docs/mock-client.md` (`:80`, `:101`, `:104`) |
| **I1** v1 infra | serial, before I2 | helpers/fixture base for D27, D36, D39-D41, D47-D50, D23; v1 harness fix (§5 Q3); D49 gate; D56 | `src/tck/v1/conformance/_helpers.py` (rewind connection `session:{cursors:{},rewind:{}}`, `session/rewind` + `quota/status` helpers), `_subagents_connection.py` and maybe `src/tck/common/harness/process.py` (answer agent requests during drain/load), `src/tck/v1/plugin.py` (`inferred:sessionRewind`), `tests/fixtures/agents/v1/{_base,_cursors,conforming,conforming_full}.py` (`session/set_title` handler + `_SESSION_CAPABILITY_KEYS` + titles in `session/list`; end `after` cursor; rewind/quota support or `-32601`; `auth/status_update` after `authenticate`; keep closed sessions known for OPTIONS-012), `docs/requirements.md` (gate list, § Tiers sentence), `docs/mock-client.md` (v1 rewind connection), helper unit tests under `tests/v1/`. Must keep every existing expectation green |
| **I2** v2 infra | serial, after I1 | helpers/fixture base for D3-D5, D9-D12, D15/D16, D19, D23, D27, D29, D31-D34, D41, D47-D50, D74/D76 | `src/tck/v2/conformance/_helpers.py` (PermissionPolicy error answer; prompt-after-cancel helper; rewind connection `session:{rewind:{}}`; quota helper), `src/tck/v2/plugin.py` (`inferred:sessionRewind`), `src/tck/v2/protocol.py` (`CONTENT_BLOCK_TYPE`/`ROLE`/`ICON_THEME`, command input-type set, if D74/D76), `tests/fixtures/agents/v2/{_base,_cursors,conforming,conforming_full}.py` (store titles + list them; `-32601` for unadvertised `auth/status`/`quota/status`; null-id -> `-32600`; unknown-session `-32002` on `tool_call/cancel`/`terminal/cancel`; accept post-cancel prompt + cancelled idle first; `auth/status_update` after login; non-idle `state_update` after the `session/new` response; SYSPROMPT `-32602`; continue on dead MCP server; reject relative `command`; end `after` cursor; ordered `updatedAt`; rewind/quota in `conforming_full`), `docs/mock-client.md` (v2 rewind connection, error policy), `tests/v2/test_helpers.py`, `tests/v2/test_run_prompt.py`. Must keep existing expectations green |
| **L1** v1 ledger | ∥ I1/I2/L2 | all approved v1 ledger items (§3, D22-D24, D28, D42, D51, D55) | `spec-tracker/maps/v1.toml` only |
| **L2** v2 ledger | ∥ I1/I2/L1 | all approved v2 ledger items (§3, D7 L1, D11 L2, D17, D22-D26, D28, D42, D51, D53, D55) | `spec-tracker/maps/v2.toml` only |
| **V1-a** new surface | v1 chain #1 | D47, D48, D50 | `src/tck/v1/requirements.py`, `conformance/test_client_capabilities.py`, `test_cursors.py`, new `test_rewind.py`, new `test_quota.py`, new v1 defect fixtures, `tests/v1/cli/client_capabilities/*`, new `tests/v1/cli/session_replay/test_rewind.py`, `tests/v1/cli/_expectations.py`, `tests/v1/test_registry.py` |
| **V1-b** titles | v1 #2 | D27, D28 (rows), D67 | `requirements.py`, new `conformance/test_session_titles.py`, new fixtures, new `tests/v1/cli/session_lifecycle/test_session_titles.py`, `tests/v1/cli/connection_setup/test_initialize.py` (id lists), `_expectations.py`, `test_registry.py` |
| **V1-c** auth | v1 #3 | D20, D21, D23, D24, D59/D60 | `requirements.py`, `conformance/test_authentication.py`, new fixtures, `tests/v1/cli/connection_setup/test_authentication.py`, `_expectations.py`, `test_registry.py` |
| **V1-d** fork / cursors | v1 #4 | D38, D39, D40, D41, D64, D89 | `requirements.py`, new `conformance/test_session_fork.py`, `test_cursors.py`, fixtures (`fork_ignores_cursor_id.py` docstring, new defects), `tests/v1/cli/session_replay/*` (incl. the `options_fork_always_fails` expectation), `_expectations.py`, `test_registry.py` |
| **V1-e** config / list / misc | v1 #5 | D30, D33 (v1), D35, D36, D44-D46 (text), D62, D63, D78, D79, D88 | `requirements.py`, `test_initial_config.py`, `test_session_options.py`, `test_session_capabilities.py`, `test_client_capabilities.py`, `test_extensibility.py`, `test_subagents.py` (docstring), new fixtures, `tests/v1/cli/{session_config,session_lifecycle,client_capabilities,wire_format}/*`, `_expectations.py`, `test_registry.py` |
| **V2-a** init / errors / JSON-RPC | v2 chain #1 | D1, D3, D4, D5, D34, D57 | `src/tck/v2/requirements.py`, `test_initialize.py` (docstring), `test_errors.py`, `test_jsonrpc.py`, `test_item_controls.py`, `test_session_options.py`, fixtures (`late_initialize_wrong_code.py`, `accepts_initialize_after_request.py`, new defects), `tests/v2/cli/{connection_setup,wire_format,tool_calls}/*`, `tests/v2/cli/_expectations.py`, `tests/v2/test_registry.py` |
| **V2-b** session setup | v2 #2 | D6-D10 + wording rows (CLOSE-206, MCP-203/204, CURSOR-001, RESUME-218) | `requirements.py`, `test_session_capabilities.py`, `test_session.py`, new fixtures, `tests/v2/cli/session_lifecycle/test_session_capabilities.py`, `tests/v2/cli/session_replay/*`, `_expectations.py`, `test_registry.py` |
| **V2-c** prompt lifecycle / cancel | v2 #3; ∥-ok with V2-e/V2-j | D11-D14, CANCEL-001 text, CANCEL-002 re-cite, INFO-CANCEL-201, D72, D73 | `requirements.py`, `test_cancel.py`, `test_background.py`, `test_prompt.py`, `test_permission.py` (only if D73), new fixtures, `tests/v2/cli/prompt_turn/*`, `_expectations.py`, `test_registry.py` |
| **V2-d** tool calls / permissions | v2 #4 | D15-D18 | `requirements.py`, `test_permission.py`, `test_patches.py` (PATCH-213 cite only), new `perm_*` fixtures, `tests/v2/cli/tool_calls/test_permission.py`, `_expectations.py`, `test_registry.py` |
| **V2-e** auth | v2 #5; ∥-ok | D19-D21, D23, D24, AUTH-005 text, D59/D60 | `requirements.py`, `test_authentication.py`, `terminal_env_duplicate_names.py` + new fixtures, `tests/v2/cli/connection_setup/test_authentication.py`, `_expectations.py`, `test_registry.py` |
| **V2-f** titles / list | v2 #6 | D27-D30, LIST-208/209 text, D67 | `requirements.py`, new `test_session_titles.py`, `test_session_capabilities.py` (list block, docstrings), new fixtures, `tests/v2/cli/session_lifecycle/test_session_capabilities.py` (set_title cases), `_expectations.py`, `test_registry.py` |
| **V2-g** config options | v2 #7 | D31-D33, D37, D68-D70, CONFIG-002 text | `requirements.py`, `test_session_config.py`, `test_session_options.py`, `test_initial_config.py`, new fixtures, `tests/v2/cli/session_config/*`, `_expectations.py`, `test_registry.py` |
| **V2-h** fork / cursors | v2 #8 | D38, D41, D65, D66, FORK-202 re-cite | `requirements.py`, `test_session_capabilities.py` (fork tests), `test_cursors.py`, fixtures (`forks_without_cursors.py`, `fork_ignores_cursor_id.py`, new end-cursor defect), `tests/v2/cli/session_replay/*`, `_expectations.py`, `test_registry.py` |
| **V2-i** subagents | v2 #9 | D43, D44, SUBAGENT-001/204 text | `requirements.py`, `_child_cancel.py`, `test_subagent_controls.py`, new violator fixture, `tests/v2/cli/subagents/test_subagent_controls.py`, `_expectations.py`, `test_registry.py` |
| **V2-j** new surface | v2 #10; ∥-ok | D47, D48, D50 | `requirements.py`, `test_client_capabilities.py`, `test_cursors.py`, new `test_rewind.py`, `test_quota.py`, new fixtures, `tests/v2/cli/client_capabilities/*`, new `tests/v2/cli/session_replay/test_rewind.py`, `_expectations.py`, `test_registry.py` |
| **V2-k** content / extensibility / commands / plans | v2 #11 | D52, D54, D74-D77 | `requirements.py`, `test_extensibility.py`, `src/tck/v2/open_enums.py`, `tests/v2/test_open_enums.py`, `test_slash_commands.py`, `test_patches.py`, new fixtures, `tests/v2/cli/*` (matching domains), `_expectations.py`, `test_registry.py` |
| **X** id alignment | serial | renames: v2 FORK-201/202/203 -> 001/002/003 (user approves each); verify shared ids TITLE, AUTH-009..012, LIST-005, PERM-001, OPTIONS-012, CLIENTCAP-010/011, REWIND, QUOTA, FORK-005; check new v2 `2xx` vs v1 | both registries, test markers, `tests/v{1,2}/cli/**`, `test_registry.py`, fixture docstrings, `cross-check/run.sh`, `.github/workflows/ci.yml` |
| **C** cross-check refresh | serial | re-observe the movers in §2 summary | `cross-check/run.sh`, `.github/workflows/ci.yml`, maybe `cross-check/sdk-pins.sh` |
| **D** docs / README | serial, last | README "What is covered"; docs consistency; blast-radius grep for renamed ids | `README.md`, `docs/*.md` |

Per CLAUDE.md, docs must change in the same change that makes them stale. Batching README into D meets that at the PR
level (one PR for the update). If the user wants per-slice README edits, give README to the v2 chain only and have
v1 slices hand their lines to the next v2 slice.

### README "What is covered" deltas (slice D)

- **v1:**
  - lifecycle line: add `session/set_title` (D27) and `session/fork` (D39-D41, D64);
  - negatives `ACP-CLIENTCAP-001..011` (rewind, D47);
  - auth line: add `auth/status_update` if D23;
  - error codes: set_title errors;
  - new bullets "Session rewind (unstable)" and "Quota (unstable)" if D48/D50.
- **v2:**
  - INFORMATIONAL bullet: remove "whether stdio/http MCP servers are accepted" (D7);
  - permission bullet: a selected reject or an error answer is not approval (D15/D16);
  - cancel bullet: a prompt after cancel is accepted, and the cancelled idle comes first (D11/D12);
  - JSON-RPC: null-id requests (D5);
  - session titles judged (D27), list ordering (D29);
  - `auth/status_update` (D23);
  - config uniqueness and custom types (D31, D68);
  - unknown-session `-32002` on `tool_call/cancel`/`terminal/cancel` (D4);
  - rewind/quota (D47/D48/D50);
  - optional: Preview wording at `:19`.

---

## 5. Open questions (upstream or user)

| # | Question | Route | Src |
|---|---|---|---|
| Q1 | `x-deserialize-default-on-null` carve-out (`src/tck/v2/validation.py` carve-out 5) tolerates an agent-sent `null` for `AuthMethodTerminal.args`/`env`, which are typed array-without-null. Upstream `AGENTS.md:42` says `x-deserialize-*` markers are SDK leniency. Keep, or drop (validation-wide; then remove "`null` counts as omitted" from AUTH-006 in both versions)? Does v1's `validation.py` have the same carve-out? | user / validation owner | v2-extensibility, v2-authentication, v1-session-config-options |
| Q2 | INIT-212: does a failed lower-version `initialize` repeat (`-32022`) leave the earlier initialization in effect? `initialization.mdx:129` vs `:139` conflict. No row should judge the post-state until clarified | upstream | v2-initialization D1 |
| Q3 | v1 harness risk: the docs now allow a parent `session/request_permission` after its prompt response. `_drain`/`wait_for_response` (`harness/process.py:288-308`) don't answer agent requests, so `session/load`/probes on the subagents connection can stall and FAIL/SKIP for a TCK reason. Fix in I1? Does the same apply to v2's subagents connection (not checked)? | user (scope) + programmer | v1-subagents |
| Q4 | CANCEL-216: can SDK-based agents process `session/cancel` and the next `session/prompt` out of wire order? That decides whether the test spaces the writes | researcher (Rust/Python SDK) | v2-prompt-lifecycle OQ |
| Q5 | v1 OPTIONS-012: the v1 `error.mdx:71` text is new, but no v1 unit researched a row. Add it on v2's analysis (rule B), or research it? | user | v1-error OQ |
| Q6 | LIST-005: is it forced for v1 (keyword sweep) and only a gap for v2? Affects only the forced/optional count | none blocking | v1/v2-session-list |
| Q7 | Does spec-tracker validate row ids named inside ledger reasons? If yes, L1/L2 must wait for the area slices or avoid naming new ids | programmer | own |
| Q8 | Does any test assert the CLI help text "2 is the Draft…" (`src/tck/__init__.py:32`)? My grep of `tests/` found none | programmer (R2) | own |
| Q9 | Upstream doc gaps (report, no TCK action): no draft page defines `session/rewind`; the v1 `prompt-turn.mdx` update table omits `session_rewound`; cursor-clearing SHOULD vs "no `cursor_update`" for rewound cursors; v2 gates `-32003` on `quota` in `overview.mdx:367` but not in `error.mdx`; the v1 schema lacks `QuotaExceededErrorData`; the stale "every update before it is replayed" claim in the `SessionUpdate` description | upstream | new-surface, v2-rfd-session-replay-complete D1 |
| Q10 | C2 tier (set_config_option during a turn) and OPTIONS-201 runtime evidence need SDK or agent-repo checks that were not done | researcher, if wanted | v2-session-config-options, v2-rfd-session-options |
| Q11 | Positive-control gap: PERM-002/203/204 and the new reject rows pass trivially for an agent that never completes a gated tool call. Accept as a known limitation? | user | v2-rfd-permission-requests |
| Q12 | v2-subagents: should the v2 SUBAGENT-203 row text drop "TCK advertises no elicitation capability" (coverage prose, not a ledger reason)? | user (cosmetic) | v2-elicitation, v2-subagents |
