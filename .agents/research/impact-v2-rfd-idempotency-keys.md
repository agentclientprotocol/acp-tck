# Impact: tracked RFD `docs/rfds/v2/idempotency-keys.mdx` (v2), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (target; base
3ea94133bb4e7cfdb1105df75660ff83e66acf62): `docs/rfds/v2/idempotency-keys.mdx` (whole file),
`docs/protocol/v2/draft/{prompt-lifecycle,overview,session-setup,transports,session-delete,initialization,error}.mdx`,
`schema/v2/schema.unstable.json` (`IdempotencyKey`, `PromptRequest.idempotencyKey`), `docs/docs.json`. TCK:
`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_idempotency.py`.
Reference SDKs not consulted: every agent rule in the RFD is stated in the docs, so no runtime question is open.
**Confidence:** high. Every agent rule maps 1:1 onto a docs sentence. Nothing in the TCK cites the RFD.

## Answer

- **Stage:** Preview at the target. `docs/docs.json:226-246` puts `rfds/v2/idempotency-keys` in the "Preview" group,
  nested under "v2". Its revision history says "2026-11-20: Moved to Preview with the other v2 RFDs"
  (`idempotency-keys.mdx:351`). This is the first full audit.
- **Rows or ledger entries that cite this RFD: 0.** `rg "idempotency-keys"` over `src/`, `spec-tracker/`, `docs/`,
  `tests/` and `README.md` finds nothing, so no `(Preview RFD)` stage labels need refreshing.
- **RFD-only agent rules: 0.** Every rule the RFD places on agents is also stated in the v2 draft docs (mostly
  `prompt-lifecycle.mdx:458-494`) and, for the core MUSTs, in the schema. Docs take precedence and the tier cap does
  not apply. The tiers stay as the docs give them.
- Counts for this unit:
  - unchanged: 9 rules, each covered by a row (ACP-PROMPT-212..219);
  - citation-only: these are the same row and ledger re-maps the prompt-lifecycle unit already proposed. I agree with
    all of them and propose none of my own;
  - changed: 1 ledger statement (the UUIDv5 example; already proposed by the prompt-lifecycle unit, confirmed here);
  - removed: 0 agent rules. Two base-RFD sentences are gone, a client SHOULD and a redundant agent sentence (see
    "Removed");
  - new rows: 0;
  - new ledger entries: 0.
- **Optional:** add `docs/rfds/v2/idempotency-keys.mdx:124 (Preview RFD)` as a secondary citation on ACP-PROMPT-218,
  because only the RFD states the link that row's SKIP logic relies on (see below).
- **User decisions:** none required. Two optional choices (O1, O2), and two follow-ups that belong to other units or
  to TCK docs (see Open questions).

## Per-rule audit (RFD rule -> docs -> covering row/ledger)

All docs lines are at the target, in `docs/protocol/v2/draft/prompt-lifecycle.mdx` unless another file is named.

| # | RFD rule (line) | Docs statement (primary) | Tier from docs | Covered by | Category |
|---|---|---|---|---|---|
| 1 | Agents that advertise `capabilities.session` **MUST** support the key, with no separate capability (RFD:18,94) | :458 "Agents that advertise `capabilities.session` **MUST** support the key. There is no separate capability."; schema `PromptRequest.idempotencyKey` "Agents that advertise `capabilities.session` MUST support the key." | CAPABILITY `capabilities.session` | ACP-PROMPT-212 | unchanged (citation re-map per prompt-lifecycle unit: 458,470-471,474,476,484-485) |
| 2 | Omitted and `null` are equivalent and mean no key (RFD:95) | :459, :342; schema `anyOf [IdempotencyKey, null]` | (receiver equivalence) | none specific; generic ledger `v2.toml:355-358` (overview.mdx:239) says equivalence "is checked field by field" | unchanged; see O1 |
| 3 | A key that is present but not a string of 1-255 chars **MUST** be rejected with `-32602` and **MUST NOT** be treated as omitted (RFD:96) | :460; schema `$defs/IdempotencyKey` (`minLength` 1, `maxLength` 255) | CAPABILITY `capabilities.session` | ACP-PROMPT-213 | unchanged (342,460) |
| 4 | Lookup table: an unknown key is handled as usual and recorded on insertion; a recorded insertion gets no new insertion and returns its `messageId`; a pending, not-yet-inserted prompt is not held twice and both requests are answered together with the same outcome (RFD:106-110) | :466-472 | CAPABILITY | 212 (rows 1-2 of the table), ACP-PROMPT-215 (row 3) | unchanged |
| 5 | A recognized insertion returns the original `messageId` without inserting again or starting a second round of work; whether unfinished work continues is up to the agent (RFD:112) | :474 | (no keyword) | 212 (no insertion); ledger `v2.toml:212-214` (second round of work, not decidable) | unchanged |
| 6 | Errors leave the key unused (RFD:113) | :475 | CAPABILITY | ACP-PROMPT-219 | unchanged |
| 7 | Reused key: the agent **MUST NOT** insert a second message; it answers as for a retry or with `-32602`; after a `-32602` the key stays recorded (RFD:114) | :476 | CAPABILITY | ACP-PROMPT-214 | unchanged |
| 8 | Cancelling: an agent that honors `$/cancel_request` for a pending keyed request withdraws a not-yet-inserted prompt and answers every pending request for the key with `-32800` (RFD:115) | :477, :424 | conditional on optional behaviour | ledger `v2.toml:216-219` (Deferred) | unchanged |
| 9 | Keys stay private: not echoed in updates, `session/list`, replay (RFD:116) | :478 (no RFC keyword) | ADVISORY | ACP-PROMPT-216 | unchanged |
| 10 | A key is scoped to the session; the same key in another session, including a fork, is unrelated (RFD:120) | :480; schema `IdempotencyKey` "scoped to the session named by the request's `sessionId`" | CAPABILITY | ACP-PROMPT-217 (another `session/new` session; fork variant not exercised) | unchanged; see O2 |
| 11 | Retained message: the agent **MUST** recognize the key while it retains the message, across connections and restarts (RFD:124) | :484; schema `PromptRequest.idempotencyKey` "including across connections and Agent restarts" | CAPABILITY | ACP-PROMPT-218 | unchanged (484,486,490); optional secondary citation, see below |
| 12 | Live-only message: the agent **MUST** recognize the key while the session stays active on a connection, and **MAY** forget it afterwards (RFD:125) | :485; schema (same description) | CAPABILITY | ledger `v2.toml:221-224` (Unsafe) | unchanged (citation 466 -> 485) |
| 13 | Once retention ends the agent **MAY** forget the key; a forgotten key is a new submission (RFD:126) | :486; overview.mdx:288; session-setup.mdx:57 | pure MAY | nothing (`docs/requirements.md:152`) | unchanged |
| 14 | Agents **SHOULD** store the key in the same step as the message, for example by deriving the message ID from the key with a one-way function such as UUIDv5 (RFD:128) | :488 | ADVISORY (ledgered) | ledger `v2.toml:226-229` | **changed statement** (example text); see below |
| 15 | Proxies and conductors forward the key unchanged (RFD:130, :199) | :494; overview.mdx:301 | intermediary rule | nothing (`docs/requirements.md:152`: intermediary rules are not ledgered) | unchanged |
| 16 | When a connection ends, the agent may insert or discard a held prompt (RFD:219; revision history :356) | session-setup.mdx:57 "it **MAY** insert or discard the prompts it was holding" | pure MAY | nothing | unchanged (owned by session-setup) |
| 17 | Every method has a retry class (RFD:59-70, audit :173-217) | overview.mdx:267-320 "Retrying requests" | per overview unit | overview unit (`impact-v2-overview.md`, D3 and ledger L1/L2) | not this unit's to classify; discrepancies listed below |
| 18 | Where the record lives, per transport (RFD:156-159) | none (design guidance, no keyword) | — | nothing: explanatory text, not a rule | — |

Client-side rules in the RFD (generate the key, SHOULD use a UUID, SHOULD NOT derive it from content, one key per
submission, MUST NOT reuse a key with a different prompt, SHOULD NOT auto-resend, call `initialize`/`session/resume`
before retrying: RFD:97-100,130; docs :461-464,490-492) bind the client. They get neither a row nor a ledger entry
(`docs/requirements.md:152`). The TCK, acting as the client, already follows the UUID SHOULD: `_new_key()` returns
`uuid.uuid4()` (`test_idempotency.py:45-46`). It breaks the different-prompt MUST NOT on purpose, and ACP-PROMPT-214's
text already says so.

### Changed ledger statement (confirms `impact-v2-prompt-lifecycle.md` A.5)

`spec-tracker/maps/v2.toml:226-229`. The citation moves from `prompt-lifecycle.mdx:469` to `:488`.
- Old: "Agents SHOULD store the idempotency key in the same step as the message, for example as part of the
  message's ID."
- New: "Agents SHOULD store the idempotency key in the same step as the message, for example by deriving the
  message's ID from the key with a one-way function such as UUIDv5."
- Deciding sentence (:488): "Agents **SHOULD** store the key in the same step as the message, for example by deriving
  the message's ID from the key with a one-way function such as UUIDv5." The RFD's revision history gives the reason:
  "'As part of the message's ID' could be read as putting the key in an ID that the Agent sends back" (RFD:352). The
  reason stays the same and does not rest on a TCK choice. Optionally append the RFD as secondary context:
  `docs/rfds/v2/idempotency-keys.mdx:128 (Preview RFD)`.

### Optional secondary citation on ACP-PROMPT-218

ACP-PROMPT-218 SKIPs "when the fresh process cannot resume the session or its replay does not carry M". It thus
treats "M is replayed" as proof that the agent retains M. The docs give retention only abstractly (:484 "for as long
as it retains the message"); :405 says a retained and replayed message keeps its ID. The RFD states the link
outright: "if the Agent would still replay the message, it still recognizes the key" (RFD:124). That sentence is not
in the docs, so it is secondary context only. It supports the row's SKIP logic and creates no new rule. Proposed
addition to the citation: `docs/rfds/v2/idempotency-keys.mdx:124 (Preview RFD)`.

### Removed (base RFD text gone at the target; no TCK effect)

- Base: "The Agent recognizes it on any connection where the session is active." This line was removed from both the
  RFD and the docs (base prompt-lifecycle :471). The across-connection obligation survives at :484 ("This holds
  across connections and Agent restarts") and in the schema, so ACP-PROMPT-218 is unaffected. This agrees with the
  prompt-lifecycle unit.
- Base: "Clients **SHOULD** resend a pending prompt as soon as they have resumed the session", plus the
  long-held-prompt SHOULD. The target replaces them with the opposite client SHOULD NOT (RFD:130; docs :492). These are
  client rules, so nothing in the TCK changes.
- Base schema sentence: "The Agent inserts at most one user message for a key in a session". Replaced by "A retry of a
  recorded insertion returns the original `messageId` without inserting another message", plus the retention MUSTs
  (`PromptRequest.idempotencyKey` description). ACP-PROMPT-212's text never claimed "at most once" for all time, so
  it needs no change.

## Test impact

- **No new tests or fixtures** from this unit.
- Citation strings in docstrings and messages need the prompt-lifecycle line re-map. This belongs to the
  prompt-lifecycle unit and is listed here so it is not missed:
  - `src/tck/v2/conformance/test_idempotency.py:3` ("prompt-lifecycle.mdx:330-333,417-473");
  - `test_idempotency.py:50,56` (":439");
  - `tests/fixtures/agents/v2/_base.py:73` ("prompt-lifecycle.mdx:439-473").
- If O1 is taken: one extra probe in `test_idempotency.py` (a `null` key is accepted and inserted), bound to
  ACP-PROMPT-212 or a new id. Conforming fixtures already treat `null` as no key (`_base.py:1201` reads
  `params.get("idempotencyKey")`); a defect fixture would be needed.
- If O2 is taken: a fork variant of ACP-PROMPT-217, gated on `capabilities.session.fork`.
- CLI expectations (`tests/v2/cli/prompt_turn/test_idempotency.py`) do not change unless O1 or O2 adds a row.

## Discrepancies

Docs govern in every case below. None changes a row of this unit.

1. **`session/delete` retry.** The RFD's audit says "Succeeds. Deleting a missing session already succeeds"
   (RFD:186). The docs say "Succeeds. A Client treats `-32002` as a successful delete" (overview.mdx:292), and
   session-delete.mdx:91-92 makes success a **SHOULD** and has the client accept `-32002`. The RFD reads as
   unconditional; the docs allow `-32002`. This belongs to the session-delete and overview units.
2. **`auth/logout` retry.** The RFD says "Ends an authenticated state that has already ended" (RFD:192). The docs say
   "Succeeds when the authenticated state has already ended" (overview.mdx:284). The docs are more specific. This
   belongs to the overview and authentication units.
3. **`session/new` retry.** The RFD says the unseen session "stays active until the connection ends" (RFD:182). The
   docs drop that and say the agent "can discard a session that was never prompted" (overview.mdx:286 ->
   session-setup.mdx:48). Not a conflict, since the docs are the narrower statement.
4. **Method coverage.** The RFD's audit has no `session/rewind` row. The docs have one (overview.mdx:296, which cites
   a Draft RFD). The overview unit already raises this (its Q2 and Deferred L3).
5. **RFD-only gloss.** RFD:124 ("if the Agent would still replay the message, it still recognizes the key") is not in
   the docs. Not a conflict; see the optional citation on ACP-PROMPT-218.
6. Cosmetic: the RFD links `/protocol/v2/overview#retrying-requests` (RFD:278), not the `draft` path. It labels
   `mcp/message` "Out of scope, defined by MCP"; the docs say "Defined by MCP".

## Open questions

- **O1 (optional, owned by the prompt-lifecycle unit):** `idempotencyKey: null` is "equivalent" to omitting it
  (:459) and is admitted by the schema. No row checks that an agent accepts `null`. The generic ledger entry
  (`v2.toml:355-358`) says receiver-side equivalence "is checked field by field", yet this field has no such check.
  This was a gap before this update and the text is unchanged. Choose between a probe (CAPABILITY
  `capabilities.session`) and leaving it to that generic entry.
- **O2 (optional, owned by the prompt-lifecycle unit):** the fork clause of key scoping (:480, RFD:120, unchanged
  text) is not exercised; ACP-PROMPT-217 uses a second `session/new` session. It could become a fork variant of 217,
  gated on `capabilities.session.fork`.
- **TCK docs follow-up (orchestrator):** `docs/requirements.md:135` and `docs/spec-updates.md:43` describe
  `rfds/v2/*` as nested in "Draft > v2". At the target they sit under "Preview > v2" (`docs/docs.json:226-246`).
  Both pages need updating in the spec-update change.
- The retry-class table (overview.mdx:267-320) is the overview unit's, and its candidate rows (D3) are not
  re-derived here.
