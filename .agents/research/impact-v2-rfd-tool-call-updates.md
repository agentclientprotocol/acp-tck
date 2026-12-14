# Impact: tracked RFD `docs/rfds/v2/tool-call-updates.mdx` (v2)

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (target; base 3ea94133);
acp-tck working tree on `spec-update-6cfd016` (`src/tck/v2/requirements.py`, `src/tck/v2/protocol.py`,
`spec-tracker/maps/v2.toml`). Reference SDKs not consulted: every agent-side rule is stated in the draft docs/schema.
**Confidence:** high. The RFD is short, every agent rule maps to a draft-doc or schema statement, and a grep finds no
TCK citation of the RFD.

## Answer

- **Stage:** Preview at the target (`docs/docs.json:236`, under "Preview > v2"). It moved from Draft in this range.
  The only diff is the revision-history line `docs/rfds/v2/tool-call-updates.mdx:117` ("Moved to Preview with the
  other v2 RFDs"). The full-text audit below is the first one.
- **Rows/ledger entries citing this RFD: 0.** `grep -rn "tool-call-updates"` over `src/`, `spec-tracker/`, `tests/`,
  `docs/`, `README.md` and `cross-check/` returns nothing. No v2 row or ledger entry cites any `rfds/v2/*` page.
  **No stage label needs refreshing.**
- Counts:
  - **unchanged:** 5 agent rules, each stated by the draft docs/schema and covered by an existing row;
  - **not an agent rule:** 4 groups (client-side semantics). No row, no ledger entry;
  - **RFD-only, non-normative:** 1. I propose nothing; it is flagged as a minor decision below;
  - **citation-only / changed / removed / new / new non-requirement:** 0.
- **Decisions for the user:**
  1. (Minor) Should RFD:62 ("permission-specific prompt text should be carried by the request's `title`/`description`
     instead of `ToolCallUpdate.title`/`content`") get no entry (recommended), or a ledger entry? See R7.
  2. (Optional) Add the RFD as secondary context (`docs/rfds/v2/tool-call-updates.mdx:58 (Preview RFD)`) to
     `ACP-PATCH-208`, and `:45,88` to `ACP-ENUM-201`? Policy allows it but doesn't require it. My recommendation is
     no, because the docs fully state both rules.
- No docs/RFD conflicts. There are three refinements in which the docs say more than the RFD. Docs govern
  (Discrepancies).

## Per-rule classification

The "Docs/schema at target" column cites `docs/protocol/v2/draft/*` and `schema/v2/schema.unstable.json` @ 6cfd016a.

| # | RFD rule (agent side) | RFD line | Docs/schema at target (primary) | Covering row | Category |
|---|---|---|---|---|---|
| R1 | `toolCallId` is required on `tool_call_update` | 49 | `tool-calls.mdx:37-39` (required ParamField), `:156` ("All fields except `toolCallId` are optional in updates"); `#/$defs/ToolCallUpdate` `required: ["toolCallId"]` | `ACP-PATCH-204` (non-empty `toolCallId`), `ACP-PROMPT-002` (schema validation) | unchanged |
| R2 | `tool_call_content_chunk` requires `toolCallId` and exactly one `ToolCallContent` item | 70-71, 90 | `tool-calls.mdx:184-190`; `#/$defs/ToolCallContentChunk` `required: ["toolCallId","content"]`, `content` is a single `ToolCallContent` object | `ACP-PATCH-204`, `ACP-PROMPT-002` | unchanged |
| R3 | v2 has no `sessionUpdate: "tool_call"`. An agent must not send the v1 create variant | 45, 88 | `#/$defs/SessionUpdate` has no `tool_call` variant. Its `other` fallback accepts any string, and "Unknown values that do not begin with `_` are reserved for future ACP variants". `extensibility.mdx:239-242`: "Extensions **MUST NOT** define custom non-underscore values". `prompt-lifecycle.mdx:20-32` (update table lists only `tool_call_update`/`tool_call_content_chunk`) | `ACP-ENUM-201` (`sessionUpdate` discriminator site; `"tool_call"` is absent from `SESSION_UPDATE_KIND`, `src/tck/v2/protocol.py:81-110`, so it FAILs) | unchanged |
| R4 | Agents **SHOULD** include `title` the first time they report a `toolCallId` | 58 | `tool-calls.mdx:43-44`: "Agents **SHOULD** include the title the first time they report a `toolCallId`." | `ACP-PATCH-208` (ADVISORY) | unchanged. Same tier; the docs govern |
| R5 | Tool-call permissions use `subject.type: "tool_call"`, with the same `ToolCallUpdate` shape in `subject.toolCall` | 60 | `tool-calls.mdx:263-270, 274-277`; `#/$defs/RequestPermissionSubject`, `#/$defs/ToolCallPermissionSubject` (`toolCall` -> `ToolCallUpdate`, required) | `ACP-PERM-201` (schema validation of the whole request); consumed by `ACP-PATCH-208`/`-210` and `ACP-ENUM-201` (`subject.type`, `subject.toolCall` sites) | unchanged |
| R6 | Patch semantics: omitted = unchanged, `null` = clear, value = replace, arrays replaced whole, `[]`/`null` clear collections, new ID starts at protocol defaults | 50-55, 57 | `tool-calls.mdx:103-124`; `#/$defs/ToolCallUpdate` description and per-field descriptions | none (client interpretation). Used as the effective-state model by `ACP-PATCH-210`/`-212` | not an agent rule |
| R7 | Permission prompt text belongs in the request's `title`/`description`, "instead of `ToolCallUpdate.title` or `ToolCallUpdate.content`" | 62 | Docs describe the fields, not an agent duty: `tool-calls.mdx:250-260` ("This text is separate from any `toolCall` update and does not replace the tool-call title/content"). The request `title` is required (`#/$defs/RequestPermissionRequest/required`, already judged by `ACP-PERM-201`). The imperative "Put prompt copy in required `title`" appears only in `docs/protocol/v2/migration.mdx:1014`, which is outside the draft tree and so not citable | none | RFD-only, non-normative (lowercase proposal-voice "should", like "ACP v2 should remove…" at :45). I propose nothing. Read as a SHOULD it would be ADVISORY, and it is unobservable: a client cannot tell permission prompt text from a legitimate tool-call title. A ledger entry would therefore need the reason "unobservable", not a TCK choice |
| R8 | `_meta` on `tool_call_update` patches stored metadata by top-level key | 56 | `tool-calls.mdx:111-115`; `extensibility.mdx:109-156` | none (client-side; agent duties there are in the extensibility unit) | not an agent rule |
| R9 | Clients append chunk items, apply updates and chunks in receive order, and a `content` replacement wipes accumulated chunks | 72-76, 91 | `tool-calls.mdx:192-201` | none (client-side) | not an agent rule |
| R10 | Compatibility: no v1<->v2 conversion defined | 95 | n/a | none | not an agent rule |

## Test impact

None. No row text, tier, gate or citation changes because of this RFD. No tests, fixtures or CLI expectations
change.

## Discrepancies

None of these is a conflict. In each, the docs refine the RFD, and the TCK already follows the docs.

1. **`null` on a patch field.** The RFD says it "explicitly clears or unsets the field" (`rfds/v2/tool-call-updates.mdx:52`). The
   docs say `null` will "reset the field to its default" (`tool-calls.mdx:105`), and the schema agrees: `kind` `null` resets to
   `other`, `status` `null` resets to `pending` (`#/$defs/ToolCallUpdate/properties/kind|status`). For `status`/`kind`,
   "clear" means "reset to the default". `ACP-PATCH-210` already uses "`null` resets it to `pending`".
2. **`capabilities` patch field.** The RFD's patch-field list (`:50`) omits `capabilities`, which the docs
   (`tool-calls.mdx:109`) and the schema (`#/$defs/ToolCallUpdate/properties/capabilities`) include. The field comes
   from the cancellation/background-work design, so this is additive.
3. **Chunk details the RFD omits.** The docs add two chunk rules: a chunk for an unseen `toolCallId` creates the tool call with defaults, and a chunk's `_meta` is
   chunk-scoped (`tool-calls.mdx:199-201`). The RFD is silent on both, so this is additive. `ACP-PATCH-208` already treats a chunk-created tool call as missing the
   title SHOULD.

## Open questions / follow-ups (route elsewhere)

- **`SESSION_UPDATE_KIND` is out of date.** The set in `src/tck/v2/protocol.py:81-110` lacks `session_rewound`, which is a
  `SessionUpdate` variant in the target schema. It is not related to this RFD; it belongs to the re-vendor or
  session-rewind/prompt-lifecycle owner. As long as it is missing, `ACP-ENUM-201` would wrongly FAIL an agent that
  sends it.
- **Line drift in `ACP-PATCH-208`.** Its citation (`tool-calls.mdx:41-54,198-200,270-273`, base lines) needs
  re-mapping. That belongs to the `tool-calls.mdx` doc unit (`impact-v2-tool-calls.md`, which does not exist yet).
  At the target the title SHOULD is at `:43-44`, the name SHOULDs at `:50-52`, chunk creation at `:199-201`, and
  subject application at `:274-277`.
