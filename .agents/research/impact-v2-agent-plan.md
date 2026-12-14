# Impact (v2): `docs/protocol/v2/draft/agent-plan.mdx`, 3ea94133 -> 6cfd016a (full audit)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target) vs
`3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base), local checkout
`/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` (not pulled, not modified). acp-tck on branch
`spec-update-6cfd016`. Schema: `schema/v2/schema.json` and `schema.unstable.json` at both revisions (Plan* `$defs`
compared with and without descriptions). Stages from `docs/docs.json` @ target. Reference SDKs: not consulted. No rule
here depends on runtime behaviour the spec leaves implicit.
**Confidence:** high. The doc change is stabilisation plus wording. Every Plan `$def` keeps its wire shape (only the
descriptions changed, plus new `x-state` annotations on the `SessionUpdate` branches). The three rows citing the doc
take their rules from the docs, not the RFD.

## Answer

Scope: 3 registry rows (`ACP-PATCH-205`, `ACP-PLAN-003`, `ACP-ENUM-201`) and 2 ledger entries cite this doc. I also
audited every other rule the target doc states.

| Category | Count | Items |
|---|---|---|
| unchanged | 0 rows, 0 ledger | (all need a line remap) |
| citation-only change | 2 rows, 2 ledger | `ACP-PATCH-205`, `ACP-ENUM-201`; ledger `plan_removed` SHOULD (`:131`->`:119`), ledger "complete list" (`:178`->`:168`) |
| changed text, tier, or gate | 1 row | `ACP-PLAN-003`: drop "Unstable feature:" prose, remap lines, relabel the RFD `(Preview RFD)`->`(Completed RFD)` and move its line `196`->`190`. Tier and gate unchanged |
| removed | 0 | The "Unstable plan operations" section (base `:67-77`) is gone. Its only keyword rule bound clients, and the target intro (`:12`) restates it as a client rule |
| new row | 0 | No new agent-side rule is observable. See below |
| new deliberate non-requirement | 3 proposed (decision) | L1 markdown `content` is the complete plan; L2 report a plan when the model creates one (SHOULD, a gap that predates this update); L3 report progress updates with the same `planId` (SHOULD, a gap that predates this update) |

**No retier.** The note said rows might be capped only by the `plan-operations` RFD. None are:

- `ACP-PLAN-003` takes its MUST from the docs (`agent-plan.mdx:99`). It is `CAPABILITY`/`capabilities.session` under
  v2's baseline convention (`src/tck/v2/requirements.py:13-19`: every rule about the session baseline is CAPABILITY),
  not because of the RFD cap.
- `ACP-PATCH-205` is the same convention and cites no RFD.

Stabilisation changes only the prose.

**Decisions for the user:**

1. Proposed ledger entries L1, L2, L3: add each, or leave it out. L1 has no RFC 2119 keyword but is stated in both the
   doc and the schema. L2 and L3 are agent SHOULDs that were never ledgered.
2. Should `ACP-PLAN-003` keep the Completed RFD as secondary context (recommended, per `docs/requirements.md`
   "Citations"), or drop it? `overview.mdx:324` already states "not URIs".
3. A pre-existing discrepancy that this update does not cause: `ACP-PATCH-205` FAILs an empty-string `planId`, and no
   spec text backs that (see Discrepancies). Keep it, or narrow it to "present string"?

## Rules in the target doc (full audit)

Line numbers are `docs/protocol/v2/draft/agent-plan.mdx` @ 6cfd016a.

| # | Rule (target text) | Binds | Keyword | TCK handling | Category |
|---|---|---|---|---|---|
| A1 | `:8` "Agents **MAY** send plans to Clients through `session/update`" | agent | MAY (was lowercase "may" at base `:8`) | pure MAY: no row and no ledger entry, per the ledger rules | changed text (keyword sweep), no artifact |
| A2 | `:10` "`plan_update` carries a `plan` object with a `type` discriminator and a required `planId`" | agent (shape) | schema `required` | `ACP-PATCH-205`, plus schema validation (`ACP-PROMPT-002`) | citation-only (via PATCH-205) |
| A3 | `:12` "Agents can send `items` or `markdown` plans and remove them with `plan_removed`. No Client capability is required. Clients **MUST** accept both plan types and `plan_removed`. Accepting a plan does not require displaying it." | client | MUST | client rule, out of scope. Replaces base `:71` "Clients using the draft unstable schema **MUST** tolerate these variants" | n/a (client) |
| A4 | `:16` "When the language model creates an execution plan, the Agent **SHOULD** report it to the Client with `plan_update`." | agent | SHOULD | **not in registry or ledger** (unchanged since base `:16`) | unchanged text; proposed ledger L2 |
| A5 | `:58-60` "`plan.planId` ... A unique identifier for this plan within the session." | agent | none | unobservable, and nothing to record (see Open questions) | unchanged |
| A6 | `:88-92` "`plan.content` ... The complete plan as Markdown, not just the text that changed." | agent | none (new wording; base `:101` said "The plan as Markdown.") | unobservable | new; proposed ledger L1 |
| A7 | `:99` "`path` **MUST** be an absolute path." | agent | MUST | `ACP-PLAN-003` | changed text (Unstable prose) + citation |
| A8 | `:99` "A Client that displays the plan uses `content` whether or not it can reach the file. It can use `path` to open the file." | client | none | out of scope | n/a (client) |
| A9 | `:119` "Agents **SHOULD** send `plan_removed` when a plan is cancelled ..." | agent | SHOULD | ledger entry (unobservable) | citation-only |
| A10 | `:119` "A finished plan doesn't need to be removed." | agent | permission | nothing | unchanged |
| A11 | `:119` "Clients **MUST** ignore `plan_removed` for a `planId` they don't know." | client | MUST | out of scope | n/a (client) |
| A12 | `:121` "To clear the plan for older Clients that don't recognize `plan_removed`, Agents can first send an `items` update with the same `planId` and `entries: []`." | agent | none ("can") | option, nothing to test | changed text (adds "same `planId`"), no artifact |
| A13 | `:125` "Custom plan content types **MUST** begin with `_`." | agent | MUST | `ACP-ENUM-201` | citation-only |
| A14 | `:127` "Every plan content variant, including custom or future variants, **MUST** carry a `planId`." | agent | MUST | `ACP-PATCH-205` | citation-only |
| A15 | `:133-137` entry `content` "can be plain text or Markdown, like a text content block" | descriptive | none | nothing (the Markdown rendering SHOULD in `content.mdx:16-21` binds clients) | new descriptive text, no artifact |
| A16 | `:146` "Custom priorities **MUST** begin with `_`." | agent | MUST | `ACP-ENUM-201` | citation-only |
| A17 | `:158` "Custom statuses **MUST** begin with `_`." | agent | MUST | `ACP-ENUM-201` | citation-only |
| A18 | `:164` "As the Agent progresses through the plan, it **SHOULD** report updates by sending more `session/update` notifications with the same `sessionUpdate: \"plan_update\"` structure and `planId`." | agent | SHOULD | **not in registry or ledger** (unchanged since base `:174`) | unchanged text; proposed ledger L3 |
| A19 | `:166` replace-by-`planId` semantics, including type change | client | none | out of scope | n/a (client) |
| A20 | `:168` "For item-based plans, the Agent **MUST** send a complete list of all plan entries in each update and their current status." | agent | MUST | ledger entry (unobservable) | citation-only |
| A21 | `:168` "The Client **MUST** replace ... Clients **MAY** hide an empty plan." | client | MUST/MAY | out of scope | n/a (client) |
| A22 | `:172` "The Agent **MAY** add, remove, or modify plan entries ..." | agent | MAY | pure MAY | unchanged |

The docs it links to state no further agent-side plan rules at the target:

- `prompt-lifecycle.mdx:32-33,65,72,74`: a table, the entity model, and the client MUST/MAY rules for `plan_removed`
  and timeline position.
- `extensibility.mdx:37` (the row was rewritten from "Markdown plans (experimental)" to "Plans"; client fallback only),
  `:156` (`plan_update` `_meta` is not a patch).
- `content.mdx:16-21`: client rendering SHOULD.
- `security.mdx:19,40`: client SHOULD NOT read `path` outside the root set.
- `overview.mdx:324`: all paths MUST be absolute and not URIs. This backs `ACP-PLAN-003`.

## Citation-only changes

| Id / entry | Old | New |
|---|---|---|
| `ACP-PATCH-205` | `docs/protocol/v2/draft/agent-plan.mdx:139` | `docs/protocol/v2/draft/agent-plan.mdx:127` (`#extensibility`). Optional secondary: `docs/rfds/v2/plan-variants.mdx:57,83 (Preview RFD)` ("Require every plan content variant, including unknown future/custom variants, to carry a `planId`"). The plan-variants researcher owns that RFD. Schema pointers unchanged (`PlanUpdateContent`, `PlanId`) |
| `ACP-ENUM-201` (agent-plan part only) | `docs/protocol/v2/draft/agent-plan.mdx:137,156,168` | `docs/protocol/v2/draft/agent-plan.mdx:125,146,158` (`#extensibility`, `#plan-entries`). Other docs in this citation belong to their own units |
| ledger `plan_removed` SHOULD (`v2.toml:773`) | `agent-plan.mdx:131` | `agent-plan.mdx:119` (`#removing-plans`). Statement still matches the text verbatim; reason unchanged and does not rest on a TCK choice |
| ledger "complete list" (`v2.toml:778`) | `agent-plan.mdx:178` | `agent-plan.mdx:168` (`#updating-plans`). Optionally add `schema/v2/schema.unstable.json#/$defs/PlanItems/properties/entries`: its description now reads "The Agent MUST send all entries with their current status." (it was a lowercase "must" at base). Reason unchanged and valid |

## Changed text: `ACP-PLAN-003`

- **Old text tail:** "... Unstable feature: conditional on at least one markdown `plan_update` with a string `path`
  being observed, else SKIP."
- **New text tail:** "... Conditional on at least one markdown `plan_update` with a string `path` being observed,
  else SKIP."
- **Why:** markdown plans are stable at the target.
  - `PlanMarkdown`, `PlanRemoved` and their `PlanUpdateContent`/`SessionUpdate` branches are now in
    `schema/v2/schema.json`. At base they were only in `schema.unstable.json`.
  - The `**UNSTABLE**` marker is gone from their descriptions.
  - Doc `:12`: "Agents can send `items` or `markdown` plans and remove them with `plan_removed`".
  - `docs/rfds/plan-operations.mdx:208` (Completed RFD): "Stabilized plan operations ... in the v2 baseline".
- **Citation:**
  - `docs/protocol/v2/draft/agent-plan.mdx:104-109` -> `agent-plan.mdx:94-99` (`#markdown-plans`).
  - `docs/protocol/v2/draft/overview.mdx:222` -> `overview.mdx:324` (the same sentence moved; the overview unit may
    also report it).
  - Schema pointers unchanged. `PlanMarkdown/properties/path` description now adds "A supplied path MUST be absolute."
  - `docs/rfds/plan-operations.mdx:64,196 (Preview RFD)` -> `docs/rfds/plan-operations.mdx:64,190 (Completed RFD)`.
    Line 64 is unchanged. Base line 196, "`path` is an absolute path and not a URI, like the paths in tool call
    locations and diffs.", is now at line 190 because the "Protocol implementation" hunk `-94,24 +94,18` removed six
    lines above it.
- **Tier/gate:** unchanged (`CAPABILITY`, `capabilities.session`). The docs state the MUST, so the RFD tier cap never
  applied, and the gate follows the v2 baseline convention.

## Proposed new ledger entries (decision)

All three bind the agent and none is observable from the client. None of the reasons rests on a TCK choice.

- **L1**
  - `citation = "docs/protocol/v2/draft/agent-plan.mdx:88-92; schema/v2/schema.unstable.json#/$defs/PlanMarkdown/properties/content @ <pin>"`
  - `statement = "A markdown plan's \`content\` is the complete plan as Markdown, not just the text that changed."`
  - `reason = "Not observable: the TCK cannot know the agent's full plan, so a partial \`content\` cannot be told from a plan the agent legitimately shortened."`
  - No RFC keyword. Record it only if the user wants descriptive statements of agent obligations in the ledger. The
    v1 unit proposed the same entry (its N1).
- **L2**
  - `citation = "docs/protocol/v2/draft/agent-plan.mdx:16 @ <pin>"`
  - `statement = "When the language model creates an execution plan, the Agent SHOULD report it to the Client with \`plan_update\`."`
  - `reason = "Not observable: whether the model created a plan is internal to the agent, so a turn without \`plan_update\` cannot be told from a turn in which no plan was made."`
- **L3**
  - `citation = "docs/protocol/v2/draft/agent-plan.mdx:164 @ <pin>"`
  - `statement = "As the Agent progresses through a plan, it SHOULD report updates with further \`plan_update\` notifications carrying the same \`planId\`."`
  - `reason = "Not observable: the agent's progress is internal, so a missing update cannot be told from no progress, and a new \`planId\` cannot be told from a genuinely new plan."`

L2 and L3 are gaps that predate this update: the same sentences are at base `:16` and `:174`. The full audit is what
surfaced them.

## Test impact

- `src/tck/v2/requirements.py:4274-4308`, `:4935`: citation remaps above, and the `ACP-PLAN-003` prose and RFD label.
- `src/tck/v2/conformance/test_patches.py:172`: the docstring cites `agent-plan.mdx:139`; change it to `:127`.
- `src/tck/v2/conformance/test_patches.py:190`: the docstring cites `agent-plan.mdx:104-109`; change it to `:94-99`.
- Test logic needs no change. Wire shapes are identical (checked: every `Plan*` `$def` and `AbsolutePath` is the same
  once descriptions are stripped), and `PLAN_CONTENT_TYPE`, `PLAN_ENTRY_PRIORITY`, `PLAN_ENTRY_STATUS`
  (`src/tck/v2/protocol.py:79-80,116`) still match the schema.
- Fixtures need no change. `tests/fixtures/agents/v2/_base.py:1334` (absolute markdown path) and
  `tests/fixtures/agents/v2/relative_markdown_plan_path.py` stay valid, and neither calls plans "unstable".
- No CLI id-set changes, and no README change: `README.md:340` "markdown plan paths" does not say unstable.
- `spec-tracker/maps/v2.toml:773,778`: line remaps, plus L1 to L3 if accepted.

## Discrepancies

- **`ACP-PATCH-205` "non-empty `planId`" (pre-existing, not caused by this update).** `PlanId` is
  `{"type": "string"}` with no `minLength` (`schema/v2/schema.unstable.json#/$defs/PlanId` @ 6cfd016a). The doc
  requires only that a `planId` is carried (`agent-plan.mdx:10,127`), and I found no v2 doc text requiring IDs to be
  non-empty. The test (`test_patches.py:181`) FAILs `planId: ""`. That goes beyond the cited text. Decision for the
  user (item 3).
- Schema vs docs: there is no conflict. The schema descriptions now uppercase the same rules the doc states:
  `PlanItems.entries` MUST, `PlanMarkdown.path` MUST, `PlanRemoved.planId` client MUST, and the
  `PlanUpdateContent` fallback receiver SHOULD.
- RFD vs docs: no conflict. `plan-operations.mdx:58` states the complete-list rule without a keyword, and
  `:64,74-75` match the doc.

## Open questions

- `planId` uniqueness within the session (`:59`, `#/$defs/PlanId` description) has no keyword and is inherently
  unobservable: a repeated `planId` is by definition an update to the same plan. The v1 unit proposed a ledger entry
  (its N2). For v2 I recommend not recording it, but the orchestrator may want to decide it the same way for both
  versions.
- New `x-state` annotations on `SessionUpdate.plan_update`/`plan_removed` (replace/remove by `planId`) describe the
  client's state model. They are not agent rules. Whoever owns the schema/core-defs unit may want to note them.
