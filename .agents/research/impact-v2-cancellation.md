# Impact: v2 `docs/protocol/v2/draft/cancellation.mdx` (core), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; diff
against base `3ea94133`), docs + `schema/v2/schema.unstable.json` + `docs/rfds/v2/prompt.mdx` (Preview RFD);
acp-tck working tree (`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/`).
Reference SDKs not consulted: every rule here is stated explicitly in the docs.
**Confidence:** high. The doc diff is small (7 hunks) and every changed sentence maps onto a row or a ledger entry.
The one judgement call is how to cover the new ordering clause (see decisions).

All target line numbers below are `docs/protocol/v2/draft/cancellation.mdx` at 6cfd016a unless prefixed.
Base -> target line map: 12->12, 14->24, 18-20->28-30, 22->32, 24->34, 26-29->36-39, 31->41, 33->43, 35->45,
37-40->47-50, 42-47->52-57, 51-54->61-64, 56->66, 58->68, 61->71, 65->75.

## Answer

Rows and ledger entries tied to this doc: 9 registry rows cite it, 1 more (ACP-CANCEL-002) should start citing it,
and 4 ledger entries cite it.

| Category | Count | Items |
|---|---|---|
| unchanged | 1 | ledger `cancellation.mdx:12` (receivers match only the sender's requests) |
| citation-only change | 9 rows + 2 ledger | ACP-PROMPT-207, ACP-CANCEL-203, ACP-CANCEL-209, ACP-JSONRPC-006, ACP-CANCEL-211, ACP-JSONRPC-007, ACP-CANCEL-213, ACP-INFO-CANCEL-201, ACP-CANCEL-002 (add a citation); ledger `:33`, ledger "late answers" `:42,43` |
| changed text, tier or gate | 1 row + 1 ledger | ACP-CANCEL-001 (MUST gains "before starting new foreground work"; only *that work's* final updates must precede the idle; tier and gate unchanged); ledger internal cancellation (statement drops "LLM context limit") |
| removed | 0 | (`Cancellation **MAY** also be done ...` became "can"; no row or ledger entry rested on it) |
| new | 1 | proposed `ACP-CANCEL-215`: cancelled idle precedes new foreground work (CAPABILITY, `capabilities.session`) |
| new deliberate non-requirement | 0 | |

**Decisions for the user**

1. **Cover the new ordering MUST as its own row (`ACP-CANCEL-215`, recommended) or fold it into ACP-CANCEL-001.**
   It needs a different scenario: a second `session/prompt` sent right after `session/cancel`. The single-turn
   CANCEL-001 test cannot see it. The rule is stated in three places (this doc, prompt-lifecycle, schema) and its
   primary home is prompt-lifecycle, so it must be coordinated with the v2 prompt-lifecycle impact unit to avoid
   two ids for one rule.
2. **ACP-CANCEL-002's main support is gone.** Base `prompt-lifecycle.mdx:1478` ("MAY send updates after
   `session/cancel` but MUST ... before sending the idle") was deleted. It was replaced by "send the pending updates
   for that work, then an idle" (prompt-lifecycle.mdx:1485) and this doc's :54. The row text still holds, because it
   checks only agent message/thought entities, which are foreground-only. Its citation should move to
   `prompt-lifecycle.mdx:1485` + `cancellation.mdx:53-55`. The prompt-lifecycle unit owns that row; this is flagged
   here so the row is not marked "removed".

## Doc rule audit (whole doc at target)

| Target line | Rule (keyword) | Diff | TCK disposition |
|---|---|---|---|
| 2 | title "Request Cancellation" | changed | none |
| 12 | `requestId` names a request the *sender* issued; receivers match only that sender's requests | unchanged | ledger `:12` (unchanged) |
| 14-22 | JSON example `{"method":"$/cancel_request","params":{"requestId":5}}` | new, informative | matches `$defs/CancelRequestNotification` (only its description link text changed); no row |
| 24 | cancellation optional ("every Client or Agent", was "all clients or servers") | wording | basis of JSONRPC-007's "record, not fail" for other codes; unchanged |
| 28-29 | MAY cancel nested activities; MAY finish pending notifications | unchanged | pure MAYs; no row |
| 30 | MUST still send a response for the original request | moved | JSONRPC-007, CANCEL-209 |
| 32 | already finished / not cancelled -> normal response | moved | CANCEL-211, JSONRPC-007 |
| 34 | MUST ignore unknown or answered id, MUST NOT send a second response | moved | JSONRPC-006, CANCEL-211 |
| 36-39 | cancelled -> defined success result or `-32800` "(Request cancelled)" (was "Request Cancelled") | label only | JSONRPC-007 (schema title already "Request cancelled", `#/$defs/ErrorCode`) |
| 41 | Client SHOULD dismiss and answer `cancelled`/`cancel` | moved | client rule, out of ledger scope (docs/requirements.md:151-152); the mock client does this (CANCEL-209/213) |
| 43 | sender SHOULD send `$/cancel_request` when it stops waiting; calling side MAY wait for the response | moved | ledger `:33` -> `:43` |
| 45 | per-feature cancellation: "can" (was **MAY**) + new links to `tool_call/cancel`, `terminal/cancel` | keyword dropped, links added | no row; TOOLCANCEL/TERMCANCEL belong to the tool-calls unit |
| 47-50 | `session/cancel` vs `$/cancel_request` scopes; aggregate state rules | unchanged | descriptive, no keyword; no row |
| 52 | on `session/cancel`, Agent stops waiting for the cancelled work's permission requests and MUST cancel each with `$/cancel_request`; Agent decides membership; Clients MAY answer `cancelled` early | moved | CANCEL-209 (stop waiting), CANCEL-213 (MUST withdraw) |
| 52-53 | Agents SHOULD ignore late answers after cancellation completes | moved | ledger "late answers" |
| 53-54 | **MUST send that work's final updates, then report `idle` with `stopReason: "cancelled"` before starting new foreground work in the same session** | **changed** | CANCEL-001 (citation; ordering half -> proposed CANCEL-215), CANCEL-002 (citation) |
| 55 | listed background work can keep reporting updates afterward | **new** (permission) | consistent with CANCEL-002 (only checks agent message/thought); no row |
| 55-56 | no additional idle update if no foreground work active ("idle update", was "completion update") | wording | INFO-CANCEL-201 |
| 56-57 | link to elicitation `#session-cancellation` | unchanged | elicitation unit |
| 61-64 | internal cancellation examples; Agent list drops "the LLM context limit is reached" | **changed** | ledger internal cancellation (statement text) |
| 66-69 | on internal cancellation, SHOULD send the same response as for `$/cancel_request` (label "Request cancelled") | moved / label | ledger internal cancellation |
| 71 | `session/prompt` gets `-32800` only before insertion; afterwards success with `messageId` | moved | PROMPT-207, CANCEL-203, JSONRPC-007 |
| 75 | example: Agent sends `$/cancel_request` for the cancelled work's permission requests | moved | CANCEL-213 |
| 77-103 | mermaid trace | unchanged | informative |

## Unchanged

- **Ledger** `cancellation.mdx:12 @ 3ea94133`: "Receivers match a `$/cancel_request` only against requests they
  received from that sender." The line and its text are identical at the target. Only the pin moves to `@ 6cfd016a`
  (a mechanical re-pin, not a content change). Reason still valid, and it does not rest on a TCK choice.

## Citation-only changes

| Id / entry | Old cancellation.mdx cite | New cite | Note |
|---|---|---|---|
| ACP-PROMPT-207 | `:61` | `:71` | text identical |
| ACP-CANCEL-203 | `:61` | `:71` | text identical |
| ACP-CANCEL-209 | `:20,33,42-45` | `:30,43,52-55` | prompt-lifecycle lines owned by that unit (base 1426,1446,1452,1460-1464) |
| ACP-JSONRPC-006 | `:24` | `:34` | |
| ACP-CANCEL-211 | `:22,24` | `:32,34` | |
| ACP-JSONRPC-007 | `:20,22,24,26-29,61` | `:30,32,34,36-39,71` | label "Request cancelled" only |
| ACP-CANCEL-213 | `:42,65` | `:52,75` | |
| ACP-INFO-CANCEL-201 | `:45-46` | `:55-56` | optional: row text "(no completion update is required)" -> "(no additional idle update is required)" to match :55 |
| ACP-CANCEL-002 | (none) | add `cancellation.mdx:53-55` | see decision 2; base support `prompt-lifecycle.mdx:1478` deleted, target support `prompt-lifecycle.mdx:1485` + this doc. Row text unchanged: agent message/thought entities are not background entities (background = terminals, tool calls, subagent sessions, prompt-lifecycle.mdx:192-196), so ":55 listed background work can continue reporting" does not loosen what it checks |
| ledger `:33` "sender ... SHOULD send `$/cancel_request`" | `:33` | `:43` | statement and reason still valid |
| ledger "late answers" | `cancellation.mdx:42,43; prompt-lifecycle.mdx:1382,1383,1456-1458` | `cancellation.mdx:52,53; prompt-lifecycle.mdx:1405,1406,1481-1483` | statement still accurate ("late responses or external URL completions", prompt-lifecycle.mdx:1482-1483) |

## Changed text, tier or capability gate

### ACP-CANCEL-001 (CAPABILITY, `capabilities.session`): text adjusted, tier and gate unchanged

- Old (base :43-45): "After aborting active foreground work and sending its final updates, the Agent **MUST**
  report `idle` with `stopReason: "cancelled"`."
- New (:53-55): "When cancellation stops active foreground work, the Agent **MUST** send that work's final updates,
  then report `idle` with `stopReason: "cancelled"` before starting new foreground work in the same session.
  Listed background work can continue reporting updates afterward."
- Same at prompt-lifecycle.mdx:1485 ("send the pending updates for that work, then an idle `state_update` ... It
  does not wait for listed background work to finish or for answers to abandoned user-action requests") and
  :1487 ("**MUST** send that idle update before starting new foreground work in the same session, including
  Agent-initiated work ... **MUST NOT** reject the later prompt solely because cancellation is in progress"). Also
  schema.mdx:674-678 (the `session/cancel` method text, from the inline `ClientNotification` description).
- The core of the row (cancelled idle owed when foreground work was active) is unchanged. Its text needs no change
  if decision 1 picks a separate row. New citation: `cancellation.mdx:53-56` (was `:43-46`). The prompt-lifecycle
  part (base `1366,1460-1467,1474`) goes to that unit. Target equivalents: `1485,1489`, the Warning at `1496`.
  `schema.mdx:603-607` -> the schema unit; target `schema.mdx:674-679`.
- "If the foreground work had already ended when cancellation took effect, its stop reason stands"
  (prompt-lifecycle.mdx:1489) is new wording for what the row's race SKIP already assumes.

### Ledger internal cancellation: statement text and citation

- Old: citation `cancellation.mdx:56,58`; statement "On internal cancellation (the LLM context limit is reached, an
  internal timeout fires, resources run out), the executing party SHOULD send the same response it would send for
  `$/cancel_request`."
- New: citation `cancellation.mdx:64,66,68 @ 6cfd016a...`; statement "On internal cancellation (an internal
  timeout fires, resources run out), the executing party SHOULD send the same response it would send for
  `$/cancel_request`." Target :64: "On the Agent, an internal timeout fires or resources run out."
- Reason "Not elicitable: a client-driven TCK cannot make an agent hit an internal limit" stays valid and does not
  rest on a TCK choice. Optionally: "...hit an internal timeout or resource limit".

## Removed

None. The only keyword removal is :45 ("Cancellation **MAY** also be done" -> "can also be done"). It is
descriptive, and no row or ledger entry cites it.

## New

### Proposed `ACP-CANCEL-215`: the cancelled idle precedes new foreground work

- **Tier / gate:** CAPABILITY, `capabilities.session` (same gate as every other `session/cancel` row). The MUST is
  stated in the docs (cancellation.mdx:53-54, prompt-lifecycle.mdx:1487) and the schema (schema.mdx:674-678), so the
  RFD tier cap does not apply. `docs/rfds/v2/prompt.mdx:273-275,281-282` (Preview RFD) is secondary context.
- **Text (draft):** "When `session/cancel` stops active foreground work and the client sends a new `session/prompt`
  right after it, the agent reports the cancelled work's idle (`stopReason: \"cancelled\"`) before starting the new
  prompt's foreground work: no idle that ends the new prompt's work (e.g. `end_turn`) comes before the cancelled
  idle, and the cancelled idle is not skipped. The new prompt may be inserted and acknowledged (its `messageId`
  response and user-message update) before the cancelled idle, or held with its response pending. SKIPPED when the
  first turn ended before the cancel took effect."
- **Citation:** `docs/protocol/v2/draft/cancellation.mdx:53-55; docs/protocol/v2/draft/prompt-lifecycle.mdx:1451,1485,1487; docs/protocol/v2/draft/schema.mdx:674-678`.
  The lifecycle example row at prompt-lifecycle.mdx:1451 reads: "`session/cancel` -> receive B ->
  final updates for A -> `idle(cancelled)` -> `running` for B. B may already have its `messageId`."
- **How a test observes it:** run a turn with `on_cancel=True`. Right after sending `session/cancel`, send prompt B
  without waiting for the idle. Collect the session's `state_update`s until B's turn ends.
  - FAIL if the first turn-ending idle after the cancel carries a known stop reason other than `cancelled` while B's
    response or user-message update has already been seen. In that case A's work was merged into B's.
  - FAIL if B's turn ends (an idle with a non-`cancelled` stop reason after B was inserted) and no `cancelled` idle
    came before it.
  - Do **not** require B's response or user-message update to follow the idle (prompt-lifecycle.mdx:1487; RFD
    prompt.mdx:375 "Do not require the new prompt's insertion receipt to follow idle").
  - Do not judge agent messages or tool calls that come between B's insertion and the cancelled idle. They may be A's
    pending final updates, so they are ambiguous.
  - Reuse `_skip_if_cancel_not_exercised` (race window) and `_skip_if_no_cancelled_idle_owed`.
- **Optional second half (owned by the prompt-lifecycle unit):** B must not be rejected solely because cancellation
  is in progress (prompt-lifecycle.mdx:1487 MUST NOT), and it is not covered by the earlier cancel
  (prompt-lifecycle.mdx:1471 "A `session/prompt` received after `session/cancel` is not cancelled by it"). A `-32800`
  on B is the strongest signal of this. Internal cancellation can also produce `-32800`, so record that case rather
  than FAIL it unless the prompt-lifecycle unit decides otherwise. The registry has no row for "a prompt received
  after `session/cancel` is not cancelled by it", which was already at base `prompt-lifecycle.mdx:1446`.
- **Design hint:** `docs/rfds/v2/prompt.mdx:373-375` (Preview RFD) proposes exactly this trace: "send a prompt the
  Agent holds, then `session/cancel`, then a distinct new prompt without waiting for idle. Only the earlier held
  prompt gets `-32800` ... the new foreground work starts after it." This combines with the ACP-CANCEL-214 /
  ACP-PROMPT-209 scenario.

## New deliberate non-requirements

None. The new allowance at :55 ("Listed background work can continue reporting updates afterward") permits rather
than requires, so it is not a ledger entry. Its observable aspect (`idle(cancelled)` while a listed tool is still
running, prompt-lifecycle.mdx:1450) belongs to the prompt-lifecycle / background-work units.
ACP-INFO-BACKGROUND-202 already records it.

## Test impact

- `src/tck/v2/requirements.py`: re-map the cancellation.mdx citations of the 9 rows above. Add `cancellation.mdx:53-55`
  to ACP-CANCEL-002, and optionally reword ACP-INFO-CANCEL-201 ("idle update").
- `spec-tracker/maps/v2.toml`: re-pin 4 ledger entries. Update the internal-cancellation statement. Re-map the
  "late answers" entry's prompt-lifecycle lines.
- Docstring citations to re-map (they would not dangle, but they point at the base text):
  `src/tck/v2/conformance/_helpers.py:2338` (`cancellation.mdx:20` -> `:30`);
  `src/tck/v2/conformance/test_cancel.py:409` (`:33` -> `:43`), `:440` (`:42` -> `:52`), `:567` (`:20,24` -> `:30,34`),
  `:570` (`:22` -> `:32`).
- No existing assertion changes behaviour:
  - CANCEL-001/203/207 still require `cancelled` on the turn-ending idle.
  - CANCEL-002 checks only agent message/thought `messageId` reuse, so background updates after the idle do not
    trip it.
  - CANCEL-209/213/214 and JSONRPC-006/007 and CANCEL-211 rest on unchanged rules.
- If ACP-CANCEL-215 is added:
  - a new test in `test_cancel.py`, and probably a `run_prompt` option or helper to send a second prompt after the
    cancel;
  - the conforming v2 fixture (`tests/fixtures/agents/v2/conforming.py` / `_base.py`) must emit the cancelled idle
    before B's `running`;
  - a new non-conforming fixture (for example one that skips the cancelled idle and ends B with `end_turn`);
  - `tests/v2/cli/_expectations.py` entries and a README "What is covered" line for v2.

## Discrepancies

- **Wording difference only, not a conflict.** cancellation.mdx:54 says "final updates"; prompt-lifecycle.mdx:1485
  and schema.mdx:675 say "pending updates". The meaning is the same: the cancelled foreground work's remaining
  updates.
- **Detail asymmetry.** cancellation.mdx:53-55 does not repeat prompt-lifecycle.mdx:1487's "MUST NOT reject the later
  prompt solely because cancellation is in progress" or "including Agent-initiated work". The docs take precedence
  anyway, and prompt-lifecycle is the fuller statement, so cite it as primary for CANCEL-215.
- **The `$defs/CancelSessionNotification` description is shorter than the method text.** It states only the scope.
  The ordering MUST appears only in the inline `ClientNotification` description and in schema.mdx:674-678. So a
  schema pointer citation for CANCEL-215 should point at the `ClientNotification` branch (as ACP-CANCEL-205 does),
  not at `$defs/CancelSessionNotification`.

## Open questions

- Ownership of ACP-CANCEL-215 and of the "later prompt is not rejected / not cancelled" half: the v2 prompt-lifecycle
  impact unit should agree on one id. That unit also owns the re-citation of ACP-CANCEL-001/002/203/209 lines in
  prompt-lifecycle.mdx and of `schema.mdx:603-607` / `615-617` / `595-597`.
- No row covers "A `session/prompt` received after `session/cancel` is not cancelled by it" (base
  prompt-lifecycle.mdx:1446, target :1471). This gap existed before this update; route it to the prompt-lifecycle
  unit.
