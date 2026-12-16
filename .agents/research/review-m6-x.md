# Review M6: F6 (M5 review fixes), X1 (id alignment), X2 (ADVISORY never `AUTH-GATED:`)

Range: `7ad098c~1..ef90eb0` on `spec-update-6cfd016`, `chore:` commits ignored (7ad098c, 64836a4, ef90eb0).

## Summary

- Blockers: 0. Should-fix: 1. Nits: 5.
- X2 works per test: the contextvar is set in the function-scoped autouse fixture
  (`src/tck/common/plugin.py:436-443`) before any test-requested fixture runs, it reaches async tests (the CLI tests
  `tests/v{1,2}/cli/connection_setup/test_authentication.py` prove it), and `acp-tck` runs with `-p no:xdist`
  (`src/tck/__init__.py:169-170`), so worker isolation does not come up. No conformance code still hardcodes the
  `AUTH-GATED:` string: the only literal hits are docstrings and row texts. Tests with no `requirement` marker keep
  the marker (`not tiers`). The one gap is the per-run shared connections (finding 1).
- X2 behaviour change (check 2): PERM-206, CONTENT-20x and LIST-210 now go through `new_session` and
  `login_if_needed`. A `-32000` from the setup `session/new` therefore FAILs (WARN) when `--auth-method` was given or
  no `authMethods` are advertised. That matches `docs/writing-tests.md:87-89` ("FAIL when an agent defect breaks the
  test's own setup") and the `-32000` excuse rule every MANDATORY/CAPABILITY test already follows. MCP-203/204/205
  call `skip_if_auth_required` on their own `session/new`, and that helper always ends in a plain SKIP. So the MCP
  rows still SKIP on every `-32000`; only the marker changed, and they never WARN. Both are consistent.
- X1: no `FORK-20[123]` or `META-203` remains outside `.agents/` (`git grep` at ef90eb0). The v2 FORK-001 `-32000`
  SKIP, the STATUS-001 rationale (v1 `error.mdx:53` SHOULD, v2 `error.mdx:56` MUST, both checked at 6cfd016), the
  OPTIONS-013 `data.sessionId` check with its new defect fixture, and the v1 SUBAGENT-018 fork probe all match the
  upstream text (`docs/protocol/v1/draft/session-fork.mdx:130`, `subagents.mdx:433,436,492`).
- F6: FORK-006 now scans only updates addressed to the source session. The PATCH-214 multi-section rule and the
  ISO 8601 parser match the decisions. Edge cases I ran by hand found no false accept or reject that matters, except
  finding 3.
- Narrow run (v1/v2 auth CLI tests, v1 subagents and options CLI tests, v2 session-capabilities CLI tests,
  `tests/v2/test_validation.py`, `tests/v2/test_helpers.py`): 482 passed.

## Findings

### 1. should-fix: a shared per-run connection caches the first test's SKIP, marker included, for every row

- Where: `src/tck/v1/conformance/_subagents_connection.py:120-133` (`cache["error"] = exc` / `raise cache["error"]`).
  The same pattern is in `src/tck/v2/conformance/test_subagents.py:206,220`, `test_item_controls.py:92,104`,
  `test_cursors.py:142,147`, `test_prompt_suggestions.py:95,100`, `test_subagent_controls.py:73,85` and
  `_rewind_connection.py:181,186`, and in the v1 counterparts (`test_cursors.py:126,131`,
  `test_prompt_suggestions.py:112,117`, `test_subagent_controls.py:58,68`, `_rewind_connection.py:177,182`). The
  marker itself is decided per test at `src/tck/common/plugin.py:436-440`.
- Defect: the cached `Skipped` exception carries the message that `auth_gate_prefix()` built for whichever test
  opened the connection. Every later row re-raises it unchanged, whatever its own tier.
- Failure scenario, confirmed by running:
  - Full run: `uv run acp-tck -- python tests/fixtures/agents/v1/gated_by_auth.py`. These ADVISORY rows SKIP *with*
    `AUTH-GATED:`: v1 ACP-SUBAGENT-011, 012, 013, 014, 018 and 020. In the v2 run they are ACP-SUBAGENT-011..014,
    018, 201, 207, ACP-CURSOR-004, ACP-SUGGEST-004 and ACP-TOOLCANCEL/TERMCANCEL-205, 207, 209, 211. This
    contradicts the X2 decision ("neither on their own probes nor in shared setup"), `docs/requirements.md:115` ("A
    test that binds only `ADVISORY` rows never carries the marker"), `docs/writing-tests.md:98-101` and
    `README.md:162`.
  - The reverse: `uv run acp-tck --protocol-version 2 -k "test_final_tool_call_request_gets_invalid_params or
    test_unknown_tool_call_request_is_rejected" --report-json r.json -- python
    tests/fixtures/agents/v2/gated_by_auth.py`. The ADVISORY ACP-TOOLCANCEL-205 opens the connection, so the
    CAPABILITY ACP-TOOLCANCEL-206 SKIPs *without* the marker. `blocked_by_auth` is `false` and the AUTH-GATED hint
    is missing. The verdict is still NOT CONFORMANT here only because the scoped run leaves MANDATORY rows
    NOT_TESTED.
- Verdict impact today: none in a full run, because other rows still set `blocked_by_auth`. The per-row messages,
  the docs' guarantee and `blocked_by_auth` in scoped runs are wrong.
- Severity: should-fix. Confidence: confirmed by running.

### 2. nit: FORK-006 row text still says every replayed line is judged

- Where: `src/tck/v2/requirements.py:3900` ("Judged on the text of the replayed user messages and on every replayed
  line") vs `src/tck/v2/conformance/test_session_capabilities.py:2898-2903`, which now reads only messages whose
  `params.sessionId` is the source (F6 decision).
- Failure scenario: a reader or an agent author expects a leak in an update for another session to FAIL the row,
  but `fork_title_update_lands_late.py` shows it PASSes. The row text no longer describes the check.
- Severity: nit (text drift). Confidence: confirmed by reading.

### 3. nit: the PATCH-214 split-rename exemption is computed from the already-filtered section list

- Where: `src/tck/v2/conformance/_helpers.py:990-1003`. `git_patch_split_rename_targets` gets
  `git_patch_section_operations`' output, which already dropped every path named by two sections. It is used at
  `src/tck/v2/conformance/test_patches.py:519-521`.
- Defect: when the old path of an undetected rename is also re-created (the "file moved and replaced by a new one"
  case that `tool-calls.mdx:636-637` names), its `delete` section is filtered out before the exemption looks for it.
  The new path's `add` section is then judged against the `move` entry.
- Failure scenario, confirmed by running the helpers: Git with break-rewrites and no rename detection (`-B`, no
  `-M`) emits delete `/r/old`, add `/r/old`, add `/r/new` for `changes = [{path:/r/new, oldPath:/r/old, move},
  {path:/r/old, add}]`. The helpers return `[('/r/new','add')]` and an empty exemption set, so PATCH-214
  (CAPABILITY) FAILs on a patch the decision meant to leave unjudged. Rare; it needs that Git mode.
- Related, plausible: the exemption skips the new path for any section operation, not only `add`. A delete-old plus
  modify-new pair against a `move` entry also goes unjudged.
- Severity: nit. Confidence: confirmed by running (the scenario's Git output is plausible).

### 4. nit: the new v1 `session/fork` child probe runs before `close`/`delete`, so a fork that never answers hides SUBAGENT-019

- Where: `src/tck/v1/conformance/_subagents_connection.py:218-231`. The fork probe is appended before
  `session/close`/`session/delete`, and the first unanswered probe stops every later one
  (`answering = response is not None`).
- Failure scenario: an agent that advertises `fork` and `close` and leaves `session/fork` for a child unanswered
  waits a full `--timeout`. Then the `close`/`delete` probes are never sent, so ACP-SUBAGENT-019 (CAPABILITY) SKIPs
  "no ... probe ... was answered". Before X1 it was judged. Putting the fork probe last would keep 019's coverage.
- Severity: nit. Confidence: plausible (read, not run).

### 5. nit: INFORMATIONAL tests also lost the marker, beyond the X2 decision and undocumented

- Where: `src/tck/common/plugin.py:353,439` (`_NON_VERDICT_TIERS = (Tier.ADVISORY, Tier.INFORMATIONAL)`).
- Defect: the decision and the docs (`docs/writing-tests.md:98`, `docs/requirements.md:115`, `README.md:162`) speak
  of ADVISORY rows only. INFORMATIONAL tests now SKIP unmarked too: v1 ACP-INFO-PARSE-001, INFO-INVALIDREQ-001,
  SHUTDOWN-001, STDERR-001, and v2 ACP-CANCEL-204, INFO-BACKGROUND-201/202, INFO-CANCEL-201, INFO-CONCURRENT-201
  (seen in the `gated_by_auth` runs). The behaviour is defensible, since INFORMATIONAL rows never affect the
  verdict.
- Failure scenario: a contributor reading the docs expects an INFORMATIONAL test's auth SKIP to block, and a CLI
  test asserting that would go red.
- Severity: nit (scope and docs drift). Confidence: confirmed by running.

### 6. nit: stale wording

- `src/tck/common/plugin.py:385`: the `skip_if_login_times_out` docstring still says "The SKIP blocks the verdict
  like any other auth gate". That is no longer true for an ADVISORY or INFORMATIONAL test.
- `src/tck/v2/conformance/test_session_capabilities.py:2716`: the section header reads
  `# --- session/fork (ACP-FORK-001..205, unstable) ---`, a range across two numbering schemes (FORK-004/005 are
  not in that section). The module docstring at the top of the same file has it right.
- Severity: nit. Confidence: confirmed by reading.

## Checked, no finding

- ISO 8601 (`src/tck/v2/protocol.py:177-252`). Reduced precision, ordinal and week dates, hour-only times, `24:00`,
  a leap second, and basic/extended offsets all behave as the CONTENT-202 decision says. It rejects mixed
  basic/extended date-time and times on a date that does not name a day. Only minor leniencies remain, and none
  matters for an ADVISORY row: `:60` is accepted at any minute, `0000-W01` is rejected while `0000-01-01` is
  accepted, and a basic date-time with an extended offset (`20250112T150058+02:00`) is rejected while the reverse
  mix is accepted.
- `docs/requirements.md:18-19`: the 2xx clarification matches the X1 decision.
- v1 `exposes_subagent_full.py` now advertises `fork`. Its `-k` scope stays `test_subagents` and
  `test_client_capabilities`, and its siblings inherit the `-32602` child answer. The new `child_fork_accepted.py`
  FAILs exactly SUBAGENT-018, as its docstring says.
- README/docs updated for X1 and X2 (`README.md:139,162`, `docs/writing-tests.md:98-106`,
  `docs/requirements.md:115`), except where findings 1 and 5 contradict them.

## Follow-ups (not in this range)

- Pre-existing private `-32000` SKIPs in MANDATORY/CAPABILITY tests (e.g. v1 `test_session_capabilities.py:243`,
  `:639`, v2 `test_session_capabilities.py:2147`) SKIP without the marker. They are outside X2's scope, but they
  are the mirror image of the rule `docs/writing-tests.md:106` now states.
