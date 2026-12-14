# Impact: v2 `docs/protocol/v2/draft/error.mdx` (core), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; base
`3ea94133bb4e7cfdb1105df75660ff83e66acf62`), files `docs/protocol/v2/draft/error.mdx`, the linked
`session-setup.mdx`, `session-titles.mdx`, `session-config-options.mdx`, `tool-calls.mdx`,
`initialization.mdx`, `overview.mdx`, `session-list.mdx`, `session-fork.mdx`, `rfds/mcp-over-acp.mdx`,
`schema/v2/schema.unstable.json` (`Error`, `ErrorCode`, `ErrorData`, `QuotaExceededErrorData`),
`schema/v2/meta.unstable.json`, `docs/docs.json` (RFD stages). TCK: `src/tck/v2/requirements.py`,
`src/tck/v2/protocol.py`, `spec-tracker/maps/v2.toml`, related tests. Reference SDKs were not consulted
(no row here depends on runtime behaviour the docs leave implicit, except one ordering question,
which is listed as a decision).
**Confidence:** high for classification and citations; medium for the proposed new rows (two depend on
decisions listed below).

## Answer

Audited all 30 sentences of the target doc, 33 registry rows and 3 ledger entries citing it, plus the
rows the doc's new text reaches without citing it (SYSPROMPT, TOOLCANCEL/TERMCANCEL, set_title).

| Category | Count |
|---|---|
| unchanged | 7 rows + 1 ledger entry |
| citation-only change | 21 rows + 1 ledger entry |
| changed text, tier or gate | 7 rows (INIT-215 retier; SYSPROMPT-002/003 code asserted; OPTIONS-003; INIT-213, ERROR-001, ERROR-008 wording only), 2 of which (SYSPROMPT) do not cite error.mdx today; + 1 ledger entry (set_title) |
| removed | 0 |
| new (proposed rows) | 5 (2 strong, 3 to coordinate with other units) |
| new deliberate non-requirements | 3 (one optional) |

Decisions the user must make:

1. **Retier `ACP-INIT-215` ADVISORY -> MANDATORY.** error.mdx:66 now says "They **MUST** also reject an
   `initialize` repeated after another request with `-32600`" (base: "They also reject", no keyword).
2. **Assert `-32602` in `ACP-SYSPROMPT-002`/`003`** (currently "recorded, not asserted (`-32602` is only
   RECOMMENDED)"). error.mdx:52 now says the value-caused cases "get `-32602`", and session-setup.mdx:569
   makes it a MUST. Owned by the session-setup unit; flagged here because error.mdx changed too.
3. **`ACP-OPTIONS-003`: assert `data.sessionId`?** The upstream discrepancy the row records is fixed:
   error.mdx:72 lists `session/options` "as for unknown sessions". Recommend asserting it, consistent
   with `ACP-FORK-203` (same "as for unknown sessions" wording at error.mdx:70).
4. **New rows for `tool_call/cancel` / `terminal/cancel` naming an unknown session** (MUST `-32002`,
   error.mdx:56,58). Whether a `-32602` answer (the tool call/terminal is necessarily unknown too,
   tool-calls.mdx:465,621) FAILs: recommend yes (the session rule is a MUST and names these methods
   explicitly; the `-32602` sentence has no keyword).
5. **`mcp/message` for an unregistered `serverId` (`-32002`, error.mdx:77):** new ADVISORY row or ledger
   entry. Recommend a SKIPpable ADVISORY row (see N5).

## Line map (base -> target)

1-8 same; 9 changed; 10-37 same; 38 changed (same line); 39-45 same; new 46-47; base 46-57 -> target
48-59 (+2); new 60-61; base 58-70 -> 62-74 (+4) except base 69 (set_title) removed and moved to 50/60;
new 72 (session/options), 75 (-32003), 76 (-32004), 77 (mcp/message -32002).

## Unchanged

Cited lines and the rule are the same at the target (line number unchanged).

| Id / entry | Citation | Note |
|---|---|---|
| ACP-JSONRPC-002 | error.mdx:6-10 | Line 9 reworded (message is plain text); the row asserts only string `message`. |
| ACP-JSONRPC-004 | error.mdx:44 | Unchanged sentence. |
| ACP-EXT-203 | error.mdx:44 | "receivers **SHOULD** ignore unknown ones" unchanged. |
| ACP-ENUM-204 | error.mdx:31 | |
| ACP-ERROR-204 | error.mdx:28 | |
| ACP-INFO-PARSE-001 | error.mdx:28 | |
| ACP-INFO-INVALIDREQ-001 | error.mdx:29 | |
| ledger "Receivers MUST treat an unrecognized error code as a generic failure." | error.mdx:38 | First sentence unchanged; only the second sentence (ERROR-008's) was reworded. Reason still holds. |

## Citation-only changes (error.mdx part only; other files belong to their units)

| Id | Old | New (target) | Anchor |
|---|---|---|---|
| ACP-ERROR-005 | error.mdx:29,62 | error.mdx:29,66 | `#requests-before-initialization` (first sentence unchanged) |
| ACP-SUBAGENT-018 | error.mdx:58 | error.mdx:62 | `#unknown-sessions` |
| ACP-SESSION-209 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-LIST-205 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-LIST-003 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-LIST-207 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-CONFIG-207 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-CONFIG-208 | error.mdx:48 | error.mdx:50 | `#invalid-parameters` |
| ACP-CLOSE-204 | error.mdx:54 | error.mdx:56 | `#unknown-sessions` |
| ACP-CLOSE-003 | error.mdx:56 | error.mdx:58 | `#unknown-sessions` (SHOULD unchanged) |
| ACP-DELETE-002 | error.mdx:56 | error.mdx:58 | `#unknown-sessions` (SHOULD unchanged) |
| ACP-DELETE-205 | error.mdx:54,56 | error.mdx:56,58 | `#unknown-sessions` |
| ACP-ARCHIVE-004 | error.mdx:68 | error.mdx:73 | `#unstable-features` |
| ACP-ARCHIVE-005 | error.mdx:54,68 | error.mdx:56,73 | |
| ACP-FORK-202 | error.mdx:54 | error.mdx:56 | |
| ACP-FORK-203 | error.mdx:54,66 | error.mdx:56,70 | |
| ACP-FORK-204 | error.mdx:66 | error.mdx:70 | |
| ACP-OPTIONS-002 | error.mdx:54 | error.mdx:56 (optionally add :72) | |
| ACP-ERROR-003 | error.mdx:54-56 | error.mdx:56-58 | |
| ACP-ERROR-004 | error.mdx:54-56 | error.mdx:56-58 | |
| ACP-ERROR-006 | error.mdx:44,70 | error.mdx:44,74 | `providers/*` line moved |
| ledger `session/status` -32002 entry | error.mdx:67 | error.mdx:71 | text unchanged |

Text at the new lines is verbatim the base text (checked with `git diff`), except as noted in the next
section.

## Changed text, tier or gate

### ACP-INIT-215: retier ADVISORY -> MANDATORY (decision 1)

- Old (error.mdx:62 @ base): "They also reject an `initialize` repeated after another request with
  `-32600`."
- New (error.mdx:66 @ target): "They **MUST** also reject an `initialize` repeated after another request
  with `-32600`."
- The MUST names the code, so the code row is MANDATORY. Citation: `error.mdx:29,66`. The SKIP when the
  repeat is not an error stays (that is INIT-213's FAIL). A SKIPPED MANDATORY row does not affect the
  verdict.

### ACP-INIT-213: text grounding only, tier unchanged (MANDATORY)

- Was MANDATORY on error.mdx:29 + "They also reject" + initialization.mdx:139 (client MUST NOT). It now
  has an explicit agent MUST at error.mdx:66. Citation `error.mdx:29,66; initialization.mdx:139`
  (initialization line for its unit to confirm; still 139 at target).

### ACP-SYSPROMPT-002 / ACP-SYSPROMPT-003: code becomes asserted (decision 2; owner session-setup unit)

- Old error.mdx:50: "A `systemPrompt` the Agent cannot apply gets an error, and `-32602` is recommended."
- New error.mdx:52: "A `systemPrompt` with an unadvertised mode, an unsupported content block type, or
  content that exceeds the Agent's limits gets `-32602`."
- session-setup.mdx:569 @ target: "When the cause is the value itself, such as an unadvertised mode, an
  unsupported content block type, or content that exceeds its limits, the error **MUST** be `-32602`
  (Invalid params)".
- The SYSPROMPT-002 probe (`_tck_unsupported` mode) is an unadvertised mode; the SYSPROMPT-003 probe
  (`resource_link` block) is an unsupported content block type. Tier stays CAPABILITY
  (`capabilities.session.systemPrompt`); the row texts' "(`-32602` is only RECOMMENDED)" become wrong.
  Rule B: same rule, stricter v2 assertion, ids kept. Neither row cites error.mdx today; add
  `error.mdx:52` as secondary.

### ACP-OPTIONS-003: discrepancy resolved (decision 3)

- New error.mdx:72: "`session/options` with the `sessionId` of a session that does not exist gets
  `-32002`, as for [unknown sessions](#unknown-sessions). The session only has to exist. It doesn't have
  to be active on the connection."
- The row text "Upstream discrepancy: `error.mdx`'s Unstable features list omits `session/options`" and
  the test docstring (`test_session_options.py:173-175`) are stale. "As for unknown sessions" refers to
  error.mdx:56, which also sets `data.sessionId`; ACP-FORK-203 already asserts `data.sessionId` on the
  same wording (error.mdx:70). Recommend asserting it. Citation `error.mdx:56,72`. Tier unchanged.

### ACP-ERROR-001: wording only, tier unchanged (ADVISORY)

- error.mdx:9: "`message`: a short human-readable description" -> "a short, human-readable description
  of the error, in plain text".
- Schema `#/$defs/Error/properties/message` description: "The message should be limited to a concise
  single sentence." -> "The sender **SHOULD** limit the message to a single concise sentence." This
  supports the row's single-line check as ADVISORY. "Plain text" is not decidable (see L3).
- Citation unchanged (`error.mdx:6-10`). Overview citation `overview.mdx:227-231` -> `overview.mdx:327-333`
  at target (overview unit to confirm).

### ACP-ERROR-008: wording only, tier unchanged (ADVISORY); code set grows

- error.mdx:38 second sentence: "Implementation-specific errors **SHOULD** use codes outside ... which are
  reserved for JSON-RPC and ACP." -> "Senders **SHOULD** use codes outside `-32768` to `-32000` and
  `-32899` to `-32800` for implementation-specific errors. Those ranges are reserved for JSON-RPC and
  ACP."
- `ErrorCode` gains `-32003` (Quota exceeded) and `-32004` (Overloaded), both UNSTABLE and both in the
  reserved range. `ERROR_CODES` (`src/tck/v2/protocol.py:340`) is derived from the schema, so after
  re-vendor an agent returning either is no longer an offender. That is correct: error.mdx:75-76 define
  them. Suggest citation `error.mdx:38,75-76; schema/v2/schema.unstable.json#/$defs/ErrorCode`.

### Ledger: `session/set_title` entry (error.mdx:69 @ base) moved and stabilised

- The base line ("`session/set_title` of a session that does not exist gets `-32002` ... A title the Agent
  rejects gets `-32602`.") is removed from "Unstable features". The rules now sit in the core sections:
  error.mdx:50 ("So does a title the Agent rejects in `session/set_title`") and error.mdx:60
  ("`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on
  the connection. A session that does not exist gets `-32002`."), plus session-titles.mdx:109-110.
  `rfds/session-set-title` is now a Completed RFD.
- The entry's reason ("Deferred unstable method ... left to SKIPpable follow-up rows") no longer holds:
  the method is stable and gated by `capabilities.session.title`. Proposal: split it. The two error
  answers become rows (N3). The SHOULD NOT about replacing a client title stays in the ledger,
  re-cited to session-titles.mdx (session-titles unit owns that wording and reason).

## Removed

None. The base set_title line moved (above); nothing in the doc was dropped.

## New (proposed rows)

Ids are proposals; the orchestrator assigns final numbers. All are v2-only (`2xx`).

### N1. `tool_call/cancel` naming an unknown session gets `-32002` (strong)

- Spec: error.mdx:56 "If a session-scoped request names a session that does not exist or is not active
  on the connection, the Agent **MUST** respond with `-32002` and set `data.sessionId` to the requested
  ID." error.mdx:58 (new): "This applies to `session/prompt`, `session/set_config_option`,
  `tool_call/cancel`, and `terminal/cancel`, ...". tool-calls.mdx does not state it; no current row
  covers it (no TOOLCANCEL/TERMCANCEL row asserts `-32002`).
- Proposed id `ACP-TOOLCANCEL-212`. Tier CAPABILITY, gate `inferred:toolCallCancel` (no `initialize`
  marker: error.mdx:46 "`tool_call/cancel` and `terminal/cancel` are not gated by a capability in
  `initialize`"; overview lists them as optional methods).
- Text: "`tool_call/cancel` with a `sessionId` the agent never issued is answered with `-32002` and
  `data.sessionId` set to the requested id. SKIPs when the answer is `-32601` (the agent does not
  implement the method, error.mdx:44)."
- Citation: `error.mdx:46,56,58; schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest`.
- Test: no driven turn needed. Send `{"sessionId": "_tck_unknown_session", "toolCallId":
  "_tck_unknown_tool_call"}`. `-32601` -> SKIP; `-32002` with `data.sessionId` echoing the id -> PASS;
  anything else (result, `-32602`, other code) -> FAIL (decision 4 for `-32602`). Reuse the
  `_helpers.py:445` session-not-found assertion. Optional second probe on a session created and closed
  on the connection (needs `capabilities.session`).

### N2. `terminal/cancel` naming an unknown session gets `-32002` (strong)

- Same as N1 with `terminalId`, gate `inferred:terminalCancel`, proposed id `ACP-TERMCANCEL-212`,
  schema `#/$defs/CancelTerminalRequest` (pointer to be confirmed by the programmer against the vendored
  schema).

### N3. `session/set_title` error answers (coordinate with the session-titles unit)

Replaces the error half of the set_title ledger entry. Gate `capabilities.session.title`.

- (a) Never-created `sessionId` -> `-32002`. CAPABILITY. MUST via error.mdx:56 (set_title is
  session-scoped; error.mdx:60 relaxes only "active"). Whether `data.sessionId` is required: same reading
  as N1/FORK-203 (recommend yes). Citation `error.mdx:56,60; session-titles.mdx:109`.
- (b) A session that exists but is not active (created, closed, still listed) is not answered `-32002`.
  CAPABILITY (mirrors ACP-FORK-204). Citation `error.mdx:60`.
- (c) A title empty after normalization is rejected with `-32602`. session-titles.mdx:110: "A title that
  is empty after normalization always gets this error." No RFC keyword: by TCK precedent
  (SESSION-204/209, LIST-205/207), the rejection is CAPABILITY and the code ADVISORY. Citation
  `error.mdx:50; session-titles.mdx:110`.

### N4. `session/options` of an existing, non-active session succeeds (coordinate with session-config-options unit)

- error.mdx:72: "The session only has to exist. It doesn't have to be active on the connection."
  session-config-options.mdx:518: "A session the Agent does not know gets `-32002`."
- CAPABILITY `capabilities.session.options`, declarative (as ACP-FORK-204). Probe: create, close, confirm
  it is listed by `session/list`, then `session/options` with its `sessionId` must succeed. SKIP when not
  listed. ACP-OPTIONS-002 already makes this exact call and could judge it.

### N5. `mcp/message` request for an unregistered `serverId` gets `-32002` (decision 5)

- error.mdx:77: "`mcp/message` for a `serverId` that is not registered, or whose registration was
  released, gets `-32002`." `mcp/message` is in both `agentMethods` and `clientMethods`
  (`schema/v2/meta.unstable.json`). The agent never declares servers to the client, so every `serverId`
  sent to it is unregistered. The Draft RFD (`rfds/mcp-over-acp.mdx:63`, "the final recipient returns
  `-32002`") is secondary context only.
- No RFC keyword and not covered by the session MUST, so ADVISORY. The test SKIPs itself unless
  `capabilities.session.mcp.acp` is advertised (overview.mdx:368 gates MCP over ACP on it). It passes
  on `-32002`. A `-32601` from an agent advertising `acp` would FAIL (open question 2).
- Alternative: a ledger entry "Deferred: Draft-only method", if the user does not want to probe an
  agent with a request the agent is never meant to receive in practice.

## New deliberate non-requirements (proposed ledger entries)

- **L1 (`-32003`).** citation `docs/protocol/v2/draft/error.mdx:75; docs/rfds/quotas-and-limits.mdx
  (Draft RFD); schema/v2/schema.unstable.json#/$defs/QuotaExceededErrorData`. Statement: "A request or
  prompt that fails because a quota limit was reached gets `-32003`, as the response error or, once the
  user message was inserted, as the `error` on the idle `state_update` with `stopReason: \"error\"`."
  Reason: "Not triggerable: a client cannot make an agent reach a quota limit, and whether a failure was
  caused by a quota is internal to the agent." `data` fields are "can carry" (MAY), so they are not
  listed. **Coordinate with the new-surface (quotas) researcher.** Drop this entry if they propose a
  quota row that covers it.
- **L2 (`-32004`).** citation `docs/protocol/v2/draft/error.mdx:76`. Statement: "`mcp/message` gets
  `-32004` when the receiver has reached a capacity limit, such as its number of active requests."
  Reason: "Not triggerable safely: the capacity limit is implementation-defined, and reaching it takes a
  flood of concurrent requests up to an unknown limit, which is unsafe on a real agent. An agent with no
  registered server also answers `-32002` first (error.mdx:77)."
- **L3 (optional, plain-text message).** citation `docs/protocol/v2/draft/error.mdx:9`. Statement: "An
  error `message` is plain text." Reason: "Not decidable: plain text can contain characters that look
  like markup, so a client cannot tell a formatted message from a plain one. ACP-ERROR-001 checks the
  observable part (non-empty, single line)." Optional because the sentence has no RFC keyword.

Not recorded (not agent-side, or not a rule for the agent):

- error.mdx:77 second half ("An error that the MCP server returns ... arrives in the `error` field of a
  successful `mcp/message` result") binds the provider (the client). The agent never provides servers.
- error.mdx:58 "Clients **SHOULD** treat a `-32002` response to either as success" binds the client.
- error.mdx:46 adds no new agent behaviour beyond tool-calls.mdx:465/621 (already covered by
  TOOLCANCEL/TERMCANCEL-208/209). Suggest adding `error.mdx:46` as a secondary citation to
  TOOLCANCEL-209 and TERMCANCEL-209 (code `-32602` for an item that does not advertise `cancel`). It
  still has no keyword, so they stay ADVISORY.

## Schema notes (`Error`, `ErrorCode`)

- `Error` gained `if: {properties: {code: {const: -32022}}} then: {required: [data], properties: {data:
  {$ref: UnsupportedProtocolVersionErrorData}}}`. `validation.py` checks error responses with a
  hand-written envelope (`validation.py:190-216`, `:491-493` "`data` is never inspected"), so this has
  no effect there. The `-32022` data is already checked by hand (`test_initialize.py:89-113`, INIT-205/206,
  initialization unit). Cited pointers `#/$defs/Error` and `#/$defs/ErrorCode` still resolve.
- `Error.code` description: "This must be an integer" -> "This **MUST** be an integer". This backs the
  integer check in ACP-JSONRPC-002 (MANDATORY), which is unchanged.
- `ErrorData` gained a `QuotaExceeded` branch; it still has the open `Other` branch, so nothing new is
  enforced on `data`.

## Test impact

- `tests/v2/test_validation.py:330-335` (`test_error_codes_are_the_ones_error_mdx_lists`) pins
  `ERROR_CODES` to 9 codes. It fails after re-vendor: add `-32003`, `-32004`, and update the docstring
  citation to `error.mdx:26-36,75-76`.
- `src/tck/v2/protocol.py:30-31` comment ("Unchanged from v1, plus `UNSUPPORTED_PROTOCOL_VERSION`") and
  `:341` docstring ("`error.mdx`'s codes plus `-32800`", already inaccurate: the table lists `-32800`)
  should say the table codes plus the unstable `-32003`/`-32004`. Optionally add `QUOTA_EXCEEDED =
  -32003` and `OVERLOADED = -32004` constants if N5 or a quota row needs them.
- INIT-215 retier: move the id from `_ADVISORY_IDS` to `_MANDATORY_IDS` in `tests/v2/cli/_expectations.py`
  (line 233) and in `tests/v2/test_registry.py` (lines 60/353 lists). In
  `tests/v2/cli/connection_setup/test_initialize.py:136-141`, the `late_initialize_wrong_code.py`
  fixture's docstring ("only the ADVISORY code row fails") and any verdict expectation must change: the
  run becomes non-conformant. Update the `test_initialize.py:716` docstring ("ADVISORY; error.mdx:29,62").
- SYSPROMPT-002/003 (if decision 2 is taken): the tests assert the code. The v2 CLI tests at
  `tests/v2/cli/session_lifecycle/test_session_capabilities.py:181-200` may need a fixture that rejects
  with a wrong code. `conforming_full.py` must answer `-32602`.
- OPTIONS-003 (decision 3): assert `data.sessionId` in `test_session_options.py:181-189`. Check that
  `tests/fixtures/agents/v2/conforming_full.py` echoes it.
- New rows N1/N2 need conforming-fixture support (`-32002` + `data.sessionId` for an unknown session on
  `tool_call/cancel`/`terminal/cancel`), probably a failing fixture, and `_expectations.py` tier sets.
  Fixtures that do not implement the methods must answer `-32601` so the rows SKIP.
- Docstrings and comments citing old error.mdx lines to re-map (same map as the registry):
  `test_initialize.py:542,700,716`, `test_subagents.py:454` (58->62),
  `test_session_capabilities.py:1647,1709` (56->58), `:1792` (54,56->56,58), `:2003` (54,68->56,73),
  `:2549` (54,66->56,70), `:2561` (66->70), `_helpers.py:445` (54-56->56-58),
  `test_session_options.py:174`. Lines 6-10, 28, 31, 38 and 44 are unchanged.
- `spec-tracker/maps/v2.toml`: ledger citations at :362 (unchanged line 38, revision bump only), :940
  (67->71), :945 (rewrite per N3); add L1-L3 if accepted. The `[[core_doc]]` entry at :113 is unchanged.

## Discrepancies

- **`-32602` vs `-32002` for cancel in an unknown session.** tool-calls.mdx:465/621 say the Agent
  "responds with `-32602` if the tool call [terminal] is unknown". error.mdx:56,58 say any
  `tool_call/cancel`/`terminal/cancel` naming an unknown or non-active session **MUST** get `-32002`.
  A tool call in an unknown session is also unknown. The docs give no precedence. I read the explicit
  MUST naming these methods as governing (decision 4).
- **`data.sessionId` for the "as for unknown sessions" items.** `session/status` (error.mdx:71) states
  `data.sessionId` explicitly. `session/fork` and `session/options` (70, 72) say only "as for unknown
  sessions", and `session/set_title` (60) does not repeat it. The TCK already asserts it for fork
  (FORK-203); options records it (OPTIONS-003). Recommend treating all of them the same (assert).
- **`-32003`/`-32004` are named `ErrorCode` members but not in the error.mdx code table** (error.mdx:26-36).
  They appear only under "Unstable features" (75-76). No conflict for ERROR-008, which judges against
  the schema's members.
- The resolved discrepancy in ACP-OPTIONS-003's text (error.mdx omitted `session/options`) is gone
  upstream.

## Open questions

1. Does the new-surface (quotas) researcher propose a `-32003` row? If so, drop L1. A cross-unit
   follow-up: ACP-ERROR-006 could add a `quota/status` probe for an agent that does not advertise `quota`
   (error.mdx:44 MUST, unchanged), as it does for `providers/list`.
2. `mcp/message` as an agent method: may an agent that advertises `session.mcp.acp` answer `-32601` to
   an `mcp/message` request, given that it never provides servers? The docs list the method in
   `agentMethods` and say "in both directions" (overview.mdx:368), but they do not say the agent must
   implement the request side. This decides whether N5 FAILs or SKIPs on `-32601`. Relatedly, ERROR-006
   could probe `mcp/message` when `session.mcp.acp` is not advertised. Route to the user or to an
   MCP-over-ACP owner.
3. N3/N4 overlap the session-titles and session-config-options units. The orchestrator should make
   sure exactly one unit proposes each row.
