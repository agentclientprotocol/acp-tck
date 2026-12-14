# Impact: v1 `docs/protocol/v1/draft/authentication.mdx` (spec 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (checkout HEAD, not
pulled per the common brief), base `3ea94133`; `docs/docs.json` at both revisions; acp-tck working tree on branch
`spec-update-6cfd016` (`src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, vendored base schema
`src/tck/v1/schema/schema.unstable.json`, `src/tck/v1/conformance/test_authentication.py`). SDKs not needed (no
runtime question the docs leave open).
**Confidence:** high for classifications and citations; medium for the proposed new rows (they rest on
inferences from state semantics, flagged as decisions).

## Answer

The doc gained a full "Authentication status" section (target lines 235-438) that states in the docs everything
the TCK previously took from the Draft `get-auth-state` RFD. That RFD is **Completed** at the target
(`docs/docs.json:281`, group "Completed"; Draft at base). The `auth/status` wire shapes are structurally identical
to base (only descriptions changed: "**UNSTABLE**" banners dropped, docs links added); the defs are now also in the
stable `schema/v1/schema.json`. The other hunks are a one-sentence intro addition and the RFC 2119 capitalisation of
client-side or pure-MAY sentences (`:186`, `:200`, `:228`, `:232`), which bind no agent rule the TCK tests.

Counts (6 rows + 8 ledger entries attributed to the doc or the RFD):

| Category | Items |
|---|---|
| unchanged | 0 |
| citation-only change | rows `ACP-AUTH-002`, `003`, `004`, `005`, `007`, `008`; ledger L1, L4, L5, L6, L8 (terminal `env`) |
| changed text / tier / gate | none in tier or gate; ledger L3 and L7 need their **reasons** rewritten (stale or wrong at target), see decisions |
| removed | ledger L2 ("SHOULD advertise `auth.status`"): no longer stated in the docs |
| new (proposed rows) | up to 4 candidates, all decisions: `ACP-AUTH-009` (update after `authenticate`), `ACP-AUTH-010` (no duplicate updates), `ACP-AUTH-011` (`not_required` vs `-32000`), `ACP-AUTH-012` (`authenticated` implies a listed, active account); plus an optional widening of `ACP-AUTH-007` |
| new deliberate non-requirement | 1 proposed (state semantics / agent-held accounts) |

**Decisions for the user**

1. **L2 removal**: delete the ledger entry "SHOULD advertise `auth.status`" (docs now define omission as non-support;
   the SHOULD survives only in the Completed RFD, which is not tracked). Recommended: delete.
2. **No retier of `ACP-AUTH-007`/`008`**: the RFD tier cap no longer applies, but 007 is already `CAPABILITY`
   (a docs MUST behind a real gate) and 008's source sentence has no RFC 2119 keyword, so `ADVISORY` stays. Confirm.
3. **L7 ("SHOULD send `auth/status_update` on change")**: its reason says "a Draft-RFD SHOULD ... Revisit if the RFD
   stabilizes" — that condition is now met. Either rewrite the reason, or replace the entry with ADVISORY rows
   `ACP-AUTH-009` (+ optionally `ACP-AUTH-010`). Recommended: add `009`, keep the "only when it differs" half as a
   passive sub-check `010` or in the ledger.
4. **L3 ("SHOULD list configured accounts / mark active")**: its reason ("an empty or unmarked list proves nothing")
   is not right at the target, because `state: "authenticated"` is defined as "Credentials are configured". Either
   rewrite the reason or add ADVISORY row `ACP-AUTH-012`. Recommended: add the row; the doc says plainly that
   `authenticated` means credentials are configured.
5. **`ACP-AUTH-011`** (`not_required` but `session/new` fails `-32000`): new ADVISORY consistency row. Optional.
6. **Widen `ACP-AUTH-007`** to also call `auth/status` after `authenticate`/`session/new` (doc: "MUST accept
   `auth/status` at any time after `initialize`"). Optional; same rule, same id.
7. **Merge L4 and L5** (both "no secrets in account fields")? Cosmetic; optional.

## Citation-only changes

All of `authentication.mdx` after base line 10 shifts by +1 up to base line 232 (the intro gained one line). Remaps
verified by reading both revisions.

| Id | Old citation (base) | New citation (target) | Notes |
|---|---|---|---|
| `ACP-AUTH-002` | `authentication.mdx:126-128` | `authentication.mdx:127-129` | Text still lowercase "An Agent may advertise a `terminal` method only when this capability is `true`" (`:128-129`). The schema MUST (`AuthMethodTerminal` description) still governs; its other citation `initialization.mdx:123-127` is the initialization researcher's (target lines unchanged, `MAY` capitalised at `:125-126`). |
| `ACP-AUTH-003` | `authentication.mdx:136-167,187-188` | `authentication.mdx:137-168,188-189` | — |
| `ACP-AUTH-004` | `authentication.mdx:74-76,196-219` | `authentication.mdx:75-77,197-220` | Hunk at `:200` ("Clients **SHOULD** only call it after verifying...") is a client rule. `AgentAuthCapabilities` change is only the `status` description; `LogoutCapabilities`/`LogoutRequest` unchanged (checked against the vendored base schema). |
| `ACP-AUTH-005` | `authentication.mdx:46-48` | `authentication.mdx:47-49` | Inventory's `InitializeResponse` change is only `protocolVersion`'s description ("should" -> "SHOULD"); `authMethods` unchanged. |
| `ACP-AUTH-007` | `initialization.mdx:376-380; ...; docs/rfds/get-auth-state.mdx:299,303 (Draft RFD)` | `docs/protocol/v1/draft/authentication.mdx:286,290-299,321-324,331,333; docs/protocol/v1/draft/initialization.mdx:420-423;` schema pointers unchanged (`AgentAuthCapabilities/properties/status`, `AuthStatusRequest`, `AuthStatusResponse`); RFD either dropped or kept as `docs/rfds/get-auth-state.mdx:299,303 (Completed RFD)` secondary | Docs now state both halves: `:331` "Agents that advertise `agentCapabilities.auth.status` **MUST** accept `auth/status` at any time after `initialize`." and `:333` "The Agent **MUST NOT** reject the request with `-32000` (Authentication required), because Clients call it to learn whether authentication is required." The schema `AuthStatusRequest` description says the same. Tier `CAPABILITY` / gate `agentCapabilities.auth.status` unchanged (docs MUST behind a real gate). Row text has no "Unstable" wording; nothing to strip. |
| `ACP-AUTH-008` | `schema AuthState; docs/rfds/get-auth-state.mdx:160-161 (Draft RFD)` | `docs/protocol/v1/draft/authentication.mdx:341-346,352; schema/v1/schema.unstable.json#/$defs/AuthState`; RFD optional as `docs/rfds/get-auth-state.mdx:160-161 (Completed RFD)` | `:352` "Values that begin with `_` are reserved for implementation-specific extensions. Other values that are not in the table are reserved for future ACP variants." No RFC 2119 keyword binds the agent, so `ADVISORY` stays even without the RFD cap (decision 2). |

Ledger entries, citation-only (all currently `... (Draft RFD) @ 3ea94133...`):

| # | Statement (current) | New citation | Reason re-derived |
|---|---|---|---|
| L1 | "Calling `auth/status` MUST NOT modify any agent state." | `docs/protocol/v1/draft/authentication.mdx:333; schema/v1/schema.unstable.json#/$defs/AuthStatusRequest`. Suggested statement wording: "`auth/status` is read-only: the Agent MUST NOT change any of its state when it handles the request." | Still valid: the client cannot enumerate agent state. Note an `auth/status_update` after `auth/status` is not evidence of a state change: `:335` lets a slow check answer `unknown` and notify later. |
| L4 | "`auth/status` `accounts` MUST NOT include secrets." | `docs/protocol/v1/draft/authentication.mdx:413; schema/v1/schema.unstable.json#/$defs/AuthAccount`. Text widened at target: "Agents **MUST NOT** put secrets, such as API keys or tokens, in any field." | Still valid: the TCK cannot tell a secret from display text. |
| L5 | "An `AuthAccount` `description` MUST NOT contain credentials." | `schema/v1/schema.unstable.json#/$defs/AuthAccount/properties/description` ("Agents MUST NOT put credentials in this field"); `docs/protocol/v1/draft/authentication.mdx:413` | Still valid. Now a special case of L4 ("any field"); merge is optional (decision 7). |
| L6 | "Agents SHOULD keep `auth/status` fast ... SHOULD return `unknown` rather than guess." | `docs/protocol/v1/draft/authentication.mdx:335,350` | Still valid: no time bound is given ("respond quickly", "a long time"), and "guessing" is internal to the agent. |
| L8 | "A terminal auth method's `env` values SHOULD NOT contain secrets." (`authentication.mdx:194`) | `docs/protocol/v1/draft/authentication.mdx:195` | Unchanged text; still not observable. |

## Changed reasons (ledger L3, L7)

**L3** — "Agents SHOULD list the accounts and credentials they have configured in `auth/status` `accounts`, and
SHOULD mark the ones in effect with `active: true`." New citation `docs/protocol/v1/draft/authentication.mdx:411`
("Agents **SHOULD** list the accounts and credentials they have configured, including API keys, and **SHOULD** mark
the ones in use with `active: true`."), schema `AuthStatusResponse/properties/accounts`. The rule is unchanged, but
the reason "an empty or unmarked list proves nothing" does not hold for the `authenticated` case: `:343` defines
`authenticated` as "Credentials are configured", and `:350` says an Agent "reports `authenticated` when the accounts
it uses by default are usable". So `authenticated` with no entries, or with entries but none `active: true`, means
the SHOULD was not followed. Either add `ACP-AUTH-012` (below) and narrow the ledger to the rest ("which accounts
exist" is still not observable), or rewrite the reason. Caveat recorded in the Completed RFD only
(`get-auth-state.mdx:311` point 8 and the FAQ "How does this relate to the providers API?"): credentials the
*client* supplied through the providers API are not listed, and whether they count toward `state` is left open. The
TCK client never supplies providers, so that case does not arise for it.

**L7** — "Agents SHOULD send `auth/status_update` when their status changes (including after `authenticate` or
`logout`), and only when it differs from the last one sent on the connection." New citation
`docs/protocol/v1/draft/authentication.mdx:434` ("They **SHOULD** send it when their status changes, including
after `authenticate` or `logout`, and **SHOULD** only send it when the reported status differs from the last one
sent on the connection."); schema `AuthStatusUpdateNotification` (states only the second half). The current
reason's premise ("a Draft-RFD SHOULD ... Revisit if the RFD stabilizes") is stale: it is a docs SHOULD now, so a
row would be `ADVISORY` and its result never affects the verdict, which makes the "no deadline" objection weaker.
Re-derived observability:

- *Send on change after `authenticate`*: observable when `--tck-auth-method` is given and a fresh unauthenticated
  connection reports `state: "unauthenticated"`. After a successful `authenticate`, if a second `auth/status`
  returns a different snapshot, the status changed, so an `auth/status_update` was due. Inconclusive (SKIP) when the
  agent was already `authenticated` (stored credentials persist across connections) or the second snapshot is
  unchanged. The real limit: the spec gives no deadline, so a FAIL means "not within the quiet period". That is
  acceptable for `ADVISORY`, but it is the user's call.
- *After `logout`*: same, only under `--allow-logout` (destructive).
- *Only when different*: passively observable on any connection: two consecutive `auth/status_update`
  notifications with equal snapshots break the SHOULD. Rarely triggered (most runs see 0-1 updates).

Proposal: replace L7 with `ACP-AUTH-009` (+ optional `ACP-AUTH-010`), or keep it with this reason: "Not
conclusive: the spec gives no deadline for the notification, and a change can only be provoked with
`--auth-method` from an unauthenticated start, or with the destructive `--allow-logout`."

## Removed

**L2** — "An agent that supports `auth/status` SHOULD advertise `auth.status` in `agentCapabilities`." (cited
`docs/rfds/get-auth-state.mdx:297 (Draft RFD)`). The docs that absorbed the RFD do not carry this SHOULD. They make
the capability definitional: `authentication.mdx:286` "If `agentCapabilities.auth.status` is omitted or `null`, the
Agent does not support `auth/status` and Clients **MUST NOT** call it. Supplying `{}` means the Agent supports
`auth/status` and can send `auth/status_update`." (schema `AgentAuthCapabilities/properties/status` says the same).
The sentence survives only at `docs/rfds/get-auth-state.mdx:297` (Completed RFD). Completed RFDs are not tracked,
and the docs supersede it. Recommended: delete the entry (decision 1). If kept, re-cite as `(Completed RFD)`; its
reason is still valid (an unadvertised method cannot be probed: `:286` client MUST NOT).

## New (proposed rows; all decisions)

Ids continue v1's AUTH area at 009. Rule B: the v2 authentication researcher will likely find the same rules in the
v2 doc. Coordinate so one rule gets one id in both versions.

**`ACP-AUTH-009`** (`ADVISORY`, `capability=None`; the test gates itself on the `agentCapabilities.auth.status`
marker, since a `CAPABILITY` tier would be wrong for a SHOULD). Text: "When `auth.status` is advertised and a
successful `authenticate` changes the `auth/status` snapshot (from `unauthenticated` before to a different one
after), the agent sends an `auth/status_update` carrying the new snapshot." Citation:
`docs/protocol/v1/draft/authentication.mdx:434; schema/v1/schema.unstable.json#/$defs/AuthStatusUpdateNotification`.
Test: connection with `authenticate=False`, `auth/status` (SKIP unless `state == "unauthenticated"`); then
`authenticate` with `--tck-auth-method` (SKIP if not given or if it errors); then `auth/status` again (SKIP if the
snapshot is unchanged). Then use `wait_for_message` over the transcript since the `authenticate` request, with the
quiet period, for a `method == "auth/status_update"` notification whose `state` differs from the pre-auth state.
FAIL if none arrives. Also validate the notification against `AuthStatusUpdateNotification` (the schema-shape half
is already MANDATORY under `ACP-SCHEMA-001` when it falls inside that row's exchange).

**`ACP-AUTH-010`** (`ADVISORY`, optional). Text: "No two consecutive `auth/status_update` notifications on one
connection carry equal snapshots (`state` and `accounts`, omitted `accounts` = `[]`, `_meta` ignored)." Citation
`authentication.mdx:434`, schema `AuthStatusUpdateNotification`. Test: passive check over the auth-status tests'
connections. SKIP when fewer than two updates are seen. Ambiguity: whether an `auth/status` *response* counts as
"the last one sent" is not said, so compare notifications only.

**`ACP-AUTH-011`** (`ADVISORY`, optional). Text: "When `auth/status` reports `not_required`, `session/new` on the
same connection does not fail with `-32000` (authentication required)." Citation
`docs/protocol/v1/draft/authentication.mdx:345,348` (":345 `not_required` | No authentication is needed";
":348 For `authenticated` and `not_required`, the Client can create a session."). No RFC 2119 keyword, hence
`ADVISORY`. Only `not_required` is judged: `authenticated` "does not guarantee that they are valid" (`:343`), so
`-32000` after `authenticated` is legitimate. Test: fresh connection with `authenticate=False`, `auth/status`,
SKIP unless `not_required`, then `session/new`. FAIL only on `-32000` (other failures are `ACP-SESSION-001`'s
concern).

**`ACP-AUTH-012`** (`ADVISORY`, optional; replaces part of L3). Text: "When `auth/status` reports `authenticated`,
`accounts` lists at least one entry and at least one entry has `active: true`." Citation
`docs/protocol/v1/draft/authentication.mdx:343,350,411`. Test: reuse `_fresh_auth_status`. SKIP unless `state ==
"authenticated"`. FAIL if `accounts` is missing or empty, or no entry has `active: true`. A risk the user should
weigh: an agent may count credentials it cannot describe as configured. The docs give no exception, though.

**`ACP-AUTH-007` widening** (optional, same id): add a second bound test that calls `auth/status` on the
authenticated `connected_agent` connection after `session/new` (and after `authenticate` when
`--tck-auth-method` is given), and expects a schema-valid result. The basis is `:331` "at any time after
`initialize`". `CAPABILITY`, gate `agentCapabilities.auth.status`.

## New deliberate non-requirement (proposed)

```toml
[[not_requirement]]
citation = "docs/protocol/v1/draft/authentication.mdx:339-346,350,356,412 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "`auth/status` `state` reflects whether the Agent can start a session with its default configuration without sign-in (an Agent with several accounts reports `authenticated` when the ones it uses by default are usable), and `accounts` lists only credentials the Agent itself holds, omitting missing ones or ones that need sign-in."
reason = "Not observable: the TCK cannot see the agent's credentials or their validity; only the `not_required` and `authenticated` consistency checks (ACP-AUTH-011/012, if adopted) are observable."
```

(If `011`/`012` are not adopted, drop the reason's last clause.) Not proposed for the ledger, because they are
client rules or pure MAYs: `:286`/`:414`/`:415` client MUST NOTs, `:352` "Clients **MUST** treat a `state` they do
not recognize as `unknown`", `:348`/`:436` client MAYs, `:416` client SHOULD NOT, `:228` Agents **MAY** (active
sessions after logout), `:186` Clients **MAY**, `:331` "Clients **MAY** call it more than once".

## Test impact

- `src/tck/v1/requirements.py`: line remaps for `ACP-AUTH-002/003/004/005`; new primary citations for
  `ACP-AUTH-007/008`, with the RFD dropped or relabelled `(Completed RFD)`. `ACP-AUTH-007` swaps
  `initialization.mdx:376-380` for `:420-423`. Tiers and gates unchanged. Any new rows `ACP-AUTH-009..012`.
- `src/tck/v1/conformance/test_authentication.py:2` module docstring says "the unstable `auth/status` query":
  drop "unstable". No assertion changes for the existing tests.
- `spec-tracker/maps/v1.toml`: re-cite L1, L3-L6, L8 at `@ 6cfd016a...`; delete L2; rewrite or replace L7 (and
  L3 if `012` is adopted); optionally merge L4/L5; add the new entry above.
- New rows would need fixtures under `tests/fixtures/agents/v1/` (built on `_base.py`, which already gates
  `auth/status` on the capability at `_base.py:191-192`). Each conforming/non-conforming pair: `009` reports
  `unauthenticated`, accepts `authenticate`, then reports `authenticated` with or without sending an update. `010`
  sends two identical updates. `011` reports `not_required` but gates `session/new` with `-32000`. `012` reports
  `authenticated` with `accounts: []`. Also new CLI cases in `tests/v1/cli/connection_setup/test_authentication.py`,
  and the CLI id-set expectations for any fixture whose advertised capabilities make the new ids run.
- `README.md` "What is covered" (`:293-294`) lists `auth/status` without "(unstable)". It would need
  `auth/status_update` added only if `009`/`010` land.
- Re-vendored schema: the `auth/status` defs are structurally identical to base (descriptions only), so
  `validate_agent_response("auth/status", ...)` behaviour does not change.

## Discrepancies

- **Completed RFD vs docs on advertising**: `get-auth-state.mdx:297` "The agent SHOULD include `auth.status` ...
  if it supports the `auth/status` method" vs `authentication.mdx:286`, where omission *means* no support. The docs
  govern, so L2 is removed.
- **RFD stage history vs `docs.json`**: the RFD's revision history (`get-auth-state.mdx:391`) says "2026-11-20:
  Moved to Preview", but base `docs/docs.json` placed it under Draft. Labels follow `docs.json` (base Draft, target
  Completed). No TCK effect.
- **Schema `AuthStatusUpdateNotification` description** carries only the "SHOULD only send when it differs" half.
  The "SHOULD send when status changes" half is in the docs (`:434`) and the RFD only. Not a conflict; cite the docs.
- **Removed RFD tolerance text** (`get-auth-state.mdx:192`: "a receiver ignores a malformed value, or skips a
  malformed entry" is gone) while the schema still marks `accounts` with `x-deserialize-skip-invalid-items` /
  `x-deserialize-default-on-error`. The TCK deliberately does not honour skip-invalid-items
  (`src/tck/v1/validation.py:30`), so `ACP-AUTH-007` fails a malformed account entry. Unchanged from base; noted
  only because the RFD sentence that motivated tolerance was deleted.

## Open questions

- **Unadvertised `auth/status_update`**: `authentication.mdx:286`/`:434` and the schema `AgentNotification` variant
  ("Only sent by Agents that advertise the `auth.status` capability") imply that an agent without `auth.status` does
  not send `auth/status_update`. No RFC 2119 keyword says so. A passive ADVISORY negative, like the
  `ACP-CLIENTCAP-*` negatives (though those are client capabilities), is possible. Route to the user if wanted;
  not proposed above.
- **Rule B coordination**: proposed ids `ACP-AUTH-009..012` should match whatever the v2 authentication researcher
  proposes for the same rules (v2 already uses `206/208/210/211` for v2-only rules).
