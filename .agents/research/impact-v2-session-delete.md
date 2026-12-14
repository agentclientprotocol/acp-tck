# Impact (v2): `docs/protocol/v2/draft/session-delete.mdx`, spec 3ea94133 -> 6cfd016a

**Sources checked:** `agent-client-protocol-2` @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (= checkout HEAD, base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`). `docs/protocol/v2/draft/{session-delete,error,session-setup,subagents,session-list}.mdx`, `schema/v2/schema.unstable.json` (`DeleteSessionRequest/Response`, `SessionDeleteCapabilities`), `docs/rfds/subagents.mdx` (Completed RFD at target; read only to explain the child rule). Reference SDKs not consulted: nothing here is silent or ambiguous. Depth: full audit.
**Confidence:** high. The doc diff is 7 lines in `Semantics`, three upstream commits (`fc697836` keyword sweep, `b5a603d4` drop "ACP only specifies list behavior", `87a65f90` child and inactive sessions), and the schema change is description-only.

## Answer

Behaviour is unchanged for every existing row. Counts for the doc's rules (11) and registry/ledger items (5 rows + 1 SUBAGENT row + 1 ledger entry):

- **unchanged:** 7 doc rules (intro/list effect :90, support check :8/:35/:57, params/result :74-86, :91 silent success, :92 client -32002 tolerance, :94 resume -32002, :95 active-session cancel). Rows `ACP-DELETE-001`, `-002`, `-003`, `-205` unchanged (`-002`/`-205` only need error.mdx line shifts).
- **citation-only change:** `ACP-DELETE-002` (error.mdx:56 -> :58), `ACP-DELETE-204` (session-setup.mdx:478,480 -> :479,481), `ACP-DELETE-205` (error.mdx:54,56 -> :56,58), `ACP-SUBAGENT-018` (add session-delete.mdx:96; its other cites also shift, see below), the ledger entry (session-setup.mdx:476 -> :477, session-list.mdx:247 -> :249). Every `session-delete.mdx` line in the registry (27-28, 35, 57, 78-86, 90, 91, 92, 94, 95) still points at the same rule at the target.
- **changed text, tier or gate:** 3 doc lines changed in wording, none changes a row's tier or gate: :93 (lowercase "may" -> **MAY**; pure MAY, no row, no ledger entry), :94 (exemption "apart from `session/delete` and `session/close`" added), :95 (MUST reworded and widened to inactive sessions; unobservable extra).
- **removed:** 0 rules (only the prose sentence "ACP only specifies the user-facing session-list behavior").
- **new:** 1 doc rule (:96 child session delete SHOULD `-32602`), already covered by `ACP-SUBAGENT-018`. No new row required. One optional row is proposed (decision 1).
- **new deliberate non-requirement:** 0. One optional wording amendment of the existing ledger entry (decision 2).

**Decisions for the user:**
1. Whether to add the optional ADVISORY row `ACP-DELETE-206` (close after delete). Recommendation: do not add; `ACP-CLOSE-003` already judges the same rule.
2. Whether to widen the ledger entry statement to cover deleting a session that is not active (recommended; unobservable, text only).

## Requirements

| # | Requirement (target text, line) | Tier | Registry/ledger | Classification | Citation (target) |
|---|---|---|---|---|---|
| 1 | Deleted sessions no longer appear in `session/list` (:90; diagram :27-28) | capability:`capabilities.session.delete` | ACP-DELETE-003 | unchanged | session-delete.mdx:27-28,90 |
| 2 | Client MUST complete initialization and verify support; MUST NOT call `session/delete` if `session.delete` omitted/null; `{}` means supported (:8, :35, :57) | client-side MUST; agent side: -32601 when unadvertised | not a row (client rule); gate used by every DELETE row; `-32601` agent side is ACP-ERROR-006 | unchanged | session-delete.mdx:8,35,57; error.mdx:44 |
| 3 | `sessionId` required; success result is `{}` (:74-86) | capability | ACP-DELETE-001 (schema-validated) | unchanged | session-delete.mdx:74-86; schema `#/$defs/DeleteSessionRequest`, `#/$defs/DeleteSessionResponse` |
| 4 | Deleting an already-deleted or never-existing session SHOULD succeed silently (:91) | SHOULD (ADVISORY) | ACP-DELETE-002 | unchanged; citation-only (error.mdx:56 -> :58) | session-delete.mdx:91; error.mdx:58 |
| 5 | Clients SHOULD treat `-32002` from `session/delete` as success (:92) | client-side SHOULD | no row, no ledger (binds clients); rows 001/003/205 tolerate it where applicable | unchanged | session-delete.mdx:92; error.mdx:58 |
| 6 | Agents MAY implement soft or hard delete (:93) | MAY | none (pure MAY, left out of the ledger by `docs/requirements.md` ledger rules) | changed text: lowercase "may" + removed "ACP only specifies the user-facing session-list behavior" | session-delete.mdx:93 |
| 7 | Later requests for a deleted session, incl. `session/resume`, fail with `-32002`, apart from `session/delete` and `session/close` (:94) | MUST for resume (error.mdx:56); the doc line itself is declarative | ACP-DELETE-205 (capability:`capabilities.session.delete`) | unchanged behaviour; text now carves out delete/close; citation-only (error.mdx:54,56 -> :56,58) | session-delete.mdx:94; error.mdx:56,58 |
| 8 | Agent MUST cancel the session's ongoing work and free its resources before deleting; if active on any connection, as if `session/close` had been called (:95) | MUST | ACP-DELETE-001 (active session deletes fine), ACP-DELETE-204 (cancel observed), ledger entry (freeing resources) | changed text (see below); rows unchanged | session-delete.mdx:95; session-setup.mdx:477,479,481 |
| 9 | A child session cannot be deleted on its own; Agents SHOULD reject `session/delete` naming one with `-32602` (:96) | SHOULD (ADVISORY) | ACP-SUBAGENT-018 (probe sends `session/delete` when advertised), ACP-SUBAGENT-019 (success FAILs) | new in this doc, not new to the spec (same SHOULD already in subagents.mdx:384 and error.mdx:62); citation-only addition | session-delete.mdx:96; subagents.mdx:380,384; error.mdx:62 |

## Details

### Doc diff (verbatim, `Semantics`)

Removed:
- "Agents may implement soft delete or hard delete. ACP only specifies the user-facing session-list behavior."
- "Later requests for a deleted session, including `session/resume`, fail with `-32002`. See [Unknown Sessions]..."
- "If the session is active on any connection, the Agent **MUST** cancel its ongoing work and free its resources as if [`session/close`] had been called, then delete it."

Added (target, session-delete.mdx:93-96):
- :93 "Agents **MAY** implement soft delete or hard delete."
- :94 "Later requests for a deleted session, including `session/resume`, fail with `-32002`, apart from `session/delete` and `session/close`. See [Unknown Sessions](/protocol/v2/draft/error#unknown-sessions)."
- :95 "The Agent **MUST** cancel the session's ongoing work and free its resources before it deletes the session. If the session is active on any connection, it does so as if [`session/close`] had been called."
- :96 "A [child session](/protocol/v2/draft/subagents#restricted-methods) cannot be deleted on its own. Agents **SHOULD** reject a `session/delete` that names one with `-32602`."

Upstream rationale (commit messages): `b5a603d4` removed the "only list behavior" sentence because :94 and :95 already say more; `87a65f90` named the child exception on the close and delete pages after the Subagents page (subagents.mdx:384) and error.mdx:62 already said it; `fc697836` is the keyword sweep.

### Row-by-row notes

- **ACP-DELETE-001** (CAPABILITY, `capabilities.session.delete`): cites :35,57,78-86,95 plus session-setup.mdx:50 (still says "Agents SHOULD NOT discard a session while it is active, except through `session/delete`, which closes it first") and `DeleteSessionResponse`. Row text "deleting an active session closes it first" still matches :95 "as if close had been called". Unchanged. Schema `DeleteSessionRequest`/`Response`/`SessionDeleteCapabilities`: shape identical, only descriptions changed ("agents" -> "Agents" capitalisation). No `Unstable` wording anywhere in the doc.
- **ACP-DELETE-003**: cites :27-28,90,92. All unchanged lines. The test closes the session first, so it deletes a non-active session; compatible with the widened :95.
- **ACP-DELETE-002** (ADVISORY): :91 unchanged. error.mdx:56 (base) is now :58 (the "`session/close` and `session/delete` are exceptions: Agents **SHOULD** still return success ... deleting one that does not exist" paragraph, whose text is unchanged apart from the `tool_call/cancel`, `terminal/cancel` additions).
- **ACP-DELETE-204** (CAPABILITY): cites :95 and session-setup.mdx:478,480. At the target the idle-`state_update` MUST ("When closing cancels active foreground work, the Agent **MUST** send the final updates for that work and the idle `state_update` with `stopReason: \"cancelled\"` before responding successfully to `session/close`") is :479 and the pending-prompt `-32800` MUST ("If closing prevents a prompt's user message from being inserted, the Agent **MUST** answer that request with `-32800` (Request cancelled)") is :481. The `-32800` label changed to "Request cancelled" and :481 gained "After the close response, the Agent sends no notifications or requests for the session on that connection. It still answers `session/prompt` requests that were pending." (that is the session-setup unit's concern; it does not alter the DELETE-204 assertions). Row text unchanged.
- **ACP-DELETE-205** (CAPABILITY): :94 text now exempts `session/delete`/`session/close`, but the row only judges `session/resume`, which the doc still says fails with `-32002`; error.mdx MUST at target :56 ("the Agent **MUST** respond with `-32002` and set `data.sessionId`") and :58 ("`session/resume` of a session that does not exist or was deleted"). Tier and gate stay: CAPABILITY, via that MUST.
- **ACP-SUBAGENT-018** (ADVISORY, shared id with v1): row text already says "(`session/close` and `session/delete` included)" and probes `session/delete` when advertised. :96 is a new in-doc statement of the same SHOULD, so add `docs/protocol/v2/draft/session-delete.mdx:96` and `docs/protocol/v2/draft/session-setup.mdx:498` (the new close-side sentence, "Agents **SHOULD** reject a `session/close` that names one with `-32602`") to its citation. Its existing cites shift in subagents.mdx: base 369 -> 373 ("A Client observes a child session..."), 376 -> 380 (the `session/prompt, session/resume, session/close, session/delete, ...` table row), 379-380 -> 383-384; error.mdx:58 -> :62 (the child-session sentence; the row's cited error.mdx:58 at base pointed at it). **ACP-SUBAGENT-019**: unchanged text; subagents.mdx:376,380,425 -> :380,384,429. Those two rows belong to the subagents unit for final line numbers; listed here only because they cite `session/delete`.
- **Ledger entry** (`spec-tracker/maps/v2.toml:518`, "Closing, deleting or archiving an active session frees its resources, and closing also stops the session's background work and its child sessions, at any depth."): citations re-map to session-setup.mdx:477, session-delete.mdx:95, session-list.mdx:249 (all unchanged text in the cited sentence of session-setup/session-list; session-delete.mdx:95 is reworded). Reason ("Not observable: freeing resources is internal to the agent...; cancellation of foreground work is covered by ACP-CLOSE-002, ACP-DELETE-204 and ACP-ARCHIVE-201") still holds; it does not rest on a TCK choice.

### What changed semantically in :95

Old: the MUST applied only "If the session is active on any connection": cancel and free "as if close had been called, then delete it".
New: the MUST applies to every delete ("cancel the session's ongoing work and free its resources before it deletes the session"), and "as if `session/close` had been called" is the form it takes for a session active on any connection. Extra reach: a session that is not active on the requesting connection but still has work or resources (for example because an earlier connection ended, which session-setup.mdx:57 says the Agent MAY continue or cancel foreground work). That case needs a second connection or a connection loss, and the TCK drives one stdio process, the same blocker the existing ledger entry for reconnect handling uses (`spec-tracker/maps/v2.toml:513-516`), so it is not observable. The ordering ("before it deletes") is observable only through DELETE-204 (idle `cancelled` `state_update` arrives before the delete response).

## Proposed additions (all optional)

1. **Optional new row `ACP-DELETE-206`** (decision 1). Text: after `session/delete` of a session, `session/close` of that `sessionId` succeeds with the empty result (a `-32002` answer is an ADVISORY FAIL, as for `ACP-CLOSE-003`). Tier: ADVISORY; gate: `capabilities.session.delete` (needs a successful or `-32002` delete first, SKIPs otherwise). Citation: `docs/protocol/v2/draft/session-delete.mdx:94`; `docs/protocol/v2/draft/session-setup.mdx:493-497` (idempotent close, "If the session does not exist or is not active ... the Agent **SHOULD** respond with the same empty result"); `docs/protocol/v2/draft/error.mdx:58`. Observation: new session, delete it, send `session/close`, expect `result: {}`. Why not: the rule is the same as `ACP-CLOSE-003`'s (a never-existing or already-closed id) and :94's carve-out only says delete/close do not get the `-32002` that other requests get; the new text adds no behaviour. Recommend skipping.
2. **Ledger entry amendment** (decision 2), same entry, new statement: "Closing, deleting or archiving an active session frees its resources (deleting any session cancels its ongoing work and frees its resources before it is deleted), and closing also stops the session's background work and its child sessions, at any depth." Citation: `docs/protocol/v2/draft/session-setup.mdx:477; docs/protocol/v2/draft/session-delete.mdx:95; docs/protocol/v2/draft/session-list.mdx:249`. Reason unchanged ("Not observable: freeing resources is internal to the agent, and cancelling a session that is not active on this connection needs a second connection or a reconnect, and the TCK's stdio session is one process"). Do not add a separate entry for the extra reach.

## Test impact

- No test, fixture, CLI expectation or registry behaviour has to change: all DELETE rows judge the same wire behaviour (fixtures `tests/fixtures/agents/v2/{delete_does_not_cancel_active,resume_after_delete_succeeds,advertises_delete_but_errors,answers_unadvertised_delete,child_delete_succeeds,delete_archives_instead}.py` stay valid).
- Comment/docstring line numbers in `src/tck/v2/conformance/test_session_capabilities.py`: `error.mdx:56` -> `:58` (lines 1647, 1709), `error.mdx:54,56` -> `:56,58` (1792, also 2003, 2549 for archive rows), `session-setup.mdx:480` -> `:481` (1726, 2058). `session-delete.mdx:91,92,94,95` cites stay. The docstring cite `session-setup.mdx:54` (1676, 2563) still matches the "Closing a session ends it on the connection but doesn't discard it" bullet at :54.
- Row citations to re-map in `src/tck/v2/requirements.py`: DELETE-002 (3068), DELETE-204 (3084-3085), DELETE-205 (3099-3100), SUBAGENT-018 (add session-delete.mdx:96, session-setup.mdx:498).
- Ledger `spec-tracker/maps/v2.toml:518`: re-map citation and `@ <sha>` pin.
- If decision 1 is "add": one new test plus a fixture variant that errors on close of a deleted session; `tests/v2/test_registry.py` and the `docs/` row-count mentions would change. Otherwise none.

## Discrepancies

- None between spec, schema and reference behaviour for this doc. Note the earlier internal tension that the new :94 resolves: the base text "later requests for a deleted session ... fail with `-32002`" read literally contradicted :91 (delete SHOULD succeed) and the close idempotence rule; the carve-out makes the doc consistent with error.mdx:58. The registry already followed error.mdx, so no row changes.
- The base-to-target row citations in the registry for session-setup.mdx/error.mdx/subagents.mdx line numbers shift by +1/+2/+4 because of edits elsewhere in those docs; these are covered by their own units.

## Open questions

- Decision 1 and 2 above (orchestrator/user).
- For the subagents and session-setup units: confirm the final line numbers of SUBAGENT-018/019 citations (subagents.mdx:380,384,429; error.mdx:62) and whether SUBAGENT-018 should also cite session-setup.mdx:498 (the matching close-side SHOULD at the target).
