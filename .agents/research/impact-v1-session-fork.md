# Impact: v1 `docs/protocol/v1/draft/session-fork.mdx` (new page), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ 6cfd016a (target) and 3ea94133 (base), read via `git show`;
acp-tck working tree (`src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, `src/tck/v1/conformance/`,
`tests/fixtures/agents/v1/`); `src/tck/v2/requirements.py` and `spec-tracker/maps/v2.toml` read only for id
collisions, never as a source of v1 tiers. Reference SDKs not consulted: every rule below is stated in the docs or
schema, and the one ambiguity ("only because") is a reading question no SDK settles.
**Confidence:** high on the classification and citations; medium on the two design decisions (strict FAIL in
proposed ACP-FORK-001, CAPABILITY tier for proposed ACP-FORK-002).

## Answer

`session/fork` is still **unstable** in v1 at the target. It appears only in `schema/v1/meta.unstable.json:18`
(`"session_fork": "session/fork"`), not in `meta.json`. The stable `schema/v1/schema.json` has no `fork` at all. Every
`Fork*`/`*ForkCapabilities` `$def` in `schema.unstable.json` is marked **UNSTABLE**. Prose: `session-fork.mdx:8`
says "`session/fork` is unstable", and `initialization.mdx:493-496` says "**Unstable.**". The capability gate is
unchanged: `agentCapabilities.sessionCapabilities.fork` (`SessionCapabilities/properties/fork`, "Supplying `{}` means
the agent supports forking sessions"; `session-fork.mdx:40,57`). The base `ForkSessionRequest` description named a
wrong path (`session.fork`). The target fixes it to `sessionCapabilities.fork`. The TCK gate already used the right
path.

Rules cited from this page or attributed to it:

| Category | Count | Items |
|---|---|---|
| unchanged | 0 | (no existing row or ledger entry cites this page: it is new) |
| citation-only | 0 | |
| changed text (tier and gate unchanged) | 1 | ACP-CURSOR-003 |
| removed | 0 | |
| new rows | 5 | ACP-FORK-001..005 (proposed) |
| new deliberate non-requirements | 5 | N1..N5 |
| client rules / pure MAY / descriptive (no entry) | rest | listed under "No entry" |

Decisions for the user:

1. **CURSOR-003 wording.** Accept the final text below: "(a whole-session fork)" becomes "(a fork at a position the
   agent chooses)", with new citations.
2. **`-32002` for an unknown source session.** I decided this needs a new row: **ACP-FORK-003, ADVISORY**. Extending
   ACP-ERROR-004 is the alternative. It is rejected because v2 already has the same rule as its own fork row (see id
   alignment, item 5).
3. **ACP-FORK-001 strictness.** The rule says the agent MUST NOT reject a fork "only because it has no `cursorId`".
   The proposed probe sends a fork of an idle session the TCK created, with the source's own `cwd` and `mcpServers: []`.
   That leaves none of the rejection grounds the docs list. I recommend that any error FAILs (`-32000` SKIPs). The
   alternative is comparative: FAIL only when a cursor fork or the `null`-cursor variant succeeds where the plain fork
   fails. It is airtight, but an agent that announces no cursors can then never fail.
4. **ACP-FORK-002 tier.** The rule ("the new session is active, prompt it right away") has no keyword. I recommend
   CAPABILITY, with the MUST coming from `prompt-turn.mdx:721`. The alternative is ADVISORY.
5. **Id alignment (rule B).** v2 has ACP-FORK-201..206. Proposed v1 FORK-001 ~ v2 201, FORK-002 ~ 202 and
   FORK-003 ~ 203 are the same rules (tiers differ per version). Under rule B they should share ids. That is the
   spec update's id-alignment step, not this unit's call. I numbered the v1 rows 001..005 provisionally.
6. **Replay-content rules (N3, N4)** are observable. I propose them as "Deferred" ledger entries for this update, not
   rows. The user may promote them instead.

## Changed text: ACP-CURSOR-003

Tier CAPABILITY and gate `agentCapabilities.sessionCapabilities.fork` are unchanged. The test assertion (only
`-32602` passes) is unchanged.

- **Old citation:** `docs/protocol/v1/draft/prompt-turn.mdx:676-680,698-701;
  schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId`.
  - Base `prompt-turn.mdx:698-699` said: "`cursorId` is optional. Omitted and `null` are equivalent and fork the whole
    session."
  - The base schema said: "It does not fall back to forking the whole session."
- **What changed:** both "whole session" statements are gone.
  - `session-fork.mdx:108`: "`cursorId` is optional. Omitted and `null` are equivalent."
  - `session-fork.mdx:122`: "Without a `cursorId`, the Agent chooses the position to fork at. It **MUST NOT** reject
    the request only because it has no `cursorId`, and it **SHOULD** fork at the latest position it can."
  - The target schema's `ForkSessionRequest/properties/cursorId` says the same and ends "The Agent rejects any other ID
    with `-32602`." The no-fallback sentence was dropped.
  - The agent MUST the row tests is unchanged at `prompt-turn.mdx:680`: "The Agent **MUST** reject the request with
    `-32602` (Invalid params) when it did not issue the `cursorId` for that session ... It **MUST NOT** act at a
    different position, and it **MUST NOT** handle the request as if the `cursorId` had been omitted."
  - The new page restates it at `session-fork.mdx:128`: "An invalid `cursorId` gets `-32602` (Invalid params)."
- **Final text:**
  > `session/fork` with a `cursorId` the agent did not issue for that session is rejected with `-32602`: the agent
  > does not fork at another position and does not treat the request as if `cursorId` had been omitted (a fork at a
  > position the agent chooses). Probed on every agent that advertises `fork`, whether or not it announced a cursor,
  > with a fabricated `cursorId` on the session of ACP-CURSOR-001's connection. The probe breaks a client MUST (only
  > pass an announced cursor) on purpose, because the docs define the agent's answer.
- **Final citation:** `docs/protocol/v1/draft/prompt-turn.mdx:676-680,682; docs/protocol/v1/draft/session-fork.mdx:108,122,128;
  schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId`. This matches the prompt-turn
  researcher's proposal. `prompt-turn.mdx:682` links `session/fork` as the method that accepts a cursor.

## New rows (proposed)

All five probes need `sessionCapabilities.fork`. Sending `session/fork` without it would break the client MUST NOT at
`session-fork.mdx:57`, so each probe SKIPs without the capability. In the ADVISORY rows (`capability=None`), the test
does `pytest.skip` itself. Each probe must avoid the grounds on which an agent may lawfully reject:

- a running turn on the source, a MAY (`session-fork.mdx:123`);
- unsupported options such as a different `cwd` (`:129`);
- a child session (`:130`).

So: fork an idle session the TCK created on the same connection, with its own `cwd` and `mcpServers: []`, and send no
optional fields.

**ACP-FORK-001, CAPABILITY `agentCapabilities.sessionCapabilities.fork`.**

- **Text:** "`session/fork` without a `cursorId` succeeds. The probe forks an idle session the TCK created on the same
  connection, after one completed prompt turn, with the source's `cwd` and `mcpServers: []`. It is sent once with
  `cursorId` omitted and once with `cursorId: null`. Each must answer with a schema-valid result whose `sessionId` is a
  non-empty string distinct from the source's. The agent MUST NOT reject a fork only because it has no `cursorId`, and
  none of the other rejection grounds the docs give applies. A `-32000` reply SKIPs. Unstable feature."
- **Citation:** `docs/protocol/v1/draft/session-fork.mdx:81,108,122; schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId;
  schema/v1/schema.unstable.json#/$defs/ForkSessionResponse`.
- **Why a completed turn first:** forking an empty session is a corner the docs do not address.
- **Test:** FAIL on any error, a missing result, a schema-invalid result, or a `sessionId` equal to the source's.
  Decision 3 covers the strict versus comparative choice.

**ACP-FORK-002, CAPABILITY `agentCapabilities.sessionCapabilities.fork`.**

- **Text:** "The session a `session/fork` creates is active on the connection once the agent responds. A
  `session/prompt` on the new `sessionId`, sent with no `session/load` or `session/resume` first, ends with a
  `StopReason` (not `-32002`). Definitional (no RFC keyword), but an active session's prompt turn MUST end with a
  `StopReason`. SKIPs when the fork fails (ACP-FORK-001 judges that). Unstable feature."
- **Citation:** `docs/protocol/v1/draft/session-fork.mdx:97; schema/v1/schema.unstable.json#/$defs/ForkSessionResponse;
  docs/protocol/v1/draft/error.mdx:53; docs/protocol/v1/draft/prompt-turn.mdx:721`.
- **Deciding text:**
  - `session-fork.mdx:97`: "The new session is active on the connection once the Agent responds. The Client can send
    `session/prompt` to it right away, without calling `session/load` or `session/resume` first."
  - The `ForkSessionResponse` description (new at target): "The new session is active once the Agent responds."
  - `error.mdx:53`: "A session is active once it is created, loaded or resumed on the connection".
- **Re-derived for v1:** v1's unknown-session `-32002` is only a SHOULD (`error.mdx:53`). The CAPABILITY tier
  therefore rests on prompt-turn's MUST, not on the error rule.

**ACP-FORK-003, ADVISORY.**

- **Text:** "`session/fork` of a `sessionId` the agent never issued gets error `-32002` with `data.sessionId` set to the
  requested id (not a silent create-and-succeed). Only SHOULD. SKIPs without `sessionCapabilities.fork`. A `-32000`
  reply SKIPs."
- **Citation:** `docs/protocol/v1/draft/error.mdx:53,69; docs/protocol/v1/draft/session-fork.mdx:127;
  schema/v1/schema.unstable.json#/$defs/ErrorCode`.
- **Deciding text:**
  - `error.mdx:69` (text unchanged from base `:67`): "`session/fork` of a session that does not exist gets `-32002`, as
    for [unknown sessions](#unknown-sessions)."
  - That section (`:53`) is a **SHOULD** and includes `data.sessionId`. So the row is ADVISORY, not CAPABILITY. v2's
    FORK-203 is CAPABILITY only because v2's error rule is a MUST.
- **Gap status:** this was a gap before this update (no row, no ledger entry). It is closed now because the new page
  restates it.

**ACP-FORK-004, ADVISORY.**

- **Text:** "An agent that advertises `sessionCapabilities.fork` SHOULD also advertise `loadSession`, because
  `session/resume` does not replay the copied history. Judged on the `initialize` result. SKIPs without `fork`."
- **Citation:** `docs/protocol/v1/draft/session-fork.mdx:99`. Draft RFD context: `docs/rfds/session-fork.mdx:68`.
- **Deciding text:** "`session/resume` does not replay history, so Agents that advertise `sessionCapabilities.fork`
  **SHOULD** also advertise `loadSession`."
- **Test:** trivial, from `agent_initialize_result`.

**ACP-FORK-005, ADVISORY.**

- **Text:** "On a connection that advertised `clientCapabilities.session.cursors: {}`, an agent that advertises
  `sessionCapabilities.fork` SHOULD announce a cursor for the end of the session:
  - each time a prompt turn ends, in a `cursor_update` before the `session/prompt` response;
  - at the end of each `session/load` replay, before the load response.

  The cursor has `capabilities.fork` and is anchored `after` the last entity the agent reported on that session.
  Judged over ACP-CURSOR-001's connection (two turns, two loads when advertised). A turn or replay whose last reported
  entity carries no ID to anchor to is not judged. SKIPs without `fork`."
- **Citation:** `docs/protocol/v1/draft/session-fork.mdx:115; docs/protocol/v1/draft/prompt-turn.mdx:633,648-651`.
  Draft RFD context: `docs/rfds/session-fork.mdx:114-121`.
- **Deciding text:** `:115`: "Agents that advertise `sessionCapabilities.fork` **SHOULD** announce a cursor with
  `capabilities.fork` for the end of the session each time a prompt turn ends and at the end of a replay. When a prompt
  turn ends, the Agent sends the `cursor_update` before the `session/prompt` response. That cursor is anchored `after`
  the last entity in the session."
- **New in this range** (`#3084`, changelog 1.37.0). Base `prompt-turn.mdx` had no such sentence.
- **What counts as an entity:** "last entity" is the last message, tool call, `session_message` or compaction the
  client holds. The RFD notes the agent "can't always name the end of the session", for example when the client holds
  no entity to anchor to (`docs/rfds/session-fork.mdx:121`, Draft RFD). Hence the not-judged clause.
- **Test:** for each judged window, check that a `cursor_update` exists whose anchor is
  `{type(E), id(E), position: "after"}` for the last entity E, with `capabilities.fork` set. It can be a new cursor or
  an existing one, and it must arrive at or before the response.

## New deliberate non-requirements (proposed ledger entries, `spec-tracker/maps/v1.toml`, new `# --- session-fork.mdx ---` section)

All entries are agent-side. Citations are `@ 6cfd016a...`.

- **N1.** `session-fork.mdx:6,101`.
  - Statement: "`session/fork` does not change the source session."
  - Reason: "Deferred: observable only by comparing `session/load` replays of the source taken before and after a fork,
    by content (chunking may differ between replays). It needs `loadSession` and a replay-content comparison the TCK
    does not have."
- **N2.** `session-fork.mdx:101`.
  - Statement: "The source session's cursors stay valid after a fork."
  - Reason: "Not observable from a client: the agent can stop accepting a cursor at any time
    (`prompt-turn.mdx:689-690`), so a cursor rejected after a fork proves no violation."
  - This mirrors the existing `prompt-turn.mdx:705-709` entry (re-cited by the prompt-turn unit to `:686-690`).
    Alternatively, add `session-fork.mdx:101` to that entry's citation instead of a new entry.
- **N3.** `session-fork.mdx:106,112,118`.
  - Statement: "A fork at a cursor copies exactly the source history before the cursor, and the fork point does not
    move when the source session continues."
  - Reason: "Deferred: observable when the agent announces an end cursor after one turn and supports `loadSession`.
    The TCK would run a second turn, fork at the first cursor, load the fork, and check that the replay
    (`session-setup.mdx:136` MUST replay the entire conversation) contains the first prompt's text and not the
    second's. Message IDs can differ in the fork (`session-fork.mdx:99`), so the match must be by the TCK's own prompt
    text. The fork-and-load step is not built."
  - v2 has a similar entry (`spec-tracker/maps/v2.toml:243`). Its stated blocker is "docs do not say whether a fork
    keeps entity IDs". In v1 that is now settled: IDs can differ. So the v1 reason must not copy it.
- **N4.** `session-fork.mdx:122` (second clause).
  - Statement: "Without a `cursorId`, the Agent SHOULD fork at the latest position it can."
  - Reason: "Deferred: on an idle source the latest position is the end of the history (`docs/rfds/session-fork.mdx:140`,
    Draft RFD). Observable by loading a plain fork and checking that the replay contains the last prompt's text. This
    needs the same fork-and-load step as N3."
- **N5.** `session-fork.mdx:102`.
  - Statement: "A forked session does not inherit the source session's cursors."
  - Reason: "Deferred: the rejection half is the general cursor MUST that ACP-CURSOR-003 tests. Passing a real source
    `cursorId` to a `session/fork` of the new session would observe it (`-32602`, because the cursor was not issued
    for that session). CURSOR-003 probes only a fabricated id."
  - Alternatively, extend CURSOR-003's probe (open question 2).

If the user prefers rows for N3/N4, both are CAPABILITY or ADVISORY respectively, gated on `fork` plus `loadSession` at
runtime (SKIP).

## No entry (client rules, pure MAY, descriptive, or owned elsewhere)

| Line | Text (abridged) | Why no entry |
|---|---|---|
| 8 | "`session/fork` is unstable" | status; no rule |
| 10, 40, 57 | Clients MUST complete initialization / verify `sessionCapabilities.fork` / MUST NOT call without it | client rules; the TCK obeys them (all probes gated) |
| 61-65 | request fields | schema (`ForkSessionRequest`); client side |
| 93 | response "can also include" modes/config options | MAY |
| 99 | "The response carries none of the copied history"; "message IDs can differ"; replay gives new IDs | descriptive. `ForkSessionResponse` has no history field (SCHEMA-002 catches extra root keys). The replay is the general load MUST |
| 112 | client sends only a fork-capable cursor; agent sends cursors only to clients advertising `session.cursors` | client rule; the agent half is ACP-CLIENTCAP-009 (`prompt-turn.mdx:35,584-589`). Adding `session-fork.mdx:112` to its citation is optional |
| 114, 116 | Clients SHOULD send a `cursorId`; how to fork at the end | client rules |
| 123 | agent MAY reject a cursor-less fork while a turn runs; the result may contain any part of it | MAY; constrains FORK-001's design (idle source) |
| 128 | invalid `cursorId` -> `-32602` | ACP-CURSOR-003 (above) |
| 129 | agent can reject unsupported options | MAY; constrains test design (same `cwd`) |
| 130 | a child can't be forked | client MUST NOT (`subagents.mdx:492`). The agent side is `error.mdx:59` (SHOULD `-32602` for a child), owned by the subagents unit |

## Existing rows that mention fork (not citing this page): unchanged

- ACP-CURSOR-001 still says "a `session/fork` probe".
- ACP-OPTIONS-003 and ACP-OPTIONS-009 name `sessionCapabilities.fork` as a gate alternative (`session-config-options.mdx:508`).
- ACP-OPTIONS-004..008 run their probes on "a plain fork of a fresh session".
- Ledger `v1.toml:326` (initial-config order on a fork) and `v1.toml:573-574` (subagent remap on fork; subagents unit).

None depends on the moved text. The OPTIONS rows' "a plain fork succeeds" precondition (SKIP when it fails) stays
valid next to ACP-FORK-001. A failing plain fork then FAILs FORK-001, but OPTIONS-004..008 still only skip on it.

## Test impact

- **Registry:** text and citation change for CURSOR-003. New rows ACP-FORK-001..005 if accepted.
- **Ledger:** N1..N5 if accepted.
- **Fixtures:**
  - `fork_ignores_cursor_id.py`: the docstring says "forking the whole session when the cursor was never issued (as if
    `cursorId` had been omitted)". Reword to "forking as if `cursorId` had been omitted". The behaviour is still a
    CURSOR-003 violation.
  - `_cursors.py`: a plain fork copies the whole history. That still conforms: the agent may choose the position, and
    the SHOULD is the latest position.
  - `options_fork_always_fails.py` (every fork -> `-32603`, already labelled non-conforming) would FAIL the proposed
    ACP-FORK-001 and SKIP FORK-002. Its CLI expected id set changes.
  - `forks_without_cursors.py`, `conforming_full.py`: should PASS FORK-001..004. For FORK-005, `_cursors.py` announces
    a fork cursor after each agent message, and on `session/load` replays it right after the message. That PASSes
    only if the agent message is the last entity of every turn and replay. Verify on `conforming_full.py` (it inherits
    `HonorsPermissionAgent`; ordinary prompts send no tool call, per its docstring).
  - `forks_without_cursors.py` announces no cursor, so FORK-005 SKIPs or is not judged.
  - Each new row needs a non-conforming fixture:
    - FORK-001: rejects a fork without a cursor;
    - FORK-002: prompt on a fork gets `-32002`;
    - FORK-003: an unknown source is silently forked, or gets another code;
    - FORK-004: `fork` without `loadSession`;
    - FORK-005: a turn ends with no end cursor, or the end cursor is sent after the response.
- **Tests:** `test_cursors.py` assertions for CURSOR-003 are unchanged (its messages do not mention "whole session").
  New rows would go in a new `test_session_fork.py`. FORK-005 can reuse the `CursorsConnection` transcript in
  `test_cursors.py`.
- **README "What is covered"** would need a session-fork line if rows are added.

## Discrepancies

- **Base schema gate name.** The base `ForkSessionRequest` description said "`session.fork` capability". The target
  fixes it to `sessionCapabilities.fork`. No TCK effect.
- **RFD versus docs on end cursors.** The Draft RFD (`docs/rfds/session-fork.mdx:121`) excuses an agent that can't name
  the end of the session. The docs (`session-fork.mdx:115`) state the SHOULD without that caveat. These are consistent
  under SHOULD, and FORK-005's "not judged" clause follows the RFD only where no anchor exists.
- **Schema versus docs, rejecting other IDs.** The schema `cursorId` description says "The Agent rejects any other ID
  with `-32602`" with no keyword. The MUST is only in `prompt-turn.mdx:680`. These do not conflict.
- **Stability:** none. Docs, schema and meta all agree that `session/fork` is unstable.

## Open questions

1. **v2 counterpart (v2 session-fork / prompt-lifecycle unit).** v2 CURSOR-003 has the same "(a whole-session fork)"
   wording. Rule B (shared id = shared rule) means the v2 text should change the same way, if the v2 docs moved the
   same way. Re-derive for v2; do not copy.
2. **CURSOR-003 extension (N5).** Should the probe also send a real cursor from another session (a source cursor on
   the fork's new session)? That would observe "does not inherit" and the "not issued for that session" branch.
3. **Cursor without `capabilities.fork`.** The prompt-turn MUST (`:680`) also requires `-32602` for a cursor that
   "does not support that method", for example a rewind-only cursor (`rewind` was added at `prompt-turn.mdx:634`).
   CURSOR-003 probes only a fabricated id. This was a gap before this update; the prompt-turn and rewind units own it.
4. **Id alignment** of FORK-001..003 with v2 FORK-201..203 (decision 5).
