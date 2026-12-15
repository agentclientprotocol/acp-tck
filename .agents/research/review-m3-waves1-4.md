# Review M3: area waves W1-W4 (V1-a..V1-d, V2-a..V2-d)

Range reviewed: 3d8b2a4, c6d643b, 3cc056f, 436f584, e692497, 88485f4, 8f4af9c, f068c87 (78b2b4b skimmed).
Spec checked at 6cfd016a. Targeted run of the milestone's CLI and registry tests (v1 titles, auth,
session_replay; v2 cancel, resume, initialize, session_lifecycle; both registries): 218 passed.

Counts: blocker 0, should-fix 1, nit 5.

Checked with no finding: every new or changed row's tier, gate and primary citation against the
spec text (TITLE-001..007, AUTH-007/009..012, FORK-001..007, CURSOR-003, INIT-212/213, JSONRPC-203,
ERROR-006, TOOLCANCEL-212/TERMCANCEL-212, MCP-201/202/205, SYSPROMPT-002/003, SESSION-210,
RESUME-002/218/220/222/223, CURSOR-001, CANCEL-215/216, STATE-208/210/211); keyword-less CAPABILITY
rows give their reason in the row text (TITLE-003/004/005, FORK-002/006/007); ADVISORY rows SKIP on
`-32000` without `AUTH-GATED:` and CAPABILITY rows keep it; INIT-215 is gone from code, tests, docs
and cross-check; registry and expectation sets match; ledger edits (v1 set_title entry deleted, auth
L3/L7/null-hint deleted, auth state-semantics entry, cursor-acceptance entry; v2 "tell the user" and
"cancelled idle before new foreground work") match their rows; README v1/v2 lines match the rows;
no `.agents/` reference in product code. The CANCEL-215/216 race handling holds up: the writes are
back to back, the race gate applies when no cancelled idle arrives, and a non-`cancelled` idle
between B's write and the cancelled idle cannot come from a conforming agent.

## Findings

### 1. SESSION-210 waits only a fixed 0.5-2 s window for the post-response `state_update` (should-fix, confirmed by running)

- `src/tck/v2/conformance/test_session.py:248`: `drain_quiet(agent, quiet_period(timeout), ...)`
  reads for a fixed `quiet_period` (`max(0.5, min(2.0, timeout / 10))`, `_helpers.py:1932`). Any
  `state_update` that comes later is not seen, and the test FAILs.
- `docs/protocol/v2/draft/session-setup.mdx:105` says the agent "MUST send the session's
  `state_update` after the response" and sets no deadline. The row is CAPABILITY, so this FAIL makes
  the run NOT CONFORMANT.
- Failure scenario, reproduced: a temporary fixture (outside the repo) sends `running` before the
  `session/new` response and `idle` 3 s after it, when its startup work ends. The run gives
  `ACP-SESSION-210 FAIL` ("the agent sent no state_update for it after the response").
- Fix direction: wait up to `timeout` for the first `state_update` for the session, and stop as
  soon as one arrives. Alternatively, state the promptness assumption in the row text.

### 2. FORK-005 SKIPs when the agent announces no cursor at all (nit / open question, confirmed by reading)

- `src/tck/v1/conformance/test_cursors.py:473`. The connection advertises `session.cursors`.
  `docs/protocol/v1/draft/session-fork.mdx:115` says every agent that advertises `fork` SHOULD
  announce an end-of-session fork cursor at each turn end and each replay end. An agent that
  advertises `fork` and announces no cursor at all breaks exactly that SHOULD, yet the row SKIPs.
- This matches the plan's fixture table: `forks_without_cursors.py` SKIPs FORK-005
  (`.agents/research/plan-final.md:723`). The row is ADVISORY, so the verdict is not affected.
- The orchestrator should decide whether the "optional unstable feature" carve-out should override
  a SHOULD that is conditioned only on `fork`.

### 3. INIT-212 version-0 test docstring cites the wrong line, and uses bare refs (nit, confirmed by reading)

- `src/tck/v2/conformance/test_initialize.py:686-690` attributes "a mismatch on a first
  `initialize` does not initialize the connection" to `:133`.
- That sentence is at `docs/protocol/v2/draft/initialization.mdx:129`. Line 133 is about the client
  checking the selected version.
- The row citation (`initialization.mdx:106,133,137`) also leaves out the lines the row text relies
  on: `initialization.mdx:112` (version 0 gives `-32022`) and `initialization.mdx:129`.

### 4. Bare `:NNN` citations added in this range (nit, confirmed by reading)

These break the citation rule at `AGENTS.md:44-46` and add to the pre-existing set deferred to
slice D:

- `src/tck/v2/conformance/test_initialize.py:689-690` (`:133`, `:139`)
- `src/tck/v2/conformance/test_jsonrpc.py:190` (`:20`)
- `src/tck/v2/conformance/test_item_controls.py` module docstring (`:462/:618`)
- `src/tck/v2/conformance/test_session_capabilities.py`: the MCP-203 docstring (`:645`, `:637`) and
  the RESUME-220 docstring (`:383`, `:235`)
- `src/tck/v2/conformance/test_cursors.py` module docstring (`:338`)

### 5. A fixture docstring disagrees with its CLI expectation (nit, confirmed by reading)

- `tests/fixtures/agents/v1/set_title_unknown_session_succeeds.py:4` says "the other title rows
  still PASS".
- `tests/v1/cli/session_lifecycle/test_session_titles.py:24` expects ACP-TITLE-006/007 to SKIP: the
  fixture holds no turn.

### 6. TITLE-005 can blame the list for a TITLE-004 defect (nit, plausible)

- `src/tck/v1/conformance/test_session_titles.py:253-255`. When the second `set_title` succeeds but
  its result has no string `title`, `expected` stays the first stored title.
- An agent that stored the second title and lists it then FAILs TITLE-005 (CAPABILITY), although
  the defect is TITLE-004's (the missing `title` in the response).
- Fix direction: SKIP when the second rename returned a result without a stored title, as the test
  already does for the first rename.

## Follow-ups (not defects in this range)

- MCP-204 still SKIPs with `AUTH-GATED:` although it is ADVISORY. This was already noted as an X-slice
  item in `.agents/state.md:57`.
