# Impact: tracked RFD `docs/rfds/v2/session-resume-replay.mdx` for v2 (full audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, = checkout HEAD) vs `3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base): `docs/rfds/v2/session-resume-replay.mdx` (whole RFD and its diff), `docs/docs.json` (stage), `docs/protocol/v2/draft/session-setup.mdx:144-449` (the docs that absorb it), `schema/v2/schema.unstable.json` (`ReplayFrom`, `ResumeSessionRequest.replayFrom`, no `session/load`). acp-tck @ `spec-update-6cfd016`: `src/tck/v2/requirements.py` (ACP-RESUME-*), `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_session_capabilities.py`, `.agents/research/impact-v2-session-setup.md`. I did not consult the reference SDKs: the draft docs state every rule here with a keyword, so no runtime behaviour was left implicit.
**Confidence:** high. Every agent rule in the RFD maps to a draft-docs sentence that is the same or stricter, and a grep found no row or ledger entry that cites the RFD.

All `session-setup.mdx:N` citations are to `docs/protocol/v2/draft/session-setup.mdx` at the **target**. `RFD:N` means `docs/rfds/v2/session-resume-replay.mdx:N` at the target.

## Answer

- **Stage:** Preview at the target (`docs/docs.json` group "Preview" > "v2", the entry `rfds/v2/session-resume-replay`). It was Draft at the base. The diff has 3 changed lines:
  - `RFD:67`: the sentence "Full replay should rebuild ... rather than merge them into existing state solely by ID" was replaced with "A Client attaching to a session can rebuild its transcript from a full replay of the retained history. If that session is already active on the connection, sending `session/resume` does not mark the start of replay."
  - `RFD:116`: a revision-history line was added.
- **Rows and ledger entries citing this RFD: none.** I grepped `session-resume-replay` and `resume-replay` across `src/`, `spec-tracker/maps/`, `docs/`, `tests/` and `README.md`. `spec-diff-v2.md:74` agrees ("Cited by v2 rows/ledger today: no"). **There are no stage labels to refresh.**
- **Rules the RFD places on agents: 9.**
  - All 9 are also stated in the v2 draft docs or schema, so the docs govern and the tier cap does not apply.
  - 0 are stated only in the RFD.
  - 6 have covering rows. 3 are covered by existing ledger entries, or are permissions or informative text with nothing to judge.
- **Categories:** 9 unchanged (docs govern, existing coverage) / 0 citation-only / 0 changed / 0 removed / 0 new rows / 0 new ledger entries.
- **No decisions for the user from this unit.** The RFD says nothing about `usage_update`, `session_info_update`, `config_option_update` or `available_commands_update` before `replay_complete`, so it neither supports nor undermines the ACP-RESUME-220 decision in `impact-v2-session-setup.md` (decision 1). Its new sentence at `RFD:67` matches `session-setup.mdx:385`, which RESUME-218/220/223/225 already allow for.
- **One older gap, not caused by this range:** ACP-RESUME-002 says "omitted (or `null`)", but its test only sends an omitted `replayFrom`. See Open questions.

## Per-rule classification (all: unchanged; docs govern)

| # | RFD rule (agent side) | RFD cite | Docs/schema statement (governing) and tier | Covering row / ledger | Category |
|---|---|---|---|---|---|
| 1 | Omitted `replayFrom` and `replayFrom: null` are equivalent: the agent resumes without replaying history | RFD:38-39, 107 | `session-setup.mdx:181-182` "When `replayFrom` is omitted or `null`, the Agent **MUST NOT** replay the conversation history via `session/update` notifications before responding"; schema `ResumeSessionRequest.properties.replayFrom` ("Omitted and `null` are equivalent, and the Agent MUST NOT replay"). MUST, gate `capabilities.session` (`:146-147`) | ACP-RESUME-002 (omitted only, see OQ1); ACP-RESUME-219 probes both omitted and `null` for the absence of `replay_complete` | unchanged |
| 2 | `replayFrom: {"type":"start"}`: replay all retained history through `session/update` before responding | RFD:49-51 | `session-setup.mdx:214-216` "the Agent **MUST** replay all retained conversation history ... before responding"; schema same. MUST | ACP-RESUME-202 (history before the response), ACP-RESUME-218 (the `replay_complete` boundary) | unchanged |
| 3 | An unsupported cursor type **MUST** be rejected with `-32602`, never by substituting another cursor or resuming without replay | RFD:53-56 | `session-setup.mdx:218-221` (MUST / MUST NOT); schema `ReplayFrom/anyOf/1` description (MUST) | ACP-RESUME-207; ACP-RESUME-221 (nothing replayed after the rejection) | unchanged |
| 4 | Malformed cursors also result in `-32602` | RFD:56-57 | `session-setup.mdx:221-222` "Malformed `replayFrom` values also result in `-32602`" (no keyword in the docs); schema `ResumeSessionRequest.replayFrom` "Agents MUST reject ... malformed cursor values with `-32602`" | ACP-RESUME-208 (CAPABILITY; the schema MUST supports the tier) | unchanged |
| 5 | The agent need not retain every inserted user message, but a retained one keeps the ID returned on insertion (lowercase "must") | RFD:59-61 | `session-setup.mdx:240-243` (no retention duty); `:291-293` "A retained user message inserted by `session/prompt` **MUST** use the ID returned in that prompt response, including after reconnecting or restarting". MUST | ACP-RESUME-204 | unchanged |
| 6 | Replay uses the same updates as live delivery and may send current state instead of every update | RFD:63 | `session-setup.mdx:226-228` (a permission, no keyword) | none needed. Not a duty. ACP-RESUME-205 already accepts whole-entity replay | unchanged (permission) |
| 7 | When rebuilding an entity from chunks, the agent **MUST** first send that entity's update with the chunked field emptied, for message, session-directed message, tool-call content, terminal output and compaction summary chunks | RFD:65 | `session-setup.mdx:306-320` MUST, with a table of the same five families, the same ID, scoped to "from its beginning", plus the whole-content alternative at `:319-320` | ACP-RESUME-205 | unchanged (see D1) |
| 8 | Agents **SHOULD** preserve agent/thought message IDs, `toolCallId`, `terminalId` and `planId` across replay when possible | RFD:67 | `session-setup.mdx:296-298` SHOULD (adds `compactionId`) | ledger `v2.toml:483-485` ("Agents SHOULD preserve the IDs of the other replayed entities ...", not observable). ACP-RESUME-226 relies on it only to limit what it compares | unchanged (see D2) |
| 9 | Replay applies top-level `_meta` as a metadata patch and does not reset it. When the Client may already hold metadata, the agent removes stale keys with `null` or sends `_meta: null` first | RFD:96-99 | `session-setup.mdx:329-334` (no keyword) | ledger `v2.toml:488-490` and `:339-342` (not observable) | unchanged |

**Text with no agent duty:**
- **`RFD:67-69`:**
  - A Client can rebuild from a full replay. This is now `session-setup.mdx:299-300`.
  - Sending `session/resume` does not mark the start of replay when the session is already active. This is `session-setup.mdx:385`.
  - The primer does not reconcile entities delivered under other IDs. This is `session-setup.mdx:317-319`.
  - All three are client-side context. The second is the reason RESUME-218/220/223/225 judge "from the agent's first message naming the resumed session" and do not count a live `user_message` against an empty replay.
- **`RFD:71-73`:** cursors are inclusive. This is `session-setup.mdx:211-212` and the schema `ReplayFrom` description. It cannot be observed with `start`, the only defined cursor.
- **`RFD:35, 91-94`:** remove `session/load`, `LoadSessionRequest` and `LoadSessionResponse`, and add `replayFrom` with the variant `{type:"start"}`.
  - These describe the shape of the schema, not agent duties.
  - The target `schema/v2/schema.unstable.json` has 0 occurrences of `session/load`/`LoadSessionRequest`.
  - The schema has `ReplayFrom` with `start` and `other` (`anyOf/1`).
  - The v2 TCK never sends `session/load`, so there is no row or ledger entry to add.

**Stage-label refresh:** none. No v2 row or ledger entry cites `docs/rfds/v2/session-resume-replay.mdx`. I see no need to add it as a secondary citation. The docs state every rule, and `docs/requirements.md` says to cite the RFD only as secondary context.

## Test impact

None. No row text, tier, gate, citation, test, fixture or CLI expectation changes because of this unit.

## Discrepancies

- **D1 (wording, no conflict): scope of the chunk primer.**
  - `RFD:65`: "When the Agent rebuilds an entity from chunks, it **MUST** first send that entity's update with the chunked field emptied".
  - `session-setup.mdx:306-307` narrows this to "reconstructs an entity from its beginning using chunks" and requires "the same ID".
  - `:319-320` adds: "An update that carries the whole content can instead replace it under the replayed ID directly. The rule does not apply to an entity that the Agent replays without chunks."
  - The docs govern. ACP-RESUME-205 already follows them: it accepts `[]` or full content before chunks, and passes whole-entity replay vacuously.
- **D2 (docs superset): the SHOULD-preserve ID list.** `RFD:67` leaves out `compactionId`, and `session-setup.mdx:296` includes it. The docs govern, and the ledger entry `v2.toml:484` already lists `compactionId`.
- **D3 (keyword strength, no conflict):**
  - `RFD:61` says retained user messages "must" keep their ID, in lowercase.
  - `session-setup.mdx:292` makes it **MUST**.
  - `RFD:56-57` states the malformed-cursor `-32602` with no keyword. The schema `ResumeSessionRequest.replayFrom` description says MUST.
  - The existing CAPABILITY tiers of RESUME-204/208 match the docs and schema.
- **D4 (editorial): the revision history describes text that is not in the body.**
  - The 2026-11-17 entry (`RFD:117`) says the RFD now says what a resume without replay leaves out: current state and background items, and no resynchronization of other entities.
  - The target body has no such text. Only the docs carry it, at `session-setup.mdx:188-191`.
  - Nothing to do for the TCK. The docs rule is covered by ACP-RESUME-206/213/217 (session-setup unit).

## Open questions

- **OQ1 (older gap, not caused by this range): ACP-RESUME-002 and explicit `null`.**
  - The row text says "With `replayFrom` omitted (or `null`)".
  - `session-setup.mdx:181` and the schema make `null` equivalent to omitted under a MUST NOT.
  - But `test_resume_without_replay_from_replays_no_history` (`src/tck/v2/conformance/test_session_capabilities.py:211-238`) calls `resume_session` without `replay_from`, so only "omitted" is exercised. Only ACP-RESUME-219 probes `JSON_NULL` (`:846`), and only for the absence of `replay_complete`.
  - Options:
    - (a) Also run the RESUME-002 check with `replay_from=JSON_NULL`, as RESUME-219 does.
    - (b) Drop "(or `null`)" from the row text.
  - This is for the orchestrator to route. Option (a) is a small test change.
- **Adjacent units:**
  - `rfds/v2/session-replay-complete` owns the `replay_complete` rules that `RFD:67` links to.
  - `rfds/v2/prompt` (`#correlation-and-replay`, linked at `RFD:61`) owns the insertion-ID correlation that RESUME-204 also relies on.
  - `rfds/v2/meta-patches` owns rule 9's patch semantics.
  - None of them changes a conclusion here.
