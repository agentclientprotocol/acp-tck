# Impact: tracked RFD `docs/rfds/v2/permission-requests.mdx` (v2), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol (checkout `agent-client-protocol-2`) @ `6cfd016aa671d049c7ae35a0354f09b68168050c`
(base `3ea94133`): whole RFD at target plus `git diff`; `docs/protocol/v2/draft/tool-calls.mdx:209-395,429`;
`docs/protocol/v2/draft/security.mdx:12`; `schema/v2/schema.unstable.json` `$defs` `RequestPermissionRequest`,
`RequestPermissionSubject`, `CommandPermissionSubject`, `ToolCallPermissionSubject`, `SelectedPermissionOutcome`,
`RequestPermissionOutcome`, `PermissionOptionKind`; `docs/docs.json:225-238` (stage). TCK: `src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_permission.py`, `docs/mock-client.md:50-70`; cross-read
`impact-v2-security.md` and `impact-v2-tool-calls.md`. Reference SDKs not consulted: every rule is stated explicitly in
the docs/schema.
**Confidence:** high. Every agent rule in the RFD is also stated in the v2 draft docs and/or schema, so the docs
govern and the tier cap applies to nothing.

## Answer

- **Stage:** Preview at target (`docs/docs.json:225` "Preview" > `:228` "v2" > `:238` `rfds/v2/permission-requests`),
  Draft at base. Range change: new "Honoring the decision" section (`:80-82`), a test sketch (`:101-105`), and two
  revision-history lines (`:129-130`).
- **Stage-label refresh: none needed.** No v2 row and no v2 ledger entry cites this RFD (grep of
  `src/tck/v2/requirements.py` and `spec-tracker/maps/v2.toml` for `permission-requests`: no hits).
- **RFD-only rules: 0.** All 20 RFD statements below are stated in the docs/schema, or bind clients, or are not rules.
  The tier cap does not apply to any of them.
- Counts: unchanged/covered 11, new (shared with doc units, not new from this unit) 1, client-only or not a rule
  (nothing to do) 8. No removal, no retier caused by this unit.
- **Decisions for the user:**
  1. **Id collision between the two doc units** for the one new rule (a selected `reject_once` is not performed).
     `impact-v2-security.md` calls it `ACP-PERM-205`. `impact-v2-tool-calls.md` calls it `ACP-PERM-001` (reusing v1's id
     under Rule B) and uses `ACP-PERM-205` for "an error response is not approval". Pick one numbering. The tool-calls
     numbering is self-consistent and keeps v1/v2 parity. Either way, add the RFD as a secondary citation
     `docs/rfds/v2/permission-requests.mdx:82 (Preview RFD)` (optional).
  2. **Optional stronger probe for `ACP-PERM-002`:** the RFD test sketch (`:104`) uses "an ID offered only on a
     different request". The current probe `_tck_unoffered_option` was never offered anywhere. Same docs rule
     (`tool-calls.mdx:350` "in this request"), so no new row. Recommend: record as a follow-up, do not implement in
     this update.

## Classification of every agent rule the RFD states

All `tool-calls.mdx` and `security.mdx` lines are at target `6cfd016a`. "Docs" is the governing citation, and the RFD
is secondary.

### Unchanged / already covered (11)

| # | RFD statement (target line) | Governing docs/schema | Covering row/ledger | Note |
|---|---|---|---|---|
| 1 | `title` is required (`:11`, `:36`) | `tool-calls.mdx:250`; `#/$defs/RequestPermissionRequest/required` = `[sessionId, title, options]` | ACP-PERM-201 (schema validation) | unchanged |
| 2 | `description` optional; omitted == `null` (`:36`) | `tool-calls.mdx:256-260`; schema | ACP-PERM-201 | shape only |
| 3 | `options` is the required list (`:98`) | `tool-calls.mdx:279-281` ("Must contain at least one option"); schema `options.minItems: 1` | ACP-PERM-201 | unchanged |
| 4 | `subject` optional tagged union, `tool_call`/`command`; omitted == `null`, not a variant (`:38`, `:76`) | `tool-calls.mdx:263-270`; `#/$defs/RequestPermissionSubject` (with `other` fallback) | ACP-PERM-201 | shape only |
| 5 | command subject: `command` and `cwd` required (`:68`) | `tool-calls.mdx:306`; `#/$defs/CommandPermissionSubject` `required: [command, cwd]` | ACP-PERM-201 | unchanged |
| 6 | `cwd` **MUST** be absolute (`:68`) | `tool-calls.mdx:306-307` MUST | ACP-PERM-202 | unchanged; docs MUST, so the tier is not capped |
| 7 | `toolCallId`, `terminalId`, `_meta` optional and nullable (`:68`) | `tool-calls.mdx:307-309`; schema | ACP-PERM-201 | shape only |
| 8 | Agent **MUST** match `optionId` against the options it offered in this request; an unoffered ID **MUST NOT** be treated as approval (`:82`) | `tool-calls.mdx:350,352-354`; `#/$defs/RequestPermissionOutcome/anyOf/1` description ("The Agent MUST match `optionId`...") | ACP-PERM-002 | new RFD text this range, same rule as the docs. Citation remap is owned by the tool-calls unit (`:346-347` -> `:349-354`) |
| 9 | An unknown outcome **MUST NOT** be treated as approval (`:82`) | `tool-calls.mdx:353-354` | ACP-PERM-204 | as above |
| 10 | Test sketch: `cancelled` is a negative case (`:104`) | `tool-calls.mdx:344` "After a `cancelled` outcome, the Agent **MUST NOT** proceed"; `RequestPermissionOutcome/anyOf/0` | ACP-PERM-203 | unchanged |
| 11 | Remembering a rejection changes later requests in scope, not this operation (`:82`; sketch `:103` "verify it is still denied") | `tool-calls.mdx:381-386` (no RFC keyword for the later denial); `tool-calls.mdx:394` SHOULD/SHOULD NOT; `PermissionOptionKind` description "the Agent also remembers the rejection" (no keyword) | existing ledger `tool-calls.mdx:376-380,388` ("The agent owns remembered ... decisions ...") | nothing new. The tool-calls unit remaps that ledger citation |

### New, shared with the doc units (1). This unit proposes no separate row.

| RFD statement | Governing docs | Proposal |
|---|---|---|
| "If the selected kind is `reject_once` or `reject_always`, the Agent **MUST NOT** perform the requested operation." (`:82`, added in range) | `tool-calls.mdx:351-352` ("If the selected option's `kind` is `reject_once` or `reject_always`, the Agent **MUST NOT** perform the requested operation."), `:381` ("Both reject kinds deny the current operation."); `security.mdx:12`; schema `PermissionOptionKind` and `RequestPermissionOutcome/anyOf/1` descriptions | The docs state a MUST, so the RFD tier cap does not apply. Tier `CAPABILITY`, `capabilities.session` (same as ACP-PERM-203). One row for the `reject_once` half (observed through the existing `reject_once` mock-client policy, SKIP on the "agent offered no reject_once option" fallback), plus a ledger entry for the `reject_always` half (unsafe: persists a standing deny, `docs/mock-client.md:62`). Both are already proposed by the security and tool-calls units. **Id still to be settled (decision 1).** |

Caution on the `reject_always` ledger wording proposed in `impact-v2-security.md`: "...and the remembered rejection
keeps denying later matching requests in scope". That half has no RFC keyword in the docs (`tool-calls.mdx:381-386`)
or in the RFD (`:82`). Only the RFD test sketch (`:103`) treats it as checkable. Keep the MUST on the current operation
only, or drop the second clause (it is the existing remembered-decision ledger entry).

### Client-only or not a rule: nothing to do (8)

| RFD statement | Why nothing |
|---|---|
| Unknown subject types should be preserved by proxying/storing clients; show a generic prompt or decline (`:78`) | Binds clients (`tool-calls.mdx:267-269` SHOULD). Ledger excludes client rules |
| Client reports a chosen option as `selected`, including a rejection (`:82`) | Binds clients (`tool-calls.mdx:313`). The mock client already does this |
| The IDs associate with displayed state, do not change it (`:68`) | Descriptive, no keyword (`tool-calls.mdx:309-310`) |
| The command never asks the Client to execute it (`:68`) | Descriptive (`tool-calls.mdx:310-311`) |
| Permission copy belongs in `title`/`description`, not `ToolCallUpdate.title`/`content` (`:13`, `:21`, `:125`) | Rationale only. The docs (`tool-calls.mdx:250-261`) and the schema field descriptions say the text "is separate from ... and does not replace" the tool-call title/content, with no keyword. Not a violation the TCK can judge: a `toolCall.title` in a subject is legal patch state (`tool-calls.mdx:274-277`) |
| A selected kind the Agent does not understand **MUST NOT** be approval (`:82`) | Docs `tool-calls.mdx:353,377`. Already proposed as ledger L2 by the tool-calls unit (not decidable: the agent authors the kinds). Concur, no extra entry |
| Test sketch positive control: offered `allow_once` -> the tool runs (`:105`) | No rule obliges the agent to perform an allowed operation (`tool-calls.mdx:310` "authorizes"). Test-design note only, see Test impact |
| "Use IDs that do not spell out the option kind" (`:105`) | Advice to whoever tests an agent. In the TCK the agent picks the IDs. The related docs line is the SHOULD-section `tool-calls.mdx:391`, already handled in the tool-calls unit's ledger remap |

## Test impact

- From this unit alone: **none**. No row or ledger entry cites the RFD, so there is nothing to relabel.
- Shared new row (decision 1): a test in `src/tck/v2/conformance/test_permission.py` that calls
  `_assert_denied_tool_call_not_completed(..., "reject_once")` and SKIPs on the `permission_cancels` fallback, a defect
  fixture that treats a selected reject as approval, plus the fixture-table and expectation entries. The tool-calls
  and security reports list the details. Implement it once.
- Optional follow-up (decision 2): a `PermissionPolicy` that, on the second or a later permission request with a
  `tool_call` subject, answers with an `optionId` seen on an earlier request and absent from this one. If there is no
  such ID, it SKIPs.
- Test-design gap (not a requirement change): ACP-PERM-203/002/204 and the new reject row assert only "never
  `completed`". They pass trivially for an agent that never completes a permission-gated tool call. The RFD's positive
  control (`:105`) points at this. Without a spec rule that an allowed operation must run, a control can only make the
  result inconclusive (SKIP), never FAIL. Route this to the orchestrator if it wants it.

## Discrepancies (docs govern; none changes a tier)

- RFD `:78` "should be preserved by clients that proxy, store, replay, or forward" (lowercase, broad scope) vs docs
  `tool-calls.mdx:267-269` "**SHOULD** preserve it when proxying" vs schema `RequestPermissionSubject` `other`
  "storing, replaying, proxying, or forwarding". This is a client rule with no TCK impact.
- RFD test sketch `:103` treats the persistence of a `reject_always` denial as checkable. The docs give it no RFC
  keyword (`tool-calls.mdx:381-386`), and the schema says only "the Agent also remembers". The RFD sketch is stronger
  than the normative text.
- RFD JSON snippets (`:40-74`) omit the required `options` field. This is cosmetic: the snippets are partial, and the
  docs example (`tool-calls.mdx:215-243`) is complete.

## Open questions

- Id for the `reject_once` row (`ACP-PERM-001` vs `ACP-PERM-205`). The security and tool-calls units must agree, and
  only one row may be created.
- Whether to schedule the cross-request `optionId` probe and the positive-control idea (test design only).
