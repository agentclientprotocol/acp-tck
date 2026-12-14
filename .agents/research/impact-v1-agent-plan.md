# Impact (v1): `docs/protocol/v1/draft/agent-plan.mdx`, 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target) vs
`3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base), local checkout
`/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` (not pulled, not modified). acp-tck working
tree on branch `spec-update-6cfd016`. No reference SDKs consulted: no rule here depends on behaviour the spec leaves
implicit.
**Confidence:** high. The hunks are small, every affected row already took its rule from the docs, and the
schema `$def` changes are description-only.

## Answer

Counts, covering the 4 rows and 3 ledger entries that cite this doc:

| Category | Count | Items |
|---|---|---|
| unchanged | 0 rows / 0 ledger | (all need at least a citation or prose touch) |
| citation-only change (incl. "Unstable" prose / RFD label) | 4 rows, 1 ledger | `ACP-CLIENTCAP-006`, `ACP-PLAN-002`, `ACP-PLAN-003`, `ACP-PLAN-004`; ledger `plan_removed` SHOULD (`:139` -> `:131`) |
| changed text, tier, or gate | 0 rows, 2 ledger | ledger "falls back" (now "omits `plan` or sends `null`" and "for structured checklists"); ledger "complete list" (merged `plan`/`items` sentence, now one line, `:163`) |
| removed | 0 | none. The removed sentences were either restated or descriptive |
| new row | 0 | none. Every new agent-side statement is unobservable |
| new deliberate non-requirement | 2 proposed | markdown `content` is the complete plan; `planId` unique within the session |

**No retier.** The orchestrator's note expected some rows to be capped only because their rule lived in the
`plan-operations` RFD. None were. `ACP-CLIENTCAP-006`, `ACP-PLAN-003` and `ACP-PLAN-004` are already `MANDATORY`, and
`ACP-PLAN-002` is a docs SHOULD (`ADVISORY`). All four already cite the docs as their primary source. Only
`ACP-PLAN-003` cites the RFD, and only as secondary context. Stabilization changes their prose, not their tier.

**Decisions for the user:**

1. Proposed ledger entry N1 (markdown `content` is the complete plan): add it as its own entry (recommended), fold it
   into the existing "complete list" entry, or record nothing because the sentence has no RFC 2119 keyword.
2. Proposed ledger entry N2 (`planId` unique within the session, no RFC keyword): add it to the ledger, or record
   nothing.
3. Optional, not required by any change: `ACP-CLIENTCAP-006` could also probe a connection that sends
   `clientCapabilities.plan: null`. The docs now say "omits `plan` or sends `null`" in `agent-plan.mdx` itself.
   `initialization.mdx` already said so at the base revision. See Test impact.

## Requirements

| # | Requirement | Tier | Citation (target) |
|---|---|---|---|
| R1 | No `plan_update`/`plan_removed` unless the Client advertised `plan` (`ACP-CLIENTCAP-006`) | MUST | `docs/protocol/v1/draft/agent-plan.mdx:53`; `prompt-turn.mdx:25-26`; `initialization.mdx:174-178` |
| R2 | Client omits `plan` or sends `null` -> Agent uses `plan` for structured checklists (ledger) | MUST | `agent-plan.mdx:53`; `initialization.mdx:176-177` |
| R3 | With `plan` advertised, send plans with `plan_update` instead of `plan` (`ACP-PLAN-002`) | SHOULD | `agent-plan.mdx:55` |
| R4 | `plan` object requires `type` and `planId` (schema shape, `ACP-PLAN-004`) | MUST (schema `required`) | `agent-plan.mdx:55`; `schema/v1/schema.unstable.json#/$defs/SessionUpdate` |
| R5 | `planId` unique within the session (proposed ledger N2) | descriptive, no keyword | `agent-plan.mdx:55`; `#/$defs/PlanId` |
| R6 | Markdown `content` is the complete plan, not a delta (proposed ledger N1) | descriptive, no keyword | `agent-plan.mdx:104-106`; `#/$defs/PlanMarkdown/properties/content`; `#/$defs/PlanUpdateContent` |
| R7 | Markdown `path` MUST be absolute (`ACP-PLAN-003`) | MUST, capability-conditional in practice (only once Client advertises `plan`) | `agent-plan.mdx:108-113`; `overview.mdx:309`; `#/$defs/PlanMarkdown/properties/path` |
| R8 | Send `plan_removed` when a plan is cancelled (ledger) | SHOULD | `agent-plan.mdx:131` |
| R9 | Complete list of entries with status in each `plan` and `items` update (ledger) | MUST | `agent-plan.mdx:163`; `#/$defs/Plan/properties/entries`; `#/$defs/PlanItems/properties/entries` |
| R10 | Report a plan when the model creates one; report progress updates | SHOULD | `agent-plan.mdx:14`, `:161` |
| R11 | Send plans at all; add/remove/modify entries | MAY | `agent-plan.mdx:8`, `:167` |
| -- | Client-side rules: replace checklist/plan by `planId`, ignore unknown `plan_removed`, MAY hide empty `items` plan, display `content` whatever the file's reachability | client MUST/MAY | `agent-plan.mdx:55,113,131,163` (out of scope: client rules) |

## Details

### Hunks (base -> target)

- `:6` intro rewritten: "A plan describes how the Agent intends to carry out a task. It can be a list of steps or a
  Markdown document." Descriptive.
- `:8` "may" -> "**MAY**". This is a pure MAY, so it gets no row or ledger entry.
- `:10` "The `plan` update carries a single checklist. Clients that advertise `plan` during
  [initialization](...#plan-operations) can also receive identified plans through `plan_update` and `plan_removed`."
  The link anchor moved from `#client-capabilities` to `#plan-operations`. The meaning is unchanged.
- `:53` second sentence: "If the Client omits `plan` or sends `null`, the Agent **MUST** use the `plan` update for
  structured checklists." Base: "If the Client omits `plan`, the Agent **MUST** fall back to the existing `plan`
  update." Two changes: `null` is now named explicitly, and the obligation is narrowed to *structured checklists*, so
  markdown plans get no `plan` fallback.
- base `:55-59` merged into target `:55`: "When the Client advertises `plan`, the Agent **SHOULD** send its plans with
  `plan_update` instead of `plan`. The `plan` object requires a `type` and a `planId` unique within the session. Each
  `plan_update` replaces the whole plan with that ID, even if its type changes. It does not affect other plans."
  "Unique within the session" is new in the docs prose; the schema's `PlanId` description already said "Unique
  identifier for a plan within a session" at both revisions.
- `:105` `plan.content`: "The complete plan as Markdown, not just the text that changed." Base: "The plan as
  Markdown." This is a new completeness statement with no RFC keyword.
- `:113` "`path` **MUST** be an absolute path. Clients display `content` whether or not they can reach the file. They
  can use `path` to open it." The MUST is unchanged. The client sentences were reworded.
- base `:123` "Agents can remove a plan by sending `plan_removed` with the plan ID:" removed. It was descriptive and
  had no row.
- `:163` "For both `plan` and `items` plans, the Agent **MUST** send the complete list of entries and their current
  status in each update. The Client **MUST** replace the current checklist completely. For `plan_update`, this
  applies only to the plan with the given `planId`. An empty `entries` array empties the plan. Clients **MAY** hide an
  empty `items` plan." This consolidates base `:171` and `:173`. The agent-side MUST is the same.

### Dependent core and linked docs

- `initialization.mdx:172-178` (`#### Plan operations`): "Supplying `{}` advertises support for both `plan_update`
  and `plan_removed`. Omitted or `null` means the Client does not advertise support. The Agent then sends structured
  checklists with the `plan` update." This matches `agent-plan.mdx:53` and has no conflict. Base range `172-179` is
  now `172-178`.
- `prompt-turn.mdx:25-26`: the `plan_update`/`plan_removed` rows lost "**Draft only.**" and still say "Requires the
  Client's `plan` capability." Same line numbers.
- `overview.mdx:8` (new): the RFC 2119 / RFC 8174 paragraph says keywords bind "in the protocol pages and schema
  descriptions ... when, and only when, they appear in all capitals". So the lowercase "requires" at `:55` and the
  `content` description at `:105` carry no keyword. They also make the schema descriptions' new uppercase MUSTs
  normative.
- `overview.mdx:309` (was `:233`): "All file paths in the protocol **MUST** be absolute." The text is unchanged and
  the line moved.

### Schema (`schema/v1/schema.unstable.json`, description-only)

- All `Plan*` defs lost the `**UNSTABLE**` preamble. The stable `schema.json` now contains `PlanUpdateContent`,
  `PlanId`, `PlanItems`, `PlanMarkdown`, `PlanUpdate`, `PlanRemoved`, `PlanCapabilities` and
  `ClientCapabilities.plan`. The TCK vendors the unstable superset, so nothing changes there.
- `PlanMarkdown.content`: "The complete plan as Markdown, not just the text that changed."
- `PlanMarkdown.path`: "Omitted and `null` both mean the plan has no file. A supplied path MUST be absolute." Base had
  no keyword.
- `Plan.entries` / `PlanItems.entries`: "The Agent MUST send all entries with their current status." Base had
  lowercase "must".
- `PlanRemoved.planId`: "Clients MUST ignore a removal for an unknown ID." This is a client rule.
- `PlanUpdateContent` is still `oneOf` `items` | `markdown`. There is no `file` variant, so `ACP-PLAN-004`'s "legacy
  `file` plan fails" still holds.

### RFD

`docs/rfds/plan-operations.mdx` is now under the **Completed** group in `docs/docs.json` (was Preview). Its
changelog entry for 2026-11-20 reads "Moved to Completed. Stabilized plan operations for opt-in v1 Clients ...".
Lines cited by `ACP-PLAN-003`:

- `:64` is unchanged ("`path` **MUST** be an absolute path").
- base `:196` is now `:190` ("`path` is an absolute path and not a URI, like the paths in tool call locations and
  diffs.").

The docs state the absolute-path MUST, so the RFD stays only as secondary context for the "not a URI" reading.

### Per-row and per-entry classification

**Citation-only (with prose cleanup):**

| Id | Tier (unchanged) | Old citation | New citation | Text change |
|---|---|---|---|---|
| `ACP-CLIENTCAP-006` | MANDATORY | `agent-plan.mdx:10,53; prompt-turn.mdx:25-26; #/$defs/PlanCapabilities` | same line numbers (text at `:10` reworded, `:53` sentence 1 unchanged); optionally add `initialization.mdx:174-178` | drop "Unstable feature: an agent that does not implement plan operations never sends these and passes vacuously." Replace with "An agent that never sends these passes vacuously." |
| `ACP-PLAN-002` | ADVISORY | `agent-plan.mdx:57; initialization.mdx:172-179; #/$defs/PlanCapabilities` | `agent-plan.mdx:55; initialization.mdx:172-178; #/$defs/PlanCapabilities` | drop "Unstable feature: ..."; "baseline `plan` update" -> "the `plan` update" (the docs no longer call it baseline); keep "an agent that sends no plan passes vacuously" |
| `ACP-PLAN-003` | MANDATORY | `agent-plan.mdx:112-117; overview.mdx:233; #/$defs/PlanMarkdown/properties/path; docs/rfds/plan-operations.mdx:64,196 (Preview RFD)` | `agent-plan.mdx:108-113; overview.mdx:309; #/$defs/PlanMarkdown/properties/path; docs/rfds/plan-operations.mdx:64,190 (Completed RFD)` | drop "Unstable feature:" prefix (keep "an agent that sends no markdown plan with a `path` passes vacuously") |
| `ACP-PLAN-004` | MANDATORY | `agent-plan.mdx:55,108-117; #/$defs/SessionUpdate` | `agent-plan.mdx:55,104-113; #/$defs/SessionUpdate` | drop "Unstable feature:" prefix |

Ledger `agent-plan.mdx:139` ("Agents SHOULD send `plan_removed` when a plan is cancelled ..."): citation becomes
`agent-plan.mdx:131`. The text is unchanged and the reason still holds.

**Changed text (ledger):**

- `agent-plan.mdx:53` entry. Old statement: "If the Client omits `plan`, the Agent falls back to the existing `plan`
  update (MUST)." New statement: "If the Client omits `plan` or sends `null`, the Agent uses the `plan` update for
  structured checklists (MUST)." New citation: `docs/protocol/v1/draft/agent-plan.mdx:53;
  docs/protocol/v1/draft/initialization.mdx:176-177`. The reason still holds. The narrowing to structured checklists
  makes it, if anything, less observable, because a markdown plan may legitimately go out by other means (the RFD's
  Codex row at `docs/rfds/plan-operations.mdx:107` sends Agent messages, Completed RFD).
- `agent-plan.mdx:171,173` entry. New citation: `docs/protocol/v1/draft/agent-plan.mdx:163;
  schema/v1/schema.unstable.json#/$defs/Plan/properties/entries;
  schema/v1/schema.unstable.json#/$defs/PlanItems/properties/entries`. The schema pointers are optional; the schema
  now says MUST in capitals. New statement, restating `:163`: "For both `plan` and `items` plans, the Agent MUST send
  the complete list of entries and their current status in each update." Fix the reason's "line 177 allows removing
  entries" to "line 167".

**New deliberate non-requirements (proposed):**

- **N1**
  - citation: `docs/protocol/v1/draft/agent-plan.mdx:104-106; schema/v1/schema.unstable.json#/$defs/PlanMarkdown/properties/content`
  - statement: "A markdown plan's `content` is the complete plan, not just the text that changed."
  - reason: "Not observable: the TCK cannot know the agent's whole plan, so a short `content` cannot be told from a
    short plan, and a plan may legitimately shrink (line 167)."
  - Alternative: extend the "complete list" entry, but that entry restates `:163`, which covers `plan`/`items` only.
- **N2**
  - citation: `docs/protocol/v1/draft/agent-plan.mdx:55; schema/v1/schema.unstable.json#/$defs/PlanId`
  - statement: "Each plan's `planId` is unique within the session (no RFC 2119 keyword)."
  - reason: "Not observable: a `plan_update` that reuses a `planId` is by definition a replacement of that plan
    (line 55), so the wire cannot tell an intended update from two distinct plans that collide on one ID."

**Unchanged rules not in the registry or the ledger** (pre-existing, not caused by this update):

- `:14`: the Agent SHOULD report a plan the model creates.
- `:161`: the Agent SHOULD report updates as it progresses.

Both are unobservable, because the TCK cannot know when the model formed a plan. `test_plan.py`'s module docstring
already relies on `:14` to justify vacuous passes. Whether to ledger them is in Open questions.

## Testability notes

- `ACP-CLIENTCAP-006` today scans a connection that sends `clientCapabilities: {}` (the key is omitted). The target
  text makes `plan: null` an explicit equivalent in `agent-plan.mdx:53`. An agent that tests key presence (`"plan" in
  caps`) instead of a non-null value would pass today's probe and violate the rule with `null`. An extra connection
  with `{"plan": null}` would observe that, and would fit the same test with no new row. It is optional, because the
  `null` equivalence was already in `initialization.mdx` at base.
- R2, R5, R6, R8, R9 and R10 are unobservable from the client (see the reasons above).
- R3 (`ACP-PLAN-002`), R4 (`ACP-PLAN-004`) and R7 (`ACP-PLAN-003`) stay observable exactly as now, over the
  connection that sends `plan: {}`.

## Test impact

- `src/tck/v1/requirements.py`:
  - text and citations of `ACP-CLIENTCAP-006`, `ACP-PLAN-002/003/004` as tabled above;
  - `ACP-PLAN-003`'s RFD label changes to `(Completed RFD)`, line 196 -> 190.
- `spec-tracker/maps/v1.toml` (`# --- agent-plan.mdx ---`): update 3 entries; add N1 and N2 if the user accepts them.
- `src/tck/v1/conformance/test_plan.py`, prose only:
  - module docstring: "Plans are unstable and optional" -> "Plans are optional".
  - `ACP-PLAN-002` docstring and failure message: "(agent may not implement the unstable plan operations)" -> e.g.
    "(agent may not implement plan operations)".
- `src/tck/v1/conformance/test_client_capabilities.py`: no logic change. Optional: add a `plan: null` probe (decision
  3).
- Fixtures (`tests/fixtures/agents/v1/emits_file_plan.py`, `emits_plan_update_unadvertised.py`,
  `emits_relative_plan_markdown_path.py`, `sends_plan_despite_plan_capability.py`, `plan_turn_never_ends.py`), CLI
  expectations (`tests/v1/cli/_expectations.py`, `tests/v1/cli/prompt_turn/test_plan.py`,
  `tests/v1/cli/client_capabilities/test_client_capabilities.py`) and `tests/v1/test_plan_path.py`: no change. No
  verdict or tier moves. I did not grep the fixtures for "unstable" wording.
- `README.md` v1 coverage lines (`:289-290`, `:296`, `:340`) carry no "(unstable)" for plans, so no change is needed.

## Discrepancies

None between the docs, the schema and the RFD at the target. One small difference:

- The docs (`agent-plan.mdx:53`, `initialization.mdx:176-177`) limit the `plan` fallback to *structured checklists*.
- The RFD's implementation table (`docs/rfds/plan-operations.mdx:107`, Completed RFD) describes Codex falling back to
  Agent messages for markdown plans.

These agree with each other. They differ only from the base docs' broader "fall back to the existing `plan` update".

## Open questions

- Should the two pre-existing unobservable SHOULDs (`agent-plan.mdx:14`, `:161`) get ledger entries? They are not new
  in this range, so they fall outside diff mode. Route to whoever owns ledger completeness.
- Decisions 1-3 in the Answer.
