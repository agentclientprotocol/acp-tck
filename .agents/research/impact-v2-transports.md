# Impact: v2 `docs/protocol/v2/draft/transports.mdx` (core, full audit)

**Sources checked:** agent-client-protocol (spec) base `3ea94133bb4e7cfdb1105df75660ff83e66acf62` -> target
`6cfd016aa671d049c7ae35a0354f09b68168050c` (read with `git show`; checkout not modified). TCK registry
`src/tck/v2/requirements.py`, ledger `spec-tracker/maps/v2.toml` at branch `spec-update-6cfd016`. Reference SDKs
not consulted: no rule in this doc changed meaning or became ambiguous.
**Confidence:** high. Every hunk is a 1:1 line replacement (no line shifts). The changes are capitalisation
("agent" -> "Agent", "client" -> "Client"), "Invalid Request" -> "Invalid request", and a reworded
connection-end paragraph that binds no agent behaviour.

## Answer

- Registry rows citing the doc: 9. **8 unchanged, 1 citation-only change** (`ACP-BATCH-209`: its secondary
  citation `overview.mdx:21` moves to `overview.mdx:24`). No row changes text, tier or gate. None is removed.
- Ledger entries citing the doc: 4, all **unchanged** (same lines, same rule sentences). None of their reasons
  rests on a TCK choice.
- **New requirements: 0. New deliberate non-requirements: 0 required**, plus 1 optional ledger extension
  (the "SHOULD document" rule for custom transports, at line 73, was never in the ledger. It is not new in this range).
- Decisions for the user: none needed. Optional: (a) widen the custom-transports ledger statement to include
  line 73's SHOULD, (b) change "Invalid Request" to "Invalid request" in the `ACP-BATCH-209` text and the
  `test_batch.py` docstring quote, purely cosmetic.

## Hunks at the target (all line-for-line)

| Line | Change | Normative effect |
|---|---|---|
| 3 | description capitalisation | none |
| 8, 10, 12 | "agents and clients" -> "Agents and Clients" | none (L10 SHOULD unchanged) |
| 18-19 | "client/agent" -> "Client/Agent" | none (descriptive) |
| 22-24 | capitalisation only; the MAY / MUST NOT / MUST NOT keywords are unchanged | none |
| 45 | "A Client can send a `session/prompt` again on a new connection with the same `idempotencyKey`." replaced by "[Retrying requests](/protocol/v2/draft/overview#retrying-requests) lists which requests can be sent again. For `session/prompt`, reconnecting does not guarantee that a retry with the same `idempotencyKey` will avoid a second insertion." | No agent rule. The new sentence is a non-guarantee, and the agent-side retry semantics belong to `overview.mdx:267-292` and `prompt-lifecycle.mdx:436ff` (other units) |
| 67 | "(Invalid Request)" -> "(Invalid request)" | none (matches `error.mdx:29` name) |
| 71 | capitalisation | none |

The RFD linked at line 8 (`rfds/streamable-http-websocket-transport`) is a **Draft RFD** at both base and target
(`docs/docs.json` group `Draft`). It is not tracked.

Related change in another doc that this doc's rows rely on: `overview.mdx:8` (new at the target) states that RFC 2119
keywords are normative "when, and only when, they appear in all capitals". This confirms the ADVISORY reasoning of
`ACP-BATCH-209` (the lowercase "receivers reject one" carries no keyword) and of the INFORMATIONAL rows below.

## Registry rows

| Id | Tier | Cites | Classification | Target evidence |
|---|---|---|---|---|
| ACP-TRANSPORT-001 | MANDATORY | `transports.mdx:20,23,67`; `schema#/anyOf` | **unchanged** | L20 "Each message is a single JSON-RPC request, notification, or response object."; L23 "The Agent **MUST NOT** write anything to its `stdout` that is not a valid ACP message."; L67 "Senders **MUST NOT** send a JSON array of messages". Schema: the root gained `allOf` (rpcEnvelope `$defs`) and `x-methods`, and `anyOf[2]` (ProtocolLevel) changed only in description text. All four `anyOf` branches are still `type: object`, so the parenthetical in the citation stays true and the pointer still resolves. |
| ACP-TRANSPORT-002 | MANDATORY | `:6` | **unchanged** | L6 "JSON-RPC messages **MUST** be UTF-8 encoded." |
| ACP-TRANSPORT-203 | MANDATORY | `:21` | **unchanged** | L21 "Messages are delimited by newlines (`\n`), and **MUST NOT** contain embedded newlines." |
| ACP-BATCH-209 | ADVISORY | `:65-67`; `overview.mdx:21` | **citation-only change**: `overview.mdx:21` -> `overview.mdx:24` (overview hunk `-8,1 +8,3` and `+20` shift it by 3; `spec-impact --fix` should remap it). The transports lines are unchanged. | L67 "...receivers reject one with a single `-32600` (Invalid request) response with `id: null`." There is still no keyword on the receiver clause, so ADVISORY stays. Overview target L24: "Unlike base JSON-RPC, ACP does not use batches. See [Transports](...#no-batches)." Optional: change "Invalid Request" to "Invalid request" in the row text (line 2197). |
| ACP-ERROR-204 | ADVISORY | `error.mdx:28`; `:24`; `#/$defs/AgentResponse` | **unchanged** for this doc | L24 "The Client **MUST NOT** write anything to the Agent's `stdin` that is not a valid ACP message." (capitalisation only). `error.mdx:28` (-32700 row) and the `AgentResponse` changes belong to the error/schema units. |
| ACP-SHUTDOWN-001 | ADVISORY | `:43` | **unchanged** | L43 (no hunk) "...it **SHOULD** exit once it has finished or stopped its work. If the Agent does not exit within a reasonable time, the Client **MAY** terminate the process..." |
| ACP-STDERR-001 | INFORMATIONAL | `:22` | **unchanged** | L22 "The Agent **MAY** write UTF-8 strings to its standard error (`stderr`) for logging purposes." This is a pure MAY, so the row records and asserts nothing. |
| ACP-INFO-PARSE-001 | INFORMATIONAL | `error.mdx:28`; `:24` | **unchanged** for this doc | L24 as above. |
| ACP-INFO-INVALIDREQ-001 | INFORMATIONAL | `error.mdx:29`; `:24` | **unchanged** for this doc | L24 as above. The error/overview units should check the new `overview.mdx:20` ("A receiver rejects a message that has a `method` and an `id` of `null` with `-32600`..."), which is a narrower case than this row's "structurally-invalid" probe. See Open questions. |

`ACP-MCP-203` mentions "transports", but it means MCP server transports (`session-setup.mdx`). It does not cite this doc.

## Ledger entries (`spec-tracker/maps/v2.toml:268-288`)

| Citation | Statement (abridged) | Classification | Reason still valid? |
|---|---|---|---|
| `transports.mdx:61` | Transports MUST deliver messages in order | **unchanged** (L61 identical) | Yes. stdio is ordered by construction. Custom transports are unspecified, and the only specified remote transport is a Draft RFD. This is not a TCK choice. |
| `transports.mdx:45` | When the connection ends, the agent treats its unanswered requests as failed | **unchanged** (the rule sentence in L45 "either side treats requests it sent that have no response as failed" is identical; only the trailing sentences changed) | Yes. After EOF there is no channel to observe it. |
| `transports.mdx:43; session-setup.mdx:57` | At stdin EOF the agent's sessions stop being active | **unchanged** (L43 untouched; `session-setup.mdx:57` still reads "When the connection ends, its sessions stop being active.") | Yes. A stdio connection cannot be resumed in the same process, and "active" is per connection by definition. |
| `transports.mdx:10,71,73` | SHOULD support stdio; a custom transport MUST preserve format, order and lifecycle | **unchanged** (capitalisation only at L10 and L71; L73 identical) | Yes (not a TCK choice). **Optional extension:** L73 also says "Custom transports **SHOULD** document their specific connection establishment and message exchange patterns", which the statement omits. It is not new in this range. Widen the statement only if the user wants full ledger coverage. |

## Other rules in the doc with no row or ledger entry (checked; none needed)

- L18-19: descriptive stdio roles. The harness implements them.
- L22, second clause, "Clients **MAY** capture, forward, or ignore this logging": binds the client.
- L24: binds the client. It is cited only as context by rows that deliberately break it.
- L43, "the Client **MAY** terminate the process": binds the client.
- L45, new sentences: "A failed request may still have taken effect", the pointer to Retrying requests, and the
  `session/prompt` non-guarantee. None obliges the agent to anything. The agent-side retry rules belong to the
  overview and prompt-lifecycle units.
- L49-53 Message timing: "Agents **MAY** send requests and notifications at any time" is a pure MAY, and "Clients
  **MUST** be prepared" binds the client. L55-57 restates capability and session rules owned elsewhere. This section
  existed at the base unchanged and was never cited.
- L61-63: "Receivers **MUST** apply a session's `session/update` notifications in the order they are received."
  In v2 `session/update` flows Agent -> Client, so this binds the client (or an intermediary). The ledger excludes it.
- L71 MAY, and L73 "A transport **MAY** add its own requirements": pure MAYs. L73's proviso ("provided it doesn't
  change the messages ACP defines") is covered by the custom-transports ledger entry.

## Test impact

- No test, fixture or CLI expectation changes are required for this doc.
- `ACP-BATCH-209`: the citation remap `overview.mdx:21` -> `:24` happens in the re-vendor slice (`spec-impact --fix`).
- Optional cosmetic edits: `src/tck/v2/conformance/test_batch.py:5` quotes the base text "(Invalid Request)", and
  `src/tck/v2/requirements.py:2197` says "Invalid Request". The TCK never asserts on the error `message` string,
  so the fixtures that emit `"message": "Invalid Request"` (`tests/fixtures/agents/v2/_base.py:338` and others)
  are unaffected.
- All other line citations into `transports.mdx` (`:6,10,20,21,22,23,24,43,45,61,65-67,71,73`) and the code
  docstrings that quote them (`test_batch.py`, `test_diagnostics.py`, `test_informational.py`) still point at the
  same text.
- The new schema root `allOf`/`x-methods` does not affect `src/tck/v2/validation.py`, which dispatches per `$defs`
  and uses `#/anyOf` only as an issue `schema_path` label (`validation.py:252`).

## Discrepancies

None found. "Invalid request" in transports L67 now matches `error.mdx:29` and the schema title.

## Open questions (for other units)

- Overview unit: the new `overview.mdx:20` rule (a message with `method` and `id: null` gets `-32600`, `id: null`,
  and is not treated as a notification). Check whether it affects `ACP-INFO-INVALIDREQ-001`'s "no reply required"
  framing, or warrants a new row.
- Overview / prompt-lifecycle units: the retry table at `overview.mdx:267-292` replaces the old transports L45 claim
  about cross-connection prompt retries. The TCK cannot reach a second connection to the same process (see the
  ledger entry at `v2.toml:515`).
