# Impact: new wire surface (session rewind, quotas, `-32003`/`-32004`, `mcp/message` attribution), v1 and v2, spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`
@ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; base `3ea94133`). Read directly from the checkout, which was
not pulled or modified, as the common brief requires. Files: `docs/protocol/v{1,2}/draft/{initialization,overview,error,extensibility,subagents}.mdx`,
`docs/protocol/v1/draft/prompt-turn.mdx`, `docs/protocol/v2/draft/prompt-lifecycle.mdx`,
`docs/rfds/{session-rewind,quotas-and-limits,mcp-over-acp}.mdx`, `docs/docs.json` (stages),
`schema/v{1,2}/schema.unstable.json` and `meta.unstable.json` at base and target. TCK: `src/tck/v{1,2}/requirements.py`,
`protocol.py`, `conformance/_helpers.py`, `conformance/test_client_capabilities.py`, `conformance/test_cursors.py` (v1),
`spec-tracker/maps/v{1,2}.toml`, `docs/{requirements,mock-client,writing-tests,spec-updates}.md`, and the eight sibling
impact reports named in my brief. I did not consult the reference SDKs: the spec text settles every proposal here.
**Confidence:** high for the classification, citations and the `mcp/message` direction finding (schema `x-methods`
settles it). Medium for the proposed positive-path rewind rows (REWIND-002..004) and the quota ADVISORY rows. Their
tiers follow the contract, but whether to cover Draft-RFD features this deeply is the user's call.

RFD stages at the target (`docs/docs.json`, "Draft" group at :207): `rfds/mcp-over-acp` :211, `rfds/session-cursors`
:219, `rfds/quotas-and-limits` :220, `rfds/session-rewind` :221. All **Draft RFD**, none tracked.

## Answer

All four items are unstable. Every new `$def` is in `schema.unstable.json` only, in both versions. None has its
own draft docs page. The docs state only the capability gates and the error-code lines. The schema `$def`
descriptions add the rewind MUSTs. The Draft RFDs add the rest.

Totals, per version (v1 / v2):

| Category | v1 | v2 |
|---|---|---|
| new rows | 9 (2 MANDATORY, 5 CAPABILITY, 2 ADVISORY) | 9 (7 CAPABILITY, 2 ADVISORY) |
| changed existing row | 0 | 1 (`ACP-ERROR-006` gains a `quota/status` probe) |
| new ledger entries | 7 | 7 |
| nothing (not agent-side) | 2 (`-32004`; `mcp/message` `-32002`) | 2 (same) |

Consolidation of the sibling proposals:

- v1 init N1/N2 and v2 init N1/N2 / v2 extensibility D3 become the shared ids **`ACP-CLIENTCAP-010`/`011`**
  (rule B: it is the same rule in both versions). They are MANDATORY in v1 (pattern of CLIENTCAP-004..009) and
  CAPABILITY `capabilities.session` in v2 (pattern of v2 CLIENTCAP-008/203). The `2xx` ids proposed for v2 are
  dropped.
- The candidate from the v1 prompt-turn report becomes **`ACP-REWIND-001`** (both versions).
- The v2 overview's L3 Deferred entry becomes the row **`ACP-REWIND-003`** (v2). Drop L3: the rule is observable
  once the TCK advertises `session.rewind`, so a Deferred entry would rest on a TCK choice.
- The `-32003` ledger entries from the v1 and v2 error reports are kept, one per version (owned here).
- **Drop v2-error N5** (row: `mcp/message` request to the agent with an unregistered `serverId` gets `-32002`) and
  **drop v2-error L2** (`-32004` ledger). The agent never receives an `mcp/message` *request*. On the agent side
  the schema defines only the notification: v2 `x-methods.agent["mcp/message"] = {notification: MessageMcpNotification}`
  and `x-methods.client["mcp/message"] = {request: MessageMcpRequest, ...}`. v1 has the same split
  (`MessageMcpRequest` is only in `AgentRequest`, `MessageMcpNotification` only in `ClientNotification`). The RFD says
  so too (`rfds/mcp-over-acp.mdx:33-36`, Draft RFD: "agent-to-provider request", "provider-to-agent notification").
  Both error lines bind the provider (a client or proxy). This agrees with the v1 error report.

Decisions for the user:

1. **Scope.** Should the TCK cover these Draft-RFD features beyond the docs-stated gates now? The minimum I
   recommend is CLIENTCAP-010/011, the seven-per-version ledger and `protocol.py` hygiene. The full proposal adds
   REWIND-001..004 and QUOTA-001..003. All of them SKIP against an agent that does not implement the feature.
2. **Name of the new inferred gate:** `inferred:sessionRewind` (proposed). It must be added to the list in
   `docs/requirements.md#inferredfeature-gates`.
3. **QUOTA-002 tier.** "No `quota/status_update` without `quota`" is a MUST stated only in the Draft RFD. Under the
   tier cap there is no gate that fits: the rule binds agents that did *not* advertise, and `quota` has a real marker,
   so an `inferred:` gate is not applicable. Hence ADVISORY. Confirm.
4. **v2 `ACP-ERROR-006` (MANDATORY) gains a `quota/status` probe** when `capabilities.quota` is not advertised
   (error.mdx:44 MUST `-32601`, as for `providers/list`). Recommended yes. v1's ERROR-006 covers stable methods only
   (it does not probe `providers/list` either), so v1 is unchanged unless the user widens that scope.

## v1

### New rows (v1)

Provisional ids. Every row also needs its exact `@ <pin>` from `_cite`.

| Id | Tier / gate | Text (summary) | Citation (target) | Observation |
|---|---|---|---|---|
| ACP-CLIENTCAP-010 | MANDATORY, none | The agent MUST NOT send a `session_rewound` session update unless the client advertised `clientCapabilities.session.rewind`. Omitting `session` or `rewind`, or setting either to `null`, is not advertising. This applies live and during `session/load` replay. Unstable feature: an agent that never rewinds passes vacuously. | `docs/protocol/v1/draft/initialization.mdx:321-328` (MUST NOT at :324-325); `schema/v1/schema.unstable.json#/$defs/SessionRewindCapabilities`; `#/$defs/SessionRewound` | Same sweep as CLIENTCAP-004 (`_session_update_kinds_with_no_client_capabilities`, `clientCapabilities: {}`). Also scan ACP-CURSOR-001's connection (`session: {cursors: {}}`, no `rewind`). |
| ACP-CLIENTCAP-011 | MANDATORY, none | The agent MUST NOT advertise `capabilities.rewind` (present and non-null) in a `cursor_update` unless the client advertised `clientCapabilities.session.rewind`. Checked live and during `session/load` replay. Unstable feature: an agent that announces no cursor passes vacuously. | `initialization.mdx:325-326`; `docs/protocol/v1/draft/prompt-turn.mdx:634`; `#/$defs/CursorRewindCapabilities`; `#/$defs/CursorCapabilities/properties/rewind` | v1 cursors go only to a client that advertised `session.cursors` (CLIENTCAP-009), so judge this on ACP-CURSOR-001's connection. It advertises `cursors` without `rewind`. |
| ACP-REWIND-001 | CAPABILITY `inferred:sessionRewind` | `session/rewind` with a `cursorId` the agent did not issue for that session, or with an announced cursor that does not currently advertise `capabilities.rewind`, is rejected with `-32602`. The agent does not rewind. The probe breaks the client MUST (pass only an announced cursor that advertises the method) on purpose, because the docs define the agent's answer. | `prompt-turn.mdx:634,676-680`; `#/$defs/RewindSessionRequest/properties/cursorId` | On a rewind connection (`clientCapabilities.session: {cursors: {}, rewind: {}}`; the client also advertises `cursors`, `initialization.mdx:326-327`), send a fabricated `_tck_unknown_cursor`. If a cursor without `rewind` was announced, send that one too. Judge the cursor's capabilities at send time, and do not judge when a `cursor_update` adding `rewind` arrives within `quiet_period` of the request. `-32602`: PASS. A result or another error code: FAIL. `-32601`: SKIP ("agent does not implement `session/rewind`"), unless the agent announced a cursor with `rewind` on that connection, then FAIL. |
| ACP-REWIND-002 | CAPABILITY `inferred:sessionRewind` | A `session/rewind` at an announced cursor that advertises `rewind`, when it succeeds, is preceded by a `session_rewound` update for that session naming the same `cursorId`. | `#/$defs/RewindSessionRequest` ("The Agent MUST send a `session_rewound` update before it responds"); `#/$defs/SessionRewound`; `prompt-turn.mdx:634` | Same rewind connection: `session/new`, two prompt turns, then rewind at the most recently announced cursor with `rewind`. SKIP when no such cursor was announced, or when the rewind gets an error (the agent may stop accepting a cursor at any time, `prompt-turn.mdx:688`). |
| ACP-REWIND-003 | CAPABILITY `inferred:sessionRewind` | The rewind invalidates its cursor: repeating the same `session/rewind` after it succeeded is rejected with `-32602`. | `prompt-turn.mdx:680` ("when it no longer accepts the cursor"); `#/$defs/SessionRewound` ("The rewind invalidates the cursor that the update names") | Continues REWIND-002's flow. SKIP when the first rewind did not succeed. |
| ACP-REWIND-004 | CAPABILITY `inferred:sessionRewind` | After `session_rewound`, the agent sends no `session/update` for a removed entity, that is, a message, tool call or compaction first reported after the cursor's position (for a `before` anchor, the anchored entity too). | `#/$defs/SessionRewound` ("After this update, the Agent MUST NOT send an update for a removed entity") | Scan from the `session_rewound` until `quiet_period` after the rewind response. No new prompt is sent, because a rewind starts no work, so a later reuse of an ID cannot cause a false FAIL. SKIP as for REWIND-002. |
| ACP-QUOTA-001 | CAPABILITY `agentCapabilities.quota` | When `quota` is advertised (object marker), `quota/status` sent with `{}` params is not answered `-32601`, and a result validates against `QuotaStatusResponse` (`pools` array). Any other error is allowed (the agent may be unable to get quota data), so it SKIPs. `-32000` SKIPs as other auth-gated rows do. | `initialization.mdx:369-374`; `#/$defs/AgentCapabilities/properties/quota`; `#/$defs/QuotaStatusRequest`; `#/$defs/QuotaStatusResponse`; `docs/rfds/quotas-and-limits.mdx:241-248 (Draft RFD)` (errors allowed) | Like ACP-AUTH-007. One request after `initialize`, with no session needed. |
| ACP-QUOTA-002 | ADVISORY | An agent that did not advertise `quota` sends no `quota/status_update`. | `docs/rfds/quotas-and-limits.mdx:111-112,256 (Draft RFD)`; `#/$defs/QuotaStatusUpdateNotification` | Inverted gate computed in the test: SKIP when `quota` is advertised. Otherwise, scan a connection with `session/new`, one prompt turn and a quiet period. Any `quota/status_update` FAILs. |
| ACP-QUOTA-003 | ADVISORY | The agent SHOULD NOT send a `quota/status_update` whose snapshot equals the last snapshot it sent on the connection (an earlier notification or a `quota/status` result). | `#/$defs/QuotaStatusUpdateNotification` ("SHOULD NOT send a snapshot that is the same as the last one sent on the connection") | Gated on `agentCapabilities.quota`. Compare `params` without `_meta`. Use QUOTA-001's connection plus one prompt turn and a quiet period. SKIP when no notification arrives. Optional row. |

Tier notes (v1):

- CLIENTCAP-010/011 are stated in the docs with MUST NOT, so the RFD tier cap does not apply. They are MANDATORY
  with no gate, like CLIENTCAP-008/009, which are also unstable.
- REWIND-001 and REWIND-003 rest on the docs MUST (`prompt-turn.mdx:680`). REWIND-002 and REWIND-004 rest on MUSTs
  in the schema `$def` descriptions. None is RFD-only. They are CAPABILITY because no agent must implement
  `session/rewind`, and the method has no agent marker: schema `RewindSessionRequest` says "This method has no Agent
  capability. An Agent that supports it advertises `capabilities.rewind` on its cursors", and
  `rfds/session-rewind.mdx:156` (Draft RFD) says the same. Hence the `inferred:` gate.
- QUOTA-001 rests on the docs marker definition (`initialization.mdx:370-371`: "The `quota/status` method and the
  `quota/status_update` notification are available"). It is like AUTH-007.
- QUOTA-002 is a MUST stated only in the Draft RFD with no gate that fits, so ADVISORY (decision 3).

### New ledger entries (v1)

Each `citation` ends `@ <pin>`.

1. **`-32003`** (consolidates the v1 error report's entry).
   - citation: `docs/protocol/v1/draft/error.mdx:73; docs/rfds/quotas-and-limits.mdx:403-406 (Draft RFD)`
   - statement: "A request that fails because a quota limit was reached gets `-32003` (Quota exceeded), whose `data` can carry `poolId`, `meterId` and `resetsAt`."
   - reason: "Not observable: a client cannot drive an agent to a quota limit or tell that a failure was caused by one, so neither the code nor a different code on a quota failure can be judged. A `-32003` that does arrive is accepted as ACP-defined by ACP-ERROR-008."
2. **Quota snapshot content.**
   - citation: `schema/v1/schema.unstable.json#/$defs/QuotaMeter; schema/v1/schema.unstable.json#/$defs/QuotaPool/properties/poolId`
   - statement: "Agents MUST NOT make up a meter value or guess a unit that the provider did not report, SHOULD send `window` whenever the provider reports it, and SHOULD keep a pool's `poolId` the same across snapshots and connections."
   - reason: "Not observable: the TCK cannot see what the agent's provider reported, and cannot tell that a pool with a different `poolId` is the same pool."
3. **Unrequested rewind without the Client capability.**
   - citation: `schema/v1/schema.unstable.json#/$defs/SessionRewindCapabilities`
   - statement: "An Agent SHOULD NOT rewind a session on its own when the Client did not advertise `session.rewind`."
   - reason: "Not observable: a rewind the agent does not report is invisible to the client, and one it reports with `session_rewound` is caught by ACP-CLIENTCAP-010."
4. **Rewind during a prompt turn.**
   - citation: `schema/v1/schema.unstable.json#/$defs/RewindSessionRequest`
   - statement: "If a `session/prompt` request is pending on the session, the Agent MUST cancel that turn as if `session/cancel` had been called, and then rewind."
   - reason: "Deferred (unstable rewind): needs a rewind-capable cursor announced before a turn that is still in flight when `session/rewind` arrives. That is race-prone against a real agent, as for `session/cancel` (mock-client.md, Cancel races), and it is not yet tested."
5. **Background work started by the removed history.**
   - citation: `schema/v1/schema.unstable.json#/$defs/RewindSessionRequest`
   - statement: "The Agent MUST stop background work that the removed history started."
   - reason: "Deferred: needs work that outlives its turn (in v1, a child session that keeps running after the prompt response), started by history the rewind removes. No prompt can force an agent to leave such work running, and v1 reports no background-work list from which a client could read that the work stopped."
6. **Every rewind is reported.**
   - citation: `schema/v1/schema.unstable.json#/$defs/SessionRewound`
   - statement: "The Agent MUST send `session_rewound` for every rewind, including one it starts on its own, on each connection where the session is active and the Client advertised `session.rewind`."
   - reason: "Not triggerable for the agent-started case: no ACP request makes an agent rewind on its own, and an undo command is agent-specific. The requested case on the requesting connection is ACP-REWIND-002. Deferred for other connections: whether an agent lets a session be active on a second connection at once is up to the agent. A follow-up SKIPpable row can cover it when a second connection's `session/load` succeeds."
7. **`mcp/message` attribution** (this unit owns it; the v1 subagents unit should not add a duplicate).
   - citation: `docs/protocol/v1/draft/subagents.mdx:158; schema/v1/schema.unstable.json#/$defs/MessageMcpRequest/properties/sessionId; schema/v1/schema.unstable.json#/$defs/MessageMcpRequest/properties/toolCallId`
   - statement: "In an `mcp/message` request the Agent SHOULD send the `sessionId` of the session whose work caused it (the child's for a child's work), MUST NOT send another session's ID in its place, and MUST NOT send `toolCallId` without `sessionId`."
   - reason: "Deferred: the agent sends `mcp/message` requests only to a provider that declared an `acp` MCP server in a setup request. The TCK does not yet ship an MCP-over-ACP provider, that is, an `mcp/message` responder speaking MCP 2026-07-28 (the analogue of the missing HTTP MCP stub). Beyond discovery, the requests also depend on the model choosing to call a tool. A request with `toolCallId` and no `sessionId` would also fail schema validation (`MessageMcpRequest` `if`/`then`)."

### Nothing (v1)

- `error.mdx:74` (`mcp/message` gets `-32004`) and `:75` (unregistered `serverId` gets `-32002`; an MCP error
  travels in the result): these bind the receiver of an `mcp/message` request, which is the provider, never the
  agent (see Answer). This agrees with the v1 error report.
- Rules stated only in Draft RFDs are not recorded, because Draft RFDs are untracked:
  - `rfds/session-rewind.mdx:141`: MAY stop other background work.
  - `rfds/session-rewind.mdx:146`: a rewind does not reset config, title, plan or usage.
  - `rfds/session-rewind.mdx:150-152`: a rewind is permanent, and a replay contains no removed entity and no
    `session_rewound`. Observable, so it is a candidate row if the RFD reaches Preview or the session-setup docs
    absorb it.
  - `rfds/quotas-and-limits.mdx:260-261`: SHOULD send an update when quota changes.
  - `rfds/quotas-and-limits.mdx:278`: answer `quota/status` with data at least as recent as the last snapshot.
  - `rfds/quotas-and-limits.mdx:437,485,489-490`: `-32003` meter choice, update before the error, omit ids without
    `quota`.
  - `rfds/mcp-over-acp.mdx:265-267`: no `sessionId` before the setup response or for an undeclared server;
    SHOULD report the tool call first.

## v2

### Changed row (v2)

- **`ACP-ERROR-006`** (MANDATORY): add `quota/status` to the probes sent only when unadvertised, with gate
  `capabilities.quota`. Basis: `docs/protocol/v2/draft/error.mdx:44`: "A receiver that does not implement a method,
  or receives a capability-gated method it did not advertise, **MUST** respond with `-32601`". The gate is stated in
  `overview.mdx:367` (Quota: "Agent `quota` capability") and `initialization.mdx:314-319`. Add `overview.mdx:367` to
  the citation. The probe breaks the client rule not to call it (Draft RFD :241). The probe rules allow that,
  because the docs define the answer, the same as for `providers/list`. This is the cross-unit follow-up from the v2
  error report's open question 1.

### New rows (v2)

The ids are shared with v1 (rule B: the same rule in both versions). Tiers and gates were derived for v2 on their
own.

| Id | Tier / gate | Text (summary) | Citation (target) | Observation |
|---|---|---|---|---|
| ACP-CLIENTCAP-010 | CAPABILITY `capabilities.session` | The agent MUST NOT send `session_rewound` unless the client advertised `capabilities.session.rewind`. Omitted or `null` `session`/`rewind` is not advertising, and `session: {}` advertises nothing. Unstable feature: vacuous pass. | `docs/protocol/v2/draft/initialization.mdx:272-277` (MUST NOT at :274-275); `docs/protocol/v2/draft/extensibility.mdx:42`; `overview.mdx:363`; `#/$defs/SessionRewindCapabilities`; `#/$defs/SessionRewound` | As CLIENTCAP-008 (v2): a prompt turn and a quiet period on three connections: default `capabilities: {}`, `session.rewind: null`, and `session: {}`. Also scan the CURSOR-001 connection. |
| ACP-CLIENTCAP-011 | CAPABILITY `capabilities.session` | The agent MUST NOT advertise `capabilities.rewind` (present, non-null) in a `cursor_update` unless the client advertised `capabilities.session.rewind`. | `initialization.mdx:275-276`; `extensibility.mdx:42`; `docs/protocol/v2/draft/prompt-lifecycle.mdx:988`; `#/$defs/CursorRewindCapabilities` | v2 cursors need no client capability (`prompt-lifecycle.mdx:940-943`), so the same three connections as CLIENTCAP-010 plus CURSOR-001's connection all judge it, including replays. |
| ACP-REWIND-001 | CAPABILITY `inferred:sessionRewind` | As v1: an unissued `cursorId`, or an announced cursor without `rewind`, gets `-32602`, and nothing is rewound. | `prompt-lifecycle.mdx:988,1019-1023`; `#/$defs/RewindSessionRequest/properties/cursorId` | Rewind connection `capabilities: {session: {rewind: {}}}`. The same judgement as v1. A `-32601` is the v2 MUST answer of an agent that does not implement the method (error.mdx:44), so it SKIPs unless a `rewind` cursor was announced. |
| ACP-REWIND-002 | CAPABILITY `inferred:sessionRewind` | As v1: a successful rewind at a `rewind` cursor is preceded by `session_rewound` naming that cursor. | `#/$defs/RewindSessionRequest`; `#/$defs/SessionRewound`; `prompt-lifecycle.mdx:988` | Two prompt turns, each ended by its `idle`, then the rewind. SKIPs as in v1. |
| ACP-REWIND-003 | CAPABILITY `inferred:sessionRewind` | A `session/rewind` retried after it took effect gets `-32602`. | `overview.mdx:296` ("A rewind invalidates its cursor, so a retry after it took effect gets `-32602`"); `prompt-lifecycle.mdx:1023`; `#/$defs/SessionRewound` | As v1. Replaces the v2 overview report's L3. |
| ACP-REWIND-004 | CAPABILITY `inferred:sessionRewind` | As v1: no update for a removed entity after `session_rewound`. | `#/$defs/SessionRewound` | As v1. Per v2 entity rules, a removed entity includes user messages reported after the position. |
| ACP-QUOTA-001 | CAPABILITY `capabilities.quota` | As v1, against v2's `QuotaStatusResponse`. | `initialization.mdx:314-319`; `overview.mdx:299,367`; `#/$defs/AgentCapabilities/properties/quota`; `#/$defs/QuotaStatusRequest`; `#/$defs/QuotaStatusResponse`; `docs/rfds/quotas-and-limits.mdx:241-248 (Draft RFD)` | As v1. |
| ACP-QUOTA-002 | ADVISORY | As v1. | `docs/rfds/quotas-and-limits.mdx:111-112,256 (Draft RFD)`; `overview.mdx:367`; `#/$defs/QuotaStatusUpdateNotification` | As v1. `overview.mdx:367` names `quota` as the negotiation but states no MUST NOT. The v2 rule "Callers MUST follow that feature's requirements" (`extensibility.mdx:25`) points back to the RFD, so the RFD tier cap still applies. |
| ACP-QUOTA-003 | ADVISORY | As v1. | `#/$defs/QuotaStatusUpdateNotification` | As v1. Optional. |

### New ledger entries (v2)

These follow the v1 entries, with v2 citations and v2-specific wording:

1. **`-32003`** (consolidates the v2 error report's L1).
   - citation: `docs/protocol/v2/draft/error.mdx:75; docs/rfds/quotas-and-limits.mdx:403-406 (Draft RFD); schema/v2/schema.unstable.json#/$defs/QuotaExceededErrorData`
   - statement: "A request or prompt that fails because a quota limit was reached gets `-32003`, as the response error or, once the user message was inserted, as the `error` on the idle `state_update` with `stopReason: \"error\"`; agents that do not advertise `quota` SHOULD omit `poolId` and `meterId`."
   - reason: "Not observable: a client cannot make an agent reach a quota limit, and whether a failure was caused by a quota is internal to the agent. A `-32003` that does arrive is accepted as ACP-defined by ACP-ERROR-008."
2. **Quota snapshot content.**
   - citation: `schema/v2/schema.unstable.json#/$defs/QuotaMeter; schema/v2/schema.unstable.json#/$defs/QuotaPool/properties/poolId`
   - statement and reason: as v1.
3. **Unrequested rewind.**
   - citation: `schema/v2/schema.unstable.json#/$defs/SessionRewindCapabilities`
   - statement and reason: as v1, with ACP-CLIENTCAP-010 (v2).
4. **Rewind while foreground work runs.**
   - citation: `schema/v2/schema.unstable.json#/$defs/RewindSessionRequest`
   - statement: "If foreground work is running on the session, the Agent MUST cancel it as if `session/cancel` had been called, and then rewind."
   - reason: Deferred, on the same grounds as v1 (race against the turn's `idle`, as for `session/cancel`; not yet
     tested).
5. **Background work.**
   - citation: `schema/v2/schema.unstable.json#/$defs/RewindSessionRequest`
   - statement: as v1.
   - reason: "Deferred: needs background work (an item in the session's `state_update.background` list) started by history the rewind removes. No prompt can force an agent to start background work, so the case cannot be set up reliably; once it can, the item's final update is observable."
6. **Every rewind is reported.**
   - citation: `schema/v2/schema.unstable.json#/$defs/SessionRewound`
   - statement: as v1.
   - reason: as v1, with `session/resume` on a second connection in place of `session/load`.
7. **`mcp/message` attribution** (the v2 subagents unit should not add a duplicate).
   - citation: `docs/protocol/v2/draft/subagents.mdx:143; schema/v2/schema.unstable.json#/$defs/MessageMcpRequest/properties/sessionId; schema/v2/schema.unstable.json#/$defs/MessageMcpRequest/properties/toolCallId`
   - statement and reason: as v1. The v2 gate is `capabilities.session.mcp.acp`. The TCK declares an `acp` server
     only in ACP-MCP-203's negative probe, to an agent that does not advertise `acp`.

### Nothing (v2)

- `error.mdx:76` (`-32004`) and `:77` (`-32002` for an unregistered `serverId`): these bind the provider. Drop v2-error
  N5 and L2 (see Answer). `overview.mdx:368` ("`mcp/message` in both directions") means a request from agent to
  provider and a notification from provider to agent. It does not make the agent a provider.
- The same Draft-RFD-only rules as v1 are not recorded. In v2, the replay rule (`rfds/session-rewind.mdx:152`) refers
  to `session/resume` with `replayFrom`.
- Not mine, and with no conflict: the v2 overview's L1 (read-only `quota/status` has no effect beyond the first) and
  L2 ("`quota/status_update` Not retried").

## Test impact

**Mock client tolerance (checked in code):**

- v1, `quota/status_update`: `run_prompt` ignores any other agent notification
  (`src/tck/v1/conformance/_helpers.py:604-606`). It must validate for ACP-SCHEMA-001, which it does after the
  re-vendor (`QuotaStatusUpdateNotification` is in `AgentNotification`). It is tolerated.
- v1, `session_rewound`: it is a `session/update`, recorded and validated by ACP-PROMPT-002 against `SessionUpdate`,
  which includes it after the re-vendor. v1 has no hand-written update-kind table. It is tolerated. On connections
  without `rewind` it FAILs CLIENTCAP-010, as intended.
- v2, `quota/status_update`: it lands in `client_requests_seen` (`src/tck/v2/conformance/_helpers.py:2690-2691`).
  ACP-CLIENTCAP-202 checks membership in `CLIENT_METHODS`, which is derived from `meta.unstable.json` and gains
  `quota/status_update` at the re-vendor. Before the re-vendor, it would FAIL 202.
- v2, `session_rewound`: **`SESSION_UPDATE_KIND`** (`src/tck/v2/protocol.py:81-110`) is hand-copied and lacks it.
  Until it is added, ACP-ENUM-201 FAILs an agent that sends it legitimately on the rewind connection.
  `tests/v2/test_validation.py:293` (`test_enum_sets_match_the_schema`) flags the drift at the re-vendor.

**`protocol.py` after the re-vendor:**

- v1: `AGENT_METHODS` (+`session/rewind`, `quota/status`), `CLIENT_METHODS` (+`quota/status_update`),
  `CLIENT_NOTIFICATIONS` and `ERROR_CODES` (+`-32003`, `-32004`) are derived automatically. Refresh the
  `ERROR_CODES` docstring (`protocol.py:136`), as the v1 error report says.
- v2: the same derived tables. Also add `"session_rewound"` to `SESSION_UPDATE_KIND`. Pin
  `tests/v2/test_validation.py:330-335` to the 11 codes. Update the comment at `protocol.py:30-31`. Optional
  constants: `QUOTA_EXCEEDED = -32003` and `OVERLOADED = -32004` (no proposed row needs them).

**New tests, fixtures and docs (if the rows are accepted):**

- v1: extend `test_client_capabilities.py` (CLIENTCAP-010 on the `{}` sweep) and `test_cursors.py` (CLIENTCAP-011,
  plus CLIENTCAP-010 on the cursor connection). Add a new rewind module (REWIND-001..004) with its own connection
  `session: {cursors: {}, rewind: {}}`, in the `session_replay` CLI domain next to `cursors`. QUOTA rows go in a new
  module or in `test_informational`'s neighbourhood (`wire_format` or `session_lifecycle` domain, programmer's choice).
- v2: CLIENTCAP-010/011 on CLIENTCAP-008's three connections. The rewind module uses connection
  `session: {rewind: {}}`. QUOTA rows as in v1. Add the ERROR-006 `quota/status` probe (`test_errors.py`).
- Fixtures, per version:
  - `conforming.py`: either implements rewind (announces cursors with `rewind` only on the rewind connection, sends
    `session_rewound` before the response, rejects a reused cursor with `-32602`) or answers `-32601`.
    `conforming_full.py` in v2 should implement it, so that the REWIND rows PASS somewhere.
  - one fixture per rewind defect: `session_rewound` without the cap, a `rewind` cursor without the cap, success on
    an unissued cursor, response before the update, retry accepted, update for a removed entity.
  - `quota`: advertised with a valid `quota/status`; a fixture answering `-32601` while advertising; a fixture
    sending `quota/status_update` without `quota` (ADVISORY, so the verdict stays CONFORMANT); a duplicate-snapshot
    fixture.
  - v2: a fixture that answers an unadvertised `quota/status` with a result (ERROR-006 FAIL).
- Registry and CLI id sets: `tests/v{1,2}/test_registry.py` and `tests/v{1,2}/cli/_expectations.py` (MANDATORY for
  v1 CLIENTCAP-010/011, CAPABILITY or ADVISORY otherwise).
- Docs:
  - `docs/requirements.md`: add `inferred:sessionRewind` to the inferred-gate list.
  - `docs/mock-client.md`: the list of feature-advertising connections ("Four v1 connections advertise one unrelated
    feature..." and the v2 sentence) gains the rewind connection, and v2 lists it as a second advertising
    connection.
  - `README.md` "What is covered": add rewind and quota.
- Ledger: seven `[[not_requirement]]` entries per map, under a new `# --- new unstable surface ---` group or under
  the docs they cite (error.mdx for entry 1, subagents.mdx for entry 7).

## Discrepancies

1. **No draft page defines `session/rewind`** in either version. The docs link the cursor `rewind` row, the
   capability Card and the unstable-feature rows to the Draft RFD (`prompt-turn.mdx:634`, `prompt-lifecycle.mdx:988`,
   `initialization.mdx:330` v1 and `:279` v2, v2 `overview.mdx:260,296,363`). The behavioural MUSTs exist only in the
   schema `$def` descriptions and the RFD. The RFD's plan, step 2 (`rfds/session-rewind.mdx:231`), promises draft
   pages.
2. **v1 `prompt-turn.mdx` session-update table omits `session_rewound`**, and its client gate. Among the v1 docs only
   `initialization.mdx:321-328` and `overview.mdx:303` mention it. This is an upstream doc gap; the v1 prompt-turn
   report found it too.
3. **Cursor clearing vs rewind invalidation.** `prompt-turn.mdx:688-690` (v2 `prompt-lifecycle.mdx:1031-1033`) says
   an Agent that stops accepting a cursor SHOULD send a `cursor_update` clearing its `capabilities`. The schema
   `SessionRewound` says that, for cursors a rewind invalidates, "The Agent sends no `cursor_update` for them". The
   specific rule plausibly overrides the general one, but neither text says so. I propose no row on either sentence.
4. **v2 gates `-32003` on `quota`, error.mdx and the RFD do not.** `overview.mdx:367` lists `-32003` under the Quota
   feature with "Agent `quota` capability". `error.mdx:75` has no gate, and `rfds/quotas-and-limits.mdx:489` says an
   Agent MAY report it without advertising `quota`. This has no effect on the ledger entry.
5. **v1 schema lacks `QuotaExceededErrorData`.** v1 `ErrorCode` `-32003` references it, but no such `$def` exists
   (v2 has one). The v1 error report found this too. There is no TCK impact.
6. **`-32004` scope.** The schema `ErrorCode` description is general ("The receiver ... is at capacity"). The docs
   assign it only to `mcp/message`. ACP-ERROR-008 accepts it on any method after the re-vendor, which is the right
   outcome.

## Open questions

1. Scope decision 1. The orchestrator should route it to the user with the step-5 plan.
2. The v1 and v2 **subagents units** (not yet reported) must not record a separate entry for the `mcp/message`
   `sessionId` sentence (`subagents.mdx:158` v1, `:143` v2). Ledger entry 7 above owns it.
3. v1 `ACP-ERROR-006` excludes unstable methods (`providers/list`, now `quota/status`). Widening it is a separate
   user decision. The v1 rule is only a SHOULD (`error.mdx:43`).
4. The Draft-RFD-only replay rule for rewinds (`rfds/session-rewind.mdx:150-152`) is observable (a `session/load` or
   `session/resume` replay after a rewind must contain no removed entity and no `session_rewound`). Revisit it when
   the RFD reaches Preview or the session-setup docs absorb it.
