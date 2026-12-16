# May the idle `state_update` precede the `session/prompt` response, and does the TCK false-SKIP PROMPT-209 / CANCEL-214 / PROMPT-215 on that order?

**Sources checked:** agent-client-protocol @ 6cfd016a (read with `git show 6cfd016a:docs/protocol/v2/draft/prompt-lifecycle.mdx`); acp-tck working tree @ 4739f8e (`src/tck/v2/`, `cross-check/python_v2_agent.py`, commit 72c1fbc). SDKs not re-checked: the Python SDK 1.1.0 write order is taken from the brief.
**Confidence:** high. The spec says it outright, and the TCK code path is short and deterministic.

## Answer

Yes. The v2 draft says outright that the prompt response has no fixed order relative to session updates. The `user_message`, Agent output, and even the idle that ends the resulting work may come before or after the response, and Clients MUST NOT infer ordering (prompt-lifecycle.mdx:407).

`prompt_during_active_work` (`_helpers.py:3307-3323`) only counts a second prompt as handled during active work if its **response** index comes before the idle. It ignores the `user_message` echo carrying the returned `messageId`, which proves insertion happened earlier (prompt-lifecycle.mdx:371). So when the response comes after the idle, the scenario becomes `not_exercised`, and the TCK SKIPs even though its own transcript shows the outcome.

- **PROMPT-209:** a false SKIP. It hides a PASS, not a FAIL.
- **PROMPT-215:** a false SKIP that hides a real FAIL. The fixture ignores `idempotencyKey`, which breaks prompt-lifecycle.mdx:471-472. The same defect is already caught by PROMPT-212..214, so nothing goes unreported for this fixture, but a different agent could slip through.
- **CANCEL-214:** the SKIP verdict is correct, because the prompt was inserted right away, not held. Only the skip reason is wrong.

The fixture sleep does mask a TCK bug. Fix the TCK (use the echo as insertion evidence) and add a repo fixture that answers after the idle. Then the cross-check sleep can go, once a baseline diff confirms nothing else depended on it.

## Requirements

| # | Requirement | Tier | Citation |
|---|-------------|------|----------|
| 1 | Prompt response has no fixed order vs. updates, including the idle ending the resulting work. Clients MUST NOT infer ordering | MUST (on Clients, so a TCK must not infer it either) | agent-client-protocol `docs/protocol/v2/draft/prompt-lifecycle.mdx:407` |
| 2 | Respond successfully once inserted, MUST NOT respond before insertion | MUST | prompt-lifecycle.mdx:350 |
| 3 | User-message updates use the returned `messageId` and MUST NOT precede insertion. Clients tolerate them before or after the response | MUST | prompt-lifecycle.mdx:371 |
| 4 | Rejected-before-insertion prompt: error response and no user-message updates | MUST | prompt-lifecycle.mdx:432 |
| 5 | MUST NOT reject a prompt only because foreground work is active (ACP-PROMPT-209) | capability:`capabilities.session` (MUST) | prompt-lifecycle.mdx:419 |
| 6 | `session/cancel` answers received-but-not-inserted prompts `-32800` (ACP-CANCEL-214) | capability:`capabilities.session` (MUST) | prompt-lifecycle.mdx:423,1471 |
| 7 | A key that was already inserted: no second insertion, respond with that `messageId`. A pending key: same outcome as the first request (ACP-PROMPT-215) | capability:`capabilities.session` (MUST, prompt-lifecycle.mdx:458) | prompt-lifecycle.mdx:469-472,476 |
| 8 | A successful response is not an idle signal | informative | prompt-lifecycle.mdx:407 |

## Details

### What the fixture produces under Python SDK 1.1.0 (no sleep)

`prompt()` spawns `_run_turn` and returns at once (`cross-check/python_v2_agent.py:172-174`). The second prompt (not `wait_for_cancel`) runs a full turn in a few awaits: `user_message(M2)`, `running`, `agent_message_chunk`, `idle(end_turn)` (`python_v2_agent.py:195-221`). With SDK 1.1.0 these are written before the handler's response, so the TCK reads:

```
running(1) -> [TCK sends prompt 2] -> user_message(M2) -> running -> chunk -> idle(end_turn) -> response(2){messageId: M2}
```

`run_prompt` ends the first turn at that idle (the first idle after an active state once response(1) is read, `_helpers.py:2785-2793`). That happens before `cancel_after_action` (the quiet period) runs out, so no `session/cancel` is sent and `cancelled_at_index` is `None`.

### How the helper classifies the run (`src/tck/v2/conformance/_helpers.py`)

- `_helpers.py:3233-3236` (docstring): "a second prompt answered before the first turn ended ... was answered while that work was active ... Anything else is `not_exercised`".
- `_helpers.py:3307`: `end_index = turn.idle_index` (here, the idle of the merged foreground work).
- `_helpers.py:3309-3313`: the result is `inserted`/`rejected` only if `response_index < end_index`. That is false here.
- `_helpers.py:3314-3318`: `cancel_index is None`, so `not_exercised = "the first prompt's work ended on its own before the second prompt was answered"`.

The inference is sound in one direction only. A response before the idle does prove the prompt was handled during active work. A response after the idle does not prove the opposite, because the spec lets the response come late (prompt-lifecycle.mdx:407). The disambiguating evidence is already in the transcript: `user_message(M2)` comes before the idle, and by prompt-lifecycle.mdx:371 insertion comes before any update for M2. So the second prompt was read and inserted before the work reported idle, and the correct outcome is `inserted`.

### Per row

| Row | SKIP site | Correct verdict for this transcript | Classification |
|-----|-----------|-------------------------------------|----------------|
| ACP-PROMPT-209 | `test_prompt.py:340-341` (`scenario.not_exercised`) | PASS: a success response is never a rejection | false SKIP, hides a PASS |
| ACP-CANCEL-214 | `test_cancel.py:659-660` | SKIP, "inserted before session/cancel, not held" (the reason `test_cancel.py:661-664` / `test_cancel.py:675-682` would give) | verdict correct, reason wrong |
| ACP-PROMPT-215 | `test_idempotency.py:189-190` | FAIL: the two keyed requests get different `messageId`s and two messages are inserted (`test_idempotency.py:197-212`). The fixture never sees the key (`cross-check/run.sh:229-231`) | false SKIP, hides a real FAIL |

The same ordering does **not** affect the `held` path. When the cancel is sent before the idle, any response order after the cancel still gives `held` (`_helpers.py:3319-3323`). An error response that arrives after the idle with no echo is genuinely ambiguous, so keeping that as `not_exercised` is justified.

### Recommended TCK fix (smallest)

In `prompt_during_active_work`, for a **success** response carrying `messageId` M:

1. Find the first `user_message`/`user_message_chunk` for `session_id` with `messageId == M` at an index after `turn.action_sent_at_index`. Call that index `echo_index`.
2. Let `insert_index = min(response_index, echo_index)`.
3. Use `insert_index` in place of `response_index` in the `inserted` test at `_helpers.py:3309-3313`, applied to successes only. Errors keep using `response_index`, because an error must have no echo (prompt-lifecycle.mdx:432) and PROMPT-207 judges that.

With this change, 214's local `echoed_before_cancel` check (`test_cancel.py:675-682`) becomes redundant but harmless. Leaving it in place is the smaller change. The docstrings and row texts that say "SKIPPED when the first prompt's work may have ended before the agent read the second prompt" stay true. Update the helper docstring at `_helpers.py:3233-3236` to say an echo counts as evidence.

Test coverage: add a repo fixture variant (under `tests/fixtures/agents/v2/`) that writes the turn's updates and idle before the prompt response. It should give PROMPT-209 PASS, CANCEL-214 SKIP ("inserted"), and PROMPT-215 FAIL or PASS according to its idempotency support. Without such a fixture the new branch is never run.

### The fixture sleep

`python_v2_agent.py:184-186` (`_RESPONSE_HEAD_START_SECONDS = 0.05`) masks the TCK gap. Calling it "a TCK limitation" is accurate, but the limitation is fixable and not inherent. Recommendation: do both, in order.

1. Land the TCK fix and the repo fixture.
2. Then remove the sleep and re-run the cross-check. The expected baseline is unchanged: PROMPT-209 PASS, PROMPT-215 FAIL, CANCEL-214 SKIP. Removing it makes the cross-check exercise the order SDK 1.1.0 really produces.

Risks:
- The sleep's comment ("Let `prompt`'s response go out before the turn's first update") suggests other rows may depend on response-first order. Diff the full cross-check baseline before and after removing it, not just these three rows.
- A 0.05 s sleep is a timing hack. Under CI load the order can still flip, so with today's TCK these rows can flake between their real verdict and SKIP. The TCK fix removes that flakiness for these rows.

## Testability notes

- Conforming agent with a late response: echo(M) and the idle come before response(M). After the fix this is `inserted` and PROMPT-209 PASSes. Today it is a SKIP.
- Non-conforming agent (rejects during active work) with a late error response after the idle: still SKIP. It cannot be told apart from rejecting after the work ended, and that is not a PROMPT-209 violation. This is unavoidable.
- An echo before the response is client-observable evidence of insertion only because of prompt-lifecycle.mdx:371. An agent that emits an echo for M and then answers M with an error breaks prompt-lifecycle.mdx:350/432. Leave that to PROMPT-207; the helper should not classify on it.

## Discrepancies

None between spec documents. The TCK's helper assumption (`_helpers.py:3233-3236`) conflicts with prompt-lifecycle.mdx:407. It errs toward SKIP, never toward a false PASS or FAIL. Elsewhere `run_prompt` already honors prompt-lifecycle.mdx:407 (`_helpers.py:2492-2497`).

## Open questions

- Fixture defect, adjacent and not routed here: `_run_turn` overwrites `self._cancel_events[session_id]` for overlapping turns and pops it in `finally` (`python_v2_agent.py:188-224`). After the second prompt's turn ends, the first `wait_for_cancel` turn can no longer be cancelled and sends a second idle only after the 60 s fallback. The fixture also reports idle while that first turn is still pending. This may matter for any row that cancels after a mid-turn prompt.
- I did not verify the Python SDK 1.1.0 write order in the SDK source. It comes from the brief.
