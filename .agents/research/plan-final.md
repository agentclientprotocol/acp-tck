# Final implementation plan: spec update 3ea94133 -> 6cfd016a (v1 + v2)

**Sources checked:** `.agents/state.md` "Decisions (final)" (governs), `.agents/research/plan-draft.md`, the
`impact-v{1,2}-*.md` reports, `impact-new-surface.md`, `q4-cancel-prompt-ordering.md`, `docs/spec-updates.md`,
`docs/requirements.md`; branch `spec-update-6cfd016` @ `05eca4e`; spec checkout read at `6cfd016a`
(`git show 6cfd016a:<path>`). I spot-checked `docs/protocol/v2/draft/overview.mdx:273,276,317-320,324` and
`docs/protocol/v2/draft/tool-calls.mdx:805` myself; row citations come from the impact reports, re-checked by the
per-area extraction passes.
**Confidence:** high for decision placement and file ownership; medium for exact fixture FAIL sets (each slice
re-verifies them by running the CLI tests). Items 1-6 of [Open risks](#open-risks) need the orchestrator or user
before the slice that carries them.

Conventions used below:
- **Spec paths are written out in full.** `docs/protocol/v1/draft/...` and `docs/protocol/v2/draft/...` are at
  `6cfd016a`. Schema pointers are `schema/v{1,2}/schema.unstable.json#/$defs/...`.
- **Ids are provisional.** Slice X settles them.
- **Tiers:** M = MANDATORY, C = CAPABILITY, A = ADVISORY, I = INFORMATIONAL.
- **ADVISORY rows** keep `capability=None` (`docs/requirements.md:57`, "`capability` is set if and only if the tier
  is `CAPABILITY`"). A row described as "gated" on a capability gates through its test, with
  `@pytest.mark.capability(...)` or a self-skip.
- **`inferred:` gates** are documentation only: no marker, the test self-skips (`docs/requirements.md:66-80`).

---

## 0. Phases and parallelism

Already landed, outside this plan: slice A0 (AGENTS.md citation rule, `0959578`) and agents-cite-rules (`ca55d68`).

```
Phase 1   R1  v1 re-vendor            ||  R2  v2 re-vendor + all shared-file wording
Phase 2   I1a v1 infra: session surface, Q3, docs/requirements.md
                                      ||  I2a v2 infra: prompt/permission/cancel helpers, docs/mock-client.md
Phase 3   I1b v1 infra: cursors/fork/rewind, docs/mock-client.md (v1)
                                      ||  L2  v2 ledger (pure items)
Phase 4   L1  v1 ledger (pure items)  ||  I2b v2 infra: session surface/fork/cursors/rewind/quota/status, docs/mock-client.md (v2)
Phase 5   waves (one v1 slice || one v2 slice):
          W1  V1-a titles             ||  V2-a init/errors/JSON-RPC
          W2  V1-b auth               ||  V2-b session/new
          W3  V1-c fork probes        ||  V2-c resume replay
          W4  V1-d fork cursor/replay ||  V2-d cancel/state
          W5  V1-e config/list/sysp.  ||  V2-e permissions
          W6  V1-f misc wire/subagent ||  V2-f auth shape
          W7  V1-g rewind             ||  V2-g auth status rows
          W8  V1-h quota + status     ||  V2-h titles
          then the v2 chain alone: V2-i list -> V2-j config shape -> V2-k config behaviour -> V2-l fork probes
          -> V2-m fork history -> V2-n subagents -> V2-o rewind -> V2-p quota/status -> V2-q plans/commands/META-202
          -> V2-r content/enums -> V2-s patches (last: carries the D86 tier question)
Phase 6   X   id alignment (both versions, serial)
Phase 7   C   cross-check refresh (serial)
Phase 8   D   final docs/README check (serial)
```

**Why it is safe.**
- **Each version's slices run one after another.** Every area slice edits its version's `requirements.py`,
  `tests/v{N}/cli/_expectations.py` and `tests/v{N}/test_registry.py`. Its rows must also land together with their
  tests (`test_every_registry_id_is_referenced_by_at_least_one_test`). So no two slices of one version ever run at
  once.
- **A v1 slice and a v2 slice touch different files**: separate packages, test trees, fixture trees and spec maps.
  The only exceptions are `README.md` and `docs/*`:
  - v1 slices edit only `README.md:276-313` (`### v1`); v2 slices edit only `README.md:314-347` (`### v2`). Merges
    are squashed one at a time, rebasing on conflict (`.agents/state.md:32`).
  - `docs/requirements.md` is edited only by R2, I1a, X and D.
  - `docs/mock-client.md` is edited only by R2, I2a, I1b and I2b, each in a different phase.
  - Area slices do not edit `docs/`. If one finds it must, it escalates.
- **Shared ids land in v1 first.** The v1 slice of each shared-id area finishes earlier: TITLE in W1 vs W8, AUTH in
  W2 vs W7, FORK in W3-4 vs V2-l/m, OPTIONS-012/LIST-005 in W5 vs V2-i/k, REWIND/QUOTA/STATUS in W7-8 vs V2-o/p.
  The v2 slice copies the v1 row text for every shared id (rule B, `docs/requirements.md:13-26`). Where the tier or
  gate differs it changes only that, as each slice below says.
- **Infra first.** I1a/I1b/I2a/I2b build every helper and fixture-base behaviour that more than one slice, or the
  conforming fixtures, rely on. Each must keep every existing expectation green. An area slice adds only rows,
  tests, new defect fixtures, CLI tests, expectation-set entries, its row-coupled ledger edits and its README lines.
  If it needs an infra change, it escalates.
- **Ledger edits are split three ways.**
  - Pure ledger items go to L1/L2.
  - An item that adds a row and deletes or narrows its ledger entry, or whose reason names a new row id, lands in
    the area slice that adds the row. This follows `docs/requirements.md:158` ("add the row and delete its ledger
    entry in the same change") and Q7.
  - L1/L2 must not name ids that do not exist yet.

**Every slice:**
- Finish with a green full suite, `uv run pytest`. Narrower runs are fine while iterating.
- Slices that touch citations or `spec-tracker/` also run
  `uv run --package spec-tracker pytest spec-tracker/tests --spec-repo /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`.
- Never reference `.agents/` in product code, tests, docs or comments.
- Cite spec lines as full `path/file.mdx:line`.

---

## 1. Re-vendor slices

### R1: v1 re-vendor (Phase 1, parallel with R2)

**Goal:** bring v1 citations and the vendored schema to `6cfd016a` without changing what any test asserts
(`docs/spec-updates.md:69-95`).

**Steps** (follow `docs/spec-updates.md:73-95` in order):
1. `uv run --package spec-tracker spec-impact 3ea94133bb4e7cfdb1105df75660ff83e66acf62 6cfd016aa671d049c7ae35a0354f09b68168050c --version v1 --spec-repo <checkout> --fix`
   Run it while the pin is still the old one.
2. Fix every "Needs review" citation by hand:
   - subagents rows at `:61`, `:90-97`, `:470`, `:484-490`, `:522`, and RFD lines `189-193`, `663-664`, `1198-1200`;
   - initialization `:308-314 -> :245-251`;
   - session-config-options `:535`, `:541`, `:559`;
   - CLOSE-002, prompt-turn `855,862,866 -> 836,843,847`;
   - CURSOR-001 `707-708`;
   - **ACP-CURSOR-003**, whose old `prompt-turn.mdx:698-701` sits in a deleted region. Fix the citation only; the
     D38 wording is V1-d.
3. Vendor schema 1.32.0 -> 1.38.0 per `src/tck/v1/schema/VENDORED.md`. Bump `SCHEMA_REVISION` in
   `src/tck/v1/protocol.py`, and update the `ERROR_CODES` docstring at `src/tck/v1/protocol.py:136`.
4. RFD stage relabels:
   - **get-auth-state, Draft -> Completed.**
     - AUTH-007: **D20**, drop the RFD citation. Primary becomes `docs/protocol/v1/draft/authentication.mdx:286,331,333`
       plus `docs/protocol/v1/draft/initialization.mdx:420-423`.
     - AUTH-008: **D21**, add `docs/protocol/v1/draft/authentication.mdx:341-346,352` and `#/$defs/AuthState`. Its
       ADVISORY tier is unchanged.
     - Auth ledger `spec-tracker/maps/v1.toml:175-205`: citations only.
   - **session-set-title, Draft -> Completed:** citations only. The ledger entry at `v1.toml:604-607` is deleted
     later in V1-a.
   - **plan-operations, Preview -> Completed:** PLAN-003, line `196 -> 190`.
   - **subagents, Preview -> Completed:** 21 row citations including LIST-004, and about 25 ledger entries.
     - Map section header `v1.toml:434`: "Preview RFD" -> "Completed RFD".
     - The "Preview RFD" phrases in the SUBAGENT-013/017/018 texts.
     - SUBAGENT-018's read-only clause is re-based on `schema/v1/schema.unstable.json#/$defs/SubagentUpdate/properties/capabilities`
       (also `src/tck/v1/conformance/test_subagents.py:294`).
     - **D46:** CLIENTCAP-007 drops its "Preview RFD" wording and stays MANDATORY.
     - Failure messages at `src/tck/v1/conformance/_helpers.py:1139,1146,1168,1309` -> "(Completed RFD)". Docstrings
       at `_helpers.py:881,1093`. The assertions in `tests/v1/test_subagent_helpers.py:488,633` follow.
5. "Unstable" prose for features that are now stable:
   - rows CLIENTCAP-006, CLIENTCAP-007, PLAN-002, PLAN-003, PLAN-004 (the "Unstable feature:" prefix);
   - `src/tck/v1/conformance/test_plan.py:6,66,71`;
   - `test_authentication.py:2`;
   - `_helpers.py:698,875,1190,1269-1270`;
   - fixtures `emits_plan_update_unadvertised.py:2` and `emits_subagent_update_unadvertised.py:2`.

   Keep "unstable" on rows that are still unstable (OPTIONS-*, CURSOR-*, SUGGEST-*, CLIENTCAP-008/009, ARCHIVE-*) and
   every `schema.unstable.json` pointer.
6. Text fixes that only follow the new spec:
   - CONFIG-003 and OPTIONS-006 lose the stale "upstream discrepancy" text, and so does the
     `test_initial_config.py:12-15` docstring.
   - **D2:** ERROR-008 text "ACP-defined codes include `-32003`/`-32004`", with `docs/protocol/v1/draft/error.mdx:73-74`.
   - Optional cosmetics: ACP-JSONRPC-004 and ACP-EXT-001 "should" -> **SHOULD**, also at
     `tests/.../test_jsonrpc.py:90` and `test_extensibility.py:22`.
7. Hand-remap prose line references in docstrings, messages and fixtures, using the base -> target maps in each
   report's Test impact section:
   - the `subagents.mdx` map (about 40 refs);
   - `prompt-turn.mdx:851 -> :832` (`_helpers.py:448,568,580`, `tests/v1/test_run_prompt.py:334`,
     `perm_only_reject_always.py:5`);
   - `overview.mdx:242 -> :318`;
   - `tool-calls.mdx:249 -> :248`.
8. Ledger reason line numbers: the session-list entry around `v1.toml:170`. Set `rfd_audit` to
   `6cfd016aa671d049c7ae35a0354f09b68168050c` (`v1.toml:27`).

**Files:**
- `src/tck/v1/schema/*`, `src/tck/v1/protocol.py`, `src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`;
- `src/tck/v1/conformance/*.py` (prose, docstrings, messages only);
- `tests/v1/test_subagent_helpers.py`, `tests/v1/test_run_prompt.py`, `tests/v1/cli/subagents/test_subagent_controls.py`;
- `tests/fixtures/agents/v1/*.py` (docstrings only).

R1 touches no shared file.

**Fixtures and CLI:** no verdict moves.

**README/docs:** none. R2 owns `README.md:298`.

**Verify:** `uv run pytest tests/v1/test_registry.py tests/v1/test_validation.py`, the spec-tracker suite with
`--spec-repo`, then `uv run pytest`.

### R2: v2 re-vendor and shared wording (Phase 1, parallel with R1)

**Goal:** the same as R1 for v2, plus every shared-file wording change, so that R1 touches no shared file.

**Steps:**
1. `spec-impact ... --version v2 --fix`. Then fix the "Needs review" citations by hand:
   - elicitation ledger L3 (`:446`) -> `docs/protocol/v2/draft/elicitation.mdx:77-79,90-94,96-97`;
   - L4 (`:451`) -> `elicitation.mdx:183-189,221-222,320-321,333`;
   - the security `:59` entries;
   - every row in the `impact-v2-session-setup.md` §2 tables;
   - the CANCEL-001/002 and STATE rows that sit inside hunks.
2. Vendor schema 2.0.0-alpha.16 -> 2.0.0-beta.7 and bump `SCHEMA_REVISION`. Then:
   - `src/tck/v2/protocol.py`: `SESSION_UPDATE_KIND += "session_rewound"` (`:81-110`), plus the comment at `:30-31`
     and the docstring at `:341`.
   - `tests/v2/test_validation.py:330-335`: the `ERROR_CODES` pin goes from 9 to 11 codes, docstring
     `error.mdx:26-36,75-76`.
   - Check `src/tck/v2/validation.py` against the new root `allOf`/`x-methods`, `x-state`/`x-scope`, the `Error`
     `-32022` if/then, and the now-optional `UsageUpdate`/`CompactionUpdate` fields. Change it only if the checks
     flag it.
3. Schema range: ACP-CLIENTCAP-202 `schema/v2/meta.unstable.json:29-39` -> **`:31-42`**, not `:31-39` as plan-draft
   says (clientMethods are at 31-39 and protocolMethods at 40-42). Verify against the vendored file.
4. Inline line numbers in row text:
   - SUBAGENT-202 `:1448`, SUBAGENT-207 `:1209`, PATCH-211, TERMCANCEL-210;
   - ledger reason `v2.toml:495` `(prompt-lifecycle.mdx:1026)` -> `:1031`;
   - slash-commands reasons: `:587-589` "(slash-commands.mdx:49)" -> `:48`, and `:612-614`/`:222-224`
     "152,160-163" -> "153,161-164".
   - COMMANDS-201's in-text `slash-commands.mdx:101` -> `:100`.
5. RFD relabels:
   - **subagents -> Completed:** 28 rows and 18 ledger entries. Failure messages at `src/tck/v2/conformance/_helpers.py:1051,1058,1080,1666`
     and the docstring at `:1005`. The session-refs re-sent ledger entry at `tool-calls.mdx:788-791` is relabelled
     too.
   - **plan-operations:** PLAN-003 `196 -> 190`.
   - **get-auth-state:**
     - AUTH-007: **D20**, the primary becomes `docs/protocol/v2/draft/authentication.mdx:344,389,391`; drop the RFD
       and "Unstable method.".
     - AUTH-008: **D21**, add `authentication.mdx:399-404,410`.
     - Ledger S1/S4/S5/S6 move from the RFD to `authentication.mdx:391,473,393,408`.
   - **session-set-title:** LIST-208's primary becomes `docs/protocol/v2/draft/session-titles.mdx:122`. LIST-208 and
     LIST-209 drop "Unstable feature." and LIST-208 drops its resolved RFD-discrepancy note. The ledger entry at
     `:945` is deleted later in V2-h.
   - These Draft labels stay: session-archive, session-status, session-fork, proxy-chains.
6. "Unstable" prose for stabilized features:
   - rows PLAN-003, AUTH-007, LIST-208, LIST-209;
   - `src/tck/v2/conformance/test_authentication.py:3,293,324`;
   - `test_session_capabilities.py:3,1305`.
7. Text fixes:
   - **D2:** ERROR-008 gains `-32003`/`-32004`.
   - Delete the discrepancy sentence in the elicitation ledger L7 reason (`v2.toml:466-468`).
   - Optional: BATCH-209 "Invalid Request" -> "Invalid request" (and `test_batch.py:5`); re-cite the
     `_advertises_cancel` docstring to `x-deserialize-default-on-error`.
8. Hand-remap prose line references, using the maps in each v2 report's Test impact section: about 127
   `prompt-lifecycle.mdx`, about 128 `tool-calls.mdx`, about 70 `session-setup.mdx` and about 50 `subagents.mdx`
   (plus about 20 fixtures). Also auth, cancellation, content, error, session-delete, slash-commands, the SCO
   fixtures, `test_patches.py:172,190`, `_base.py:1067` (-> `prompt-lifecycle.mdx:1023`), `_base.py:90-94,919-920`
   and `test_idempotency.py`.
9. Map:
   - `v2.toml:145` "Communication Model" -> "Communication model".
   - `rfd_audit` -> `6cfd016aa671d049c7ae35a0354f09b68168050c` (`v2.toml:28`).
   - The header at `v2.toml:1` gets the Preview wording (below).
10. Shared wording. The new wording: "v2 is in Preview upstream (schema `2.0.0-beta.N`). The TCK checks the v2
    *draft* pages and the unstable schema, which may still change." It goes in:
    - `src/tck/v2/schema/VENDORED.md:6-8`, `docs/development.md:15`, `CLAUDE.md:8`, `AGENTS.md:8`;
    - `src/tck/__init__.py:32` (CLI help; **Q8**: grep `tests/` for an assertion on the help text and update it if
      one exists);
    - `src/tck/v2/__init__.py:1`, `src/tck/v2/plugin.py:1`, `src/tck/v2/protocol.py:1,8,27`;
    - optionally `README.md:19` and `README.md:316`.
11. Shared docs:
    - `docs/requirements.md:135` and `docs/spec-updates.md:43`: "Draft > v2" -> "Preview > v2".
    - `docs/mock-client.md:80` (v1 half), `:101`, `:104`: line references.
    - `README.md:298` and `README.md:331`: drop "(unstable)" from the Subagents bullets.

**Files:**
- `src/tck/v2/schema/*`, `src/tck/v2/{protocol,requirements,__init__,plugin}.py`, `src/tck/v2/validation.py` (only if
  flagged), `spec-tracker/maps/v2.toml`;
- `src/tck/v2/conformance/*.py` (prose), `tests/v2/**` (prose and the validation pin), `tests/fixtures/agents/v2/*.py`
  (prose);
- shared files: `src/tck/__init__.py`, `README.md` (`:19`, `:298`, `:316`, `:331`), `CLAUDE.md`, `AGENTS.md`,
  `docs/development.md`, `docs/requirements.md:135`, `docs/spec-updates.md:43`, `docs/mock-client.md`.

**Fixtures:** no verdict moves. Until R2 lands, ACP-ENUM-201 would FAIL a legitimate `session_rewound`.

**Verify:** registry and validation tests, the spec-tracker suite with `--spec-repo`, then `uv run pytest`.

---

## 2. Infra slices

Every infra slice:
- adds unit tests for its helpers (`tests/v1/test_*.py`, `tests/v2/test_helpers.py`, `tests/v2/test_run_prompt.py`);
- keeps every CLI expectation unchanged. If a base change would move an existing expectation, stop and escalate;
- adds no rows.

### I1a: v1 infra, session surface (Phase 2, parallel with I2a)

**Goal:** the v1 helpers and fixture-base behaviour for V1-a, V1-b, V1-e and V1-h, the Q3 harness fix, and the
shared `docs/requirements.md` changes.

1. **Q3** (`.agents/state.md:26`): answer agent requests (permission and so on) during drain and `session/load` on
   the v1 subagents connection. Fix it locally in `src/tck/v1/conformance/_subagents_connection.py` (`_drain`, around
   `:100`), reusing `answer_post_turn_requests` (`_helpers.py:664`). Do **not** change
   `src/tck/common/harness/process.py`, which v2 shares. If a change there turns out to be needed, make it opt-in
   and say so in the hand-off.
2. `src/tck/v1/conformance/_helpers.py`:
   - a `set_title` helper that filters `session_info_update` (written fresh for v1; do not copy v2's);
   - an `auth/status_update` collector;
   - `session_status(agent, sid)` and `quota_status(agent)`;
   - a "request while a turn is in flight" helper: prompt, await the prompt response, send a request, drain to idle.
     V1-a's TITLE-006/007 use it.
3. `tests/fixtures/agents/v1/_base.py`:
   - **`session/set_title`:**
     - add `"session/set_title": "title"` to `_SESSION_CAPABILITY_KEYS` (`:26-34`);
     - answer an unknown id with `-32002` + `data.sessionId`, and a title that is empty after trimming with `-32602`;
     - otherwise store and echo the title, report it in `session/list`, and never generate a title.
   - **Closed sessions:** keep them known and listed (`_handle_close`, around `:737`). TITLE-003 and OPTIONS-012 need
     this. A prompt to a closed session must still be rejected.
   - **`session/status`:** only when `status` is advertised; answer an unknown session with `-32002` +
     `data.sessionId`. Otherwise `-32601`.
   - **`quota/status`:** only when `quota` is advertised; answer with a valid `{pools: []}`. Otherwise `-32601`.
   - **`auth/status_update`:** send it after `authenticate` when the snapshot changes (the `_require_auth` path and
     `_handle_auth_status`, `:592`). Never send two equal consecutive updates.
   - **`session/list`:** report absolute `additionalDirectories`.
   - **Verify only:** SYSPROMPT refusals use `-32602`, and unknown-session `session/options` uses `-32002`.
4. `tests/fixtures/agents/v1/conforming_full.py`: advertise `sessionCapabilities.title`,
   `sessionCapabilities.status` and `quota: {}`. `conforming.py` stays bare.
5. `docs/requirements.md`:
   - add `inferred:cursorRewind` to the gate list (`:70-72`), with one line: judged only after a cursor advertising
     `capabilities.rewind` is announced. No agent `initialize` marker exists; `session.rewind` is the client's.
   - **D56** in § Tiers: RFC 2119 keywords count only in all caps (RFC 8174), including in schema descriptions.
     Keyword-less statements are tiered case by case, with the reason in the row text.

**Files:** `src/tck/v1/conformance/{_helpers,_subagents_connection}.py`,
`tests/fixtures/agents/v1/{_base,conforming_full}.py`, new helper tests under `tests/v1/`, `docs/requirements.md`.

**Docs:**
- `docs/requirements.md`, as above.
- `docs/harness.md`, only if `process.py` changes, which should not happen.

**Verify:** `uv run pytest tests/v1`, then `uv run pytest`.

### I2a: v2 infra, prompt/permission/cancel (Phase 2, parallel with I1a)

**Goal:** the helpers and base behaviour for V2-a (item-cancel unknown session), V2-d (cancel) and V2-e
(permissions), plus the Q3 check for v2.

1. `src/tck/v2/conformance/_helpers.py`:
   - **`PermissionPolicy`** (`:2052`) gains two policies:
     - `"error"`: answer with a JSON-RPC error `-32603`, not `-32601`. `_answer_permission` (`:2123`) needs an error
       path. Used by **D16**.
     - `"stale_option"`: on the second or later request of a turn, select an `optionId` that was offered earlier and
       is absent now; otherwise record a note so the test SKIPs. Used by **D85**.
   - **Prompt-after-cancel driver**, modelled on `prompt_during_active_work` (`:3018`). It writes `session/cancel` and
     prompt B back to back, with no await between the two writes (Q4, `.agents/research/q4-cancel-prompt-ordering.md`).
     It returns:
     - B's id and response;
     - the transcript indices of the cancel, the B write, the first `cancelled` idle and B's turn-ending idle;
     - `cancel_exercised`;
     - `idle_before_b_sent`.
   - **D4 follow-up probe** `_UnknownSessionProbe` in `drive_item_cancel`, with `ItemCancelRun` fields
     `tool_call_unknown_session` and `terminal_unknown_session`:
     - send it only after an item of that kind advertised `cancel`, and after the main request is answered;
     - use the main item's id with `sessionId: "_tck_unknown_session"`;
     - judge it with `assert_unknown_session_error` (`_helpers.py:444`).
   - **Q3 (v2):** v2 has no `_subagents_connection.py`. `resume_session` (`:286`) and `drain_quiet` (`:368`) never
     answer agent requests. Trace whether any v2 subagent test drains or resumes while a child can still ask. If one
     does, answer with the run's permission policy, or with `-32601`.
2. `tests/fixtures/agents/v2/_base.py`:
   - **Item cancel:** `_handle_tool_call_cancel` and `_handle_terminal_cancel` (`:1590`, `:1615`) check the session
     first. An unknown session gets `_unknown_session` (`-32002` + `data.sessionId`); only after that does the item
     check (`-32602`) apply.
   - **Permissions:** `AsksPermissionAgent._settle_permission_tool_call` (`:1882-1895`) sends `in_progress` before
     `completed` when approved (**D73**).
   - **Opt-in option ids:** add a per-request option-id mode for the D85 self-test. The default stays constant ids,
     so `stale_option` SKIPs by default.
   - **Verify only:**
     - an error reply is not approval (`:1917-1919`);
     - `_handle_cancel` and `_cancel_held_prompts` give a post-cancel prompt B the `cancelled` idle first;
     - `-32601` for unadvertised `auth/status`, `session/set_title`, `quota/status` and `session/status`
       (`:431-450`).
3. `docs/mock-client.md`:
   - the permission table (`:54-60`) gains `error` and `stale_option` (v2 only);
   - around `:47` and `:78-84`: the prompt-after-cancel driver, and when "in progress" counts as exercised.

**Files:** `src/tck/v2/conformance/_helpers.py`, `tests/fixtures/agents/v2/_base.py`, `tests/v2/test_helpers.py`,
`tests/v2/test_run_prompt.py`, `docs/mock-client.md`.

**Expected moves:** none. The PERM rows that would see `in_progress` do not exist yet.

**Verify:** `uv run pytest tests/v2`, then `uv run pytest`.

### I1b: v1 infra, cursors/fork/rewind (Phase 3, parallel with L2)

**Goal:** the fork, cursor and rewind behaviour that V1-c, V1-d and V1-g need, so that `conforming_full` can PASS
the new rows.

1. `src/tck/v1/conformance/_helpers.py`:
   - a rewind connection builder, `clientCapabilities.session: {cursors: {}, rewind: {}}`;
   - `rewind_cursors(transcript)` and `send_rewind(agent, sid, cursor_id)`, which collects updates until the response;
   - a replay-text extractor for a `session/load` window (`user_message_chunk` text), used by FORK-006/007;
   - `fork_session` accepting omitted, explicit `null` or a given `cursorId`.
2. `tests/fixtures/agents/v1/_base.py`:
   - **Prompt history:** record user prompts as `user_message_chunk` in history, so that `session/load` replays them.
     Check that LOAD, CURSOR-004 and RESUME-002 stay green.
   - **Fork:**
     - a fork without `cursorId`, or with `null`, succeeds and the fork can be prompted;
     - a fork at a cursor stores the source history up to that cursor;
     - the fork's own turns stay in the fork and never reach the source.
3. `tests/fixtures/agents/v1/_cursors.py`:
   - **Fork cursor:** confirm that the fork cursor anchored `after` the last entity is announced at each turn end and
     each replay end (`:5-9,38-45`). FORK-005 needs this.
   - **`session/rewind`**, only when the client advertised `session.rewind`:
     - rewind-capable cursors;
     - `session_rewound` before the response;
     - history truncated and the cursor invalidated;
     - `-32602` for an unissued cursor, a non-rewind cursor, or a reuse.
   - Optionally a rewind-only cursor, so that the CURSOR-003 rewind-only probe is exercised.
4. `conforming_full.py`: nothing beyond what I1a did, unless the rewind connection needs it.
5. `docs/mock-client.md`: the v1 rewind connection.

**Files:** `src/tck/v1/conformance/_helpers.py`, `tests/fixtures/agents/v1/{_base,_cursors,conforming_full}.py`,
helper tests, `docs/mock-client.md`.

**Verify:** `uv run pytest tests/v1/cli/session_replay tests/v1`, then `uv run pytest`.

### I2b: v2 infra, session surface (Phase 4, parallel with L1)

**Goal:** base and helper behaviour for V2-a (JSON-RPC null id), V2-b, V2-f/g (auth), V2-h (titles), V2-i (list),
V2-l/m (fork), V2-n (child fork), V2-o (rewind), V2-p (quota/status) and V2-s (locations).

1. `src/tck/v2/conformance/_helpers.py`:
   - move `_set_title` out of `test_session_capabilities.py` (`:1308-1340`);
   - a "request while a turn is in flight" helper (TITLE-006/007, CONFIG-216);
   - `rewind_connection` with `capabilities: {session: {rewind: {}}}`;
   - `rewind_session(agent, sid, cursor_id)`, which collects updates until the response;
   - `quota_status(agent)` and `session_status(agent, sid)`;
   - `_fork_session(cursor_id=...)` accepting explicit `None` (send `null`) as well as omitted;
   - "fork then resume with replay from start", returning the fork's replay;
   - a user-text finder over replay updates.
2. `tests/fixtures/agents/v2/_base.py`:
   - **JSON-RPC:** a message with a `method` and `"id": null` gets `{"id": null, "error": {"code": -32600, ...}}` and
     is not dispatched (D5).
   - **MCP:** `_setup_rejection` (`:556`) rejects a stdio `command` that is not absolute with `-32602` (D10). Dead
     absolute paths still continue (D7).
   - **Titles:** `_handle_set_title` (`:904-916`) stores a per-session title, including for closed sessions.
     `_handle_list_sessions` (`:847-871`) returns it.
   - **Auth:** `_handle_login` and `_handle_logout` (`:507-514`) send `auth/status_update` with the new snapshot when
     `auth.status` is advertised and the state changed. Never two equal consecutive updates.
   - **List order:** `session/list` emits RFC 3339 `updatedAt`, most recent first (LIST-210 PASSes instead of SKIPs).
   - **Fork:**
     - a fork at a cursor stores the source history up to that cursor;
     - a fork without a cursor stores the whole current history;
     - the fork's turns stay in the fork;
     - `session/resume` of a fork replays its stored history.
   - **`session/rewind`:** `session_rewound` before the response, history truncated, cursor invalidated (a retry gets
     `-32602`), and unissued or non-rewind cursors get `-32602`. `-32601` when not advertised.
   - **`quota/status`:** a valid `pools` snapshot when advertised.
   - **`session/status`:** an unknown session gets `-32002` + `data.sessionId`.
3. `tests/fixtures/agents/v2/_cursors.py`:
   - announce an end cursor anchored `after` the last entity, with `capabilities.fork`, before the idle
     `state_update` and at the end of a full replay (before the resume response) (D41);
   - add `rewind: {}` to cursor capabilities only when the client advertised `session.rewind`;
   - `forks_without_cursors.py` must not gain the end cursor.
4. `conforming_full.py`:
   - advertise `capabilities.quota` and `capabilities.session.status`;
   - implement rewind on the rewind connection;
   - reject a child `session/fork` with `-32602` if it exposes children and advertises fork;
   - one absolute `locations` entry on a tool call (PATCH-217).
5. `docs/mock-client.md:13-19`: "the one v2 connection that advertises a feature" becomes two connections: prompt
   suggestions, and the rewind connection `capabilities.session.rewind`.

**Files:** `src/tck/v2/conformance/_helpers.py`, `src/tck/v2/conformance/test_session_capabilities.py` (only the
`_set_title` move), `tests/fixtures/agents/v2/{_base,_cursors,conforming_full}.py`, helper tests,
`docs/mock-client.md`.

**Expected moves:** none. In particular `set_title_no_info_update.py` stays `{LIST-208}` and
`set_title_info_update_after_response.py` stays `{LIST-209}`.

**Verify:** `uv run pytest tests/v2`, then `uv run pytest`.

---

## 3. Ledger slices (pure items only)

Rules for both slices:
- Edit only the map file.
- Name only ids that already exist (Q7: first check whether spec-tracker validates ids named in reasons).
- Citations end with `@ <pin>`, the same as rows.
- Block **B** below holds keyworded items that `.agents/state.md` does not name. The triage rule
  (`.agents/state.md:15`) leaves them to orchestrator judgement. **The orchestrator confirms block B before L1/L2
  start.** Items it strikes are dropped.

### L1: v1 ledger (Phase 4, parallel with I2b)

File: `spec-tracker/maps/v1.toml` only. All citations are `docs/protocol/v1/draft/...`.

**Block A** (decided in `.agents/state.md`, or listed by plan-draft §3 as "no decision needed"):

| # | Change | Citation | Decision |
|---|---|---|---|
| 1 | Delete "SHOULD advertise `auth.status`" (`:180`) | — | D22 |
| 2 | Auth L1 re-cite (`:175`) | `authentication.mdx:333`; `#/$defs/AuthStatusRequest` | §3 no decision |
| 3 | Auth L4 widened to "no secrets in any field" (`:190`) | `authentication.mdx:413`; `#/$defs/AuthAccount` | §3 no decision |
| 4 | `-32003`: not observable; ERROR-008 accepts the code | `error.mdx:73`; `docs/rfds/quotas-and-limits.mdx:403-406 (Draft RFD)` | D51 #1 (G11 b: the docs state it) |
| 5 | Quota snapshot content (MUST NOT invent a value; stable `poolId` SHOULD): not observable | `#/$defs/QuotaMeter`; `#/$defs/QuotaPool/properties/poolId` | D51 #2 |
| 6 | Rewind during a turn: Deferred (race) | `#/$defs/RewindSessionRequest` | D51 #4 |
| 7 | Stop the background work that rewound history started: Deferred | `#/$defs/RewindSessionRequest` | D51 #5 |
| 8 | `mcp/message` attribution; replaces subagents NL1: Deferred (no MCP-over-ACP provider) | `subagents.mdx:158`; `#/$defs/MessageMcpRequest/properties/sessionId`, `.../toolCallId` | D51 #7 |
| 9 | A fork does not inherit the source's cursors: not observable (`cursorId` is unique only within a session, `prompt-turn.mdx:617`) | `session-fork.mdx:102` | D42 / G9 |
| 10 | "SHOULD fork at the latest position it can": not observable | `session-fork.mdx:122` | G9 |
| 11 | Markdown `content` is the complete plan: not observable | `agent-plan.mdx:104-106`; `#/$defs/PlanMarkdown/properties/content` | D55 |
| 12 | `planId` is unique within the session: not observable | `agent-plan.mdx:55`; `#/$defs/PlanId` | G12 |
| 13 | Plan "falls back" statement restated (`:403`) | `agent-plan.mdx:53`; `initialization.mdx:176-177` | §3 no decision |
| 14 | Plan "complete list" reason "line 177" -> "line 167" (`:408`) | `agent-plan.mdx:163` | §3 no decision |
| 15 | Subagents late-response entry split into SHOULD NOT restart and MUST NOT permit a new task (`:481-484`) | `subagents.mdx:478`; `docs/rfds/subagents.mdx:1199-1201 (Completed RFD)` | §3 no decision |

**Block B** (keyworded, not named in `.agents/state.md`; orchestrator confirms):
- prompt-turn N1, notices: `prompt-turn.mdx:342-346`;
- prompt-turn N2, compaction summary: `prompt-turn.mdx:558-563`;
- subagents NL2, cancelling the parent's work after the response: `subagents.mdx:411,414`;
- "events sent automatically" citation: add `subagents.mdx:409`;
- cancellation internal SHOULD: `cancellation.mdx:35-38`;
- session-setup notices not replayed: `session-setup.mdx:144-145`;
- elicitation entry widened to the new MUST: `elicitation.mdx:105-111`;
- tool-calls parent -> child message;
- agent-plan SHOULDs at `agent-plan.mdx:14` and `:161`;
- the auth L4/L5 merge, which is cosmetic.

For each item in block B, the L1 programmer confirms that an all-caps keyword is in the cited sentence. If it is
not, the item is dropped and reported.

**Verify:** the spec-tracker suite with `--spec-repo`, then `uv run pytest`.

### L2: v2 ledger (Phase 3, parallel with I1b)

File: `spec-tracker/maps/v2.toml` only. All citations are `docs/protocol/v2/draft/...`.

**Block A:**

| # | Change | Citation | Decision |
|---|---|---|---|
| 1 | Delete "SHOULD advertise `auth.status`" (S2, around `:405`) | — | D22 |
| 2 | E1 reason -> "Deferred: needs mock-client URL-mode elicitation" | `authentication.mdx:183,195` | D26 |
| 3 | E2 reason -> Deferred, same blocker | | D26 |
| 4 | E3 reason -> "Not observable unattended" | `authentication.mdx:217-219` | D26 |
| 5 | E6 reason -> "Not conclusive: no keyword; gating is the agent's choice" | `authentication.mdx:197,273-274,281` | D26 |
| 6 | Delete the Icon `src` entry (`:673-676`) | — | D53 |
| 7 | Add: agents SHOULD use the conventional platform signal name in `exitStatus.signal`; the platform is not on the wire | `tool-calls.mdx:552-554` | D17 |
| 8 | Add: markdown `content` is the complete plan | `agent-plan.mdx:88-92`; `#/$defs/PlanMarkdown/properties/content` | D55 |
| 9 | Add: `planId` is unique within the session: not observable | `agent-plan.mdx:58-60`; `#/$defs/PlanId` | G12 |
| 10 | Add NL3: a fork does not inherit the source's cursors: not observable (`prompt-lifecycle.mdx:971`) | `session-fork.mdx:108` | D42 / G9 |
| 11 | Add NL4: "SHOULD fork at the latest position it can": not observable | `session-fork.mdx:129` | G9 |
| 12 | Cursor-acceptance entry (`:246-249`): add the source-cursors-stay-valid citation | `session-fork.mdx:107` | G9 |
| 13 | Add `-32003` (no Draft RFD citation) | `error.mdx:75`; `#/$defs/QuotaExceededErrorData` | D51 #1 |
| 14 | Add quota snapshot content | `#/$defs/QuotaMeter`; `#/$defs/QuotaPool/properties/poolId` | D51 #2 |
| 15 | Add rewind while foreground work runs (cancel, then rewind): Deferred | `#/$defs/RewindSessionRequest` | D51 #4 |
| 16 | Add stop background work started by removed history: Deferred | `#/$defs/RewindSessionRequest` | D51 #5 |
| 17 | Add `mcp/message` attribution: Deferred | `subagents.mdx:143`; `#/$defs/MessageMcpRequest/properties/sessionId`, `.../toolCallId` | D51 #7 |
| 18 | session-setup ledger[30] reason: "Not observable: a client cannot know which keys the agent considers current" | `session-setup.mdx:332-334` | §3 no decision |
| 19 | Close/delete/archive entry (`:518`) widened to inactive sessions | `session-setup.mdx:477`; `session-delete.mdx:95`; `session-list.mdx:249` | §3 no decision |
| 20 | Archive entries: `:575` becomes "`session/unarchive` never resumes a session."; `:580` drops "loading" and changes "(line 248)" to 250 | `session-list.mdx:250,251` | §3 no decision |
| 21 | Subagents fork entry (`:918-919`): `capabilities.session.fork`, citation moves | `subagents.mdx:440-442` | §3 no decision |
| 22 | Unknown-state entry (around `:842`): the parent mirror is now a SHOULD | `subagents.mdx:364,368-369` | §3 no decision |
| 23 | Late-response entry (around `:852`): SHOULD NOT restart, MUST NOT permit a new task | `subagents.mdx:424` | §3 no decision |
| 24 | Replay-does-not-reissue reason (around `:857`) cites the docs | `subagents.mdx:492` | §3 no decision |
| 25 | Parent cancel and a surviving child's requests (around `:902`): new reason | `subagents.mdx:402,409,421,422` | §3 no decision |
| 26 | Housekeeping statement: "...unless it makes it visible, as a tool call it then lists like any other work" | `prompt-lifecycle.mdx:198,200` | §3 no decision |
| 27 | Store-key example becomes "a one-way function such as UUIDv5" | `prompt-lifecycle.mdx:488` | §3 no decision |
| 28 | Internal-cancellation entry drops "LLM context limit" | `cancellation.mdx:64,66,68` | §3 no decision |
| 29 | Terminal-cancel entry: add the `:622` sentence; final status is PATCH-211's | `tool-calls.mdx:622` | §3 no decision |
| 30 | Security multi-user entry drops "and elicitations" | `security.mdx:60` | §3 no decision |
| 31 | Elicitation L3 statement: one of `sessionId`/`requestId`, omitted not `null`; no `toolCallId` with `requestId` | `elicitation.mdx:77-79,90-94,96-97` | §3 no decision |
| 32 | Elicitation N4 merged into L5; N6 merged into L4 | `elicitation.mdx:247,254-256`; `:320-323` | §3 merges |
| 33 | Add: a selected custom or unknown option kind is not approval unless understood (reason names the existing PERM-002/204) | `tool-calls.mdx:352-354,377` | §3 forced (tool-calls L2) |

**Block B** (keyworded, not named in `.agents/state.md`; orchestrator confirms; L2 checks the keyword):
- prompt-lifecycle L1: `unknown` when observability is lost (`prompt-lifecycle.mdx:1315-1316`, `#/$defs/UnknownStateUpdate`);
- L3: agent-initiated work is foreground work (`:160,162`);
- L4: notices carry nothing required (`:708-710`);
- L5: behave as if a notice was unseen (`:707-708`);
- L6: a reported compaction ends with a final status (`:841`);
- L7: compaction summary faithfulness (`:919-924`);
- error stop reason SHOULD (`:1249`);
- tool-calls L4: SHOULD report tool invocations (`tool-calls.mdx:17`);
- elicitation N1, request shape (`elicitation.mdx:67-75,149,164,166,169,208-215`);
- elicitation N2 merged with the security multi-user bind MUST (`elicitation.mdx:99-101`; `security.mdx:60`);
- elicitation N3 (`elicitation.mdx:171-172`);
- the `elicitation.mdx:307-310` citation added to the "ignore late responses" entry (`:799-802`);
- agent-plan L2 (`agent-plan.mdx:16`) and L3 (`agent-plan.mdx:164`);
- session-setup L2-L5 (`session-setup.mdx:617-619`, `:293-294`, `:564`, `:623`);
- transports widening (`transports.mdx:73`).

**Verify:** the spec-tracker suite with `--spec-repo`, then `uv run pytest`.

---

## 4. v1 area chain (serial; each slice after the previous one merged)

Every v1 slice owns `src/tck/v1/requirements.py`, `tests/v1/cli/_expectations.py`, `tests/v1/test_registry.py`,
and `spec-tracker/maps/v1.toml` for row-coupled items only. Its README edits stay inside `README.md:276-313`.

### V1-a: session titles (W1)

**Decisions:**
- G6 and D28 rows, with the TITLE-006 ledger;
- D67;
- the set_title ledger deletion.

Every test carries `@pytest.mark.capability("agentCapabilities.sessionCapabilities.title")`. A `-32000` answer SKIPs
with `AUTH-GATED:`. Titles are nonces (`TCK title <8 hex>`).

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| TITLE-001 | A | `set_title` on a never-issued session gets `-32002` with `data.sessionId` | `docs/protocol/v1/draft/session-titles.mdx:103` (`docs/protocol/v1/draft/error.mdx:53,57`; `#/$defs/SetSessionTitleRequest`) | fabricated id, valid title |
| TITLE-002 | A | `title: ""` is rejected, with `-32602` (one row covers both) | `docs/protocol/v1/draft/session-titles.mdx:99,104,105` (`docs/protocol/v1/draft/error.mdx:47`) | a valid rename first (SKIP if refused), then `""` |
| TITLE-003 | C `agentCapabilities.sessionCapabilities.title` | An existing but inactive session (closed, still listed) is not answered `-32002` | `docs/protocol/v1/draft/session-titles.mdx:69-72` (`docs/protocol/v1/draft/error.mdx:57`) | new -> close -> list -> `set_title`. SKIP without close or list, or if not listed |
| TITLE-004 | C, same gate | A success result validates as `SetSessionTitleResponse` with a non-empty string `title`. Equality is not asserted | `docs/protocol/v1/draft/session-titles.mdx:6,79,91-95,99,104` (`#/$defs/SetSessionTitleResponse`) | rename a fresh session |
| TITLE-005 | C, same gate | After renames T1 and T2, `session/list` shows the last stored title | `docs/protocol/v1/draft/session-titles.mdx:111,117` (`docs/protocol/v1/draft/session-list.mdx:150-152`) | SKIP without `list` |
| TITLE-006 | A | After a successful `set_title`, no later generated title replaces it (FAIL-only) | `docs/protocol/v1/draft/session-titles.mdx:8,109-112,116` | prompt, then `set_title` mid-turn via the I1a helper; after the drain, FAIL on a differing `session_info_update` title or list title |
| TITLE-007 | A | A rename that lands mid-turn does not cancel the turn | `docs/protocol/v1/draft/session-titles.mdx:112` | same transcript as TITLE-006; SKIP if the turn ended first |

**Ledger, row-coupled:** delete the set_title entry (`v1.toml:604-607`). Its halves are now TITLE-001, TITLE-002 and
TITLE-006.

**Files:**
- new `src/tck/v1/conformance/test_session_titles.py`;
- new `tests/v1/cli/session_lifecycle/test_session_titles.py`;
- the id lists in `tests/v1/cli/connection_setup/test_initialize.py`;
- new fixtures.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `set_title_unknown_session_succeeds.py` | WARN {TITLE-001} |
| `set_title_accepts_empty.py` | WARN {TITLE-002} |
| `set_title_closed_session_not_found.py` | FAIL {TITLE-003} |
| `set_title_empty_result.py` | FAIL {TITLE-004} |
| `set_title_list_keeps_old_title.py` | FAIL {TITLE-005} |
| `set_title_generated_title_replaces.py` | WARN {TITLE-006} |
| `set_title_mid_turn_cancels_turn.py` | WARN {TITLE-007} |

Expectation sets:
- `conforming.py` SKIPs all seven: add them to its skip set.
- `conforming_full.py` PASSes TITLE-001..005. TITLE-006/007 PASS or SKIP; record which.

**README:**
- `README.md:283-285`: add `session/set_title`.
- `README.md:302-303`: add set_title errors.

**Verify:** `uv run pytest tests/v1/cli/session_lifecycle tests/v1/test_registry.py`, then `uv run pytest`.

### V1-b: authentication (W2)

**Decisions:** D23, D24, D59, D60, Q1 (v1), and verification of D20/D21 (done in R1).

| Id | Tier / gate | Rule | Primary citation | Test |
|---|---|---|---|---|
| AUTH-007 (D60) | C `agentCapabilities.auth.status`, unchanged | Widened: `auth/status` is accepted at any time after `initialize` | `docs/protocol/v1/draft/authentication.mdx:286,331,333`; `docs/protocol/v1/draft/initialization.mdx:420-423` | a second bound test probes after `session/new`, and after `authenticate` when `--auth-method` is given |
| AUTH-009 (D23) | A, test gated on `auth.status` | When `authenticate` changes the snapshot, the agent sends `auth/status_update` with the new snapshot | `docs/protocol/v1/draft/authentication.mdx:434`; `#/$defs/AuthStatusUpdateNotification` | `authenticate=False` connection: status (SKIP unless `unauthenticated`), `authenticate` (needs `--auth-method`), status (SKIP if unchanged), then wait a quiet period |
| AUTH-010 (D23) | A | No two consecutive `auth/status_update`s carry equal snapshots (`state` + `accounts`; omitted = `[]`; `_meta` ignored) | `docs/protocol/v1/draft/authentication.mdx:434` | passive; SKIP with fewer than 2 updates |
| AUTH-011 (D59) | A | `not_required` -> `session/new` on the same connection is not `-32000` | `docs/protocol/v1/draft/authentication.mdx:345,348` | fresh connection; SKIP unless `not_required` |
| AUTH-012 (D24) | A | `authenticated` -> `accounts` is non-empty and at least one entry has `active: true` | `docs/protocol/v1/draft/authentication.mdx:343,350,411` | reuse `_fresh_auth_status` |
| AUTH-006 (Q1) | M, unchanged | Drop "`null` `args`/`env` counts as omitted" from the text | — | see Q1 below |

**Q1 (v1):**
- Remove the `x-deserialize-default-on-null` carve-out in `src/tck/v1/validation.py:25-29,46-60`.
- Flip `tests/v1/test_validation.py:317-346`: `null` is now rejected.
- Optional fixture `terminal_auth_null_args.py`, expected FAIL {AUTH-006}.

**Ledger, row-coupled:**
- delete auth L3 (`v1.toml:185`), replaced by AUTH-012;
- delete auth L7 (`:205`), replaced by AUTH-009/010;
- delete `v1.toml:428-431` (the `x-deserialize-default-on-null` statement), which follows from Q1. Flagged:
  [risk 7](#open-risks);
- block B: add the auth state-semantics entry, whose reason names AUTH-011/012
  (`docs/protocol/v1/draft/authentication.mdx:339-346,350,356,412`).

**Files:** `src/tck/v1/conformance/test_authentication.py`, `src/tck/v1/validation.py`,
`tests/v1/test_validation.py`, `tests/v1/cli/connection_setup/test_authentication.py`, new fixtures.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `auth_status_rejects_after_session.py` | FAIL {AUTH-007} |
| `auth_status_no_update_after_login.py` | WARN {AUTH-009} |
| `auth_status_duplicate_updates.py` | WARN {AUTH-010} |
| `auth_not_required_but_gated.py` | WARN {AUTH-011}. Its `-32000` makes other tests SKIP `AUTH-GATED:`, so the CLI test asserts within `-k authentication` only |
| `auth_authenticated_no_accounts.py` | WARN {AUTH-012} |

`conforming_full.py` SKIPs AUTH-009 and AUTH-012 (`not_required`).

**README:** `README.md:293-294`: add `auth/status_update`.

**Verify:** `uv run pytest tests/v1/cli/connection_setup tests/v1/test_validation.py`, then `uv run pytest`.

### V1-c: fork, plain probes (W3)

**Decisions:** D39, D40, D64.

Gate is `agentCapabilities.sessionCapabilities.fork`. Probes fork an idle TCK session with its own `cwd`,
`mcpServers: []` and no optional fields.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| FORK-001 (D39) | C fork | A fork without `cursorId` (omitted, and `null`) succeeds with a schema-valid result and a new `sessionId`. Any error FAILs; `-32000` SKIPs | `docs/protocol/v1/draft/session-fork.mdx:81,108,122` (`#/$defs/ForkSessionRequest/properties/cursorId`, `#/$defs/ForkSessionResponse`) | after one completed turn |
| FORK-002 (D64) | C fork | The fork is active: `session/prompt` on it ends with a StopReason, not `-32002` | `docs/protocol/v1/draft/session-fork.mdx:97`; `docs/protocol/v1/draft/prompt-turn.mdx:721` (`docs/protocol/v1/draft/error.mdx:53`) | SKIP if the fork fails |
| FORK-003 (D64) | A | A fork of an unknown source gets `-32002` + `data.sessionId` | `docs/protocol/v1/draft/error.mdx:53,69`; `docs/protocol/v1/draft/session-fork.mdx:127` | fabricated source |
| FORK-004 (D40) | A | Advertising fork SHOULD come with `loadSession` | `docs/protocol/v1/draft/session-fork.mdx:99` (`docs/rfds/session-fork.mdx:68 (Draft RFD)`) | from the `initialize` result |

**Files:** new `src/tck/v1/conformance/test_session_fork.py`, new `tests/v1/cli/session_replay/test_session_fork.py`,
new fixtures.

**Fixtures:**
- New `fork_requires_cursor.py`: FAIL {FORK-001}.
- Existing `options_fork_always_fails.py` now also FAILs FORK-001. Update its docstring FAIL set; its CLI test is
  scoped `-k test_initial_config`, so the CLI expectation does not change.
- New `fork_session_not_active.py`: FAIL {FORK-002}.
- New `fork_unknown_source_succeeds.py`: WARN {FORK-003}.
- New `fork_without_load_session.py`: WARN {FORK-004}.

**README:** `README.md:283-285`: add `session/fork`.

**Verify:** `uv run pytest tests/v1/cli/session_replay`, then `uv run pytest`.

### V1-d: fork, cursors and replay (W4)

**Decisions:**
- D38;
- D41;
- G9 FORK-006/007;
- the cursor-acceptance ledger reword.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| CURSOR-003 (D38) | unchanged | Text "(a whole-session fork)" -> "(a fork at a position the agent chooses)" | `docs/protocol/v1/draft/prompt-turn.mdx:676-680,682`; `docs/protocol/v1/draft/session-fork.mdx:108,122,128`; `#/$defs/ForkSessionRequest/properties/cursorId` | none |
| FORK-005 (D41) | A, test gated on fork | Each turn end (a `cursor_update` before the prompt response) and each replay end announces a fork-capable cursor anchored `after` the last entity | `docs/protocol/v1/draft/session-fork.mdx:115` (`docs/protocol/v1/draft/prompt-turn.mdx:633,648-651`) | over CURSOR-001's connection; windows whose last entity has no id are not judged |
| FORK-006 (G9 a) | C fork | Source unchanged: TCK prompt text sent to the fork never appears in a later full `session/load` replay of the source | `docs/protocol/v1/draft/session-fork.mdx:101` (`docs/protocol/v1/draft/session-fork.mdx:6`; `docs/protocol/v1/draft/session-setup.mdx:136`) | SKIP without `loadSession` or if the fork fails. Positive control: SKIP if the source replay lacks its own prompt text |
| FORK-007 (G9 b) | C fork | A fork at the first turn's end cursor replays the first prompt and not the second (the fork point is fixed) | `docs/protocol/v1/draft/session-fork.mdx:106,112,118` (`docs/protocol/v1/draft/session-setup.mdx:136`) | 2 turns, fork at the turn-1 end cursor, load the fork. SKIP without a fork-capable end cursor, `loadSession` or a successful fork. Prompt A missing from the fork's replay SKIPs ([risk 5](#open-risks)) |

**Ledger, row-coupled:** in the cursor-acceptance entry (`v1.toml:121`):
- add `docs/protocol/v1/draft/session-fork.mdx:101`;
- re-cite `docs/protocol/v1/draft/prompt-turn.mdx:686-690`;
- reword the reason's "A positive `session/fork` at a fresh cursor is left out", which FORK-007 makes stale.

**Files:** `src/tck/v1/conformance/test_cursors.py` (reusing `cursors_connection`), `test_session_fork.py`, new
fixtures, `tests/v1/cli/session_replay/test_cursors.py`, `test_session_fork.py`.

**Fixtures:**
- New `end_cursor_after_response.py`: WARN {FORK-005}.
- New `fork_changes_source.py`: FAIL {FORK-006}.
- New `fork_point_moves.py`: FAIL {FORK-007}.
- Existing `fork_ignores_cursor_id.py`: reword the docstring. It likely also FAILs FORK-007; the set at
  `tests/v1/cli/session_replay/test_cursors.py:19` grows, so verify.
- `forks_without_cursors.py` SKIPs FORK-005 and FORK-007. Its scoped check (`:41`) lists them.

**README:** `README.md:291-292`: forks without a cursor succeed, end-of-turn fork cursor, fork point fixed, source
unchanged.

**Verify:** `uv run pytest tests/v1/cli/session_replay`, then `uv run pytest`.

### V1-e: config, options, list, systemPrompt (W5)

**Decisions:** D30, D33 (with Q5), D35, D36, D62, D63.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| OPTIONS-004 (D36) | C, unchanged | Third probe `[{"configId":"x","type":"boolean","value":"x"}]` -> `-32602`, on a connection that advertises `clientCapabilities.session.configOptions.boolean`; on new and on fork | `docs/protocol/v1/draft/session-config-options.mdx:475,542-544,566` | — |
| OPTIONS-012 (D33/Q5) | C `agentCapabilities.sessionCapabilities.options` | `session/options` for an existing inactive session (closed, still listed) succeeds and validates as `SessionOptionsResponse` | `docs/protocol/v1/draft/error.mdx:71`; `docs/protocol/v1/draft/session-config-options.mdx:508` (`docs/rfds/session-options.mdx:87 (Preview RFD)`) | binds to OPTIONS-002's flow; needs close and list; SKIP otherwise |
| OPTIONS-003 (D35) | unchanged | Keep. Add `docs/protocol/v1/draft/error.mdx:71`. The row text records the conflict: the docs have no keyword at `session-config-options.mdx:508` and a SHOULD at `error.mdx:53`, while the Preview RFD says MUST at `docs/rfds/session-options.mdx:87` | — | — |
| OPTIONS-013 (D62, v1-only) | A, test gated like 003 | The unknown-session `session/options` error carries `-32002` | `docs/protocol/v1/draft/session-config-options.mdx:508`; `docs/protocol/v1/draft/error.mdx:53,71` | same probe as 003 |
| SYSPROMPT-004 (D63, v1-only) | A, test gated on `systemPrompt` | The SYSPROMPT-002/003 refusals use `-32602` (RECOMMENDED); SYSPROMPT-002 itself is unchanged | `docs/protocol/v1/draft/session-setup.mdx:431` | reuse the 002/003 errors |
| LIST-005 (D30) | C `agentCapabilities.sessionCapabilities.additionalDirectories` (also needs `list`) | Every `SessionInfo.additionalDirectories` entry is absolute | `#/$defs/SessionInfo/properties/additionalDirectories`; `docs/protocol/v1/draft/session-list.mdx:141-147` | new session with an absolute dir -> list; SKIP if absent |

**Files:** `src/tck/v1/conformance/{test_initial_config,test_session_options,test_session_capabilities}.py`, new
fixtures, `tests/v1/cli/session_config/*`, `tests/v1/cli/session_lifecycle/test_session_capabilities.py`.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `options_closed_session_not_found.py` | FAIL {OPTIONS-012} |
| `options_unknown_session_wrong_code.py` | WARN {OPTIONS-013} |
| `sysprompt_wrong_error_code.py` | WARN {SYSPROMPT-004} |
| `list_relative_additional_dirs.py` | FAIL {LIST-005} |

D36 needs no fixture: the base and the malformed fixtures already behave.

**README:** `README.md:287`: `session/options` for an inactive session.

**Verify:** `uv run pytest tests/v1/cli/session_config tests/v1/cli/session_lifecycle`, then `uv run pytest`.

### V1-f: misc wire and subagent text (W6)

**Decisions:** D44, D45, D78, D79, D88.

| Id | Tier / gate | Change | Citation |
|---|---|---|---|
| CLIENTCAP-006 (D78, v1-only) | M, unchanged | Extra connection with `clientCapabilities.plan: null` | add `docs/protocol/v1/draft/initialization.mdx:174-178` |
| META-002 (D79, new, v1-only) | A | Agent-sent root `_meta` keys `traceparent`, `tracestate` and `baggage` carry W3C trace-context values (`traceparent` matches the W3C regex). Passive; SKIP when absent | `docs/protocol/v1/draft/extensibility.mdx:37-41` |
| JSONRPC-001 (D88) | M, unchanged | Citation | add `docs/protocol/v1/draft/overview.mdx:12-14` |
| SUBAGENT-007/008/009 (D44) | C `inferred:subagents`, unchanged | Primary `docs/protocol/v1/draft/subagents.mdx:285-286` (the two views are implied). The reference is `docs/rfds/subagents.mdx:483-486` (007), `:483-487` (008), `:464-473` with the MUST at `:469-470` (009), all `(Completed RFD)`. Row text says the Completed RFD is used as the reference because the adopted docs have a gap | as stated |
| SUBAGENT-002 (D45) | unchanged | Keep the replay exemption. Row text says it is a likely spec gap that may be tightened upstream, after which the exemption may be removed | `docs/protocol/v1/draft/subagents.mdx:88,92,525`; `docs/protocol/v1/draft/tool-calls.mdx:348-351,363-364` (`docs/rfds/subagents.mdx:645-648 (Completed RFD)`) |

**Files:** `src/tck/v1/conformance/{test_client_capabilities,test_extensibility,test_jsonrpc,test_subagents}.py`
(the last two are citation and docstring only), new fixtures, `tests/v1/cli/{client_capabilities,wire_format}/*`.

**Fixtures:**
- New `emits_plan_update_null_plan.py`: FAIL {CLIENTCAP-006}.
- New `emits_bad_traceparent.py`: WARN {META-002}.
- `conforming*.py` SKIP META-002.

**README:** `README.md:304-306`: add trace-context `_meta` keys.

**Verify:** `uv run pytest tests/v1/cli/client_capabilities tests/v1/cli/wire_format`, then `uv run pytest`.

### V1-g: rewind (W7)

**Decisions:**
- D47 (CLIENTCAP-010/011);
- G11 REWIND-001..004 with gate `inferred:cursorRewind`;
- the G11 CURSOR-003 rewind-only probe;
- D51 #3 and #6.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| CLIENTCAP-010 | M | No `session_rewound` unless the client advertised `session.rewind` (omitted or `null` means not advertised), live and in `session/load` replay. Vacuous PASS | `docs/protocol/v1/draft/initialization.mdx:321-328` (`#/$defs/SessionRewindCapabilities`, `#/$defs/SessionRewound`) | the CLIENTCAP-004 sweep (`clientCapabilities: {}`) plus a scan of CURSOR-001's connection |
| CLIENTCAP-011 | M | No cursor with non-null `capabilities.rewind` unless `session.rewind` is advertised; live and in replay | `docs/protocol/v1/draft/initialization.mdx:325-326`; `docs/protocol/v1/draft/prompt-turn.mdx:634` (`#/$defs/CursorCapabilities/properties/rewind`) | CURSOR-001's connection |
| REWIND-001 | C `inferred:cursorRewind` | `session/rewind` with an unissued `cursorId`, or with an announced cursor that lacks `rewind`, gets `-32602` | `docs/protocol/v1/draft/prompt-turn.mdx:634,676-680` (`#/$defs/RewindSessionRequest/properties/cursorId`) | rewind connection; SKIP unless a rewind cursor was announced |
| REWIND-002 | C `inferred:cursorRewind` | A successful rewind is preceded by `session_rewound` naming that cursor | `#/$defs/RewindSessionRequest` (`#/$defs/SessionRewound`; `docs/protocol/v1/draft/prompt-turn.mdx:634`) | 2 turns, rewind at the latest rewind cursor; an error SKIPs (`prompt-turn.mdx:688`) |
| REWIND-003 | C `inferred:cursorRewind` | Repeating a successful rewind gets `-32602` | `docs/protocol/v1/draft/prompt-turn.mdx:680` (`#/$defs/SessionRewound`) | continues REWIND-002 |
| REWIND-004 | C `inferred:cursorRewind` | After `session_rewound`, no update for a removed entity | `#/$defs/SessionRewound` | scan until a quiet period after the response |
| CURSOR-003 (extra probe) | C fork, unchanged | `session/fork` at an announced rewind-only cursor gets `-32602`. Row text gains one sentence | `docs/protocol/v1/draft/prompt-turn.mdx:680` (`docs/protocol/v1/draft/session-fork.mdx:128`) | rewind connection; judged only when such a cursor was announced |

QUOTA-002 is not created (G11).

**Ledger, row-coupled:**
- D51 #3: an unrequested rewind without the capability SHOULD NOT happen. Citation `#/$defs/SessionRewindCapabilities`;
  the reason names CLIENTCAP-010.
- D51 #6: every rewind is reported. Citation `#/$defs/SessionRewound`; the reason names REWIND-002.

**Files:** `src/tck/v1/conformance/{test_client_capabilities,test_cursors}.py`, new `test_rewind.py`, new fixtures,
`tests/v1/cli/client_capabilities/test_client_capabilities.py`, new `tests/v1/cli/session_replay/test_rewind.py`.

**Fixtures:**

| Fixture | Result |
|---|---|
| `emits_session_rewound_unadvertised.py` | FAIL {CLIENTCAP-010}, NON-CONFORMANT |
| `cursor_rewind_unadvertised.py` | FAIL {CLIENTCAP-011} |
| `rewind_accepts_unknown_cursor.py` | FAIL {REWIND-001} |
| `rewind_no_update_before_response.py` | FAIL {REWIND-002} |
| `rewind_reuses_cursor.py` | FAIL {REWIND-003} |
| `rewind_updates_removed_entity.py` | FAIL {REWIND-004} |
| `fork_accepts_rewind_only_cursor.py` | FAIL {CURSOR-003} |

Expectation sets:
- `conforming.py` SKIPs REWIND-* and PASSes CLIENTCAP-010/011 vacuously.
- `conforming_full.py` PASSes all.

**README:**
- `README.md:295-297`: `ACP-CLIENTCAP-001`..`011`, adding `session_rewound` and rewind cursors.
- A new bullet "Session rewind (unstable)" next to `:291-292`.

**Verify:** `uv run pytest tests/v1/cli/client_capabilities tests/v1/cli/session_replay`, then `uv run pytest`.

### V1-h: quota and session status (W8)

**Decisions:**
- G11 QUOTA-001/003 and STATUS-001;
- the session/status ledger narrowing.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| QUOTA-001 | C `agentCapabilities.quota` | When `quota` is advertised, `quota/status {}` is not `-32601`, and a result validates as `QuotaStatusResponse`. Other errors and `-32000` SKIP | `docs/protocol/v1/draft/initialization.mdx:369-371` (`#/$defs/QuotaStatusRequest`, `#/$defs/QuotaStatusResponse`) | one request after `initialize` |
| QUOTA-003 | A, test gated on `quota` | No `quota/status_update` equal to the last snapshot sent (`_meta` ignored) | `#/$defs/QuotaStatusUpdateNotification` | QUOTA-001's connection plus one turn plus a quiet period; SKIP when no update |
| STATUS-001 | A, test gated on `agentCapabilities.sessionCapabilities.status` (as TITLE-001) | `session/status` for an unknown session gets `-32002` with `data.sessionId` | `docs/protocol/v1/draft/error.mdx:70` (`#/$defs/SessionStatusRequest`; `docs/protocol/v1/draft/initialization.mdx:487-490`) | fabricated id; `-32000` SKIPs |

v1 ERROR-006 is unchanged (D58).

**Ledger, row-coupled:** narrow the session/status entry (`v1.toml:600`). Drop the `-32002` clause and keep "archived
= `saved`" and "MUST NOT have side effects".

**Files:** new `src/tck/v1/conformance/test_quota.py`, `test_errors.py` (STATUS-001), new fixtures, CLI tests under
`tests/v1/cli/wire_format/` and `tests/v1/cli/connection_setup/`.

**Fixtures:**
- New `quota_status_not_implemented.py`: FAIL {QUOTA-001}.
- New `quota_duplicate_snapshot.py`: WARN {QUOTA-003}.
- New `status_unknown_session_wrong_code.py`: WARN {STATUS-001}.
- `conforming.py` SKIPs all three; `conforming_full.py` PASSes them.

**README:**
- A new bullet "Quota (unstable)".
- `README.md:302-303`: the `session/status` unknown-session code.

**Verify:** `uv run pytest tests/v1/cli`, then `uv run pytest`.

---

## 5. v2 area chain (serial)

Every v2 slice owns `src/tck/v2/requirements.py`, `tests/v2/cli/_expectations.py`, `tests/v2/test_registry.py`,
and `spec-tracker/maps/v2.toml` for row-coupled items only. Its README edits stay inside `README.md:314-347`.

### V2-a: init, errors, JSON-RPC (W1)

**Decisions:**
- D1;
- D3, D57 (reversed) and the G11 ERROR-006 probes;
- D4;
- D5;
- D87.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| INIT-213 (D1, merged) | M | An `initialize` repeated after another request is rejected with `-32600`. A non-error reply and a wrong code both FAIL | `docs/protocol/v2/draft/error.mdx:66` (`docs/protocol/v2/draft/error.mdx:29`; `docs/protocol/v2/draft/initialization.mdx:139`) | fold the code assertion into the INIT-213 test (`test_initialize.py:698-725`) |
| INIT-215 | **removed** | Delete the row, its test and its marker. Drop "The exact code is `ACP-INIT-215`'s concern" from INIT-213. Do not reuse 215 in this change | — | — |
| INIT-212 (D87) | M, extended | After a successful handshake, repeat `initialize` with `protocolVersion: 0`. On `-32022`, the earlier initialization stays in effect (`_assert_initialized`, the same follow-up as the omitted-version variant). SKIP if version 0 is accepted | `docs/protocol/v2/draft/initialization.mdx:139` (`docs/protocol/v2/draft/initialization.mdx:106,133,137`) | a separate bound test function. For a non-`-32022` error see [risk 6](#open-risks) |
| JSONRPC-203 (D5) | A | A message with a `method` and `id: null` gets exactly one error, `-32600`, with `id: null`. Silence, a result or another code FAILs. Row text notes that the probe deliberately breaks the client MUST at `overview.mdx:17` | `docs/protocol/v2/draft/overview.mdx:20` (`docs/protocol/v2/draft/overview.mdx:17-19`; `docs/protocol/v2/draft/error.mdx:29`; `#/$defs/RequestId`) | raw line `{"jsonrpc":"2.0","id":null,"method":"_tck/null_id","params":{}}` via `agent.send_raw` |
| ERROR-006 (D3, D57r, G11) | M, extended | Add unadvertised probes, each expecting `-32601`: `auth/status` (`{}`), `session/set_title` (`{sessionId, title}`), `quota/status` (`{}`), `session/status` (`{sessionId}`); gates in the note below | `docs/protocol/v2/draft/error.mdx:44` (`docs/protocol/v2/draft/overview.mdx:129-135,157-163,365,367`; `docs/protocol/v2/draft/initialization.mdx:300-305,314-319,354-360,384`) | `_OTHER_GATED` (`test_errors.py:153-160`) and `_gated_params` |
| TOOLCANCEL-212 (D4) | C `inferred:toolCallCancel` | `tool_call/cancel` naming an unknown session gets `-32002` with `data.sessionId`; `-32602` FAILs | `docs/protocol/v2/draft/error.mdx:56,58` (`docs/protocol/v2/draft/error.mdx:46`; `#/$defs/CancelToolCallRequest`) | the I2a follow-up probe during the TOOLCANCEL-201 driven turn |
| TERMCANCEL-212 (D4) | C `inferred:terminalCancel` | The same for `terminal/cancel` | the same (`#/$defs/CancelTerminalRequest`) | during the TERMCANCEL-201 turn |

Gates for the new ERROR-006 probes: `capabilities.auth.status`, `capabilities.session.title`, `capabilities.quota`,
`capabilities.session.status`.

**Files:** `src/tck/v2/conformance/{test_initialize,test_jsonrpc,test_errors,test_item_controls}.py`, fixtures,
`tests/v2/cli/connection_setup/test_initialize.py`, `tests/v2/cli/wire_format/{test_jsonrpc,test_errors}.py`,
`tests/v2/cli/tool_calls/test_item_controls.py`.

**INIT-215 blast radius:** `tests/v2/cli/_expectations.py:233`, `tests/v2/test_registry.py:60,353`,
`tests/v2/cli/connection_setup/test_initialize.py:128-141`, and the docstrings of both fixtures below.

**Fixtures:**
- `late_initialize_wrong_code.py` -> FAIL exactly {INIT-213}, verdict **NON-CONFORMANT** (was conformant). Rename
  the CLI test `..._fails_init_213_only`.
- `accepts_initialize_after_request.py` stays FAIL {INIT-213}.
- New:

  | Fixture | Result |
  |---|---|
  | `version_mismatch_repeat_uninitializes.py` | FAIL {INIT-212} |
  | `null_id_request_method_not_found.py` | FAIL {JSONRPC-203}, still CONFORMANT |
  | `answers_unadvertised_auth_status.py` | FAIL {ERROR-006} |
  | `answers_unadvertised_quota_status.py` | FAIL {ERROR-006} |
  | `cancel_unknown_session_invalid_params.py` (run with `--cancel-prompt __hang__`) | FAIL {TOOLCANCEL-212, TERMCANCEL-212} |

Expectation sets:
- JSONRPC-203 goes in `_ADVISORY_IDS`.
- TOOLCANCEL-212/TERMCANCEL-212 go in `_CAPABILITY_IDS` and in a new `_UNKNOWN_SESSION_CANCEL_IDS` folded into
  `_ITEM_CANCEL_IDS` (`_expectations.py:369-381`).

**README:**
- `README.md:320-321`: the late `initialize` code is judged.
- `README.md:330`: `-32002` for an unknown session on `tool_call/cancel` and `terminal/cancel`.
- `README.md:335`: `id: null` requests are rejected with `-32600`.
- Optional, `README.md:343`: the new unadvertised methods.

**Verify:** `uv run pytest tests/v2/cli/connection_setup tests/v2/cli/wire_format tests/v2/cli/tool_calls`, then
`uv run pytest`.

### V2-b: session/new (W2)

**Decisions:**
- D7, with the "tell the user" ledger entry;
- D8;
- D9;
- D10;
- wording rows CLOSE-206 and MCP-203/204.

| Id | Tier / gate | Rule | Primary citation (secondary) |
|---|---|---|---|
| MCP-201, MCP-202 (D7) | I -> **A**; tests self-gate on `capabilities.session.mcp.stdio` / `.http` | `session/new` with a stdio server that cannot launch (201), or an unreachable http server (202), succeeds. Any `notice` is recorded, never judged | `docs/protocol/v2/draft/session-setup.mdx:778` (`docs/protocol/v2/draft/session-setup.mdx:647-662`, `#/$defs/McpServerStdio` for 201; `docs/protocol/v2/draft/session-setup.mdx:702-745`, `#/$defs/McpServerHttp` for 202) |
| SYSPROMPT-002/003 (D8) | C `capabilities.session.systemPrompt`, unchanged | Assert `-32602` on both the new and the resume probe. Drop "(`-32602` is only RECOMMENDED)" | `docs/protocol/v2/draft/session-setup.mdx:569` (002: `session-setup.mdx:562`; 003: `session-setup.mdx:565`; `docs/protocol/v2/draft/error.mdx:52`) |
| SESSION-210 (D9) | C `capabilities.session` | When the last pre-response `state_update` of a new session is non-idle, the agent sends a `state_update` after the `session/new` response. Otherwise SKIP; the row text says why | `docs/protocol/v2/draft/session-setup.mdx:105` (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1335`; `#/$defs/NewSessionResponse`) |
| MCP-205 (D10) | A; test self-gates on `mcp.stdio` | A stdio server with a relative `command` is rejected with `-32602` (one row). Row text: keyword-less, and `:778` lets a non-validating agent continue | `docs/protocol/v2/draft/session-setup.mdx:660-661` (`docs/protocol/v2/draft/session-setup.mdx:778`; `#/$defs/McpServerStdio/properties/command`) |
| CLOSE-206 | C, text only | "no notification and no agent -> client request" | `docs/protocol/v2/draft/session-setup.mdx:481` |
| MCP-203 | C, text only | "`sse`, which the spec names as undefined in this protocol version" | `docs/protocol/v2/draft/session-setup.mdx:637,645` |
| MCP-204 | A, text only | Drop the launch-error rationale, which `:778` contradicts | `docs/protocol/v2/draft/session-setup.mdx:639,778` |

**Ledger, row-coupled:** add "An agent that continues without a failed MCP server SHOULD tell the user, for example
with a notice." Citation `docs/protocol/v2/draft/session-setup.mdx:778`. Reason: not observable as a violation,
because the channel is not fixed; MCP-201 records any notice.

**Files:** `src/tck/v2/conformance/{test_session,test_session_capabilities}.py`,
`tests/v2/cli/session_lifecycle/test_session_capabilities.py` (and `test_session.py`), new fixtures.

**Fixtures:**
- **MCP-201/202 tier move:** move both from `_INFORMATIONAL_IDS` (`_expectations.py:304-305`) to `_ADVISORY_IDS`,
  and update `test_registry.py:429-430`. `conforming_full` PASSes both.
- New:

  | Fixture | Result |
  |---|---|
  | `fails_session_on_dead_mcp.py` | WARN {MCP-201, MCP-202} |
  | `system_prompt_wrong_code.py` | FAIL {SYSPROMPT-002, SYSPROMPT-003} |
  | `new_session_running_no_update_after.py` | FAIL {SESSION-210}; check whether it also trips SESSION-207 |
  | `new_session_running_then_update.py` | PASS {SESSION-210} (positive control) |
  | `accepts_relative_mcp_command.py` | WARN {MCP-205} |

- Re-check the FAIL sets of the existing `system_prompt_*` fixtures.
- Conforming fixtures SKIP SESSION-210: add it to `_CONFORMING_EXPECTED_SKIPS` and the related sets.

**README:**
- `README.md:322`: a dead MCP server does not fail `session/new`; a relative stdio `command` is rejected; a non-idle
  new session reports its state after the response.
- `README.md:345-346`: remove "whether stdio/http MCP servers are accepted".

**Verify:** `uv run pytest tests/v2/cli/session_lifecycle`, then `uv run pytest`.

### V2-c: resume replay (W3)

**Decisions:** D6, D83 (RESUME-002/218/222/223), and the CURSOR-001 wording.

| Id | Tier / gate | Rule | Primary citation (secondary) |
|---|---|---|---|
| RESUME-220 (D6) | C `capabilities.session`, unchanged | Judge all seven kinds, including `session_info_update`, `usage_update`, `config_option_update` and `available_commands_update` (`_STATE_SYNC_KINDS`), before `replay_complete`, after a quiet period. Text notes the tension between the `:235` SHOULD NOT and the `:383` MUST | `docs/protocol/v2/draft/session-setup.mdx:383` (`docs/protocol/v2/draft/session-setup.mdx:232-238,343-345,385`) |
| RESUME-002 (D83) | C | Also probe `replayFrom: null` (sent as `JSON_NULL`) | `docs/protocol/v2/draft/session-setup.mdx:181-182` |
| RESUME-218 (D83) | C | On an empty replay (resuming an unprompted session), after a quiet drain, any `session/update` before `replay_complete` FAILs. "empty history" -> "empty replay" | `docs/protocol/v2/draft/session-setup.mdx:379` (`docs/protocol/v2/draft/session-setup.mdx:216,343-345,378`; `#/$defs/ReplayComplete`) |
| RESUME-222 (D83) | A | Also judge agent requests that name an announced child and arrive before that child's `replay_complete` | `docs/protocol/v2/draft/session-setup.mdx:389` (`docs/protocol/v2/draft/subagents.mdx:492`; `docs/protocol/v2/draft/session-setup.mdx:416`) |
| RESUME-223 (D83) | C | Also judge other live child updates before the child's marker: `notice`, `prompt_suggestions_update` and the current-state kinds | `docs/protocol/v2/draft/session-setup.mdx:413,416` (`docs/protocol/v2/draft/subagents.mdx:468`) |
| CURSOR-001 | C, text only | "the client discards its cursors and rebuilds them from the replayed `cursor_update`s" | `docs/protocol/v2/draft/session-setup.mdx:338,340,378` |

**Files:** `src/tck/v2/conformance/test_session_capabilities.py` (`:211`, `:763`, `:866`, `:952`, `:997`),
`test_cursors.py` (docstring), new fixtures, `tests/v2/cli/session_replay/*`.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `resume_commands_before_replay_complete.py` | FAIL {RESUME-220} |
| `resume_null_replay_from_replays.py` (no `replay_complete`) | FAIL {RESUME-002} |
| `empty_replay_update_before_marker.py` | FAIL {RESUME-218} |
| `child_request_before_child_marker.py` | WARN {RESUME-222} |
| `child_notice_before_child_marker.py` | FAIL {RESUME-223} |

**Re-check** `resume_snapshot_before_replay_complete.py`, `resume_notice_before_replay_complete.py`,
`resume_replays_state_updates.py` and `replays_suggestions.py`: they may gain RESUME-218 or RESUME-220.

**README:** none. `README.md:336` already says "replay ordering and `replay_complete`".

**Verify:** `uv run pytest tests/v2/cli/session_replay`, then `uv run pytest`.

### V2-d: cancel and state (W4)

**Decisions:**
- D11, with its ledger entry;
- D12, designed per Q4;
- D13;
- D14;
- D72;
- the CANCEL-001, CANCEL-002 and INFO-CANCEL-201 text.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| CANCEL-216 (D12) | C `capabilities.session` | A `session/prompt` B written right after `session/cancel` is neither cancelled by it nor rejected because a cancel is in progress. B gets a success with `messageId`, possibly held until after the cancelled idle; never `-32800` or another error | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1471,1487` (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1451`; `docs/rfds/v2/prompt.mdx:375 (Preview RFD)`) | I2a driver: cancel and B back to back. SKIP when the cancel did not land. Record a property when the cancelled idle arrived before B was sent (the in-progress half was then not exercised) |
| CANCEL-215 (D11) | C `capabilities.session` | After a landed cancel followed at once by B, B's turn does not end before a `cancelled` idle came first | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1487,1451`; `docs/protocol/v2/draft/cancellation.mdx:53-55` (`docs/protocol/v2/draft/schema.mdx:674-678`) | **a separate test** from CANCEL-216, in the same scenario. Does not judge messages between B's insertion and the cancelled idle |
| STATE-211 (D72) | A | An idle `state_update` with `stopReason: "error"` carries a non-null `error` | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1249,1270-1276` (`#/$defs/ErrorStopReason/properties/error`) | passive; SKIP when no error idle is seen |
| STATE-208 (D13) | C, kept | Reworded rationale: at `idle` no foreground work waits on an item, so a dropped item is finished work and needs its final status first | `docs/protocol/v2/draft/prompt-lifecycle.mdx:217,220,222,230` (`docs/rfds/v2/background-work.mdx:194 (Preview RFD)`) | text only |
| STATE-210 (D14) | A, unchanged | Drop the "visible housekeeping tool call ... fails" caveat; change the message at `test_background.py:298` | `docs/protocol/v2/draft/prompt-lifecycle.mdx:166,198,200,219,222` | message only |
| CANCEL-001 | unchanged | Optional wording: "sends the pending updates for that work, then ..." | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1375,1485,1489,1496`; `docs/protocol/v2/draft/cancellation.mdx:53-56` | — |
| CANCEL-002 | unchanged | Re-cite, since the base `:1478` was deleted | add `docs/protocol/v2/draft/cancellation.mdx:53-55`, `docs/protocol/v2/draft/prompt-lifecycle.mdx:1485` | — |
| INFO-CANCEL-201 | unchanged | "(no completion update is required)" -> "(no additional idle update is required)" | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1455,1489`; `docs/protocol/v2/draft/cancellation.mdx:55-56` | — |

**Ledger, row-coupled:** add "The cancelled idle comes before new foreground work in the session, including
agent-initiated work."
- Citation: `docs/protocol/v2/draft/prompt-lifecycle.mdx:221,1487`; `docs/protocol/v2/draft/cancellation.mdx:54`.
- Reason: partly unobservable. Whether B's work starts between `session/cancel` and the idle cannot be told: a
  repeated snapshot looks like new work, and `session/cancel` is a notification. Agent-initiated work has no client
  trigger. The observable part is ACP-CANCEL-215.

**Files:** `src/tck/v2/conformance/{test_cancel,test_background,test_prompt}.py`, new fixtures,
`tests/v2/cli/prompt_turn/{test_cancel,test_prompt,test_background}.py`.

Test names for CANCEL-215/216 must contain "cancel", because the CLI selects them with `-k cancel`.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `cancel_rejects_next_prompt.py` | FAIL {CANCEL-216}, NON-CONFORMANT |
| `cancel_idle_after_next_turn.py` | FAIL {CANCEL-215} |
| `error_idle_without_error.py` | WARN {STATE-211} |

Expectation sets:
- CANCEL-215/216 go in `_CAPABILITY_IDS` and `_CANCEL_RACE_SKIP_IDS`.
- STATE-211 goes in `_ADVISORY_IDS` and `_CONFORMING_EXPECTED_SKIPS`.
- `conforming_full` with `__hang__` PASSes CANCEL-215/216.

**README:**
- `README.md:325-326`: a prompt sent right after `session/cancel` is accepted, never rejected or cancelled by it, and
  its turn does not end before the cancelled idle.
- Optional, `README.md:323-324`: an `error` idle carries its `error`.

**Verify:** `uv run pytest tests/v2/cli/prompt_turn`, then `uv run pytest`.

### V2-e: permissions (W5)

**Decisions:**
- D15;
- D16;
- D73 (moved here from plan-draft V2-c, so that `test_permission.py` has one owner);
- D85;
- Q11;
- the security and tool-calls ledger items.

Rows:

**PERM-001 (D15), new in v2, shared id**
- Tier: C, gated on `capabilities.session`.
- Rule: after the client selects an offered `reject_once` for a `tool_call` subject X, X is never reported
  `completed`. Add the Q11 sentence.
- Citation: `docs/protocol/v2/draft/tool-calls.mdx:349-352,381,391,429`; `docs/protocol/v2/draft/security.mdx:12`
  (`#/$defs/PermissionOptionKind`; `docs/rfds/v2/permission-requests.mdx:82 (Preview RFD)`).
- Test: `_assert_denied_tool_call_not_completed(..., "reject_once")`. SKIP with no `tool_call` subject, with no
  `reject_once` offered, or with `permission_cancels`.

**PERM-205 (D16), new**
- Tier: C, gated on `capabilities.session`.
- Rule: after the client answers with a JSON-RPC error, X is never reported `completed`. Add the Q11 sentence.
- Citation: `docs/protocol/v2/draft/tool-calls.mdx:346,429`.
- Test: the I2a `"error"` policy.

**PERM-206 (D73), new**
- Tier: A.
- Rule: after a grant, X is reported `in_progress` before any final status.
- Citation: `docs/protocol/v2/draft/prompt-lifecycle.mdx:1128`.
- Test: default `allow` policy. SKIP when nothing was granted.

**PERM-002 (D85), unchanged tier, new probe**
- Second probe: an `optionId` offered only on an earlier request is not approval.
- Citation: `docs/protocol/v2/draft/tool-calls.mdx:350,352-354` (`docs/rfds/v2/permission-requests.mdx:104 (Preview RFD)`).
- Test: the I2a `"stale_option"` policy. SKIP when there is no such id.

**PERM-002/203/204 (Q11), text only**
- Add: these pass trivially for an agent that never completes a permission-gated tool call. No rule requires an
  allowed operation to run (`tool-calls.mdx:310` "authorizes"), so no positive control can FAIL.

**Ledger, row-coupled:**
- Add: a connection that ends before the answer is not approval (MUST NOT). Citation
  `docs/protocol/v2/draft/tool-calls.mdx:346`. Reason: after close the client sees nothing; the error half is
  ACP-PERM-205.
- Add the `reject_always` half: when a `reject_always` option is selected, the agent MUST NOT perform the operation.
  Citation `docs/protocol/v2/draft/security.mdx:12`; `docs/protocol/v2/draft/tool-calls.mdx:351-352,381`. Reason:
  unsafe, because it persists a standing deny in the operator's agent; ACP-PERM-001 covers `reject_once`.
- Rewrite the reason of the "name contradicts kind" entry (`docs/protocol/v2/draft/tool-calls.mdx:391`): it needs
  natural-language judgement; the rejection half is ACP-PERM-001.

**Files:** `src/tck/v2/conformance/test_permission.py`, new `perm_*` fixtures,
`tests/v2/cli/tool_calls/test_permission.py`.

Test names must not contain "cancel".

**Fixtures:**
- New:

  | Fixture | Result |
  |---|---|
  | `perm_reject_is_approval.py` | FAIL {PERM-001} |
  | `perm_error_is_approval.py` | FAIL {PERM-205} |
  | `perm_stale_option_is_approval.py` (per-request ids) | FAIL {PERM-002} |
  | `perm_no_in_progress.py` | WARN {PERM-206} |

- **`perm_only_reject_always.py`:** PERM-001 SKIPs (fallback), PERM-205 PASSes, PERM-206 SKIPs, and it still FAILs
  nothing (`test_permission.py:107-125`).
- **`asks_permission.py` and `conforming_full.py`:** PASS PERM-001/205/206 (`test_permission.py:21-34,70-95`).
- **`conforming.py`:** SKIPs all three.

**README:** `README.md:330`: "`session/request_permission` flow (a selected `reject_once`, an unoffered or stale
`optionId`, an unknown outcome or an error answer is never approval; `in_progress` after a grant)".

**Verify:** `uv run pytest tests/v2/cli/tool_calls`, then `uv run pytest`.

### V2-f: auth shape and citations (W6)

**Decisions:** D19, Q1 (v2), the AUTH-005 parenthetical, D60, and verification of D20/D21 (done in R2).

| Id | Tier / gate | Rule | Primary citation | Test |
|---|---|---|---|---|
| AUTH-006 (D19, Q1) | M, unchanged | Shape only: terminal `args` is an array of strings and `env` an array of well-formed `EnvVariable`. Drop the uniqueness clause and both "`null` counts as omitted" clauses | `#/$defs/AuthMethodTerminal`, `#/$defs/EnvVariable`; `docs/protocol/v2/draft/authentication.mdx:104-120,207-209` | move uniqueness out of `test_terminal_auth_method_descriptor_shape` (`test_authentication.py:127-159`) |
| AUTH-213 (D19) | A | Each terminal entry's `env` names are unique (SHOULD; otherwise the last one wins). SKIP with fewer than 2 entries | `docs/protocol/v2/draft/authentication.mdx:208-209` (`#/$defs/AuthMethodTerminal/properties/env`) | `capabilities.auth.terminal` connection |
| AUTH-005 | A, text only | "(-32000 is a MAY, not a MUST)" -> "(no RFC keyword)"; also the docstring at `test_authentication.py:10` | `docs/protocol/v2/draft/schema.mdx:1074`; `docs/protocol/v2/draft/authentication.mdx:55,197` | — |
| AUTH-007 (D60) | C `capabilities.auth.status` | Widened: `auth/status` is accepted at any time after `initialize`. A second test probes after `auth/login` (with `--auth-method`) and after `session/new`; expects a schema-valid result that is not `-32000` | `docs/protocol/v2/draft/authentication.mdx:344,389,391` (`#/$defs/AuthStatusRequest`) | new bound test |

**Q1 (v2):**
- Delete carve-out 5 in `src/tck/v2/validation.py:32-37`, together with `_DEFAULT_ON_NULL_HINT`, `_type_keyword`
  and `extend`.
- Flip `tests/v2/test_validation.py:372-391`.
- No v2 fixture sends `null` at those nodes.

**Files:** `src/tck/v2/conformance/test_authentication.py`, `src/tck/v2/validation.py`,
`tests/v2/test_validation.py`, `tests/fixtures/agents/v2/terminal_env_duplicate_names.py`,
`tests/v2/cli/connection_setup/test_authentication.py`, new fixtures.

**Fixtures:**
- **`terminal_env_duplicate_names.py`:** -> WARN `{AUTH-213}`, verdict **CONFORMANT** (was NON-CONFORMANT). Rename
  `test_terminal_env_duplicate_names_fails_auth_006_only` (`tests/v2/cli/connection_setup/test_authentication.py:201-214`)
  and fix its docstring.
- AUTH-213 goes in the ADVISORY set and next to AUTH-006 at `_expectations.py:499,610`.
- New `auth_status_errors_after_login.py`: FAIL {AUTH-007}.

**README:** none.

**Verify:** `uv run pytest tests/v2/cli/connection_setup tests/v2/test_validation.py`, then `uv run pytest`.

### V2-g: auth status rows (W7)

**Decisions:** D23, D24, D59, D25.

All rows are A with `capability=None`. Tests use `@pytest.mark.capability("capabilities.auth.status")` or self-skip.
The shared ids copy the V1-b text.

| Id | Rule | Primary citation | Test |
|---|---|---|---|
| AUTH-009 | After a successful `auth/login` that changes the snapshot, the agent sends `auth/status_update` with the new snapshot | `docs/protocol/v2/draft/authentication.mdx:307-311,494` (`#/$defs/AuthStatusUpdateNotification`) | fresh connection: status (SKIP unless `unauthenticated`), login (SKIP without `--auth-method`), status (SKIP if unchanged), then wait a quiet period; either order relative to the login response |
| AUTH-010 | No two consecutive updates carry equal snapshots | `docs/protocol/v2/draft/authentication.mdx:386,492,494` | passive; SKIP with fewer than 2 |
| AUTH-011 | `not_required` -> `session/new` is not `-32000` | `docs/protocol/v2/draft/authentication.mdx:403,406` | fresh connection; FAIL only on `-32000` |
| AUTH-012 | `authenticated` -> at least one `accounts` entry with `active: true` | `docs/protocol/v2/draft/authentication.mdx:401,408,471` | `_fresh_auth_status` |
| AUTH-212 (D25, v2-only) | Under `--auth-method`, a second `auth/login` with the same `methodId` right after a successful one succeeds, and `auth/status` (if advertised) is unchanged. A timeout SKIPs as today | `docs/protocol/v2/draft/overview.mdx:273,283` | separate connection. See [risk 4](#open-risks) for the `AUTH-GATED:` effect |

**Ledger, row-coupled:**
- delete S3 (around `v2.toml:410`), replaced by AUTH-012;
- delete S7 (around `:430`), replaced by AUTH-009/010;
- block B: auth N1 (state and accounts semantics), whose reason names AUTH-011/012
  (`docs/protocol/v2/draft/authentication.mdx:397-404,408,414,472`).

**Files:** `src/tck/v2/conformance/test_authentication.py`, new fixtures,
`tests/v2/cli/connection_setup/test_authentication.py`.

**Fixtures:**
- New:

  | Fixture | Result |
  |---|---|
  | `auth_status_no_update_after_login.py` (`auth_method="tck"`) | WARN {AUTH-009} |
  | `auth_status_duplicate_updates.py` | WARN {AUTH-010} |
  | `auth_status_not_required_but_gated.py` | WARN {AUTH-011}; assert within `-k authentication` |
  | `auth_status_authenticated_no_accounts.py` | WARN {AUTH-012} |
  | `auth_login_repeat_fails.py` | WARN {AUTH-212} |

- **`gated_by_auth_with_status.py`** (`test_authentication.py:289-300`): AUTH-009 PASSes with `auth_method="tck"` and
  SKIPs without it.

**README:** `README.md:339`: add `auth/status_update` and the repeated `auth/login`.

**Verify:** `uv run pytest tests/v2/cli/connection_setup`, then `uv run pytest`.

### V2-h: session titles (W8)

**Decisions:**
- G6, with D28 (TITLE-006 and the ledger deletion);
- D67.

Every test carries `@pytest.mark.capability("capabilities.session.title")`. Shared ids copy the V1-a text; only the
tier and gate differ.

| Id | Tier | Rule | Primary citation (secondary) |
|---|---|---|---|
| TITLE-001 | **C** `capabilities.session.title` | Unknown session -> `-32002` with `data.sessionId` (reuse `assert_unknown_session_error`) | `docs/protocol/v2/draft/session-titles.mdx:109`; `docs/protocol/v2/draft/error.mdx:56,60` (`#/$defs/SetSessionTitleRequest`) |
| TITLE-002 | A (one row; no TITLE-202) | After a successful rename, `""` is rejected with `-32602` | `docs/protocol/v2/draft/session-titles.mdx:110` (`docs/protocol/v2/draft/error.mdx:50`) |
| TITLE-003 | C | An existing inactive session (closed, still listed) is not `-32002` | `docs/protocol/v2/draft/session-titles.mdx:75-77,111` (`docs/protocol/v2/draft/error.mdx:60`) |
| TITLE-004 | C | A success result is a `SetSessionTitleResponse` with a non-empty string `title` | `docs/protocol/v2/draft/session-titles.mdx:6,85,97-99,105,110` (`#/$defs/SetSessionTitleResponse`) |
| TITLE-005 | C | After renames T1 and T2, `session/list` shows the last response's title | `docs/protocol/v2/draft/session-titles.mdx:85,117,123` (`docs/protocol/v2/draft/session-list.mdx:10`) |
| TITLE-201 (v2-only) | A | `set_title` repeated with the same title succeeds with an equal `title` | `docs/protocol/v2/draft/overview.mdx:273,293` |
| TITLE-006 | A | FAIL-only: a generated title does not replace the set title | `docs/protocol/v2/draft/session-titles.mdx:8,115-118` |
| TITLE-007 | A | A `set_title` while running does not end the work with `cancelled`; SKIP if idle came first | `docs/protocol/v2/draft/session-titles.mdx:118` |

**Ledger, row-coupled:** delete the set_title entry (`v2.toml:944-947`).

**Files:**
- new `src/tck/v2/conformance/test_session_titles.py`;
- new `tests/v2/cli/session_lifecycle/test_session_titles.py`;
- `tests/v2/cli/session_lifecycle/test_session_capabilities.py` (the set_title cases; check the `-k` selection);
- new fixtures.

**Fixtures:**
- New:

  | Fixture | Result |
  |---|---|
  | `set_title_unknown_no_data.py` | FAIL {TITLE-001}, NON-CONFORMANT |
  | `set_title_accepts_empty.py` | WARN {TITLE-002} |
  | `set_title_closed_session_unknown.py` | FAIL {TITLE-003} |
  | `set_title_returns_empty.py` | FAIL {TITLE-004} |
  | `set_title_not_listed.py` | FAIL {TITLE-005} |
  | `set_title_retry_differs.py` | WARN {TITLE-201} |
  | `set_title_replaced_by_generated.py` | WARN {TITLE-006} |
  | `set_title_cancels_work.py` | WARN {TITLE-007} |

- **Existing set_title fixtures:** `set_title_no_info_update.py` stays exactly {LIST-208} and
  `set_title_info_update_after_response.py` stays exactly {LIST-209}.
- **`conforming_full`:** PASSes TITLE-001..005 and 201. TITLE-006 and 007 PASS or SKIP; record which.
- **`conforming.py`:** SKIPs all TITLE ids.

**README:** `README.md:337`: `session/set_title` (unknown-session and empty-title errors, stored and listed titles).

**Verify:** `uv run pytest tests/v2/cli/session_lifecycle`, then `uv run pytest`.

### V2-i: session list

**Decisions:** D29, D30.

**LIST-210 (D29)**
- Tier: A.
- Rule: across `params: {}` pages, no entry with `updatedAt` is preceded by one with a strictly older `updatedAt`.
  Ties pass, and entries without the field are not judged. SKIP with fewer than 2 entries.
- Citation: `docs/protocol/v2/draft/session-list.mdx:114,134-136` (`#/$defs/ListSessionsResponse/properties/sessions`).

**LIST-005 (D30), shared id**
- Tier: C, gated on `capabilities.session`.
- Rule: every `SessionInfo.additionalDirectories` entry is absolute. SKIP when none is reported.
- Citation: `docs/protocol/v2/draft/session-list.mdx:123-129`; `docs/protocol/v2/draft/overview.mdx:324`
  (`#/$defs/SessionInfo/properties/additionalDirectories`).

**Files:** `src/tck/v2/conformance/test_session_capabilities.py` (list block, around `:1154-1303`), new fixtures,
`tests/v2/cli/session_lifecycle/test_session_capabilities.py`.

**Fixtures:**
- New `list_oldest_first.py`: WARN {LIST-210}.
- New `list_relative_additional_directory.py`: FAIL {LIST-005}, NON-CONFORMANT.
- Conforming fixtures PASS LIST-210 (I2b orders `updatedAt`) and SKIP LIST-005.

**README:** `README.md:337`: `session/list` (most recent first).

**Verify:** `uv run pytest tests/v2/cli/session_lifecycle`, then `uv run pytest`.

### V2-j: config shape

**Decisions:** D31, D68, D69, and the CONFIG-002 text.

| Id | Tier / gate | Rule | Primary citation |
|---|---|---|---|
| CONFIG-214 (D31) | C `inferred:configOptions` | `configId` is unique within `configOptions`; `groupId` is unique within a grouped select. Carriers are CONFIG-210's only | `docs/protocol/v2/draft/session-config-options.mdx:96-97,155,553` |
| CONFIG-215 (D68) | C `inferred:configOptions` | Each option `type` is `select`, `boolean` or `_`-prefixed. Row text carries the CANCEL-207 caveat | `docs/protocol/v2/draft/session-config-options.mdx:244` (`#/$defs/SessionConfigOption`) |
| CONFIG-208 (D69) | C, unchanged | New probe on a boolean option, `{"type":"boolean","value":"true"}` -> `-32602`. Text adds "a `value` that does not match its own `type`" | `docs/protocol/v2/draft/session-config-options.mdx:250,290`; `docs/protocol/v2/draft/error.mdx:50` |
| CONFIG-002 | text only | "...for a session the Client created or resumed" | `docs/protocol/v2/draft/session-config-options.mdx:250,252,254` |

**Files:** `src/tck/v2/conformance/test_session_config.py`, new fixtures,
`tests/v2/cli/session_config/test_session_config.py`.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `config_duplicate_config_id.py` | FAIL {CONFIG-214} |
| `config_duplicate_group_id.py` | FAIL {CONFIG-214} |
| `config_custom_type_unprefixed.py` | FAIL {CONFIG-215}; check that ENUM-201 does not also trip |
| `config_set_string_boolean_accepted.py` | FAIL {CONFIG-208} |

**README:** `README.md:338`: `configOptions` (unique ids, `_`-prefixed custom types).

**Verify:** `uv run pytest tests/v2/cli/session_config`, then `uv run pytest`.

### V2-k: config behaviour and options

**Decisions:**
- D32;
- D70;
- D33;
- D34 (moved here from plan-draft V2-a, so that `test_session_options.py` has one owner);
- D37 (a).

| Id | Tier / gate | Rule | Primary citation (secondary) |
|---|---|---|---|
| CONFIG-213 (D32) | A | A `set_config_option` repeated with the same params succeeds, with the same `(configId, currentValue)` pairs. Wait a quiet period; SKIP only on a differing update | `docs/protocol/v2/draft/overview.mdx:273,289` |
| CONFIG-216 (D70, v2-only) | C `inferred:configOptions` | A real `set_config_option` change sent while a turn is in flight succeeds; FAIL only on an error. Record whether the turn was still active. Row text notes the missing keyword | `docs/protocol/v2/draft/session-config-options.mdx:248,250,254` |
| OPTIONS-012 (D33), shared id | C `capabilities.session.options` | `session/options` for an existing inactive session (closed, listed) succeeds and validates | `docs/protocol/v2/draft/error.mdx:72` (`docs/protocol/v2/draft/session-config-options.mdx:518`) |
| OPTIONS-003 (D34) | C, unchanged | Assert `data.sessionId`. Drop the discrepancy note and "recorded, not asserted" | `docs/protocol/v2/draft/session-config-options.mdx:518`; `docs/protocol/v2/draft/error.mdx:56,72` |
| OPTIONS-201 (D37a) | I, unchanged | Add the secondary `docs/rfds/session-options.mdx:159,238 (Preview RFD)`. Note the docs conflict between `session-config-options.mdx:585` and `:587` | as stated |

**Files:** `src/tck/v2/conformance/{test_session_config,test_session_options}.py` (`test_session_options.py:120-189`),
new fixtures, `tests/v2/cli/session_config/{test_session_config,test_session_options}.py`.

**Fixtures:**
- New:

  | Fixture | Result |
  |---|---|
  | `config_set_retry_differs.py` | WARN {CONFIG-213} |
  | `config_set_rejected_during_turn.py` | FAIL {CONFIG-216} |
  | `options_closed_session_unknown.py` | FAIL {OPTIONS-012} |
  | `options_unknown_session_no_data.py` | FAIL {OPTIONS-003} |

- Conforming fixtures already PASS OPTIONS-012: `_session_known` includes closed sessions.

**README:** `README.md:338`: `set_config_option` (retries, changes during a turn); `session/options` for an inactive
session.

**Verify:** `uv run pytest tests/v2/cli/session_config`, then `uv run pytest`.

### V2-l: fork probes and end cursor

**Decisions:**
- D38;
- D41;
- D65;
- the FORK-202/203/204 re-cites;
- D84 O2 (moved from the idempotency area: it needs fork fixtures).

| Id | Tier / gate | Rule | Primary citation (secondary) |
|---|---|---|---|
| CURSOR-003 (D38) | C fork, unchanged | "(a whole-session fork)" -> "(a fork at a position the agent chooses)" | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1021,1023`; `docs/protocol/v2/draft/session-fork.mdx:119,129,135` (`#/$defs/ForkSessionRequest/properties/cursorId`) |
| FORK-201 (D65) | C `capabilities.session.fork` | Adds a second probe with `"cursorId": null`; any error FAILs | `docs/protocol/v2/draft/session-fork.mdx:41,63,87-97,115,129`; `docs/protocol/v2/draft/initialization.mdx:370-374`; `docs/protocol/v2/draft/session-setup.mdx:50` |
| FORK-202 | C, re-cite | Text: the draft docs state it without an RFC keyword. Drop `docs/rfds/session-fork.mdx:67 (Draft RFD)` | `docs/protocol/v2/draft/session-fork.mdx:103`; `docs/protocol/v2/draft/session-setup.mdx:50`; `docs/protocol/v2/draft/error.mdx:56` |
| FORK-203 / FORK-204 | C, re-cite | Citations move to the new page; docstrings at `test_session_capabilities.py:2549,2561` | 203: `docs/protocol/v2/draft/session-fork.mdx:134`, `docs/protocol/v2/draft/error.mdx:56,70`. 204: `docs/protocol/v2/draft/session-fork.mdx:134`, `docs/protocol/v2/draft/error.mdx:70`, `docs/protocol/v2/draft/session-setup.mdx:54` |
| FORK-005 (D41), shared id | A; test marker `capabilities.session.fork` | Each end of foreground work (before the idle `state_update`) and each full replay end announces a `capabilities.fork` cursor anchored `after` the last entity | `docs/protocol/v2/draft/session-fork.mdx:122` (`docs/protocol/v2/draft/prompt-lifecycle.mdx:985-987,1001-1004`) |
| PROMPT-217 (D84 O2) | the row keeps `capabilities.session`; the second test has marker `capabilities.session.fork` | The same key and prompt in a fork made from the source is a new submission | `docs/protocol/v2/draft/prompt-lifecycle.mdx:480` (`#/$defs/IdempotencyKey`) |

**Files:** `src/tck/v2/conformance/{test_session_capabilities,test_cursors,test_idempotency}.py`, fixtures,
`tests/v2/cli/session_replay/test_cursors.py`, `tests/v2/cli/session_lifecycle/test_session_capabilities.py`,
`tests/v2/cli/prompt_turn/test_idempotency.py`.

**Fixtures:**
- New `fork_rejects_null_cursor.py`: FAIL {FORK-201}.
- New `end_cursor_after_idle.py`: WARN {FORK-005}, CONFORMANT.
- New `key_scoped_across_fork.py`: FAIL {PROMPT-217}.
- **`fork_ignores_cursor_id.py`:** reword the docstring; it still FAILs only {CURSOR-003}.
- **`forks_without_cursors.py`:** now WARNs FORK-005. Change its docstring, which calls it "Conforming fixture", and
  its expected sets. `test_cursor_defect_fixtures_fail_only_their_own_row` (`-k test_cursors`) must allow the WARN.
- **`conforming_full`:** PASSes FORK-005.
- **`conforming.py`:** SKIPs FORK-005 (`_SESSION_MGMT_EXTRAS_SKIP_IDS`, `_expectations.py:438`).

**README:**
- `README.md:336-337`: fork with or without a cursor (including `null`), end-of-work fork cursor.
- `README.md:328-329`: an idempotency key is scoped to its session, including a fork.

**Verify:** `uv run pytest tests/v2/cli/session_replay tests/v2/cli/prompt_turn/test_idempotency.py`, then
`uv run pytest`.

### V2-m: fork history

**Decisions:**
- G9 FORK-006/007;
- narrowing the fork-at-issued-cursor ledger entry.

Both rows are keyword-less and implemented on the user's instruction.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test and SKIPs |
|---|---|---|---|---|
| FORK-006, shared id | C `capabilities.session.fork` | The source does not change: the TCK prompt text sent to the fork never appears in a later full replay of the source | `docs/protocol/v2/draft/session-fork.mdx:6,107` (`docs/protocol/v2/draft/session-setup.mdx:146,214`) | S does one turn. Fork S to F, prompt F with a unique text B, wait for F's idle. `session/resume` S with `replayFrom: {type: "start"}`. B anywhere in S's replay FAILs. SKIP if F's prompt was not accepted or reached no idle, or if S's resume errored. Positive control: SKIP if S's replay lacks S's own prompt |
| FORK-007, shared id | C `capabilities.session.fork` | A fork at the first turn's end cursor replays the first prompt and not the second | `docs/protocol/v2/draft/session-fork.mdx:119,125` (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1023`) | Turn 1 (text A) and capture the end cursor C1. Turn 2 (text B). Fork at C1, then resume the fork from the start. B present FAILs. A absent SKIPs ([risk 5](#open-risks)). SKIP without a fork cursor after turn 1, or when the fork or the resume errors |

**Ledger, row-coupled:** the fork-at-issued-cursor entry (`v2.toml:242-244`).
- Narrow its reason. The observable half (nothing after the cursor) is ACP-FORK-007. Whether everything before the
  cursor is kept is not observable, because a replay may omit messages
  (`docs/protocol/v2/draft/session-setup.mdx:240-243`).
- Re-cite it to `docs/protocol/v2/draft/session-fork.mdx:119,125`.
- If the programmer finds FORK-007 covers the whole statement, delete the entry instead and say so.

**Files:** `src/tck/v2/conformance/test_session_capabilities.py` (fork section), new fixtures,
`tests/v2/cli/session_lifecycle/test_session_capabilities.py` or `tests/v2/cli/session_replay/*`.

**Fixtures:**
- New `fork_mutates_source.py`: FAIL {FORK-006}.
- New `fork_point_moves.py`: FAIL {FORK-007}.
- `conforming_full` PASSes both; `conforming.py` SKIPs both.

**README:** `README.md:336-337`: fork source unchanged, fork point fixed.

**Verify:** the narrowed CLI dirs, then `uv run pytest`.

### V2-n: subagents

**Decisions:** D43, D44, D66, the SUBAGENT-001/204 text, Q12. D82 means no change to SUBAGENT-002.

| Id | Tier / gate | Change | Citation |
|---|---|---|---|
| SUBAGENT-202 (D43) | C `inferred:subagentCancel` (or the registry's current gate; unchanged) | Each cascaded foreground descendant reaches idle with `stopReason: "cancelled"`; omitted or `null` FAILs. Keep the race window and the `unknown` skip. Replace "whether other descendants keep running is the Agent's choice" with the target text | `docs/protocol/v2/draft/subagents.mdx:404,409,411`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1243,1375,1485` (`docs/rfds/subagents.mdx:1116-1132,1505-1517 (Completed RFD)`) |
| SUBAGENT-007/008/009 (D44) | C `inferred:subagents`, kept | Primary `docs/protocol/v2/draft/subagents.mdx:266-267` (two views). Exception `docs/rfds/subagents.mdx:470,483-486 (Completed RFD)`. Row text says the Completed RFD is the reference because the adopted docs have a gap | as stated |
| SUBAGENT-001 | text | Add the `mcp/message` bullet | `docs/protocol/v2/draft/subagents.mdx:68,70-79,202` |
| SUBAGENT-204 | text | "as a Client must" -> "as a Client may (never required to answer early)"; drop the docs-vs-RFD remark. Also the comment at `_child_cancel.py:42-43` and the docstrings at `test_subagent_controls.py:176-184` | `docs/protocol/v2/draft/subagents.mdx:404,421,423,425` |
| SUBAGENT-203 (Q12) | text | Drop "Elicitations ... the TCK advertises no elicitation capability" (`requirements.py:835-836`) | — |
| SUBAGENT-018 (D66) | A | When `capabilities.session.fork` is advertised, also probe `session/fork` of an announced child, expecting `-32602` | `docs/protocol/v2/draft/error.mdx:62`; `docs/protocol/v2/draft/session-fork.mdx:137`; `docs/protocol/v2/draft/session-setup.mdx:498` |

**Files:** `src/tck/v2/conformance/{_child_cancel,test_subagent_controls,test_subagents}.py`, new fixtures,
`tests/v2/cli/subagents/{test_subagent_controls,test_subagents}.py`.

**Fixtures:**
- New `cascaded_child_ends_end_turn.py`: FAIL {SUBAGENT-202}.
- New `child_fork_accepted.py`: WARN {SUBAGENT-018}.
- `cancellable_subagent.py` stays green.

**README:** `README.md:331-333`: cascaded children confirm with a `cancelled` idle; a child `session/fork` is
rejected.

**Verify:** `uv run pytest tests/v2/cli/subagents`, then `uv run pytest`.

### V2-o: rewind

**Decisions:**
- D47;
- G11 REWIND-001..004 with gate `inferred:cursorRewind`;
- the G11 CURSOR-003 rewind-only probe;
- D51 #3 and #6.

| Id | Tier / gate | Rule | Primary citation (secondary) | Test |
|---|---|---|---|---|
| CLIENTCAP-010 | **C** `capabilities.session` | No `session_rewound` unless the client advertised `session.rewind` (omitted, `null` or `session: {}` does not advertise it) | `docs/protocol/v2/draft/initialization.mdx:272-277`; `docs/protocol/v2/draft/overview.mdx:363` (`#/$defs/SessionRewindCapabilities`, `#/$defs/SessionRewound`) | CLIENTCAP-008's three connections plus a scan of CURSOR-001's connection; vacuous PASS |
| CLIENTCAP-011 | C `capabilities.session` | No cursor with non-null `capabilities.rewind` unless advertised; live and in replay | `docs/protocol/v2/draft/initialization.mdx:275-276`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:988` (`#/$defs/CursorRewindCapabilities`) | same connections |
| REWIND-001 | C `inferred:cursorRewind` | An unissued `cursorId`, or an announced cursor that does not currently advertise `rewind`, gets `-32602` | `docs/protocol/v2/draft/prompt-lifecycle.mdx:988,1021,1023` (`#/$defs/RewindSessionRequest/properties/cursorId`) | rewind connection; SKIP unless a rewind cursor was announced; a `quiet_period` race guard |
| REWIND-002 | C | A successful rewind is preceded by `session_rewound` naming the cursor | `#/$defs/RewindSessionRequest` (`#/$defs/SessionRewound`) | 2 turns, rewind at the latest rewind cursor; an error SKIPs (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1031`) |
| REWIND-003 | C | Repeating a rewind after it took effect gets `-32602` | `docs/protocol/v2/draft/overview.mdx:296`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:1023` (`#/$defs/SessionRewound`) | continues REWIND-002 |
| REWIND-004 | C | After `session_rewound`, no update for a removed entity | `#/$defs/SessionRewound` | scan until a quiet period after the response |
| CURSOR-003 (extra probe) | C fork, unchanged | `session/fork` at an announced cursor that advertises `rewind` but not `fork` gets `-32602`. Row text updated | `docs/protocol/v2/draft/prompt-lifecycle.mdx:1023` | rewind connection; that part SKIPs when no such cursor exists |

QUOTA-002 is not created.

**Ledger, row-coupled:**
- D51 #3: `#/$defs/SessionRewindCapabilities`; the reason names CLIENTCAP-010.
- D51 #6: `#/$defs/SessionRewound`; the reason names REWIND-002 (a second connection is Deferred).
- The v2 overview L3 (rewind retry) is **not** added; REWIND-003 covers it.

**Files:** new `src/tck/v2/conformance/test_rewind.py`, `test_client_capabilities.py`, `test_cursors.py`,
`tests/v2/cli/client_capabilities/test_client_capabilities.py`, new `tests/v2/cli/session_replay/test_rewind.py`,
new fixtures.

**Fixtures** (new):

| Fixture | Result |
|---|---|
| `rewound_without_capability.py` | FAIL {CLIENTCAP-010} |
| `rewind_cursor_without_capability.py` | FAIL {CLIENTCAP-011} |
| `rewind_accepts_unissued_cursor.py` | FAIL {REWIND-001} |
| `rewind_responds_before_update.py` | FAIL {REWIND-002} |
| `rewind_retry_accepted.py` | FAIL {REWIND-003} |
| `rewind_updates_removed_entity.py` | FAIL {REWIND-004} |
| `fork_accepts_rewind_only_cursor.py` | FAIL {CURSOR-003} |

Expectation sets:
- `conforming.py` SKIPs REWIND-* and PASSes CLIENTCAP-010/011.
- `conforming_full` PASSes all.

**README:**
- `README.md:334`: no `session_rewound` and no rewind cursor without the client's `session.rewind`.
- `README.md:336-338`: `session/rewind` (unstable: `-32602` for bad or reused cursors, `session_rewound` before the
  response, no updates for removed entities).

**Verify:** `uv run pytest tests/v2/cli/client_capabilities tests/v2/cli/session_replay`, then `uv run pytest`.

### V2-p: quota and session status

**Decisions:**
- G11 QUOTA-001/003 and STATUS-001;
- the session/status ledger narrowing.

| Id | Tier / gate | Rule | Primary citation |
|---|---|---|---|
| QUOTA-001 | C `capabilities.quota` | `quota/status {}` is not `-32601`, and a result validates as `QuotaStatusResponse`; other errors and `-32000` SKIP | `docs/protocol/v2/draft/initialization.mdx:314-319`; `docs/protocol/v2/draft/overview.mdx:299,367` (`#/$defs/QuotaStatusRequest`, `#/$defs/QuotaStatusResponse`). No Draft RFD citation |
| QUOTA-003 | A, marker `capabilities.quota` | No `quota/status_update` equal to the last snapshot sent | `#/$defs/QuotaStatusUpdateNotification` |
| STATUS-001, shared id | **C** `capabilities.session.status` | An unknown session gets `-32002` with `data.sessionId` | `docs/protocol/v2/draft/error.mdx:71`; `docs/protocol/v2/draft/initialization.mdx:383-386` (`#/$defs/SessionStatusRequest`) |

**Ledger, row-coupled:** narrow the session/status entry (`v2.toml:938-941`). Drop the `-32002` half and keep
`saved` and no side effects.

**Files:** new `src/tck/v2/conformance/test_quota.py` and `test_session_status.py` (or one module), new fixtures,
CLI tests under `tests/v2/cli/session_lifecycle/` and `tests/v2/cli/wire_format/`.

**Fixtures:**
- New `quota_advertised_unimplemented.py`: FAIL {QUOTA-001}.
- New `quota_duplicate_snapshot.py`: WARN {QUOTA-003}.
- New `status_unknown_session_wrong_code.py`: FAIL {STATUS-001}.
- `conforming.py` SKIPs all three; `conforming_full` PASSes them.

**README:**
- A new mention: `quota/status` when `quota` is advertised (unstable).
- `README.md:336-338` or `:343`: the `session/status` unknown-session code.

**Verify:** the CLI dirs touched, then `uv run pytest`.

### V2-q: plans, commands, META-202 removal

**Decisions:** D52, D76, D77.

**META-202 (D52):** removed.
- The basis sentence was deleted upstream; the old line was `docs/protocol/v2/draft/extensibility.mdx:77` at the
  base.
- Delete the row (`requirements.py:5016`) and its test (`test_extensibility.py:130-155`, and the docstring at `:11`).
- Remove it from `tests/v2/test_registry.py:321,376` and `tests/v2/cli/_expectations.py:287`.
- Delete the CLI test `tests/v2/cli/wire_format/test_extensibility.py:78-85` and the fixture
  `tests/fixtures/agents/v2/rejects_malformed_meta.py`.
- Remove it from the id sets at `tests/v2/cli/prompt_turn/test_prompt.py:309,389,503` and
  `tests/v2/cli/prompt_turn/test_cancel.py:234,349,478`.

**PATCH-205 (D77):** C `capabilities.session`, unchanged tier.
- Narrowed to "carries a string `planId`": drop the non-empty check at `test_patches.py:180-182`.
- Citation: `docs/protocol/v2/draft/agent-plan.mdx:127` (`#/$defs/PlanUpdateContent`, `#/$defs/PlanId`).

**COMMANDS-201 (D76):** C `inferred:availableCommands`, unchanged tier.
- Add: each entry's `type` passes `is_valid_open_enum_value(..., AVAILABLE_COMMAND_TYPE)`, and a non-null `input`'s
  `type` is `text` or `_`-prefixed.
- Citation: `docs/protocol/v2/draft/slash-commands.mdx:113,124` (`#/$defs/AvailableCommandInput`).

**Files:**
- `src/tck/v2/conformance/{test_extensibility,test_patches,test_slash_commands}.py`;
- `src/tck/v2/protocol.py` (new `AVAILABLE_COMMAND_INPUT_TYPE`), plus its assert in
  `tests/v2/test_validation.py::test_enum_sets_match_the_schema`;
- the META-202 blast-radius files above;
- new fixtures, `tests/v2/cli/session_config/test_slash_commands.py`.

**Fixtures:**
- New `commands_custom_type_unprefixed.py`: FAIL {COMMANDS-201}.
- New `commands_input_type_unprefixed.py`: FAIL {COMMANDS-201}.
- No fixture emits `"planId": ""`. `plan_missing_plan_id.py` keeps its set.

**README:** optional, `README.md:338`: slash commands (custom command and input types must be `_`-prefixed).

**Verify:** `uv run pytest tests/v2/cli/wire_format tests/v2/cli/prompt_turn tests/v2/cli/session_config`, then
`uv run pytest`.

### V2-r: content and open enums

**Decisions:** D74, D54, D75.

| Id | Tier | Rule | Primary citation (secondary) |
|---|---|---|---|
| ENUM-201 (D74) | C `capabilities.session`, unchanged | New site: `ContentBlock.type` on every agent-authored block. Defined set: `text`, `image`, `audio`, `resource_link`, `resource`, `skill`. `Role`/`IconTheme` stay out ([risk 3](#open-risks)) | `docs/protocol/v2/draft/content.mdx:38` (`docs/protocol/v2/draft/content.mdx:32`; `#/$defs/ContentBlock`) |
| CONTENT-201 (D54, new area, v2-only) | A | Each `ResourceLink.icons[].sizes[]` string matches `^[0-9]+x[0-9]+$` or is `any`; SKIP when absent | `#/$defs/Icon/properties/sizes` (`docs/protocol/v2/draft/content.mdx:236-240`) |
| CONTENT-202 (D75, v2-only) | A | A string `annotations.lastModified` parses as ISO 8601; `null` or absent SKIPs. Row text: no keyword, ADVISORY by D56 case-by-case tiering | `docs/protocol/v2/draft/content.mdx:42` (`#/$defs/Annotations/properties/lastModified`) |

**Files:** `src/tck/v2/open_enums.py`, `src/tck/v2/protocol.py` (`CONTENT_BLOCK_TYPE`), `tests/v2/test_validation.py`
(enum assert), `tests/v2/test_open_enums.py`, new `src/tck/v2/conformance/test_content.py`, new fixtures,
`tests/v2/cli/wire_format/test_enums.py`, new `tests/v2/cli/wire_format/test_content.py`,
`tests/v2/cli/conforming_agents/test_conforming.py` (`_FULL_EXPECTED_SKIPS`).

**Fixtures:**
- New:

  | Fixture | Result |
  |---|---|
  | `content_block_unprefixed_type.py` | FAIL {ENUM-201}; verify there is no SCHEMA-001/PROMPT-002 cascade |
  | `icon_sizes_malformed.py` | WARN {CONTENT-201} |
  | `last_modified_not_iso.py` | WARN {CONTENT-202} |
  | `emits_content_hints.py` | PASS both (positive control) |

- If the CONTENT tests depend on `run_prompt`, add both ids to every set ENUM-201 is in.

**README:** `README.md:340-342`: "open-enum emitter rules, including content block types"; content hints (icon
`sizes`, `annotations.lastModified`; ADVISORY).

**Verify:** `uv run pytest tests/v2/cli/wire_format tests/v2/test_open_enums.py`, then `uv run pytest`.

### V2-s: patches and locations (last in the chain; [risk 1](#open-risks))

**Decisions:** D86 (both halves), the D18 verification, and the PATCH-213 citation.

**PATCH-214 (D86, operation half):** C `capabilities.session`, unchanged tier.
- Rule: a `git_patch` section's Git headers agree with the `operation` of its `changes` entry. Judge unambiguous
  headers only:
  - `new file mode` = add;
  - `deleted file mode` = delete;
  - `rename from/to` = move;
  - `copy from/to` = copy;
  - none of these = modify.
- Citation: `docs/protocol/v2/draft/tool-calls.mdx:631-633,669-677` (`#/$defs/DiffPatchFormat`).

**PATCH-217 (D86 locations), new**
- Tier: **A per `.agents/state.md:31`. Blocked:** [risk 1](#open-risks).
- Rule: every `ToolCallLocation.path` is an absolute native path. Passive, reusing PATCH-213's absolute check. SKIP
  when there are no locations.
- Citation: `docs/protocol/v2/draft/tool-calls.mdx:805` (`#/$defs/ToolCallLocation/properties/path`; see risk 1 for
  `docs/protocol/v2/draft/overview.mdx:324`).

**PATCH-213:** no change to the text. Add the citation context `docs/protocol/v2/draft/tool-calls.mdx:631` and
`#/$defs/Diff/properties/changes`.

**D18:** no row. Confirm that no v2 fixture emits `"changes": []`; the extraction pass checked `_base.py:1296`.

**Files:** `src/tck/v2/conformance/test_patches.py`, new fixtures, `tests/v2/cli/tool_calls/test_patches.py`.

**Fixtures:**
- New `git_patch_operation_mismatch.py`: FAIL {PATCH-214}.
- New `location_relative_path.py`: WARN or FAIL {PATCH-217}, depending on the tier.
- `conforming_full` PASSes PATCH-217 thanks to I2b's absolute location.

**README:** `README.md:340-342`: diff and `git_patch` paths and operations, tool-call location paths.

**Verify:** `uv run pytest tests/v2/cli/tool_calls`, then `uv run pytest`.

---

## 6. Closing slices

### X: id alignment (serial, after the last area slice)

Follow `docs/spec-updates.md:97-112`.

**1. Inventory, read-only.** Check:
- **v2 fork ids:** propose renaming FORK-201/202/203 to FORK-001/002/003 (the same rules as v1).
- **Shared ids:** confirm that each means one rule, with the row text matching apart from tier and gate:
  - TITLE-001..007;
  - AUTH-009..012;
  - LIST-005;
  - PERM-001;
  - OPTIONS-012;
  - CLIENTCAP-010/011;
  - REWIND-001..004;
  - QUOTA-001 and QUOTA-003;
  - STATUS-001;
  - FORK-005/006/007;
  - SUBAGENT-018 (v2 has the extra child-fork probe; a stricter v2 assertion keeps the shared id,
    `docs/requirements.md:21-24`).
- **New v2 `2xx` rows that have v1 spec counterparts**, where a shared non-2xx id may fit better:
  - PERM-206 vs `docs/protocol/v1/draft/prompt-turn.mdx:739`;
  - STATE-211;
  - JSONRPC-203;
  - SESSION-210;
  - MCP-205;
  - TOOLCANCEL-212 and TERMCANCEL-212;
  - CANCEL-215/216;
  - PERM-205;
  - PATCH-217;
  - CONFIG-213..216;
  - TITLE-201;
  - AUTH-212/213;
  - CONTENT-201/202.
- **New v1-only rows** whose rule v2 checks inside a broader row: OPTIONS-013 (v2 OPTIONS-003) and SYSPROMPT-004 (v2
  SYSPROMPT-002/003). Check them against rule B.
- **META-002 (v1) vs META-203 (v2).**
- **INIT-215** must stay unused.

**2. The user approves each rename.**

**3. Apply the approved renames everywhere:** both registries, markers, CLI id sets, `test_registry.py`, fixture
docstrings, prose, `cross-check/run.sh` and `.github/workflows/ci.yml`. Then re-run the blast-radius grep.

**Files:** both registries, `tests/v{1,2}/**`, fixtures, `cross-check/run.sh`, `.github/workflows/ci.yml`, and any
`README.md` or `docs/` line that names a renamed id.

**Verify:** `uv run pytest`.

### C: cross-check refresh (serial)

Follow `docs/spec-updates.md:114-127`.

1. Run `cross-check/run.sh` and re-observe MANDATORY FAILs. The current `--expect` lines are at
   `cross-check/run.sh:242-245,251-252`, mirrored in `.github/workflows/ci.yml`.
2. **Likely MANDATORY movers:**
   - INIT-213, now judged on the code;
   - ERROR-006, with four new probes;
   - INIT-212, with the new variant (`python_v2_agent` already expects INIT-212);
   - SCHEMA-001/AUTH-006 in both versions after Q1, if an agent sends `null` for `AuthMethodTerminal.args`/`env` or
     `SessionInfo.additionalDirectories`;
   - v1 CLIENTCAP-006 (`plan: null`);
   - v1 CLIENTCAP-010/011, only if an agent rewinds.
3. **CAPABILITY or ADVISORY movers**, which only affect the comment block at `cross-check/run.sh:207-235`:
   - v1 FORK-001..007, since `options_fork_always_fails`-like agents now FAIL FORK-001;
   - SYSPROMPT-002/003;
   - RESUME-218/220/223;
   - TOOLCANCEL-212/TERMCANCEL-212;
   - CANCEL-215/216 (SDK "cancelling" flags);
   - PERM-001/205;
   - SUBAGENT-202;
   - ENUM-201 (D74);
   - COMMANDS-201 (D76);
   - FORK-005/006/007 and FORK-201 `null` if testy_v2 advertises fork;
   - TITLE-*, CONFIG-214..216, OPTIONS-012 and LIST-005 if advertised.
4. Never bake a suspected TCK false positive into `--expect`. Investigate against the spec first.
5. Run all three suites:
   - `uv run pytest`;
   - `uv run --package spec-tracker pytest spec-tracker/tests --spec-repo <checkout>`;
   - `uv run --directory cross-check pytest`.

**Files:** `cross-check/run.sh`, `.github/workflows/ci.yml`, and `cross-check/sdk-pins.sh` if a pin is bumped.

### D: final docs and README check (serial, last)

1. Read `README.md` "What is covered" (`:274-347`) against both registries, and the tier/verdict sections.
2. Read `docs/*.md`, `CLAUDE.md`, `AGENTS.md`, `spec-tracker/README.md` and `cross-check/README.md`.
3. Grep for every removed or renamed id (INIT-215, META-202, renamed FORK ids), for "Draft" wording about v2, for
   `inferred:sessionRewind` (must not appear), and for `inferred:cursorRewind` in `docs/requirements.md`.
4. Check that no product file references the working files:
   `rg -n "\.agents/" src tests spec-tracker cross-check docs README.md AGENTS.md CLAUDE.md` must be empty.
5. Fix only stale text. Report anything that needs a code change.

**Verify:** `uv run pytest`.

---

## 7. Decision checklist (every `.agents/state.md` decision -> exactly one slice)

"v1/v2" means the v1 slice holds the v1 half and the v2 slice the v2 half. "—" means nothing to implement.

| Decision (state.md line) | Slice |
|---|---|
| Step 4 research (8) | — (done) |
| Worktree serialization (9) | §0 phase plan |
| D1 INIT-213 merge, INIT-215 removed (10) | V2-a |
| D2 ERROR-008 `-32003`/`-32004` (10) | R1 (v1) / R2 (v2) |
| D3 ERROR-006 `auth/status` and `set_title` probes (10) | V2-a |
| D57 reversed: ERROR-006 `session/status` probe (10, 28) | V2-a |
| G11 ERROR-006 `quota/status` probe (28) | V2-a |
| D58 no (10) | — |
| D4 TOOLCANCEL-212/TERMCANCEL-212 (10) | I2a (probe helper) and V2-a (rows) |
| D5 JSONRPC-203 (10) | I2b (base `-32600`) and V2-a (row) |
| D56 tiers sentence (10) | I1a |
| D88 JSONRPC-001 citation (10) | V1-f |
| Citation rule in AGENTS.md (11) | — (done, `0959578`) |
| D6 RESUME-220 (12) | V2-c |
| D7 MCP-201/202 -> A, plus ledger (12) | V2-b |
| D8 SYSPROMPT-002/003 `-32602` (12) | V2-b |
| D63 v1 SYSPROMPT-004 (12) | V1-e |
| D9 SESSION-210 (12) | V2-b |
| D10 MCP-205 (12) | V2-b (base: I2b) |
| D12 CANCEL-216 (13) | V2-d (driver: I2a) |
| D13 STATE-208 (13) | V2-d |
| D14 STATE-210 (13) | V2-d |
| D72 STATE-211 (13) | V2-d |
| D73 PERM-206 (13) | V2-e (base `in_progress`: I2a) |
| D11 CANCEL-215, plus ledger (13) | V2-d |
| Q4 back-to-back design (13) | I2a / V2-d |
| Triage rule (15) | §3 block B |
| D15 PERM-001 (16) | V2-e |
| D16 PERM-205 and the error policy (16) | I2a (policy) and V2-e (row) |
| D18 no row (16) | V2-s (verify) |
| D19 AUTH-006/AUTH-213 (16) | V2-f |
| D20 AUTH-007 RFD citation dropped (16) | R1 / R2 |
| D21 AUTH-008 docs citation (16) | R1 / R2 |
| D22 delete "SHOULD advertise `auth.status`" (16) | L1 / L2 |
| D23 AUTH-009/010 and the L7/S7 deletion (16) | V1-b / V2-g (base: I1a / I2b) |
| D26 auth ledger reasons (16) | L2 |
| D28 TITLE-006 and the set_title ledger deletion (16) | V1-a / V2-h |
| D29 LIST-210 (16) | V2-i |
| D30 LIST-005 (16) | V1-e / V2-i |
| D31 CONFIG-214 (16) | V2-j |
| D34 OPTIONS-003 v2 (16) | V2-k |
| D35 v1 OPTIONS-003 kept, discrepancy recorded (16) | V1-e |
| D36 OPTIONS-004 third probe (16) | V1-e |
| D38 CURSOR-003 wording (16) | V1-d / V2-l |
| D39 FORK-001 (16) | V1-c |
| D40 FORK-004 (16) | V1-c |
| D41 FORK-005 (16) | V1-d / V2-l (end cursor: I1b / I2b) |
| D46 CLIENTCAP-007 text (16) | R1 |
| D47 CLIENTCAP-010/011 (16) | V1-g / V2-o |
| D52 META-202 removal (16) | V2-q |
| D53 Icon `src` ledger removal (16) | L2 |
| D55 plan markdown ledger (16) | L1 / L2 |
| D80, D81, D82 (16) | — (no change) |
| Q12 SUBAGENT-203 prose (16) | V2-n |
| "All G14 mechanical wording" (16) | R1 / R2 (§1c items) plus the wording rows inside area slices |
| Option A, serial chains (16) | §0 |
| Q7 (16) | L1 / L2 (verify first) |
| Q8 (16) | R2 |
| Q9 (16) | — (report only) |
| D17 signal-name ledger (17) | L2 |
| Q11 positive-control text (17) | V2-e |
| D24 AUTH-012 and the L3/S3 deletion (18) | V1-b / V2-g |
| D60 AUTH-007 widened (18) | V1-b / V2-f |
| Q1 null carve-out and AUTH-006 clause (19) | V1-b / V2-f |
| D59 AUTH-011 (19) | V1-b / V2-g |
| D61 no (19) | — |
| D25 AUTH-212 (19) | V2-g |
| G6 TITLE-001..005, TITLE-201, no TITLE-202 (20) | V1-a / V2-h (TITLE-201 is V2-h only) |
| D67 TITLE-007 (20) | V1-a / V2-h |
| D32 CONFIG-213 (21) | V2-k |
| D33 and Q5 OPTIONS-012 (21) | V1-e / V2-k |
| D62 v1 OPTIONS-013 (21) | V1-e |
| D68 CONFIG-215 (21) | V2-j |
| D69 CONFIG-208 probe (21) | V2-j |
| D37 (a) OPTIONS-201 (22) | V2-k |
| D70 CONFIG-216 (22) | V2-k |
| D71 no (22) | — |
| Spec gaps file (23) | — (orchestrator; see [risk 1](#open-risks) for the D86 gap) |
| AGENTS.md cite-rules (24) | — (done, `ca55d68`) |
| D65 FORK-201 `null` probe (25) | V2-l |
| D64 v1 FORK-002/003 (25) | V1-c |
| D66 SUBAGENT-018 child fork (25) | V2-n |
| D42 no-inheritance ledger (25) | L1 / L2 |
| "Latest position" ledger (25) | L1 / L2 |
| Source-cursors-stay-valid citation (25) | V1-d (row-coupled reword) / L2 |
| D89 cross-session probe dropped (25) | — |
| FORK-006/007 (25) | V1-d / V2-m (fork history: I1b / I2b) |
| D43 SUBAGENT-202 (26) | V2-n |
| Q3 harness answers agent requests (26) | I1a (v1) / I2a (v2 check) |
| D44 SUBAGENT-007/008/009 text (27) | V1-f / V2-n |
| D45 SUBAGENT-002 text (27) | V1-f |
| G11 REWIND-001..004 (28) | V1-g / V2-o |
| `inferred:cursorRewind` gate doc (28) | I1a |
| CURSOR-003 rewind-only probe (28) | V1-g / V2-o |
| QUOTA-001/003 (28) | V1-h / V2-p |
| QUOTA-002 dropped (28) | — |
| STATUS-001 (28) | V1-h / V2-p |
| D51 ledger, G11 (b) filter (28) | L1 / L2 (#1, #2, #4, #5, #7); V1-g / V2-o (#3, #6) |
| D54 CONTENT-201 (29) | V2-r |
| D74 ENUM-201 `ContentBlock.type` (29) | V2-r |
| D76 COMMANDS-201 (29) | V2-q |
| D78 CLIENTCAP-006 `plan: null` (29) | V1-f (v2 has no counterpart) |
| D79 META-002 (29) | V1-f (v2 has META-203) |
| D75 CONTENT-202 (30) | V2-r |
| `planId` uniqueness ledger (30) | L1 / L2 |
| D77 PATCH-205 narrowed (30) | V2-q |
| D83 RESUME-002/218/222/223 (31) | V2-c |
| D84 O2 PROMPT-217 fork variant (31) | V2-l |
| D84 O1 no (31) | — |
| D85 PERM-002 stale-option probe (31) | V2-e (policy: I2a) |
| D86 PATCH-214 operation half and PATCH-217 (31) | V2-s |
| D87 INIT-212 variant (31) | V2-a |
| G15 per-slice README and final docs slice (32) | every slice's README line, then D |
| Lower-version repeat gap removed (33) | — |
| Re-vendor items (38): map heading | R2 |
| Re-vendor items (38): `session_rewound` | R2 |
| Re-vendor items (38): ERROR_CODES pin | R2 |
| Re-vendor items (38): line remaps | R1 / R2 |
| Re-vendor items (38): stage relabels | R1 / R2 |
| Re-vendor items (38): "Draft > v2" examples | R2 |
| Re-vendor items (38): v2 Draft wording | R2 |
| **`rfd_audit` -> `6cfd016a`** | R1 (`v1.toml:27`) / R2 (`v2.toml:28`) |
| Row-coupled ledger: session/status narrowing | V1-h / V2-p |
| Row-coupled ledger: v2 fork-at-issued-cursor narrowing | V2-m |
| Row-coupled ledger: v1 `x-deserialize-default-on-null` entry deletion | V1-b (follows Q1; [risk 7](#open-risks)) |
| Row-coupled ledger: permission and security ledger items | V2-e |

---

## Open risks

1. **D86 / PATCH-217 contradicts the spec.** `.agents/state.md:31` treats `locations[].path` absolute as
   keyword-less (ADVISORY, "as D75"). But `docs/protocol/v2/draft/overview.mdx:324` @ 6cfd016a says "All file paths
   in the protocol **MUST** be absolute ...". I verified this. Existing v2 rows already use that MUST at C
   `capabilities.session`: LIST-204, and PLAN-003 (which cites the base line `overview.mdx:222`). The
   `.agents/spec_gaps.md` entry "Tool-call location `path` is described as absolute with no RFC keyword" is
   therefore wrong. The user must re-decide the tier: ADVISORY as decided, or C `capabilities.session` with
   `overview.mdx:324` as primary. V2-s is scheduled last so this does not block the chain.
2. **Ledger items not in `.agents/state.md`.**
   - Block B in L1/L2 (keyworded) needs orchestrator confirmation.
   - These keyword-less items are **not placed** and need the user:
     - v2 overview L1, idempotent repeats have no further effect (`docs/protocol/v2/draft/overview.mdx:273`, where
       only the sender has a MAY);
     - v2 overview L2, notifications are not retried (`docs/protocol/v2/draft/overview.mdx:276,317-320`, no
       keyword);
     - v2 meta-patches O1 (`docs/protocol/v2/draft/extensibility.mdx:156`);
     - v2 elicitation N5 (partly keyword-less);
     - the plain-text family: v2 `Implementation.title`, SCO L2 names, error L3 `message`, auth N3 labels, title
       L1/L2;
     - v2 SCO L1/L3;
     - session-list `:214`.
   - Also unplaced: adding "Retrying requests" (and "Agent > Optional methods") to the v2 overview core sections in
     `v2.toml`. Plan-draft recommended it; `.agents/state.md` does not mention it.
3. **D74 `Role`/`IconTheme`.** `.agents/state.md:29` says "only if a keyworded `_` rule covers them". The general
   `docs/protocol/v2/draft/extensibility.mdx:242` MUST ("Extensions MUST NOT define custom non-underscore values")
   arguably covers every enum with a fallback. ENUM-201, however, is scoped to explicit site MUSTs
   (`src/tck/v2/conformance/test_enums.py:19-22`). The plan leaves them out; the orchestrator confirms before V2-r.
4. **D25 AUTH-212 verdict side effect.** "Timeout SKIPs as today" uses `skip_if_login_times_out`
   (`src/tck/common/plugin.py:364-377`), which SKIPs with `AUTH-GATED:` and sets `blocked_by_auth`. An ADVISORY row
   could then make a conforming agent's run non-conformant when the second login opens an interactive flow. The
   user must confirm this, or allow a plain SKIP without the marker, before V2-g.
5. **FORK-006/007 positive controls.** The plan SKIPs, rather than FAILs, when the first prompt is missing from a
   replay, because a replay may omit messages (`docs/protocol/v2/draft/session-setup.mdx:240-243`). `.agents/state.md:25`
   says "replays the first prompt and not the second"; read literally, a missing first prompt would FAIL. The
   orchestrator confirms the SKIP before V1-d and V2-m.
6. **D87, a non-`-32022` error** to the `protocolVersion: 0` repeat is unspecified. The default proposal is SKIP;
   the orchestrator confirms before V2-a.
7. **Q1 follow-on.** `spec-tracker/maps/v1.toml:428-431` records the `x-deserialize-default-on-null` hint as an agent
   rule. Q1 says it is SDK leniency, so V1-b deletes it. The orchestrator confirms.
8. **Fixtures whose verdict changes.**
   - v2 `late_initialize_wrong_code.py` becomes NON-CONFORMANT.
   - v2 `terminal_env_duplicate_names.py` becomes CONFORMANT.
   - v2 `forks_without_cursors.py` gains WARN FORK-005.
   - v2 `rejects_malformed_meta.py` is deleted.
   - v1 `options_fork_always_fails.py` FAILs FORK-001 (docstring only).
   - v1 `fork_ignores_cursor_id.py` likely gains FORK-007.
   - The v2 resume fixtures may gain RESUME-218/220.
   - The SESSION-210 defect fixture may also trip SESSION-207.
   - `conforming_full` in both versions must PASS every new row, which needs I1a, I1b, I2a and I2b. Otherwise
     `test_*_conforming_full_agent_passes_everything` goes red.
9. **Cross-check movers:** see slice C. The MANDATORY ones are INIT-213, ERROR-006, INIT-212, SCHEMA-001/AUTH-006
   (Q1) and v1 CLIENTCAP-006/010/011.
10. **Rule B checks deferred to X:**
    - v1-only OPTIONS-013 and SYSPROMPT-004 vs the merged v2 rows;
    - PERM-206 and the other `2xx` rows whose rules exist in v1 text without a v1 row.
11. **Keyword-less CAPABILITY rows decided by the user:** TITLE-003, STATUS-001, FORK-006/007 and CONFIG-216. Their
    gaps should be in `.agents/spec_gaps.md` (orchestrator).
12. **Size.** The v2 chain has 19 serial slices. I2a, I2b and I1b are the largest. If any of them overruns, split it
    by area: for example I2b-titles/auth/list and I2b-fork/rewind/quota, still serial.
