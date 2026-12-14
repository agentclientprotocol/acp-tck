# Impact: v2 `docs/protocol/v2/draft/elicitation.mdx`, spec 3ea94133 -> 6cfd016a (full audit)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; base
`3ea94133bb4e7cfdb1105df75660ff83e66acf62`): `docs/protocol/v2/draft/elicitation.mdx` (whole doc at both
revisions + diff), linked `session-setup.mdx` (Closing active sessions), `prompt-lifecycle.mdx` (Waiting for user
action, :188, :1126, :1477), `authentication.mdx` (:183), `security.mdx` (:60), `schema/v2/schema.unstable.json`
(`CreateElicitationRequest`, `ElicitationSessionScope`, `ElicitationRequestScope`, `CreateElicitationResponse`,
`CompleteElicitationNotification`, `StringPropertySchema`, `StringMultiSelectItems`, `TitledMultiSelectItems`,
`EnumOption`, `ElicitationSchema`, `ElicitationCapabilities`), `docs/docs.json` (RFD stage). TCK:
`src/tck/v2/requirements.py`, `src/tck/v2/validation.py`, `src/tck/v2/conformance/test_client_capabilities.py`,
`spec-tracker/maps/v2.toml`, `docs/mock-client.md`, v2 fixtures that send `elicitation/create`. Reference SDKs not
consulted (no rule here depends on runtime behaviour the docs leave implicit).
**Confidence:** high for classification and citations; medium for the proposed ledger wording (several
proposals close gaps the base audit left, and are the user's call).

## Answer

Registry rows citing the doc: 1 (`ACP-CLIENTCAP-003`). Ledger entries citing it: 7 (`v2.toml:435-468`). No rule
the TCK asserts changed. The audit found new agent-side text (scope shape, required fields, form-schema shape)
and several agent rules, unchanged since the base, that have no row and no ledger entry.

| Category | Count |
|---|---|
| unchanged | 1 row (`ACP-CLIENTCAP-003`) + 2 ledger entries (L1, L2) |
| citation-only change | 4 ledger entries (L4, L5, L6, L7). L7's `reason` must also change because the schema discrepancy it records is now fixed |
| changed text, tier or gate | 1 ledger entry (L3, scope: new MUST NOT `toolCallId` with `requestId`, "omit rather than `null`") |
| removed | 0 TCK artifacts (removed spec text bound clients, or was never recorded; see list) |
| new (rows) | 0 |
| new deliberate non-requirements | 4 proposed entries (N1, N2, N3, N5) + 2 proposed merges into existing entries (N4 into L5, N6 into L4) + 1 citation addition to an entry another doc owns (`v2.toml:799-802`) |

Decisions for the user:

1. **Scope and shape text (N1):** record the new form-schema and required-field shape rules as one new Deferred
   entry, or fold them into L3. Recommendation: a separate entry, so L3 stays about scope.
2. **Pre-existing gaps (N2, N3, N5, and the merges N4/N6):** these agent rules were unchanged in this range but have
   neither a row nor a ledger entry. A full audit should record them. Recommendation: add them all. N2 matters most,
   because `security.mdx:60` now points to it as "a stricter rule".
3. No retiers and no removals to confirm.

## Registry rows

| Id | Classification | Notes |
|---|---|---|
| `ACP-CLIENTCAP-003` (CAPABILITY, `capabilities.session`) | **unchanged** | Cites `elicitation.mdx:56-57,59`. Those lines did not change or move at the target (the first hunk starts at :64). "Agents **MUST NOT** request a mode the Client has not advertised" (:56) is unchanged. `CreateElicitationRequest` still exists with `x-method: elicitation/create`. The test docstring citing `elicitation.mdx:56` (`test_client_capabilities.py:61`) also stays correct. |

## Ledger entries (`spec-tracker/maps/v2.toml`)

| # | Line | Statement (prefix) | Classification | Base cite -> target cite |
|---|---|---|---|---|
| L1 | 435-438 | "An Agent that forwards elicitation for an MCP server MUST NOT copy..." | **unchanged** | `:54` -> `:54`. Optional: extend the statement with :54's second sentence ("advertises each mode the Client supports explicitly, and omits the MCP `elicitation` capability when the Client advertises no modes"). It was there at the base too. |
| L2 | 440-443 | "Agents MUST NOT request an elicitation mode the Client has not advertised..." | **unchanged** | `:56-57` -> `:56-57` |
| L3 | 445-448 | "Exactly one of `sessionId` or `requestId`..." | **changed text** | `:67-74,76-77` -> `:77-79,90-94,96-97` (see below) |
| L4 | 450-453 | "Form mode MUST NOT request secrets..." | **citation-only** (and :333 reworded, see below) | `:157-163,186-187,258-259,271` -> `:183-189,221-222,320-321,333` |
| L5 | 455-458 | "Agents MUST handle an unknown elicitation response action as `cancel`." | **citation-only** | `:197` -> `:247` |
| L6 | 460-463 | "An `elicitationId` is unique among outstanding URL elicitations..." | **citation-only** | `:211-216` -> `:261-266` |
| L7 | 465-468 | "When the Agent stops waiting for a pending elicitation..." | **citation-only + reason fix** | `elicitation.mdx:225-228,236; session-setup.mdx:476` -> `elicitation.mdx:287-290,298; session-setup.mdx:477` |

### L3: changed text

Base (`:67-68`): "Exactly one of `sessionId` or `requestId` **MUST** be present:" followed by a bullet saying
`sessionId` "can also include `toolCallId`".

Target (`elicitation.mdx:77-79`): "Scope is represented with flattened fields. Exactly one of `sessionId` or
`requestId` **MUST** be present. Omit the unused field rather than sending `null`. With `requestId`, the Agent
**MUST NOT** send `toolCallId`." `:85-88` (`toolCallId`): "Optional, with `sessionId` only." `:90-94`
(`requestId`): "It **MUST** be the ID of a Client-to-Agent request on the same connection that the Agent has not yet
responded to." `:96-97` is unchanged: "The Agent **MUST** cancel any pending request-scoped elicitations before it
responds to their request."

The schema now enforces this (beta.1, #2931): `ElicitationSessionScope.propertyNames: {not: {const: "requestId"}}`
and `ElicitationRequestScope.propertyNames: {not: {enum: ["sessionId","toolCallId"]}}`. A key is rejected even with
a `null` value, which matches "omit rather than `null`". At the base, nothing excluded the other scope's keys.

Proposed statement: "Exactly one of `sessionId` or `requestId` is present in an elicitation request (the unused one
omitted, not `null`), `toolCallId` is never sent with `requestId`, a `requestId` names a Client-to-Agent request on
the same connection that the Agent has not yet answered, and the Agent cancels pending request-scoped elicitations
before it responds to that request."
The reason stays as is: Deferred, with the same blocker. Its clause "The shape is schema-enforced wherever an
`elicitation/create` is observed" becomes more accurate after the re-vendor. Today no test validates
`elicitation/create` params (`validate_agent_message` is applied only to `session/update` in `test_prompt.py:221`).
Any observed `elicitation/create` already FAILs `ACP-CLIENTCAP-003`, because the mock client advertises no mode.

### L4: citation-only, with reworded text at :333

- `:183-189` (form mode secrets, URL mode for sensitive data, no fallback to form): unchanged text.
- `:221-222` ("Agents **MUST NOT** send credentials or tokens obtained through URL mode back over ACP..."):
  unchanged.
- `:320-321` ("Agents **MUST NOT** put credentials, personal data, or pre-authenticated access in the URL"):
  unchanged.
- `:333`, base: "...and **MUST NOT** apply the result to a different connection." Target: "...and **MUST NOT**
  accept the completion for an elicitation or `auth/login` request on a different connection. This rule is about
  matching the completion. It does not limit where the Agent stores the resulting credentials." The entry's
  statement ("URL completion is bound to the user and connection that started it") fits the new text better than
  the old one. Keep the statement. The reason ("semantic or out-of-band browser flow") still holds.
- `:314`: the section intro lost its keyword ("Agents and Clients implementing URL mode **MUST** follow these
  requirements" -> "... follow these requirements"). Each bullet keeps its own keyword, so no tier changes.

### L7: stale reason

The reason ends with "Upstream discrepancy: the schema description of `CreateElicitationRequest` still says agents
SHOULD cancel pending elicitations no longer needed by cancelled work; the docs state a MUST and govern." At the
target, the schema description reads "When an Agent stops waiting for an elicitation because its work was
cancelled, it MUST cancel the request with `$/cancel_request`." (`schema/v2/schema.unstable.json#/$defs/CreateElicitationRequest`).
The discrepancy is resolved. **Delete that sentence.** The rest of the reason stands. `session-setup.mdx:477` is the
same remap the session-setup unit reports (`impact-v2-session-setup.md`, ledger[56]).

## Removed spec text (no TCK artifact to delete)

- `:151-152` base: "Clients **SHOULD** ignore a `default` that does not match its property schema." Binds clients.
  Gone.
- `pattern` in text properties (base table and "`pattern` uses ECMA-262..."), and `StringPropertySchema.pattern`
  in the schema (alpha.17, #2864). `StringPropertySchema` has no `additionalProperties: false`, so an agent that
  still sends `pattern` stays schema-valid (the key becomes unknown). No TCK impact.
- `:201` base: "Receivers accept any JSON value in `content` and validate it against the schema, so an unexpected
  value invalidates only that property, not the whole response." Agent-side (the Agent receives the response), but
  it was never recorded. Replaced at `:251` by the descriptive "A `content` value can be any JSON value, such as the
  value of a custom or future property type." Nothing to remove.

## Client-side changes (not ledgerable, noted for the mock client)

- `:174` "If a Client cannot render a form, it **SHOULD**" -> "**MUST** respond with `-32602`". This binds a Client
  that advertised form mode. The mock client advertises no elicitation and answers `-32601` (`docs/mock-client.md:11`),
  as `:59` requires (unchanged). It complies today. A future mock client that advertises form mode (the blocker the
  Deferred entries name) must use `-32602`, not `decline`/`cancel`, for forms it cannot render.
- Schema lowercase -> keyword (agent side): `CreateElicitationResponse` `other` variant: "Agents that do not
  understand this action **SHOULD** preserve the raw payload when storing, replaying, proxying, or forwarding
  elicitation responses, and otherwise MUST handle it as `cancel`." The preserve half is covered by the general
  extensibility entry (`v2.toml:322-325`). The cancel half is L5. No new entry.

## New deliberate non-requirements (proposed)

All proposals cite `@ 6cfd016aa671d049c7ae35a0354f09b68168050c` once the pin moves.

**N1 (new doc text). Request shape.** Citation: `docs/protocol/v2/draft/elicitation.mdx:67-75,149,164,166,169,208-215`;
`schema/v2/schema.unstable.json#/$defs/CreateElicitationRequest`; `#/$defs/TitledMultiSelectItems`.
Statement: "Every `elicitation/create` carries `mode` and `message`, a form request carries `requestedSchema`, a URL
request carries `elicitationId` and `url`. In `requestedSchema`, each `enum`, `oneOf` and `anyOf` list has at least
one option, each `oneOf`/`anyOf` option has `const` and `title`, titled multi-select `items` omit `type`, and
string-typed `items` carry `enum`." Reason: "Deferred: schema-enforced wherever an `elicitation/create` is observed,
but no prompt can force an agent to elicit, so a test needs an elicitation triggered through an MCP stub the agent
forwards for, and a mock client that advertises a mode and holds `elicitation/create` (neither is built)."
The ParamFields (:69-75, :149, :208-215) and :166 and :169 are new at the target. The schema enforced the required
fields at the base too. The `TitledMultiSelectItems` `type` exclusion is new (beta.1, #2931).
`StringMultiSelectItems.enum` already had `minItems: 1`.

**N2 (pre-existing gap). Binding to connection and user.** Citation: `elicitation.mdx:99-101`;
`docs/protocol/v2/draft/security.mdx:60`. Statement: "Agents MUST bind each elicitation and related state to the
receiving Client connection and, when authentication exists, the verified user identity. A `sessionId` alone or an
unverified Client-provided identity is not sufficient." Reason: "Not observable: the binding is internal to the
Agent. JSON-RPC responses already return on the connection that carried the request, and the TCK cannot present
distinct verified users. The observable consequence for `elicitation/complete` is the URL-completion entry." The text
is unchanged since the base. `security.mdx:60` now says: "Elicitations have a stricter rule: such an Agent **MUST**
bind each one to the receiving connection and the verified user. See Creating an elicitation." The security unit
owns the multi-user entry (`v2.toml:700`), whose statement still lists elicitations under the SHOULD (see Open
questions).

**N3 (pre-existing gap). Agent re-validation.** Citation: `elicitation.mdx:171-172`. Statement: "Agents SHOULD
validate submitted form values again after the Client has." Reason: "Not observable: validation is internal, and an
agent that accepted an invalid value cannot be told from one that validated it and chose to proceed."

**N4 (pre-existing gap, merge into L5).** Citation becomes `elicitation.mdx:247,254-256`. Statement: "Agents MUST
handle an unknown elicitation response action as `cancel`, and MUST NOT assume an elicitation succeeds: they handle
`decline`, `cancel` and failures by safely falling back, retrying or failing the originating operation." The reason
stays the same (Deferred, "handled as" is only weakly observable). Unchanged text since the base (base :204-206).

**N5 (pre-existing gap). Foreground state specifics.** Citation: `elicitation.mdx:111-122`;
`schema/v2/schema.unstable.json#/$defs/CompleteElicitationNotification`. Statement: "An elicitation does not by
itself start foreground work or cause a state update, a request-scoped elicitation changes no session's foreground
state, a URL `accept` leaves a reported `requires_action` unchanged until foreground progress resumes, and
`elicitation/complete` is not itself a state update." Reason: same Deferred blocker as L3. The generic half
(`:107-109`: SHOULD `requires_action`, then MUST `running`/`idle`) is already asserted, independent of the trigger,
by `ACP-STATE-205` (prompt-lifecycle). It needs no elicitation-specific row.

**N6 (pre-existing gap, merge into L4).** Add `:320-323` agent SHOULDs to L4: "Agents SHOULD use HTTPS outside
development and SHOULD NOT include URLs intended to be clickable in any field of a form-mode request." The reason
still holds: "intended to be clickable" is semantic, and the TCK cannot tell whether the agent runs in development.
Unchanged since the base.

**Citation addition (entry owned by the cancellation/prompt-lifecycle units).** `elicitation.mdx:307-310`: "After
foreground cancellation completes, the Agent **SHOULD NOT** use late responses or external completions to resume the
cancelled work." This is the rule recorded at `v2.toml:799-802` ("...SHOULD ignore late responses and URL
completions..."). Add the elicitation lines to its citation instead of a duplicate entry.

## Other target text audited, no action

- `:17-22`, `:59`, `:174-181`, `:267`, `:292-300`, `:324-332`: Client rules. Not ledgerable.
- `:26-52`: capability semantics. They are the input to L2 and `ACP-CLIENTCAP-003`, and unchanged.
- `:217-220`, `:283-285`, `:301-305`, `:310`: descriptive, or MAYs ("The Agent **MAY** send
  `elicitation/complete`", `:263-264`, a pure MAY).
- `:287-298`: Agent cancellation MUSTs. These are L7.
- Schema `x-scope` hints on `CreateElicitationRequest` and `CompleteElicitationNotification`: annotation
  keywords. The TCK's 2020-12 validator ignores unknown keywords, and nothing in `src/tck/v2` reads `x-scope`.

## Test impact

- **Registry / tests / fixtures / CLI expectations:** none. `ACP-CLIENTCAP-003` keeps its citation, text, tier and
  test. The fixtures that send `elicitation/create` (`tests/fixtures/agents/v2/calls_elicitation_unadvertised.py:27-33`,
  `sessionId` + `mode: url` + `elicitationId` + `url` + `message`; `tests/v2/test_helpers.py:337`) stay schema-valid
  under the new `propertyNames` exclusions (no `requestId`/`toolCallId` mix).
- **Re-vendor slice:** `spec-impact --fix` should put L3 (`:67-74,76-77`, inside hunks `-68,1`/`-70,5`) and L4
  (`:271`, inside hunk `-271,1`) under "Needs review". Use the target citations in the table above. L5, L6 and L7
  shift mechanically. L7 also needs its reason edited by hand (delete the discrepancy sentence).
- **Area slice (ledger only):** the L3 statement edit, the L7 reason edit, and N1-N6 if approved.

## Discrepancies

- Resolved upstream: the schema now states MUST for cancelling elicitations that cancelled work no longer needs,
  matching `elicitation.mdx:287-290`. The discrepancy L7 records is gone.
- None new between docs and schema for this doc. `:77-79` and the scope `propertyNames` agree. `:169` and
  `TitledMultiSelectItems`/`StringMultiSelectItems` agree.

## Open questions

- **Security unit:** `v2.toml:700` states "An agent serving more than one user SHOULD scope ... permission requests
  and elicitations". At the target, `security.mdx:60` removes elicitations from that SHOULD and gives them a MUST
  (connection + verified user, pointing to `elicitation.mdx`). That entry's statement needs editing. It belongs to
  the security unit, and N2 covers the MUST side here.
- **Subagents unit:** row text near `requirements.py:835` says "Elicitations ... are not exercised: the TCK
  advertises no elicitation capability". That rests on a TCK choice, in a row (not a ledger reason). Check it while
  reviewing that row.
- The elicitation RFD (`docs/rfds/elicitation.mdx`) is Completed at the target (`docs/docs.json:272`, group
  "Completed") and not tracked. No ledger entry or row cites it.
