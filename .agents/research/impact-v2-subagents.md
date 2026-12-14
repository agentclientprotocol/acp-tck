# Impact: v2 `docs/protocol/v2/draft/subagents.mdx` (spec 3ea94133 -> 6cfd016a, full audit)

**Sources checked:** agent-client-protocol checkout at `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, = HEAD, not pulled) vs base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`. I read `docs/protocol/v2/draft/subagents.mdx` in full at the target. I also read the target sections it depends on: `prompt-lifecycle.mdx` (Entity IDs, Session-directed messages, Foreground and background work, Stop reasons, State transitions, Cancellation), `session-setup.mdx` (Child sessions 411-421, Closing 475-498), and `error.mdx` 55-62. Other sources: `docs/rfds/subagents.mdx` (diff, plus target lines for every cited range), `docs/docs.json` (stage), `schema/v2/schema{,.unstable}.json` (`SubagentUpdate`, `SessionMessage`, `MessageMcpRequest`), and `agent-client-protocol-schema/Cargo.toml` plus `src/v2/client.rs` (feature gates). On the acp-tck side (branch `spec-update-6cfd016`) I read `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, and the v2 subagent tests and fixtures. I did not need the reference SDKs: the spec text settles every question below.
**Confidence:** high for the line remaps (computed with a line diff and spot-checked by reading each target line) and for the classification. Medium only on the two policy decisions D1 and D2, which are the user's call.

## Answer

- **Stage and gate.** `rfds/subagents` is in the `Completed` group of `docs/docs.json` at the target. In v2, subagents are **stable**. `SubagentUpdate`, `SubagentSessionCapabilities`, `SessionMessage`, `SessionMessageChunk` and `SessionReference` are in `schema/v2/schema.json` at both base and target. The Rust crate has no subagent feature, only `unstable_protocol_v2` (`agent-client-protocol-schema/Cargo.toml:29-61`). The doc says "Subagents need no capability" (`subagents.mdx:10`) and "Exposing subagents is optional for Agents" (`:8`). So `inferred:subagents` and `inferred:subagentCancel` stay the right gates. Only `mcp/message` (`MessageMcpRequest`) is unstable: it is behind `unstable_mcp_over_acp` and Agent `session.mcp.acp`.
- **Rows citing the doc or the RFD: 35.** Changed: 3 (ACP-SUBAGENT-001, -202, -204). Citation-only: 32. That count covers every `(Preview RFD)` -> `(Completed RFD)` relabel and every line remap; every line after 70 shifted. Removed: 0. Unchanged: 0.
- **Ledger entries: 27, plus the group header comment.** Changed statement: 2 (unknown-state mirror is now a SHOULD; late-response "restart" is now a SHOULD NOT). Reason fix: 3 (fork entry names v1's `sessionCapabilities.fork`; two reasons rest on stale wording). Citation-only: 22.
- **New: 0 rows, 1 ledger entry.** The ledger entry covers `mcp/message` for a child's work: the Agent SHOULD send the child's `sessionId` and MUST NOT send another session's ID. The new announcement bullet for `mcp/message` (`:77`) goes into ACP-SUBAGENT-001's text. Its test already judges any agent message's `params.sessionId`.
- **Decisions for the user:**
  - **D1 (retier/test change, recommended).** ACP-SUBAGENT-202 should require `idle` **with `stopReason: "cancelled"`** on each cascaded descendant, not just `idle`. This was handed off by the prompt-lifecycle researcher; the target settles it.
  - **D2 (keep vs drop).** ACP-SUBAGENT-007, -008 and the MUST half of -009 are stated only in the now-Completed RFD. The docs did not absorb them. I recommend keeping them, capped as today (CAPABILITY `inferred:subagents`), relabelled `(Completed RFD)`.
  - **No row was capped only because its rule lived in the RFD and has since moved into the docs.** So there is no retier from the stage move.
- **Late-response split** (`:424`): "**SHOULD NOT** use it to restart cancelled or abandoned work, and **MUST NOT** use it to permit a new task for the same child". It touches only ledger entry `v2.toml:852`, which stays unobservable. No row judges it.

## Changed text, tier or gate (rows)

### ACP-SUBAGENT-001 (CAPABILITY `inferred:subagents`, unchanged tier)

- The docs list under the announcement MUST gained a bullet, and one bullet gained an exception (`subagents.mdx:70-79`, `#announcing-a-child-session`):
  - `:77` (new): "an unstable `mcp/message` request whose `sessionId` names the child".
  - `:73`: "a `session_message` that names the child as sender or recipient, except a replayed message whose other participant is unavailable".
  - `:79`: the "Client SDK may buffer traffic" sentence is removed (not a rule).
- Proposed text change: add `mcp/message` to the docs' list in the row text. Behaviour needs no change. `child_session_traffic` (`src/tck/v2/conformance/_helpers.py:725-773`) already carries `params.sessionId` of every agent message with a `method`, and that includes an agent `mcp/message` request. The replay exception does not touch this row, which judges live traffic only (replay is ACP-RESUME-209's, and that row judges only `params.sessionId`, not participants).
- Exercised only if the agent sends `mcp/message`, which needs a Client-declared `acp` MCP server. The TCK never declares one, so in practice the bullet is never hit. That is acceptable for a row that already passes vacuously on this sub-case; no ledger entry is needed.
- Citation: `docs/protocol/v2/draft/subagents.mdx:68,70-78,198` -> `:68,70-79,202`. `docs/rfds/subagents.mdx:95-99,189-193 (Preview RFD)` -> `:95-99,189-191 (Completed RFD)` (the RFD deleted its two SDK-buffering lines 192-193).

### ACP-SUBAGENT-202 (CAPABILITY `inferred:subagents`), decision D1

- **Old row:** after the parent's turn ends `cancelled`, each running, foreground (unlisted) descendant "reaches `idle`".
- **Target text:**
  - `subagents.mdx:404` (`#cancellation`, changed): "When cancellation stops the child's foreground work, **including cancellation by its parent**, the Agent sends that work's pending updates, then an idle `state_update` with `stopReason: "cancelled"` on the child, mirrored in the parent's `subagent_update`. An already-idle child needs no additional idle update."
  - `subagents.mdx:409` (changed): "Cancelling a session's foreground work also cancels the descendant work it was waiting on ... This applies even if the child does not advertise `cancel`. In each affected session, work in its latest `background` list is not covered. The Agent **MAY** stop unlisted background activity."
  - `prompt-lifecycle.mdx:1243` (new sentence): "The exception is a child session, which also reports `cancelled` when its parent cancels its work."
  - `prompt-lifecycle.mdx:1374-1375`: "**MUST** use `cancelled` when confirming foreground cancellation."
  - `prompt-lifecycle.mdx:1485`: "When cancellation stops active foreground work, the Agent **MUST** send the pending updates for that work, then an idle `state_update` with `stopReason: "cancelled"`."
  - At base, `subagents.mdx:405` said only that such a child "is still stopped", and the base stop-reason text (`prompt-lifecycle.mdx:1236`) defined `cancelled` as the user's or Client's choice, which left a parent-cascaded child ambiguous.
- **Proposal:** a cascaded descendant must reach `idle` **with `stopReason: "cancelled"`**. Tier and gate are unchanged: exposing children is optional, so the row stays CAPABILITY `inferred:subagents`. The MUST is in the docs (prompt-lifecycle 1375/1485, applied to the child by `subagents.mdx:404` and `prompt-lifecycle.mdx:1243`).
  - Keep the race exception that ACP-SUBAGENT-016 uses: "A cancellation that arrives after the work ended does not change that work's outcome" (`subagents.mdx:406`). A descendant whose non-cancelled `idle` arrives within `quiet_period` of the parent's `session/cancel`, with a stop reason it could have reached on its own, is not judged.
  - A descendant whose latest state is `unknown` (`:405`) is not judged.
  - A later non-cancelled `idle` FAILs.
  - An `idle` with an omitted or `null` `stopReason` is a judgment call. `prompt-lifecycle.mdx:1216` lets an Agent omit a reason it cannot determine, but 1375 says MUST use `cancelled` when confirming cancellation. I recommend FAIL, matching ACP-CANCEL-001, which requires `stopReason: "cancelled"` for the prompted session.
- **Text and citation updates even if D1 is declined:**
  - Inline `subagents.mdx:405` -> `:409`, and `prompt-lifecycle.mdx:1448` -> `:1473` (handoff 3).
  - Drop "whether other descendants keep running is the Agent's choice" in favour of the target's "work in its latest `background` list is not covered ... The Agent MAY stop unlisted background activity".
  - Citation: `subagents.mdx:405,407` -> `:404,409,411`, and add `prompt-lifecycle.mdx:1243,1375,1485` if D1 is taken. The prompt-lifecycle researcher owns that file's other remaps: `218,220,1446,1448` -> `222,224,1471,1473`.
  - RFD: `docs/rfds/subagents.mdx:1119-1131,1482-1494 (Preview RFD)` -> `:1116-1132,1505-1517 (Completed RFD)`. The RFD adds at `:1124-1126`: "In v2, work in an affected session's latest `background` list is not cancelled by `session/cancel`."
- The row's inference that an unlisted running child is foreground work still holds: `prompt-lifecycle.mdx:222,224` say foreground work is not listed and a detached child is listed while it is not `idle`.

### ACP-SUBAGENT-204 (CAPABILITY `inferred:subagents`), text only

- **Old justification in the row:** the TCK holds child permission requests "as a Client must until the child reports `idle` with `stopReason: \"cancelled\"` (the docs; the Preview RFD and the prompt-lifecycle page let the Client answer ... earlier, and the TCK follows the docs)".
- **Target** `subagents.mdx:423` (`#pending-requests`, changed): "Even without `$/cancel_request`, the Client **MAY** answer a child's pending permission request with `cancelled` once that child reports `idle` with `stopReason: "cancelled"` and the Client knows the request belonged to the cancelled work. The idle update does not cancel permission requests for surviving background work." The base sentence "Before that, it leaves the request open" is gone, so the docs no longer require holding. Holding stays permitted.
- **Proposal:**
  - Reword to "as a Client may (it is never required to answer early)" and drop the docs-vs-RFD discrepancy remark.
  - The new second sentence supports the row's existing exception for requests whose `subject` names a listed background item.
  - No behaviour change.
- Citation: `subagents.mdx:405,417,419,421` -> `:404,421,423,425`. `docs/rfds/subagents.mdx:1264-1269 (Preview RFD)` -> `:1266-1271 (Completed RFD)`. `prompt-lifecycle.mdx:1452` -> `:1477` (the prompt-lifecycle researcher's).
- Code comment to fix in the same slice: `src/tck/v2/conformance/_child_cancel.py:42-43` says "the Client leaves a child's request open until the child reports its cancelled `idle` (`subagents.mdx:419`)". The docs no longer say that.

## Citation-only changes (rows)

Every `docs/rfds/subagents.mdx ... (Preview RFD)` becomes `(Completed RFD)` with the new line range. Prose that says "Preview RFD" or "the Preview RFD" about this RFD becomes "Completed RFD" or "the Completed RFD". Line numbers are target lines in `docs/protocol/v2/draft/subagents.mdx` unless another file is named. Lines in other docs (`prompt-lifecycle`, `session-setup`, `tool-calls`, `error`, `schema.mdx`) belong to their own units and are listed only where a handoff asked.

| Id | subagents.mdx old -> new (anchor) | RFD old -> new | Other notes |
|---|---|---|---|
| ACP-SUBAGENT-002 | 70,74 -> 70,74 (`#announcing-a-child-session`) | 647-649 -> 645-647 | The RFD now says v2 `session` content is baseline (`rfds:661-662`); no effect. |
| ACP-SUBAGENT-003 | 68,126 -> 68,128 (`#parents-and-nesting`) | 165-169 -> 165-169 | |
| ACP-SUBAGENT-004 | 80-84,126 -> 81-85,128 | 122-124,165-169 -> same | |
| ACP-SUBAGENT-005 | 68,126,482 -> 68,128,486 | 165-169 -> same | |
| ACP-SUBAGENT-006 | 106-113,218 -> 108-115,222 (`#working-directories`) | 298-308 -> 296-306 | |
| ACP-SUBAGENT-007 | (none) | 485-488 -> 483-486 | **D2.** RFD-only. Text says "Stated only by the Subagents RFD (Preview RFD ...)": change to Completed RFD and add "not restated in the docs". Tier cap holds. |
| ACP-SUBAGENT-008 | (none) | 485-489 -> 483-487 | **D2**, same as -007. |
| ACP-SUBAGENT-009 | 263 -> 267 (`#messages-from-a-parent-to-a-child`) | 466-475 -> 464-473 | **D2** (handoff 2). The docs still add only a SHOULD to link (`:267`), and `prompt-lifecycle.mdx:137-141` defines the fields with no agreement MUST. The MUST is at `rfds:470` ("When both views carry references, they **MUST** name each other"). The cap holds. |
| ACP-SUBAGENT-011 | 260,264 -> 264,268 | 667-690 -> 664-687 | |
| ACP-SUBAGENT-012 | 260,262,265 -> 264,266,269 | 667-676 -> 664-673 | |
| ACP-SUBAGENT-013 | (none) | 461-464 -> 459-462 | Text "the Preview RFD as a SHOULD" -> Completed. Stays ADVISORY. |
| ACP-SUBAGENT-014 | 250-252,378 -> 254-256,382 (`#configuration`) | 392-419 -> 390-417 | |
| ACP-SUBAGENT-201 | 330,350-352 -> 334,354-356 (`#work-state`) | 791-800 -> 788-797 | |
| ACP-SUBAGENT-016 | 330,363,365,373,378,386,398-402 -> 334,367,369,377,382,390,402-406 | 1113-1117,1133-1139 -> 1110-1114,1134-1140 | `:404` reworded (see -202). It still names the child's own idle `state_update` as the confirmation and adds "An already-idle child needs no additional idle update". The TCK cancels only a child last reported running, so no change. |
| ACP-SUBAGENT-017 | 398 -> 402 | 1113-1117 -> 1110-1114 | The text quotes "the Preview RFD: the per-child capability ..." -> Completed RFD (still at `rfds:1112-1114`). |
| ACP-SUBAGENT-018 | 369,376,379-380 -> 373,380,383-384 (`#restricted-methods`) | 1093-1096 -> 1090-1093 | **Add `docs/protocol/v2/draft/session-setup.mdx:498`** ("Agents **SHOULD** reject a `session/close` that names one with `-32602`"; session-setup handoff). `error.mdx:58` -> `:62` (error unit). The text "the Preview RFD leaves read-only operations their normal semantics" -> Completed RFD (still at `rfds:1085`). |
| ACP-SUBAGENT-019 | 376,380,425 -> 380,384,429 (`#closing-the-parent`) | 1093-1096 -> 1090-1093 | Optional: also cite `session-setup.mdx:498`. |
| ACP-SUBAGENT-203 | 427 -> 431 | (none) | The text "the Preview RFD does not state it" -> "the Completed RFD does not state it". Still true: the RFD's v2 pending-request note (`rfds:1266-1271`) does not mention close. `session-setup.mdx:476` -> `:477` is the session-setup unit's. |
| ACP-SUBAGENT-205 | 350-351 -> 354-355 | 799-800 -> 796-797 | |
| ACP-SUBAGENT-206 | 313,354 -> 317,358 | (none) | `prompt-lifecycle.mdx:1209` -> `:1216` (prompt-lifecycle unit). |
| ACP-SUBAGENT-207 | 313,354 -> 317,358 | (none) | Inline text `prompt-lifecycle.mdx:1209` -> `:1216` (handoff 3). Citation `1059,1209` -> `1068,1216`. |
| ACP-RESUME-002 | 462 -> 466 (`#what-the-client-keeps`); also the inline text `subagents.mdx:462` -> `:466` | 1047-1052 -> 1044-1049 | |
| ACP-RESUME-205 | 463-465,482 -> 467-469,486 | (none) | |
| ACP-RESUME-209 | 143,145,469,482,484 -> 147,149,473,486,488 | 962-972,1034-1042 -> 959-969,1031-1039 | |
| ACP-RESUME-222 | 488 -> 492 (`#replayed-child-history`) | (none) | |
| ACP-RESUME-223 | 463-465,486 -> 467-469,490 | 1249-1253 -> 1250-1254 | See the testability note on in-flight updates below. |
| ACP-RESUME-224 | 470 -> 474 (`#what-the-agent-sends`) | 1255-1261 -> 1256-1263 | The text "(the Preview RFD states it without a keyword; the docs govern)" -> Completed RFD. Target `:469` ("only a `subagent_update` after that parent's marker can establish the child's current `capabilities` or mirrored `state`") agrees with the row. |
| ACP-RESUME-225 | 70,462,469 -> 70,466,473 | (none) | |
| ACP-RESUME-226 | 463-465,480,482 -> 467-469,484,486 | (none) | |
| ACP-LIST-004 | 381 -> 385 | 1098-1100 -> 1095-1097 | |
| ACP-TOOLCANCEL-203 | 369,374 -> 373,378 | 1081-1084 -> 1078-1081 | Optional: add `subagents.mdx:411` ("To stop a listed item, the Client sends `terminal/cancel` or `tool_call/cancel` with the child's `sessionId` if the item advertises its own `capabilities.cancel`"). |
| ACP-TERMCANCEL-203 | 369,374 -> 373,378 | 1081-1084 -> 1078-1081 | Same optional addition of `:411`. |

### D2: rules stated only in the Completed RFD (ACP-SUBAGENT-007, -008, the MUST of -009)

- `rfds/subagents.mdx:483-487` at target: "When both IDs are known, they identify different sessions and the outer `params.sessionId` matches one of them."
- `rfds/subagents.mdx:470` at target: "When both views carry references, they **MUST** name each other".
- Neither `subagents.mdx`, `prompt-lifecycle.mdx:80-156`, nor the `SessionMessage` schema descriptions state these rules.
- The policy says a rule stated only in an RFD of any stage is capped below MANDATORY (`docs/requirements.md` "Tier cap for RFD-only rules"), and a Completed RFD is to be cited "only as secondary context" in favour of "the docs that absorbed them". Here the docs did not absorb these rules. The RFD's revision history records no removal of them. The RFD's new "Protocol implementation" section (`rfds:1305-1311`) only points at the guides ("the [v2 Subagents guide] for the v2 rules"), which can be read either way.
- **Recommendation:** keep the three rows as they are (CAPABILITY `inferred:subagents`), cite the Completed RFD as the sole source, and say in the text that the docs do not restate the rule. **Alternative:** remove them as rules the absorbing docs dropped. That would need the user's decision and the deletions described in `docs/requirements.md#lifecycle`.

## Ledger (`spec-tracker/maps/v2.toml`)

### Changed statement

- **`v2.toml:842` (unknown state).**
  - Target `subagents.mdx:364` (`#unknown-state`, changed): "it **MUST** report the `unknown` state: a `state_update` with `"state": "unknown"` on the child. It **SHOULD** mirror the state in the parent's `subagent_update`." At base the mirror was inside the MUST.
  - New statement: "... reports the `unknown` state as a `state_update` on the child's own stream (MUST) and SHOULD mirror it on the parent association, and not merely because the child has been quiet; it does not invent a final status ... (MUST NOT) ...".
  - Reason: still unobservable. Change the inline `subagents.mdx:365` -> `:369`.
  - Citation: `360,364-365` -> `364,368-369`; RFD `881-889` -> `878-886 (Completed RFD)`.
  - Discrepancy: `rfds:885` still says "V2 mirrors this snapshot on the parent association as well" with no keyword. The docs govern (SHOULD).
- **`v2.toml:852` (late response).**
  - Target `subagents.mdx:424` (`#pending-requests`, changed): "The Agent **SHOULD NOT** use it to restart cancelled or abandoned work, and **MUST NOT** use it to permit a new task for the same child." At base both halves were MUST NOT. The RFD matches at `rfds:1199-1201`; its revision history (`rfds:1719`) explains that the session-wide cancellation rules say SHOULD.
  - New statement: "A late response still resolves its original request; the Agent does not use it to restart cancelled or otherwise abandoned work (SHOULD NOT), and does not use it to permit a new task for the same child (MUST NOT)."
  - Reason: unchanged and still valid. The parent can give a child more work at any time (`:132,407`), so a child that runs again after a late answer cannot be attributed to that answer.
  - "A request MUST NOT get more than one response" binds the responder, which is the Client, so it is not ledgered.
  - Citation: `420` -> `424`; RFD `1198-1200` -> `1199-1201 (Completed RFD)`.

### Reason fixes (citation remapped as well)

- **`v2.toml:917` (fork remap).**
  - The reason says "gated on `sessionCapabilities.fork`". That is v1's name; v2's is `capabilities.session.fork` (used 10 times in `src/tck/v2/requirements.py`, 0 times for the v1 name). Fix it.
  - The doc's fork link now targets the new `session-fork.mdx` page (`:438`).
  - Citation: `436-438` -> `440-442` (`#forking-the-parent-unstable`).
  - The entry is still "Deferred" and names a real blocker (a fork-and-resume step). That is acceptable.
- **`v2.toml:857` (replay does not reissue requests).**
  - The reason says "a newly issued live request, which the RFD allows". The docs now state it: `:492` "A new request for a child is live." Cite the docs in the reason.
  - Citation: `488` -> `492`; RFD `1038-1040` -> `1035-1037 (Completed RFD)`.
- **`v2.toml:902` (parent cancel does not resolve a surviving child's requests).**
  - The reason rests on "The Agent decides which other descendants keep running (`subagents.mdx:405`)". The target drops that sentence. Reword to: the Agent can cancel delegated work at any time (`:402`), and MAY stop unlisted background activity (`:409`), and then cancels that work's requests (`:421`). It is still not observable as a violation.
  - Citation: `418` -> `422`.

### Citation-only (with `(Completed RFD)` relabel where an RFD is cited)

| Entry (statement start) | subagents.mdx old -> new | RFD old -> new |
|---|---|---|
| `:207` entity-ID reuse | (prompt-lifecycle:70, other unit) | 439-441 -> 437-439 |
| `:756` session references in new content | (tool-calls, other unit) | 655-657,659-661 -> 653-655,657-659. The reason's "(the Preview RFD states MUST NOT guess)" -> Completed RFD. |
| `:812` child directory differs (MUST) / SHOULD NOT share | 239-240 -> 243-244 | 322-326 -> 320-324 |
| `:817` narrowest dirs / current dirs after reconnect | 241,473 -> 245,477 | 381-382,387-390 -> 379-380,385-388 |
| `:822` no guessed parentage | 134,484 -> 136,488 | 198-199,976-977 -> 196-197,973-974 |
| `:827` no moving interactions / use child ID | 135-136,413 -> 137-138,417 | 203-206 -> 201-204 |
| `:832` events sent automatically | 143 -> 147 | 223-226 -> 221-224 |
| `:837` report each side only when observed | (prompt-lifecycle 137-139, other unit) | 584-585 -> 582-583 |
| `:847` close stops descendants | 425,428 -> 429,432; inline `:427` -> `:431` | 1161-1165 -> 1162-1166 |
| `:862` replayed message participants | 485 -> 489; inline `:485` -> `:489`. Optional: also cite `:73`, whose new exception backs the reason. | 979-986 -> 976-983 |
| `:867` no invented outcomes | 472 -> 476 | 1063-1067 -> 1060-1064 |
| `:872` no circumventing parent restrictions | 139 -> 141 | (none) |
| `:877` child configuration SHOULD | 248,474 -> 252,478 | (none) |
| `:882` outgoing view SHOULD | 263 -> 267 | (none) |
| `:887` no assumed sender | 265 -> 269 | (none) |
| `:892` ignore cancel without `cancel` | 380 -> 384; inline `:398` -> `:402` | (none) |
| `:897` report cancelled when observed | 401,403 -> 405,407; inline `:130` -> `:132` | (none) |
| `:907` resume SHOULDs | 470,480,487 -> 474,484,491 | (none) |
| `:912` cost includes descendants | 494-496 -> 498-500; inline `:494` -> `:498` | (none) |
| `:922` no outgoing view for a failed send | (none) | 586-588 -> 584-586 |
| `:927` supply references once known | (none) | 471-472 -> 469-470 |
| `:932` retain child data where practical | (none) | 995-996 -> 992-993 |
| `:809` group header comment | "Preview RFD" -> "Completed RFD" | |

No ledger reason rests on a TCK choice. `:917` is properly marked Deferred.

## New

### New deliberate non-requirement (1)

- **citation:** `docs/protocol/v2/draft/subagents.mdx:143; schema/v2/schema.unstable.json#/$defs/MessageMcpRequest/properties/sessionId @ <pin>` (`#what-the-agent-exposes`; the RFD link there is `rfds/mcp-over-acp`, Draft, and is not needed).
- **statement:** "For an unstable `mcp/message` request that serves a child's work, the Agent SHOULD send the child's `sessionId` when it knows the request is for the child's work, and MUST NOT send another session's ID in its place."
- **reason:** "Unobservable: which session's work caused an `mcp/message` request is internal to the agent, so a request with no `sessionId`, or with the parent's, cannot be told from one that really serves the parent. A `sessionId` naming a child not yet announced is judged by ACP-SUBAGENT-001."
- This reason rests on unobservability, not on the TCK lacking an `acp` MCP server.
- The schema description states the same rule for any session (no other session's ID, SHOULD include). No other v2 impact report proposes coverage for `MessageMcpRequest.sessionId`/`toolCallId` attribution (beta.4 #2988). That general case belongs to whoever owns MCP-over-ACP (open question).

### New rows: none

The only new agent-side MUST in the doc is the `mcp/message` announcement bullet (`:77`). It is folded into ACP-SUBAGENT-001.

## Full-audit coverage check (agent-side rules at target -> where covered)

- **Announcement and identity:** `:68-79` -> 001, 002, 003-005, ACP-STATE-207 (background list), RESUME-209/225. `:82-84` -> 004. `:128` -> 003-005.
- **What the Agent exposes and context:** `:136-138` -> ledger 822, 827. `:141` -> ledger 872. `:143` -> new ledger. `:147` -> ledger 832. `:200` -> ledger 207. `:202` -> 001.
- **Directories and configuration:** `:222` -> 006. `:243-246` -> ledger 812, 817. `:252` -> ledger 877. `:256` -> 014.
- **Messages:** `:266` -> 012. `:267` -> ledger 882. `:268` -> 011. `:269` -> ledger 887.
- **Work state:** `:317` -> 206/207. `:334` -> 201. `:355` -> 205. `:364-369` -> ledger 842.
- **Restricted methods:** `:384` -> 018, 019, ledger 892. `:385` -> LIST-004.
- **Cancellation:** `:390-411` -> 016, 017, 202, TOOLCANCEL/TERMCANCEL-203, ledger 897.
- **Pending requests:** `:417` -> ledger 827. `:421` -> 204. `:422` -> ledger 902. `:424` -> ledger 852. `:425` -> 204.
- **Closing:** `:429` -> ledger 847. `:431` -> 203.
- **Fork:** `:440-444` -> ledger 917. "The fork starts with no background work" (`:444`) has no row; see Open questions.
- **Resuming:** `:468-469` -> RESUME-223/224. `:473` -> RESUME-209/225. `:474` -> RESUME-224, ledger 907. `:476` -> ledger 867. `:477` -> ledger 817. `:478` -> ledger 877.
- **Replayed child history:** `:484` -> ledger 907. `:486` -> RESUME-209/226, 005. `:488` -> ledger 822, RESUME-209. `:489` -> ledger 862. `:490` -> RESUME-223. `:491` -> ledger 907. `:492` -> ledger 857, RESUME-222.
- **Usage:** `:498` -> ledger 912.
- **Not requirements (Client rules or descriptive, no ledger needed):**
  - Client MUSTs at `:10-15, 147, 216, 254, 366, 369, 373, 379, 429, 438, 448, 454, 458, 461, 478, 489, 501`.
  - `title` "in plain text" and `description` "may contain Markdown" (`:88-95`) carry no keyword and are not observable.
  - `:214` adds `plan_removed` to the context table.
  - `:358` "A failure ... is `idle` with `stopReason: "error"`" restates the general Failures rule for children; whether a failure happened is not observable.

## Test impact

- **D1 (ACP-SUBAGENT-202):**
  - `src/tck/v2/conformance/_child_cancel.py` (`_judge_cascade`, `cascade_targets` and `_idle`): judge each cascaded descendant's own idle `stopReason`, with a race window of `quiet_period` after the parent's `session/cancel` and an `unknown` skip.
  - `test_parent_stop_reaches_the_children_it_waits_on` in `test_subagent_controls.py:150-170`: update the assertion and docstring.
  - Fixtures: the conforming `tests/fixtures/agents/v2/cancellable_subagent.py` already stops children with `"cancelled"` (`_stop_child` default, line 110), so it stays green. Add a violator, for example a cascaded child that ends `end_turn` well after the cancel, plus its expectation in `tests/v2/cli/_expectations.py` and `tests/v2/cli/subagents/test_subagent_controls.py`.
  - README "What is covered" may mention the cascade.
- **ACP-SUBAGENT-204:** text and docstrings only (`_child_cancel.py:40-47`, `test_subagent_controls.py:176-184`). No behaviour change.
- **Relabel in failure messages:** `src/tck/v2/conformance/_helpers.py:1051,1058,1080` say "(Preview RFD)" for -007, -008 and -009. Change them to "(Completed RFD)", or delete them if D2 removes the rows. `docs/requirements.md` requires the label in failure messages too.
- **Stale inline `subagents.mdx:<line>` references in v2 code, tests and fixtures:** these are prose, not checked by `test_registry.py`. Remap them with the table above:
  - code and tests: `_child_cancel.py` (13), `_helpers.py` (15), `test_subagent_controls.py` (11), `test_subagents.py` (6), `test_session_capabilities.py` (2), `tests/v2/cli/subagents/test_subagent_controls.py` (3), `tests/v2/test_run_prompt.py` (3);
  - about 20 fixture docstrings under `tests/fixtures/agents/v2/` (one or two each).
  - Base -> target is +2 for base lines 87-139 and +4 for base lines 141 and later. Lines 70-86 need the small table above.
- **`docs/requirements.md`:** it uses "the subagents RFD's rules (`inferred:subagents`)" as the example of an RFD-only MUST. That stays accurate for -007/-008/-009 if D2 keeps them. If they are removed, the example needs rewording.
- **CLI id sets:** no changes unless D2 removes rows.

## Testability notes

- **ACP-RESUME-223 and in-flight live updates.**
  - Target `subagents.mdx:468`: "A child's `state_update` is never replayed. If the root was already active, a live update the Agent sent before receiving the request can still be in flight."
  - `session-setup.mdx:416`: "After receiving the resume request, the Agent holds live updates and requests for each announced child".
  - The TCK resumes a session that is already active on the same connection. Its test drains a quiet period first and judges from the agent's first message naming the resumed session (`test_session_capabilities.py:1005-1016`), which approximates "after receiving the request".
  - A residual false-FAIL window remains. A background child's live `state_update` sent after a live root update, but before the agent read the request, would precede the child's `replay_complete`.
  - Narrow, and the session-setup unit judged the row still supported, so this is no change today. A follow-up could exclude child `state_update`s that arrive before any replay-exchange message (the first replayed update or the first `subagent_update`).
- **Late-response rule (`:424`):** stays ledgered. Neither half has a wire signal that attributes later work to the late answer.

## Discrepancies

- `rfds/subagents.mdx:885` says v2 "mirrors" the unknown snapshot on the parent with no keyword. The docs say SHOULD (`subagents.mdx:364`). The docs govern; no row is affected (ledger 842).
- The ledger's fork entry names v1's `sessionCapabilities.fork` in a v2 reason (`v2.toml:919`). This is a TCK-side error, not an upstream one.
- `rfds/subagents.mdx:1174-1184` (pending requests, Client cleanup on idle) is now explicitly v1-only (`:1170-1171`). The v2 docs moved cleanup to the Agent (`subagents.mdx:421`). There is no conflict; just do not cite `rfds:1174-1184` for v2.

## Open questions

- **MCP-over-ACP attribution in general:** `MessageMcpRequest.sessionId`/`toolCallId` SHOULD/MUST NOT, plus `toolCallId` "MUST NOT send it without `sessionId`" and "SHOULD report the tool call before it sends the request" in the schema descriptions. Not owned by any v2 unit report I found. Route to whoever owns MCP-over-ACP (session-setup or error).
- **Fork:** "The fork starts with no background work" (`subagents.mdx:444`) and child-tree copy rules overlap the new `session-fork.mdx`. Check that the session-fork researcher covers or ledgers them, alongside ledger 917.
- **ACP-SUBAGENT-203:** the text explains that elicitations are not exercised because the TCK advertises no elicitation capability. This is coverage prose in a row, not a ledger reason, so it is not a policy violation. A future TCK elicitation capability would let the row exercise it.
