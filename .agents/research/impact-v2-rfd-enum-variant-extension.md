# Impact: v2 tracked RFD `docs/rfds/v2/enum-variant-extension.mdx` (full first audit), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target = checkout HEAD),
base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`; acp-tck working tree on `spec-update-6cfd016`
(`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`). Reference SDKs not consulted: every agent-side rule in
the RFD is also stated in the v2 draft docs, so nothing rests on implicit runtime behaviour.
**Confidence:** high. The RFD is short. Each rule maps one-to-one onto a sentence in `extensibility.mdx` or a
feature doc, and a repo-wide grep shows that nothing in the TCK cites the RFD.

## Answer

**Stage:** **Preview** at the target. In `docs/docs.json`, the "Preview" group is at `:225`, its "v2" subgroup at
`:228`, and the entry at `:233`. It was Draft at the base.

**Diff in range:** two hunks. One rewords the v1-conversion bullet (`:67`). The other replaces the one-line
revision history with five dated entries (`:96-100`). The dated entries record three changes. The 2026-07-01 and
2026-10-26 changes are already in the base body text (`:41`, `:43`). The 2026-11-19 change is the `:67` rewording.

**Citations to refresh:** none. `grep -rn enum-variant` over the repo, excluding `.agents/`, `.venv` and `.git`,
finds no hit in `src/`, `tests/`, `spec-tracker/`, `docs/` or `README.md`. No v2 row or ledger entry cites this RFD,
so there is no stage label to change to `(Preview RFD)`. This matches the inventory (`spec-diff-v2.md:67`, "Cited
by v2 rows/ledger today: no").

**Counts.** These are the RFD's rules that bind agents, plus its rules for SDKs and schema authors, which are listed
for completeness.

| Category | Count | Items |
| --- | --- | --- |
| unchanged (docs state it; covered by a row or ledger entry) | 9 | R1-R7, R9, R10 |
| unchanged (docs state the instances; the general RFD sentence adds no rule) | 1 | R8 |
| citation-only change | 0 | |
| changed text/tier/gate | 0 | R12's wording changed, but it maps to no row |
| removed | 0 | |
| new | 0 | |
| new deliberate non-requirement | 0 | R12 could optionally get a ledger entry (D1) |
| not agent rules (SDK, schema-authoring or descriptive; no entry) | 2 | R11, R12 |

**The tier cap never applies.** Every agent-binding MUST or SHOULD in the RFD is restated in the v2 draft docs, so
the docs govern tier and text. No existing row needs a retier, and the RFD adds no observable site or behaviour
beyond what the docs and rows already cover.

**Decisions for the user:** only D1, which is optional.

- **D1.** Should R12, the RFD-only lowercase "should" that code mapping v2 values to v1 must fail on lossy unknowns,
  get a ledger entry? Recommendation: **no**. It binds conversion code inside an SDK or proxy and has no wire form
  a client could observe, and `docs/requirements.md` keeps the ledger to agent wire rules.

Optional citation enrichment (not required): when the RFD is useful context, the rows that rest on the docs' enum
rule could add `docs/rfds/v2/enum-variant-extension.mdx:31-39 (Preview RFD)` as a secondary citation. Those rows are
ACP-ENUM-201, ACP-ENUM-203, ACP-AUTH-008, ACP-STATE-203 and ACP-SUBAGENT-206. Recommendation: do not add it. The
docs carry the rule in full, and every extra RFD cite becomes another stage label to maintain.

## Rule-by-rule audit

All RFD line numbers below are at the target. "Docs" means `docs/protocol/v2/draft/` at the target.

### Unchanged: stated in the docs and covered

| # | RFD rule (target cite) | Docs statement (governs) | Covering row / ledger | Note |
| --- | --- | --- | --- | --- |
| R1 | `_` values are reserved for extensions; non-`_` values are reserved for ACP, including future variants (`:11`, `:33-35`) | `extensibility.mdx:238-241` | Basis of ACP-ENUM-201, ACP-AUTH-008, ACP-STATE-203 and ACP-SUBAGENT-206 | Descriptive. No row of its own. |
| R2 | "Extensions MUST NOT define custom non-underscore values." (`:36`) | `extensibility.mdx:242` "Extensions **MUST NOT** define custom non-underscore values." The schema `other` branches say the same, e.g. `$defs/SessionUpdate` (last `anyOf` entry) and `$defs/PermissionOptionKind` | ACP-ENUM-201 (CAPABILITY `capabilities.session`), ACP-AUTH-008 (CAPABILITY `capabilities.auth.status`), ACP-STATE-203 and ACP-SUBAGENT-206 (`stopReason`) | Docs MUST, so the cap does not apply. Tiers and gates unchanged. The RFD names no site that the rows miss. The open-site coverage gap (content-block `type`, `Role`, `IconTheme`) is `impact-v2-content.md` N1 and is not caused by this RFD. |
| R3 | "Implementations MUST NOT treat an unknown non-underscore value as a custom extension." (`:37`) | `extensibility.mdx:243` | Ledger `v2.toml:303-306` (`extensibility.mdx:160,243`, not observable) | Ledger statement and reason still accurate. |
| R4 | "Implementations SHOULD preserve unknown values when storing, replaying, proxying, or forwarding protocol data." (`:38`), and tagged-union payloads (`:43`) | `extensibility.mdx:252` "implementations **SHOULD** preserve unknown values and any raw tagged-union payloads" | Ledger `v2.toml:323-326` (`extensibility.mdx:252`) | Unchanged. The ledger reason still holds at the target: agent-received baseline unions must reject, and the other open unions arrive in responses. |
| R5 | "Implementations that cannot act on an unknown value SHOULD degrade gracefully according to the field's semantics." (`:39`). Parsers and validators "should not fail solely because a value is unknown" (`:72`) | `extensibility.mdx:54-55` "Receivers **MUST** accept unknown fields and genuinely unknown discriminator values where their schema permits them". `:66-68` "Otherwise, it degrades gracefully as the field documents" (no keyword). `:252` display SHOULD (client-side) | ACP-ENUM-203 (CAPABILITY `capabilities.session`, cites `:54-58,240,252`) | The docs are stronger (MUST accept) and govern. The display half is client-side. |
| R6 | Scope: no `_` rule for JSON-RPC `"2.0"`, numeric error codes, user-supplied elicitation `enum`/`oneOf` values, or request-core discriminators. Elicitation `format` may be open (`:41`) | `extensibility.mdx:245-250` gives the closed list: `ElicitationSchema.type`, embedded resource contents, select options, elicitation scope. The schema matches: `$defs/StringFormat` has an `other` branch, and `$defs/ErrorCode` has an integer "Other" branch outside the string `_` rule | ACP-ENUM-204 (ADVISORY, embedded resource closed). ACP-ENUM-201 scans only open string sites | The RFD and the docs list different examples but do not conflict (see Discrepancies). |
| R7 | For open unions that are core to a request: "a receiver that cannot fulfill a request without understanding the variant rejects it with `-32602`" (`:43`) | `extensibility.mdx:65-66` "the receiver **MUST** reject it with `-32602` (Invalid params)". `session-setup.mdx:637` (unsupported MCP transport -> `-32602`), `:645` (custom transport types **MUST** begin with `_`; that rule binds the client, which sends `McpServer`) | ACP-PROMPT-211 (unknown `ContentBlock` type), ACP-MCP-203 (unsupported transport, including `_tck_unsupported_transport`) | The RFD has no keyword here ("rejects"). The docs MUST governs. Both rows are CAPABILITY `capabilities.session`, unchanged. |
| R9 | "Permission outcomes can be opened when unknown outcomes are handled conservatively and never treated as approval." (`:43`, revision `:99`) | `tool-calls.mdx:353-354` "If no option matches, or the Agent does not understand the selected kind or the outcome, it **MUST NOT** treat the response as approval." Also `schema.mdx:9145` | ACP-PERM-204 (behaviour), ACP-ENUM-203 (survival) | ACP-PERM-204 cites `tool-calls.mdx:348-349` at the base. Its line remap belongs to the tool-calls unit, and at the target the sentence is `:353-354`. |
| R10 | "Raw tagged-union fallbacks must not hide malformed known variants. If a known discriminator is present but its payload is invalid, deserialization must still fail." (`:63`) | `extensibility.mdx:60-63` and `:162` "A malformed value for a known discriminator **MUST NOT** be treated as an unknown variant." | Receiver side: ledger `v2.toml:298-301` (`:60-63,162`, not observable). Sender side: schema validation, through the ACP-SCHEMA-001 reference in that ledger reason | Verified at the target: each tagged-union `other` branch has a `not: {anyOf: [...known discriminators...]}` clause. For example, `$defs/SessionUpdate`'s last `anyOf` entry excludes `user_message_chunk`, `user_message`, and so on. A malformed known variant therefore fails schema validation instead of matching the fallback. The ledger reason still holds. |

R13 has been merged into R2/R1: "use `_`-prefixed values such as `_com.example/feature`" (`:51`) is the naming
convention at `extensibility.mdx:262` (SHOULD, `:105`). It is covered by ledger `v2.toml:313-316`
(`:105,262`, not observable). Unchanged.

### Unchanged: docs state the instances, and the general RFD sentence adds no rule

- **R8.** "An unknown variant in a response, such as an elicitation action, falls back to the most conservative
  known behavior." (`:43`, revision `:98`)
  - The general sentence has no RFC keyword. In context it tells spec authors how to design an opened response
    union.
  - The docs state the concrete instances that bind agents:
    - `elicitation.mdx:247`: "Agents **MUST** handle an unknown action as `cancel`." This is ledger `v2.toml:455-458`,
      "Deferred". At the base the entry cites `elicitation.mdx:197`, and the remap belongs to the elicitation unit.
    - `tool-calls.mdx:353-354` (R9): ACP-PERM-204.
  - If treated as an RFD-only rule it would be at most ADVISORY with no keyword. Every open union an agent receives
    in a response already has a docs rule, so a general row would duplicate those rows.
  - Proposal: nothing.

### Not agent rules (no row, no ledger entry)

- **R11.** These bullets bind the schema crate, SDKs or spec authors, not the wire behaviour of an agent:
  - `:61` string enums carry a fallback variant;
  - `:62` notification and display unions may carry a raw fallback;
  - `:64` untagged unions get a raw fallback only with a reliable discriminator;
  - `:65` core control-flow discriminators may stay closed;
  - `:66` "SDKs should expose fallback variants";
  - `:68` v1 schemas unchanged;
  - `:70` the Rust doc comment documents the rule.

  The schema the TCK vendors already reflects them.
- **R12** (changed in range). Base: "Conversion from v2 to v1 should fail when an unknown v2 value cannot be
  represented in v1 without data loss." Target `:67`: "The schema crate does not convert between versions. Code
  that maps a v2 value to v1 should fail when an unknown v2 value cannot be represented in v1 without data loss."
  - The rule is RFD-only and uses a lowercase "should".
  - It binds version-mapping code (an SDK or a proxy bridging versions).
  - Nothing reaches a client: a TCK connection negotiates one version and cannot see an agent's internal mapping
    or what that mapping dropped.
  - The rewording only moves the duty from the schema crate to "code that maps", so it has no TCK impact.
  - Recommendation (D1): no ledger entry. If the user wants one anyway, use:
    - statement: "Code that maps a v2 value to v1 should fail when an unknown v2 value cannot be represented in v1
      without data loss."
    - citation: `docs/rfds/v2/enum-variant-extension.mdx:67 (Preview RFD)`
    - reason: "Not observable: concerns internal version-mapping code; a connection negotiates a single version."

Also descriptive, with no rule: `:13`, `:19-25` (status quo), `:49-53` (shiny future: capabilities still gate
behaviour, which matches `extensibility.mdx:21-27`), and the FAQ `:78-92`, which restates `:36-39` with lowercase
"should".

## Test impact

None. No row, test, fixture, CLI expectation or ledger entry changes because of this RFD. There is no stage label
to refresh because nothing cites the RFD.

## Discrepancies

These are different framings, not conflicts. The docs govern in every case.

- **Closed-site lists differ.**
  - RFD `:41` excludes `"2.0"`, numeric error codes, user-supplied elicitation `enum`/`oneOf` values, and
    request-core discriminators.
  - Docs `extensibility.mdx:245-250` list the four closed sites instead: `ElicitationSchema.type`, embedded
    resource contents, select options, elicitation scope.
  - The RFD's revision history (`:98`) says "schema-shape discriminators can be opened". In the schema at the
    target, `$defs/ElicitationPropertySchema` (the per-property `type`) is open and `ElicitationSchema.type` is
    closed. That is consistent: these are different fields.
  - Nothing in a row depends on the RFD's list.
- **Transport selector.**
  - RFD `:43`: "can stay closed or be opened".
  - The docs open `McpServer.type` (`session-setup.mdx:645`) and require `-32602` for unsupported transports
    (`:637`). That is consistent with the RFD's "if open" branch.
- **Keyword strength.**
  - RFD `:39` and `:72`: graceful degradation is a SHOULD, and validators "should not fail" on unknown values.
  - Docs `extensibility.mdx:54`: "Receivers **MUST** accept … genuinely unknown discriminator values where their
    schema permits them".
  - The docs MUST governs, and ACP-ENUM-203 already follows it.

## Open questions

- **Elicitation as an emitted open-enum site (not this unit).** `ElicitationPropertySchema` and
  `StringFormat` are open-enum sites the agent emits in `elicitation/create`. ACP-ENUM-201 does not scan them, which
  is consistent with elicitation being Deferred in the ledger. The elicitation unit owns any change.
- **Line remaps owned by other units.** At the target:
  - ACP-PERM-204's `tool-calls.mdx:348-349` is now `:353-354`;
  - the elicitation ledger's `elicitation.mdx:197` is now `:247`.

  These belong to the tool-calls and elicitation units, or to `spec-impact --fix`. They are recorded here only
  because R8 and R9 rely on them.
