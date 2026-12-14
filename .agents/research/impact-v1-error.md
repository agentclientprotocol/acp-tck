# Impact: v1 `docs/protocol/v1/draft/error.mdx` (core doc), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ 6cfd016aa671d049c7ae35a0354f09b68168050c (base 3ea94133bb4e7cfdb1105df75660ff83e66acf62), checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`, read-only; acp-tck working tree on `spec-update-6cfd016` (clean at start). Reference SDKs not consulted: no rule here relies on runtime behaviour the spec leaves open.
**Confidence:** high for the classifications and line maps. Medium for the proposed set_title rows, because the session-titles unit also owns them.

## Answer

The whole doc was re-read at the target, together with every row and ledger entry that cites it or depends on it (core-doc escalation).

| Category | Count | Items |
|---|---|---|
| unchanged | 15 rows + 1 ledger | ACP-JSONRPC-002, JSONRPC-004, LIST-003, CLOSE-003, ERROR-001, ERROR-002, ERROR-003, ERROR-004, ERROR-006, ERROR-007, INFO-PARSE-001, INFO-INVALIDREQ-001, SYSPROMPT-002 (text alignment only), SCHEMA-001, SCHEMA-002; ledger "unrecognized code" |
| citation-only change | 4 rows + 1 ledger | ACP-ERROR-005, ARCHIVE-005, OPTIONS-003 (adds a citation), SUBAGENT-018; ledger `session/status` |
| changed text / tier / gate | 1 row + 1 ledger | ACP-ERROR-008 (the list of ACP-defined codes gains `-32003` and `-32004`); ledger `session/set_title` (now stable and stated in the docs, so the "Deferred unstable" reason is stale) |
| removed | 0 | (error.mdx:70 at base was moved to lines 47 and 57, not dropped) |
| new requirement (proposed) | 2 (+1 optional) | ACP-TITLE-001 (`-32002` for a nonexistent session), ACP-TITLE-002 (`-32602` for an empty title), optional ACP-TITLE-003 (a session that exists but is not active is not answered with `-32002`) |
| new deliberate non-requirement | 1 | `-32003` Quota exceeded |
| no action (client or intermediary rule) | 2 | `mcp/message` `-32004` and `-32002` bind the MCP provider (a Client or proxy), never the Agent |

**Decisions for the user:**
1. **ERROR-008: count unstable `-32003` and `-32004` as ACP-defined.** Recommended yes. Both are named members of `ErrorCode` at the target and appear in error.mdx. Re-vendoring the schema already makes `ERROR_CODES` include them, so the only manual edit is the row text.
2. **set_title ledger entry.** Recommended: split it. The `-32002` and `-32602` answers become ADVISORY rows gated in the test on `sessionCapabilities.title`. The generated-title SHOULD NOT clauses stay in the ledger, with a reason that is no longer "Deferred unstable". Coordinate with the `session-titles.mdx` impact unit so the rows are added once.
3. **Optional ACP-TITLE-003** ("a session need not be active"). It is a weak assertion, and the session-titles MAY-refuse clause (session-titles.mdx:105) complicates it. Add it or leave it out.
4. **`-32003` ledger entry** (not observable). Recommended to add.

## Line map for error.mdx (base -> target)

Lines 1-56 are identical. Base 57 -> 59. 59 -> 61. 61-63 -> 63-65. 65 -> 67. 67 -> 69. 68 -> 70. 69 -> 72. Base 70 (set_title bullet) was deleted, and its content is now at target 47 and 57. New target lines: 57, 71, 73, 74, 75. Line 37 was reworded but kept its line number. Line 47 had a sentence appended. Line 49 changed "recommended" to "**RECOMMENDED**".

## Unchanged

| Id | Citation (still valid at target) | Note |
|---|---|---|
| ACP-JSONRPC-002 | error.mdx:6-10 | |
| ACP-JSONRPC-004 | error.mdx:41-43 | |
| ACP-LIST-003 | error.mdx:47 | Only "So does a title the Agent rejects in `session/set_title`." was appended. The cursor clause is unchanged. |
| ACP-CLOSE-003 | error.mdx:55 | |
| ACP-ERROR-001 | error.mdx:9 | |
| ACP-ERROR-002, ACP-ERROR-007 | error.mdx:31,45-47 | Line 47 gained the set_title sentence. Their probes (`session/new` without `cwd`, unknown mode/config) are unaffected. |
| ACP-ERROR-003, ACP-ERROR-004 | error.mdx:51-55 | The new line 57 (set_title exception) does not touch the methods these rows probe. |
| ACP-ERROR-006 | error.mdx:30,41-43 | |
| ACP-INFO-PARSE-001 / INFO-INVALIDREQ-001 | error.mdx:28 / :29 | |
| ACP-SYSPROMPT-002 | session-setup.mdx:424,431 | error.mdx:49 now writes "`-32602` is **RECOMMENDED**". session-setup.mdx:431 already had "**RECOMMENDED**" at base, so the row's "recorded, not asserted" choice is not newly challenged (see Open questions). |
| ACP-SCHEMA-001/002 | `$defs/Error` | The `ErrorCode` change adds two `const` variants. The open "Other" variant remains, so validation does not change. |
| ledger "Receivers MUST treat an unrecognized error code as a generic failure." | error.mdx:37 | The MUST sentence is verbatim. Only the following SHOULD sentence was reworded. Revision bump only, and the reason still holds. |

## Citation-only changes

- **ACP-ERROR-005**: `error.mdx:29,61-63` -> `error.mdx:29,63-65` (`#requests-before-initialization`). The text is verbatim: "Agents **SHOULD** reject any request other than `initialize` that arrives before initialization completes with `-32600`."
- **ACP-ARCHIVE-005**: `error.mdx:69` -> `error.mdx:72` (`#unstable-features`). The text is verbatim.
- **ACP-OPTIONS-003** (cites no error.mdx line today; mentions error.mdx in its text). error.mdx:71 now names the method: "`session/options` with the `sessionId` of a session that does not exist gets `-32002`, as for [unknown sessions](#unknown-sessions). The session only has to exist. It doesn't have to be active on the connection." Add `docs/protocol/v1/draft/error.mdx:71` as a citation. The row's statement that the code is only a SHOULD, and so is not asserted, stays accurate: "as for unknown sessions" points to the line-53 SHOULD. The "only has to exist" half belongs to the session-config-options unit (see Open questions).
- **ACP-SUBAGENT-018**:
  - Citation changes: `error.mdx:57` -> `error.mdx:59`, and `subagents.mdx:419-428` -> `subagents.mdx:427-436`.
  - RFD citation: `docs/rfds/subagents.mdx:1088-1096 (Preview RFD)` -> `:1085-1093 (Completed RFD)`.
  - Text of error.mdx:59: the leading "**Draft only.**" is gone (subagents are stabilized; `protocol/v1/subagents` now has a stable page in docs.json). The rule is verbatim: "Agents **SHOULD** reject any other request that names a child with `-32602`."
  - Row text: it says "the Preview RFD leaves read-only operations their normal semantics". The stage word is stale. That sentence exists only in the RFD (now Completed, 1085). The docs imply it through subagents.mdx:427 ("A Client-initiated request or notification that changes a child session or its runtime is not permitted"). Suggested: cite subagents.mdx:427 as the primary source, and keep the RFD only as "(Completed RFD)" context or drop it.
  - Tier: ADVISORY, unchanged. The subagents unit owns the rest of this row.
- **Ledger `session/status`**: citation `error.mdx:68` -> `error.mdx:70`. The text is verbatim. `docs/rfds/session-status.mdx` is still Draft. The session-list unit owns the rest of the entry.

## Changed text / tier / gate

### ACP-ERROR-008 (text change; tier ADVISORY unchanged)

- **Old error.mdx:37:** "Implementation-specific errors **SHOULD** use codes outside `-32768` to `-32000` and `-32899` to `-32800`, which are reserved for JSON-RPC and ACP."
- **New error.mdx:37:** "Senders **SHOULD** use codes outside `-32768` to `-32000` and `-32899` to `-32800` for implementation-specific errors. Those ranges are reserved for JSON-RPC and ACP."
- The keyword and ranges are unchanged. The subject is now explicitly the sender, which for this TCK is the agent's replies.
- **Substantive change:** `schema/v1/schema.unstable.json#/$defs/ErrorCode` at the target adds `-32003` "Quota exceeded" and `-32004` "Overloaded" (both marked **UNSTABLE**, schema.unstable.json:4846-4856). The target error.mdx lists them at :73 and :74. Both lie in `-32768..-32000`, so before this change an agent returning either code would FAIL ACP-ERROR-008. After it, the agent should PASS.
- **Row text update:** the parenthesised list becomes "(`-32700`, `-32600`..`-32603`, `-32800`, `-32000`, `-32002`, and the unstable `-32003`, `-32004`)". Add `error.mdx:73-74` to the citation.
- **Code:** no logic change. `tck.v1.protocol.ERROR_CODES` is `_const_members("ErrorCode")` (src/tck/v1/protocol.py:135), so it picks up both codes when the schema is re-vendored. Its docstring (protocol.py:136, "`error.mdx`'s codes plus `-32800`") should be refreshed. Optional: add named constants `QUOTA_EXCEEDED = -32003` and `OVERLOADED = -32004` next to protocol.py:30-37. No test needs them.

### Ledger `session/set_title` (stale reason; split proposed)

- **Old citation:** `docs/rfds/session-set-title.mdx:178-179 (Draft RFD); docs/protocol/v1/draft/error.mdx:70; schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest`.
- **What changed:**
  - error.mdx:70 is gone. The rules are now at error.mdx:47 ("So does a title the Agent rejects in `session/set_title`", under Invalid parameters → `-32602`) and at error.mdx:57 ("`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on the connection. A session that does not exist gets `-32002`.").
  - Both moved out of "Unstable features" into "Common cases".
  - The new doc `session-titles.mdx` states them at :101-105, the generated-title SHOULD NOT / SHOULD at :107-110, and the gate `sessionCapabilities.title` at :30-51.
  - `SetSessionTitleRequest` and `SessionTitleCapabilities` are now in the stable `schema/v1/schema.json`.
  - The RFD is now Completed, so it is no longer tracked; prefer the docs.
- **Effect:** "Deferred unstable method" is no longer true. Both error codes are stated in the docs with no RFC keyword ("gets"). On the ERROR-007 / LIST-003 precedent (no keyword → ADVISORY), each is ADVISORY. The RFD tier cap no longer applies, but a cap would not have raised them anyway.
- **Proposal:** delete the error-code half from the ledger and add rows TITLE-001 and TITLE-002 (below). Keep a ledger entry for the generated-title clauses:
  - citation `docs/protocol/v1/draft/session-titles.mdx:109-110`
  - statement "After `session/set_title` succeeds the Agent SHOULD NOT replace the title with one it generates, and SHOULD discard a title it was generating."
  - reason "Not observable: when an agent generates titles is internal, so a window with no replacement proves nothing."
- This overlaps the session-titles unit. Whichever unit lands first owns the edit.

## New requirements (proposed)

| Id (proposed) | Tier / gate | Text | Citation (target) | How a test observes it |
|---|---|---|---|---|
| ACP-TITLE-001 | ADVISORY; capability None, test gated on `sessionCapabilities.title` (LIST-003 pattern) | `session/set_title` for a `sessionId` the agent never issued fails with `-32002`. `-32000` SKIPs. | error.mdx:57; session-titles.mdx:103; `schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest` | Send `{sessionId: "tck-never-created-session", title: "_tck title"}` and assert error code `-32002`. A success is a FAIL (silent create). Do not assert `data.sessionId` (see Open questions). |
| ACP-TITLE-002 | ADVISORY; test gated on `sessionCapabilities.title` | `session/set_title` on a session created on this connection with `title: ""` fails with `-32602`. | error.mdx:47; session-titles.mdx:104 ("A title that is empty after normalization always gets this error") | After `session/new`, send `title: ""` and assert `-32602`. A success is a FAIL. Normalization is MAY (:99) and can only shorten a title, so `""` is empty after any normalization. |
| ACP-TITLE-003 (optional) | ADVISORY; gated on `sessionCapabilities.title` + `.close` + `.list` | A session that exists but is not active on the connection is not answered with `-32002`. | error.mdx:57 ("doesn't have to be active"); session-titles.mdx:70-72 | Create a session, close it, and confirm it still appears in `session/list` (SKIP otherwise). Then `session/set_title` it and FAIL only on `-32002`. Any other error is allowed, because :105 lets the agent refuse a session it can't safely update, with an unspecified code. |

## New deliberate non-requirement (proposed ledger entry)

```toml
# --- error.mdx ---
[[not_requirement]]
citation = "docs/protocol/v1/draft/error.mdx:73; schema/v1/schema.unstable.json#/$defs/ErrorCode @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "A request that fails because a quota limit was reached gets `-32003` (Quota exceeded), whose `data` can carry `poolId`, `meterId` and `resetsAt`."
reason = "Not observable: a client cannot drive an agent to a quota limit or tell that a failure was caused by one, so neither the code nor a different code on a quota failure can be judged. A `-32003` that does arrive is accepted as ACP-defined by ACP-ERROR-008."
```

The rule appears in the docs (error.mdx:73, no RFC keyword), so the Draft `quotas-and-limits` RFD (:403-406) is not needed as a source. It may be added as "(Draft RFD)" context. The `data` fields are a MAY ("can carry"). v1 `schema.unstable.json` has no `QuotaExceededErrorData` `$def` (see Discrepancies), so a data-shape check could not be schema-backed anyway.

## No action: client or intermediary rules

- error.mdx:74 says `mcp/message` gets `-32004` when the receiver is at capacity. error.mdx:75 says `mcp/message` for an unregistered or released `serverId` gets `-32002`, and that MCP-server errors travel in the result's `error` field.
- `mcp/message` *requests* flow only agent → provider. The RFD says "An agent-to-provider request invokes one MCP operation" and that providers are "an ACP client or proxy" (docs/rfds/mcp-over-acp.mdx:5-9 and the two-direction list after "The binding uses one method name"; Draft RFD). The agent only receives `mcp/message` notifications.
- So these rules bind the Client or proxy. By docs/requirements.md "Agent-side only" they belong neither in a row nor in the ledger.
- error.mdx:61 (Clients SHOULD answer `-32002` for an unknown file or terminal) is a client rule. Its line moved from 59 to 61. No action.

## Test impact

- **Schema re-vendor:** `ERROR_CODES` grows by `-32003` and `-32004`. `test_reserved_range_codes_are_acp_defined` (src/tck/v1/conformance/test_errors.py:445) needs no change. No fixture returns `-32003` or `-32004`. `tests/fixtures/agents/v1/legacy_server_error_code.py` returns `-32001`, which is still undefined, so `tests/v1/cli/wire_format/test_errors.py:91-97` keeps passing unchanged.
- **`src/tck/v1/requirements.py`:**
  - ERROR-008: text and citation.
  - ERROR-005, ARCHIVE-005, SUBAGENT-018: citations. SUBAGENT-018 also needs the stage wording fixed.
  - OPTIONS-003: added citation.
  - All citations get the revision bump through `SCHEMA_REVISION`.
- **`src/tck/v1/protocol.py:136`:** docstring.
- **`spec-tracker/maps/v1.toml`:**
  - set_title ledger: split or delete.
  - `session/status` ledger: citation.
  - unrecognized-code ledger: revision.
  - New `-32003` entry.
  - The core_doc reason for error.mdx (v1.toml:106) is still accurate.
- **If TITLE-001/002(/003) are accepted:**
  - New tests: in test_errors.py or a new `test_session_titles.py`.
  - The conforming v1 fixture must advertise `sessionCapabilities.title` and implement `session/set_title`, returning `-32002` and `-32602` as specified.
  - Add a non-conforming fixture, for example one that accepts `""`, and its CLI test.
  - Update the id lists in tests/v1/cli/_expectations.py and tests/v1/cli/connection_setup/test_initialize.py.
  - Update README "What is covered" for v1.

## Discrepancies

1. **`-32004` scope.** The schema description is general: "The receiver cannot handle the request now because it, or a service it depends on, is at capacity" (schema.unstable.json:4853). The Draft RFD calls it "a new ACP code" (mcp-over-acp.mdx:190). error.mdx:74 assigns it only to `mcp/message`. An agent answering, say, `session/prompt` with `-32004` would PASS ERROR-008 because the code is in `ErrorCode`. That outcome is the right one, but the docs do not define such use.
2. **`QuotaExceededErrorData` missing from v1 JSON schema.** The `ErrorCode` `-32003` description in v1 `schema.unstable.json` references `QuotaExceededErrorData`, but there is no such `$def`. It exists in the v1 Rust model (agent-client-protocol-schema/src/v1/error.rs:58-70, feature `unstable_quota`) and in the v2 schema docs (docs/protocol/v2/draft/schema.mdx:8665). Probably the generator drops it because nothing `$ref`s it. Minor, with no TCK impact under the proposed ledger entry.
3. **SUBAGENT-018 wording difference (pre-existing, unchanged).** error.mdx:59 says reject "any other request that names a child". subagents.mdx:436 says "any other request that is not permitted for a child". The row text already records this.

## Open questions

- **`data.sessionId` for set_title and options.** error.mdx:71 says `session/options` gets `-32002` "as for unknown sessions", which implies `data.sessionId`. error.mdx:57 (set_title) says only "gets `-32002`". It sits in the Unknown sessions section but is called "an exception". Whether the line-53 `data.sessionId` SHOULD applies to set_title is ambiguous. TITLE-001 deliberately leaves it unasserted. Route to the session-titles unit if anyone wants it asserted.
- **`session/options` "only has to exist" (error.mdx:71 and session-config-options `#options-before-a-session-exists-unstable`).** This is a new positive rule: an existing session that is not active must not get `-32002`. Route to the session-config-options impact unit. It is testable the same way as TITLE-003.
- **`session/fork` of a nonexistent session gets `-32002`** (error.mdx:69, unchanged text; also session-fork.mdx:127). No v1 row or ledger entry covers it. session-fork.mdx is a new doc, so route to that unit.
- **systemPrompt `-32602`.** It has been RECOMMENDED since base (session-setup.mdx:431), but SYSPROMPT-002 only records it. A separate ADVISORY assertion would be a pre-existing gap, not caused by this update. Raise it only if the user wants it.
- **`-32003` and the `quota` capability.** error.mdx:73 does not gate `-32003` on the `quota` capability, while the v2 overview table lists "Agent `quota` capability" as its gate (docs/protocol/v2/draft/overview.mdx:367). This does not matter for the proposed ledger entry. It is noted for the quotas work, if that is ever tracked.
