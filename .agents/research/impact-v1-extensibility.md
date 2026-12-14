# Impact: v1 `docs/protocol/v1/draft/extensibility.mdx` (core doc), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (checkout HEAD, base
3ea94133bb4e7cfdb1105df75660ff83e66acf62); acp-tck `src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`,
`src/tck/v1/conformance/test_{extensibility,jsonrpc}.py`, `src/tck/v1/validation.py` on branch `spec-update-6cfd016`.
Reference SDKs not consulted (no rule here depends on behaviour the spec leaves implicit beyond what ACP-JSONRPC-005
already documents).
**Confidence:** high. Two one-line keyword hunks, no line shifts in the doc, and the deciding text is unambiguous.

## Answer

The diff only capitalizes two keywords: line 37 (`Clients may` -> `Clients **MAY**`) and line 84 (`it should respond`
-> `it **SHOULD** respond`). Both hunks replace one line with one line, so every line number in the doc stays the same.
I re-checked every rule the doc states and every row and ledger entry that cites it (core-doc escalation).

| Category | Count | Items |
| --- | --- | --- |
| unchanged | 4 | ACP-EXT-002, ACP-META-001, ACP-SCHEMA-002; 2 ledger entries (`extensibility.mdx:117`, `:97,117`) counted as 1 group |
| citation-only change | 2 | ACP-EXT-001, ACP-JSONRPC-005 (only their `overview.mdx` co-citations move; extensibility lines unchanged) |
| changed text, tier unchanged (keyword only) | 1 | ACP-JSONRPC-004 (`should` -> **SHOULD** at :84; ADVISORY already correct) |
| removed | 0 | |
| new | 0 caused by this diff; 1 pre-existing gap proposed (ACP-META-002, decision) | |
| new deliberate non-requirement | 0 | (line 37 `Clients **MAY**` binds clients and is a pure MAY: no ledger entry, per requirements.md ledger rules) |

**No retier.** The tiers asked about are confirmed:
- ACP-JSONRPC-004 stays ADVISORY. `extensibility.mdx:84` now says **SHOULD**, and `error.mdx:43` already said
  **SHOULD**.
- ACP-JSONRPC-005 stays ADVISORY. The spec is still silent on it.
- ACP-EXT-001 stays MANDATORY. It rests on JSON-RPC request/response, `extensibility.mdx:69` **MUST** and
  `overview.mdx:14`, not on line 84.
- ACP-META-001 stays ADVISORY. The `traceparent` SHOULD was already in capitals, and the new MAY binds clients.

**Decisions for the user:**
1. (Optional, cosmetic) Change the row text and test docstrings that quote a lowercase "should" to **SHOULD**. Target
   `overview.mdx:8` adds an RFC 2119/8174 clause: keywords count "when, and only when, they appear in all capitals". A
   quoted lowercase "should" now reads as non-normative.
2. (Pre-existing gap, not caused by this diff) Choose one: add an ADVISORY row ACP-META-002 for the reserved
   trace-context keys, or add a ledger entry, or leave it as is. See "New".

## Unchanged

| Id / entry | Tier | Cited lines (target = base) | Deciding text at target |
| --- | --- | --- | --- |
| ACP-EXT-002 | ADVISORY | `extensibility.mdx:113` | "Unlike with custom requests, implementations **SHOULD** ignore unrecognized notifications." |
| ACP-META-001 | ADVISORY | `extensibility.mdx:10-14,37-43`; schema `PromptRequest/properties/_meta` | 10-14: types that define `_meta` can carry custom info. 37-41: trace keys "**SHOULD** be reserved for W3C trace context" (already capitals at base). The hunk at 37 changes only the first sentence, "Clients **MAY** propagate fields to the agent for correlation purposes, such as `requestId`". That is client-side, so no agent-side tier change. The schema `_meta` description on `PromptRequest` is unchanged at target ("Implementations MUST NOT make assumptions about values at these keys."). |
| ACP-SCHEMA-002 | ADVISORY | `extensibility.mdx:10-14,43` | 43: "Implementations **MUST NOT** add any custom fields at the root of a type that's part of the specification." Unchanged. The ADVISORY rationale (the allowed-keys union is an approximation) still holds. |
| ledger `extensibility.mdx:117` (reverse-DNS naming) | n/a | 117 | Unchanged text. Only the `@` pin moves when the pin is bumped. |
| ledger `extensibility.mdx:97,117` (advertise custom capabilities) | n/a | 97, 117 | Unchanged text. Only the `@` pin moves. |

Other rules in the doc that have no row and are correctly not tracked:
- 56: "implementations **MAY** expose and call custom JSON-RPC requests as long as their name starts with an underscore".
  This is a pure MAY. Its name constraint is already enforced through ACP-SCHEMA-001: `validation.py:284-297` passes
  `_`-prefixed methods and flags any other unknown agent-sent method.
- 117 MCP link: no requirement.
- 136: no requirement.

## Citation-only change

The extensibility lines these rows cite are unchanged. Their co-citations in `overview.mdx` shift because upstream added
text to `overview.mdx`, including the new RFC 2119 paragraph at line 8. `spec-impact --fix` should remap these. If it
lists them under "Needs review", these are the correct targets:

| Id | Old citation | New citation (target) | Text at target |
| --- | --- | --- | --- |
| ACP-EXT-001 | `extensibility.mdx:47,56,69,84; overview.mdx:10-12` | `extensibility.mdx:47,56,69,84; overview.mdx:12-14` (`#communication-model`) | overview 12/14: "The protocol follows the JSON-RPC 2.0 specification ..." / "Methods are request-response pairs that expect a result or error." extensibility 69: "Upon receiving a custom request, implementations **MUST** respond accordingly with the provided `id`". |
| ACP-JSONRPC-005 | `overview.mdx:238-242; extensibility.mdx:84-96; spec silent ...` | `overview.mdx:314-318` (`#error-handling`); `extensibility.mdx:84-96` unchanged | overview 314-318: "All methods follow standard JSON-RPC 2.0 error handling" plus the three bullets. Still nothing on the connection staying usable: grep for "usable"/"connection ... open" in `overview`, `error`, `extensibility`, `transports` finds nothing. Keep "spec silent" and ADVISORY. |

Optional cosmetic change to ACP-EXT-001 row text: `only the specific -32601 code is a "should"` -> `a **SHOULD**` (see
decision 1).

## Changed text, tier unchanged

**ACP-JSONRPC-004** (ADVISORY, `error.mdx:41-43; extensibility.mdx:84-96`)
- Old `extensibility.mdx:84`: "If the receiving end doesn't recognize the custom method name, it should respond with
  the standard "Method not found" error".
- New `extensibility.mdx:84`: "... it **SHOULD** respond with the standard "Method not found" error".
- `error.mdx:43` (unchanged at target; the error.mdx hunks start at line 44): "A receiver that does not implement a
  method, or receives a capability-gated method it did not advertise, **SHOULD** respond with `-32601`."
- The two docs now agree on an explicit SHOULD, so ADVISORY is correct. Both citations stay as written.
- Row text `Only the code is a "should"` could read **SHOULD** (decision 1).

## New

None introduced by this diff. One pre-existing gap surfaced by the full-doc re-check:

**Reserved trace-context keys**, `extensibility.mdx:37-41`: "The following root-level keys in `_meta` **SHOULD** be
reserved for W3C trace context ...: `traceparent`, `tracestate`, `baggage`."
- No row and no ledger entry covers it. ACP-META-001 mentions it only as context: the TCK *sends* `traceparent`. The
  ledger has only the security.mdx:42 credentials entry for these keys.
- The rule binds every implementation that emits `_meta`, so it binds agents too.
- **Proposed row**:
  - Id: `ACP-META-002`.
  - Tier: ADVISORY, because it is a SHOULD.
  - Capability: none.
  - Text: "When an agent-emitted `_meta` (root level) carries `traceparent`, `tracestate` or `baggage`, the value is
    W3C trace-context shaped: `traceparent` a string matching `^[0-9a-f]{2}-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$`,
    `tracestate`/`baggage` strings. SKIPs when no agent message carries these keys."
  - Citation: `docs/protocol/v1/draft/extensibility.mdx:37-41`.
  - Observation: scan every message from a full exchange, in the same pass ACP-SCHEMA-002 already uses.
  - Most agents will SKIP.
- **Alternative**: a ledger entry. A pure "not observable" reason would be wrong, because it is partly observable.
  An honest reason would be: "a format check only approximates 'reserved for'; the keys are rarely emitted".
- The user decides whether this is worth a row. It is outside this diff, so it can also be deferred.

## Test impact

- No change to tiers, ids, verdict behaviour, fixtures or CLI test id sets.
- Citation text only: ACP-EXT-001 and ACP-JSONRPC-005 `overview.mdx` line ranges, plus the `@` pin bump on all rows and
  on the two ledger entries.
- Optional docstring wording ("should" -> **SHOULD**):
  - `src/tck/v1/conformance/test_jsonrpc.py:90`
  - `src/tck/v1/conformance/test_extensibility.py:22`
  - the row text of ACP-JSONRPC-004 and ACP-EXT-001
- `test_extensibility.py:58` already says SHOULD.
- If ACP-META-002 is accepted: a new test in `test_extensibility.py`, and the conforming fixture either emits no trace
  keys (SKIP) or emits a valid `traceparent`. Then decide whether the CLI id-set expectations list it as SKIPPED.

## Discrepancies

None for this doc. Adjacent observation, outside this unit and for the schema unit:
- In the target `schema.unstable.json`, 27 `$defs` (elicitation, cursor, state-update, `Notice` types) use a different
  `_meta` description: "Omitted and `null` are equivalent and mean no metadata. Implementations MUST NOT assign meaning
  to keys they do not recognize."
- The other 173 defs, including `PromptRequest`, keep "MUST NOT make assumptions about values at these keys".
- The variant already existed at base (21 occurrences, 23 at target).

## Open questions

- Should ACP-META-002 (reserved trace keys) be added, ledgered, or left alone? This is a pre-existing gap and is not
  required by this diff.
