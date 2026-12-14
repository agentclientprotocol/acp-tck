# Impact: tracked RFD `docs/rfds/v2/plan-variants.mdx` (v2)

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (target; base
3ea94133bb4e7cfdb1105df75660ff83e66acf62); acp-tck working tree on `spec-update-6cfd016`
(`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `src/tck/v2/open_enums.py`,
`src/tck/v2/protocol.py`, `src/tck/v2/conformance/test_patches.py`). SDKs not consulted (no
implicit runtime behaviour involved).
**Confidence:** high. The RFD is short, and every agent-side rule it states is also in the v2
draft docs and schema.

## Answer

- **Stage:** Draft -> **Preview** at the target (`docs/docs.json:225` "Preview" > `:228` "v2" >
  `:235` `rfds/v2/plan-variants`; at the base it was under "Draft" `docs/docs.json:200`). This is the
  first full audit.
- **Change in range:** only editorial and historical rewording. The body now says in the past tense that
  the RFD *introduced* `plan_update`/`items`, and that Plan Operations (now Completed) later added
  `markdown` and `plan_removed` to the v2 baseline. All mentions of `unstable_plan_operations` are gone.
  Two revision-history lines were added (`:96-97`). No rule was added, removed or retiered.
- **Counts:** unchanged 4 (all covered by docs-cited rows); citation-only change 0 for rows that
  cite this RFD; changed 0; removed 0; new 0; new deliberate non-requirements 0. Two RFD items
  place no obligation on agents (client/schema-only), so they need no row or ledger entry.
- **Rows/ledger citing this RFD:** **none**. No v2 row or ledger entry cites
  `rfds/v2/plan-variants` (grep of `src/tck/v2/requirements.py` and `spec-tracker/maps/v2.toml`
  for `plan-variants` and `rfds/v2` returns nothing), so there are no `(Preview RFD)` stage labels to
  refresh.
- **Tier cap:** does not apply. Every agent rule is also stated in the draft docs/schema, which govern.
- **Decisions for the user:** none required. Optional: add
  `docs/rfds/v2/plan-variants.mdx:57 (Preview RFD)` to ACP-PATCH-205 as secondary context. This is
  not needed because docs take precedence.

## Rules the RFD places on agents

| # | RFD rule (target line) | Stated in v2 draft docs/schema? | Covering row | Classification |
|---|---|---|---|---|
| 1 | v2 drops `sessionUpdate: "plan"` and uses `plan_update` (`plan-variants.mdx:53-54`, `:82`, and `:100`: "Like other removed v1 variants, it is treated as an unknown v2 update.") | Yes. `docs/protocol/v2/draft/agent-plan.mdx:10,27,164`. Schema `SessionUpdate` has no `plan` branch, only `plan_update`/`plan_removed` plus the `other` fallback (`schema/v2/schema.unstable.json#/$defs/SessionUpdate`). `docs/protocol/v2/migration.mdx:81,747` says "`plan` Replaced by `plan_update` with a `planId` and a `type` discriminator". | **ACP-ENUM-201** (CAPABILITY, `capabilities.session`): `sessionUpdate` is checked against `SESSION_UPDATE_KIND` (`src/tck/v2/protocol.py:81-109`, which has no `plan`) in `src/tck/v2/open_enums.py:51-55`. A v2 agent emitting v1 `plan` is an unknown non-underscore value and FAILs. Docs rule: `docs/protocol/v2/draft/extensibility.mdx` "Enum and tagged-union variants", "Extensions **MUST NOT** define custom non-underscore values." ACP-PROMPT-002's schema validation cannot catch it, because the `other` branch accepts any string. | unchanged |
| 2 | `plan.type: "items"` is the baseline variant (`:55`, shape at `:15-26`) | Yes. `agent-plan.mdx:18-65` (`plan.type`, `plan.planId`, `plan.entries` all required); schema `PlanUpdateContent` items branch + `PlanItems.required = [planId, entries]`. | **ACP-PROMPT-002** (schema validation of every `session/update`) | unchanged |
| 3 | Unknown plan content variants stay parseable/preservable per enum-variant-extension (`:56`, `:73`) | The receiver half is a client rule (schema `PlanUpdateContent` `other` branch: "Receivers that do not understand this content type SHOULD preserve the raw payload…"), so it places no agent obligation. The agent half is `agent-plan.mdx:125`: "Custom plan content types **MUST** begin with `_`." | Agent half: **ACP-ENUM-201** (`plan_update`'s `plan.type`, `open_enums.py:68-69`). Client half: none needed (the TCK is the client). | unchanged |
| 4 | Every plan content variant, including unknown future/custom ones, carries a `planId` (`:57`, `:83`) | Yes. `agent-plan.mdx:127`: "Every plan content variant, including custom or future variants, **MUST** carry a `planId`." Schema: `PlanItems`/`PlanMarkdown` require `planId`; the `PlanUpdateContent` `other` branch has `required: ["type","planId"]`. | **ACP-PATCH-205** (CAPABILITY, `capabilities.session`) | unchanged (row's own docs citation `agent-plan.mdx:139` is stale and should be `:127` at the target. The agent-plan doc unit owns that, see below) |
| 5 | Remove `ClientCapabilities.plan` / `PlanCapabilities` from v2 (`:58`, `:80`) | Yes. Schema `ClientCapabilities` properties at the target are `auth, elicitation, session, _meta` (unstable) and `auth, elicitation, _meta` (stable). `PlanCapabilities` is absent from both. `migration.mdx:261`. | None needed: this is a schema/client fact, not an agent obligation. The TCK v2 client never sends `plan` (grep of `src/tck/v2` finds no `plan` capability). | no agent rule |
| 6 | The `plan_update` shape needs no capability (`:28`, `:61`) | Yes. `agent-plan.mdx:12`: "No Client capability is required. Clients **MUST** accept both plan types and `plan_removed`." | None: this grants permission to agents and puts the obligation on clients. | no agent rule |

The other RFD content places no rule on agents: compatibility/adapters (`:63-65`), the
implementation steps (`:79-84`, schema-source work), and the FAQ (`:90-92`).

## Category lists

- **Unchanged:** rules 1-4 above (ACP-ENUM-201, ACP-PROMPT-002, ACP-PATCH-205).
- **Citation-only change:** none for rows citing this RFD (none do). Out of unit, noted for the
  agent-plan unit: ACP-PATCH-205 cites `docs/protocol/v2/draft/agent-plan.mdx:139`, and that sentence
  is now at `:127`. ACP-ENUM-201 cites `agent-plan.mdx:137,156,168`, and those sentences are now at
  `:125,146,158`.
- **Changed text/tier/gate:** none.
- **Removed:** none.
- **New:** none.
- **New deliberate non-requirement:** none.

## Test impact

None from this unit. No test, fixture or CLI expectation changes. Rule 1 is already caught by
`open_enums.py`, and rule 4 by `test_patches.py::test_plan_updates_carry_plan_id` with
`tests/fixtures/agents/v2/plan_missing_plan_id.py`.

## Discrepancies

- **No doc/RFD conflict on agent rules.** The RFD body still says "Leave stabilization of
  `markdown` and `plan_removed` to the Plan Operations RFD" (`plan-variants.mdx:59`, `:81`). The docs
  already present `markdown` and `plan_removed` as baseline (`agent-plan.mdx:12`), and both
  `schema.json` and `schema.unstable.json` define `PlanMarkdown`/`PlanRemoved`. The RFD's own revision
  history (`:97`) records that Plan Operations completed and these joined the baseline, so it is
  historical wording, not a conflict.
- Note that the RFD's normative wording is "ACP v2 should" (`:51`) and "Require every…" (`:57`). It is
  design-level, not RFC 2119 agent keywords. The binding agent keywords come from the docs.

## Open questions (route to the agent-plan doc unit, `impact-v2-agent-plan.md`, not yet written)

1. ACP-PLAN-003's text still says "Unstable feature" and cites `docs/rfds/plan-operations.mdx:64,196
   (Preview RFD)`. At the target, plan-operations is **Completed** and `PlanMarkdown.path` is in the
   stable `schema/v2/schema.json`. The row needs its stabilization prose and RFD label refreshed, and
   its line citations (`agent-plan.mdx:104-109` -> `:94-99`) checked.
2. The stale `agent-plan.mdx` line citations in ACP-PATCH-205 and ACP-ENUM-201, and the ledger
   entries at `agent-plan.mdx:131` (now `:119`) and `:178` (now `:168`) in `spec-tracker/maps/v2.toml:773,778`.
3. Whether a dedicated row (or an ACP-ENUM-201 failure-message hint) for "v2 agent emits v1
   `sessionUpdate: "plan"`" is worth having for diagnostics. It is functionally covered today. This is a
   design idea, not a requirement gap.
