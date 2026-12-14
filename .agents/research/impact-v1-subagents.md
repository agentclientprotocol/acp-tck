# Impact: v1 `docs/protocol/v1/draft/subagents.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol @ `6cfd016a` (target) vs `3ea94133` (base): `docs/protocol/v1/draft/subagents.mdx`
(whole doc + diff), `docs/rfds/subagents.mdx` (diff + every cited range), `docs/docs.json` (stages),
`schema/v1/schema.unstable.json` (subagent `$defs` diff), `docs/protocol/v1/draft/{prompt-turn,tool-calls,overview,schema}.mdx`
(linked/cited parts). acp-tck @ `e44fea0`: `src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, v1 subagent tests,
helpers, fixtures, README. Neighbour reports read: impact-v1-{overview,prompt-turn,initialization,error}.md. Reference SDKs
not consulted: nothing here turns on runtime behaviour the spec leaves implicit.
**Confidence:** high for the line maps and classification. The maps were computed with a line-level diff of base vs target
and each mapped line was read. Medium on the two decisions (D1, D2), which are policy calls.

## Answer

The RFD stage is confirmed: `rfds/subagents` sits in the **Completed** group of `docs/docs.json` at the target.
`protocol/v1/subagents` is now a stable page. The draft page lost its "Draft only" banner.

| Category | Count | Items |
|---|---|---|
| unchanged | 0 rows | (every row citing this doc needs at least a line remap or an RFD label) |
| citation-only change | 18 rows, 29 ledger entries | LIST-004, CLIENTCAP-001/002/003, SUBAGENT-003, -004, -005, -006, -009, -011, -012, -013, -014, -015, -016, -017, -019, -020; ledger: all subagent entries except the 4 below |
| changed text (no tier/gate change) | 4 rows, 4 ledger entries | CLIENTCAP-007, SUBAGENT-001, -002, -007/-008 (label words in text; SUBAGENT-018 also: see below); ledger: late response (keyword split), L1/L2/L15 (stage word in statement/reason) |
| changed tier or gate | 0 | none. The rows the RFD cap held down are still RFD-only. The docs did not absorb them, so the cap stays. |
| removed | 0 | none |
| new requirement row | 0 | none |
| new deliberate non-requirement | 2 | NL1 `mcp/message` child attribution (:158); NL2 cancelling the parent's post-response work (:414) |

Counting SUBAGENT-018 with the text changes: 5 rows have text edits. It is a citation remap plus the "Preview RFD"
wording, and its read-only clause can now cite the schema instead of the RFD.

**Decisions for the user**

- **D1 (SUBAGENT-007/-008, tier).** Both rest only on `docs/rfds/subagents.mdx:483-486` (now a **Completed RFD**): "When
  both IDs are known, they identify different sessions and the outer `params.sessionId` matches one of them". That
  sentence has **no RFC keyword**, and the docs did not absorb it. The new `overview.mdx:8` paragraph says keywords bind
  "when, and only when, they appear in all capitals". It covers protocol pages and schema descriptions, not RFDs.
  The options:
  - keep `CAPABILITY`/`inferred:subagents` (status quo, relabel only). The docs imply the view model at
    `subagents.mdx:285-286` and `:325-331`.
  - retier to `ADVISORY`.

  Recommendation: keep, but record the basis in the row text.
- **D2 (SUBAGENT-002, replay exemption).** The row exempts a `session` reference replayed inside `session/load`, "kept on
  the Preview RFD's basis" (`docs/rfds/subagents.mdx:645-648` at target: "A replayed reference to a session that is not
  available follows the historical replay rules"). Two things weaken that basis:
  - the RFD is now Completed, so it is secondary context only;
  - `tool-calls.mdx:349` became a capital **MUST** ("It **MUST** already be known through ordinary session setup or a
    `subagent_update` announcement").

  The docs still state no replay exemption for references, and `subagents.mdx:525` says "The announcement rule applies
  again on every load or resume". The options:
  - keep the exemption and relabel it `(Completed RFD)`;
  - drop it, which judges replayed references against the load's announcements. That is stricter, and may FAIL agents
    that pass today.

  Recommendation: keep the exemption. The docs are silent on replayed *references* rather than contradicting the
  exemption. Record it as a discrepancy. Unit 14 (tool-calls) owns the `tool-calls.mdx` line.
- **No retier from stabilization.** Every docs-stated subagent MUST is already `CAPABILITY` behind `inferred:subagents` /
  `inferred:subagentCancel` because it binds only an agent that exposes children. That is a feature gate, not the RFD
  cap. So the move from Preview to Completed raises nothing to `MANDATORY`.

## Line maps used (base -> target)

`subagents.mdx`: 61->59*, 88->86, 90-93->88-91, 94->92*, 95->93, 97->96*, 99-102->98-101, 144->143, 152-154->151-153,
157->156, 161->162, 210->211, 212->213, 232->233, 253-256->254-257, 265->266, 269->270, 272-273->273-274,
284-287->285-288, 356-372->357-373, 374-376->375-377, 380->381, 382->383, 410->418, 413-415->421-423, 419-428->427-436,
430->438, 435->443, 447->455, 449-451->457-459, 454->462, 458->466, 462->470, 466-467->474-475, 470->478*, 471->479,
475->483, 478->486, 484-490->492*-498, 517-521->525-529, 522->530*, 528->536, 530-537->538-545, 544->552.
(* = the line itself changed.)

`docs/rfds/subagents.mdx` (now **Completed RFD**): 76-78 same, 95-99 same, 122-124 same, 165-169 same, 189-193->189-191
(192-193 deleted: SDK-buffering sentence), 198-199->196-197, 203-206->201-204, 223-226->221-224, 298-308->296-306,
322-326->320-324, 361-363->359-361, 381-382->379-380, 387-390->385-388, 392-419->390-417, 439-441->437-439,
461-464->459-462, 466-475->464-473, 485-488->483-486, 485-489->483-487, 584-585->582-583, 586-588->584-586,
647-650->645-648, 655-657->653-655, 659-661->657-659, 663-664->661-662, 667-690->664-687, 667-676->664-673,
841-855->838-852, 857-867->854-864, 881-889->878-886, 970-972->967-969, 976-977->973-974, 979-985->976-982,
979-986->976-983, 982->979, 995-996->992-993, 1018-1024->1015-1021, 1038-1040->1035-1037, 1063-1067->1060-1064,
1088-1096->1085-1093, 1093-1096->1090-1093, 1098-1100->1095-1097, 1102-1107->1099-1104, 1113-1117->1110-1114,
1133-1139->1134-1140, 1161-1165->1162-1166, 1198-1200->1199-1201 (rewritten).

`schema.mdx`: 9694->10291, 9705-9707->10298-10300, 9709-9715->10302-10308, 9741->10334 ("must" -> "MUST"),
9760->10353, 8150->8663, 8164->8677.

## Citation-only changes (rows)

Every `docs/rfds/subagents.mdx` label `(Preview RFD)` becomes `(Completed RFD)`. Only the line changes are listed.

| Id | Old citation -> new citation | Note |
|---|---|---|
| ACP-LIST-004 | subagents.mdx:430 -> **:438**; RFD 1098-1100 -> **1095-1097** | :438 "`session/list` does not return child sessions". |
| ACP-CLIENTCAP-001/002/003 | subagents.mdx:95,157 -> **:93,156** | :93 child requests list; :156 "MUST NOT use a child to get around a restriction". Other citations belong to other units. |
| ACP-SUBAGENT-003 | :144 -> **:143**; RFD 165-169 unchanged | |
| ACP-SUBAGENT-004 | :99-102,144 -> **:98-101,143**; RFD 122-124,165-169 unchanged | |
| ACP-SUBAGENT-005 | :88,144,531 -> **:86,143,539**; schema.mdx:9705-9707 -> **10298-10300**; RFD 165-169 | |
| ACP-SUBAGENT-006 | :232 -> **:233**; schema.mdx:9741,9760 -> **10334,10353**; RFD 298-308 -> **296-306** | Schema now says "Each path MUST be absolute" for `additionalDirectories` (was "must"). The docs MUST at :233 is unchanged. Tier unchanged. |
| ACP-SUBAGENT-009 | RFD 466-475 -> **464-473**; :285 -> **:286**; prompt-turn.mdx:98-102 unchanged; schema.mdx:8150,8164 -> **8663,8677** | The MUST "they **MUST** name each other" is still RFD-only (RFD:469-470). `subagents.mdx:286` is still a SHOULD, so the cap stays `CAPABILITY`. The prompt-turn researcher's handoff is done here. Optional text tweak: "the Completed RFD alone states the MUST". |
| ACP-SUBAGENT-011 | :286 -> **:287**; RFD 667-690 -> **664-687** | |
| ACP-SUBAGENT-012 | :284,287 -> **:285,288**; RFD 667-676 -> **664-673** | |
| ACP-SUBAGENT-013 | RFD 461-464 -> **459-462** | Text "and the Preview RFD as a SHOULD" -> "Completed RFD". `prompt-turn.mdx:50` still has no keyword. |
| ACP-SUBAGENT-014 | :272-273,427 -> **:273-274,435**; RFD 392-419 -> **390-417** | |
| ACP-SUBAGENT-015 | :356-372,382 -> **:357-373,383**; RFD 841-855 -> **838-852** | Schema defs lost their `**UNSTABLE**` banner (description-only). Shapes unchanged. |
| ACP-SUBAGENT-016 | :413,415,423,435,449-451 -> **:421,423,431,443,457-459**; schema.mdx:9694 -> **10291**; RFD 1113-1117 -> **1110-1114**, 1133-1139 -> **1134-1140** | |
| ACP-SUBAGENT-017 | :447 -> **:455**; RFD 1113-1117 -> **1110-1114** | Text "(the Preview RFD: the per-child capability `does not prevent ...`)" -> "Completed RFD". The docs already state it at :455. |
| ACP-SUBAGENT-019 | :425,428 -> **:433,436**; RFD 1093-1096 -> **1090-1093** | |
| ACP-SUBAGENT-020 | :356-372,380 -> **:357-373,381** | The `IdleStateUpdate` description dropped "or malformed `stopReason`". The row doesn't rely on it. |

## Changed text (no tier or gate change)

- **ACP-CLIENTCAP-007** (`MANDATORY`): subagents.mdx:61,530 -> **:59,538**. RFD 76-78,663-664 -> **76-78,661-662
  (Completed RFD)**. RFD:661-662 now reads "In v1, `session` content is covered by the `subagents` Client capability like
  the rest of this RFD. In v2, it is part of the baseline". Text edits:
  - drop "Unstable feature:" and keep the vacuous-pass note;
  - "(the Preview RFD states it too)" becomes "(the Completed RFD states it too)".

  Unit 3 owns `initialization.mdx` and unit 14 owns `tool-calls.mdx:358->357`. Optional: add
  `schema/v1/schema.unstable.json#/$defs/ToolCallContent`. Its `session` variant now says "Agents send it only when the
  Client advertised the `subagents` Client capability". There is still no keyword (unit 3 Decision 2).
- **ACP-SUBAGENT-001** (`CAPABILITY`, `inferred:subagents`): citation `:90-97,212,517,531,533-534` ->
  **`:88-96,213,525,539,541-542`**. `schema.mdx:9709-9715` -> **10302-10308**. RFD
  `95-99,189-193,970-972,979-985,1018-1024` -> **`95-99,189-191,967-969,976-982,1015-1021` (Completed RFD)**.
  - New docs bullet `:94`: the announcement precedes "an unstable `mcp/message` request whose `sessionId` names the
    child". Add `mcp/message` to the row's list of judged requests.
  - The test needs no change. `child_traffic_announced` (`_helpers.py:813-816`) already judges the `params.sessionId`
    of *any* agent message with a `method`. In practice it never fires, because the mock client declares no
    `acp`-transport MCP server (see NL1).
  - `:96` dropped "A Client SDK may buffer traffic ... does not release the Agent from the rule". That was
    non-normative, so there is no effect.
- **ACP-SUBAGENT-002** (`CAPABILITY`, `inferred:subagents`):
  - citation `:90,94,517` -> **`:88,92,525`** and RFD 647-650 -> **645-648**;
  - three "Preview RFD" phrases in the text become "Completed RFD";
  - the replay-exemption wording is decision D2;
  - `tool-calls.mdx:349-352,364-365` -> `348-351,363-364` (unit 14).
- **ACP-SUBAGENT-007 / -008** (`CAPABILITY`, `inferred:subagents`):
  - RFD 485-488 -> **483-486** and 485-489 -> **483-487**;
  - text "Stated only by the Subagents RFD (Preview RFD: ..." becomes "(Completed RFD: ...";
  - tier is decision D1;
  - optionally add that the docs imply the view model (`subagents.mdx:285-286,325-331`) without stating the rule.
- **ACP-SUBAGENT-018** (`ADVISORY`):
  - `subagents.mdx:419-428` -> **427-436**; RFD 1088-1096 -> **1085-1093**; `error.mdx:57` -> 59 (unit 4).
  - Text "the Preview RFD leaves read-only operations their normal semantics" can be re-based on the schema:
    `schema/v1/schema.unstable.json#/$defs/SubagentUpdate/properties/capabilities` says "Read-only operations retain
    their normal protocol semantics and capability requirements". It said so at the base too. This corrects the error
    researcher's note that the sentence "exists only in the RFD".
  - Suggested citation: add that pointer and keep RFD:1085 as `(Completed RFD)` context.

## Ledger entries (`spec-tracker/maps/v1.toml`)

Section header `:434` "(...; docs/rfds/subagents.mdx, Preview RFD)" becomes "Completed RFD". Every RFD label below
becomes `(Completed RFD)`.

**Changed text**

- **Late response** (`v1.toml:481-484`): citation `subagents.mdx:470` -> **:478**, RFD 1198-1200 -> **1199-1201**.
  - Target `:478`: "The Agent **SHOULD NOT** use it to restart cancelled or abandoned work, and **MUST NOT** use it to
    permit a new task for the same child." The RFD revision history (`docs/rfds/subagents.mdx:1719`) says the first half
    "was **MUST NOT**". The SHOULD matches the general cancellation rules.
  - New statement: "A late response still resolves its original request, but the Agent does not use it to restart
    cancelled or otherwise abandoned work (SHOULD NOT), or to permit a new task for the same child (MUST NOT)."
  - Reason stays "Not observable", but its "`subagents.mdx:466`" becomes **:474**. It does not rest on a TCK choice.
- **L1** (`:390-392`): RFD 655-657 -> **653-655**. The reason says "the Preview RFD says an update that leaves the
  references out removes them", which becomes "Completed RFD". `tool-calls.mdx` lines: unit 14.
- **L2** (`:394-397`): RFD 659-661 -> **657-659**. The statement "(MUST NOT, Preview RFD)" becomes "(MUST NOT, Completed
  RFD)". `tool-calls.mdx:363-364` states it without a keyword, so the MUST NOT is still RFD-only.
- **L15** (replayed directed message, `:496-499`): `:534` -> **:542**, RFD 979-986 -> **976-983**. The reason's
  "(Preview RFD :982)" becomes "(Completed RFD :979)", the line "A historical address is not an announcement".

**Citation-only** (old -> new; the RFD label becomes Completed where one is present):

| Ledger statement (short) | subagents.mdx | RFD | Other |
|---|---|---|---|
| child directory differs / can't determine | 253-254,256 -> 254-255,257 | 322-326 -> 320-324 | |
| narrowest dirs / reconnect / gone dir | 255,521 -> 256,529 | 381-382,387-390 -> 379-380,385-388 | |
| no guessed parentage | 152,533 -> 151,541 | 198-199,976-977 -> 196-197,973-974 | |
| unexposed op not moved / no root fallback | 153-154,462 -> 152-153,470 | 203-206 -> 201-204 | |
| events sent automatically | 161 -> 162 | 223-226 -> 221-224 | optional: add `:409` ("The Agent keeps sending the updates and requests of a child that is still running" after the parent's prompt response) |
| each side only when observed | (none) | 584-585 -> 582-583 | prompt-turn.mdx:102-104 unchanged (prompt-turn handoff) |
| observed running/idle | 374-376 -> 375-377 | 857-867 -> 854-864 | |
| `unknown` state | 410,414-415 -> 418,422-423 | 881-889 -> 878-886 | reason "`subagents.mdx:415`" -> 423 |
| closing parent cancels descendants | 475,478 -> 483,486 | 1161-1165 -> 1162-1166 | |
| no wait for pending requests | 471 -> 479 | | reason "`subagents.mdx:467`" -> 475 |
| replay doesn't reissue requests | 537 -> 545 | 1038-1040 -> 1035-1037 | |
| no invented outcomes | 520 -> 528 | 1063-1067 -> 1060-1064 | |
| `messageId` unique | 210 -> 211 | 439-441 -> 437-439 | prompt-turn 46-48 unchanged |
| explicit terminal `cwd` | 265 -> 266 | 361-363 -> 359-361 | "Deferred" reason names a real blocker; OK |
| no circumventing parent restrictions | 157 -> 156 | | |
| child configuration SHOULD | 269,522 -> 270,530 | | :530 gained a Client-side "historical" sentence; the agent SHOULD is unchanged |
| outgoing view + link SHOULD | 285 -> 286 | | |
| no assumed sender | 287 -> 288 | | |
| ignore uncancellable cancel | 428 -> 436 | | reason "`subagents.mdx:447`" -> 455 |
| cascade to awaited descendants | 454 -> 462 | | |
| stop, flush, confirm on observed stop | 449-450 -> 457-458 | | reason "`subagents.mdx:458`" -> 466 |
| current state after load/resume | 518 -> 526 | | |
| replay associations / report gaps | 528,536 -> 536,544 | | |
| replay keeps IDs / history before response | 531,535 -> 539,543 | | |
| descendant cost | 544 -> 552 | | prompt-turn 736 -> 717 (prompt-turn handoff); reason "`subagents.mdx:544`" -> 552 |
| fork remaps IDs | 484-490 -> 492-498 | 1102-1107 -> 1099-1104 | :492 now links `/protocol/v1/draft/session-fork` (unit 11) |
| no outgoing view for failed send | | 586-588 -> 584-586 | RFD-only SHOULD NOT; keep |
| supply message refs once known | | 471-472 -> 469-470 | RFD-only SHOULD; keep |
| retain/reconstruct child data | | 995-996 -> 992-993 | RFD-only SHOULD; keep |

No ledger reason rests on a TCK choice. The two "Deferred" entries (terminal `cwd`, fork) name real blockers.

## New deliberate non-requirements (proposed)

- **NL1: `mcp/message` attribution for a child's work** (new, `subagents.mdx:158`).
  - citation: `docs/protocol/v1/draft/subagents.mdx:158; schema/v1/schema.unstable.json#/$defs/MessageMcpRequest/properties/sessionId`.
    Optional context: `docs/rfds/mcp-over-acp.mdx:208 (Draft RFD)` (`#session-and-tool-call-attribution`).
  - statement: "When the Agent sends an unstable `mcp/message` request for a child's work, it includes the child's
    `sessionId` when it knows the request is for that work (SHOULD), and does not send another session's ID in its
    place (MUST NOT)."
  - reason: "Unobservable: which session's work an `mcp/message` request serves is internal to the agent, so an omitted
    `sessionId` or a different known session's ID cannot be told from a correct one. A request naming an unannounced
    child is judged by ACP-SUBAGENT-001."
  - Spec sentence (`:158`): "The Agent **SHOULD** send the child's `sessionId` when it knows that the request is for
    the child's work, and **MUST NOT** send another session's ID in its place."
  - The reason holds even if the TCK later declares an `acp`-transport MCP server. It does not rest on the TCK's
    current lack of one.
  - Rule split: the general `MessageMcpRequest.sessionId` SHOULD/MUST NOT for non-child sessions belongs to whichever
    unit owns the new `mcp/message` attribution fields. This entry covers only the child statement.
- **NL2: `session/cancel` for the parent cancels its post-response work** (new section "After the parent's prompt
  response", `subagents.mdx:407-414`).
  - citation: `docs/protocol/v1/draft/subagents.mdx:411,414`.
  - statement: "`session/cancel` with the parent's `sessionId` cancels the work the parent does on a child's result
    while no `session/prompt` request is pending, and no response confirms the cancellation."
  - reason: "Not observable as a violation: nothing confirms the cancellation (there is no prompt response, and in v1
    `state` reports child sessions only), and the rule sets no deadline. A later parent update therefore cannot be told
    from pending updates being flushed, or from new work started when another child reports back. The statement also
    carries no RFC keyword."

The rest of the new section creates no agent requirement:

- `:409` ("keeps sending" a running child's updates) has no keyword. It is covered by the "events sent automatically"
  entry, so fold `:409` into that citation.
- `:411` is a permission ("the parent can work on the result").
- The "A Client that advertises `subagents` handles them" sentence and `:413` are Client-side or descriptive.

Other new or changed lines with no agent requirement:

- `:96`: a non-normative SDK sentence was removed.
- `:225`: a link change.
- `:478`: "A request **MUST NOT** get more than one response" binds the responder, which here is the Client.
- `:530`: Client-side "historical" config rule.

## Test impact

- **Registry** (`src/tck/v1/requirements.py`): the line remaps above. `spec-impact --fix` handles most of them. Fix
  these by hand because the lines changed: `:61`, `:90-97`, `:470`, `:484-490`, `:522`, RFD `189-193`, `663-664`,
  `1198-1200`. Relabel 21 RFD citations, which includes LIST-004. Edit the text of CLIENTCAP-007, SUBAGENT-001, -002,
  -007, -008, -013, -017 and -018.
- **"Unstable feature" prose.** Among the subagent rows only **ACP-CLIENTCAP-007** has it. The overview researcher's
  list of 7 rows also named CLIENTCAP-001, SUBAGENT-001, -006, -015, -016 and -020. Those rows only contain
  `schema/v1/schema.unstable.json` pointers. That is the vendored file name and must stay.
- **Ledger** (`spec-tracker/maps/v1.toml:434-587`, plus `:390-397`): remaps and relabels, the late-response statement,
  and NL1/NL2 if adopted.
- **Failure messages carrying the RFD stage** (the requirements.md citation rule applies to failure messages too):
  - `src/tck/v1/conformance/_helpers.py:1139,1146,1168,1309` "(Preview RFD)" -> "(Completed RFD)";
  - the matching asserts in `tests/v1/test_subagent_helpers.py:488,633`.
- **Comments and docstrings with stale labels:**
  - `_helpers.py:698` ("unstable");
  - `:875` ("Sessions (unstable)", now "Sessions");
  - `:881,1093` ("Preview Subagents RFD");
  - `:1190,1270` ("Session-directed messages (unstable)");
  - `test_subagents.py:294` ("the RFD leaves read-only operations", which can cite the schema);
  - fixture `tests/fixtures/agents/v1/emits_subagent_update_unadvertised.py:2` ("(unstable)").
- **Hard-coded `subagents.mdx:NNN` in code, tests and fixtures.** `--fix` does not remap these, so they go stale. Map:
  - `413->421`, `415->423`, `419->427`, `423->431`, `428->436`, `430->438`, `435->443`;
  - `447->455`, `449->457`, `450->458`, `451->459`, `454->462`, `466-467->474-475`;
  - `517->525`, `531->539`, `272-273->273-274`, `287->288`, `380->381`.

  Files: `_child_cancel.py:12-25,145,159`, `test_subagents.py:89,231,294,330,353,372`,
  `_helpers.py:569,741,804,806,1201,1327,1402`, `test_subagent_controls.py:7-8,94-95,123`,
  `tests/v1/test_run_prompt.py:419,426`, `tests/v1/cli/subagents/test_subagent_controls.py:94`, and fixtures
  `child_ends_before_cancel.py:5`, `child_cancel_cancels_parent.py:3`, `child_ignores_cancel_then_ends.py:5`,
  `cancellable_subagent.py:9,12`, `child_cancel_stops_sibling_too.py:4`, `child_cancel_ignored.py:3`. The
  `docs/mock-client.md:101,104` refs are v2 docs and not this unit's.
- **README.md:298** "Subagents (unstable)" -> "Subagents" (v1). README:331 is the v2 section, which belongs to the v2 unit.
- **No test logic or verdict changes**, unless D2 drops the replay exemption (that would change
  `session_content_references` and possibly cross-check baselines). No CLI id sets change. No new fixtures are needed
  for NL1/NL2.
- **Harness risk raised by the new section** (not a requirement change). On the subagents connection
  (`_subagents_connection.py:_run`), traffic after the turn is read by `_drain` / `wait_for_response`. Neither answers
  agent requests (`harness/process.py:288-308`). The docs now say outright that a parent may send
  `session/request_permission` after its prompt response. Children could already do this. A Client that advertises
  `subagents` "handles them as it does during a prompt turn" (`:411`). An agent blocked on an unanswered permission
  could stall the `session/load` step or the probes, and the row that suffers would be FAILed or SKIPped for a TCK
  reason. Route to a programmer slice if wanted: answer agent requests during the drain and load on that connection.

## Discrepancies

1. **SUBAGENT-002 replay exemption**: the Completed RFD (:645-648) exempts replayed references, while the docs
   (`subagents.mdx:88-92,525`; `tool-calls.mdx:349` capital MUST) state none. This is pre-existing, and the stage move
   weakens the RFD side. See D2.
2. **SUBAGENT-007/-008 basis**: the rule appears only in a Completed RFD sentence with no keyword (RFD:483-486), and the
   docs did not absorb it. See D1.
3. **SUBAGENT-018 scope**: `subagents.mdx:427` limits "not permitted" to requests that change a child or its runtime.
   The table row at `:433` says "... and every other request: Not permitted", and the schema's
   `SubagentUpdate.capabilities` keeps read-only operations' normal semantics. This is pre-existing and unchanged. The
   row's choice to probe only mutating methods stays right. Re-cite the schema rather than the RFD.
4. **The overview researcher's "7 rows with Unstable prose"** is really 1 row (CLIENTCAP-007). The other matches are the
   `schema.unstable.json` file name.
5. Schema vs docs keyword case: `SubagentUpdate.cwd` still says "Must be an absolute path". `additionalDirectories`
   became "MUST". The docs (`:233`) say **MUST** for both. There is no TCK effect, since SUBAGENT-006 cites the docs.

## Open questions

- Unit 14 (tool-calls): `tool-calls.mdx:349` "must" -> **MUST** strengthens SUBAGENT-002's docs basis, and it bears on D2.
  The `tool-calls.mdx` line remaps for SUBAGENT-002, CLIENTCAP-007, L1 and L2 belong to that unit.
- The owner of the new `mcp/message` attribution fields (`MessageMcpRequest.sessionId`/`toolCallId`, Draft
  `mcp-over-acp` RFD) handles the non-child half of NL1's rule.
- The spec does not say whether an Agent that does **not** expose children (the Client did not advertise `subagents`)
  may do parent work after its prompt response. The new section is phrased for exposed children only. Today this has
  no effect: ACP-CANCEL-002 judges only cancelled turns on the default connection. Flag it if a future row judges
  parent traffic after the response.
