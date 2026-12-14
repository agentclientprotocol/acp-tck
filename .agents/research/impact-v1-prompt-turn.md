# Impact: v1 `docs/protocol/v1/draft/prompt-turn.mdx` (core sections), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target), base
`3ea94133bb4e7cfdb1105df75660ff83e66acf62` (diff, base text). Read the whole target doc,
`session-fork.mdx` (only the cursor/fork rules), target `schema/v1/schema.unstable.json` defs listed below, the
subagents RFD view-link passages. acp-tck @ `e44fea0` (registry, ledger, tests, fixtures). SDKs not consulted:
no rule here relies on runtime behaviour the spec leaves implicit.
**Confidence:** high. All changes are mechanical (line shifts, keyword capitals, stabilization labels, one moved
paragraph); every cited line was checked at base and at target.

## Answer

Commits touching the doc in range: `ccbce156` (malformed-value text removed), `fc697836` (keyword capitals),
`7ecbed4f` (no "v1" in prose), `2d1a6e3f`/`9d44c77a` (plan operations, subagents stable), `13c0c31e`/`3aceb476`
(fork text moved to `session-fork.mdx`), `b3ee63f3` (cursor `rewind` capability).

Line map: every hunk before line 629 keeps its line count, so lines 1-628 are unchanged. Lines 629-681 net 0. Base
lines >= 702 move **-19** at target (fork paragraph 682-701 collapsed to one line).

Counts over every row/ledger entry that cites this doc (31 citations):

| Category | Count | Ids |
|---|---|---|
| unchanged | 17 rows + 4 ledger | PROMPT-002 (and 003/004, which don't cite this doc), LOAD-002, CLIENTCAP-004,005,008,009, SUBAGENT-009,011,012,013, SUGGEST-001..004, CURSOR-002, CURSOR-004; ledger :411, :413, :46-48, :115-118, and :102-104 (prompt-turn part) |
| citation-only | 5 rows + 2 ledger | PROMPT-001, CANCEL-001, CANCEL-002, CLOSE-002, CURSOR-001; ledger :705-709, :736 |
| changed text (tier/gate unchanged) | 3 rows | CLIENTCAP-006, CLIENTCAP-007 (drop "Unstable feature"), CURSOR-003 (fork text moved; omitted `cursorId` no longer means "whole session") |
| removed | 0 | the removed "malformed `capabilities`" sentence backed no row or ledger entry |
| new rows | 0 in this unit | one candidate handed to the rewind researcher (below) |
| new deliberate non-requirements | 2 | notices MUST/MUST NOT (keyword sweep), compaction summary SHOULDs (keyword sweep) |

Decisions for the user:

1. Accept the two new ledger entries (N1, N2) that the keyword sweep created (lowercase "must"/"should" became
   **MUST**/**SHOULD**), or route them as rows. I recommend ledger: neither is machine-judgeable.
2. CURSOR-003 wording: drop "(a whole-session fork)". Coordinate with unit 11 (session-fork), which owns the new
   fork semantics.
3. No retier. No rule here moved from RFD-only into the docs.

## Unchanged

Line numbers identical at target and the cited text still states the rule. Only the `@` pin moves.

| Id | Cited prompt-turn lines | Note |
|---|---|---|
| ACP-PROMPT-002 | (none; schema `SessionNotification`) | `SessionNotification` def identical; `SessionUpdate` gains `session_rewound` (schema-only), so re-vendoring alone makes it valid. No text change. |
| ACP-PROMPT-003, -004 | (none) | Don't depend on this doc. |
| ACP-LOAD-002 | 40 | Line 40 unchanged. |
| ACP-CLIENTCAP-004 | 300-303 | Unchanged. Line 305 fallback is now "**MAY**" (pure MAY, no row). |
| ACP-CLIENTCAP-005 | 429-434 | Unchanged. Line 436 fallback is now "**MAY**". |
| ACP-CLIENTCAP-008 | 35, 364 | Unchanged; still "**Draft only.**" and "(unstable)". |
| ACP-CLIENTCAP-009 | 36, 584-589 | Unchanged; still "**Draft only.**". The new `rewind` cursor capability does not affect the gate. |
| ACP-SUBAGENT-009 | 98-102 | Text now reads "Clients **MUST NOT** link views by equal IDs alone" (line 101-102, was lowercase). That's a client rule; the row's "the draft docs add that views are not linked by equal IDs alone" stays accurate. The MUST "they name each other" is still only in the RFD (`docs/rfds/subagents.mdx:469-470` at target, now **Completed RFD**), and `subagents.mdx:286` is still only a SHOULD, so the CAPABILITY cap stays. RFD line/label refresh: unit 13 (base 466-475 -> target 464-473). |
| ACP-SUBAGENT-011 | 108-113 | Unchanged. |
| ACP-SUBAGENT-012 | 108-113, 115-118 | Unchanged. |
| ACP-SUBAGENT-013 | 48-52 | Unchanged; line 50 "Include them on the first `session_message` when available" still carries no keyword, so the row's "without an RFC keyword" stays true. |
| ACP-SUGGEST-001 | 398-405 | Unchanged. Line 407 dropped "for example one with a block it cannot parse" (client rule, `ccbce156`). |
| ACP-SUGGEST-002 | 402 | Unchanged. |
| ACP-SUGGEST-003 | 409, 412 | Unchanged. |
| ACP-SUGGEST-004 | 425 | SHOULD NOT unchanged; second sentence "the Agent may send" became "**MAY**" (no effect). |
| ACP-CURSOR-002 | 652-654, 656-657, 674 | Line 656 reworded "v1 message IDs are optional" -> "Message IDs are optional" (`7ecbed4f`, editorial). Rule and line numbers unchanged. |
| ACP-CURSOR-004 | (none; session-setup only) | Not affected here. |
| Ledger `prompt-turn.mdx:411` | 411 | Unchanged. |
| Ledger `prompt-turn.mdx:413` | 413 | Unchanged. |
| Ledger `subagents.mdx:210; prompt-turn.mdx:46-48; ...` | 46-48 | prompt-turn part unchanged (subagents/RFD parts: unit 13). |
| Ledger `subagents.mdx:287; prompt-turn.mdx:115-118` | 115-118 | prompt-turn part unchanged. |
| Ledger `prompt-turn.mdx:102-104; docs/rfds/subagents.mdx:584-585 (Preview RFD)` | 102-104 | prompt-turn lines unchanged. Line 103 now says "Clients **MUST NOT** synthesize an incoming entry" (client-side); the agent-side "does not manufacture" in the statement comes from the RFD, which still says it at target `docs/rfds/subagents.mdx:582-583` (now **Completed RFD**). Line and label refresh: unit 13. |

## Citation-only changes

| Id | Old citation (base) | New citation (target) | Deciding text at target |
|---|---|---|---|
| ACP-PROMPT-001 | `prompt-turn.mdx:740` | `prompt-turn.mdx:721,798` | 721: "the Agent **MUST** respond to the original `session/prompt` request with a `StopReason`". 798 (was lowercase "must" at base 817): "When an Agent stops a turn, it **MUST** specify the corresponding `StopReason`". Adding 798 is optional: the MUST at 721 already backs the row. Tier stays MANDATORY. Other citations (schema, initialization, content) belong to other units. |
| ACP-CANCEL-001 | `prompt-turn.mdx:855,862` | `prompt-turn.mdx:836,843` | 836 "the Agent **MUST** respond ... with the `cancelled` stop reason"; 843 "Agents **MUST** catch these errors". (Schema `StopReason` `cancelled` description now also says "Agents MUST catch", was "should": consistent with the docs.) |
| ACP-CANCEL-002 | `prompt-turn.mdx:40,866` | `prompt-turn.mdx:40,847` | 847 "it **MUST** ensure that it does so before responding to the `session/prompt` request". |
| ACP-CLOSE-002 | `... -> prompt-turn.mdx:855,862,866` | `... -> prompt-turn.mdx:836,843,847` | as above (the session-setup half is unit 5's). |
| ACP-CURSOR-001 | `prompt-turn.mdx:617,619,622-624,707-708` | `prompt-turn.mdx:617,619,622-624,688-689` | 688-689 "The Agent can stop accepting a cursor at any time. It **SHOULD** then send a `cursor_update` that clears the cursor's `capabilities`". 617/619/622-624 unchanged. |
| Ledger (cursor retention) | `prompt-turn.mdx:705-709` | `prompt-turn.mdx:686-690` | Same text. The reason still holds. Unit 11 owns the new SHOULD in `session-fork.mdx:115` (end-of-turn cursor), which touches this entry's "positive fork" remark. |
| Ledger (descendant cost) | `subagents.mdx:544; prompt-turn.mdx:736` | `...; prompt-turn.mdx:717` | 717 "its `cost` includes the costs of its descendants". subagents.mdx line: unit 13. |

## Changed text (tier and gate unchanged)

**ACP-CLIENTCAP-006** (MANDATORY). Cited lines 25-26 keep their numbers. Base: "`plan_update` | **Draft only.** A
content update for a plan ... Requires the Client's `plan` capability." Target `prompt-turn.mdx:25`: "`plan_update`
| Replaces an [identified plan] ... Requires the Client's `plan` capability." (`:26` the same for `plan_removed`).
Plan operations are stable (`2d1a6e3f`). Row text: remove "Unstable feature:" and keep "an agent that does not
implement plan operations never sends these and passes vacuously". The gate rule is unchanged. Unit 7 confirms the
agent-plan citations.

**ACP-CLIENTCAP-007** (MANDATORY). Cited lines 19-21 and 44 keep their numbers. Target `prompt-turn.mdx:19-21` drop
"**Draft only.**". Each row still says "Requires the Client's `subagents` capability". `:42` heading lost "(unstable)".
`:44` "the Agent **MAY** report" (was "may"). Subagents are stable (`9d44c77a`). Row text: remove "Unstable feature:".
The rest stands. The MANDATORY basis is still `prompt-turn.mdx:19-21` (plus subagents/initialization, units 13/3), so
the example in `docs/requirements.md:57` (pinned `@ 3961af94`) stays valid.

**ACP-CURSOR-003** (CAPABILITY `agentCapabilities.sessionCapabilities.fork`).
- Base citation `prompt-turn.mdx:676-680,698-701`. The text at 698-701 ("`cursorId` is optional. Omitted and `null`
  are equivalent and fork the whole session...") is gone from prompt-turn. Target `prompt-turn.mdx:682`: "`session/fork`
  is the first method that accepts a cursor. See [Forking at a cursor](/protocol/v1/draft/session-fork#forking-at-a-cursor)."
- The agent rule the row tests is unchanged at `prompt-turn.mdx:680`: "The Agent **MUST** reject the request with
  `-32602` (Invalid params) when it did not issue the `cursorId` for that session ... It **MUST NOT** act at a
  different position, and it **MUST NOT** handle the request as if the `cursorId` had been omitted." The new page
  repeats it at `session-fork.mdx:128` ("An invalid `cursorId` gets `-32602`").
- What an omitted `cursorId` means changed. Before, it meant a whole-session fork. Now `session-fork.mdx:108`
  ("`cursorId` is optional. Omitted and `null` are equivalent.") and `:122` ("Without a `cursorId`, the Agent chooses
  the position to fork at. It **MUST NOT** reject the request only because it has no `cursorId`, and it **SHOULD**
  fork at the latest position it can."). The schema matches: `ForkSessionRequest/properties/cursorId` at target drops
  "fork the whole session" and "does not fall back to forking the whole session".
- Proposed citation: `docs/protocol/v1/draft/prompt-turn.mdx:676-680,682; docs/protocol/v1/draft/session-fork.mdx:108,122,128; schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId`.
- Proposed text change: "...and does not treat the request as if `cursorId` had been omitted (a whole-session fork)"
  -> "...and does not treat the request as if `cursorId` had been omitted (where the agent picks the fork position
  itself)". The test assertion (`-32602` only) is unchanged.
- Unit 11 owns the final wording.

## Removed

None. `ccbce156` removed "A malformed `capabilities` value is treated as omitted." (base `prompt-turn.mdx:629-630`).
- No row or ledger entry cites those lines.
- `test_cursors.py` never parses or judges cursor `capabilities` (only `anchor`/`cursorId`).
- The sentence described receiver leniency. It never permitted a sender to send a malformed value. The commit message
  says so: tolerant deserialization "is SDK leniency ... not protocol behavior".
- The same commit dropped "A Client skips an entry it cannot parse" from `PromptSuggestionsUpdate.suggestions` and
  "for example one with a block it cannot parse" from `prompt-turn.mdx:407`. Both are client-side; no row is affected.
- The schema still marks `CursorUpdate.capabilities` and the `CursorCapabilities` members
  `x-deserialize-default-on-error`.
- The v1 validator does not honour that marker (no hit for `default-on-error` in `src/tck/v1`), so a malformed value
  fails schema validation as before. That fits the docs better now than at base.

## New (rows)

None owned by this unit. Handed off (the rewind researcher covers the rewind surface):

- **Candidate (rewind unit):** `session/rewind` with a `cursorId` the agent did not issue, or one whose cursor lacks
  `capabilities.rewind`, is rejected with `-32602`.
  - Docs basis: `prompt-turn.mdx:634` (new table row: "`rewind` | [`session/rewind`](/rfds/session-rewind) accepts
    the cursor in its `cursorId`") with the general MUST at `prompt-turn.mdx:680`.
  - Schema: `RewindSessionRequest/properties/cursorId`.
  - The method itself is defined only by the Draft RFD (`docs/rfds/session-rewind`, Draft group in `docs/docs.json`).
  - There is no agent capability (schema `RewindSessionRequest`: "This method has no Agent capability. An Agent that
    supports it advertises `capabilities.rewind` on its cursors"), so the gate would be `inferred:<rewind>`: the agent
    announced a cursor with `rewind`. It would be CAPABILITY, not MANDATORY. An agent without rewind may answer
    `-32601`.
  - Whether a Draft-RFD-only method deserves a row is the rewind unit's call.

## New deliberate non-requirements (proposed ledger entries, `# --- prompt-turn.mdx ---`)

**N1. Notices (keyword sweep `fc697836`; base had lowercase "must"/"must not").**
- citation: `docs/protocol/v1/draft/prompt-turn.mdx:342-346 @ 6cfd016a...`
- statement: "Agents behave as though a notice may not have been received, displayed, or seen (MUST), and a notice
  does not carry information required for protocol correctness, authorization, user action, task completion, or
  fatal-error reporting (MUST NOT)."
- reason: "Not observable: whether the agent relies on a notice being seen is internal (there is no acknowledgement
  to withhold), and whether a notice's text is information 'required' for correctness, authorization, user action,
  task completion or fatal-error reporting is a semantic judgement no client can make mechanically. The capability
  gate is judged by ACP-CLIENTCAP-004."

**N2. Compaction summary (keyword sweep; base had lowercase "should").**
- citation: `docs/protocol/v1/draft/prompt-turn.mdx:558-563 @ 6cfd016a...`
- statement: "A compaction summary faithfully represents the retained, user-displayable summary without internal
  prompt framing or hidden instructions (SHOULD), and Agents omit it when no unencrypted summary is available or when
  disclosure would reveal context that was not otherwise user-visible (SHOULD)."
- reason: "Not observable: fidelity to the retained context, hidden framing, encryption and prior visibility are all
  internal to the agent; a client sees only the summary text and cannot compare it with what was retained."

No other new agent-side MUST/SHOULD appeared in a hunk. The remaining capitalizations are MAYs (`:44`, `:305`, `:358`,
`:425`, `:436`, `:489`) or client rules (`:101-103`).

## Test impact

- **Registry** (`src/tck/v1/requirements.py`):
  - citation edits for PROMPT-001, CANCEL-001, CANCEL-002, CLOSE-002, CURSOR-001;
  - text edits for CLIENTCAP-006, CLIENTCAP-007 ("Unstable feature" prose);
  - text and citation for CURSOR-003.
  - No tier, gate or id changes, so the CLI id sets and verdict expectations are unchanged.
- **Ledger** (`spec-tracker/maps/v1.toml`):
  - re-cite `:705-709` -> `:686-690` and `:736` -> `:717`;
  - add N1 and N2;
  - pin bump on the rest.
- **Code comments that cite base lines** (permanent upstream citations; update for accuracy):
  - `prompt-turn.mdx:851` -> `:832` ("The Client **MUST** respond to all pending `session/request_permission`
    requests with the `cancelled` outcome") in `src/tck/v1/conformance/_helpers.py:448,568,580`,
    `tests/v1/test_run_prompt.py:334`, `tests/fixtures/agents/v1/perm_only_reject_always.py:5`,
    `docs/mock-client.md:80` (the v1 half);
  - heading "Session-directed messages (unstable)" -> "Session-directed messages" in
    `src/tck/v1/conformance/_helpers.py:1190,1269`.
  - Still correct: `test_cursors.py:46` (636-645), `test_prompt_suggestions.py:39` (404),
    `tests/fixtures/agents/v1/asks_permission.py:3` (140-151), `_helpers.py:254` (40).
- **Fixtures:** the `tests/fixtures/agents/v1/fork_ignores_cursor_id.py` docstring says the fixture forks "the whole
  session ... as if `cursorId` had been omitted". That is still a CURSOR-003 violation (the agent MUST reject); the
  wording is merely dated. No behaviour change.
- **Tests:** no assertion changes. `test_cursors.py` CURSOR-003 messages don't mention "whole session".
- **README:** `README.md:298` "Subagents (unstable)" is stale, but the subagents unit (13) owns it.
- **Schema re-vendor:** `SessionUpdate` gains `session_rewound` and `ClientSessionCapabilities` gains `rewind`. After
  re-vendoring, PROMPT-002 validation accepts `session_rewound`. Before re-vendoring, an agent sending it would fail
  PROMPT-002.

## Discrepancies

- **Doc vs schema, variant list:** `prompt-turn.mdx:38` says the table at 14-36 "is the complete set of variants
  defined in the current draft `SessionUpdate` schema". The target schema's `SessionUpdate` also has
  `session_rewound` (added by `b3ee63f3`), which the table omits. Its client gate (`clientCapabilities.session.rewind`,
  schema `ClientSessionCapabilities/properties/rewind`: "Supplying `{}` means the Client handles `session_rewound`")
  is likewise absent from prompt-turn. This is an upstream doc gap. Flag it to the rewind researcher: a
  CLIENTCAP-style "MUST NOT send `session_rewound` unless advertised" would rest on the schema plus the Draft RFD only.
- **Cursor `rewind` capability:** defined in the docs (`prompt-turn.mdx:634`) but links to a Draft RFD for the method
  (`/rfds/session-rewind`); no draft docs page defines `session/rewind`.
- **Schema keeps leniency markers the docs dropped:** `x-deserialize-default-on-error` remains on
  `CursorUpdate.capabilities` and `CursorCapabilities.fork`/`rewind`, while the prose no longer promises tolerance.
  Intentional upstream (`ccbce156`: markers are SDK behaviour). No TCK effect.

## Open questions

- Unit 11 (session-fork): the final CURSOR-003 wording, and whether `session-fork.mdx:115` (agents that advertise
  `fork` **SHOULD** announce an end-of-session cursor before the `session/prompt` response) and `:122` (**MUST NOT**
  reject a fork only for lacking `cursorId`; **SHOULD** fork at latest position) become rows. Both are observable.
- Rewind researcher: the `session/rewind` `-32602` candidate and the `session_rewound` client gate (see Discrepancies).
- Unit 13 (subagents): refresh the RFD lines and the `(Completed RFD)` label in SUBAGENT-009 (RFD 464-473) and in the
  `:102-104` ledger entry (RFD 582-583).
- Pre-existing gaps, outside this diff (unchanged agent rules with no row and no ledger entry), for a future full
  audit, not this update:
  - notices **SHOULD NOT** be in replay (`:355-357`);
  - `compactionId` **MUST NOT** be reused (`:463-465`);
  - **MUST** report a terminal compaction status (`:482`);
  - pre-existing cursor rule: a cursor that lacks the method's capability gets `-32602` (`:680`; CURSOR-003 probes
    only unissued IDs).
