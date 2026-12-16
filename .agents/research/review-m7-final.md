# Review: M7 final (F7, C, D, F8, P, F9)

Range: `7602ca4~1..d6fc74a` on `spec-update-6cfd016`. `chore:` commits that only touch `.agents/` were skipped.
Both `chore(cross-check)` commits (fbbe81f, 72c1fbc) were reviewed.

Result: **0 blockers, 2 should-fix, 4 nits.**

## What I verified (no finding)

- **D: the v2 expected-skip sets are equal before and after.** I evaluated the old and new sets with a script that
  loads both revisions through `git show` (`90fd416~1` against `90fd416`):
  - `_CONFORMING_EXPECTED_SKIPS`, `test_prompt.py`'s `_NOT_ADVERTISED_OR_EXERCISED_SKIP_IDS`, the `expected_skips`
    local in `test_batch.py::test_v2_emits_batch_updates_fails_transport_001_only`, v2 `test_conforming.py`'s
    `_FULL_EXPECTED_SKIPS`, and both v1 `test_conforming.py` locals now built on `_FULL_EXPECTED_SKIPS` are all
    equal, with an empty symmetric difference.
  - The new grouping (`_NO_SUBAGENT_…`, `_RICH_TURN_…`, `_PLAIN_TURN_…`, `_NO_PERMISSION_FLOW_…`) is readable, and
    each group has a comment giving its reason.
- **F9 helper (`src/tck/v2/conformance/_helpers.py:3217-3354`).** It cannot turn a real `rejected` or `held` case
  into `inserted`:
  - An error response sets `rejected` before the echo lookup, and the echo shortcut runs only when `not rejected`.
    So an echo for M followed by an error is judged on the error's own index, as before.
  - `_first_echo_index` matches only the `messageId` of this response's `result`, only for this `session_id`, and
    only RECEIVED lines after `action_sent_at_index`. Echoes of another message, of another session, or from
    before the second prompt was sent do not count. A later re-sent echo is irrelevant because only the first one
    is used.
  - A held prompt answered with a success after the cancel, with its echo also after the cancel, still fails
    `handled_index < cancel_index` and stays `held`.
  - The cited lines say what the code claims: prompt-lifecycle.mdx:371 ("MUST NOT precede insertion"),
    prompt-lifecycle.mdx:407 ("even the `idle` … may arrive before or after it") and prompt-lifecycle.mdx:1471,
    checked at spec `6cfd016a`.
  - The new unit tests and CLI tests pass (`uv run pytest -n 8` on the F9 subset: 24 passed).
- **F9 `python_v2_agent.py` cancel events.**
  - Each turn's event is registered synchronously in `prompt()`. The SDK 1.1.0 `Connection._process_message`
    creates the request and notification handler tasks in arrival order. So a `session/cancel` read after a
    prompt covers that turn, and one read before it does not, which matches prompt-lifecycle.mdx:1471.
  - `close_session` sets every event of the session and awaits a snapshot of its turns.
  - Done tasks are discarded by `add_done_callback`, and each event is discarded in `finally`.
  - No task is unreferenced while it runs. A `wait_for_cancel` turn that never gets a cancel or close still
    lingers until the 60 s fallback, as before.
- **P: pins.**
  - `git ls-remote` confirms the pins. `v5.9.0^{}` is `ba6ead7e57b622fa7bc8ceb07c9c7a93dec3ddd0` and `1.1.0` is
    `9aedba35a3d991cfebcc1e3b2d8c9cf9a335edf2`.
  - Both are the latest stable releases. Python's only newer tag is `1.2.0rc1`.
  - `pyproject.toml` and `uv.lock` say 1.1.0.
  - The four `--expect` lines in `.github/workflows/ci.yml:242-245` match `cross-check/run.sh:248-251` exactly.
  - The baseline bullets in `cross-check/README.md:55-71` match them.
- **F7/F8 auth routing.**
  - No `auth_gate_prefix()` call remains outside `plugin.py`.
  - Every shared per-run cache (`test_cursors`, `_subagents_connection`, `test_subagent_controls`,
    `_rewind_connection`, `test_prompt_suggestions`, `test_item_controls`, `test_subagents`, in both versions where
    present) re-raises through `reraise_cached`.
  - The remaining private `-32000` SKIPs are the failed or repeated login inside AUTH rows, as decided.
  - `docs/writing-tests.md:94-110` describes this accurately.
- **D citations.** A `git grep` for bare `:NNN` citations over `src tests docs README.md cross-check spec-tracker
  .github` finds none. Nothing outside `.agents/` references `.agents/`, except AGENTS.md's own rule.

## Findings

### 1. should-fix: F8's new "conforming" fixture fails a full run, because `session/list`/`session/close` rows FAIL on `-32000`

- **Where:**
  - `tests/fixtures/agents/v2/session_methods_require_auth.py:2-5`.
  - `src/tck/v2/conformance/test_session_capabilities.py:1271` (ACP-LIST-001), `:1359` (ACP-LIST-207) and `:1569`
    (ACP-CLOSE-001), among others.
- **Defect:** the fixture's docstring says "Conforming fixture, not a defect fixture". It advertises `authMethods`,
  lets `session/new` through, and answers `session/list`/`session/close` with `-32000`. That behaviour is allowed:
  "any request except `initialize`, `auth/login`, `auth/logout`, and `auth/status` may fail with `-32000`"
  (v2 authentication.mdx:197). Yet the CAPABILITY and ADVISORY rows that send those methods assert on the result
  without `skip_if_auth_gated`/`skip_if_auth_required`.
- **Failure scenario:** I ran
  `uv run acp-tck --protocol-version 2 -- python tests/fixtures/agents/v2/session_methods_require_auth.py` with
  no `--auth-method`.
  - The verdict is `NOT CONFORMANT (6 capability failures)`.
  - CAPABILITY ACP-CLOSE-001, ACP-LIST-001, 002, 003, 203 and 204 FAIL, and so does ADVISORY ACP-LIST-207.
  - Each message is `assert isinstance(msg.get("result"), dict)`, or `-32000 == -32602`, on
    `{"error":{"code":-32000,...}}`.
  - `blocked_by_auth` is false.
  - A real agent that gates only some session methods behind auth would get the same false FAILs instead of
    AUTH-GATED SKIPs.
- **Why it slipped through:** F8 only audited private `-32000` *SKIPs*, and the CLI test scopes the fixture with
  `-k` to the two ADVISORY rows. These FAIL paths were never exercised.
- **Possible fixes:**
  - Route those `session/list`/`session/close` replies through `skip_if_auth_gated(entry, method)`, which marks
    MANDATORY/CAPABILITY rows per the final decision.
  - At minimum, drop "Conforming" from the fixture docstring, which is false as written.
- **Open question:** which of the two fixes to apply is the orchestrator's call.
- **Confidence:** confirmed by running.

### 2. should-fix: the cross-check v2 agent reports `idle` while another turn's foreground work is still active

- **Where:** `cross-check/python_v2_agent.py:173,220-223`.
- **Defect:** each `session/prompt` starts an independent `_run_turn` task, and each task sends its own
  `IdleSessionStateUpdate`. A prompt sent during a `wait_for_cancel` turn therefore sends `idle(end_turn)` while
  the first turn is still running and waiting for its cancel. The session reports idle although foreground work
  is active, and it later sends a second idle (`cancelled`) with no `running` before it.
- **Failure scenario:**
  - In the `ACP-PROMPT-209`/`ACP-CANCEL-214`/`ACP-PROMPT-215`/`ACP-INFO-CONCURRENT-201` scenario
    (`prompt_during_active_work`) the sequence is:
    1. The TCK sends prompt 2 on the first `running`.
    2. The agent writes M2's `user_message`, `running`, a chunk and `idle(end_turn)`.
    3. `run_prompt` takes that idle as the end of the first turn.
    4. The helper returns `inserted`, while turn 1 is in fact still hanging and the TCK never sends
       `session/cancel`.
  - The reference-SDK leg therefore reaches its "inserted" verdicts through a state-reporting defect in the
    repo-authored fixture, and not through SDK behaviour. A future state-consistency row, or a `run_prompt` change
    that tracks the remaining work, would turn this into spurious python_v2_agent FAILs.
  - The fixture's docstring calls it "Minimal, conforming".
- **Scope:** this predates F9, which kept the concurrent turns and fixed only the shared-event overlap. Still, F9
  is the slice that reworked this code and made the second turn's updates race ahead of the response.
- **Possible fixes:** insert the mid-turn prompt into the running turn, or have only the last remaining turn send
  the idle.
- **Confidence:** confirmed by reading.

### 3. nit: the `echoed_before_cancel` branch in `ACP-CANCEL-214` is now dead except for a reused `messageId`

- **Where:** `src/tck/v2/conformance/test_cancel.py:682-690`.
- **Defect:** since F9, `prompt_during_active_work` classifies a success whose echo precedes the cancel as
  `inserted`, and the test SKIPs on that at line 662 first. The in-test check can now fire only when the echo came
  at or before `action_sent_at_index`, that is, before the second prompt was even sent.
- **Failure scenario:** a non-conforming agent answers the held prompt with a success, after the race window,
  carrying the *first* prompt's `messageId`. That violates prompt-lifecycle.mdx:403's "distinct message IDs". The
  branch SKIPs it as "inserted before session/cancel" instead of reaching the `pytest.fail` for a success after
  the cancel.
- **Fix:** delete the branch, or scan from `action_sent_at_index`.
- **Confidence:** confirmed by reading.

### 4. nit: the `ACP-PROMPT-209` row text no longer describes every PASS path

- **Where:** `src/tck/v2/requirements.py:1250-1255`.
- **Defect:** the row says the second prompt is "until the TCK's `session/cancel` … either answered with a success
  (inserted right away) or left pending (held)", and is SKIPPED when the work may have ended first.
- **Failure scenario:** since F9, a success that arrives *after* the first work's idle PASSes when its
  `user_message` came before that idle. That is exactly `answers_inserted_prompt_after_idle.py`. A reader of the
  report would expect that case to SKIP. The `ACP-CANCEL-214` text at `src/tck/v2/requirements.py:2351-2353` was
  updated for the same change, but `ACP-PROMPT-209`, `ACP-PROMPT-215` and `ACP-INFO-CONCURRENT-201` were not.
- **Confidence:** confirmed by reading.

### 5. nit: two cross-check baseline comments misdate or misstate a result

- **`cross-check/run.sh:207-209`:**
  - **Defect:** the comment says "since Rust SDK v5.9.0 it … sends `replay_complete` (ACP-RESUME-218 PASS)".
  - **Failure scenario:** the comment this replaced already recorded "ACP-RESUME-218 PASSes: testy sends
    `replay_complete`" under v5.3.0. "Since v5.9.0" also asserts a first version that was never bisected; only
    v5.3.0 and v5.9.0 were observed. The next maintainer bisecting a regression would be misled.
- **`cross-check/run.sh:150-156`** (stale, though P did not touch it):
  - **Defect:** the comment still describes "the v1-only build's ACP-INIT-003 baseline" and "the same probe that
    FAILs against a strict v1-only build".
  - **Failure scenario:** the v1 baseline is `testy=`, and line 192 says testy answers 1. P was the baseline
    refresh, so per docs/spec-updates.md:127-128 these comments should match what was observed.
- **Confidence:** confirmed by reading.

### 6. nit: the `test_cli_isolation` worker check misses a single worker

- **Where:** `tests/common/test_cli_isolation.py:33`.
- **Defect:** `created: \d+/\d+ workers` does not match xdist's singular `created: 1/1 worker`
  (`xdist/dsession.py:580,599`).
- **Failure scenario:** a leak of `-n 1`, or of `-n auto` on a one-CPU runner, passes the isolation assertion,
  because `[gw` appears only with `-v`. This is not a regression: the old `"workers" not in output` missed it too.
  `workers?` would close it.
- **Confidence:** confirmed by reading the xdist source.

## Not checked

- I did not re-run `cross-check/run.sh`. The leg needs about 11 min plus a Rust build. I relied on the slice's
  recorded "all four legs summary OK, verdicts unchanged" for the post-F9 baseline.
