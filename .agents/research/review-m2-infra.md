# Review: M2 infra and ledger (spec 3ea94133 -> 6cfd016a)

Range: product commits d894983 (I1a), 9d3424b (I2a), d0dc45d (L2), ed0e639 (I1b), 2bffa92 (F1, skimmed),
c2a87c6 (L1), 60f139c (I2b). Diffed as `git diff f9687cc..60f139c`.

What I checked:

- The fixture behaviour against the spec at 6cfd016a: rewind and invalidation, cursor anchors and
  capabilities, the end cursor (v1 `session-fork.mdx:115`, v2 `session-fork.mdx:122`), the fork cut,
  null id, the MCP `command` rule, status, quota, set_title and the auth update dedupe.
- The fixtures' status, quota and rewind responses, validated against the v2 schema.
- The helpers, by reading them and with a scripted repro.
- The ledger diff, delegated to a fork. It ran the spec-tracker suite with `--spec-repo`: 121 passed.
- The new helper unit tests: 315 passed.

Counts: 0 blocker, 4 should-fix, 4 nit.

## Findings

### 1. should-fix: the v1 mock client answers an agent request twice after `read_answering`

- **Where:** `src/tck/v1/conformance/_helpers.py:699` (`read_answering`) together with
  `src/tck/v1/conformance/_helpers.py:613` (`run_prompt`'s `agent.pending()` loop).
- **Defect:** `read_answering` answers each agent -> client request it reads, but leaves the line in
  `agent.pending()`, because `AgentProcess.read_line` appends every line there. The next v1 `run_prompt` sends
  every pending line through `_handle_one`, which answers the same request id again.
- **Failure:**
  - Any v1 row that prompts after `set_title(quiet=...)`, `send_rewind(quiet=...)` or
    `request_during_turn(quiet=...)` sends the agent a second response for an id that is already settled.
    V1-a and V1-g will chain these. A strict agent may log a protocol error, fail or exit.
  - The stale request also lands in the new turn's `client_requests_seen`, so the CLIENTCAP rows blame it
    on the wrong turn.
- **Evidence:** a scripted agent sends `session/request_permission` id 99 after a request. I then ran
  `read_answering(agent, 0.5, ...)` and `run_prompt(...)`, and the agent counted `answers_to_99 == 2`
  (scratch script in `/tmp/m2review/`).
- **Scope:** v2 is not affected, because v2 `run_prompt` never drains `pending()`. Nothing in the range runs
  `run_prompt` after these helpers yet.
- **Fix:** remove the answered lines from `pending()`, for example by draining it at the end of
  `read_answering`.
- **Confidence:** confirmed by running.

### 2. should-fix: v2 `session_updates` crashes on a `session/update` whose `params` is not an object

- **Where:** `src/tck/v2/conformance/_helpers.py:4163-4180`.
- **Defect:** the condition calls `params.get("sessionId")` without checking that `params` is a dict. The line
  before it guards only `update`.
- **Failure:** an agent sends `{"method":"session/update","params":null}`, or a list. `session_updates` then
  raises `AttributeError`. So do the helpers that use it: `announced_cursors`, `rewind_cursors`,
  `rewind_session`, `session_info_updates`, `set_title` and `set_title_on_fresh_session`. ACP-LIST-208/209
  already use the last of these.
  - The row errors out instead of reaching a verdict. The malformed line is the schema rows' finding, not a
    harness crash.
  - The v1 counterpart (`session_update_kind`) is safe.
- **Evidence:** I called `session_updates([TranscriptEntry.build(RECEIVED, b'{"jsonrpc":"2.0","method":"session/update","params":null}', 0)], "s")`.
  It raised `AttributeError: 'NoneType' object has no attribute 'get'`.
- **Confidence:** confirmed by running.

### 3. should-fix: v1 `replay_user_text` returns one string per chunk, not one per user message

- **Where:** `src/tck/v1/conformance/_helpers.py:986-1003`.
- **Defect:** it returns the text of each `user_message_chunk` separately. The v2 helper
  (`src/tck/v2/conformance/_helpers.py`, `replay_user_text`) builds each message from its chunks and joins
  them.
- **Failure:** a conforming v1 agent may replay one prompt as several text chunks.
  - Presence checks: a check that the prompt text (or its nonce) appears in one returned string misses it.
    Per the FORK-006/007 decision, that SKIPs.
  - Absence checks: "the fork's prompt never appears in the source's replay" (FORK-006 (a)) false-PASSes
    when the leaked prompt is split across chunks.
  - The shared-id rows FORK-006/007 would then judge the two versions differently.
- **Fix:** join consecutive `user_message_chunk`s, or group them by `messageId` when present.
- **Confidence:** plausible. It depends on how V1-d calls the helper.

### 4. should-fix: the v1 ledger lacks the "source cursors stay valid" citation (G9)

- **Where:** `spec-tracker/maps/v1.toml:121`, the cursor-acceptance entry. It cites only `prompt-turn.mdx:686-690`.
- **Defect:** G9 says to add the source-cursors-stay-valid citation to this entry in both versions. Only v2 got
  it (`v2.toml:250` adds `session-fork.mdx:107`).
- **Evidence:** v1 `session-fork.mdx:101` says "The source session does not change, and its cursors stay
  valid." No v1 row or ledger entry cites it.
- **Failure:** a later spec update cannot tell this sentence apart from one that was missed. Neither L1 nor
  F2 owns it.
- **Confidence:** confirmed by reading (ledger fork).

### 5. nit: `docs/mock-client.md` says answering outside a turn is v2 only

- **Where:** `docs/mock-client.md:120` ("Requests outside a turn (v2 only)").
- **Defect:** the section names only v2 functions. But I1a made the v1 subagents connection answer agent
  requests through its drains and the `session/load` wait (`read_answering`, Q3), and the v1 `quiet=` helpers
  do the same.
- **Failure:** a contributor reading the doc believes v1 drains are passive, and may judge an
  answered-request transcript wrongly. AGENTS.md "Keeping docs current" requires the doc to match the code.
- **Confidence:** confirmed by reading.

### 6. nit: the v1 fixture's load replay can end without an end-of-session fork cursor after a rewind

- **Where:** `tests/fixtures/agents/v1/_cursors.py:183` (`_rewind_history`).
- **Defect:** a rewind to the turn's `after` cursor invalidates that cursor, as required. But the v1 fixture
  only announces end cursors at turn end, so a later `session/load` replay ends with no cursor anchored
  `after` the last entity. The same happens after a rewind to a `before` cursor: the history then ends with
  user chunks.
- **Rule:** v1 `session-fork.mdx:115` says to announce one "at the end of a replay" (SHOULD). v2 avoids this
  with `_announce_end_cursor` on replay (`tests/fixtures/agents/v2/_cursors.py`).
- **Failure:** only if a later row combines rewind, then load, then judging the end cursor (FORK-005-style)
  on `conforming_full`.
- **Confidence:** plausible.

### 7. nit: the v2 fixture answers item cancels for an announced child with no items `-32002`

- **Where:** `tests/fixtures/agents/v2/_base.py:1726` (`_item_session_active`).
- **Defect:** it accepts a child session only when the child has registered items, and ignores
  `_child_sessions` (added in I2b).
- **Rule:** v2 `error.mdx:62` says a child announced with `subagent_update` "is not an unknown session" for
  `tool_call/cancel` and `terminal/cancel`.
- **Failure:** a `tool_call/cancel` naming an announced child with an unknown item id gets `-32002`. It
  should get `-32602`. No current fixture or row reaches this, so it is a latent fixture defect for the
  V2-a/V2-n slices.
- **Confidence:** plausible.

### 8. nit: citation-form slips in new text (AGENTS.md "Citing sources")

All confirmed by reading:

- `spec-tracker/maps/v2.toml:679`: the modified archive reason says "MAY be rejected (line 250)". It should be
  `session-list.mdx:250`.
- `tests/fixtures/agents/v2/_base.py:669`: the new `_mcp_command_rejection` docstring uses a bare `(:660-661)`.
  The module docstring adds the same, and it should be `session-setup.mdx:660-661`.
- `spec-tracker/maps/v2.toml:294`: the keyword-less "fork does not inherit cursors" entry
  (`session-fork.mdx:108`) lacks the "No RFC 2119 keyword." prefix. Its v1 twin (`v1.toml:172`) and the other
  new keyword-less entries carry it.

Slice D's sweep of bare line references can absorb these.

## Checked and found correct

- **Rewind, v1 and v2:**
  - `session_rewound` is sent before the response.
  - The history is cut at the cursor position; `before` means the entity is excluded.
  - The named cursor and the cursors anchored to removed entities are invalidated, with no `cursor_update`
    for them. A retry gets `-32602`.
  - Unissued and non-rewind cursors get `-32602`.
  - `capabilities.rewind` appears only with client `session.rewind`, and v1 also requires `session.cursors`
    (`initialization.mdx:326-327`).
  - v2 cancels a running turn before the rewind (`RewindSessionRequest`).
- **Fork:**
  - Omitted and `null` `cursorId` are equivalent.
  - The cut is the cursor position, and the fork inherits no cursors.
  - Fork turns stay in the fork.
  - v2 rejects a child fork with `-32602` (`session-fork.mdx:137`).
- **v2 end cursor:** sent before the idle and at the end of a replay, deduped by anchor. It is absent for
  `forks_without_cursors.py`.
- **Null id:** answered with `-32600` and `id: null`, not dispatched (v2 `overview.mdx:20`).
- **MCP `command`:** a relative one gets `-32602`, and a dead absolute one is accepted (v2
  `session-setup.mdx:660-661`).
- **`session/status` and `quota/status`:** the v2 responses validate against `SessionStatusResponse` and
  `QuotaStatusResponse`.
- **`auth/status_update`:** never two equal snapshots in a row (`authentication.mdx:434` v1 / `:494` v2).
- **Titles:** set_title answers `-32002` / `-32602` and keeps titles for closed sessions. v1's
  `session_info_update` is a MAY (`session-titles.mdx:116`), so its absence there is correct.
- **`replay_user_text` (v2):** its patch semantics match `prompt-lifecycle.mdx:590,596`.
- **Permission policies:** the `error` and `stale_option` answer paths are correct. Every `outcome["outcome"]`
  access is guarded by `note`.
- **`prompt_after_cancel`:** the index logic is correct.
- **`_UnknownSessionProbe`:** gated on an advertised cancel and an answered main request.
- **Version isolation:** no v1/v2 cross-imports and no `.agents/` references in product files.
- **`docs/requirements.md`:** the D56 keyword paragraph and the `inferred:cursorRewind` gate are accurate.
