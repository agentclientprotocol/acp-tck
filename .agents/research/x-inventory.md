# X inventory: id alignment (rule B) and ADVISORY `AUTH-GATED:` sweep

**Sources checked:** acp-tck `spec-update-6cfd016` @ 5c74ed8 (registries, conformance tests, CLI tests; base for
"new/changed in this update" = main 7c71c4d); agent-client-protocol spec @ 6cfd016a (`git show 6cfd016a:<path>`).
Procedure: `docs/spec-updates.md:97-112`; rules: `docs/requirements.md:13-26` (rule B), `docs/requirements.md:28-41`
(lifecycle); plan: `.agents/research/plan-final.md:1649-1690`, `.agents/research/plan-final.md:1933-1935`.
**Confidence:** high for the id inventory (every registry row compared by script, every listed pair read in full
against the spec); medium for the `AUTH-GATED:` sweep counts (static call graph by function name, see
"Method"; spot-checked by reading).

Read-only: nothing outside this file was changed.

## Answer

- **Renames (rule B):** v2 FORK-201/202/203 restate v1 FORK-001/002/003 and should take those ids. v2 FORK-204 is a
  different, v2-only rule and stays. v2 META-203 states the same rule as v1 META-002 (trace-context `_meta` keys;
  v1 SHOULD, v2 MUST) and should become META-002; this one is borderline.
- **Shared ids:** all 27 listed shared ids name one rule in both versions. Most differences are intended version
  differences (method names, `session/load` vs `session/resume`, baseline methods in v2, v1 SHOULD vs v2 MUST in
  `error.mdx`). Two pieces of text drift: the STATUS-001 tier rationale, and a SKIP clause missing from v1
  TITLE-003. SUBAGENT-018: v1 has the same child-fork rule but does not probe it. Adding the probe to v1 is optional,
  since rule B already holds.
- **Listed `2xx` rows:** none has a v1 registry row, so none can take a v1 id. PATCH-217 is the "v1 rule split into
  several v2 rows" case (v1 PROMPT-004), for which `docs/requirements.md:23-25` prescribes `2xx`. PERM-206,
  CONFIG-214 and CONFIG-216 have v1 spec text but no v1 row. The recommendation is to keep every listed row at `2xx`.
- **OPTIONS-013 / SYSPROMPT-004, INIT-215:** OPTIONS-013 and SYSPROMPT-004 are consistent with rule B, so leave
  them. INIT-215 is unused everywhere outside `.agents/`.
- **`AUTH-GATED:` sweep:** about 36 v1 and about 62 v2 ADVISORY tests can SKIP with the marker through setup
  helpers, and about 50 v1 and 77 v2 through the `--auth-method` login in `connected_agent`. Dropping the marker
  changes the verdict only where an ADVISORY row's *own* probe is the only request answered `-32000`. Confirmed
  isolated cases: v2 MCP-204 and v2 ADDDIRS-204. In every other case a MANDATORY or CAPABILITY sibling with the
  same setup already SKIPs with the marker in the same run.

## Method

- Registries were loaded from `tck.v1.requirements._DECLARATIONS` / `tck.v2.requirements._DECLARATIONS` (v1 166
  rows, v2 341 rows, 134 shared ids, 32 v1-only ids, 207 v2-only ids). Every v2-only id is `2xx`; there is no
  v2-only non-`2xx` id.
- Diffs against main 7c71c4d: 26 ids became shared in this update (AUTH-009..012, CLIENTCAP-010/011, FORK-005/006/007,
  LIST-005, OPTIONS-012, PERM-001, QUOTA-001/003, REWIND-001..004, STATUS-001, TITLE-001..007). 28 more shared ids
  had their text changed on one side. Every shared id was word-diffed v1 against v2.
- `AUTH-GATED:` sweep: an AST pass over `src/tck/v{1,2}/conformance/*.py`.
  - It marks every function that calls `pytest.skip` with an `AUTH-GATED:` string, or calls
    `skip_if_login_times_out`, and propagates the mark through calls by name (and through pytest-fixture
    arguments).
  - Category **N** is the `session/new returned -32000` skip (`skip_if_auth_gated*`, no `--auth-method` given and
    `authMethods` advertised).
  - Category **L** is the `--auth-method` login in `connected_agent` / `login_if_needed` / `v2_only_agent`
    (unusable id, error, or timeout).
  - Calls with `handshake=False`, `authenticate=False`, `advisory=True` or `mark_auth_gate=False` are honoured.
  - Callables passed as values are not followed. One known miss, corrected by hand: v2 `obtain_resumable_session`
    re-raises the marked SKIP of its `_route_just_created` / `_route_after_close` routes
    (`_helpers.py:587-594`), so RESUME-214/222 are N as well as L.

---

## 1. Plan X step 1 items

### 1.1 v2 FORK-201..204 vs v1 FORK-001..004

| v2 row | v1 row | Same rule? | Differences | Proposal |
|---|---|---|---|---|
| FORK-201 (C `capabilities.session.fork`, v2 `requirements.py:3933`) | FORK-001 (C `agentCapabilities.sessionCapabilities.fork`, v1 `requirements.py:2479`) | Yes. `session/fork` without `cursorId` (omitted and `null`) succeeds with a new id. v1 `session-fork.mdx:108,122` and v2 `session-fork.mdx:115,129` state the same MUST NOT. | v1 forks after one completed turn and lists the other rejection grounds. **v1 SKIPs a `-32000` fork reply (`AUTH-GATED:` via `skip_if_auth_required`, v1 `test_session_fork.py:115`); v2 FAILs any error (v2 `test_session_capabilities.py:2738-2740`).** | Rename to **FORK-001**. The `-32000` difference is test strictness, not a different rule (`docs/requirements.md:21-23`). Aligning it is a separate yes/no (proposal 5). |
| FORK-202 (v2 `requirements.py:3955`) | FORK-002 (v1 `requirements.py:2500`) | Yes. The forked session is active at once (v1 `session-fork.mdx:97`, v2 `session-fork.mdx:103`). | Only the turn's end differs: v1 checks for a `StopReason` response, v2 for `messageId` + idle. | Rename to **FORK-002**. |
| FORK-203 (C, v2 `requirements.py:3972`) | FORK-003 (A, v1 `requirements.py:2518`) | Yes. An unknown source gets `-32002` + `data.sessionId` (v1 `session-fork.mdx:127`, `error.mdx:53,69`; v2 `session-fork.mdx:134`, `error.mdx:56,70`). | Tier: v1 `error.mdx:53` is a SHOULD and v2 `error.mdx:56` a MUST. This is an intended per-version tier (`docs/requirements.md:16-17`). | Rename to **FORK-003**. |
| FORK-204 (v2 `requirements.py:3985`) | FORK-004 (v1 `requirements.py:2533`) | **No.** v2 FORK-204: a closed but still existing source can be forked ("The source session doesn't have to be active", v2 `session-fork.mdx:134`, v2 `error.mdx:70`). v1 FORK-004: a fork-capable agent SHOULD also advertise `loadSession` (v1 `session-fork.mdx:99`). | v1 has no "doesn't have to be active" sentence (v1 `session-fork.mdx:127`, v1 `error.mdx:69`); v1 `error.mdx:53` even covers sessions that are "not active". v2 has no `loadSession`. | **Keep** FORK-204 (v2-only) and FORK-004 (v1-only). |

v2 FORK-205 and FORK-206 (v2 `requirements.py:4001,4022`) are not listed in the plan. They have no v1 row. v1
`session-fork.mdx:93` mentions `configOptions` in the fork response without a keyword, and `background` is v2-only.
Keep both.

Blast radius of the three renames (no hits in `README.md`, `docs/`, `cross-check/`, `.github/`, `spec-tracker/`):
- v2 `requirements.py` (9 mentions, including OPTIONS-004/006 and FORK-205/206 text);
- v2 `test_session_capabilities.py` (17) and v2 `test_idempotency.py` (3);
- `tests/v2/cli/_expectations.py` (9), `tests/v2/cli/session_lifecycle/test_session_capabilities.py` (19, including
  the function names `test_fork_returns_source_id_fails_fork_201_only` at line 127, `..._fork_202_only` at line 141,
  `..._fork_201_only` at line 154 and `..._fork_203_only` at line 625),
  `tests/v2/cli/session_config/test_initial_config.py` (2), `tests/v2/cli/conforming_agents/test_conforming.py` (1),
  `tests/v2/test_registry.py` (3);
- 9 fixture docstrings under `tests/fixtures/agents/v2/` (`_base.py`, `fork_*`, `options_fork_always_fails.py`).

After the renames, v2 FORK-201..203 stay unused in this change (`docs/requirements.md:35-36`).

### 1.2 Listed shared ids: one rule each?

"Intended" means the difference follows from a version difference in the spec or in the TCK's v1/v2 harness.
"Drift" means it should be fixed.

| Id(s) | v1 / v2 tier and gate | Real differences (besides method, flag and capability-path renames) | Verdict |
|---|---|---|---|
| TITLE-001 (v1 `requirements.py:717`, v2 `requirements.py:3476`) | A / C `capabilities.session.title` | v1 asserts `data.sessionId` on the SHOULD at v1 `error.mdx:53`; v2 on the MUST at v2 `error.mdx:56`, deferred to by v2 `session-titles.mdx:109`. | Intended. Settled in state.md G6. |
| TITLE-002 | A / A | None. | Same. |
| TITLE-003 (v1 `requirements.py:755`, v2 `requirements.py:3514`) | C / C | v1 needs `close` and `list` (v2 baseline). **v2 states "SKIPs when the close fails"; v1 text omits it, but the v1 test does the same SKIP (v1 `test_session_titles.py:192-193`).** | Gate: intended. Missing v1 SKIP clause: **drift** (proposal 12). |
| TITLE-004 | C / C | Identical text. | Same. |
| TITLE-005 | C / C | v1 also needs `list` (v2 baseline). | Intended. |
| TITLE-006 | A / A | v2 sends the rename at the first active `state_update`, and `session/list` is baseline. | Intended (prompt lifecycle). |
| TITLE-007 | A / A | Idle `state_update` instead of the prompt result; v2 also SKIPs when the prompt was rejected. | Intended. |
| AUTH-009 (v1 `requirements.py:1496`, v2 `requirements.py:5067`) | A / A | v2 adds "before or after the login response" (v2 `authentication.mdx:307-311`). The v1 test also reads from before `authenticate` (v1 `test_authentication.py:381`). | Intended, wording only. |
| AUTH-010, AUTH-012 | A / A | Renames only. | Same. |
| AUTH-011 (v1 `requirements.py:1533`, v2 `requirements.py:5105`) | A / A | v2 also SKIPs without `capabilities.session`, since the probe needs `session/new`, which v2 gates on it. | Intended. |
| LIST-005 (v1 `requirements.py:513`, v2 `requirements.py:3268`) | C `…additionalDirectories` / C `capabilities.session.additionalDirectories` | v1 also needs `sessionCapabilities.list`; in v2 `session/list` is baseline (v2 `overview.mdx:324` is cited for the absolute-path MUST). | Intended. |
| PERM-001 (v1 `requirements.py:2751`, v2 `requirements.py:1568`) | A / C `capabilities.session` | v1 rule is a SHOULD (v1 `tool-calls.mdx:246`), v2 a MUST (v2 `tool-calls.mdx:350-352`). Observation: v1 watches a file not being created; v2 checks that the tool call is never `completed`. | Intended. A different observation of the same rule keeps the id (`docs/requirements.md:19-23`). |
| OPTIONS-012 (v1 `requirements.py:1086`, v2 `requirements.py:4730`) | C / C | v1 needs `close`, `list` and one of `loadSession`/`resume`/`fork`; v2 `close`/`list` are baseline. | Intended. |
| CLIENTCAP-010/011 (v1 `requirements.py:1733,1751`, v2 `requirements.py:1816,1837`) | M / C `capabilities.session` | Connections differ: v1 checks during `session/load` replay; v2 uses three no-rewind connections and the CURSOR-001 replay. v2 gates every session-traffic client-capability row on `capabilities.session` (cf. v2 CLIENTCAP-003/008, also v1 M / v2 C). | Intended. |
| REWIND-001 | C / C (`inferred:cursorRewind`) | Different client marker per version; v2 adds the probe window ("after two prompt turns and a quiet period"). | Intended. |
| REWIND-002/003/004 | C / C | Identical text. | Same. |
| QUOTA-001 | C / C | Identical text. | Same. |
| QUOTA-003 (v1 `requirements.py:2718`, v2 `requirements.py:2045`) | A / A | v2 also SKIPs without `capabilities.session`; the text explains why. | Intended. |
| STATUS-001 (v1 `requirements.py:2733`, v2 `requirements.py:2062`) | A / C `capabilities.session.status` | **The tier rationale disagrees in kind.** v1 says "The sentence has no RFC 2119 keyword, so the row is ADVISORY" and cites only v1 `error.mdx:70`. v2 gives no rationale and cites only v2 `error.mdx:71`. Both lines are keyword-less ("gets `-32002`"). The real basis is the same as TITLE-001: the general unknown-session rule, a SHOULD in v1 (`error.mdx:53`) and a MUST in v2 (`error.mdx:56`). The marker difference (v1 none, v2 `AUTH-GATED:`) follows the tier convention. | Tier: intended (G11, final). Rationale and citation: **drift** (proposal 11). |
| FORK-005 (v1 `requirements.py:2547`, v2 `requirements.py:3862`) | A / A | Prompt response vs idle `state_update`; `session/load` vs full-replay `session/resume`; v1 needs `session.cursors`, v2 no capability. | Intended. |
| FORK-006/007 (v1 `requirements.py:2572,2595`, v2 `requirements.py:3887,3909`) | C / C | Replay through `session/load` (v1, SKIP without `loadSession`) vs `session/resume` `start` (v2). v2 FORK-006 also scans every replayed line for the source only, the F6 fix; v1 is not affected (state.md "F6"). | Intended. |
| SUBAGENT-018 (v1 `requirements.py:2204`, v2 `requirements.py:754`) | A / A | v2 probes `session/resume`, `session/fork` (FAILs a successful fork) and `session/delete`, then `session/close` last. v1 probes `session/load`, `session/close`, `session/delete`. | Same rule, and a stricter v2 keeps the id (`docs/requirements.md:21-23`). v1 child-fork probe: proposal 13. |

The 28 other shared ids whose text changed on one side in this update are AUTH-006/007, CANCEL-001, CONFIG-002,
CURSOR-001/003, ERROR-001/006/008, EXT-001, JSONRPC-001/004, OPTIONS-003/004/006, PERM-002, PLAN-003, RESUME-002,
SUBAGENT-001/002/007/008/009/013/017 and SYSPROMPT-002/003. Each was word-diffed. None changed the rule on one side
only:
- v2 PERM-002 gained a stale-option probe (stricter; v2 `tool-calls.mdx:350` "in this request");
- v2 RESUME-002 gained a `null` probe;
- v2 SYSPROMPT-002/003 now assert `-32602` (D8, final);
- v2 CANCEL-001 names the pending updates;
- v1 CURSOR-003 and v2 CURSOR-003 now have identical text.

No action is needed.

### 1.3 Listed new v2 `2xx` rows: is a shared non-`2xx` id a better fit?

Reading used here: `docs/spec-updates.md:103` says a `2xx` row "that restates a v1 rule takes the v1 id", which
needs a v1 registry row to exist. No listed row has one. A v2-only non-`2xx` id would be a novelty: today all 207
v2-only ids are `2xx`. So every listed row stays `2xx` unless a v1 row is added first.

| v2 row | v1 spec counterpart (at 6cfd016a) | v1 row? | Proposal |
|---|---|---|---|
| PERM-206 (A, v2 `requirements.py:1656`; v2 `prompt-lifecycle.mdx:1128`) | **Yes, same SHOULD word for word:** v1 `prompt-turn.mdx:739`. | No. | Keep `2xx`. Borderline: the only way to share is to add a v1 ADVISORY row (new test) and rename both to a new shared id. That is scope beyond X (`docs/spec-updates.md:103-104`). |
| STATE-211 (v2 `requirements.py:1196`) | None. `state_update` does not exist in v1 docs (`git grep state_update` on `docs/protocol/v1/draft`: no hit). | No. | Keep. |
| JSONRPC-203 (v2 `requirements.py:2535`; v2 `overview.mdx:20`) | None. v1 `overview.mdx` has no null-id sentence; v1 `error.mdx:29` only defines `-32600`. | No. | Keep. |
| SESSION-210 (v2 `requirements.py:2632`) | None (`state_update` is v2-only). | No. | Keep. |
| MCP-205 (v2 `requirements.py:4174`; v2 `session-setup.mdx:660-661`) | Partial. v1 `session-setup.mdx:508` describes "The absolute path to the MCP server executable" but has no rejection sentence. | No. | Keep. |
| TOOLCANCEL-212 / TERMCANCEL-212 (v2 `requirements.py:5637,5868`) | None. v1 has no `tool_call/cancel` / `terminal/cancel`. | No. | Keep. |
| CANCEL-215/216 (v2 `requirements.py:2358,2380`; v2 `prompt-lifecycle.mdx:1451,1471,1487`) | None. v1 `prompt-turn.mdx:836,847` cover the cancelled response only, nothing about a later prompt. | No. | Keep. |
| PERM-205 (v2 `requirements.py:1640`; v2 `tool-calls.mdx:346`) | None. v1 `tool-calls.mdx:248` covers an unrecognised *outcome* (v1 PERM-002), not an error response. | No. | Keep. |
| PATCH-217 (v2 `requirements.py:5424`) | **Yes, as part of v1 PROMPT-004** (M, v1 `requirements.py:334`: `locations[].path`, `diff` paths and `session/list` `cwd`, on v1 `overview.mdx:309`). v2 splits it into PATCH-217 (locations), PATCH-213 (diff paths, v2 `requirements.py:5356`) and LIST-204 (list `cwd`, v2 `requirements.py:3204`). | v1 PROMPT-004 (broader). | Keep `2xx`: this is the split case of `docs/requirements.md:23-25`. |
| CONFIG-213 (v2 `requirements.py:4420`), TITLE-201 (v2 `requirements.py:3602`), AUTH-212 (v2 `requirements.py:5139`) | None. The idempotency classes are v2 `overview.mdx:273` and following; v1 `overview.mdx` never says "idempotent". | No. | Keep. |
| CONFIG-214 (v2 `requirements.py:4446`; v2 `session-config-options.mdx:96-97,155` MUST) | Keyword-less only: v1 `session-config-options.mdx:96` ("Unique identifier") and v1 `session-config-options.mdx:168` (`group` "its unique string identifier"). | No. | Keep. |
| CONFIG-215 (v2 `requirements.py:4464`; v2 `session-config-options.mdx:244`) | None. v1 `session-config-options.mdx:220` is about *category* names, not option types. | No. | Keep. |
| CONFIG-216 (v2 `requirements.py:4484`) | **Yes, keyword-less:** v1 `session-config-options.mdx:268` ("can be changed at any point during a session, whether the Agent is idle or generating a response"). v1 lacks v2's MUST to support the method (v2 `session-config-options.mdx:250`). | No. | Keep. |
| AUTH-213 (v2 `requirements.py:4959`) | None. The v1 `env` is a string map, unique by construction. | No. | Keep. |
| CONTENT-201 (v2 `requirements.py:5915`) | None. The v1 schema has no `Icon` def. | No. | Keep. |
| CONTENT-202 (v2 `requirements.py:5932`) | None. v1 `Annotations.lastModified` exists, but v1 says nothing about ISO 8601 for it. | No. | Keep. |

Optional docs clarification (proposal 10b): `docs/requirements.md:18` says "A `2xx` number is a v2 rule with no v1
counterpart". It could say "no v1 registry row" so that PERM-206-like cases are unambiguous. This is the user's
call.

### 1.4 v1-only OPTIONS-013 / SYSPROMPT-004 vs v2 OPTIONS-003 / SYSPROMPT-002/003

**OPTIONS-013** (A, v1 `requirements.py:1113`) and **v1 OPTIONS-003** (C, v1 `requirements.py:1062`) vs **v2
OPTIONS-003** (C, v2 `requirements.py:4551`):
- v1 splits "error" and "code" because the v1 code is keyword-less (v1 `session-config-options.mdx:508`, v1
  `error.mdx:71`), and the only keyword is the SHOULD at v1 `error.mdx:53`.
- v2 merges them because v2 `error.mdx:56` makes `-32002` + `data.sessionId` a MUST.

This is exactly the pattern of `docs/writing-tests.md:72-76`: the code goes in the same row only where a MUST names
it. Shared OPTIONS-003 keeps one rule (unknown `sessionId` is an error); v2's assertion is stricter, which keeps the
id (`docs/requirements.md:21-23`). OPTIONS-013 is v1-only, and its number is unused in v2. **Leave as is.**

Side note, not an id question: v1 OPTIONS-013 asserts the code only (v1 `test_session_options.py:203-206`), while
v1 FORK-003, TITLE-001 and STATUS-001 also assert `data.sessionId` on the same v1 `error.mdx:53` SHOULD. This is a
possible v1-internal follow-up (open question 2).

**SYSPROMPT-004** (A, v1 `requirements.py:904`) vs **v2 SYSPROMPT-002/003** (v2 `requirements.py:4068,4087`): same
pattern. v1 `session-setup.mdx:431` only RECOMMENDS `-32602`, so the code has a separate ADVISORY row. v2 asserts
`-32602` inside the rows (D8, final). **Leave as is.**

### 1.5 META-002 (v1) vs META-203 (v2)

- v1 META-002 (A, v1 `requirements.py:2826`) cites v1 `extensibility.mdx:37-41`: the root keys `traceparent`,
  `tracestate`, `baggage` "**SHOULD** be reserved for W3C trace context".
- v2 META-203 (C `capabilities.session`, v2 `requirements.py:6060`) cites v2 `extensibility.mdx:100-103`: "When
  present, their values **MUST** use the corresponding W3C format".
- The TCK checks are the same: the W3C `traceparent` grammar, the other two keys checked to be strings, `null`
  not judged. v1 copied v2's helpers (state.md "V1-f").
- One rule with a different strength per version is what rule B shares (`docs/requirements.md:16-17`). So the v2
  `2xx` row restates a v1 rule and should take the v1 id (`docs/spec-updates.md:103`).
- **Borderline:** the counter-reading is that v1 "keys reserved for trace context" and v2 "values in W3C format"
  are different rules.

Proposal: rename v2 **META-203 → META-002**. v2 META-002 is free. v2 META-202 was freed in this change and must stay
unused (`docs/requirements.md:35-36`); the rename does not touch it. Blast radius:
- v2 `requirements.py` (1), v2 `test_extensibility.py` (3);
- `tests/v2/cli/_expectations.py` (2), `tests/v2/cli/conforming_agents/test_conforming.py` (2),
  `tests/v2/cli/prompt_turn/test_cancel.py` (3), `tests/v2/cli/prompt_turn/test_prompt.py` (3),
  `tests/v2/cli/wire_format/test_batch.py` (1), `tests/v2/cli/wire_format/test_extensibility.py` (4, including the
  function names `test_malformed_traceparent_fails_meta_203_only` at line 78 and
  `test_emits_w3c_meta_passes_meta_203_and_204` at line 97), `tests/v2/test_open_enums.py` (1),
  `tests/v2/test_registry.py` (1);
- fixtures `tests/fixtures/agents/v2/emits_w3c_meta.py` and `tests/fixtures/agents/v2/malformed_traceparent.py`;
- no `README.md` hit for META-203.

### 1.6 INIT-215

There is no `ACP-INIT-215` hit anywhere outside `.agents/` (registries, tests, fixtures, `README.md`, `docs/`,
`cross-check/`, `.github/`). It must stay unused in this change (`docs/requirements.md:35-36`). The same guard
applies to v2 META-202, removed in this change, and to v2 FORK-201..203 if renamed.

---

## 2. Shared-id diffs reported by slices

Most of these are already in the 1.2 table. Summary:

- **v2 AUTH-011, extra `capabilities.session` SKIP:** intended. `session/new` needs it in v2; v1 has no such
  capability.
- **PERM-001, v1 ADVISORY / v2 CAPABILITY:** intended. v1 `tool-calls.mdx:246` is a SHOULD and v2
  `tool-calls.mdx:350-352` a MUST; v2 session rows are gated on `capabilities.session`.
- **TITLE-001, v1 A / v2 C:** intended (v1 `error.mdx:53` SHOULD vs v2 `error.mdx:56` MUST; G6 final).
- **LIST-005, v2 gate:** intended. v2 `session/list` is baseline, so the gate is only
  `capabilities.session.additionalDirectories`, which matches v1's `…additionalDirectories` gate.
- **STATUS-001, v1 A / v2 C (+ `AUTH-GATED:`):** the tier is G11 (final) and the marker follows the tier
  convention. The rationale text drifts (proposal 11):
  - v1: replace "The sentence has no RFC 2119 keyword, so the row is ADVISORY" with "asserted on the SHOULD that
    covers every unknown session (`error.mdx:53`), so ADVISORY", and add `error.mdx:53` to the citation;
  - v2: add "asserted on the MUST that covers every unknown session (v2 `error.mdx:56`), so CAPABILITY on the
    method's own gate", and add `error.mdx:56`.

  Both mirror TITLE-001. No verdict impact.
- **QUOTA-003, extra session SKIP (v2):** intended, as for AUTH-011.
- **CLIENTCAP-010/011, v1 MANDATORY / v2 CAPABILITY:** intended. This is the same split as the existing v2
  CLIENTCAP-003/008 (v1 M / v2 C `capabilities.session`).
- **SUBAGENT-018 child-fork probe for v1 (proposal 13):**
  - v1 states the same rule: v1 `session-fork.mdx:130` ("A child session can't be forked"), v1 `subagents.mdx:433`
    (the unstable `session/fork` is "Not permitted" for a child), v1 `subagents.mdx:436` (SHOULD reject with
    `-32602`), v1 `subagents.mdx:492` (Clients MUST NOT send it for a child).
  - So the M5 premise holds: fork is not v2-only. Rule B already holds either way, since v2 is just stricter.
  - Proposal: add to v1 SUBAGENT-018 a `session/fork` probe when `agentCapabilities.sessionCapabilities.fork` is
    advertised. As in v2, an error must be `-32602` and a successful fork FAILs. Update the row text and the v1
    probe list, which today is `session/load`, `session/close`, `session/delete` (v1 `_subagents_connection.py:217-221`).
  - Optional on the same basis: a `session/resume` probe (v1 `subagents.mdx:433` lists it; v1
    `subagents.mdx:437`: resume is not read-only for a child), and moving `session/close` last as v2 does.
  - This is a v1 test change with new or changed fixtures, not a rename. Suggest a small v1 slice.

---

## 3. ADVISORY rows that SKIP with `AUTH-GATED:`

### 3.1 How the marker affects the verdict

- Any SKIP whose message contains `AUTH-GATED:` sets `blocked_by_auth` (`src/tck/common/plugin.py:840`), which
  forces NOT CONFORMANT whatever the tier (`docs/requirements.md:110-113`, `docs/writing-tests.md:94-97`).
- The "ADVISORY rows SKIP without the marker" convention exists only in `.agents/state.md:86` and in row texts.
  `docs/writing-tests.md` and `docs/requirements.md` do not state it.

Three sources of the marker reach ADVISORY tests:

- **L, `--auth-method` login.** In every `connected_agent(handshake=True)` (v1 `_helpers.py:42-108`; v2
  `_helpers.py:86-116` via `login_if_needed`, v2 `_helpers.py:148-193`) and in v2 `v2_only_agent`. Every MANDATORY
  test that uses `connected_agent` hits the same login, so a failed, unusable or timed-out login already blocks the
  run. **Dropping the marker on ADVISORY rows changes nothing**, except when a login times out on some connections
  and not others (an interactive login): then an ADVISORY row's marked SKIP could be the one that blocks.
- **N through a plain setup `session/new`.** Via `new_session` / `new_session_result` (v1 `_helpers.py:190-209`, v2
  `_helpers.py:255-288`) and the special-connection helpers built on it. v1 SESSION-001 (M) and v2 SESSION-001
  (C `capabilities.session`) send the same request and SKIP with the marker in the same run (v1
  `test_session.py:33`, v2 `test_session.py:40`). **No verdict change** for a deterministic agent.
- **N through a row-specific probe.** An ADVISORY row's own request with unusual params. Here the marked SKIP can be
  the only one in the run. Dropping it changes NOT CONFORMANT to whatever the other rows say. Cases:
  - **v2 MCP-204** (duplicate MCP server names, v2 `test_session_capabilities.py:2575`) and **v2 ADDDIRS-204**
    (unadvertised `additionalDirectories`, v2 `test_session_capabilities.py:2393`): no MANDATORY or CAPABILITY
    row sends the same request, so these are isolated.
  - **v2 CLOSE-003** second test (`session/close` of a never-created id, v2 `test_session_capabilities.py:1767`):
    isolated unless CLOSE-001/002 hit `-32000` too.
  - **v1/v2 OPTIONS-009** (`session/new` with the stub MCP server; v1 `test_session_options.py:273`, v2
    `test_session_options.py:239`): in v1, SESSION-003 (M) sends the same stub request; in v2 the only stub senders
    are ADVISORY.
  - **v2 SESSION-209** (shares `_relative_cwd_response` with SESSION-204 (C), v2 `test_session.py:65-71`) and **v1
    SESSION-004/006** (share `_new_session_with_stub_mcp` with SESSION-003 (M), v1 `test_session.py:76-93`, marker at v1 `test_session.py:83`):
    not isolated.

Side effect of switching to the existing unmarked helpers: `skip_if_auth_gated` SKIPs only when no `--auth-method`
was given *and* `authMethods` is non-empty; otherwise the `-32000` reaches the row's assertion and FAILs, which an
ADVISORY row reports as WARN. The private unmarked helpers (3.3) SKIP on *any* `-32000`. So switching also turns
"WARN when `--auth-method` was given" or "WARN with no advertised `authMethods`" into SKIP. A shared unmarked helper
could keep those two conditions if the user prefers (proposal 16, option b).

### 3.2 Inventory

N = can SKIP marked on `session/new -32000` (setup or own probe); L = only through the `--auth-method` login.

**Examples named in the brief:**

| Row | Marker path | Own request `-32000` | Verdict change if the marker is dropped |
|---|---|---|---|
| v2 MCP-204 | **Own probe** `skip_if_auth_gated` (v2 `test_session_capabilities.py:2575`) + L | marked (conditional) | **Yes (edge):** a `-32000` to the duplicate-name probe alone no longer forces NOT CONFORMANT. Also WARN→SKIP when `--auth-method` was given. |
| v2 RESUME-214 / RESUME-222 | N via `obtain_resumable_session` routes (v2 `_helpers.py:587-594`, `_helpers.py:649-651`) + L | the resume itself is asserted (a `-32000` FAILs, i.e. WARN) | None. RESUME-001 (C) uses the same helper and SKIPs marked. |
| v2 RESUME-216 | N via `new_session` (v2 `test_session_capabilities.py:756`) + L | same as above | None. |
| v1 TITLE-002, v2 TITLE-002 | N via `new_session` (v1 `test_session_titles.py:139`, v2 `test_session_titles.py:127`) + L | unmarked (`_skip_if_unauthenticated`) | None (SESSION-001 blocks). |
| v2 LIST-210 | N via `new_session` ×2 (v2 `test_session_capabilities.py:1437-1438`) + L | `session/list` unmarked (v2 `test_session_capabilities.py:1445-1446`) | None. The docstring claim "never marked" (v2 `test_session_capabilities.py:1433-1434`) is inaccurate for setup. |
| v2 CONFIG-213 | N via `_advertised_config` → `_new_session_full_result`, L via `v2_only_agent` (v2 `test_session_config.py:680-681`) | unmarked (v2 `test_session_config.py:687`) | None. |
| v1 QUOTA-003, v2 QUOTA-003 | L only (`connected_agent`; v1 `test_quota.py:92`, v2 `test_quota.py:98`) | `quota/status` and `session/new` unmarked (v1 `test_quota.py:93-101`, v2 `test_quota.py:99-105`) | None (the row text "never with `AUTH-GATED:`" holds for its own replies). |

**Full list, v1 (61 ADVISORY tests):**
- N (36 tests):
  - CURSOR-004, FORK-005 (`cursors_connection`);
  - ERROR-003 ×2, ERROR-004 ×2, ERROR-006, ERROR-007 ×3 (`new_session` / `_new_session_result` /
    `_session_with_result`);
  - EXT-002 ×2, META-001, SCHEMA-002, JSONRPC-005, LOAD-003, CLOSE-003, TITLE-001, TITLE-002 (`new_session`);
  - TITLE-006, TITLE-007 (`_rename_mid_turn`);
  - OPTIONS-007, OPTIONS-008 (`_initial_value_exchange`, i.e. `session/new` with initial entries);
  - PERM-001, PERM-002 (`_run_permission_probe`); PLAN-002 (`_updates_with_plan_capability`); SUGGEST-004
    (`suggestions_connection`);
  - SESSION-004, SESSION-006 (`_new_session_with_stub_mcp`, row-specific, shared with SESSION-003 (M));
  - OPTIONS-009 (own probe, row-specific);
  - SUBAGENT-011/012/013/014/018/020 (`subagents_connection`).
- L only (14): ERROR-002, ERROR-004 ×2, ERROR-008, STATUS-001, META-002, JSONRPC-004, QUOTA-003, LIST-003,
  DELETE-002, CLOSE-003, SYSPROMPT-004, FORK-003, OPTIONS-013.
- No marker (11): AUTH-001, AUTH-005, AUTH-008, AUTH-009, AUTH-010, AUTH-011, AUTH-012, ERROR-001, ERROR-005, INIT-004,
  FORK-004.

**Full list, v2 (90 ADVISORY tests):**
- N (62 tests):
  - AUTH-005 (`new_session`); STATE-209, STATE-210 (`_session_updates`); CURSOR-004, FORK-005 (`cursors_connection`);
  - ENUM-204, META-001, META-201, SCHEMA-002, JSONRPC-005, PROMPT-220, RESUME-216, LIST-210, CLOSE-003 (first test),
    CLOSE-204, TITLE-002, TITLE-201 (`new_session`); META-204 (`_drive_exchange`); PROMPT-216 (`new_session`,
    `send_prompt_attempt`);
  - OPTIONS-007, OPTIONS-008 (`_initial_value_exchange`);
  - TOOLCANCEL-205/207/209/211, TERMCANCEL-205/207/209/211 (`_item_cancel_run`);
  - PATCH-208/209/211/216, STATE-204, STATE-211 (`_drive_one_turn`); PATCH-212 (`_tracked_turn`);
  - SUGGEST-004 (`suggestions_connection`);
  - SESSION-209 (`_relative_cwd_response`, row-specific); SESSION-206, SESSION-207 (`_new_session_with_early_traffic`);
  - RESUME-214, RESUME-222 (`obtain_resumable_session`, found by hand);
  - LIST-208, LIST-209 (`set_title_on_fresh_session`);
  - CLOSE-003 second test, ADDDIRS-204, MCP-204, OPTIONS-009 (own probe, row-specific);
  - SESSION-006 ×2 (`_drive_and_scan_for_canary`);
  - CONFIG-211, CONFIG-212 (`_state_changing_set`); CONFIG-213 (`_advertised_config`);
  - TITLE-006, TITLE-007 (`_rename_mid_turn`);
  - SUBAGENT-011/012/013/014/201/207 (`_connection_transcript`); SUBAGENT-018 (`_connection_probes`).
- L only (16): AUTH-211, BATCH-209, JSONRPC-005 (batch), SHUTDOWN-001, ERROR-008, EXT-002 ×2, EXT-203,
  JSONRPC-203, PERM-206 (`mark_auth_gate=False`, v2 `test_permission.py:298`), QUOTA-003, LIST-207, DELETE-002,
  MCP-201, MCP-202, MCP-205.
- No marker (12): AUTH-213, AUTH-210, AUTH-009, AUTH-010, AUTH-011, AUTH-012, AUTH-212, CONTENT-201, CONTENT-202,
  ERROR-001, ERROR-204, EXT-202.

ADVISORY rows whose *row text* says "never with `AUTH-GATED:`" yet are L through `connected_agent`: v1 QUOTA-003,
STATUS-001, META-002 and v2 PERM-206, QUOTA-003. Each statement is true for the row's own replies.

### 3.3 Non-`-32000` setup errors turned into a WARN (M5 finding 3)

- v2 LIST-210: the `assert` inside `new_session`, v2 `_helpers.py:272-274`.
- v1/v2 QUOTA-003: inline `assert isinstance(session_id, str)`, v1 `test_quota.py:102`, v2 `test_quota.py:106`.

In both, a `session/new` error other than `-32000` FAILs the ADVISORY row, which is reported as WARN. This is what
`docs/writing-tests.md:86-88` prescribes ("FAIL when an agent defect breaks the test's own setup ... create a session
... the rows that depend on it fail, they do not skip"). Every ADVISORY test that calls `new_session` behaves the
same way. **Verdict impact:** none either way. ADVISORY never affects the verdict, and SESSION-001 FAILs the same
`session/new` in the same run. Changing just these two rows to a "prerequisite not met (see ACP-SESSION-001)" SKIP
would break the documented policy and make them inconsistent with about 90 sibling tests. Recommendation: no
change (proposal 17).

### 3.4 Private no-marker helpers (consolidation candidates)

| Version | Helper | Where |
|---|---|---|
| v1 | `_skip_if_unauthenticated(entry, method)` | v1 `test_session_options.py:53` |
| v1 | `_skip_if_unauthenticated` | v1 `test_session_titles.py:57` |
| v1 | `_usable_auth_method` + `_try_login` (unmarked `authenticate`) | v1 `test_authentication.py:309-334` |
| v1 | `_advisory_reply` | v1 `test_session_capabilities.py:1139` |
| v1 | inline unmarked `-32000` SKIPs | v1 `test_quota.py:84`, `test_extensibility.py:136`, `test_session_fork.py:164`, `test_diagnostics.py:58`, `test_errors.py:68,306`, `test_session_capabilities.py:230,629` |
| v2 | `_skip_if_unauthenticated` | v2 `test_session_titles.py:62`, v2 `test_session_config.py:661`, v2 `test_session_capabilities.py:2404` |
| v2 | `_new_session_unmarked` + `_drive_one_turn(mark_auth_gate=...)` | v2 `test_permission.py:59-90` |
| v2 | `_skip_unless_logged_in` (unmarked `auth/login`) + inline `session/new` SKIP | v2 `test_content.py:43-62`, `test_content.py:76-77` |
| v2 | `_unusable_login_reason` + `_try_login` | v2 `test_authentication.py:513-540` |
| v2 | inline | v2 `test_quota.py:87`, `test_session_capabilities.py:1426,2135`, `test_authentication.py:664` |

Proposal 16: one mechanism per version, in that version's `_helpers.py`. v1 and v2 never import each other (CLAUDE.md
layout). Option (a), behaviour-preserving: add a keyword flag to the existing public helpers.

- `skip_if_auth_required(entry, method, *, mark=True)`. It already SKIPs on every `-32000` and only adds the marker
  conditionally, so `mark=False` reproduces the private copies exactly.
- `new_session(..., mark_auth_gate=True)` / `new_session_result(...)`.
- `connected_agent(..., mark_auth_gate=True)` → `login_if_needed(..., mark=...)` (v1 inside `connected_agent`).
- A public `try_login(agent, method_id, timeout) -> str | None` beside the existing `unusable_auth_method_reason`
  (v1 `_helpers.py:128-144`) or `validate_login_method_id` (v2 `_helpers.py:119-145`).

Then replace the private copies. Option (b) is the same, but the unmarked new-session SKIP keeps the
`skip_if_auth_gated` conditions (see 3.1). This is shared infrastructure, so per `.agents/state.md:9` it needs a
serial slice that no other slice runs alongside.

---

## Testability notes

- Each rename is mechanical: id plus blast radius. The registry meta-tests (`tests/v{1,2}/test_registry.py`) and
  the CLI id sets catch misses. `docs/spec-updates.md:108-110` lists every place to edit.
- If a v1 SUBAGENT-018 fork probe is added, it needs a v1 fixture that announces a child, advertises
  `sessionCapabilities.fork`, and accepts a child fork (FAIL case), plus the conforming v1 subagent fixtures
  returning `-32602` for it. v2 `exposes_subagent_full` was changed the same way (state.md "V2-n").
- Proposals 15 and 16 change only SKIP messages and `blocked_by_auth`. To test them, add a fixture that answers
  `-32000` only to the duplicate-name MCP probe and assert `conformant` flips. This is the only observable verdict
  difference.

## Discrepancies

- Spec vs spec, already known: v1 `session-fork.mdx:127` and v1 `error.mdx:53` ("not active" covered by the SHOULD)
  vs v2's explicit "doesn't have to be active" (v2 `session-fork.mdx:134`, `error.mdx:70`). This is why FORK-204 is
  v2-only.
- TCK vs TCK: the v1 FORK-001 vs v2 FORK-201 `-32000` handling (proposal 5); the STATUS-001 rationale (proposal 11);
  the v1 TITLE-003 text vs test (proposal 12); the v2 LIST-210 docstring vs behaviour (3.2).
- The "ADVISORY rows never use `AUTH-GATED:`" convention is undocumented in `docs/` (3.1).

## Open questions

1. Scope of the ADVISORY no-marker convention: only the row's own requests (proposal 15), or shared setup too
   (proposal 16 plus about 210 test edits)? It should be written into `docs/writing-tests.md:94-97` either way.
2. v1 OPTIONS-013 does not assert `data.sessionId`, unlike v1 FORK-003, TITLE-001 and STATUS-001 on the same v1
   `error.mdx:53` SHOULD. This is a v1-internal consistency item, not an id question. Route it to a v1 slice if wanted.
3. The plan called v2 FORK-205/206 not part of X. Confirmed no v1 row, so nothing is needed.

---

## Summary of proposals

| # | Id(s) | Proposal | Verdict impact | Recommendation |
|---|---|---|---|---|
| 1 | v2 FORK-201 → FORK-001 | Rename (same rule as v1 FORK-001) | None | **Approve** |
| 2 | v2 FORK-202 → FORK-002 | Rename (same rule as v1 FORK-002) | None | **Approve** |
| 3 | v2 FORK-203 → FORK-003 | Rename (same rule; tier v1 A / v2 C by `error.mdx`) | None | **Approve** |
| 4 | v2 FORK-204, v1 FORK-004 | Keep both: different rules (v2 `session-fork.mdx:134` vs v1 `session-fork.mdx:99`) | None | **Approve (no change)** |
| 5 | v2 FORK-201/FORK-001 `-32000` | Align with v1: `skip_if_auth_required` on the fork reply (marked SKIP) instead of FAIL | A `-32000` fork reply: FAIL → marked SKIP (still NOT CONFORMANT), or unmarked SKIP (CAPABILITY SKIP, verdict passes) when `--auth-method` was given | Optional, user call; lean approve for consistency with v1 and the CAPABILITY convention |
| 6 | v2 META-203 → META-002 | Rename (same trace-context rule; v1 SHOULD / v2 MUST) | None | Approve, **borderline** (user's call) |
| 7 | v1 OPTIONS-013 / v2 OPTIONS-003 | Leave (code split in v1, merged in v2 per `docs/writing-tests.md:72-76`) | None | **Approve (no change)** |
| 8 | v1 SYSPROMPT-004 / v2 SYSPROMPT-002/003 | Leave (same pattern; D8/D63 final) | None | **Approve (no change)** |
| 9 | INIT-215 (also META-202, FORK-201..203 after renames) | Stay unused in this change | None | **Approve** |
| 10 | Listed v2 `2xx` rows (PERM-206, STATE-211, JSONRPC-203, SESSION-210, MCP-205, TOOLCANCEL/TERMCANCEL-212, CANCEL-215/216, PERM-205, PATCH-217, CONFIG-213..216, TITLE-201, AUTH-212/213, CONTENT-201/202) | Keep `2xx` (no v1 row; PATCH-217 is the split case) | None | **Approve (no change)**. 10b optional: clarify `docs/requirements.md:18` to "no v1 registry row" |
| 11 | STATUS-001 (v1 + v2 text) | Reword the tier rationale to cite `error.mdx:53` (v1 SHOULD) / `error.mdx:56` (v2 MUST), as TITLE-001; tier unchanged | None | Approve |
| 12 | v1 TITLE-003 text | Add "when the close fails" to the SKIP list (the test already does it) | None | Approve |
| 13 | v1 SUBAGENT-018 | Add a child `session/fork` probe (fork advertised; an error must be `-32602`, a success FAILs); optional `session/resume` probe and close-last order | The v1 ADVISORY row can now WARN on a child fork that succeeds; verdict unaffected | Approve as a small v1 slice (not a rename) |
| 14 | AUTH-011, PERM-001, TITLE-001, LIST-005, QUOTA-003, CLIENTCAP-010/011, OPTIONS-012, FORK-005/006/007, REWIND-001, AUTH-009/010/012 | Leave: differences are intended version differences | None | **Approve (no change)** |
| 15 | Row-specific marked probes in ADVISORY rows: v2 MCP-204, ADDDIRS-204, CLOSE-003 (second test), SESSION-209; v1/v2 OPTIONS-009; v1 SESSION-004/006 | SKIP the row's own `-32000` without the marker (flag on shared helpers where a MANDATORY or CAPABILITY sibling shares them) | Isolated cases (MCP-204, ADDDIRS-204, probably v2 CLOSE-003 and v2 OPTIONS-009): a run is no longer forced NOT CONFORMANT by an ADVISORY probe alone; WARN→SKIP when `--auth-method` was given or no `authMethods` are advertised (unless option 16b) | Approve |
| 16 | Shared setup (N: `new_session` etc.; L: `connected_agent` login) in about 98 N and about 127 L ADVISORY tests; private unmarked helpers (3.4) | (a) Add `mark`/`mark_auth_gate` flags to the public helpers, replace the private copies, and leave shared-setup marking in place, documenting that the convention covers the row's own requests; or (b) also unmark setup in all ADVISORY tests | (a) none; (b) none for a deterministic agent (a MANDATORY sibling blocks anyway), except flaky interactive logins | Approve (a): consolidate the helpers and document the scope in `docs/writing-tests.md:94-97`; reject (b) as churn with no verdict effect |
| 17 | v2 LIST-210, v1/v2 QUOTA-003: non-`-32000` `session/new` error → WARN | Keep (matches `docs/writing-tests.md:86-88`; same as every ADVISORY test that uses `new_session`); fix only the LIST-210 docstring claim at v2 `test_session_capabilities.py:1433-1434` | None | Approve (no behaviour change; docstring fix) |
