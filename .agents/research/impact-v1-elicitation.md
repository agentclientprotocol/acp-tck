# Impact: v1 `docs/protocol/v1/draft/elicitation.mdx` (3ea94133 -> 6cfd016a)

Spec checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` at `6cfd016aa671d049c7ae35a0354f09b68168050c` (not pulled, per brief). Depth: diff mode. I read the whole doc at the target (194 lines).

## Answer

The doc has one hunk: line 111, "It must use another safe flow or fail the operation" became "It **MUST** use another safe flow or fail the operation". No line shifts, so every citation to this doc stays valid.

| Category | Count |
|---|---|
| unchanged | 9 (8 ledger entries citing this doc, 1 registry row `ACP-CLIENTCAP-003`) |
| citation-only change | 0 |
| changed text, tier or gate | 1 (the form-mode ledger entry) |
| removed | 0 |
| new registry rows | 0 |
| new deliberate non-requirements | 0 |

Decisions for the user: none that are blocking.

- Optional: widen the statement of the existing ledger entry to cover the new MUST (below). It stays a non-requirement and its reason is unchanged.
- The ledger citation pins are bumped globally (`docs/spec-updates.md:77-84`), so no per-entry pin edit is needed.

## Hunk

`git diff 3ea94133..6cfd016a -- docs/protocol/v1/draft/elicitation.mdx`, section "Creating an elicitation > Form mode" (inventory `spec-diff-v1.md:112,319-321`):

```
-fall back to form mode. It must use another safe flow or fail the operation.
+fall back to form mode. It **MUST** use another safe flow or fail the operation.
```

Target lines 105-111 (`elicitation.mdx:105-111`), full sentence: "Agents **MUST** use URL mode for sensitive interactions. If the Client does not support URL mode, the Agent **MUST NOT** fall back to form mode. It **MUST** use another safe flow or fail the operation."

This is the RFC 2119 keyword sweep. The old lowercase "must" was already an obligation, so the semantics are unchanged and only the keyword is now normative.

## Changed text (1)

**Ledger entry, `spec-tracker/maps/v1.toml:226-229`** (citation `elicitation.mdx:105-111`).

- Old statement: "Form mode MUST NOT be used to request secrets or credentials that grant access or authorize transactions, sensitive interactions MUST use URL mode, and an Agent whose Client does not support URL mode MUST NOT fall back to form mode."
- The citation range `105-111` is still exact at the target.
- Tier and gate: unchanged. It stays a deliberate non-requirement. Its two parts keep the same reasons:
  - "Not observable" for the semantic secret judgement. A form field's free text cannot be classified as a secret.
  - "Deferred" for the no-fallback half. The blocker is real: it needs a live elicitation, which means an MCP-stub-forwarded trigger and a mock client that advertises a mode and holds `elicitation/create`.
- Proposed edit, optional: append ", and in that case MUST use another safe flow or fail the operation" to the statement. The upstream sentence now carries a MUST for that tail. The tail sits in the same deferred half, because "another safe flow or fail" is the agent's own choice and is only observable after a live elicitation. The reason needs no change.

## Unchanged (9)

All cited line numbers hold at the target. The doc has a single one-line hunk, so nothing before or after it moved.

| Item | Target citation | Notes |
|---|---|---|
| `ACP-CLIENTCAP-003` (registry, `src/tck/v1/requirements.py:1303-1318`, MANDATORY) | `elicitation.mdx:40-47,54`, plus initialization.mdx:160-166 and subagents.mdx:95,157 | The rule is `elicitation.mdx:54` "Agents **MUST NOT** request a mode the Client has not advertised." Lines 40-47 are the capability semantics. Neither is in the hunk. The initialization.mdx anchor `#client-capabilities` is in a changed section, which is another unit's concern. |
| Ledger: no-request-unadvertised-mode + graceful fallback | `elicitation.mdx:54-55` | Deferred. Statement matches the target text. |
| Ledger: bind elicitation to connection/user | `elicitation.mdx:69-71` | Not observable. |
| Ledger: no credentials back over ACP | `elicitation.mdx:134-135` | Not observable. |
| Ledger: MUST NOT assume success | `elicitation.mdx:151-153` | Deferred. |
| Ledger: `elicitationId` uniqueness and `elicitation/complete` routing | `elicitation.mdx:158-163` (target text 157-164) | Deferred. |
| Ledger: no credentials in the URL, HTTPS | `elicitation.mdx:177-178` | Not observable. |
| Ledger: no clickable URLs in form fields | `elicitation.mdx:179-180` | Not decidable. |
| Ledger: same authenticated user | `elicitation.mdx:190-191` | Not observable. |
| Ledger `spec-tracker/maps/v1.toml:493` (replay does not reissue elicitation requests) and `:519` (child `elicitation/create` is judged by `ACP-CLIENTCAP-001..003`) | cite subagents/session docs, not this doc | Not affected by this hunk. |
| `src/tck/v1/protocol.py:132` mention of `elicitation/complete` | n/a | No citation to the doc. |

The `ACP-CLIENTCAP-003` text is not touched. The "-32602" sentence (`elicitation.mdx:166-167`, below) is not part of it.

## Doc rules with no registry row or ledger entry (all unchanged, untracked before and after)

Both groups are the same untracked before and after. Whether to add any is a separate, optional choice. None is caused by this update.

- `elicitation.mdx:17-22` and `:181-189`: Client obligations (identify the Agent, decline/cancel controls, review before sending, show host and obtain consent, no prefetch, secure context, highlight domain). They bind the Client, and the TCK is the client under test, not the agent. Not observable from the agent side.
- `elicitation.mdx:99-103,147-148`: Client/Agent validation and defaults SHOULDs, and `content` SHOULD conform. These need a live elicitation.
- `elicitation.mdx:166-167`: "Requests using a mode the Client has not advertised produce JSON-RPC `-32602`". The Client emits this error, so it is a client-side obligation. It is not agent-observable, and the mock client answers `-32601` for all agent->client requests (`docs/mock-client.md:11`).

The `docs/requirements.md` coverage rules may still want these in the ledger. I checked `docs/requirements.md` and `docs/spec-updates.md` only by grepping for client-side conventions and found none, so this is for the orchestrator to judge, not a finding about this update.

## Related changes outside this doc (not this unit's work)

- `docs/protocol/v1/draft/schema.mdx` hunks at `CreateElicitationRequest` and `CreateElicitationResponse` (inventory `spec-diff-v1.md:482-483`). I checked what changed: SHOULD keyword sweeps for unknown-mode / unknown-action / unknown-property-schema preservation, a `{}` escape fix, and "MUST be primitive types". None affects a tracked row or entry. The doc's own link to `schema#elicitation%2Fcreate` (`elicitation.mdx:193`) is a changed section but needs no row change.
- `docs/rfds/elicitation.mdx` (Completed RFD, so docs govern): removed the "reader tolerance for malformed `type`/`properties`" text, and added v2 notes (`pattern` removed, unknown action handled as `cancel`, `-32601` for no capability). No v1 requirement depends on the removed tolerance text: `grep` finds no registry row or ledger entry on `requestedSchema` tolerance. The v2 notes belong to the v2 impact units.
- `elicitation.mdx:193` links to `schema#elicitation%2Fcreate`. Cross-unit link fan-out (initialization, overview, security, subagents) is handled by their own units.

## Test impact

- No test, fixture or CLI expectation changes for this doc.
- `ACP-CLIENTCAP-003`'s conformance test (judging that no `elicitation/create` arrives when no mode is advertised) is unaffected.
- Optional ledger statement widening touches only `spec-tracker/maps/v1.toml`. It needs no code change, but check that any spec-tracker test asserting ledger statements verbatim still passes after a statement edit (I did not run tests).
- Docs: `README.md:295` ("Client-capability negatives") and `docs/mock-client.md:11` need no change.

## Discrepancies

None found. The docs, the schema hunks and the Completed RFD agree on this rule. The RFD's own text is "Agents MUST NOT assume an elicitation succeeds" and the docs match it.

## Open questions

- Should the ledger entry at `v1.toml:226-229` be widened to name the new "MUST use another safe flow or fail the operation" tail, or left as is because the existing "no fallback" wording already covers the deferred half? Either is conformant with `docs/requirements.md`. My lean is to widen it, so the statement matches the MUST that now exists.
- The client-side rules above (user interaction and URL security) are not in the ledger. Does the ledger policy require them? Out of scope for this update.
