# Impact: v2 `docs/protocol/v2/draft/session-fork.mdx` (new page), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`
@ 6cfd016aa671d049c7ae35a0354f09b68168050c (target, = HEAD) and 3ea94133 (base), read with `git show` (not pulled).
acp-tck working tree: `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`,
`src/tck/v2/conformance/test_session_capabilities.py`, `src/tck/v2/conformance/test_cursors.py`,
`tests/fixtures/agents/v2/_base.py`, `_cursors.py`. `impact-v1-session-fork.md` and `impact-v2-prompt-lifecycle.md`
read for id alignment and ownership only; nothing below is copied from v1. Reference SDKs not consulted: every rule
is stated in the docs or schema.
**Confidence:** high on classification and citations; medium on the design choices flagged as decisions.

## Answer

`session/fork` is still **unstable** in v2 at the target: `session-fork.mdx:8` ("`session/fork` is unstable"),
`initialization.mdx:370-374` ("**Unstable.**"), it is only in `schema/v2/meta.unstable.json:16` and
`schema.unstable.json` (not in `meta.json`/`schema.json`), and every `Fork*`/`SessionForkCapabilities` `$def` is
marked UNSTABLE. The gate is unchanged: `capabilities.session.fork` (`SessionCapabilities/properties/fork`;
`session-fork.mdx:41,63`). The page is a move plus new rules: the fork-at-cursor text left `prompt-lifecycle.mdx`
(base 1001-1020, now one pointer at 1025), and PR #3084 added the "fork without a cursor" rules and the end-of-session
cursor SHOULD.

| Category | Count | Items |
|---|---|---|
| unchanged | 3 | ACP-FORK-205, ACP-FORK-206, ledger `session-setup.mdx:50` (copied work not live) |
| citation-only | 5 | ACP-FORK-201, -202 (Draft RFD -> docs), -203, -204, ledger `subagents.mdx:436-438` |
| changed text | 2 | ACP-CURSOR-003 (stale "whole-session fork"), ledger `prompt-lifecycle.mdx:999,1001-1002` (stale reason) |
| removed | 0 | (spec sentence "omitted `cursorId` forks the whole session" is gone; only CURSOR-003's wording relied on it) |
| new rows | 1 (+2 optional extensions) | ACP-FORK-207 (ADVISORY end cursor); FORK-201 `cursorId: null` probe; SUBAGENT-018 child-fork probe |
| new non-requirements | 3 (+1 merge) | NL1 source unchanged, NL3 no cursor inheritance, NL4 latest position; NL2 merged into the existing cursor-acceptance entry |

`-32002` for a fork of an unknown session: **already covered** by ACP-FORK-203 (CAPABILITY), and the
not-active-but-existing half by ACP-FORK-204. Only their citations move.

**Decisions for the user**

1. Accept new **ACP-FORK-207** (ADVISORY, end-of-session fork cursor). It needs a fixture change (the cursor mixin
   must announce an `after` cursor before idle and at the end of a replay). Id alignment: v1's report proposes the
   same rule as provisional ACP-FORK-005. Rule B may call for one shared id. That is the id-alignment step's call.
2. Extend **ACP-FORK-201** with a second probe that sends `cursorId: null` (same rule: `session-fork.mdx:115,129`)? v1
   proposes both variants in its FORK-001.
3. **ACP-FORK-202**: swap `docs/rfds/session-fork.mdx:67 (Draft RFD)` for `session-fork.mdx:103`. The tier stays
   CAPABILITY (the `-32002` MUST in `error.mdx:56`).
4. Ledger fork-at-cursor entry: keep it **Deferred** with a corrected reason (recommended), or promote it to a row.
   It is now observable as positive evidence via the TCK's own prompt text (details below).
5. **NL2** (the source's cursors stay valid): add the citation to the existing cursor-acceptance entry (recommended)
   or make it a separate entry.
6. **NL4** ("SHOULD fork at the latest position it can"): I classify it as not observable (hedged). v1 proposes
   "Deferred". The user may want both versions to agree.
7. Optional: add `session/fork` (when `capabilities.session.fork` is advertised) to **ACP-SUBAGENT-018**'s child
   probes (`session-fork.mdx:137`, `error.mdx:62`). The subagents unit owns that row.

## Target page map (`docs/protocol/v2/draft/session-fork.mdx` @ 6cfd016a)

| Line | Text (abridged) | Kind | Disposition |
|---|---|---|---|
| 6 | "creates a new session from the history of an existing one. The source session does not change." | agent, no keyword | NL1 |
| 8 | "`session/fork` is unstable." | status | gate/stability (unchanged) |
| 10 | Clients **MUST** complete initialization and verify the capability | client | no entry |
| 41 | Clients **MUST** check `session.fork` | client | no entry |
| 63 | omitted/`null` = no support, Clients **MUST NOT** call; `{}` = supports | client + gate definition | gate of all FORK rows; agent side (`-32601`) is ACP-ERROR-006 (error unit) |
| 67-71 | params: `sessionId`, optional `cursorId`, `cwd`, `mcpServers`, and when supported `additionalDirectories`, `systemPrompt`, `configOptions` | wire | schema; FORK-201 sends `sessionId`+`cwd` |
| 87-97 | response `{sessionId}` | wire | FORK-201 |
| 99 | "The response also carries the new session's configuration options and commands." | restates `session-setup.mdx:110` | FORK-205, ledger slash-commands entry |
| 103 | "active ... once the Agent responds. The Client can send `session/prompt` to it right away, without calling `session/resume` first." | agent, no keyword | FORK-202 |
| 105 | response carries no copied history; Client resumes with `replayFrom: start`; "message IDs can differ from the source session's" | descriptive | basis for ledger reasons (243, NL1, NL4) |
| 107 | "The source session does not change, and its cursors stay valid." | agent, no keyword | NL1, NL2 |
| 108 | "The new session does not inherit the source session's cursors." | agent, no keyword | NL3 |
| 109 | "The new session starts with no background work." | restates `session-setup.mdx:50` | FORK-206 (optional extra citation) |
| 113 | fork point definition | definitional | - |
| 115 | "`cursorId` is optional. Omitted and `null` are equivalent." | wire | FORK-201 (decision 2) |
| 119 | with a `cursorId`, history is the source's before the cursor; Client sends only `capabilities.fork` cursors | agent + client | ledger 243; client half: no entry |
| 121 | Clients **SHOULD** send a `cursorId` | client | no entry |
| 122 | Agents advertising `session.fork` **SHOULD** announce an end-of-session `capabilities.fork` cursor when foreground work ends (before the idle `state_update`) and at the end of a replay, anchored `after` the last entity | agent SHOULD, **new** | ACP-FORK-207 |
| 123 | how Clients fork at the end | client | no entry |
| 125 | "The fork point does not move when the source session continues." | agent, no keyword | ledger 243 (extended) |
| 129 | Agent **MUST NOT** reject only because there is no `cursorId`; **SHOULD** fork at the latest position it can; response does not report the position | agent MUST + SHOULD, **new** | MUST -> FORK-201; SHOULD -> NL4 |
| 130 | Agent **MAY** reject a no-cursor fork while foreground work runs | pure MAY | no entry (test constraint, see Test impact) |
| 134 | unknown session -> `-32002`; source need not be active | agent | FORK-203, FORK-204 |
| 135 | invalid `cursorId` -> `-32602` | agent | CURSOR-003 |
| 136 | Agent can reject unsupported options (e.g. different `cwd`) | permission | no entry (FORK tests use the source's `cwd`) |
| 137 | "A child session can't be forked." | client MUST NOT (`subagents.mdx:438`) + agent SHOULD `-32602` (`error.mdx:62`) | SUBAGENT-018 (decision 7) |

## Unchanged

- **ACP-FORK-205** (CAPABILITY `capabilities.session.fork`). `session-setup.mdx:110,142` are unchanged at the target
  (110: "an Agent whose session has configuration options or commands **MUST** include them in that response"; 142:
  "For a fork, `availableCommands` advertises commands available in the newly created session").
  `#/$defs/ForkSessionResponse` still resolves. Its `configOptions` description dropped "Receivers treat `null` like
  omission". That does not affect this row, which checks presence and non-emptiness only. Optional extra citation:
  `session-fork.mdx:99`.
- **ACP-FORK-206** (CAPABILITY). `session-setup.mdx:50` is unchanged. Optional extra citation:
  `session-fork.mdx:109` ("The new session starts with no background work"). The `IdleStateUpdate/properties/background`
  pointer belongs to the prompt-lifecycle unit.
- **Ledger `session-setup.mdx:50`** ("Unfinished tool calls and running terminals copied into a forked session's
  history are not live"). The line is unchanged. `session-fork.mdx:109` restates only the "no background work" half,
  so the citation does not need to change.

## Citation-only changes

| Id | Old citation | New citation (all `@ 6cfd016a`) | Note |
|---|---|---|---|
| ACP-FORK-201 | `initialization.mdx:342-346; session-setup.mdx:50;` 3 schema pointers | `docs/protocol/v2/draft/session-fork.mdx:41,63,87-97,115,129; docs/protocol/v2/draft/initialization.mdx:370-374; docs/protocol/v2/draft/session-setup.mdx:50;` same 3 schema pointers | The row text is fine. The success expectation now has a direct MUST: `:129` "It **MUST NOT** reject the request only because it has no `cursorId`". The test forks an idle source with the source's `cwd`, which avoids the other rejection grounds (`:130` running foreground work, `:136` unsupported options). See decision 2 for the `null` variant. |
| ACP-FORK-202 | `session-setup.mdx:50; error.mdx:54; docs/rfds/session-fork.mdx:67 (Draft RFD)` | `docs/protocol/v2/draft/session-fork.mdx:103; docs/protocol/v2/draft/session-setup.mdx:50; docs/protocol/v2/draft/error.mdx:56; schema/v2/schema.unstable.json#/$defs/ForkSessionResponse` | The docs now state the rule (`:103`, quoted in the map). The `ForkSessionResponse` description adds "The new session is active once the Agent responds." The Draft RFD citation is dropped, because a Draft RFD is cited only where nothing else states the rule. Text: replace "the draft docs bold **active**" with "the draft docs state it without an RFC keyword (session-fork.mdx:103)". Tier CAPABILITY unchanged (the `-32002` MUST at `error.mdx:56` makes rejecting an active session a violation). |
| ACP-FORK-203 | `error.mdx:54,66` | `docs/protocol/v2/draft/session-fork.mdx:134; docs/protocol/v2/draft/error.mdx:56,70` | `:134` states the code but not `data.sessionId`. `data.sessionId` comes from the MUST at `error.mdx:56` ("**MUST** respond with `-32002` and set `data.sessionId`"), which is unchanged text. |
| ACP-FORK-204 | `error.mdx:66; session-setup.mdx:54` | `docs/protocol/v2/draft/session-fork.mdx:134; docs/protocol/v2/draft/error.mdx:70; docs/protocol/v2/draft/session-setup.mdx:54` | `:134` "The source session doesn't have to be active on the connection." |
| Ledger `subagents.mdx:436-438` (copied child IDs remapped, MUST) | `subagents.mdx:436-438` | `docs/protocol/v2/draft/subagents.mdx:440-442` | Text unchanged. Pre-existing bug: the reason says "gated on `sessionCapabilities.fork`", which is the v1 path. In v2 it is `capabilities.session.fork`. The subagents unit may own this entry. |

## Changed text

### ACP-CURSOR-003 (CAPABILITY `capabilities.session.fork`; tier and gate unchanged)

- Base basis: `prompt-lifecycle.mdx:1017-1018` @ 3ea94133: "`cursorId` is optional. Omitted and `null` are
  equivalent and **fork the whole session**". The schema `cursorId` description also said "It does not fall back to
  forking the whole session."
- Target: the whole-session semantics are gone. `session-fork.mdx:129`: "Without a `cursorId`, the Agent chooses the
  position to fork at." The MUSTs the row tests are unchanged at `prompt-lifecycle.mdx:1023`: "The Agent **MUST**
  reject the request with `-32602` (Invalid params) when it did not issue the `cursorId` for that session ... It
  **MUST NOT** act at a different position, and it **MUST NOT** handle the request as if the `cursorId` had been
  omitted."
- Old citation: `prompt-lifecycle.mdx:997,999,1017-1020; schema ... ForkSessionRequest/properties/cursorId`.
- New citation: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1021,1023; docs/protocol/v2/draft/session-fork.mdx:119,129,135;
  schema/v2/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId`.
- New text: replace "(a whole-session fork)" with "(a fork at a position the agent chooses)". Keep the rest. The
  assertion (only `-32602` passes) does not change. This matches the prompt-lifecycle unit's proposal
  (`impact-v2-prompt-lifecycle.md` B.3).

### Ledger `prompt-lifecycle.mdx:999,1001-1002` (fork at an issued cursor)

- Old reason: "the docs do not say whether a fork keeps the source's entity IDs". This is now stale.
  `session-fork.mdx:105`: "The new session's message IDs can differ from the source session's."
- Proposed entry:
  - `citation = "docs/protocol/v2/draft/session-fork.mdx:119,125; docs/protocol/v2/draft/prompt-lifecycle.mdx:1023 @ 6cfd016a..."`
  - `statement = "With a cursor the Agent issued, session/fork forks at that cursor: the new session's history is the source session's history before the cursor, and the fork point does not move when the source session continues."`
    (It absorbs the new `:125` rule.)
  - `reason = "Deferred: the fork's replay uses the new session's IDs, which can differ from the source's (session-fork.mdx:105), and a message missing from it proves nothing (session-setup.mdx:240-243), so only positive evidence counts. That evidence is observable by the TCK's own prompt text: after two turns with distinct texts, fork at a cursor anchored before the second user message, resume the fork with replayFrom start (a MUST for capabilities.session agents, session-setup.mdx:146,214), and fail if the second text is replayed. The fork-and-resume step is not built. ACP-CURSOR-003 judges the rejection of a cursor the agent did not issue."`
- Alternative (decision 4): promote it to a CAPABILITY row gated on `capabilities.session.fork`. It would SKIP when no
  `capabilities.fork` cursor sits between the two turns.

## New rows

### ACP-FORK-207 (ADVISORY; test marker `capabilities.session.fork`) — proposed, provisional id

- **Deciding text,** `session-fork.mdx:122`: "Agents that advertise `session.fork` **SHOULD** announce a cursor with
  `capabilities.fork` for the end of the session each time foreground work ends and at the end of a replay. When
  foreground work ends, the Agent sends the `cursor_update` before the `state_update` that reports `idle`. That cursor
  is anchored `after` the last entity in the session." New in this range (changelog: "recommend a cursor on
  session/fork", #3084). Base had no such sentence.
- **Text:** "An agent that advertises `session.fork` SHOULD announce a `capabilities.fork` cursor for the end of the
  session: after each prompt turn, in a `cursor_update` sent before the `state_update` that reports `idle`, and in each
  full replay (`replayFrom: {"type": "start"}`), after the last replayed entity and before the `session/resume`
  response. The cursor's anchor is `after` the last entity reported on that session before it (a user, agent, thought
  or session message, a tool call, or a compaction). The anchor is the stored one, so an already announced
  `cursorId` counts, and its `capabilities.fork` must be set after the patch. Judged over ACP-CURSOR-001's connection
  (two turns, two full replays). A window with no anchorable entity is not judged. The test is gated on
  `capabilities.session.fork`. Unstable feature."
- **Citation:** `docs/protocol/v2/draft/session-fork.mdx:122; docs/protocol/v2/draft/prompt-lifecycle.mdx:985-987,1001-1004;
  docs/rfds/session-fork.mdx:114-121 (Draft RFD)` (the RFD only as context for the replay ordering and the "can't
  always" hedge).
- **Tier:** a SHOULD, stated in the docs, so ADVISORY. `capability=None` per the registry contract. The test carries the
  `capabilities.session.fork` marker, like ACP-SUGGEST-004's gating.
- **Observability:** for each turn, take the window from the `session/prompt` request to the turn's idle
  `state_update`. Find the last anchorable entity in the window and require a `cursor_update` in the window whose
  stored anchor is `{type, id, position: "after"}` for that entity, with `capabilities.fork` non-null. For each
  replay, apply the same check from the last replayed entity up to the resume response. A cursor sent after the idle
  `state_update` fails the ordering clause. Conforming: the end cursor arrives, then idle. Non-conforming (a warning
  only): no end cursor, a `before` anchor only, or the cursor after idle.
- **Ambiguity:** the docs say "at the end of a replay" without an order relative to `replay_complete`. The window up to
  the response is the lenient reading. Foreground work that ends without a prompt is not driven and not judged.

### Optional extension: ACP-FORK-201 with `cursorId: null` (decision 2)

- `:115` "Omitted and `null` are equivalent." With `:129` (MUST NOT reject for lack of a `cursorId`), a second plain
  fork with `"cursorId": null` must succeed like the omitted one. It is the same rule, so it extends FORK-201 instead
  of getting a new id. The base fixture already treats `null` as omitted (`tests/fixtures/agents/v2/_base.py:1060`).

### Optional extension: ACP-SUBAGENT-018 child-fork probe (decision 7; subagents unit)

- `session-fork.mdx:137` "A child session can't be forked." `error.mdx:62`: "Agents **SHOULD** reject any other request
  that names a child with `-32602`." SUBAGENT-018 currently probes `session/resume`, `session/delete` and
  `session/close` only. A `session/fork` of an announced child (when `capabilities.session.fork` is advertised) would
  cover this page's rule at the same ADVISORY tier.

## New deliberate non-requirements (proposed `spec-tracker/maps/v2.toml`, new `# --- session-fork.mdx ---` section)

- **NL1**
  - `citation = "docs/protocol/v2/draft/session-fork.mdx:6,107 @ 6cfd016a..."`
  - `statement = "session/fork does not change the source session."`
  - `reason = "Deferred: a change to a session has no client-visible marker, and replays need not be identical, so comparing source replays before and after a fork proves nothing in general. The one positive case is observable: text the TCK prompts the fork with (ACP-FORK-202's turn) appearing in a later full replay of the source. It needs a source resume with replayFrom start after the fork's turn, which is not built."`
- **NL2** (recommended: add `docs/protocol/v2/draft/session-fork.mdx:107` to the existing entry
  `prompt-lifecycle.mdx:1024-1028` (re-cited by the prompt-lifecycle unit to `:1029-1033`) instead of a new entry.)
  - Statement: "The source session's cursors stay valid after a fork."
  - Reason: "Not observable from a client: the Agent can stop accepting a cursor at any time
    (prompt-lifecycle.mdx:1031), so a cursor rejected after a fork proves no violation."
- **NL3**
  - `citation = "docs/protocol/v2/draft/session-fork.mdx:108 @ 6cfd016a..."`
  - `statement = "A forked session does not inherit the source session's cursors; the Client learns its cursors from cursor_update notifications on the new session."`
  - `reason = "Not reliably observable: the probe would be a session/fork of the new session with a cursorId announced only on the source, but cursorIds are unique only within a session (prompt-lifecycle.mdx:971), so an agent that derives IDs from positions can legitimately accept the same string on the fork, and an accepted request does not prove inheritance. ACP-CURSOR-003 judges a cursorId no session was given."`
  - v1 proposes "Deferred" with this probe. The ID-uniqueness scope is why I do not.
- **NL4**
  - `citation = "docs/protocol/v2/draft/session-fork.mdx:129 @ 6cfd016a..."`
  - `statement = "Without a cursorId, the Agent SHOULD fork at the latest position it can."`
  - `reason = "Not observable as a violation: the rule is hedged ('the latest position it can'), the response does not report the position (session-fork.mdx:129), and the fork's replay can omit messages the agent did not retain (session-setup.mdx:240-243) and carries IDs that can differ from the source's (session-fork.mdx:105). Only comparing the fork's replay with the source's by the TCK's prompt text could suggest an earlier fork point, and the hedge still allows it."`
  - Precedent: the hedged "when possible" entry at `session-setup.mdx:297`. The Draft RFD adds "With no work running
    on the source session, that is the end of the history the agent holds for it" (`rfds/session-fork.mdx:140`), which
    the docs do not state.

No entry (client rules, pure MAYs or descriptive text): `:10`, `:41`, `:63` (client half), `:119` (client half),
`:121`, `:123`, `:130` (MAY), `:136` (permission), `:105` (descriptive), `:113`, and the client MUST NOT at
`subagents.mdx:438`.

## Rows and entries that mention fork but belong to other units (checked, no fork-driven change)

- ACP-CURSOR-001: still describes "a `session/fork` probe" (the CURSOR-003 probe). Still accurate. The prompt-lifecycle
  unit owns its line remap.
- ACP-ERROR-006: the `-32601` for an unadvertised `session/fork` (the agent side of `:63`) is unchanged. The error unit
  owns it. Optional extra citation: `session-fork.mdx:63`.
- ACP-OPTIONS rows that repeat probes on `session/fork`: the fork's `configOptions` request semantics are unchanged in
  substance. The schema text was reworded (`ForkSessionRequest.configOptions`). The config-options unit owns them.
- Ledger entries `session-setup.mdx:560,561,565` (systemPrompt on fork), `:638` (mcpServers on fork, now `:641` per
  the session-setup unit), `slash-commands.mdx:12` (commands on fork) and `session-config-options.mdx:572,574` (the
  fork's starting configuration) are owned by their units. Nothing on this page changes them.

## Test impact

- `src/tck/v2/requirements.py`: citation updates for FORK-201..204. FORK-202 text tweak and RFD removal. CURSOR-003
  wording and citations. New FORK-207 if accepted.
- `src/tck/v2/conformance/test_session_capabilities.py`: docstrings cite `error.mdx:54,66` (`:2549`) and `error.mdx:66`
  (`:2561`). These become `:56,70`/`:70`. With decision 2, `_fork_session` gains a `null`-cursor call in the FORK-201
  test.
- `src/tck/v2/conformance/test_cursors.py`: CURSOR-003 docstring/messages are fine ("forked anyway"). FORK-207 would be
  a new test over `cursors_connection` (windows per turn and per replay).
- Fixtures: `tests/fixtures/agents/v2/_base.py:1067` cites `prompt-lifecycle.mdx:999` (-> `:1023`).
  `fork_ignores_cursor_id.py`'s docstring says "forking the whole session" (it still describes the fixture, but reword
  it to "as if `cursorId` had been omitted"). For FORK-207, `_cursors.py` (`CursorsMixin`) announces only `before`
  cursors. It must add an `after` end cursor before idle and at the end of a replay, or `conforming_full` reports an
  ADVISORY finding. `forks_without_cursors.py` (docstring "Conforming fixture") would WARN on FORK-207, so update its
  docstring and the expected id sets in `tests/v2/cli/_expectations.py`. Consider a defect fixture that sends the end
  cursor after idle.
- No test forks without a `cursorId` while foreground work runs (FORK-206 forks after the source's turn ended and
  drained). The new MAY at `:130` therefore does not invalidate any existing FAIL path. Future fork tests must keep
  forking idle sources.
- README "What is covered" for v2: a mention of FORK-207 if accepted.

## Discrepancies

- **Replay ordering for the end cursor:** the docs (`:122`) say "at the end of a replay". The Draft RFD
  (`rfds/session-fork.mdx:117`) says "after the last replayed entity". Neither orders it against `replay_complete`.
  Not a conflict, but an ambiguity for FORK-207's window.
- **Hedge missing from the docs:** the Draft RFD (`rfds/session-fork.mdx:121`) says an agent "can't always name the
  end of the session with a cursor ... The agent then announces none". The docs state the SHOULD with no such hedge.
  The docs govern. The proposed row only skips windows with no anchorable entity.
- **Schema vs docs on fallback:** the target `ForkSessionRequest.cursorId` description dropped "It does not fall back
  to forking the whole session". The docs keep the MUST NOT "handle the request as if the `cursorId` had been
  omitted" (`prompt-lifecycle.mdx:1023`). The schema is only less explicit, so there is no conflict.
- **Ledger `subagents.mdx` entry** names the v1 gate `sessionCapabilities.fork` in a v2 reason (pre-existing).
- **v1/v2 alignment:** v1's report makes NL3/NL4 equivalents "Deferred". This report makes them non-requirements for
  the reasons given. The user may want one answer for both versions.

## Open questions

- Id alignment (rule B) for FORK-207 vs v1 provisional FORK-005, and v1 FORK-001..003 vs v2 FORK-201..203: this belongs
  to the id-alignment step.
- Ownership of ledger entry 248 (cursor acceptance) and the subagents remap entry: the prompt-lifecycle and subagents
  units respectively. This report only proposes the `session-fork.mdx:107` citation addition and flags the gate path.
