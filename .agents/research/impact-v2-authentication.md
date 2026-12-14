# Impact: v2 `docs/protocol/v2/draft/authentication.mdx` (spec 3ea94133 -> 6cfd016a, full audit)

**Sources checked:** agent-client-protocol checkout at `6cfd016aa671d049c7ae35a0354f09b68168050c` (HEAD, not
pulled, per the common brief), base `3ea94133`. Read: the whole target doc, the doc diff,
`schema/v2/schema.unstable.json` auth `$defs` diffed base -> target, `docs/protocol/v2/draft/schema.mdx` (auth
methods, `session/new`), `overview.mdx:8,267-300`, `elicitation.mdx:333`, `docs/rfds/get-auth-state.mdx:295-315`,
`docs/docs.json:253,273,281`. acp-tck on branch `spec-update-6cfd016`: `src/tck/v2/requirements.py:4013-4225`,
`spec-tracker/maps/v2.toml:366-431`, `src/tck/v2/conformance/test_authentication.py`, `src/tck/v2/validation.py`,
`src/tck/common/plugin.py:364-377`, `tests/v2/cli/connection_setup/test_authentication.py`. Sibling reports
read: `impact-v2-overview.md`, `impact-v2-initialization.md`, `impact-v2-extensibility.md`,
`impact-v1-authentication.md` (only for id alignment; v2 tiers, gates and reasons below are re-derived). SDKs not
consulted: no requirement here depends on runtime behaviour that the spec leaves open.
**Confidence:** high for classifications and citations. Medium for the proposed new rows: they are decisions, and
012 relies on reading `authenticated` as "credentials are configured".

## Answer

The doc gained a stable "Authentication status" section (target `:288-498`). It now states in the docs every rule
the TCK took from the `get-auth-state` RFD. The RFD is **Completed** at target (`docs/docs.json:281`, group
"Completed" at `:253`) and was Draft at base. The auth `$defs` are structurally identical to base, apart from
**one normative change**: terminal `env` name uniqueness went from **MUST** to **SHOULD, otherwise the last entry
wins**, in both the doc (`:208-209`) and the schema (`AuthMethodTerminal/properties/env`). That moves part of the
MANDATORY `ACP-AUTH-006` to ADVISORY. The other hunks are the RFC 2119 sweep (lowercase may -> **MAY** in client or
pure-permission sentences, and `auth_required` -> `-32000` wording), a +3/+1 line shift, and one new descriptive
sentence (`:102`, plain text vs Markdown).

| Category | Count | Items |
|---|---|---|
| unchanged | 0 | (every row cites a line that moved) |
| citation-only change | 10 rows, 6 ledger | rows 001, 002, 003, 004, 005, 206, 208, 210, 211, 008; ledger E4 (env secrets), E5 (post-insertion failure), S1 (read-only), S4 (no secrets), S5 (description), S6 (fast/unknown) |
| changed text / tier / gate | 2 rows, 6 ledger reasons | **ACP-AUTH-006** (env uniqueness MUST -> SHOULD: split the row); **ACP-AUTH-007** (stabilised: drop "Unstable method.", docs citation replaces the RFD); ledger reasons E1, E2 (-> "Deferred"), E3 (rests on a TCK choice), E6 (stale `schema.mdx:990` basis), S3, S7 (stale or wrong at target) |
| removed | 1 ledger | S2 "SHOULD advertise `auth.status`" (not in the docs; omission now *means* no support) |
| new rows (proposed) | 5 + 1 widening | `ACP-AUTH-213` (env names unique, ADVISORY, v2-only, provisional number); `ACP-AUTH-009`, `010`, `011`, `012` (ADVISORY; same rules as the v1 candidates, so shared ids); optional widening of `ACP-AUTH-007` |
| new deliberate non-requirements | 2 + 1 optional | N1 state/accounts semantics; N2 `auth/login` retry (instead of the floated AUTH-212); N3 (optional) plain-text labels |

**Decisions for the user**

1. **ACP-AUTH-006 split** (forced by the spec change). Keep 006 MANDATORY for the `args`/`env` shape only, and move
   name uniqueness to a new ADVISORY row (`ACP-AUTH-213`, provisional). Alternative: drop the uniqueness check
   altogether. Not recommended, because it is observable.
2. **ACP-AUTH-007**: no retier. It is now a docs MUST behind a real gate, so CAPABILITY stays, but on docs grounds
   rather than the RFD cap. **Drop the RFD citation** (recommended), or relabel it `(Completed RFD)` as secondary
   context. Optional: widen it to "at any time after `initialize`" (`:389`).
3. **ACP-AUTH-008**: no retier (CAPABILITY, from the extensibility MUST). Add `authentication.mdx:410` as a
   citation. Note: v1's 008 is ADVISORY. The tier differs per version (rule B allows that), and the difference
   predates this range.
4. **S2 removal** (recommended).
5. **S7 -> rows 009 (+010)** or a reason rewrite. **S3 -> row 012** or a reason rewrite. **Row 011**, optional.
6. **E1/E2 reasons -> "Deferred"**: both become observable if the mock client supports URL-mode elicitation (see
   below). The current reasons rest partly on what the TCK does today.
7. **AUTH-212 (login retry, from the overview report)**: my view is **no row**. Add ledger entry N2 instead (reason
   below).
8. Routed from the extensibility report: whether to keep the `x-deserialize-default-on-null` leniency that lets an
   agent send `null` `args`/`env`. My view is in Open questions.

## Citation-only changes (rows)

Line map: target = base + 2 for base `:10-48`, + 3 for base `:51-98`, + 4 for base `:99-~247` (with in-hunk
reflow), + 3 for base `:248-283`.

| Id | Tier / gate (unchanged) | Old | New citation (target) | Deciding text at target |
|---|---|---|---|---|
| ACP-AUTH-001 | MANDATORY | `authentication.mdx:51` | `authentication.mdx:54` (`#advertising-authentication`) | ":54 Each `methodId` **MUST** be unique within the list." (The sentence order was swapped. The rule is unchanged.) |
| ACP-AUTH-002 | MANDATORY | `:149-151` | `:153-155` (`#authentication-method-types`) | ":155 Agents **MUST NOT** advertise a `terminal` method unless this capability is present." The schema `AuthMethodTerminal` still says "Agents MUST advertise this method only when the Client enabled...". `ClientAuthCapabilities.terminal` changed "should"/"may" -> "Agent MAY include" (client side). |
| ACP-AUTH-003 | CAPABILITY `inferred:authMethods` | `:51-53,87-88,191` | `:53-55,89-90,195`. Optionally add `:197-199` for the `session/new`-after-login half | ":53 An Agent that does so **MUST** implement both `auth/login` and `auth/logout`." ":195 If `methodId` is not an advertised method whose type uses `auth/login`, the Agent responds with `-32602`". `schema.mdx:26-27` says the same MUST. |
| ACP-AUTH-004 | CAPABILITY `inferred:authMethods` | `:51-52,247-249,273` | `:53-54,250-252,263,276` | ":250-252 ... Clients **MUST NOT** call it unless the Agent advertised one or more authentication methods ... There is no separate logout capability marker." (was lowercase "may call it only when"). The TCK already calls logout only when `authMethods` is non-empty. ":276 ... the Agent **SHOULD** respond with the same empty result." |
| ACP-AUTH-005 | ADVISORY | `schema.mdx:990 (-32000 is a MAY, not a MUST); authentication.mdx:193` | `schema.mdx:1074 (no RFC keyword); authentication.mdx:55,197` | The schema text changed from "May return an `auth_required` (`-32000`) error if the agent requires authentication" to ":1074 Fails with `-32000` (Authentication required) if the Agent requires authentication." `authentication.mdx:197` keeps a lowercase "may fail", which is not a keyword (`overview.mdx:8`: keywords count "when, and only when, they appear in all capitals"). ADVISORY stays. Replace the parenthetical "(-32000 is a MAY, not a MUST)" with "(no RFC keyword)". |
| ACP-AUTH-206 | MANDATORY | `:87-89,118-120` | `:89-91,122-124`; `extensibility.mdx:236-245` unchanged (per the extensibility report) | ":90-91 Every authentication method **MUST** include a `type` discriminator, a `methodId`, and a `name`". This now also names `methodId`/`name`, but those were already `required` in the schema at base. ACP-SCHEMA-001 enforces them, so 206 does not change. ":123 Custom method types **MUST** begin with `_`." |
| ACP-AUTH-208 | CAPABILITY `inferred:authMethods` | `:191` | `:195` | Unchanged sentence. |
| ACP-AUTH-210 | ADVISORY | `:191` | `:195` | Unchanged. Still no RFC keyword, so ADVISORY stays. |
| ACP-AUTH-211 | ADVISORY | `:273` | `:276`, plus secondary `overview.mdx:284` | ":276 Logging out is idempotent. If there is no authenticated state to end, for example because the Client already logged out, the Agent **SHOULD** respond with the same empty result." `overview.mdx:284`: "`auth/logout` / Idempotent / Succeeds when the authenticated state has already ended." Confirms the overview researcher's note. |
| ACP-AUTH-008 | CAPABILITY `capabilities.auth.status` | `schema AuthState; extensibility.mdx:238-243` | Add `authentication.mdx:399-404,410` (`#states`) | ":410 Values that begin with `_` are reserved for implementation-specific extensions. Other values that are not in the table are reserved for future ACP variants." That sentence has no agent keyword. The MUST still comes from `extensibility.mdx`, so the tier is unchanged. Drop "unstable" from the test docstring. |

## Changed rows

### ACP-AUTH-006: env name uniqueness MUST -> SHOULD (split)

- Base doc `:203-205`: "Every `env` entry **MUST** have a unique `name`." Base schema `AuthMethodTerminal/properties/env`:
  "Names MUST be unique."
- Target doc `:207-209`: "Appends the method's `args` and applies its `env`, overriding any same-named variables in the
  base launch configuration. Each `env` entry **SHOULD** have a unique `name`. Otherwise the last entry with a given
  name wins." Target schema: "Names SHOULD be unique, and otherwise the last entry wins."
- The row's citation quotes "Names MUST be unique", which no longer exists. The row is MANDATORY and FAILs on
  duplicate names, so it would FAIL a conforming agent.
- **Proposal:**
  - `ACP-AUTH-006` stays MANDATORY with no gate, shape only. New text: "On a connection that advertised
    `capabilities.auth.terminal: {}`, every `type: "terminal"` entry's `args` (if present; `null` counts as
    omitted) is an array of strings and `env` (if present; `null` counts as omitted) is an array of well-formed
    `EnvVariable` objects (`name`/`value` both required strings). SKIPs when no terminal entry appears." Citation:
    `schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal`, `#/$defs/EnvVariable`, `authentication.mdx:104-120,207-209`.
    The shape is a schema MUST (`type: array`, `items`), and ACP-SCHEMA-001 does not cover this dedicated
    terminal-capable connection.
  - **New `ACP-AUTH-213`** (provisional number, v2-only: v1's `env` is a map, unique by construction). ADVISORY, no
    gate. Text: "On a connection that advertised `capabilities.auth.terminal: {}`, the `env` entries of each
    `type: "terminal"` entry have unique `name`s (SHOULD; otherwise the last entry wins). SKIPs when no terminal
    entry carries an `env` with two or more entries." Citation: `authentication.mdx:208-209;
    schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal/properties/env`. The test is today's 006 uniqueness
    assertion, moved. I avoided 212 because the overview report floated it for the login retry. The id-alignment
    step settles the final number.

### ACP-AUTH-007: stabilised

- Tier CAPABILITY and gate `capabilities.auth.status` unchanged. Text: drop "Unstable method." Everything else holds.
- Docs now state both halves:
  - ":389 Agents that advertise `capabilities.auth.status` **MUST** accept `auth/status` at any time after `initialize`."
  - ":391 `auth/status` is read-only. The Agent **MUST NOT** change any of its state when it handles the request.
    The Agent **MUST NOT** reject the request with `-32000` (Authentication required), because Clients call it to
    learn whether authentication is required."
  - ":344 ... Supplying `{}` means the Agent supports `auth/status` and can send `auth/status_update`." (This is
    the basis for "not `-32601`".)
  - Schema `AuthStatusRequest` lost its UNSTABLE banner and states the same MUSTs. So do `schema.mdx:141-143` and
    `:154-157`.
- New citation: `schema AuthStatusRequest; AuthStatusResponse; AgentAuthCapabilities/properties/status;
  docs/protocol/v2/draft/authentication.mdx:197,344,389,391; docs/protocol/v2/draft/schema.mdx:141-143;
  docs/protocol/v2/draft/initialization.mdx:300-305` (the last per the initialization report). Recommended: **drop**
  `docs/rfds/get-auth-state.mdx:299,303 (Draft RFD)`. If it is kept, label it `(Completed RFD)` as secondary.
- **Optional widening (same id):** a second bound test that calls `auth/status` after `auth/login` (when
  `--auth-method` is given) and after `session/new` on the main connection, and expects a schema-valid result
  that is not `-32000`. The basis is ":389 at any time after `initialize`".
- Test docstrings `test_authentication.py:3,293,324` say "unstable". Drop the word.

## Ledger entries (`spec-tracker/maps/v2.toml:366-431`)

E = doc-cited entries; S = entries that cited the RFD.

### Citation-only (reason re-derived and still valid)

| # | Statement (abridged) | Old | New citation | Reason check |
|---|---|---|---|---|
| E4 | terminal `env` values SHOULD NOT contain secrets | `:224` | `authentication.mdx:228` | Valid: a client cannot classify a value as a secret. |
| E5 | auth failure after insertion: answer with `messageId`, MUST report `idle`, SHOULD `stopReason: "error"` + `-32000` | `:233,235,236` | `:237,239,240` | Valid: needs authentication to fail mid-turn, which no client action triggers reliably (logout mid-turn is destructive, and `:281` lets the Agent keep sessions running). ACP-PROMPT-201 and ACP-STATE-202 still exist (`requirements.py:959,1006`). |
| S1 | `auth/status` MUST NOT modify agent state | `get-auth-state.mdx:303 (Draft RFD); schema.mdx:144` | `authentication.mdx:391; schema/v2/schema.unstable.json#/$defs/AuthStatusRequest`. Suggested statement: "`auth/status` is read-only: the Agent MUST NOT change any of its state when it handles the request." | Valid: a client cannot enumerate agent state. An `auth/status_update` after a query is not evidence of a change: `:393` allows answering `unknown` and notifying later. Overlaps the overview report's proposed L1 (`overview.mdx:285`, read-only requests); keep one entry or cross-reference. |
| S4 | accounts MUST NOT include secrets | `get-auth-state.mdx:309 (Draft RFD)` | `authentication.mdx:473; schema AuthAccount`. Statement widens to "Agents MUST NOT put secrets, such as API keys or tokens, in any field." | Valid. |
| S5 | `AuthAccount.description` MUST NOT contain credentials | `schema ...description; get-auth-state.mdx:174-176 (Draft RFD)` | `schema/v2/schema.unstable.json#/$defs/AuthAccount/properties/description` ("Agents MUST NOT put credentials in this field"); `authentication.mdx:473` | Valid. Now a special case of S4; merging is optional. |
| S6 | keep `auth/status` fast, `unknown` instead of blocking or guessing | `get-auth-state.mdx:301,307 (Draft RFD)` | `authentication.mdx:393,408` | Valid: no time bound ("quickly", "a long time"), and "guessing" is internal to the agent. |

### Changed reasons

- **E1** "A failed or abandoned `auth/login` is answered `-32000`." `:191` -> `:195`.
  - Current reason: "needs a controllable failing or abandoning user, and a login against an agent's real
    credential flow is not safe to start unattended."
  - Re-derived: `:183` lets the Agent run the login "through a URL-mode elicitation scoped to the `auth/login`
    request". A client that advertises URL elicitation and declines it is a user abandoning the login (my
    inference; the spec does not equate the two). That is observable, and safe on a separate connection with the
    operator's `--auth-method`. The v2 mock client advertises no elicitation and answers `elicitation/create` with
    `-32601` (`docs/mock-client.md:11-12`). So the reason rests on a TCK limitation. Reword as **"Deferred:
    observable only for agents that run the login through URL-mode elicitation (`:183`), and the mock client does
    not support elicitation. With that support, decline the elicitation of an `--auth-method` login on a separate
    connection and expect `-32000`. Agents that run the flow themselves (e.g. a browser) stay untriggerable."**
- **E2** "An `auth/login` cancelled with `$/cancel_request` is answered `-32800`." `:191` -> `:195`.
  - Current reason: "Unsafe: needs a valid advertised method, ... race not controllable."
  - Re-derived: same path as E1. Hold the agent's login elicitation unanswered and the login stays pending
    deterministically, so there is no race. The operator's `--auth-method` already consents to a login. Reword as
    **"Deferred: needs mock-client URL-mode elicitation support, and then applies only to agents that use it for
    login. Otherwise the login may finish before the cancel arrives (stored credentials answer at once), so a
    result proves nothing."**
- **E3** "Agents SHOULD provide a terminal method's `args` that enter a login-only flow and exit when it
  completes." `:213,214` -> `:217-218`.
  - Current reason: "Out of scope: ... an out-of-band relaunch the client performs, which the TCK does not drive."
    This rests on a TCK choice.
  - Re-derived: **"Not observable unattended: the relaunch is interactive and exits only after a user completes a
    real login, and ACP defines no in-band success signal (`:218-219`), so a client cannot tell a login-only flow
    from any other interactive program."**
- **E6** "After a successful `auth/logout`, authentication-gated requests require ... again." `:270,271` -> `:273-274`.
  - Current reason cites "gating itself is only a MAY (`schema.mdx:990`)". That text is gone: `:1074` now says
    "Fails with `-32000` ... if the Agent requires authentication".
  - Re-derived: **"Not conclusive: the sentence has no RFC keyword, and which requests are authentication-gated is
    the Agent's choice (`:197` 'may fail', lowercase, not a keyword; `:281` Agents **MAY** keep sessions running),
    so a request that succeeds after logout shows no violation. It also needs the destructive `--allow-logout`."**
- **S3** "Agents SHOULD list configured accounts/credentials and mark the ones in use `active: true`."
  `get-auth-state.mdx:309 (Draft RFD)` -> `authentication.mdx:471` ("Agents **SHOULD** list the accounts and
  credentials they have configured, including API keys, and **SHOULD** mark the ones in use with `active: true`.");
  schema `AuthStatusResponse/properties/accounts`.
  - The reason "an empty or unmarked list proves nothing" is wrong for one case. `:401` defines `authenticated` as
    "Credentials are configured", and `:408` says an Agent reports `authenticated` "when the accounts it uses by
    default are usable". So `authenticated` with no accounts, or with none marked `active`, misses the SHOULD.
  - Either add row 012 and narrow the entry to "which accounts exist", or rewrite the reason.
  - Credentials the client supplies through providers are excluded (`get-auth-state.mdx:311`, Completed RFD;
    doc `:414` "the Agent itself holds"). The TCK never calls `providers/set`, so this case does not arise.
- **S7** "Agents that advertise `auth.status` SHOULD send `auth/status_update` when their status changes ..., and
  only when it differs from the last one sent on the connection." -> `authentication.mdx:494` ("They **SHOULD** send
  it when their status changes, including after `auth/login` or `auth/logout`, and **SHOULD** only send it when the
  reported status differs from the last one sent on the connection.") plus schema `AuthStatusUpdateNotification`
  (second half only).
  - The reason's premise ("a Draft-RFD SHOULD ... Revisit if the RFD stabilizes") is met: it is a stable docs
    SHOULD now.
  - The doc's own diagram shows the expected sequence (`:307-311`: `auth/login` -> response ->
    `auth/status_update`).
  - Replace with rows 009/010. If kept instead: "Not conclusive: no deadline for the notification, and a change
    can only be provoked by `--auth-method` from an unauthenticated start or by the destructive `--allow-logout`."

### Removed

- **S2** "An agent that supports `auth/status` SHOULD advertise `auth.status`." (`get-auth-state.mdx:297 (Draft RFD)`).
  The docs make the marker definitional: ":344 If `capabilities.auth.status` is omitted or `null`, the Agent does
  not support `auth/status` and Clients **MUST NOT** call it." The schema `AgentAuthCapabilities/properties/status`
  agrees. The SHOULD survives only in the Completed RFD, which is not tracked and is superseded by the docs.
  **Delete** (same conclusion as v1, re-derived for the v2 marker path).

## New rows (proposed; all decisions)

Ids 009-012 match the v1 report's candidates. Each states the same rule (v2's `auth/login` = v1's `authenticate`,
as already shared by ACP-AUTH-003), so rule B lets them share ids. All are ADVISORY with `capability=None`. Each
test SKIPs unless `capabilities.auth.status` is advertised (through the marker or a self-skip).

| Id | Text | Citation (target) | How a test observes it |
|---|---|---|---|
| **ACP-AUTH-009** | When `auth.status` is advertised and a successful `auth/login` changes the `auth/status` snapshot, the agent sends an `auth/status_update` carrying the new snapshot. | `authentication.mdx:307-311,494`; schema `AuthStatusUpdateNotification` | Fresh connection with no login. `auth/status`: SKIP unless `unauthenticated`. Then `auth/login` with `--auth-method` (SKIP if not given or if it errors; the timeout already SKIPs `AUTH-GATED` via `skip_if_login_times_out`, which blocks the verdict as it does for 003). `auth/status` again: SKIP if the snapshot is unchanged. Then wait over the transcript since the login request, within the quiet period, for `auth/status_update` with the new `state`. The order relative to the login response is unspecified, so accept either. Validate it against `AuthStatusUpdateNotification`. FAIL if none arrives. Usually SKIPs on agents with stored credentials, which start `authenticated`. |
| **ACP-AUTH-010** | No two consecutive `auth/status_update` notifications on one connection carry equal snapshots (`state` + `accounts`; omitted `accounts` = `[]` per `:386`; `_meta` ignored). | `authentication.mdx:492,494`; schema `AuthStatusUpdateNotification` ("SHOULD only send it when the reported status differs") | Passive, over the auth-status tests' connections. SKIP with fewer than two updates. Compare notifications only: whether an `auth/status` *response* counts as "the last one sent" is not said. |
| **ACP-AUTH-011** | When `auth/status` reports `not_required`, `session/new` on the same connection does not fail with `-32000`. | `authentication.mdx:403,406` (":403 `not_required` / No authentication is needed", ":406 For `authenticated` and `not_required`, the Client can create a session.") | No keyword, hence ADVISORY. Fresh connection, no login. SKIP unless `not_required` and `capabilities.session` is advertised. FAIL only on `-32000`. Only `not_required` is judged: `authenticated` "does not guarantee that they are valid" (`:401`). |
| **ACP-AUTH-012** | When `auth/status` reports `authenticated`, `accounts` lists at least one entry and at least one entry has `active: true`. | `authentication.mdx:401,408,414,471` | Reuse `_fresh_auth_status`. SKIP unless `authenticated`. Risk: an agent may treat credentials it cannot describe as configured. The docs give no exception ("including API keys"). |
| **ACP-AUTH-213** | env names unique (see ACP-AUTH-006 above). | `authentication.mdx:208-209` | Moved from 006. |

**Not proposed (no row):** a passive check that an agent without `auth.status` sends no `auth/status_update`.
`schema.mdx:2120` says "Only sent by Agents that advertise the `auth.status` capability", and `:494` grants the
MAY only to advertising agents. Neither uses an RFC keyword. See Open questions.

## AUTH-212 (floated by the overview report): view

`overview.mdx:283`: "`auth/login` | Idempotent | Leads to the same authenticated state. The Agent may show the user
a second login flow." My view is **no row; add a ledger entry**:

- The only keyword in the retry tables binds the *sender* ("The sender **MAY** send it again", `:273`). The agent
  side has no keyword, so a row could be ADVISORY at most.
- The same cell explicitly allows a second interactive flow. In an unattended run it hangs until the timeout.
  `skip_if_login_times_out` (`plugin.py:364-377`) then SKIPs with `AUTH-GATED:`, which sets `blocked_by_auth`. So
  an ADVISORY probe would make a conforming agent's run non-conformant, unless the test used a different
  timeout path. Even then it opens a second browser or login window on the operator's machine.
- What it could detect is weak: the overview report itself notes the tension between "no effect beyond the
  first" (`:273`) and "a second login flow".

**N2** (proposed; the overview unit or this unit can own it):

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/overview.mdx:273,283 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "Sending `auth/login` again with the same `methodId` leads to the same authenticated state."
reason = "Unsafe: the same table cell lets the Agent show the user a second login flow, so the repeat can start a second interactive login against the operator's real credentials that no one completes in an unattended run."
```

## New deliberate non-requirements (proposed)

**N1** (re-derived for v2; the v1 report proposes the analogue):

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/authentication.mdx:397-404,408,414,472 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "`auth/status` `state` reflects whether the Agent can start a session with its default configuration without sign-in (an Agent with several accounts reports `authenticated` when the ones it uses by default are usable), and `accounts` lists only credentials the Agent itself holds, omitting missing ones or ones that need sign-in."
reason = "Not observable: a client cannot see the Agent's credentials or their validity. Only the `not_required` and `authenticated` consistency checks are observable (ACP-AUTH-011/012, if adopted)."
```

**N3** (optional; consistent with the initialization report's `Implementation.title` entry):

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/authentication.mdx:102,467 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "An authentication method's `name`, and an account's `label` and `description`, are plain text."
reason = "Not observable: any string is valid plain text, so a client cannot tell intended markup from literal characters."
```

**Not ledgered** (client rules or pure MAYs): `:55`, `:180`, `:221-222`, `:251`, `:344`, `:474-475` client MUST
NOTs; `:410` client MUST (unknown `state` = `unknown`); `:125`, `:213`, `:226-228` (client parts), `:244`, `:284-285`,
`:476` client SHOULDs; `:219`, `:242`, `:389` ("Clients MAY call it more than once"), `:406`, `:496` client MAYs;
`:281` Agents MAY (sessions after logout); `:393` Agent MAY (local or external check); `:494` Agent MAY send at any
time.

## Test impact

- `src/tck/v2/requirements.py`: line remaps for 001, 002, 003, 004, 005, 206, 208, 210, 211. 005 gets the new
  parenthetical. 008 gets an added doc citation. 007 gets new text and citations, with the RFD dropped. 006 loses
  the uniqueness clause and the "MUST be unique" citation quote. New rows 213 and (if adopted) 009-012.
- `src/tck/v2/conformance/test_authentication.py`:
  - Move the uniqueness assertion out of `test_terminal_auth_method_descriptor_shape` (`:127-159`) into a new 213
    test, and update its docstring.
  - Docstring line references: `:16` `:191` -> `:195`; `:17` `:176,217-218` -> `:180,221-222`; `:70` `:51` -> `:54`;
    `:91` `:118-120` -> `:122-124`; `:113` `:149-151` -> `:153-155`; `:172-173` `:51-53`, `:191` -> `:53-55`, `:195`;
    `:254`, `:266` `:191` -> `:195`; `:392`, `:403`, `:415` `:273` -> `:276` (`:403` is inside an assertion message);
    `:10` "(a MAY, not a MUST)" -> "(no RFC keyword)".
  - Drop "unstable" from `:3`, `:293`, `:324`.
- Fixture `tests/fixtures/agents/v2/terminal_env_duplicate_names.py`: docstring says "Names MUST be unique". It
  should now be the non-conforming fixture for **213**. `tests/v2/cli/connection_setup/test_authentication.py:201-214`
  `test_terminal_env_duplicate_names_fails_auth_006_only` -> expect `{"ACP-AUTH-213"}`. Because 213 is ADVISORY, the
  fixture's run becomes *conformant*, so assert the verdict accordingly. Update the id/tier sets in
  `tests/v2/cli/_expectations.py` (`:37-40` block) and `tests/v2/test_registry.py`.
- New fixtures for 009-012 if adopted (built on `tests/fixtures/agents/v2/_base.py`):
  - 009: reports `unauthenticated`, accepts `auth/login`, then reports `authenticated`, with or without sending
    an update.
  - 010: sends two identical updates.
  - 011: reports `not_required` but gates `session/new` with `-32000`.
  - 012: reports `authenticated` with `accounts: []`.
  - The conforming v2 fixtures must also send an `auth/status_update` after login where they advertise
    `auth.status` and change state.
- `spec-tracker/maps/v2.toml`: re-cite E1-E6 and S1, S3-S7 at `@ 6cfd016a...`. Delete S2. Rewrite the E1, E2, E3,
  E6 reasons. Replace or rewrite S3 and S7. Add N1, N2 (if this unit owns it), N3 (optional).
- `README.md:339` lists `auth/status` with no "unstable" tag, so no change is needed unless 009/010 land (then add
  `auth/status_update`).
- Re-vendored schema: the auth `$defs` changed only in descriptions and `x-state`/`x-scope` hints, so validation
  of `auth/status` results does not change.

## Discrepancies

- **Completed RFD vs docs on advertising** (`get-auth-state.mdx:297` SHOULD advertise, vs `authentication.mdx:344`,
  where omission means no support). The docs govern, hence the S2 removal.
- **RFD `get-auth-state.mdx:313`** still says "after `authenticate` or `logout`" (v1 names). The v2 docs (`:494`) say
  `auth/login`/`auth/logout`. Cosmetic; the docs govern.
- **`AuthStatusUpdateNotification` schema description** carries only the "only when it differs" half. The "send when
  status changes" half is in the docs (`:494`). Not a conflict.
- **Retry table vs the "Idempotent" class** (`overview.mdx:273` vs `:283`): "no effect beyond the first" vs "may show
  the user a second login flow". This internal tension is why N2 is a ledger entry and not a row.
- **`ACP-AUTH-003` bundles a no-keyword half** ("subsequent `session/new` does not fail with `-32000`", basis
  `:197-199` and `schema.mdx:34-35`, no RFC keyword) into a CAPABILITY row. This predates the range and is
  unchanged by it. No change proposed; noted for awareness.

## Open questions

- **`x-deserialize-default-on-null` leniency** (routed from the extensibility report; `src/tck/v2/validation.py`
  carve-out 5, and ACP-AUTH-006's "`null` counts as omitted"). `AuthMethodTerminal.args`/`env` are typed `array`
  without `null` at base and target. Upstream `AGENTS.md:42` says the `x-deserialize-*` markers "are SDK leniency
  ... not protocol behavior". The generic omitted == `null` rule applies only to fields "whose schema allows
  `null`". My view: by the spec, an agent-sent `null` there is a schema violation, so the carve-out tolerates a
  sender defect. Dropping it is consistent with the docs, but it is a `validation.py`-wide change (every field
  carrying the hint), so it is a decision for the validation owner, not part of this unit. If it is dropped, remove
  "`null` counts as omitted" from 006's text.
- **Unadvertised `auth/status_update`**: `schema.mdx:2120` "Only sent by Agents that advertise the `auth.status`
  capability" has no RFC keyword. A passive ADVISORY negative is possible if wanted (shared with the v1 report's
  open question, so it would be a shared id).
- **E1/E2 "Deferred" depend on mock-client elicitation support.** If that support is ever planned, E1/E2 become row
  candidates that SKIP for agents that don't use URL elicitation for login. Route to whoever owns the mock client
  and elicitation.
- **Overlap S1 vs overview L1** (read-only `auth/status`): keep one, or cross-reference. Coordinate with the overview
  unit.
