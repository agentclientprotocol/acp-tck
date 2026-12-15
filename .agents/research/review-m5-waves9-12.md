# Review M5: waves 9-12 (V2-i, F5, V2-jk, V2-lm, V2-n, V2-o, V2-p, V2-qrs)

Range: `81c9ddb~1..eec4809`, product commits 81c9ddb, 3f40135, 2cb99d2, 297b960, 6bfc9d4, 188397b, 92870e5, eec4809
(`chore:` commits ignored). Spec checked at 6cfd016a. Counts: 0 blocker, 1 should-fix, 7 nit.

Narrowed runs, all green (`-n 8`): `tests/v2/cli/session_config`, the v1/v2 session_titles CLI tests,
`tests/v2/cli/tool_calls/test_permission.py`, `tests/v1/cli/connection_setup/test_quota.py`, `tests/v1/test_quota_rows.py`,
`tests/v1/test_rewind_rows.py` (118 passed); fork/cursor/subagent subsets of `tests/v2/cli/session_replay/test_cursors.py`,
`tests/v2/cli/subagents`, `tests/v2/cli/session_lifecycle/test_session_capabilities.py` (71 passed);
`tests/v2/cli/session_replay/test_rewind.py`, `tests/v2/cli/client_capabilities`, `tests/v2/test_rewind_rows.py`,
`tests/v2/cli/connection_setup/test_quota.py`, `tests/v2/test_quota_rows.py` (31 passed); `tests/v2/cli/wire_format/test_content.py`,
`test_enums.py`, `tests/v2/cli/tool_calls/test_patches.py`, `tests/v2/cli/session_config/test_slash_commands.py`,
`tests/v2/test_helpers.py`, `test_open_enums.py`, `test_validation.py`, `test_registry.py` (342 passed).

## Checked and found sound (no finding)

- Every new or changed row's tier, gate and citation against 6cfd016a: LIST-210 (A, `session-list.mdx:114,134-136`),
  LIST-005 (C `capabilities.session.additionalDirectories`, `overview.mdx:324`); CONFIG-208/213/214/215/216, OPTIONS-003/012/201
  (`session-config-options.mdx:96-97,155,244,248,250,254,290,553`, `overview.mdx:273,289`, `error.mdx:56,72`);
  FORK-005/006/007/201..204, CURSOR-003, PROMPT-217 fork variant (`session-fork.mdx:6,103,107,115,119,122,125,129,134`,
  `prompt-lifecycle.mdx:480,985-987,1001-1004,1023`); SUBAGENT-001/007/008/009/018/202/203/204; CLIENTCAP-010/011, REWIND-001..004
  (`initialization.mdx:272-277`, `prompt-lifecycle.mdx:988,1021,1023,1031`, `overview.mdx:296,363`); QUOTA-001/003, STATUS-001
  (`initialization.mdx:314-319,383-386`, `overview.mdx:367`, `error.mdx:71`); PATCH-205/213/214/217 (PATCH-217 C
  `capabilities.session`, primary `overview.mdx:324`, per D86), COMMANDS-201 (`slash-commands.mdx:113,124`), ENUM-201 with
  ContentBlock/Role/IconTheme (`content.mdx:38`, `extensibility.mdx:242`), CONTENT-201/202.
- Shared-id text against v1 (`docs/requirements.md:13-26`): LIST-005, OPTIONS-012, FORK-005/006/007, REWIND-001..004,
  CLIENTCAP-010/011, QUOTA-001/003, STATUS-001 copy v1 with only the reported, intended differences.
- F5 closes every M4 finding (`action_cancels=False` in both `run_prompt`s, TITLE-007 SKIP only on `permission_cancels` with
  regression fixtures, v1 QUOTA-003 updates-only, PERM-001 earlier requests, REWIND-003 re-advertise guard, SYSPROMPT-004
  separate connections, JSONRPC-001 `overview.mdx:324`); the new `docs/mock-client.md` paragraph matches the code.
- Decision conformance: FORK-005 WARNs without a fork end cursor; FORK-006/007 SKIP when the first prompt is missing;
  QUOTA-003 compares an update only with the previous update; STATUS-001 and QUOTA-001 keep `AUTH-GATED:`; CONFIG-213,
  CONTENT-201/202, QUOTA-003 skip a direct `-32000` without it.
- META-202 removal is complete: no hit for `META-202`, `rejects_malformed_meta` or `extensibility.mdx:77` outside `.agents/`.
- New enum sets (`AVAILABLE_COMMAND_INPUT_TYPE`, `CONTENT_BLOCK_TYPE`, `ROLE`, `ICON_THEME`) are asserted against the schema;
  `content_block_unprefixed_type` FAILs only ENUM-201 (no SCHEMA-001/PROMPT-002 cascade).
- Ledger edits (fork-at-cursor narrowed, session/status narrowed, D51 #3/#6), no v1/v2 cross-imports, no `.agents/`
  references in product files.

## Answers to the brief's specific items

1. **D18:** no v2 fixture emits `"changes": []`. Every `changes` literal in `tests/fixtures/agents/v2/**` (incl. `_base.py`
   and the 5 diff fixtures) has exactly one entry, and no subclass builds or empties `changes` at runtime. Confirmed by reading.
2. **PATCH-214, `--- /dev/null` without `new file mode`:** leaving it unjudged is right. Git's `-p` format
   (`tool-calls.mdx:669-670`) always writes `new file mode` for an add, so such a section is not Git output; the plan's literal
   "none of these = modify" would false-FAIL a correct `add` entry, and reading it as `add` is an inference that D86's
   "unambiguous headers only" excludes. Cost: such a section next to a `modify` entry goes unjudged. See finding 5 for a
   different header case that is judged and can mislead.
3. **`test_content.py:58-62`, `entry` possibly unbound:** not a bug. The `except AgentTimeout:` branch calls `pytest.skip`,
   which always raises, so `entry` is bound whenever `Reply(entry)` runs. Pyright does not know `skip` is `NoReturn`; the same
   pattern appears 16 more times in `src/tck/v2/conformance`.
4. **v1 `cursor_anchor_moves` -> REWIND-003 cascade not ported:** the reasoning holds. `#/$defs/SessionRewound` says the
   agent sends no `cursor_update` for invalidated cursors, and `prompt-lifecycle.mdx:985-987` / `session-fork.mdx:122` require
   an end cursor only at the end of foreground work or a replay, not after a rewind. The v1 cascade is a fixture artefact (v1
   `_rewind_history` re-records an end cursor under the shared id `cur-shared`, making the id valid again). v2's
   `tests/fixtures/agents/v2/_cursors.py` drops the target id and announces nothing until the next idle/replay, so a repeat
   gets `-32602`. Confirmed by running `acp-tck --protocol-version 2 -k "test_rewind or test_cursors or test_client_capabilities"`
   on v2 `cursor_anchor_moves.py`: REWIND-001..004 PASS; only CURSOR-001 FAILs (plus the FORK-005 WARN).
5. **CONTENT-201/202 own login + `session/new`:** real duplication, but nothing shared to reuse. Every public helper in
   v2 `_helpers.py` (`connected_agent`, `login_if_needed`, `validate_login_method_id`, `new_session(_result)`,
   `skip_if_auth_required`) adds `AUTH-GATED:`. Unmarked variants exist only as private copies (`test_authentication.py:513-540`,
   `test_permission.py:59-74`, inline in QUOTA-003), so this is the 3rd/4th copy. The new helper behaves correctly (login
   timeout/error, unadvertised or `terminal` method, `-32000` all SKIP unmarked). Candidate for an unmarked shared helper in
   slice X(b) (see finding 3).
6. **README / docs:** the README "What is covered" v2 lines added by these slices (list order, config, fork, subagents,
   rewind, quota/status, content hints, patches/locations) and the `docs/writing-tests.md` domain table (`quota`, `content`
   v2-only, `rewind`) and `docs/mock-client.md` edits match the code. The only doc drift is in fixture docstrings and row
   text (findings 2, 6, 7).

## Findings

### 1. should-fix: FORK-006 counts updates for the fork session as a leak into the source

- Where: `src/tck/v2/conformance/test_session_capabilities.py:2904`
  (`... or any(fork_text in entry.text for _, entry in updates)`); `updates` comes from `resume_session`
  (`src/tck/v2/conformance/_helpers.py:290-345`), which collects every `session/update` regardless of `params.sessionId`.
- Defect: the "anywhere in the replay" scan reads raw text of all updates read during the source's `session/resume`,
  including ones addressed to the fork.
- Failure scenario: a conforming agent that titles sessions asynchronously from the first prompt sends
  `session_info_update {title: <fork prompt text>}` for the fork after the fork's idle; it lands while the source is being
  resumed. FORK-006 (CAPABILITY) FAILs and the verdict becomes NOT CONFORMANT, with a message saying "the replay of the source
  session contains it" while the printed replayed user messages show only the source text. Confirmed by running a throwaway
  probe (conforming_full plus a late title update for the other session just before the resume response):
  `ACP-FORK-006 FAIL ... replay of the source session 'sess-0001' contains it`, `ACP-FORK-007 PASS`.
- Direction (not applied): scan only entries whose `params.sessionId` is the source.
- Severity: should-fix (false FAIL of a CAPABILITY row; needs a late update in that window). Confidence: confirmed by running.

### 2. nit: fixture docstrings still say "FAILs exactly" / "Conforming" for fixtures that now also WARN FORK-005

- Where: `tests/fixtures/agents/v2/fork_rejects_null_cursor.py:6` (new; says FAILs exactly `ACP-FORK-201`, CLI test
  `test_fork_rejecting_a_null_cursor_fails_fork_201_only` asserts `{ACP-FORK-201, ACP-FORK-005}`);
  `key_scoped_across_fork.py` (new; "FAILs `ACP-PROMPT-217` only", advertises fork with no cursors);
  `fork_copies_background_work.py`, `fork_omits_config_options.py`, `fork_requires_active_source.py`,
  `fork_session_not_active.py`, `fork_unknown_source_invalid_params.py` (CLI sets include `_NO_CURSORS_WARN`);
  `keeps_background_work.py` and `exposes_subagent_full.py` ("Conforming fixture", CLI set `{ACP-FORK-005}` / now advertises
  fork without cursors); v2 `cursor_anchor_moves.py` ("Violates ACP-CURSOR-001 only", but `tests/v2/cli/session_replay/test_cursors.py:20`
  expects the WARN too).
- Defect: only `forks_without_cursors.py` got the new "near-conforming, FORK-005 WARN" wording (state.md records "docstrings
  not updated").
- Failure scenario: a contributor trusts a docstring, drops `_NO_CURSORS_WARN` from a CLI set, and the test goes red; or
  reads these as FORK-005-clean fixtures.
- Severity: nit. Confidence: confirmed by reading.

### 3. nit: new ADVISORY rows still SKIP with `AUTH-GATED:` through shared setup helpers

- Where: LIST-210 `src/tck/v2/conformance/test_session_capabilities.py:1426` (via `new_session` -> `new_session_result` ->
  `skip_if_auth_gated`, `src/tck/v2/conformance/_helpers.py:269`; its docstring at
  `test_session_capabilities.py:1434` says it never uses the marker); CONFIG-213 in
  `src/tck/v2/conformance/test_session_config.py` (via `_advertised_config` / `_new_session_full_result`); QUOTA-003
  `src/tck/v2/conformance/test_quota.py:99` (via `connected_agent`, whose `--auth-method` login failure/timeout SKIPs marked).
- Defect: only a `-32000` on the row's own request skips unmarked; setup-step auth failures carry `AUTH-GATED:`, against the
  convention in `.agents/state.md:84`. Also, LIST-210 and QUOTA-003 (`test_quota.py:105-106`, same as v1) turn a non-`-32000`
  `session/new` error into a WARN of the list-order / quota row.
- Failure scenario: an agent requiring auth for `session/new` gets ADVISORY SKIPs marked `AUTH-GATED:` (verdict unchanged,
  since the same `-32000` already blocks CAPABILITY rows); an agent answering a plain `{cwd}` `session/new` with `-32602` gets
  a LIST-210 WARN for a `session/new` problem.
- Severity: nit; belongs with slice X(b) (`.agents/state.md:88`), together with the unmarked-helper consolidation in item 5.
  Confidence: confirmed by reading.

### 4. nit: SUBAGENT-202 row text says an omitted `stopReason` FAILs, but the race window excuses it

- Where: `src/tck/v2/conformance/_child_cancel.py:620` (`race_plausible(state.get("stopReason"))`; `race_plausible(None)` is
  True, `src/tck/v2/conformance/_helpers.py:1997-2002`) vs the `ACP-SUBAGENT-202` text at `src/tck/v2/requirements.py:810`.
- Defect: the text allows the race excuse only for "a stop reason it could have reached on its own" and says omitted/`null`
  FAILs; the code excuses an omitted reason within `quiet_period` of the cancel. `docs/mock-client.md` already states the code's
  behaviour, and it is defensible (`prompt-lifecycle.mdx:1216` lets an agent omit the reason when it cannot tell).
- Failure scenario: a cascaded child sends `{"state":"idle"}` 0.3 s after the parent's cancel; the row SKIPs while its text
  promises a FAIL.
- Severity: nit (text drift). Confidence: confirmed by reading.

### 5. nit: PATCH-214 judges each `diff --git` section alone, so a same-path two-section patch FAILs

- Where: `src/tck/v2/conformance/_helpers.py:947` (`git_patch_section_operations`), used at
  `src/tck/v2/conformance/test_patches.py:515`.
- Defect: Git writes a type change (file -> symlink) as a `deleted file mode` section plus a `new file mode` section for the
  same path, and an undetected rename as delete A + add B. `tool-calls.mdx:636-637` make these one `modify` (with `fileType`)
  or one `move` entry. The helper returns `[(path,'delete'), (path,'add')]` and PATCH-214 (CAPABILITY) FAILs.
- Failure scenario: an agent that builds `patch` from `git diff` for a turn that replaces a file with a symlink gets
  NON-CONFORMANT. The literal "describes only those paths and operations" (`tool-calls.mdx:633`) arguably supports the FAIL,
  and "Git can produce most of this" (`tool-calls.mdx:680`) arguably does not; a passive one-prompt turn rarely hits it.
- Direction (not applied): don't judge a path named by more than one section, or ask the orchestrator to settle the reading.
- Severity: nit. Confidence: confirmed by running the helper; false-FAIL status depends on the spec reading.

### 6. nit: row text omits SKIP conditions the tests have

- Where: `ACP-CONFIG-213` (`src/tck/v2/requirements.py:4416`) does not list the `_pick_settable_option` SKIP
  (`src/tck/v2/conformance/test_session_config.py:139-150`: first option has no other value or a custom type), which
  CONFIG-216's text does list; `ACP-QUOTA-003` (`src/tck/v2/requirements.py:2043`) does not list the
  no-`capabilities.session` SKIP (`src/tck/v2/conformance/test_quota.py:94-96`, the intended v1 difference).
- Failure scenario: an agent whose first config option is `_custom`, or that advertises `quota` without `session`, gets a
  SKIP its row text does not explain.
- Severity: nit. Confidence: confirmed by reading.

### 7. nit: bare citations without a file name in new docstring text

- Where: `src/tck/v2/conformance/test_patches.py:488-489` (`(:688-690)`, `(:632-633)`; new in eec4809).
- Defect: violates AGENTS.md "Citing sources" (`file.mdx:line`). No runtime effect; slice D's bare-citation sweep should
  include it.
- Severity: nit. Confidence: confirmed by reading.

### 8. nit: `is_iso8601_timestamp` rejects valid reduced-precision ISO 8601 forms

- Where: `src/tck/v2/protocol.py:178-196` (used by CONTENT-202).
- Defect: `2025-01`, `2025`, ordinal `2025-012`, week date `2025-W02-7`, hour-only `2025-01-12T15Z` are rejected though the row
  text says "an ISO 8601 date or date-time".
- Failure scenario: an agent sending `lastModified: "2025-01"` gets a CONTENT-202 WARN (ADVISORY; verdict unaffected).
- Severity: nit. Confidence: confirmed by running the helper.

## Follow-ups (not defects in this range)

- `.agents/state.md` V2-n note justifies the v1/v2 SUBAGENT-018 text difference with "fork is v2-only". v1 has the same
  unstable rule (`docs/protocol/v1/draft/session-fork.mdx:130`, `docs/protocol/v1/draft/subagents.mdx:433,492`). D66 was
  decided v2-only, so the code is fine, but slice X should not accept the shared-id difference on that premise.
