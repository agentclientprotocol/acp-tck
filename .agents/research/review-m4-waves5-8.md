# Review M4: waves W5-W8 (V1-e..V1-h, V2-e..V2-h)

Range: 995d472, e4ec006, 434d0ff, 8664304, 1e5226e, 0df9782, 656be45, 73b3ca2 (ff3038d skimmed).
Spec checked at 6cfd016a. Counts: 0 blocker, 2 should-fix, 5 nit.

Checked and found sound (no finding): every new or changed row's tier, gate and citation against the spec at
6cfd016a (v1 LIST-005, SYSPROMPT-004, OPTIONS-003/012/013, CLIENTCAP-006/010/011, REWIND-001..004, QUOTA-001/003,
STATUS-001, META-002, JSONRPC-001, SUBAGENT-002/007/008/009, CURSOR-003, FORK-005; v2 PERM-001/002/203/204/205/206,
AUTH-005/006/007/009..012/212/213, TITLE-001..007/201, INIT-212); rule B text consistency for TITLE-001..007,
AUTH-007/009..012, PERM-001 (v1 and v2 state the same rule; tier/gate differences follow G6/D15); the ledger edits
(v1 rewind D51 entries, narrowed session/status entry, v2 deletions of the set_title, accounts and status_update
entries, new reject_always / connection-ends entries); README v1/v2 lines; no `.agents/` reference in product files;
the rewind connection sequencing and its SKIP/FAIL split; AUTH-212 SKIP without `AUTH-GATED:`; the ADVISORY rows SKIP
on `-32000` without the marker and the CAPABILITY rows keep it.

## Findings

### 1. should-fix: after a non-cancel `on_action` fires, the mock answers every permission request `cancelled`, so v2 TITLE-007 SKIPs and can hide real defects

- Where: `src/tck/v2/conformance/_helpers.py:2734-2747` (`cancelled = ... (trigger_sent and not _cancel_pending()) ...`),
  `src/tck/v2/conformance/_helpers.py:4349-4351` (`request_during_turn` passes `permission="allow"`),
  `src/tck/v2/conformance/test_session_titles.py:363-369` (the SKIP).
- Defect: `run_prompt` treats every trigger as a cancel. Once `on_action` fires, any foreground
  `session/request_permission` for the prompted session gets `{"outcome": "cancelled"}`, even though
  `request_during_turn(cancel=False)` never cancels the turn. In v2 the trigger fires at the turn's first active state,
  so in practice every permission request of a `request_during_turn` turn arrives after it. The `permission="allow"`
  that `request_during_turn` passes through is ignored. The comment's reasoning (`prompt-lifecycle.mdx:1477`: the
  Client MAY answer a request it knows belongs to the cancelled work) applies only after `session/cancel` or
  `session/close`. Nothing is cancelled after a `session/set_title`.
- Is the mock behaviour right? It is protocol-legal: v2 lets a client decline by policy with `cancelled`
  (`docs/protocol/v2/draft/tool-calls.mdx:344`). But it is not what the test asked for (`allow`), and it is the
  cause of the SKIP. Confirmed by running:
  `uv run acp-tck --protocol-version 2 -k title -- python tests/fixtures/agents/v2/conforming_full.py`
  gives `ACP-TITLE-007 SKIPPED` with "the turn asked for permission, which the mock client answers `cancelled` once
  the rename is sent".
- Does the SKIP rule hide real defects? Yes. The rule is "stopReason `cancelled` and any permission request for the
  session" (`test_session_titles.py:363-365`). It does not check that the request was answered `cancelled`, or that
  it came after the rename. Failure scenario: a real agent whose turns use a permission-gated tool, and which cancels
  its foreground work when `session/set_title` arrives (the exact TITLE-007 defect,
  `docs/protocol/v2/draft/session-titles.mdx:118`), SKIPs instead of FAILing. A fixture like
  `set_title_cancels_work.py` that also asks permission would SKIP. TITLE-007 is never judged on any agent that asks
  permission during the counting turn. So the only positive control is the held-turn `_titles.py` fixtures.
- Row text drift: the v2 `ACP-TITLE-007` text (`src/tck/v2/requirements.py:3327`) lists three SKIP conditions and
  leaves out this fourth one.
- Related, outside this range (v1 TITLE-007 landed in V1-a): `src/tck/v1/conformance/_helpers.py:582` has the same
  `trigger_sent` rule, and v1 TITLE-007 has no SKIP (`src/tck/v1/conformance/test_session_titles.py:365`). In v1 the
  `cancelled` outcome means "the prompt turn was cancelled" (`docs/protocol/v1/draft/tool-calls.mdx:195,210`). A v1
  agent that asks permission during the counting turn and then ends `cancelled` is FAILed (ADVISORY) for the mock's
  own answer. This is a false FAIL. Confidence: plausible, from reading the code; not run (no v1 fixture asks
  permission in a held turn).
- Suggested direction (not applied): let `request_during_turn` (cancel=False) tell `run_prompt` that its action is not
  a cancel, so foreground permission requests are answered per `permission`. Then the v2 SKIP can go, and
  conforming_full would judge TITLE-007.
- Severity: should-fix (ADVISORY row, verdict unaffected). Confidence: confirmed by running (the v2 SKIP), and by
  reading (the masking and the v1 false FAIL).

### 2. should-fix: QUOTA-003 and AUTH-010 read the same spec wording in opposite ways

- Where: `src/tck/v1/conformance/test_quota.py:56-59` and the `ACP-QUOTA-003` text (`src/tck/v1/requirements.py:2710`).
  Compare `ACP-AUTH-010` in `src/tck/v1/requirements.py:1518` and `src/tck/v2/requirements.py:4627`.
- Defect: both rules say the agent SHOULD NOT send an update equal to "the last one sent on the connection":
  - `schema/v1/schema.unstable.json#/$defs/QuotaStatusUpdateNotification` for quota;
  - `docs/protocol/v1/draft/authentication.mdx:434` and `docs/protocol/v2/draft/authentication.mdx:494` for auth.

  AUTH-010 explicitly does not count an `auth/status` response as a sent snapshot. QUOTA-003 does count the
  `quota/status` result: `repeated_snapshots` seeds `last` from it. The plan row (plan-final §4 V1-h, QUOTA-003) does
  not decide this.
- Failure scenario: an agent answers `quota/status` with snapshot S and then pushes S once as a
  `quota/status_update` (for example, an initial push on connect). That is an ADVISORY FAIL under QUOTA-003. The same
  pattern for auth PASSes AUTH-010. The defect fixture `quota_duplicate_snapshot.py`
  (`tests/v1/cli/connection_setup/test_quota.py`, `test_duplicate_snapshot_warns_quota_003_advisory_only`) FAILs
  only under the response-counts reading. The positive control `quota_updates_distinct.py` also depends on it,
  because its first update is judged only against the response.
- V2-p will copy whichever reading is chosen, so pick one for both rows (and both versions) before then. Record the
  choice in the row text. If the ambiguity is real, add it to the spec gaps.
- Severity: should-fix (ADVISORY, so no verdict impact; inconsistency across rows). Confidence: confirmed by reading.

### 3. nit: PERM-001 SKIPs the whole turn as soon as one request lacks `reject_once`, which can hide an earlier violation

- Where: `src/tck/v2/conformance/test_permission.py:191-192`.
- Defect: when `turn.permission_cancels` is non-empty, the test SKIPs before judging. A request earlier in the turn
  that did offer `reject_once`, was rejected, and whose tool call the agent still reported `completed` is never
  judged.
- Failure scenario: request 1 offers `reject_once`; the mock selects it; the agent completes X1 anyway. Request 2
  offers only `allow_*`/`reject_always`; the mock sends `session/cancel`. Result: SKIP instead of FAIL. Judging the
  requests before the first `permission_cancels` entry would keep the row's intent.
- Severity: nit (needs a multi-request turn with mixed option kinds). Confidence: by reading.

### 4. nit: REWIND-003 has no guard for a cursor that is re-advertised with `rewind` after the first rewind

- Where: `src/tck/v1/conformance/_rewind_connection.py:136-138`, `src/tck/v1/conformance/test_rewind.py`
  (`test_repeating_a_rewind_is_rejected`).
- Defect: the repeat is sent after a quiet drain without checking whether a `cursor_update` re-advertised
  `capabilities.rewind` on the target in the meantime. REWIND-001 has the matching guard ("a cursor that a later
  `cursor_update` gave `rewind` is not judged").
- Failure scenario: an agent re-advertises the rewound end cursor's capabilities at the new session end
  (`docs/protocol/v1/draft/prompt-turn.mdx:622-624` lets later updates change only `capabilities`). It then accepts
  a repeat that the client was entitled to send, and REWIND-003 FAILs. The spec says the rewind invalidates the
  cursor (`schema/v1/schema.unstable.json#/$defs/SessionRewound`), so such an agent is arguably wrong already. The
  test should still not blame REWIND-003 for a request the client was told it may send. SKIP, or name the
  re-advertisement in the FAIL message.
- Severity: nit. Confidence: plausible.

### 5. nit: three new bare `(:429)` citations break the AGENTS.md citation rule

- Where: `src/tck/v2/conformance/test_permission.py:234,244,255` (PERM-001, PERM-205, PERM-002 docstrings). Lines
  214 and 224 are older, but have the same form.
- Defect: AGENTS.md "Citing sources" asks for `tool-calls.mdx:429`, never a bare `:429`. These were added in
  1e5226e, after the M3 bare-cite fix sweep (0df9782 fixed other v2 files).
- Severity: nit. Confidence: confirmed by reading.

### 6. nit: the SYSPROMPT-004 restore probes share one connection, so a non-refused first probe can skew the second

- Where: `src/tck/v1/conformance/test_session_capabilities.py:1148-1166` (`_restore_refusals`).
- Defect: both systemPrompt probes for `session/load` (or `session/resume`) of the same session run on one
  connection. If the first probe is accepted, the session is then loaded there. The second load may be refused for
  that reason, with a code other than `-32602`. That refusal is recorded as a SYSPROMPT-004 finding.
- Failure scenario: an agent ignores the unsupported mode on load (a SYSPROMPT-002 FAIL) and rejects a repeated load
  of an already-loaded session with `-32603`. SYSPROMPT-004 then also FAILs, for a reason that is not about
  `systemPrompt`. It only stacks on an agent that already FAILs SYSPROMPT-002, so the impact is small. One connection
  per probe would remove it.
- Severity: nit. Confidence: plausible.

### 7. nit: JSONRPC-001's new prose citation does not state the rule

- Where: `src/tck/v1/requirements.py:47-50`.
- Defect: `docs/protocol/v1/draft/overview.mdx:12-14` only says the protocol follows JSON-RPC 2.0 and has
  request/response pairs. It says nothing about echoing the `id`. The rule comes from JSON-RPC 2.0 itself plus the
  kept `rpc.rs` citation. This is harmless as a pointer to "JSON-RPC 2.0 applies". Mention JSON-RPC 2.0 in the row
  text so the citation is not read as the source of the echo rule.
- Severity: nit. Confidence: confirmed by reading.

## Tests run

- `uv run acp-tck --protocol-version 2 -k title -- python tests/fixtures/agents/v2/conforming_full.py`: TITLE-001..006
  and TITLE-201 PASS, TITLE-007 SKIPPED with the permission reason (finding 1).
- Full suite `uv run pytest -n 8` at 73b3ca2: 1518 passed in 1178.99s (green).
