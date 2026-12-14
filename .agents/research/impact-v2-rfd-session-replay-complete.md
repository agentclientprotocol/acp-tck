# Impact: tracked RFD `docs/rfds/v2/session-replay-complete.mdx` (v2), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (base `3ea94133`), local checkout not pulled. TCK registry `src/tck/v2/requirements.py`, ledger `spec-tracker/maps/v2.toml`, tests `src/tck/v2/conformance/test_session_capabilities.py` on branch `spec-update-6cfd016`.
**Confidence:** high. Every agent rule in the RFD is restated, usually word for word, in the v2 draft docs (`session-setup.mdx#replay-complete`, `#child-sessions`, `subagents.mdx#resuming` / `#replayed-child-history`) and in the schema. Nothing is stated only in the RFD.

**Stage at target:** Preview (`docs/docs.json:225` group "Preview" > "v2", entry at `:245`). Moved from Draft in this range: RFD revision history `:236`, upstream commit `2d9c2c26` (#2961). Content change: `99678cef` (#2927), "clarify what replay_complete guarantees".

## Answer

- **Rows or ledger entries that cite this RFD: 0.** Nothing in `src/`, `spec-tracker/`, `tests/`, `docs/` or `README.md` cites `rfds/v2/session-replay-complete`, so no stage label needs a `(Preview RFD)` refresh. The rows for `replay_complete` (ACP-RESUME-218..224, 226; ACP-CURSOR-00x windows) cite only the docs and schema, which is correct under docs precedence.
- **Agent rules in the RFD: 17.** All 17 are stated in the draft docs, so the tier cap does not apply.
  - 11 are covered by an existing row or ledger entry, unchanged in substance. Their citation refreshes belong to the session-setup and subagents units.
  - 5 are permissive or definitional and need no row (e.g. no required order between sessions' markers).
  - 1 is an older partial gap with an optional extension. It is not caused by this range.
- **New rows: 0. New ledger entries: 0. Retier or removal decisions: 0.**
- **Changes in this range:** the RFD and docs now say a live update sent *before* the agent received the request can arrive before `replay_complete` (RFD `:79`, docs `session-setup.mdx:385`). The old "every update before it is replayed history, every update after it is not" claim is gone from the RFD and the docs, but still survives in the schema's `SessionUpdate` variant description (D1).
  - No current row is invalidated: RESUME-220 drains a quiet period before resuming, and RESUME-223/225/226 already start judging at the agent's first message naming the resumed session.
  - This is relevant context for the session-setup unit's **decision 1** (judging 4 more kinds in ACP-RESUME-220). The quiet period before the resume is what keeps that decision robust. I recommend saying so in the row text (see Test impact).
- **No user decision is owned by this unit.** Decision 1 belongs to `impact-v2-session-setup.md`. Nothing in this RFD contradicts that recommendation: RFD `:75-77` states the same MUST and names `available_commands_update` and `config_option_update` as held updates.

## Rule-by-rule classification

Docs paths are relative to `docs/protocol/v2/draft/`. Line numbers are at target `6cfd016a`.

### Covered by an existing row or ledger entry (unchanged in substance)

| # | RFD rule (target line) | Tier in RFD | Docs statement (governs) | Covering row / ledger | Status |
|---|---|---|---|---|---|
| R1 | Send `replay_complete` exactly once on the named session for each `session/resume` with a `replayFrom` cursor, after the last replayed update, before the response (`:66`) | MUST | `session-setup.mdx:378` (same words); `:216`; `:343-345`; schema `ReplayComplete` (`schema/v2/schema.unstable.json:8460`, "MUST send this exactly once") | ACP-RESUME-218 (CAPABILITY `capabilities.session`) | unchanged. The session-setup unit refreshes the citation (`:216,343-345,378-379`) |
| R2 | Send it for an empty replay too (`:67`) | MUST | `session-setup.mdx:379` | ACP-RESUME-218 (the first resume, on an unprompted session) | unchanged. RFD wording "empty history" -> "empty replay" in this range. See G1 for the "first update" half |
| R3 | MUST NOT send it for `replayFrom` omitted/`null` or for `session/new` (`:68`) | MUST NOT | `session-setup.mdx:380`; schema `ReplayComplete` | ACP-RESUME-219 | unchanged |
| R4 | MUST NOT send it when it cannot finish the replay (`:69`) | MUST NOT | `session-setup.mdx:381`; schema `ReplayComplete` | ACP-RESUME-221 covers the observable case (cursor rejected with `-32602`). Agent-internal failure is not inducible | unchanged |
| R5 | From receipt of the request until the marker, each `session/update` for the session MUST be replayed history; the agent holds the rest until after it (`:75-77`) | MUST | `session-setup.mdx:383` (same MUST). Its examples go further: "the updates of current-state synchronization" where the RFD names only `state_update` | ACP-RESUME-220 (+ ACP-RESUME-218 for replayed history *after* the marker) | unchanged here. The scope of the judged kinds is session-setup **decision 1** |
| R6 | An agent request (`session/request_permission`, `elicitation/create`, a reestablished pending request) SHOULD wait until after the marker (`:85`) | SHOULD | `session-setup.mdx:389` (SHOULD); `subagents.mdx:492` for children | ACP-RESUME-222 (ADVISORY) | unchanged. Its `subagents.mdx:488` citation is now `:492` (subagents unit) |
| R7 | An agent that rejects the cursor with `-32602` replays nothing and sends no marker (`:128`) | stated as fact | `session-setup.mdx:407` | ACP-RESUME-221 | unchanged |
| R8 | Each child announced with `subagent_update` between the request and the response gets exactly one marker on its own `sessionId`, after its announcement and its last replayed update; also for a child with no history; an unannounced child gets none (`:113`) | MUST | `session-setup.mdx:415`; `subagents.mdx:467,490` | ACP-RESUME-223 | unchanged |
| R9 | Hold live updates and requests for each announced child until that child's marker (`:114`; reworded in this range) | MUST for updates (through `:111` "rules apply to each session separately"), SHOULD for requests (`:85`) | `session-setup.mdx:413,416`; `subagents.mdx:468` (current child updates after the child's marker), `:492` (a child request SHOULD wait) | ACP-RESUME-223 (only a child `state_update` before the child's marker) | partial, older gap. The session-setup report's "optional extension" covers child requests. See G2 |
| R10 | The parent's marker is the freshness boundary: a replayed `subagent_update` is historical; a current one for each child in `background` follows the parent's marker (`:122`) | descriptive (no keyword in the RFD) | `session-setup.mdx:417,432` (MUST); `subagents.mdx:469,474` (MUST) | ACP-RESUME-224 (row text already says "the Preview RFD states it without a keyword; the docs govern". That remark is about `rfds/subagents.mdx`, which is now Completed; subagents unit) | unchanged |
| R11 | Agents SHOULD report known gaps after the marker, e.g. with a notice (`:99`, `:232`) | SHOULD | `session-setup.mdx:393`; `subagents.mdx:491` | Ledger `not_requirement` at `session-setup.mdx:392 @ 3ea94133` ("Not observable: the client cannot know what history the agent no longer has") | unchanged. The citation moves to `:393` (session-setup unit) |

The marker does not make the session active (RFD `:71`, docs `session-setup.mdx:391`). That rule is a ledger entry, `session-setup.mdx:52,390 @ 3ea94133` ("Not observable as pass/fail"). It is unchanged, and the session-setup unit refreshes it to `:391`. I count it as covered.

### Permissive or definitional: no row, no ledger entry needed

| # | RFD rule (target line) | Docs | Why nothing is needed |
|---|---|---|---|
| P1 | The variant has no required fields and accepts `_meta` (`:62`) | `session-setup.mdx:376`; schema `ReplayComplete` (`_meta` only) | Schema validation of every received `session/update` already covers it |
| P2 | A live update sent before the agent received the request may arrive before the marker (`:79`, new in range) | `session-setup.mdx:385`; schema `ReplayComplete` description | A permission, not an obligation. It constrains how the TCK judges R5/R9 (see Test impact) |
| P3 | Foreground work still running during a resume is split at a cut point: history before the marker, the rest after; a running replayed tool call keeps its live status (`:83`) | `session-setup.mdx:387`, `:230` | Permissive. RESUME-218/220 avoid it by resuming only after a turn reached idle |
| P4 | The markers of different sessions have no required order (`:115`) | `session-setup.mdx:418`; `subagents.mdx:467` | Permissive. ACP-RESUME-223 imposes no order between sessions (checked against its row text) |
| P5 | The marker is required for agents that advertise `capabilities.session`; no agent or client capability (`:103-107`) | Implicit: `initialization.mdx:286-291` (`session: {}` means the baseline methods, including `session/resume`) and `session-setup.mdx:378` (unconditional MUST) | Confirms the existing `capabilities.session` gate of ACP-RESUME-218..224 |

Client-side rules in the RFD are out of scope as agent requirements:
- the outcome table (`:89-95`; docs `session-setup.mdx:395-405`);
- Clients SHOULD NOT send a second replaying resume while one is pending (`:214`, `:230`; docs `:409`);
- the Client waits for a successful response before `session/cancel` for a child (`:122`, `:202`; docs `subagents.mdx:461`).

The TCK, as a client, complies with the second rule (`resume_session` awaits each response, and no test runs resumes concurrently) and with the third (no test cancels a child during a resume).

### Older gaps (not caused by this range; optional)

- **G1. Empty replay: "It is then the first `session/update` the Agent sends for that session after it receives the request"** (RFD `:67`, `:126`; docs `session-setup.mdx:379`, MUST).
  - ACP-RESUME-218 counts the marker on the unprompted session's resume, but does not judge that nothing precedes it.
  - Optional extension: on that resume, after a quiet-period drain, FAIL if any `session/update` for the session precedes `replay_complete`. Keep the tier (CAPABILITY `capabilities.session`). The drain matters because of P2: the helper's session may still be emitting `available_commands_update`/`session_info_update` from `session/new` or the probe resume.
  - The text was already at base (old wording "Then it is the first `session/update` for the session after the request"), so this is not a range change. Proposed as an optional tightening for the orchestrator only.
- **G2. Child live updates other than `state_update` before the child's marker** (docs `session-setup.mdx:413,416`; `subagents.mdx:468`).
  - ACP-RESUME-223 judges only a child `state_update`. The same split as ACP-RESUME-220 (a child `notice` or `prompt_suggestions_update` before the child's own marker) could be judged per child.
  - Child requests before the child's marker (SHOULD, `subagents.mdx:492`) are the session-setup report's "Optional extension: ACP-RESUME-222 to child sessions". Not duplicated here.

### Removed / new / new deliberate non-requirement

- **Removed: none.** The RFD sentences removed in this range were claims, not agent rules:
  - "Every update before it is replayed history. Every update after it is not." (old `:12`);
  - "One JSON-RPC connection is ordered, so the buffer is local to the Agent." (old `:77`);
  - "No marker means that the replay of every session is complete." (old `:118`, a typo for "Each marker"; the session-setup unit records the docs-side fix).

  The agent MUST at `:75` survives in reworded form ("From the time the Agent receives the replay request ...").
- **New rows: none.** **New ledger entries: none.**
- **Stage-label refresh: none needed** (no citation exists). If the orchestrator wants the RFD as secondary context on ACP-RESUME-218..223, the label is `docs/rfds/v2/session-replay-complete.mdx:<line> (Preview RFD)`. I do not recommend it, because the docs state every rule.

## Test impact

- **No test, fixture or CLI expectation changes because of this RFD.**
- **ACP-RESUME-220 row text (recommendation for whoever applies decision 1):** add "after a quiet period" next to "Checked after a turn that reached idle".
  - The test already drains a quiet period (`_resume_replay_after_turn`, `test_session_capabilities.py:749-760`).
  - Docs `session-setup.mdx:385` / RFD `:79` now say a live update the agent sent before receiving the request may legitimately precede the marker. The drain is what makes judging `session_info_update`/`usage_update`/... before the marker safe against an asynchronous title or usage report.
  - The docstring citations `:239`/`:384` are stale (session-setup unit).
- The vendored schema's `ReplayComplete` description (`src/tck/v2/schema/schema.unstable.json:7677`) is the base text. The schema vendoring step updates it. It does not affect validation, because the shape (only `_meta`) is unchanged.

## Discrepancies

- **D1 (schema vs docs and RFD, new in range).** The `SessionUpdate` union's `replay_complete` variant description still reads "Every update for the session between the `session/resume` request and this update is replayed history. Every update after it is not."
  - Locations: `schema/v2/schema.unstable.json:7068`, `schema/v2/schema.json:5257`.
  - This contradicts docs `session-setup.mdx:385` and RFD `:79`: an in-flight live update can arrive between the request and the marker. It also contradicts the updated `ReplayComplete` `$def` description in the same schema (`schema.unstable.json:8460`): "If the session is already active on the connection, a live update the Agent sent earlier can still arrive after the Client sends the request. The marker signals the end of the requested replay, not its start."
  - Upstream PR #2927 updated the `$def` and the docs but not the variant description. The docs govern. The TCK should not judge by the variant text.
- **D2 (wording, not a conflict).** For updates held until after the marker, RFD `:77` names `state_update`, while docs `session-setup.mdx:383` say "the updates of current-state synchronization". That set also covers the `background` items' current `tool_call_update`/`terminal_update`/`subagent_update` (`:432`) and, per the session-setup unit, `session_info_update`/`usage_update`. The docs are broader and govern. RFD `:81` agrees in substance ("Current-state synchronization ... follows the marker").
- **D3 (fork, silent docs, no conflict).** RFD FAQ `:216-218` says the marker does not cover `session/fork`. The docs say nothing explicit, and the MUST NOT lists (RFD `:68`, docs `:380`) name only `session/resume` without a cursor and `session/new`. `session-fork.mdx:28-30,105` shows that fork history reaches the client through a later `session/resume` with `replayFrom`, which does get a marker. So nothing is a requirement for the fork request itself. Propose nothing.

## Open questions

- None blocking.
- For the orchestrator: decide whether to schedule the optional tightenings G1 (empty-replay "first update") and G2 (child non-history updates before the child's marker). Both are older gaps, not range changes. G2 overlaps the session-setup report's optional ACP-RESUME-222 extension.
- D1 could be reported upstream (schema variant description not updated by #2927). Whether to report it is outside this unit.
