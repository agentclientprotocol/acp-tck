# Impact: v2 `docs/protocol/v2/draft/prompt-lifecycle.mdx` (full audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol @ base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target
`6cfd016aa671d049c7ae35a0354f09b68168050c` (checkout HEAD, not pulled); `schema/v2/schema.unstable.json`
at both; `docs/protocol/v2/draft/session-setup.mdx`, `session-fork.mdx`, `cancellation.mdx`, `tool-calls.mdx`
and `docs/rfds/v2/background-work.mdx` at target, read only where this doc depends on them; upstream
commit messages in range (`git log 3ea94133..6cfd016a -- <doc>`). TCK: `src/tck/v2/requirements.py` (68 rows cite
this doc) and `spec-tracker/maps/v2.toml` (21 ledger entries cite it) on branch `spec-update-6cfd016`.
Reference SDKs were not needed: every rule below is stated explicitly in the docs.
**Confidence:** high for classification and citations (line maps computed mechanically and checked against
the text); medium for the STATE-208 rationale decision and for the N1 race design.

All target line numbers below are `docs/protocol/v2/draft/prompt-lifecycle.mdx @ 6cfd016a` unless another
file is named. The headings are identical at base and target, so the `core_doc` section list in
`spec-tracker/maps/v2.toml` needs no change.

## Answer

| Category | (A) core sections | (B) standalone features | Total |
| --- | --- | --- | --- |
| Rows unchanged (incl. line moves only) | 0 | 0 | 0 |
| Rows with citation-only change | 51 | 14 | 65 |
| Rows with changed text (tier/gate unchanged) | 2 (STATE-208, STATE-210) | 1 (CURSOR-003) | 3 |
| Rows removed | 0 | 0 | 0 |
| New rows proposed | 1 required (N1) + 2 optional (N2, N3) | 0 (1 optional ENUM-201 extension) | 1-3 |
| Ledger entries citation-only | 12 | 6 | 18 |
| Ledger entries with changed statement/reason | 2 | 1 | 3 |
| New ledger entries proposed | 3 (L1, L2, L7) | 4 (L3-L6) | 7 |

All 68 rows move lines (the doc grew by 20 lines, with insertions from line 72 on), so none is
"unchanged". No row changes tier or gate. Nothing was removed from the spec that a row relies on.

**Decisions for the user:**

1. **ACP-STATE-208** (CAPABILITY): the finalize-before-removal MUST is now conditional ("When a terminal
   exits or a tool call ends ...", 220). Recommendation: keep the row and its tier, and reword its rationale
   (details in A.2). The alternative is to retier it to ADVISORY.
2. **New row N1** (`ACP-CANCEL-2xx`, CAPABILITY `capabilities.session`): a `session/prompt` received after
   `session/cancel`, while cancellation is in progress, MUST NOT be rejected for that reason (1471, 1487).
3. **Optional rows N2 and N3** for SHOULDs that had no row or ledger entry before this update and whose text
   is unchanged: the `error` field on `stopReason: "error"` (1249), and reporting `in_progress` after a
   permission is granted (1128). Either add them as ADVISORY rows that SKIP, or add ledger entries.
4. **ACP-STATE-210**: remove its "visible housekeeping tool call ... fails" caveat. The spec now says a
   visible housekeeping tool call is listed "like any other work" (200). Low risk.

## (A) Core prompt-turn sections

Sections covered: (intro), Session updates intro, Entity IDs, Foreground and background work, Prompt lifecycle
1-6, Stop reasons, Failures, Session states, Cancellation.

### A.1 What changed in the spec (agent-side substance only)

| Target lines | Change | Effect on the TCK |
| --- | --- | --- |
| 200 | The housekeeping sentence gains "and lists it like any other work". | STATE-210 caveat; ledger statement (housekeeping) |
| 218 | "or it is malformed" removed (it was a Client rule). | none |
| 219 | "a repeated `idle` without a new stop reason is not a new completion" becomes "a repeated `idle` is not a new completion" (Client interpretation). | none |
| 220 | "It **MUST** send a terminal's `exitStatus` or a tool call's final status before the snapshot that removes it" becomes "When a terminal exits or a tool call ends, the Agent **MUST** send its `exitStatus` or final status before the snapshot that removes it." Upstream commit eb8c7d54 says the unconditional wording contradicted "work that foreground work is waiting on is not listed", and adopts the background-work RFD wording (`docs/rfds/v2/background-work.mdx:194`, Preview RFD). | STATE-208 (decision 1) |
| 221 | New sentence: "If the previous foreground work is being cancelled, the follow-up waits for `idle` with `stopReason: \"cancelled\"`." | L2 |
| 401 | New: "The Agent owns the inserted message. Its reported `content` usually repeats the submitted `prompt` ... but it can differ". | None. ACP-PROMPT-203 compares only `messageId` (`src/tck/v2/conformance/test_prompt.py:86-101`). |
| 409, 438, 474, 482-492 | The retry prose is rewritten. The agent MUSTs are unchanged: support the key (458), reject a bad key (460), no second insertion (476), retention (484-486). The base sentence "The Agent recognizes it on any connection where the session is active" (base 471) is gone. The across-connection rule still stands at 484 ("This holds across connections and Agent restarts"). The SHOULD at 488 has a new example: "deriving the message's ID from the key with a one-way function such as UUIDv5". | PROMPT-218 citation; ledger statement (store key) |
| 419, 423 | "steering the current turn or starting the next one" becomes "current work / new work". "drop every prompt the Agent has not inserted" becomes "drop prompts the Agent has already received but not inserted", which now matches 1471. | citation-only (PROMPT-209/215, CANCEL-214, INFO-CONCURRENT-201) |
| 500, 1216, 1363 etc. | RFC 2119 sweep: may becomes **MAY** (start in `requires_action`, omit the stop reason). The Client "must not"s become **MUST NOT**. | No retier: the affected rows already treat these as MAY or as Client rules. |
| 1243 | New: "The exception is a child session, which also reports `cancelled` when its parent cancels its work." | Open question for the subagents researcher (SUBAGENT-202) |
| 1278 | "terminal status" becomes "final status". New sentence: resubmitting can repeat side effects. | citation-only (PATCH-211) |
| 1315-1316 | **New MUST**: "When the Agent can no longer observe a session's foreground work, it **MUST** report `unknown`. Silence alone is not lost observability." The base stated this with no keyword (commit bc372a4f). | L1 |
| 1335 | New: "An Agent whose new session is not `idle` sends that state after the response." It links to `session-setup.mdx:105`, where it is a **MUST**. | Owned by the session-setup researcher. Cite this line as secondary only. |
| 1384-1396, 1450-1451 | New examples: a `requires_action` JSON; "A listed tool call finishes after foreground cancellation"; "A new prompt B arrives while foreground work A is stopping". 1449 now writes the late-answer rule as **SHOULD NOT**. | Supporting citations for STATE-209 and N1; ledger (late answers) |
| 1471 | Adds a Client sentence: listed items are stopped with `tool_call/cancel` / `terminal/cancel`. | none here (tool-calls researcher) |
| 1485 | Rewritten: "When cancellation stops active foreground work, the Agent **MUST** send the pending updates for that work, then an idle `state_update` with `stopReason: \"cancelled\"`. It does not wait for listed background work to finish or for answers to abandoned user-action requests. Updates for surviving background work can arrive before or after this idle update." This replaces base 1460-1464 and base 1478 (the "MAY send updates after cancel ... MUST ensure before idle" sentence, now removed). | citation-only (CANCEL-001/002/209, CLOSE-002) |
| 1487 | **New MUSTs**: "The Agent **MUST** send that idle update before starting new foreground work in the same session, including Agent-initiated work. This orders execution, not prompt insertion. The Agent can insert and acknowledge a later prompt while cancellation is in progress. If insertion would start its work immediately, the Agent holds the prompt with its response pending instead. It **MUST NOT** reject the later prompt solely because cancellation is in progress." (commit 333f5377). `cancellation.mdx` restates the first MUST at target. | N1, L2 |
| 1489 | New: "If the foreground work had already ended when cancellation took effect, its stop reason stands." | None. This matches the race SKIP in `test_cancel.py:18-29`; it can be added as a citation to CANCEL-203. |
| 1500 | The Client SHOULD is reworded. | none |

### A.2 Rows with changed text (tier and gate unchanged)

**ACP-STATE-208** (CAPABILITY `capabilities.session`)
- Old citation `216,218` becomes new `217,220,222` (add 230 if the rationale cites the Client abandonment rule).
- Spec: "When a terminal exits or a tool call ends, the Agent **MUST** send its `exitStatus` or final status before
  the snapshot that removes it." (220). The base wording was unconditional.
- The row already judges only removals in an `idle` snapshot. The contradiction that the upstream fix
  addresses (foreground work starting to wait on a listed item) can only show up in an active snapshot,
  so the detection logic still matches the intent. Under the literal new wording, though, an idle removal
  of an item that never ended is no longer a MUST violation by itself. It contradicts only the snapshot
  semantics: "It is a snapshot" (217), and a Client "**MAY** treat ... not in the latest reported list as
  abandoned" once idle (230). The RFD gives the purpose: "so a Client never treats finished work as
  abandoned" (`docs/rfds/v2/background-work.mdx:194`, Preview RFD).
- **Recommendation:** keep CAPABILITY and add a rationale sentence: "At `idle` no foreground work waits on an
  item, so the docs give no reason to drop a live item; a dropped item is finished work and needs its final
  status first (220)." The alternative is ADVISORY, if the user reads the conditional strictly. This is decision 1.

**ACP-STATE-210** (ADVISORY)
- Citation `162,194,196,215,218` becomes `166,198,200,219,222`.
- Remove "A visible housekeeping tool call, which the Agent SHOULD NOT list, cannot be told apart and fails."
  The spec now reads "If housekeeping needs to be visible, the Agent represents it as a tool call and lists it
  like any other work." (200). A visible housekeeping tool call is now expected to be listed, so it is no
  longer a false FAIL. Also update the failure message at `src/tck/v2/conformance/test_background.py:298`.

### A.3 Citation-only rows (A)

Text, tier and gate are unchanged. The new `prompt-lifecycle.mdx` lines are listed (other files in the
citation are unchanged by this doc). Rows marked `*` touch a changed region, so `spec-impact --fix`
will list them under "Needs review".

| Id | Old lines -> new lines |
| --- | --- |
| ACP-SUBAGENT-201 | 1288-1291 -> 1295-1298 |
| ACP-SUBAGENT-202* | 218,220,1446,1448 -> 222,224,1471,1473; the inline text "`prompt-lifecycle.mdx:1448`" -> `:1473`. See Open questions (1243). |
| ACP-SUBAGENT-204 | 1452 -> 1477 |
| ACP-SUBAGENT-206* | 1209 -> 1216 |
| ACP-SUBAGENT-207* | 1059,1209 -> 1068,1216; inline "`prompt-lifecycle.mdx:1209`" -> `:1216` |
| ACP-PROMPT-201 | 339-341,357-360 -> 348-350,366-369 |
| ACP-PROMPT-203 | 362,1076 -> 371,1085 |
| ACP-PROMPT-207 | 341,362,413 -> 350,371,432 |
| ACP-PROMPT-209* | 400,402 -> 419,421 |
| ACP-PROMPT-211 | 323,413 -> 332,432 |
| ACP-PROMPT-212* | 439,451-452,455,457,465-466 -> 458,470-471,474,476,484-485 |
| ACP-PROMPT-213 | 333,441 -> 342,460 |
| ACP-PROMPT-214 | 444,457 -> 463,476 |
| ACP-PROMPT-215* | 400-404,453,1446 -> 419-423,472,1471 |
| ACP-PROMPT-216 | 459 -> 478 |
| ACP-PROMPT-217 | 461 -> 480 |
| ACP-PROMPT-218* | 465,467,471 -> 484,486,490 (base 471's "recognizes it on any connection" sentence is gone; 484 carries the rule; 490 is the reconnect step) |
| ACP-PROMPT-219 | 451,456 -> 470,475 |
| ACP-PROMPTCAP-201 | 323,413 -> 332,432 |
| ACP-INFO-CONCURRENT-201* | 400-404,1391-1392 -> 419-423,1414-1415 (optionally reword "steers the current turn or starts the next" to "steers the current work or starts new work", 419) |
| ACP-INFO-BACKGROUND-201 | 218 -> 222 |
| ACP-INFO-BACKGROUND-202* | 1446 -> 1471 (optionally add 1485: "does not wait for listed background work") |
| ACP-STATE-201* | 162,477-480,1346,1353-1355,1394-1399 -> 166,498-501,1355,1362-1364,1417-1422 |
| ACP-STATE-202* | 164,415,1059,1349,1387,1394-1397 -> 168,434,1068,1358,1410,1417-1420 |
| ACP-STATE-203* | 1059,1078,1209,1238 -> 1068,1087,1216,1245 |
| ACP-STATE-204* | 164,1059,1209,1365 -> 168,1068,1216,1374 |
| ACP-STATE-205 | 163,1118,1348,1377-1378 -> 167,1126,1357,1400-1401 |
| ACP-STATE-206* | 198,213-214 -> 202,217-218 |
| ACP-STATE-207* | 216,219 -> 220,223 |
| ACP-STATE-209* | 215-216 -> 219-220 (optionally add 1450, the new "listed tool call finishes after foreground cancellation" example) |
| ACP-CANCEL-001* | 1366,1460-1467,1474 -> 1375,1485,1489,1496 |
| ACP-CANCEL-002* | 1076,1357-1360,1478 -> 1085,1366-1369,1485 (base 1478 removed; its MUST now lives in 1485) |
| ACP-CANCEL-203* | 341,413,1277,1446,1469-1476 -> 350,432,1284,1471,1491-1498 (optionally add 1489 for the race SKIP) |
| ACP-CANCEL-204 | 1454 -> 1479 |
| ACP-CANCEL-206 | 1436-1444 -> 1461-1469 |
| ACP-CANCEL-207 | 1238 -> 1245 |
| ACP-CANCEL-209* | 256-257,1426,1446,1452,1460-1464 -> 260-261,1449,1471,1477,1485 |
| ACP-JSONRPC-007* | 341,404-405,413 -> 350,423-424,432 |
| ACP-CANCEL-213 | 1452 -> 1477 |
| ACP-CANCEL-214* | 404,1446 -> 423,1471 |
| ACP-INFO-CANCEL-201* | 1430,1466-1467 -> 1455,1489 |
| ACP-RESUME-204 | 386 -> 405 |
| ACP-RESUME-206 | 1328-1334 -> 1337-1343 |
| ACP-RESUME-212 | 1357-1360 -> 1366-1369 |
| ACP-RESUME-217* | 214 -> 218 |
| ACP-CLOSE-002* | 392,1460-1463,1474 -> 411,1485,1496 |
| ACP-CLOSE-204* | 392 -> 411 ("Request Cancelled" -> "Request cancelled" only) |
| ACP-PATCH-201 | 567 -> 588 |
| ACP-PATCH-203* | 384 -> 403 |
| ACP-PATCH-209 | 163,184,1118,1347 -> 167,188,1126,1356 |
| ACP-PATCH-210 | 194 -> 198 |
| ACP-PATCH-211* | 226,1271,1450 -> 230,1278,1475 |

ACP-RESUME-202 and ACP-ENUM-201 cite both halves and are listed in B.3.

The subagents RFD moved Preview -> Completed. The re-vendor slice relabels "(Preview RFD)" as
"(Completed RFD)" on ACP-SUBAGENT-201/202/204 (and on the B rows SUBAGENT-009/011/012/013).

### A.4 New rows proposed (A)

**N1 (required): `ACP-CANCEL-2xx`, CAPABILITY, `capabilities.session`.**
- Text: "A `session/prompt` received after `session/cancel`, while the cancelled foreground work is still
  stopping, is not cancelled by it and not rejected because cancellation is in progress: it is answered with
  a success carrying a `messageId`, possibly held until after the `idle` with `stopReason: \"cancelled\"`, never
  `-32800` or another error. Its user-message update follows."
- Citation: `prompt-lifecycle.mdx:1471,1487,1451`. Secondary: `cancellation.mdx` (restated at target;
  the cancellation researcher has the line).
- Deciding sentences: "A `session/prompt` received after `session/cancel` is not cancelled by it." (1471, already
  present at base 1446 and never covered by a row); "It **MUST NOT** reject the later prompt solely because
  cancellation is in progress." (1487).
- Observation: reuse `run_prompt(..., on_cancel=True)`. On the first `running`/`requires_action` send
  `session/cancel`, then prompt B. The agent reads in wire order, so B is "received after". FAIL on any error
  response to B, and on B left unanswered past `--timeout` after the cancelled idle. SKIP when the cancel
  did not land: the turn ended first, per `skip_if_turn_end_race_not_exercised`. B is then an ordinary
  prompt that other rows already judge. Record whether B was answered before or after the cancelled idle,
  since either is allowed ("B may already have its `messageId`", 1451).
- Design risk (hypothesis, not checked in the SDKs): an SDK that dispatches the notification and the
  request concurrently could misorder them internally and answer B `-32800`. That is still a spec
  violation, but the test author should confirm the wire order and say in the failure message that B was
  written after the cancel.
- Fixtures: the conforming v2 fixture must accept B. Add a defect fixture that answers a post-cancel
  prompt with `-32800`, and add the id to the CLI id sets under `tests/v2/cli/`.

**N2 (optional, decision 3): `ACP-STATE-2xx`, ADVISORY.**
- Text: "An idle `state_update` whose `stopReason` is `error` carries a non-null `error` object (SHOULD)."
- Citation: 1249 ("This stop reason carries the failure in an `error` field beside `stopReason`, which the
  Agent **SHOULD** include"), 1270-1274; `schema/v2/schema.unstable.json#/$defs/IdleStateUpdate`.
- Observation: scan every idle in the run. SKIP when no `error` stop reason is seen; the TCK cannot
  provoke a failure.
- This SHOULD had no row or ledger entry before this update, and its text is unchanged.

**N3 (optional, decision 3): ADVISORY, area `PATCH` or `PERMISSION`.**
- Text: "After the TCK grants a `session/request_permission` for a tool call, the Agent reports that tool call
  `in_progress` (SHOULD)."
- Citation: 1128 ("Once permission is granted (if required), the Agent **SHOULD** invoke the tool and report a
  status update marking the tool as `in_progress`").
- Observation: within the permission turns, after an `allow_*` answer, expect a `tool_call_update` with
  `status: "in_progress"` for the subject's `toolCallId` before its final status. SKIP when no permission was
  granted. A fast tool that goes straight to `completed` would be flagged, which is acceptable for ADVISORY.
- This rule also had no row or ledger entry before this update. If the user prefers, ledger it instead
  ("ADVISORY with a high false-flag rate"). The new diagram branch (permission denied leads to
  `tool_call_update status: cancelled`, 272-274) is only a diagram here. The rule itself is in
  `tool-calls.mdx:344,429` (tool-calls researcher).

### A.5 Ledger (A)

Citation-only (statement and reason unchanged; new lines):

- "responds to `session/prompt` once inserted": 341,388 -> 350,407.
- "Held prompts are inserted in the order received": 400 -> 419.
- "keeps terminal output current (SHOULD)": 190 -> 194.
- "follow-up `running` with the removal (SHOULD)": 217 -> 221.
- "foreground-waited item not listed / no tool call beside its terminal (MUST NOT)": 218 -> 222.
- "detached background child listing" (Deferred): 220 -> 224.
- "entity ID not reused (MUST NOT)": 70 -> 70. Relabel `docs/rfds/subagents.mdx` as (Completed RFD).
  Optionally add 820-822 (compaction ID) and 971 (cursor ID).
- "retry starts no second round of work": 455 -> 474 (wording "A recognized insertion", same rule).
- "`$/cancel_request` for a keyed pending request" (Deferred): 405,458 -> 424,477.
- "non-retained message: key recognized while active" (Unsafe): 466 -> 485.
- "late responses ignored after cancellation (SHOULD)": 1382,1383,1456-1458 -> 1405,1406,1481-1483. Add 1449,
  which now writes it as **SHOULD NOT**. The cancellation.mdx lines belong to that doc's researcher.
- "`session/cancel` does not cover listed work; MAY stop unlisted": 1446 -> 1471.

Changed statement:

- "keeps a tool call non-final and lists it (SHOULD), does not list housekeeping (SHOULD NOT)": 194,196 ->
  198,200. Append to the statement: "...and does not list housekeeping it starts on its own (SHOULD NOT) unless
  it makes it visible, as a tool call that it then lists like any other work." The reason is unchanged.
- "store the key in the same step as the message (SHOULD)": 469 -> 488. Update the example in the statement to
  "for example by deriving the message's ID from the key with a one-way function such as UUIDv5". The reason
  is unchanged.

Ledger reasons were checked against the TCK-choice rule. The two "Deferred" entries
(`$/cancel_request` keyed, detached child) name real blockers, and none rests on a TCK choice.

**New ledger entries (A):**

- **L1** (new rule). Citation: `prompt-lifecycle.mdx:1315-1316`;
  `schema/v2/schema.unstable.json#/$defs/UnknownStateUpdate`.
  - Statement: "When the Agent can no longer observe a session's foreground work, it reports `unknown` (MUST);
    silence alone is not lost observability."
  - Reason: "Unobservable: whether the agent has lost sight of the work is internal, and a session that is only
    quiet looks the same, so neither a missing nor a spurious `unknown` can be judged."
  - This mirrors the existing child-session entry at `v2.toml:843`.
- **L2** (new rule). Citation: `prompt-lifecycle.mdx:221,1487`.
  - Statement: "The Agent sends the `idle` with `stopReason: \"cancelled\"` before starting new foreground work in
    the same session, including Agent-initiated work and follow-up work of finished background items."
  - Reason: "Partly unobservable: a `running` for new work cannot be told from a repeated snapshot of the work
    being cancelled, and output updates carry no link to the work that produced them. The observable
    consequence, that the first idle after a cancel that landed on active work is `cancelled`, is judged by
    ACP-CANCEL-001/203. ACP-CANCEL-2xx (N1) judges that the later prompt is not rejected."
- **L7** (rule in the base, never recorded; text unchanged). Citation: `prompt-lifecycle.mdx:160,162`.
  - Statement: "The Agent treats work it starts on its own (an ongoing goal, continuing earlier work, acting on
    a finished background task) as foreground work, with the same lifecycle reports (MUST)."
  - Reason: "Not decidable from a client: no client action triggers agent-initiated work, and updates outside a
    reported active state may be background progress, which leaves the state unchanged (162), so a missing
    `running` cannot be told apart from background activity."

## (B) Standalone features

Features covered: session-directed messages, notices, prompt suggestions, compaction, cursors, usage,
end-turn token usage.

### B.1 What changed

- **Session-directed messages (80-156):** "may report" becomes **MAY** (82). The Client "must not"s
  become **MUST NOT** (141-143). No agent-side change.
- **Notices (665-722):** keyword sweep only. "Clients **MAY** preserve" (668); "the Agent **MAY** emit a new
  notice" (722). The agent MUST / MUST NOT at 707-710 and the SHOULD NOT replay at 720 are unchanged. The
  schema `Notice` is unchanged.
- **Prompt suggestions (724-789):** line moves. The Client example "a block it cannot parse" was removed
  (771). "**MAY** send a new update after `session/resume`" (789).
- **Compaction (791-931):** **schema change.** `CompactionUpdate.status` is no longer required; it is
  `anyOf [CompactionStatus, null]` with `x-deserialize-default-on-error`. The doc says: "`status` is a patch
  field: omitted leaves it unchanged, `null` resets it to `in_progress`, and a value replaces it." (824-825,
  commit 8fe14c5f). `required` is now `["compactionId"]`. "terminal status" becomes "final status" (841).
  `CompactionSummaryChunk` is unchanged.
- **Cursors (933-1033):** the Client sentence "A malformed `capabilities` value is treated as omitted" was
  removed. A new `rewind` capability row (988) links to `/rfds/session-rewind` (Draft RFD). That is the
  rewind researcher's; reference only. The fork-at-cursor text (base 999-1020) moved to
  `session-fork.mdx` "Forking at a cursor" (119-125). This doc keeps one pointer sentence (1025). The cursor
  `-32602` MUST (1023) is unchanged; it now also covers `session/rewind`.
- **Usage updates (1035-1064):** **schema change.** `UsageUpdate` has no `required` any more. `used` and
  `size` are `["integer","null"]`, documented as patch fields: "`used`, `size`, and `cost` are patch fields ...
  Omitting a field leaves its last reported value unchanged, `null` clears it" (1060, commit 702915c2).
  Top-level `_meta` is now a metadata patch (1062, commit 917a534b). This adds no agent MUST. `Cost` is
  unchanged.
- **End-turn token usage (1089-1120):** the Client clause "discard malformed usage" was removed (1116-1118).
  The schema `Usage` is unchanged. The `IdleStateUpdate.usage` description adds a Client rule ("A repeated
  or resume snapshot that carries it MUST NOT be counted as additional usage"). The new Draft RFD
  `rfds/token-usage` is not tracked. The removed `end-turn-token-usage` RFD was not cited by any row.

### B.2 Rows with changed text (B)

**ACP-CURSOR-003** (CAPABILITY `capabilities.session.fork`)
- Citation `997,999,1017-1020` becomes `prompt-lifecycle.mdx:1021,1023,1025` plus
  `docs/protocol/v2/draft/session-fork.mdx:119,129,135`.
- The base lines 1017-1020 ("`cursorId` is optional. Omitted and `null` ... fork the whole session") are gone
  from this doc. `session-fork.mdx:129` now says "Without a `cursorId`, the Agent chooses the position to fork
  at."
- The row's parenthetical "(a whole-session fork)" is stale. Reword to "as if `cursorId` had been omitted
  (a fork at a position the agent chooses)". The detection logic (any success FAILs) is unchanged. The
  session-fork researcher owns the new `session.fork` SHOULDs (`session-fork.mdx:121-122`).

### B.3 Citation-only rows (B)

| Id | Old -> new |
| --- | --- |
| ACP-SUBAGENT-009* | 133-137 -> 137-141 (also relabel subagents RFD Completed; see Open questions) |
| ACP-SUBAGENT-011 | 142-147 -> 146-151 |
| ACP-SUBAGENT-012 | 142-152 -> 146-156 |
| ACP-SUBAGENT-013 | 82-86 -> 86-90 |
| ACP-CLIENTCAP-008 | 42,707 -> 42,728 |
| ACP-SUGGEST-001 | 743,745-748 -> 764,766-769 |
| ACP-SUGGEST-002 | 745 -> 766 |
| ACP-SUGGEST-003 | 339,755 -> 348,776 |
| ACP-SUGGEST-004* | 768 -> 789 |
| ACP-CURSOR-001 | 947,949,952-954,1026-1027 -> 971,973,976-978,1031-1032 |
| ACP-CURSOR-002* | 966-975,982-983,993 -> 990-999,1006-1007,1017 |
| ACP-RESUME-202* | 644-654,696-699,1317,1357-1360 -> 665-675,717-720,1325,1366-1369 |
| ACP-ENUM-201 | 219,984 -> 223,1008 |

Plus ACP-SUBAGENT-012's sender clause, ledger-linked at 153-156 (see B.4).

**Optional extension:** ACP-ENUM-201 could add `compaction_update.status` (843-846) and `notice.severity`
(695-698) as open-enum sites. Its text already says the site list is curated and non-exhaustive, so this is
not required. Neither site changed in this update.

### B.4 Ledger (B)

Citation-only:

- "predict suggestions from the current conversation": 754 -> 775.
- "replace or withdraw suggestions for another reason (SHOULD)": 756 -> 777.
- "accept a cursor while history is retained; clear capabilities (SHOULD)": 1024-1028 -> 1029-1033.
- "reports each side of a session-directed message only when observed": 137-139 -> 141-143. Relabel the RFD
  as Completed.
- "no evidence of sender: omit `senderSessionId` (MUST NOT assume the parent)": 149-152 -> 153-156.
- "cost includes descendants' costs": 1055 -> 1064.
- Also, in the reason (not the citation) of the entry at `spec-tracker/maps/v2.toml:495`:
  "(prompt-lifecycle.mdx:1026)" -> `:1031`.

Changed reason:

- "fork with an issued cursor acts at the cursor's position" (Deferred). New citation:
  `prompt-lifecycle.mdx:1023; docs/protocol/v2/draft/session-fork.mdx:119`.
  - The reason "the docs do not say whether a fork keeps the source's entity IDs" is stale.
    `session-fork.mdx:105` now says "The new session's message IDs can differ from the source session's. The
    replay gives the Client the history with the new session's IDs and cursors."
  - Reword: "Deferred: the fork's replay uses the new session's IDs, which can differ from the source's
    (session-fork.mdx:105), so it cannot be matched to the cursor's anchor without content comparison, and it
    needs the agent to retain and replay the fork."
  - The session-fork researcher may own this entry. Coordinate with them.

**New ledger entries (B)** (rules present at base and never recorded; full-audit findings):

- **L3.** Citation: `prompt-lifecycle.mdx:708-710`.
  - Statement: "A notice does not carry information required for protocol correctness, authorization, user
    action, task completion, or fatal-error reporting (MUST NOT)."
  - Reason: "Not decidable: whether a notice's content is required for any of these is a semantic judgement,
    not a wire property."
- **L4.** Citation: `prompt-lifecycle.mdx:707-708`.
  - Statement: "Agents behave as though a notice might not have been received, displayed, or seen (MUST)."
  - Reason: "Unobservable: the agent's reliance on a notice is internal; a client cannot tell whether later
    behaviour assumed the notice was seen."
- **L5.** Citation: `prompt-lifecycle.mdx:841`.
  - Statement: "When a reported compaction ends, the Agent reports a final status (MUST)."
  - Reason: "Unobservable: when compaction ends is internal and has no deadline, so a compaction left
    `in_progress` cannot be told from one still running."
- **L6.** Citation: `prompt-lifecycle.mdx:919-924`.
  - Statement: "A compaction summary faithfully represents the retained, user-displayable summary without
    internal prompt framing (SHOULD), and is omitted when no unencrypted summary is available or disclosure
    would reveal context that was not user-visible (SHOULD)."
  - Reason: "Not decidable from a client: fidelity and disclosure depend on hidden context."

Notices SHOULD NOT be replayed (49, 720): already judged by ACP-RESUME-220 through `session-setup.mdx`. You may
add `prompt-lifecycle.mdx:49,720` as a secondary citation there. No new entry is needed.

The usage and compaction schema changes add no agent rule. They only relax validation (B.1).

## Test impact

- **Schema re-vendor:**
  - `usage_update` without `used`/`size`, or with `null` values, becomes valid.
  - `compaction_update` without `status`, or with `status: null`, becomes valid.
  - `IdleStateUpdate.stopReason` and `background` lose their "malformed" wording.
  - No TCK code reads these fields (grep: `src/tck/v2/protocol.py:182-187` reads only `summary`/`content`).
  - `tests/v2/test_cursor_rows.py:43` uses `status: "completed"` and is unaffected. Run
    `tests/v2/test_validation.py` after re-vendoring.
- **STATE-210:** change the failure message at `src/tck/v2/conformance/test_background.py:298` (drop the
  housekeeping caveat).
- **CURSOR-003:** update the docstring and message wording "whole-session fork" in
  `src/tck/v2/conformance/test_cursors.py`.
- **N1:**
  - Add a new test in `test_cancel.py`.
  - Extend `_helpers.prompt_during_active_work`, or add a sibling that sends the prompt after the cancel.
  - The conforming fixture must accept a post-cancel prompt.
  - Add a new defect fixture.
  - Add the id to the CLI id sets in `tests/v2/cli/`.
  - `cross-check/run.sh` expectations may move. Real agents built on SDK request handlers that check a
    "cancelling" flag may FAIL here.
- **N2/N3 (if accepted):** new tests in `test_prompt.py` / `test_permission.py`, plus defect fixtures.
- **Stale line references in prose:**
  - About 127 occurrences of `prompt-lifecycle.mdx:<base line>` sit in docstrings and messages under
    `src/tck/v2/conformance/` (e.g. `test_cancel.py:10`, `test_idempotency.py:3,56,67,...`,
    `test_background.py:4,34,38,...`, `_helpers.py:1234,1958,1988,2316,2336,2365,2370,3027`) and in
    `tests/fixtures/agents/v2/*.py`.
  - `spec-impact --fix` rewrites only `requirements.py` and the map, so these need a manual remap with the
    base->target table above.
  - Same for the two inline references in registry text (SUBAGENT-202 `:1448`, SUBAGENT-207 `:1209`), if
    `--fix` skips the `text` field.

## Discrepancies

- **Line 74 vs 1085/1485.** Line 74 says "Later updates and chunks apply to the entity in place ... including
  after the session reports `idle`". 1085 and 1485 say pending updates for the ended work precede its idle.
  This existed at base too. ACP-CANCEL-002 resolves it by judging only `messageId` reuse by message updates
  after the cancelled idle. No change is needed; noted because this is a full audit.
- **1332 vs 1335.** "State updates may arrive before or after the `session/new` response" vs "An Agent whose new
  session is not `idle` sends that state after the response". These reconcile: only an idle snapshot may
  precede the response. The MUST is in `session-setup.mdx:105`.
- **Background-work RFD vs docs.** The finalize rule is now worded identically in
  `docs/rfds/v2/background-work.mdx:194` (Preview RFD) and doc line 220. No conflict.
- **Ledger fork-at-cursor reason vs `session-fork.mdx:105`.** The reason is stale (see B.4).
- **Cursor `rewind` capability.** It links to a Draft RFD (`/rfds/session-rewind`) from the docs table (988). The
  docs now name the capability, but its method is defined only in a Draft RFD. This is for the rewind
  researcher.

## Open questions

- **ACP-SUBAGENT-202** (subagents researcher). Line 1243 now says a child "also reports `cancelled` when its parent
  cancels its work". The row currently requires only that descendants reach `idle`. Should it also
  require `stopReason: "cancelled"` on that idle? Line 1374-1375 gives the MUST "use `cancelled` when
  confirming foreground cancellation".
- **ACP-SUBAGENT-009 cap** (subagents researcher). The subagents RFD is now Completed. This doc still states no
  MUST that the two views' references agree (137-141). Check whether `subagents.mdx` now does, and lift the
  cap if so.
- **N1 race design.** Confirm with the Rust/Python SDKs whether `session/cancel` and a following `session/prompt`
  can be handled out of wire order inside an agent built on them. If they can, the test should space the two
  writes slightly. The ordering is not settled by the spec text alone, so this is a hypothesis.
- **1128 vs tool-calls.mdx.** If the tool-calls researcher proposes a row for the permission-outcome rules
  (`tool-calls.mdx:344,429`), N3 may be better folded into that area.
- **Rewind/quota new surface** (cursor `rewind` capability, -32602 for rewind via 1023). Reference only;
  owned by the separate rewind/quota researcher.
