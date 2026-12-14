# Impact: tracked RFD `docs/rfds/v2/prompt.mdx` for v2 (full audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`
@ base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target `6cfd016aa671d049c7ae35a0354f09b68168050c` (HEAD, not
pulled). Files read at the target: `docs/rfds/v2/prompt.mdx` (whole), `docs/docs.json` (stage),
`docs/protocol/v2/draft/prompt-lifecycle.mdx` (prompt acceptance, failures, stop reasons, session states,
cancellation), `session-setup.mdx:238-320`, `slash-commands.mdx:153-157`, `elicitation.mdx:280-298`,
`cancellation.mdx:38,68`, `schema/v2/schema.unstable.json#/$defs/{PromptResponse,MessageId,IdleStateUpdate,ErrorStopReason,CreateElicitationRequest}`
(both revisions for the last one). Upstream commits touching the RFD in range: `ab72f839`, `4dc21297`, `4f04571e`,
`333f5377`, `2d9c2c26`. TCK: `src/tck/v2/requirements.py` and `spec-tracker/maps/v2.toml` on branch
`spec-update-6cfd016`. The doc analysis is taken from `.agents/research/impact-v2-prompt-lifecycle.md` (referred to
below as "the PL audit") and not repeated. Reference SDKs were not consulted: every agent rule in this RFD is stated
explicitly in the v2 draft docs or schema.
**Confidence:** high. Every RFD rule was matched to a target docs/schema sentence by text, and the
row/ledger search was done with grep.

RFD lines are `docs/rfds/v2/prompt.mdx @ 6cfd016a`. Unprefixed doc lines are
`docs/protocol/v2/draft/prompt-lifecycle.mdx @ 6cfd016a`.

## Answer

- **Stage:** Preview at the target (`docs/docs.json:232`, group RFDs > Preview > v2). It was Draft at the base
  (`docs.json:212`). The move is commit `2d9c2c26`, recorded in the RFD's own revision history at RFD:464.
- **Rows or ledger entries citing this RFD:** **none**. `grep rfds/v2/prompt` finds no hit in
  `src/tck/v2/requirements.py` or `spec-tracker/maps/v2.toml`. The only hit in the repo is a test fixture string in
  `spec-tracker/tests/test_citations.py:41,49`, which is not a citation. **No stage label needs refreshing.**
- **Agent rules in the RFD:** 33, listed in the table below. **All 33 are stated in the v2 draft docs or schema**,
  usually word for word, because upstream commit `4dc21297` aligned the v2 RFDs with the spec pages. **No rule
  exists only in the RFD**, so the tier cap does not apply anywhere. The RFD adds no rows, no ledger entries and no
  retiers.
- **Category counts:**

  | Category | Count |
  | --- | --- |
  | Rows unchanged / citation-only / changed / removed | 0 / 0 / 0 / 0 (no row cites the RFD) |
  | Rules stated by the docs (docs govern, RFD secondary) | 33 |
  | Rules stated only by the RFD | 0 |
  | New rows proposed from this RFD | 0 |
  | New ledger entries proposed from this RFD | 0 |

- **What changed in range** (`git diff 3ea94133..6cfd016a -- docs/rfds/v2/prompt.mdx`):
  - Proposal wording was dropped: "This sketch explores" became "This RFD returns" (RFD:15), and the
    `requires_action` "could explore" sentence was removed.
  - The cancellation bullet was rewritten (RFD:273-285) to match docs 1471, 1477, 1485 and 1487 (commit `333f5377`).
  - "malformed" was removed from the stop-reason tolerance list (RFD:367).
  - The retry FAQ now points to the Idempotency Keys RFD (RFD:400).
  - A status section (RFD:378-382) and two **cancellation test cases addressed to conformance suites**
    (RFD:373-376) were added.
  - Every agent-facing change mirrors a docs change the PL audit already classified.
- **Decisions for the user:** none come from this RFD. There are two optional suggestions, both owned by the
  PL-audit decisions:
  - (S1) Use RFD:375 as the test design for the PL audit's proposed N1 row, and cite it as secondary context
    `(Preview RFD)`.
  - (S2) Close a small coverage gap: the SHOULD to use `stopReason: "error"` on failure (docs 1249) has neither a
    row nor a ledger entry. Fold it into the PL audit's N2 decision.

## Rule-by-rule classification (all doc-stated; docs govern, RFD is secondary context)

| # | RFD rule (keyword in RFD) | RFD line | Docs/schema statement (target) | Covering row / ledger |
|---|---|---|---|---|
| 1 | Respond successfully once inserted, without waiting for foreground work (MUST) | 45 | 350 MUST | ledger "responds to `session/prompt` once ... inserted" (`v2.toml:171-174`, Unobservable) |
| 2 | No successful response before insertion (MUST NOT); receipt, holding or assigning an ID is not insertion | 43, 45, 78 | 348, 350 MUST NOT | None directly. Insertion is internal. Its consequences are judged by ACP-PROMPT-203 (a success is followed by its user-message update) and ACP-CANCEL-214 (a held prompt gets `-32800`, not a success). See Open questions. |
| 3 | `messageId` in the response: required, a non-null string (MUST) | 45 | 366-368; `schema/v2/schema.unstable.json#/$defs/PromptResponse` (`required: ["messageId"]`, `MessageId` is `string`) | ACP-PROMPT-201 |
| 4 | Rejection before insertion uses a JSON-RPC error response | 45 | 432 MUST, plus MUST NOT emit user-message updates | ACP-PROMPT-207, ACP-PROMPT-211 |
| 5 | A locally handled command inserts a live-only user message | 47, 404-406 | 352; `slash-commands.mdx:153-155` | ledger slash-command invocation (`v2.toml:591-594`, Unsafe) |
| 6 | Distinct `messageId` for each accepted submission, even with identical content (MUST) | 72 | 403 MUST | ACP-PATCH-203. Its citation moves to 403; the PL audit does the remap. |
| 7 | An ID is not reused for a different submission (MUST NOT); one ID space per message type | 72 | 68, 70 MUST NOT; `#/$defs/MessageId` description | ledger entity-ID (`v2.toml:206-209`) and ACP-PATCH-203 |
| 8 | All updates and chunks for the message use the returned ID (MUST) | 74, 159 | 371 MUST | ACP-PROMPT-203 |
| 9 | Report each inserted user message via `user_message` / `user_message_chunk` (MUST) | 86 | 371 MUST; `#/$defs/PromptResponse/properties/messageId` ("Agents MUST echo the message during the live session") | ACP-PROMPT-203 |
| 10 | No rejection only because work is active; insert or hold; held prompts inserted in order; a held prompt's response stays pending (no keyword) | 88 | 419 MUST NOT, 421 | ACP-PROMPT-209, ACP-INFO-CONCURRENT-201; ledger held-order (`v2.toml:176-179`) |
| 11 | No obligation to persist or retain (NOT REQUIRED) | 160 | 405; `session-setup.mdx:240-243` | permission, not a rule |
| 12 | A retained and replayed message reuses the returned ID, including after a reconnect or restart (MUST) | 161 | 405 MUST; `session-setup.mdx:291-293` MUST | ACP-RESUME-204 |
| 13 | A chunked replay from the beginning first sends `user_message` with `content: []` (MUST) | 186 | `session-setup.mdx:306-311` MUST, generalised to every chunked entity | ACP-RESUME-205 |
| 14 | A replayed command is reported, not re-executed (no keyword) | 406 | `session-setup.mdx:293-294` (no keyword) | nothing: no keyword, and command invocation is ledgered as Unsafe |
| 15 | A new session defaults to `idle` | 259 | 1331 | client default, not an agent rule |
| 16 | Resume sends a current-state snapshot after replay and before the response, even without replay (no keyword) | 260-261 | 1337-1339 MUST | ACP-RESUME-206 |
| 17 | Starting foreground work reports an active state, possibly `requires_action` directly | 262-263 | 1355 MUST, 1363-1364 MAY | ACP-STATE-201 |
| 18 | Later user-action waits are reported (recommended) | 263 | 1356 SHOULD | ACP-PATCH-209 (ADVISORY) |
| 19 | Resumed progress reports `running`; ended work reports `idle` | 264-265 | 1357-1358, 1400-1401 MUST | ACP-STATE-205, ACP-STATE-202 |
| 20 | Background permissions and elicitations leave `idle` unchanged | 266-268 | 1359 ("Unchanged"), 1445 | no keyword. ACP-PATCH-209 excludes background requests; ledger `v2.toml:711-714` |
| 21 | Completed foreground intervals have an idle boundary; local commands from idle still report active then `idle` | 269-272 | 1410-1413 MUST, 1417-1419 MUST/SHOULD, 1444 | ACP-STATE-201/202 for prompts; ledger slash-command (`v2.toml:591-594`) |
| 22 | On cancel: send pending updates, then `idle(cancelled)`, before starting new foreground work; listed background items can update afterwards | 273-275 | 1485 MUST, 1487 MUST | ACP-CANCEL-001, ACP-CANCEL-002; PL audit proposes ledger L2 for the "before new foreground work" half |
| 23 | Stop waiting for the cancelled work's permission requests and cancel each with `$/cancel_request`; background-work permissions stay open | 276-278 | 1477 MUST | ACP-CANCEL-209, ACP-CANCEL-213; ledger `v2.toml:804-807` |
| 24 | Cancel the individual elicitations the affected work no longer needs, not all of the session's | 278-279 | `elicitation.mdx:286-290` MUST; `#/$defs/CreateElicitationRequest` (now MUST) | ledger `v2.toml:465-469` (Deferred). Its reason is stale; see Discrepancies. |
| 25 | Earlier prompts not yet inserted get `-32800` | 280 | 1423, 1471 MUST | ACP-CANCEL-214 |
| 26 | A new prompt after the cancel may be held, or inserted and acknowledged, during cleanup; its foreground work waits for `idle(cancelled)` | 280-282 | 1471, 1487 MUST / MUST NOT, 1451 | **no row yet**; the PL audit proposes **N1** (`ACP-CANCEL-2xx`) |
| 27 | Late answers after cancellation are ignored (should) | 283 | 1405, 1449, 1482-1483 SHOULD / SHOULD NOT | ledger `v2.toml:799-802` |
| 28 | Cancelling an idle session needs no completion update | 284-285 | 1455, 1489 | ACP-INFO-CANCEL-201 |
| 29 | Normal stop reasons recommended; `cancelled` required | 287-288 | 1216 SHOULD, 1374-1375 SHOULD / MUST | ACP-STATE-204 (ADVISORY), ACP-CANCEL-001 |
| 30 | A failure after insertion: report `idle` (MUST), with `stopReason: "error"` and details (SHOULD); the stop reason may be omitted if unknown | 294, 315 | 1249 MUST/SHOULD (broader: it also covers pre-insertion work), 1216 MAY | `idle`: ACP-STATE-202 (judges idle after any active state, whatever the cause). The `error` stop-reason SHOULD has no row and no ledger entry (S2). Auth-specific case: ledger `v2.toml:388-391`. |
| 31 | The `error` field: a JSON-RPC error object with `code` and `message`, optional and nullable; Agent SHOULD include it; present only on the `error` stop reason | 316-317 | 1249 SHOULD, 1270-1276; `#/$defs/ErrorStopReason` ("Agents SHOULD include it") | **no row yet**; the PL audit proposes **N2** (optional) |
| 32 | After insertion, no error response to `session/prompt`, even before the response is sent; `$/cancel_request` or internal cancellation gives `-32800` only before insertion (MUST NOT) | 321 | 350 MUST NOT, 424, 432; `cancellation.mdx:38,68` | ACP-PROMPT-207, ACP-JSONRPC-007, ACP-CANCEL-203 |
| 33 | The idle update follows all updates for the ended work; unfinished tool calls get a final status, `failed` if they did not complete (SHOULD); aborting errors are still reported as `cancelled` | 325, 335 | 1085 MUST, 1278 SHOULD, 1496 MUST | ACP-CANCEL-002 (cancel case); ACP-PATCH-211 (ADVISORY, any final status at the turn idle); ACP-CANCEL-203 |

Statements in the RFD that are **not agent rules** and so need no classification:

- Client obligations at RFD:74, 76, 163, 167 and 198.
- The mirror of the error snapshot into `subagent_update.state` (RFD:339). The docs state it as a SHOULD at 1295,
  and it belongs to the subagents area.
- The v1 `subagent_update.state` gaining the `error` stop reason (RFD:341). This is v1, and `rfds/v2/*` is tracked
  for v2 only (`docs/spec-updates.md:43`).
- The FAQ and the alternatives considered (RFD:384-460).
- The "Adapters and conformance suites should exercise the guide's traces" guidance (RFD:371-376). It is addressed
  to test suites, not to agents.

### Optional suggestions (no new requirement)

**S1: test design for the PL audit's N1 row.** RFD:375 gives the trace a conformance suite should run:

> "With foreground work blocked on permission, send a prompt the Agent holds, then `session/cancel`, then a
> distinct new prompt without waiting for idle. Only the earlier held prompt gets `-32800` from that cancellation.
> The cancelled work's final tool update precedes `idle(cancelled)`, and the new foreground work starts after it.
> Do not require the new prompt's insertion receipt to follow idle."

Proposed sequence:

1. Run the ACP-CANCEL-209 permission-blocked turn.
2. Send the ACP-PROMPT-209 / ACP-CANCEL-214 held prompt P1.
3. Send `session/cancel`.
4. Send P2.

Assertions:

- P1 gets `-32800` (ACP-CANCEL-214, already present).
- P2 gets a success with a `messageId`, either before or after `idle(cancelled)` (N1).
- Any error on P2 FAILs N1.

This puts both halves of the docs rule (1471 and 1487) into one run. If N1 is adopted, cite it as
`docs/protocol/v2/draft/prompt-lifecycle.mdx:1471,1487,1451` (primary), with secondary context
`docs/rfds/v2/prompt.mdx:375 (Preview RFD)`. The RFD citation is optional.

The second RFD case (RFD:376) is "`idle(cancelled)` arrives while a listed background tool is still listed, and
its final status precedes the snapshot removing it". ACP-INFO-BACKGROUND-202 records it and
ACP-STATE-208/209 judge the removal half. Docs 1450 now state the trace. Nothing new is needed.

**S2: the `error` stop-reason SHOULD (docs 1249).** "When foreground work ends because something failed, the Agent
**MUST** report `idle` and **SHOULD** include the `error` stop reason."

- The MUST half is judged by ACP-STATE-202.
- The SHOULD half has no row and no ledger entry. This was already true at the base; the gap is not new.
- A client cannot tell that work failed, so an `end_turn` after a hidden failure cannot be detected.
- Recommendation: if the user takes the PL audit's N2 as a row, also add a ledger entry. If N2 becomes a ledger
  entry, widen its statement to cover both SHOULDs:
  - citation: `prompt-lifecycle.mdx:1249`
  - statement: "When foreground work ends because something failed, the Agent uses `stopReason: \"error\"` (SHOULD)."
  - reason: "Not decidable from a client: the TCK cannot make an agent fail, and a failure the agent reports as
    another stop reason looks like that outcome."
- This is a docs rule, so the PL-audit owner decides.

## Test impact

None from this RFD. No row or ledger entry cites it, and it adds no rule. If S1 is adopted, it changes only the
design of the N1 test, which the PL audit already scopes in `src/tck/v2/conformance/test_cancel.py`.

## Discrepancies

- **Elicitation cancellation, schema vs. the existing ledger note (adjacent, not this RFD's).**
  - The `CreateElicitationRequest` description changed in range. At the base it said "Agents SHOULD cancel
    pending elicitations no longer needed by cancelled work". At the target it says "When an Agent stops waiting
    for an elicitation because its work was cancelled, it MUST cancel the request with `$/cancel_request`."
  - The schema now agrees with `elicitation.mdx:286-290` (MUST) and with RFD:278-279.
  - The ledger entry at `spec-tracker/maps/v2.toml:465-469` still says "Upstream discrepancy: the schema
    description ... still says agents SHOULD ...". That note is now stale and should be removed. Its citation
    lines (`elicitation.mdx:225-228,236`) also need remapping. Route this to the v2 elicitation researcher. No
    `impact-v2-elicitation.md` exists under `.agents/research/` yet.
- **Failure scope.** RFD:294 limits the MUST `idle` to "a failure after the user message was inserted". Docs 1249
  are broader: "This includes pre-insertion work and failures before any model output." The docs govern. This is
  not a conflict, and it has no row impact: ACP-STATE-202 already judges any active-then-idle turn, including a
  rejected prompt after work started.
- **Resume snapshot and the error.** RFD:339 says the resume current-state snapshot "carries the failure too". Docs
  1368-1369 say resume idle snapshots "may carry the last stop reason for context". There is no agent MUST either
  way, and no impact.
- **Link targets.** RFD:88, 255 and 373 link to `/protocol/v2/prompt-lifecycle#...`, the non-draft v2 page, which
  differs from the draft page (`diff | wc -l` = 464). The anchors exist there, and the cancellation sentence the RFD
  relies on is identical (`docs/protocol/v2/prompt-lifecycle.mdx:1281` vs draft 1487). The TCK cites only the draft
  tree, so there is no impact. This is editorial only.
- RFD and docs show no other conflicts. The cancellation bullet (RFD:273-285) was rewritten in this range
  specifically to match the docs (revision history at RFD:465-466).

## Open questions

- **Docs 350 "MUST NOT do so before insertion"** (owned by the PL audit). The ledger entry at `v2.toml:171-174`
  covers only the first half of the docs 350 sentence. The second half is partly judged through consequences
  (ACP-PROMPT-203, ACP-CANCEL-214) but is recorded nowhere. The owner could append "and not before insertion" to
  the ledger statement, with the reason "insertion is internal; the observable consequences are judged by
  ACP-PROMPT-203 and ACP-CANCEL-214". This is not new in range and is optional.
- **v1 subagent `error` stop reason** (RFD:341). This is for the v1 subagents researcher: does the v1 surface
  (draft subagents doc, or the now-Completed `rfds/subagents.mdx`) state the `error` stop reason on
  `subagent_update.state`? It is out of scope here because `rfds/v2/*` is tracked for v2 only.
- **Stale ledger note on elicitation** (see Discrepancies). This needs an owner: no v2 elicitation impact report
  exists yet.
