# Impact: v2 tracked RFD `docs/rfds/v2/background-work.mdx` (full Preview audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol checkout `agent-client-protocol-2` @ target
`6cfd016aa671d049c7ae35a0354f09b68168050c` (HEAD, not pulled), base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`.
I read the whole RFD at the target (405 lines) and its diff (+21/-8). I read the v2 draft docs that absorb it:
`prompt-lifecycle.mdx` (Foreground and background work, Failures, Session states, Cancellation),
`tool-calls.mdx` (Reporting, Requesting permission, Status, Cancelling tool calls, Cancelling terminals),
`session-setup.mdx` (lifecycle, resume, current-state sync, close), `subagents.mdx` and `cancellation.mdx`.
I compared the `schema/v2/schema.unstable.json` background and cancel `$defs` between base and target in a script.
Stage: the RFD sits in the `docs/docs.json` group "Preview > v2" at the target, so it is a **Preview RFD**.
TCK: `src/tck/v2/requirements.py` and `spec-tracker/maps/v2.toml` on branch `spec-update-6cfd016`.
Cross-read: `impact-v2-prompt-lifecycle.md`, `impact-v2-cancellation.md`, `impact-v2-tool-calls.md`.
I did not consult the reference SDKs, because the docs state every agent rule explicitly.
**Confidence:** high. Phase 1 of the RFD put its rules into the docs and schema, which this audit confirms rule
by rule. The few RFD-only statements carry no RFC keyword.

All line numbers are at `6cfd016a`. "PL" means `docs/protocol/v2/draft/prompt-lifecycle.mdx`, "TC" means
`tool-calls.mdx`, "SS" means `session-setup.mdx`, and "RFD" means `docs/rfds/v2/background-work.mdx`.

## Answer

- **Rows or ledger entries that cite this RFD: 0.** No v2 row and no ledger entry cites
  `docs/rfds/v2/background-work.mdx`, and nothing else in `src/`, `tests/`, `docs/` or `spec-tracker/maps/`
  cites it either. That was true at base too, because the RFD was a Draft then. **No stage label needs
  refreshing.**
- **RFD agent rules audited: 40.** The v2 draft docs or schema state every agent MUST, SHOULD and MAY in the
  RFD. Docs govern, so the tier cap never applies, and each rule is already covered by a row or a ledger entry.
  - **Unchanged by this RFD:** 37. Line moves in the docs belong to the doc units.
  - **Covered by a change that the doc units already decided:** 3, all owned by the prompt-lifecycle unit:
    - ACP-STATE-208: the finalize-before-removal MUST is now conditional (PL decision 1).
    - ACP-STATE-210: drop the housekeeping caveat.
    - Ledger PL L2: the follow-up waits for `idle(cancelled)`.

    This RFD carries the same wording, so it adds nothing to those decisions.
  - **New rows: 0. New ledger entries: 0. Removed: 0. Retiers: 0.**
- **RFD-only statements:** 6 (RFD:56b, 83, 127b, 199-child, 225, 282). None carries an RFC keyword, so each
  is definitional, permissive or non-normative. Proposed: nothing. One optional citation extension is listed
  under O1.
- **Doc/RFD conflicts:** none that is substantive. Four minor discrepancies are recorded below (D1-D4).
- **Decisions for the user:** none required. O1 is optional.

## Rule-by-rule audit (agent rules in the RFD)

Each row of the table gives the RFD line, the rule, where the docs or schema state it (they govern), the
covering TCK row or ledger entry (`v2.toml:<line>` is the `statement` line), and the classification.

### Representation of background work

| # | RFD | Rule (RFD) | Docs/schema (primary) | Covering row/ledger | Class |
|---|---|---|---|---|---|
| 1 | 56 | While a terminal is listed, the Agent **SHOULD** keep its output current whenever it can read it | PL:194 (same SHOULD) | ledger `v2.toml:183` (citation PL:190 -> 194, PL unit) | unchanged |
| 2 | 56 | The launching tool call keeps referencing the terminal; its status follows the agent's own tool lifecycle (no keyword) | TC:591 (descriptive) | ACP-PATCH-211 (a tool call referencing a live listed terminal is live) | unchanged |
| 3 | 57 | Work without a process keeps reporting status on the same `toolCallId` (descriptive) | PL:195 | none needed | unchanged |
| 4 | 62 | When the Agent knows the work continues, it **SHOULD** keep the tool call non-final and list it | PL:198 | ledger `v2.toml:188` | unchanged |
| 5 | 62 | The Agent **MAY** start its own tool call for work with no tool call, and sends it before the first list that names it | PL:198; TC:126 | MAY: none. "Before the first list" is ACP-STATE-207 | unchanged |
| 6 | 62 | A final status is never reopened; a new tool call is started instead | PL:198; TC:429 | ACP-PATCH-210 | unchanged |
| 7 | 64 | The Agent **SHOULD NOT** list housekeeping; visible housekeeping is a tool call that is listed like any other | PL:200 | ledger `v2.toml:188`; ACP-STATE-210 (caveat removal: PL decision 4) | covered by PL decision |

### Tool-call statuses

| # | RFD | Rule | Docs/schema | Covering | Class |
|---|---|---|---|---|---|
| 8 | 68-75, 87 | `paused` is a `ToolCallStatus` variant; `pending` is generalized | TC:401-413; `#/$defs/ToolCallStatus` (unchanged base -> target) | ACP-ENUM-201 (defined value or `_`) | unchanged |
| 9 | 81 | An Agent does not move a tool call back to `pending` (reworded in range from "Statuses never go back") | TC:427 (includes `"status": null`) | ACP-PATCH-210 | unchanged (the RFD now matches the docs wording) |
| 10 | 82-85 | Scheduled wakeup goes `pending` -> `completed`; a cron job stays `pending`; `in_progress`/`paused` may alternate; a paused call ends as final | TC:427 (wakeup, alternation); the cron detail is RFD-only (example, no keyword) | ACP-PATCH-210 (allows these transitions) | unchanged |

### Cancellable tool calls and terminals

| # | RFD | Rule | Docs/schema | Covering | Class |
|---|---|---|---|---|---|
| 11 | 106-107 | `capabilities` is a nullable patch; `cancel` object or `null` | TC:446; `#/$defs/ToolCallUpdate/properties/capabilities`, `#/$defs/ToolCallCapabilities` | client-side tracking in `_helpers.py` (`_advertises_cancel`) | unchanged |
| 12 | 108 | The Agent **SHOULD** stop advertising `cancel` once the tool call is final | TC:446; `ToolCallCapabilities.cancel` description | ACP-PATCH-212 (ADVISORY) | unchanged |
| 13 | 125 | Empty result on acceptance; a final-status `tool_call_update` confirms (`completed`/`failed` allowed) | TC:464 (**MAY** for completed/failed); `#/$defs/CancelToolCallRequest` | ACP-TOOLCANCEL-201, -202, -203 | unchanged |
| 14 | 126 | `-32602` for an unknown, final or non-cancellable tool call | TC:465 (adds the repeated-request case) | ACP-TOOLCANCEL-204..211 | unchanged |
| 15 | 127-129 | Cancelling a tool call does not change the foreground state; this also works for foreground tool calls | TC:466; schema `CancelToolCallRequest` | ledger `v2.toml:762` | unchanged |
| 16 | 147 | The Agent **SHOULD** stop advertising `cancel` once the terminal reports `exitStatus` | TC:604; `TerminalCapabilities.cancel` description | ACP-PATCH-212 | unchanged |
| 17 | 164 | Empty result on acceptance; a `terminal_update` with `exitStatus` confirms | TC:620; `#/$defs/CancelTerminalRequest` | ACP-TERMCANCEL-201, -202, -203 | unchanged |
| 18 | 165 | `-32602` for an unknown, exited or non-cancellable terminal | TC:621 | ACP-TERMCANCEL-204..211 | unchanged |
| 19 | 166-167 | The terminal is not released; no change to the foreground state or to a referencing tool call's status | TC:622 | ledger `v2.toml:767` (statement extension already proposed by the tool-calls unit) | unchanged |

### The `background` list

| # | RFD | Rule | Docs/schema | Covering | Class |
|---|---|---|---|---|---|
| 20 | 173, 255 | `background` on `running`/`requires_action`/`idle` (and `unknown`, per 255) | PL:202 (all four); `#/$defs/{Running,RequiresAction,Idle,Unknown}StateUpdate/properties/background` | ACP-STATE-206 (judges all four) | unchanged (see D1) |
| 21 | 191 | It is a complete snapshot; `[]` means nothing is running | PL:217 | definitional; part of the ACP-STATE-208 rationale | unchanged |
| 22 | 192 | An Agent that reports background work **MUST** include `background` on every `state_update` | PL:218; schema `background` description | ACP-STATE-206, ACP-RESUME-217 | unchanged ("or it is malformed" removed: a Client rule, no TCK effect) |
| 23 | 193 | The Agent **SHOULD** re-send the state when background work starts or ends; a repeated `idle` is not a new completion | PL:219 | ACP-STATE-209 (end), ACP-STATE-210 (start) | unchanged ("without a new stop reason" dropped: Client interpretation) |
| 24 | 194a | The Agent **MUST** announce each item before the first snapshot that lists it (`tool_call_update`; "`tool_call` or" dropped in range) | PL:220; `#/$defs/BackgroundWork` description | ACP-STATE-207, ACP-RESUME-213, ACP-RESUME-224 | unchanged (ACP-STATE-207 already accepts only `tool_call_update`) |
| 25 | 194b | When a terminal exits or a tool call ends, the Agent **MUST** send `exitStatus`/final status before the snapshot that removes it | PL:220 (identical wording); `BackgroundWork` description | ACP-STATE-208 | covered by PL decision 1 (keep CAPABILITY, reword the rationale). RFD:194 "so a Client never treats finished work as abandoned" is the cited secondary context there |
| 26 | 195 | The Agent **SHOULD** report `running` in the snapshot that removes the item when it knows of follow-up work; the follow-up waits for `idle(cancelled)` (new in range) | PL:221 (same, including the new sentence) | ledger `v2.toml:193`; PL unit's proposed ledger L2 for the new ordering clause | covered by PL decision |
| 27 | 196 | Items reference entities in this session / a child associated through `subagent_update` | PL:220; SS:432; `BackgroundTerminal`/`BackgroundToolCall`/`BackgroundSubagent` | ACP-STATE-207 ("for the same session") | unchanged |
| 28 | 198 | `pending` and `paused` tool calls stay listed (they are live) | PL:195; `BackgroundWork` `tool_call` branch description | ACP-STATE-208 (dropping one unfinished is a FAIL) | unchanged |
| 29 | 199 | Work that foreground work waits on is not listed; work moves into the list when it detaches | PL:222 (terminal or tool call only) | ledger `v2.toml:198` | unchanged (child-session part RFD-only: D3, O1) |
| 30 | 200 | A detached child is listed while not `idle` or while its own list is non-empty or not reported | PL:224; `BackgroundWork` `subagent` branch description | ledger `v2.toml:203` (Deferred) | unchanged |
| 31 | 201 | The Agent **MUST NOT** also list a tool call whose only live work is a listed terminal | PL:222; `BackgroundWork` description | ACP-INFO-BACKGROUND-201; ledger `v2.toml:198` | unchanged |

### Cancellation, close, fork, resume

| # | RFD | Rule | Docs/schema | Covering | Class |
|---|---|---|---|---|---|
| 32 | 211 | `session/cancel` covers foreground work only; listed work keeps running | PL:1471; cancellation.mdx:55; subagents.mdx:409 | ledger `v2.toml:806`; ACP-INFO-BACKGROUND-202 | unchanged |
| 33 | 213 | Final updates of the cancelled foreground work come before `idle(cancelled)`; the Agent does not wait for listed work (new in range) | PL:1485 (MUST); cancellation.mdx:54-55 | ACP-CANCEL-001, ACP-CANCEL-002 (cancellation unit re-cites) | unchanged (already in the docs) |
| 34 | 215 | The Agent **MUST** cancel each permission request of the cancelled foreground work with `$/cancel_request`; requests for listed work stay open | PL:1477; cancellation.mdx:52 | ACP-CANCEL-209, ACP-CANCEL-213; ledger `v2.toml:806` | unchanged |
| 35 | 216 | A permission request for listed work **SHOULD** reference the item in `subject`; the Agent **MUST** list the work before sending the request | TC:272 | ledger `v2.toml:712` | unchanged |
| 36 | 218 | On `error`, only the failed work's tool calls are finalized; listed work keeps running | PL:1278 (SHOULD finalize, listed exempt) | ACP-PATCH-211 | unchanged |
| 37 | 219 | A child's `session/cancel` stops its foreground work, not its own list; closing the root stops the whole tree (reworded in range) | subagents.mdx:409-411; SS:477 | ACP-SUBAGENT-202 (judges only unlisted descendants); ledger `v2.toml:848` | unchanged |
| 38 | 221-224 | `session/close` stops all listed work; the Agent **MUST** cancel every pending permission request with `$/cancel_request` before responding; the Agent **MAY** send final updates first | SS:477 (also elicitations) | ACP-CLOSE-205 (permission MUST); ledger `v2.toml:519` (stopping background work is not observable); MAY: none | unchanged |
| 39 | 227 | A fork starts with no background work; its snapshots report `background: []` until it starts its own | SS:50; subagents.mdx:444 | ACP-FORK-206; ledger `v2.toml:474` | unchanged |
| 40 | 229-231 | The resume snapshot carries `background`; the Agent **MUST** send a current update for each listed item that the replay did not deliver, before the snapshot | SS:188, 432; subagents.mdx:474 | ACP-RESUME-213, ACP-RESUME-217, ACP-RESUME-224 | unchanged |

Client-only rules in the RFD are out of ledger scope under `docs/requirements.md`. They are 56c (Client MUST NOT
treat a terminal as hung), 77, 124/163 (Client MUST NOT send cancel unless `cancel` is advertised), 197, 205
(grace period), 207, 214, 215c-d and 223a/c. The TCK as a client already obeys 124/163, except in the
deliberate probes ACP-TOOLCANCEL-204/206/208/210 and ACP-TERMCANCEL-204/206/208/210, whose row text documents
the departure.

## RFD-only statements (tier cap check)

None of the following is a MUST or SHOULD, so the cap has nothing to turn into a CAPABILITY or ADVISORY row.

| RFD | Statement | Why nothing | Proposal |
|---|---|---|---|
| 56b | "An Agent that can't read the output may report only the terminal's command and, later, its `exitStatus`." | Lowercase "may": a permission | nothing |
| 83 | A recurring cron job stays `pending` until deleted or the session closes, then becomes `completed`/`cancelled` | An example of rule 9/10 with no keyword; ACP-PATCH-210 already allows it | nothing |
| 127b | "The Agent decides what, if anything, to tell the model about it." | Permissive, and internal to the agent | nothing |
| 199 | A **child session** that foreground work waits on is foreground work and is not listed | PL:222 names only terminals and tool calls. The RFD has no keyword, so the rule is definitional. It is unobservable for the same reason as ledger `v2.toml:198` (the client cannot tell what foreground work waits on) | nothing required; optional O1 |
| 225 | Work not owned by the session that survives close (a durable cron job) is out of scope and is not listed | No keyword; the docs already define background work as "session-owned" (PL:192); unobservable | nothing |
| 282 | Adapters "should send final updates for listed work on `session/close`" | Lowercase adapter guidance in the implementation plan, not a protocol rule; the docs make it a **MAY** (SS:477) | nothing (see D4) |

## Stage-label refresh

None. No row, ledger `citation`, ledger `reason`, failure message or doc in this repo cites
`docs/rfds/v2/background-work.mdx`. I searched `src/`, `tests/`, `spec-tracker/maps/`, `docs/` and
`README.md`; the only hits for "background-work" are prose in `tests/v2/cli/_expectations.py:351`,
`tests/v2/cli/prompt_turn/test_background.py:128` and `docs/README.md:15`, none of them a citation.

## Optional

- **O1.** For the child-session half of RFD:199, add `docs/rfds/v2/background-work.mdx:199 (Preview RFD)` as
  secondary context in two places:
  - ACP-SUBAGENT-202's citation. Its text relies on "foreground work is not listed in `background`" for
    children, which the docs state only for terminals and tool calls (PL:222) and through the definition in
    subagents.mdx:360.
  - Ledger `v2.toml:198`, extending the statement to "a terminal, tool call or child session". The reason
    stays the same.

  Neither change alters what is judged. If the user does neither, nothing is lost.

## Test impact

None from this unit. The rows and ledger entries above change only through the doc units' line remaps and
their decisions (PL: STATE-208 rationale, STATE-210 caveat and message, ledger L2; tool-calls: ledger
`v2.toml:767` extension; cancellation: CANCEL-002 citation). No fixture, CLI expectation or test changes
because of the RFD. After all 17 tracked-RFD audits finish, the orchestrator moves the `rfd_audit` marker in
`spec-tracker/maps/v2.toml:28` to `6cfd016aa671d049c7ae35a0354f09b68168050c`.

Side note, not this unit's to change: the docstring of `_advertises_cancel`
(`src/tck/v2/conformance/_helpers.py:2877-2879`) says "A malformed value means no controls
(`#/$defs/ToolCallCapabilities`)". The RFD revision of 2026-11-19 removed the protocol statement about malformed
`capabilities`. The target schema still carries `x-deserialize-default-on-error` on
`ToolCallUpdate.capabilities`, so the TCK's conservative client behaviour stays sound. Only the wording could
cite that annotation instead of implying a protocol rule.

## Discrepancies

- **D1 (RFD-internal, docs govern, no TCK effect).** RFD:173 says `running`, `requires_action` and `idle` gain
  `background`. RFD:255 adds `UnknownStateUpdate`, as do PL:202 and the schema. ACP-STATE-206 already judges
  `unknown` too.
- **D2 (RFD-internal leftover, Client/SDK-side).** RFD:257 still says "If an item with a recognized type fails
  validation, the entire `background` field is treated as unreported." The RFD's own revision note of
  2026-11-19 (RFD:393) says the malformed-value statements were removed, and the docs (PL:218) and the schema
  `background` descriptions dropped "A malformed list is treated as not reported" in this range. Docs govern.
  Nothing in the TCK relies on the sentence. ACP-STATE-206 judges array vs omitted/`null`, and schema
  validation of items is ACP-PROMPT-002's concern.
- **D3 (scope difference, no keyword).** RFD:199 says foreground-waited work, "terminal, tool call, or child
  session", is not listed. PL:222 says only "A terminal or tool call". subagents.mdx:360 implies the child case
  by definition. Docs govern; see O1.
- **D4 (non-normative vs docs).** RFD:282 says adapters "should send final updates for listed work on
  `session/close`". The docs make that a **MAY** (SS:477, matching RFD:224). It is lowercase guidance in the
  adapter plan, so there is no conflict in the protocol rules.

Everything else, including the finalize-before-removal wording (RFD:194 = PL:220) and the cancel ordering
(RFD:213 ~ PL:1485), now agrees between the RFD and the docs.

## Open questions

None for this unit. STATE-208's tier and rationale (PL decision 1) is already routed to the user by the
prompt-lifecycle unit, and this RFD adds no new argument either way.
