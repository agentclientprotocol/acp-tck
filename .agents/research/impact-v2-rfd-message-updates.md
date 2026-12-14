# Impact: v2 tracked RFD `docs/rfds/v2/message-updates.mdx` (full audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`,
base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target `6cfd016aa671d049c7ae35a0354f09b68168050c` (= checkout HEAD,
not pulled): the RFD in full at target, its diff, `docs/docs.json`, `docs/protocol/v2/draft/prompt-lifecycle.mdx`,
`session-setup.mdx`, `extensibility.mdx` (Metadata patches), and `schema/v2/schema.unstable.json` (`UserMessage`,
`AgentMessage`, `AgentThought`, `ContentChunk`, `MessageId`, `PromptResponse`) at base and target. TCK on branch
`spec-update-6cfd016`: `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`. Sibling reports:
`impact-v2-prompt-lifecycle.md`, `impact-v2-session-setup.md`. Reference SDKs not needed: every agent rule here is stated
explicitly in the docs or schema.
**Confidence:** high. The RFD is short, every agent rule in it maps to an explicit doc MUST that a row or ledger entry
already covers, and the in-range diff changes no rule.

All RFD line numbers are `docs/rfds/v2/message-updates.mdx @ 6cfd016a`. Doc line numbers are `@ 6cfd016a`.

## Answer

- **Stage:** Preview at target (`docs/docs.json:225` group "Preview" > `:228` group "v2" > `:237`
  `rfds/v2/message-updates`). It was Draft at base. Label: `(Preview RFD)`.
- **What changed in range:** only the `_meta` example key (`"source"` -> `"com.example/source"`, RFD:123) and a
  revision-history line (RFD:171, "Moved to Preview with the other v2 RFDs"). No rule changed.
- **Rows/ledger entries citing this RFD:** **none.** A grep for `message-updates` and for `rfds/v2` across
  `src/tck/v2/`, `tests/`, `docs/` and `spec-tracker/maps/v2.toml` finds nothing. So there are no stage labels to
  refresh.
- **Agent rules in the RFD:** 6 groups (below). All 6 are **stated by the v2 draft docs or schema**, which govern.
  Each is already covered by an existing row or ledger entry: **unchanged**, 0 retier. **No RFD-only agent rule**, so
  the tier cap never applies. The only RFD-only MUST (RFD:147) binds v2->v1 adapters, not the agent under test.
- **Counts:** unchanged 6; citation-only 0 (citation remaps of the covering rows belong to the prompt-lifecycle and
  session-setup reports); changed 0; removed 0; new rows 0; new ledger entries 0.
- **Decisions for the user:** none required. One optional choice: add this RFD as secondary context to the covering
  rows (see "Optional secondary citations"). I recommend not adding it, because the docs state every rule in full.

## Agent rules in the RFD, classified

Every row below is **unchanged**. The docs govern, and no tier cap applies because the docs state the rule.

| # | RFD rule (RFD line) | v2 docs / schema statement (primary) | Covering row / ledger | Proposal |
|---|---|---|---|---|
| 1 | `messageId` is required on whole-message updates (RFD:48) and on chunks (RFD:144) | `prompt-lifecycle.mdx:588` "The Agent **MUST** include an opaque `messageId` on message updates and message chunks."; schema `UserMessage`/`AgentMessage`/`AgentThought` `required: ["messageId"]`, `ContentChunk` `required: ["messageId","content"]` | ACP-PATCH-201 (CAPABILITY `capabilities.session`) | nothing. The citation remap 567 -> 588 is in `impact-v2-prompt-lifecycle.md:154`. |
| 2 | Upserts are keyed by message type and `messageId`. IDs are unique per type, so the three types can share an ID (RFD:11, 44). | `prompt-lifecycle.mdx:68`; `:70` "The Agent **MUST NOT** reuse an ID for a different entity of the same type within a session."; schema `MessageId` description | ledger `spec-tracker/maps/v2.toml:207-209` (partly unobservable), with the observable cases in ACP-PATCH-203 and ACP-CANCEL-002 | nothing. RFD:44's "A field that refers to a message must also identify its type" is a schema-design rule for protocol authors (docs `:70` restate it as a fact about fields), so it places no agent behaviour. |
| 3 | Patch fields: `content` and `_meta` can be omitted, `null` or concrete. `content` replaces the whole array. `[]`/`null` clear it. `_meta` patches by key. A new ID starts with empty content (RFD:49-57). | `prompt-lifecycle.mdx:590, 592-600`; `extensibility.mdx:111-118`; schema `content` typed `["array","null"]`, `_meta` `["object","null"]` | Wire shape: ACP-PROMPT-002 (every turn `session/update` validates against the schema) and ACP-META-201 (`_meta` is an object or null). Application semantics bind Clients. | nothing. Rules that bind Clients do not go in the ledger (`docs/requirements.md:152`). |
| 4 | A chunk appends its single `content` item (RFD:64) | `prompt-lifecycle.mdx:590, 597`; schema `ContentChunk.content` is one `ContentBlock`, required | ACP-PROMPT-002 (shape); appending is Client-side | nothing |
| 5 | Live updates and chunks for an accepted user message use the `messageId` from the prompt response (RFD:66) | `prompt-lifecycle.mdx:371` "The Agent **MUST** also report the inserted user message through a `user_message` update ... or streamed `user_message_chunk` updates. All updates for that message **MUST** use the returned `messageId` and **MUST NOT** precede insertion." | ACP-PROMPT-203 (CAPABILITY `capabilities.session`) | nothing. The citation remap 362,1076 -> 371,1085 is in `impact-v2-prompt-lifecycle.md:113`. |
| 5b | A retained user message replays with the same ID. Retention is optional, and live-only messages, including locally handled commands, need not appear in history (RFD:66). | `prompt-lifecycle.mdx:405` "If the message is retained and replayed, the Agent **MUST** use the same ID."; `session-setup.mdx:240-243, 289-294` | ACP-RESUME-204 (absence from replay SKIPs) | nothing. The remaps are in `impact-v2-session-setup.md:74` and `impact-v2-prompt-lifecycle.md:148`. |
| 6 | When replay rebuilds a message from its beginning with chunks, the Agent first sends the matching `user_message`/`agent_message`/`agent_thought` with the same ID and `content: []`. A full-content update can replace the content directly instead (RFD:68). | `session-setup.mdx:306-320`: "When replay reconstructs an entity from its beginning using chunks, the Agent **MUST** first send that entity's update with the same ID and the chunked field emptied" (table `:308-314`: `content: []` for the three message types). `:319` "An update that carries the whole content can instead replace it under the replayed ID directly." | ACP-RESUME-205 (CAPABILITY `capabilities.session`) | nothing. The docs are broader than the RFD: they also cover `session_message`, tool calls, terminals and compactions. The remap 303-321 -> 302-320 is in `impact-v2-session-setup.md:75`. |

### Statements that place no testable agent requirement (no row, no ledger)

- **RFD:66** "clients must tolerate updates arriving before or after the response". This binds Clients. The docs
  state it at `prompt-lifecycle.mdx:371, 407`.
- **RFD:66** "No additional correlation field or metadata-only update is required for live streaming." This is a
  negative statement with no obligation.
- **RFD:117, 131-135, 155**: Agents may send metadata-only updates or pick the reporting style. These are pure MAYs
  (docs `prompt-lifecycle.mdx:594`). Pure MAYs do not go in the ledger.
- **RFD:72-125, 161-167**: the order in which updates and chunks are applied. These are Client rules (docs
  `prompt-lifecycle.mdx:592-602`, `session-setup.mdx:322-327`).
- **RFD:143-146**: implementation-plan steps for the spec authors.
- **RFD:147**: "Patch-only updates, `content: null`, `content: []`, and `_meta: null` cannot be represented by v1
  chunks and must not be silently dropped." This is the RFD's only rule that appears in no v2 doc. It binds a stateful
  v2->v1 adapter (an intermediary), not the agent under test, and the TCK cannot observe it: it would have to see the
  v2 traffic upstream of the adapter. Rules that bind intermediaries do not go in the ledger
  (`docs/requirements.md:152`). Nothing to add.

### Optional secondary citations (not recommended)

You could append `docs/rfds/v2/message-updates.mdx:48,144 (Preview RFD)` to ACP-PATCH-201,
`...:66 (Preview RFD)` to ACP-PROMPT-203 / ACP-RESUME-204, and `...:68 (Preview RFD)` to ACP-RESUME-205. This is not
needed: the docs state each rule in full, and the RFD's wording (lowercase "must", "explores") is weaker than the
docs.

## Test impact

None from this unit. No test, fixture, CLI expectation or registry text cites the RFD, and no rule changed. The
covering rows' doc-line remaps are already listed in the prompt-lifecycle and session-setup reports.

## Discrepancies

No conflict between the docs and the RFD that would change a row. Notes from the full audit:

1. **Seeding with `content: null` vs `content: []`.** RFD:54 and docs `prompt-lifecycle.mdx:596` say that `[]` and
   `null` both clear content. The replay-seed rule, however, names `content: []` in both the RFD (RFD:68) and the
   docs table (`session-setup.mdx:310`). ACP-RESUME-205 requires "a `content` array", so an agent that seeds a
   chunk-rebuilt message with `content: null` FAILs. That follows the docs' literal table. A Client would treat
   `null` the same way, though. No change proposed. This is for the session-setup owner, if the user wants it softened.
2. **The "keyed by type" wording.** RFD:11, 44, 72 and docs `prompt-lifecycle.mdx:70` key messages by type and
   `messageId`. Docs `prompt-lifecycle.mdx:590, 592` and `session-setup.mdx:302-303` say only "keyed by `messageId`".
   This is a wording gap inside the docs, which `:70` resolves. It does not affect the TCK: ACP-CANCEL-002 already
   compares per entity type.
3. **The RFD is tentative where the docs are normative.** RFD:66 says the Prompt Lifecycle RFD "explores" returning
   the `messageId` in the prompt response. The docs make it normative (`prompt-lifecycle.mdx:350, 371`). The docs
   govern. The Prompt Lifecycle RFD (`docs/rfds/v2/prompt.mdx`) is Preview.
4. **The docs add rules the RFD does not state.** These are not conflicts: updates **MUST NOT** precede insertion
   (`prompt-lifecycle.mdx:371`), a chunk's `_meta` applies to that chunk only (`:598-600`, schema
   `ContentChunk._meta`), and the replay-seed rule also covers non-message entities (`session-setup.mdx:308-314`).
5. **Schema in range.** `UserMessage`, `AgentMessage`, `AgentThought`, `ContentChunk` and `MessageId` changed only in
   description capitalisation ("agent" -> "Agent", "clients and agents" -> "Clients and Agents"). Their required
   fields and types are unchanged.

## Open questions

- None blocking. Discrepancy 1 (whether a `content: null` seed should pass ACP-RESUME-205) is optional and belongs to
  the session-setup researcher or the user.
- Linked RFD stages at target, for anyone citing them: `rfds/v2/prompt` and `rfds/v2/meta-patches` are Preview
  (`docs/docs.json:232, 243`). `rfds/message-id` is Completed (`docs/docs.json:267`).
