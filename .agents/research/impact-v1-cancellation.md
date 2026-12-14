# Impact: v1 `docs/protocol/v1/draft/cancellation.mdx` (3ea94133 -> 6cfd016a)

Spec checkout: `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`, base `3ea94133`, target `6cfd016a` (= main HEAD). Mode: diff (whole doc read; hunks plus dependent rules checked).

## Answer

The doc changed by four wording-only hunks: the title (`Cancellation` -> `Request Cancellation`) and the `-32800` code name (`Request Cancelled`/`Cancelled` -> `Request cancelled`, three prose places plus the mermaid label). No rule, keyword, tier or gate changed, and **no line moved** (the file is 70 lines at both revisions, no insertions or deletions), so the line citations in the registry still point at the same text.

Counts: unchanged 2 (`ACP-JSONRPC-006`, `ACP-JSONRPC-007`, both also unchanged in text and citation), citation-only 0, changed 0, removed 0, new 0, new non-requirement 1 (optional, pre-existing gap, not caused by this update).

Confirmed: this is citation-neutral. Decisions for the user: only whether to add the optional v1 ledger entry below (see Open questions); no retier.

Nuance on `ACP-JSONRPC-007`: its row text already says `-32800 (Request cancelled)`, which now matches the docs, the schema `ErrorCode` entry and `error.mdx`. No edit needed. Its citation lists `schema/v1/schema.unstable.json#/$defs/CancelRequestNotification` and `#/$defs/ErrorCode`; both pointers still exist at the target. The inventory flags them "changed" only because of description-text edits (below), not a shape change.

## Hunks (git diff 3ea94133..6cfd016a -- docs/protocol/v1/draft/cancellation.mdx)

| Target line | Section | Old -> new |
|---|---|---|
| 2 | front matter | `title: "Cancellation"` -> `"Request Cancellation"` |
| 22 | `$/cancel_request` notification | `` [`-32800` (Request Cancelled)](/protocol/v1/draft/schema#errorcode) `` -> `(Request cancelled)` |
| 37 | Internal cancellation | `` `-32800` (Cancelled) error response `` -> `` `-32800` (Request cancelled) error response `` |
| 66 | Example: cascading cancellation flow (mermaid) | `error -32800 "Cancelled"` -> `error -32800 "Request cancelled"` |

Section headings (`##`) are unchanged, so no in-page or inbound `#anchor` changes; nothing in the doc links to its own page title. Dependent schema text changed in the same spirit: `CancelRequestNotification` description (`schema/v1/schema.unstable.json:102`, "(Cancelled)" -> "(Request cancelled)", doc link label "Cancellation" -> "Request Cancellation") and the `$defs/CancelRequestNotification` description (link label only). `ErrorCode`'s `-32800` entry (`schema.unstable.json:4825-4828`, title "Request cancelled", `const: -32800`) is unchanged; the `ErrorCode` "changed" flag comes from the new `-32003`/`-32004` codes, which are not relevant here.

## Classification of rules in the doc (whole doc)

| # | Rule (target line) | Tier in spec | Registry / ledger | Status |
|---|---|---|---|---|
| 1 | Cancellation is optional; an implementation that cannot implement it may ignore `$/cancel_request` (14) | optional | `ACP-JSONRPC-006` (cites 12-14), `ACP-JSONRPC-007` (the "does not support ... finishes normally also satisfies" clause) | unchanged |
| 2 | Receiver MAY cancel the request activity and nested activities (18) | MAY | none (not testable beyond 007) | unchanged |
| 3 | Receiver MAY finish pending notifications before responding (19) | MAY | none | unchanged |
| 4 | Receiver MUST send one response: valid data (e.g. `cancelled` stop reason / outcome) or error `-32800` (20-22) | MUST (when the implementation supports cancellation) | `ACP-JSONRPC-007` (cites 16-22), MANDATORY, SKIPs when not exercised | unchanged (name text only) |
| 5 | Calling side MAY wait for the response (24) | MAY | none | unchanged |
| 6 | Per-feature cancellation MAY exist, e.g. prompt turn (26) | MAY | `ACP-CANCEL-001/002` cite `prompt-turn.mdx` | unchanged |
| 7 | Internal cancellation: executing party SHOULD send the same `-32800` response and behave consistently (35-38) | SHOULD | none in v1 registry or ledger | unchanged text; see Open questions |
| 8 | Example: Agent propagation of `$/cancel_request` is optional; the Client MUST answer pending permission requests with the `cancelled` outcome when it sends `session/cancel` (42) | MUST (client side), restated from `prompt-turn.mdx` | none under this doc; client-side MUST belongs to the prompt-turn unit | unchanged |
| 9 | `ACP-JSONRPC-006`: connection stays usable after a `$/cancel_request` for an unknown id (registry cites 12-14) | MANDATORY in the registry | row exists | unchanged |

Row `ACP-JSONRPC-006` rests on the schema (`CancelRequestNotification` is a notification and never errors) and on JSON-RPC notification semantics, plus lines 12-14 for the optionality; none of those lines changed.

## Registry and ledger entries citing this doc

- `src/tck/v1/requirements.py:130` `ACP-JSONRPC-006`: `docs/protocol/v1/draft/cancellation.mdx:12-14` -- **unchanged**, lines 12-14 identical at target.
- `src/tck/v1/requirements.py:149` `ACP-JSONRPC-007`: `docs/protocol/v1/draft/cancellation.mdx:16-22` -- **unchanged**; lines 16-22 are identical except the `-32800` label on line 22 (name text only), and the row text already says "Request cancelled".
- `spec-tracker/maps/v1.toml`: no `not_requirement` entry and no `core_doc` entry for `cancellation.mdx` (grep of `cancellation.mdx` in `spec-tracker/maps/v1.toml` finds nothing; the doc is not a core doc in v1, unlike `prompt-turn.mdx` whose sections include `Cancellation`, `spec-tracker/maps/v1.toml:87`).
- Code that implements the rows: `src/tck/v1/conformance/test_jsonrpc.py` (the `$/cancel_request` tests, ~lines 255-310) and `REQUEST_CANCELLED = -32800` at `src/tck/v1/protocol.py:36`. Neither asserts the name string, only the number.

## Test impact

None. No fixture or CLI expectation depends on the changed words. The registry text of `ACP-JSONRPC-007` already uses the new wording; `ACP-JSONRPC-006` text is unaffected. The vendored schema refresh (`src/tck/v1/schema/schema.unstable.json:102`, `:9239`) will pick up the description edits; that is the schema/vendoring step, not this doc's concern. Grep of `src tests docs README.md` for the old strings "Request Cancelled" / "(Cancelled)" hits only the vendored schemas (`src/tck/v1/schema/schema.unstable.json`, `src/tck/v2/schema/schema.unstable.json`), which the schema refresh replaces.


## Discrepancies

None found. Doc, schema (`ErrorCode` `-32800` "Request cancelled", `CancelRequestNotification` description) and `error.mdx` now use the same name. Note the unchanged line `cancellation.mdx:22` links to `/protocol/v1/draft/schema#errorcode`, which exists (the `ErrorCode` `$def`).

## Open questions

1. **Optional pre-existing gap (v1 ledger).** Rule 7 (internal cancellation SHOULD, lines 35-38) has no row and no ledger entry in v1, although v2's map has one for the equivalent v2 text (`spec-tracker/maps/v2.toml:793-796`, citation `cancellation.mdx:56,58`). It was touched by the line-37 hunk, so the tracker will keep flagging it. Proposed v1 `not_requirement`, re-derived for v1 (not copied):
   - citation: `docs/protocol/v1/draft/cancellation.mdx:35-38 @ 6cfd016aa671d049c7ae35a0354f09b68168050c`
   - statement: "On internal cancellation (the Client user closes the IDE, the Agent reaches an LLM context limit, an internal timeout fires, or resources run out), the executing party SHOULD send the same `-32800` response it would send for `$/cancel_request` and behave consistently regardless of the cancellation source (SHOULD)."
   - reason: "Not elicitable: the trigger is internal to the agent (context limit, timeout, resource exhaustion), and a client-driven TCK has no protocol-level way to cause it."
   This does not rest on a TCK choice; the trigger is not reachable through the wire. It is a SHOULD, so it is not a missing MANDATORY row. Orchestrator decides whether to add it in this update or leave it as a pre-existing gap.
2. Rule 8 (Client MUST answer pending permission requests with `cancelled` on `session/cancel`) is a client-side obligation (the TCK is the client), cited in `prompt-turn.mdx`; route to the prompt-turn unit if not already handled there. Not changed by this update in this doc.
3. Rules 2, 3, 5, 6 are MAY and untracked in v1 (same as v2); no action proposed.
