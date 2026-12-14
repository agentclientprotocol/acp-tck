# Impact (v1): `docs/protocol/v1/draft/session-setup.mdx`, 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol spec checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`,
base `3ea94133`, target `6cfd016a` (not pulled or modified); TCK `src/tck/v1/requirements.py`,
`spec-tracker/maps/v1.toml`, `src/tck/v1/conformance/_helpers.py` on branch `spec-update-6cfd016`.
Reference SDKs not consulted: no requirement here relies on runtime behaviour the spec leaves implicit.
**Confidence:** high. All eight hunks are one line for one line, the schema shapes behind every row are
unchanged, and every cited line was compared at base and target.

## Answer

The doc changed in three commits: `a63d76fe` (internal links now point at `/protocol/v1/draft/...`),
`fc697836` (RFC 2119 keywords in capitals) and `fa7a17b6` (stdio MCP `env` marked `required`). **Every hunk
replaces one line with one line, so no line number in this doc moved.** Every `session-setup.mdx:<n>`
citation in the registry and ledger still points at the same text, and only the `@ <commit>` pin changes.

Counts for the 34 registry rows and 5 ledger entries that cite this doc:

- **unchanged:** 33 rows and 5 ledger entries (only the commit pin is refreshed).
- **citation-only change:** 1 row, `ACP-CLOSE-002`. Its *prompt-turn.mdx* lines moved up by 19 (`855,862,866` -> `836,843,847`).
- **changed text, tier or gate:** 0.
- **removed:** 0.
- **new:** 0.
- **new deliberate non-requirement:** 0 caused by this diff. One optional ledger backfill for a rule that was already there is proposed below as a decision.

**`env` is now required on stdio MCP servers:** this is a docs-only fix. The schema already listed `env` in
`McpServerStdio.required` at the base commit (`schema/v1/schema.unstable.json#/$defs/McpServerStdio`, `required:
[name, command, args, env]` at both commits; that def did not change at all). The TCK already sends `env` every
time: `stdio_mcp_server()` builds `"env": env or []` (`src/tck/v1/conformance/_helpers.py:36`), and it is the only
place the v1 TCK builds an `McpServer` entry. Nothing changes in `ACP-SESSION-003`, in what the TCK sends, or in
the fixtures.

**Keyword sweep:** in this doc it uppercased only permissive or client-side words: lines 146, 150, 390 (client
MUST/MAY) and 430 (MAY). No agent-side SHOULD or MUST appeared or changed. No row or ledger entry is retiered.

**Decisions for the user:**

1. (Optional) Backfill the ledger for one agent-side rule that was already in the doc at base and is covered by
   neither a row nor the ledger: notices SHOULD NOT be replayed (line 144-145). Its neighbouring sentence was
   touched by the sweep. The same applies to a few other gaps that predate this update (listed under
   "Unchanged rules with no row or ledger entry"). These gaps were not caused by this diff.

## Hunks (target lines)

| Line | Section | Change | Effect |
|---|---|---|---|
| 6 | (intro), core | links `/protocol/v1/overview#client` -> `/protocol/v1/draft/overview#client` (and `#agent`) | none |
| 8 | (intro), core | link `/protocol/v1/initialization` -> `/protocol/v1/draft/initialization` | none (client rule) |
| 146 | Loading a session | notices: "the Agent may emit" -> "**MAY** emit" | permissive; no row |
| 150 | Loading a session | suggestions: "the Agent may send" -> "**MAY** send" a new `prompt_suggestions_update` after loading | permissive; matches `ACP-SUGGEST-004` |
| 343 | Closing a session | link `/protocol/v1/prompt-turn#cancellation` -> `/protocol/v1/draft/prompt-turn#cancellation` | none |
| 390 | Additional workspace roots | "Clients must send the full intended additional-root list again" -> **MUST**; "That list may differ" -> **MAY** | client-side; no row |
| 430 | System prompt | "When it is omitted, the Agent may keep a prompt..." -> **MAY** | permissive; no row |
| 515 | MCP servers > Stdio transport | `<ParamField path="env" type="EnvVariable[]">` -> `... required>` | docs now match the schema |

Schema descriptions changed in the same way, with no structural change (compared ignoring `description`):
`NewSessionRequest`/`LoadSessionRequest`/`ResumeSessionRequest` `additionalDirectories` ("must" -> "MUST",
"may" -> "MAY"); `LoadSessionRequest`/`ResumeSessionRequest` `systemPrompt` ("may" -> "MAY"); `McpServer`
(`mcp_capabilities.http` -> `mcpCapabilities.http` in descriptions). `configOptions` descriptions also changed
("When they include the field, they MUST send an array"). That belongs to the session-config-options unit, see
Open questions. `McpServerStdio`, `EnvVariable`, `New/Load/ResumeSessionResponse`, `Close*`, `SystemPrompt*` and
`SessionAdditionalDirectoriesCapabilities` are byte-identical.

## Classification

### Unchanged (only the commit pin is refreshed)

Every `session-setup.mdx` line below holds the same text at both commits, except where a hunk changed a word
noted in the table.

| Id | Tier / gate | session-setup citation (same at target) | Notes |
|---|---|---|---|
| ACP-SESSION-001 | MANDATORY | :73 | `NewSessionResponse` change is a `$ref` closure only (description of `SessionConfigOptionCategory`) |
| ACP-SESSION-002 | MANDATORY | :73 | same |
| ACP-SESSION-003 | MANDATORY | :493,501-526 | :515 now says `env` is `required`, which matches the row ("`name`, absolute `command`, `args`, `env`") and the schema. `McpServer` change is description only |
| ACP-SESSION-004 | ADVISORY | :663 | "Agents **SHOULD** connect to all MCP servers specified by the Client." unchanged |
| ACP-SESSION-006 | ADVISORY | :673 | security bullet unchanged |
| ACP-LOAD-001 | CAPABILITY `agentCapabilities.loadSession` | :106,110-210 (`{}` at 201-210) | 146/150 hunks are inside the range but only turn may into MAY. `LoadSessionRequest` change is description only |
| ACP-LOAD-002 | CAPABILITY `loadSession` | :136-142,201-202 | prompt-turn.mdx:40 is the same text at target |
| ACP-LOAD-003 | ADVISORY | :204-210 | |
| ACP-RESUME-001 | CAPABILITY `sessionCapabilities.resume` | :249-254,276-287 | `ResumeSessionRequest` change is description only |
| ACP-RESUME-002 | CAPABILITY `sessionCapabilities.resume` | :276-279 | |
| ACP-CLOSE-001 | CAPABILITY `sessionCapabilities.close` | :338-353 | :343 is a link fix |
| ACP-CLOSE-003 | ADVISORY | :356-359 | error.mdx:55 is the same text at target (error hunks at 49 and 57 are 1:1 or below 55) |
| ACP-ADDDIRS-001 | CAPABILITY `sessionCapabilities.additionalDirectories` | :363-392 | :390 sweep is client-side. :388 "each entry **MUST** be an absolute path" was already a capital MUST |
| ACP-SYSPROMPT-001 | CAPABILITY `sessionCapabilities.systemPrompt` | :423,427 | |
| ACP-SYSPROMPT-002 | same | :424,431 | |
| ACP-SYSPROMPT-003 | same | :427,431 | |
| ACP-SUGGEST-004 | ADVISORY | :150 | still "**SHOULD NOT** be replayed". The new "**MAY** send ... after loading finishes" matches the row's request-to-response window. prompt-turn.mdx:425 changed the same way (may -> MAY) and stays on line 425 |
| ACP-CLIENTCAP-005 | MANDATORY | :139-142 | |
| ACP-CLIENTCAP-009 | MANDATORY | :152 | still "Unstable session cursors" |
| ACP-CURSOR-001 | MANDATORY | :154,156 | other citations (prompt-turn 617..., 707-708) belong to the prompt-turn unit; prompt-turn lines after 682 moved up by 19 |
| ACP-CURSOR-002 | MANDATORY | :154 | same caveat (prompt-turn 652-674 are before 682; check in that unit) |
| ACP-CURSOR-004 | ADVISORY | :155,157 | |
| ACP-AUTH-003 | CAPABILITY `inferred:authMethods` | :10 | :10 is unchanged and still lowercase "may fail with an `auth_required` error" |
| ACP-AUTH-005 | ADVISORY | :10 | same |
| ACP-OPTIONS-004/005/006/007/008/011 | as in registry | :456 | :456 unchanged and still under "(unstable)". Their `session-config-options.mdx` citations and the `configOptions` "MUST send an array" wording belong to the session-config-options unit |

Ledger entries in `spec-tracker/maps/v1.toml` under `# --- session-setup.mdx ---` all stay as they are, with only
the pin moved to `6cfd016a…`. The text is the same at both commits:

| Ledger citation | Target text |
|---|---|
| :154 | "The Agent **SHOULD** send a `cursor_update` for each cursor in the loaded history that it still accepts." |
| :486-487 | the root-set SHOULD NOT / SHOULD bullets |
| :671 | "Agents **SHOULD** launch `command` with `args` as separate arguments, without a shell." |
| :673 | "Agents **SHOULD NOT** include `env` or `headers` values in ..." |
| :674 | "Agents **SHOULD** send `headers` only to the configured origin." (still Deferred; the TCK still has no HTTP MCP stub) |

The core-doc entry `path = "docs/protocol/v1/draft/session-setup.mdx"`, `sections = ["(intro)", "Session ID",
"Working directory"]`, is still valid. All three headings exist at the target (lines 6-10, 458, 470), and "Session
ID" and "Working directory" are untouched.

### Citation-only change

- **ACP-CLOSE-002** (CAPABILITY `sessionCapabilities.close`). The `session-setup.mdx:342-344` citation is unchanged
  (line 343 only had its link fixed to `/protocol/v1/draft/prompt-turn#cancellation`). The other half of the citation is
  `docs/protocol/v1/draft/prompt-turn.mdx:855,862,866`. Those lines moved because of prompt-turn hunks
  `-682,20 +682,1`, which also moves `Stop reasons` from 817 to 798. The text is identical at the new lines:
  - :855 -> **:836** "After all ongoing operations have been successfully aborted ... the Agent **MUST** respond to the original `session/prompt` request with the `cancelled` stop reason."
  - :862 -> **:843** "Agents **MUST** catch these errors and return the semantically meaningful `cancelled` stop reason ..."
  - :866 -> **:847** "The Agent **MAY** send `session/update` notifications ... but it **MUST** ensure that it does so before responding to the `session/prompt` request."
  - New citation: `docs/protocol/v1/draft/session-setup.mdx:342-344 -> docs/protocol/v1/draft/prompt-turn.mdx:836,843,847 (X2, X3)`.
    (The prompt-turn unit may already do this remap. Make it once.)

### Changed text, tier or gate / removed / new

None. Neither the doc nor the schema adds, drops or retiers any agent-side rule in this range.

### Unchanged rules with no row or ledger entry (gaps that predate this update; for a decision, not part of this diff)

Re-checking the whole doc (core escalation) found these agent-side rules. Their text is identical at base and
target, and they are neither registry rows nor ledger entries:

| Target line | Rule | Observability (v1) |
|---|---|---|
| :144-145 | Live-only notices "are not conversation history and **SHOULD NOT** be replayed." (The next sentence, :146, is the swept MAY.) | Weak. Notices have no ID (prompt-turn.mdx:355) and may be sent "at any point while a session exists" (prompt-turn.mdx:310), so a notice inside the `session/load` window cannot be told apart from a live one. The TCK also cannot trigger a notice. **Proposed ledger entry:** citation `session-setup.mdx:144-145 @ 6cfd016a…`; statement "Live-only notices are not conversation history and SHOULD NOT be replayed during `session/load`."; reason "Not observable from a client: notices carry no ID and may be sent at any time a session exists (prompt-turn.mdx:310,355), so a notice during the load window cannot be told from a live one, and the TCK cannot make an agent raise one." |
| :475 | `cwd` "**MUST** be used for the session regardless of where the Agent subprocess was spawned" (core section) | Only visible through paths in agent-initiated `fs/*` or `terminal/*` requests, which need the model to act. Not reliably drivable. |
| :479 | the root set "**SHOULD** serve as a boundary for tool operations" | Same as the :486-487 ledger entry (needs out-of-root attempts). |
| :389-390 | omitting the field or sending `[]` activates no roots and "does not restore stored roots implicitly" | The agent's root set is internal state. |
| :425 / :426 / :430 | `append` **SHOULD** have system-level precedence; Agents **SHOULD** document what `override` keeps; a differing `systemPrompt` **SHOULD** be applied | Prompt assembly is internal; "document" is not a protocol behaviour. |
| :495 | "new Agents **SHOULD** support the HTTP transport" | `mcpCapabilities.http` is visible, but "new" is not, so an ADVISORY row would misjudge established agents. |

I did not find any record of a decision on these. Whether to backfill them is up to the orchestrator and user,
and they do not block this update.

## Test impact

- **No test, fixture or CLI expectation changes** for this doc. `tests/v1/cli/_expectations.py`,
  `tests/v1/cli/session_lifecycle/*` and the v1 fixtures need no edits. `tests/fixtures/agents/v1/_base.py:512` and
  `leaks_mcp_env.py:29` read `server.get("env") or []`, which is still fine because the TCK always sends `env`.
- Docstrings that cite this doc's lines (`src/tck/v1/conformance/test_session_capabilities.py:933,1005,1043`,
  `tests/fixtures/agents/v1/_base.py:104`, which cite `:424`, `:427` and `:431`) still point at the right text.
- Registry: refresh the `ACP-CLOSE-002` prompt-turn lines (above). Everything else moves with the
  `SCHEMA_REVISION` pin. Ledger: the pin refresh for the five session-setup entries, plus the optional :144-145
  entry if accepted.
- README "What is covered" (`README.md:283-285,322`) stays accurate.

## Discrepancies

- None in the target. The base had a docs/schema mismatch (docs: `env` optional; schema: `env` required), and
  `fa7a17b6` resolved it in favour of the schema ("The v1 schema requires all four ... session/new with a stdio
  server that omits env is rejected"). The TCK already followed the schema.
- Minor, not a conflict: `McpServerStdio.env` carries `x-deserialize-default-on-null: true`, so `"env": null`
  is tolerated on receipt while a missing `env` is not. This does not matter to the TCK, which never sends either.

## Open questions

- The `configOptions` schema descriptions on `New/Load/ResumeSessionRequest` changed from "Omitted and `null` are
  equivalent to an empty list" to "When they include the field, they MUST send an array". Route this to the
  session-config-options unit (`ACP-OPTIONS-*`, ledger `x-deserialize-default-on-null`). Session-setup :456 itself
  is unchanged.
- The `ACP-CURSOR-001` prompt-turn citation `707-708` falls after the prompt-turn `-682,20 +682,1` hunk, so its
  lines move. That belongs to the prompt-turn unit.
- The optional ledger backfill above (:144-145, and possibly the other unchanged gaps).
