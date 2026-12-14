# Impact: v2 `session-setup.mdx` (full audit, 3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, = checkout HEAD) vs `3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base): `docs/protocol/v2/draft/session-setup.mdx` (whole doc), `schema/v2/schema.unstable.json` (`$defs` named below), `docs/protocol/v2/draft/{error,subagents,prompt-lifecycle}.mdx` (the rules this doc relies on), `docs/docs.json` (RFD stages). acp-tck @ `spec-update-6cfd016` (`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, v2 tests and fixtures). I did not consult the reference SDKs: no rule here turned on runtime behaviour the spec leaves unstated.
**Confidence:** high for the classifications and citations, which I mapped line by line with a difflib base-to-target map. Medium for the tier proposals that are marked as decisions.

All `session-setup.mdx:N` citations below are at the **target** unless marked "base".

## Answer

78 registry rows and 26 ledger entries cite `session-setup.mdx` (23 in `citation`, 3 only in `reason`).

| Category | Rows | Ledger |
|---|---|---|
| unchanged | 19 | 4 (ledger[57], [58], [79]; the `:56` reason references in [75], [89], [93] count as one group) |
| citation-only change | 49 | 18 |
| changed text / tier / gate | 10 (5 change meaning, 5 change wording only) | 1 (ledger[30] reason) |
| removed | 0 | 0 |
| new | 2 proposed rows, plus 1 citation added to an existing row | - |
| new deliberate non-requirement | - | 1 that follows from this range, plus 4 older gaps the audit found |

**Decisions for the user:**

1. **ACP-RESUME-220: start judging `session_info_update`, `usage_update`, `config_option_update` and `available_commands_update` before `replay_complete`.** Until now they were only recorded, because base `:239` said an agent "need not replay" them. That sentence is gone. Target `:235` puts them under "Replay does not include" with a SHOULD NOT, and `:383` (MUST) says every update before `replay_complete` is replayed history. I recommend judging them (CAPABILITY, unchanged gate). Expect cross-check movement.
2. **ACP-MCP-201 / ACP-MCP-202: retier INFORMATIONAL -> ADVISORY.** Target `:778` replaces "either fails the request or continues" with "**SHOULD** continue without that server and tell the user". The existing probes already use a server that cannot launch or connect (`/bin/nonexistent-tck-mcp-server`, `http://127.0.0.1:1/...`), so the test would assert that `session/new` succeeds. The "tell the user" half has no fixed wire form, so I propose a ledger entry for it.
3. **ACP-SYSPROMPT-002 / ACP-SYSPROMPT-003: assert `-32602`.** Target `:569` changes "-32602 is the RECOMMENDED error" to "When the cause is the value itself, such as an unadvertised mode, an unsupported content block type ... the error **MUST** be `-32602`". Both probes are exactly those causes. `error.mdx:52` agrees. I recommend folding the code into the existing rows. Rule B allows it: a stricter v2 assertion keeps the shared id, and v1 still says RECOMMENDED.
4. **New ACP-SESSION-210 (provisional):** a new session that is not `idle` MUST get its `state_update` after the `session/new` response. Target `:105` makes this a new MUST, and the `NewSessionResponse` schema description states it too. CAPABILITY `capabilities.session`.
5. **New ACP-MCP-205 (provisional): stdio `command` must be absolute.** Target `:660-661` and the `McpServerStdio/properties/command` description say "Agents reject a request with a relative `command` with `-32602`". The sentence has no RFC keyword. I recommend a single ADVISORY row that includes the code, like ACP-MCP-204. The alternative is the ACP-SESSION-204/209 split (rejection CAPABILITY, code ADVISORY).
6. The four older gaps (ledger additions L2-L5 below) are optional. They come from the full audit, not from this range.

## 1. Unchanged (19 rows, 4 ledger entries or groups)

The cited lines have the same number and the same text at the target, or only non-normative wording moved (line 48: "may not store" -> "can skip storing"; line 103: "not a completed turn" -> "not completed work").

- **Rows:** ACP-SESSION-001 (`:86`), ACP-INFO-CANCEL-201 (`:52`), ACP-SESSION-206 (`:105`), ACP-SESSION-207 (`:100-101,105`), ACP-SESSION-208 (`:110,138,140`), ACP-RESUME-001 (`:146-147`), ACP-RESUME-207 (`:218-222`), ACP-RESUME-208 (`:221-222`; the "Malformed `replayFrom` values also result in `-32602`" text is still there), ACP-RESUME-216 (`:50,55`), ACP-RESUME-225 (`:55`), ACP-DELETE-001 (`:50`), ACP-FORK-201/202/206 (`:50`), ACP-FORK-204 (`:54`), ACP-FORK-205 (`:110,142`), ACP-OPTIONS-002 (`:50,52`), ACP-ERROR-003/004 (`:48-52`).
  - **ACP-SESSION-207:** `:105` dropped the example "such as `configOptions` and `availableCommands`" from the SHOULD and added "For `configOptions` and `availableCommands`, the response is required, as described below". Both are still initial state, so "SHOULD put initial state in the `session/new` response rather than sending notifications before it" still covers the row. You may add `:110` as context. The text needs no change.
  - **ACP-SESSION-208, ACP-RESUME-210, ACP-CONFIG-203:** `:138` dropped "and empty lists are omitted when serializing". No row or test relied on it (grep found none).
  - Other files cited by these rows (ACP-FORK-202's `docs/rfds/session-fork.mdx (Draft RFD)`, ACP-ERROR-003/004's `error.mdx`) belong to the `session-fork` and `error` units.
- **Ledger:**
  - ledger[57] (`:50`) and ledger[58] (`:230`).
  - ledger[79] (`:110`).
  - The reason references to `session-setup.mdx:56` in ledger[75], [89] and [93]. Line 56 is unchanged.

## 2. Citation-only changes (49 rows, 18 ledger entries)

Base-to-target line shift for this doc:
- base <=195: unchanged;
- base 199-212: -3;
- base 213-234: unchanged;
- base 235-236 -> 235-237;
- base 237 -> 238;
- base 239 deleted;
- base 241-379: -1;
- base 380 -> 379;
- base 381-383: -1;
- base 384 -> 383-385;
- base 385-496: +1;
- base 497-656: +3;
- base 657 -> 660-661;
- base 658 onward: +4.

### Rows

| Id | base -> target `session-setup.mdx` lines | Note |
|---|---|---|
| ACP-SESSION-002 | 86,600 -> 86,603 | |
| ACP-SUBAGENT-203 | 476 -> 477 | Text says "the Preview RFD does not state it": the subagents RFD is now **Completed** (subagents unit relabels) |
| ACP-SUGGEST-004 | 236 -> 237 | `:237` now says "**MAY** send a new `prompt_suggestions_update`" (was "may"); the row's SHOULD NOT is unchanged |
| ACP-CURSOR-002 | 339 -> 338 | |
| ACP-CURSOR-004 | 340-341 -> 339-340 | `:339` is the rule; `:340` changed wording (see CURSOR-001) but still says "A replayed cursor can carry a different anchor" |
| ACP-CANCEL-208 | 474-480 -> 475-481 | `:481` renames `-32800` to "Request cancelled"; the rule is the same |
| ACP-SESSION-204 / ACP-SESSION-209 | 613 -> 616 | |
| ACP-RESUME-202 | 140,214-216,232-237,344-346,424-427 -> 140,214-216,232-238,343-345,425-428 | `:235` is new, but the row already lists those kinds as "not judged" after the response, which is still right |
| ACP-RESUME-002 | 181-186 unchanged | Relabel `docs/rfds/subagents.mdx ... (Preview RFD)` -> `(Completed RFD)` |
| ACP-RESUME-204 | 290-295 -> 289-294 | |
| ACP-RESUME-205 | 303-321 -> 302-320 | |
| ACP-RESUME-206 | 37-38,344-346,424-429 -> 37-38,343-345,425-430 | |
| ACP-RESUME-209 | 214-216,228,290-292 -> 214-216,228,289-291 | Relabel the subagents RFD -> Completed |
| ACP-RESUME-210 | 110,138,356-358 -> 110,138,355-357 | |
| ACP-RESUME-212 | 234,433 -> 234,434 | |
| ACP-RESUME-213 / ACP-RESUME-217 / ACP-RESUME-224 | 431 -> 432 | RESUME-224: relabel the RFD -> Completed, and in the text "(the Preview RFD states it without a keyword; the docs govern)" -> "Completed RFD" |
| ACP-RESUME-214 | 443-446 -> 444-447 | |
| ACP-RESUME-219 | 362,381 -> 361,380 | |
| ACP-RESUME-221 | 382,406 -> 381,407 | |
| ACP-RESUME-222 | 388 -> 389 | See the optional extension in section 5 |
| ACP-RESUME-223 | 55,412-418 -> 55,413-419 | `:416` reworded: "After receiving the resume request, the Agent holds live updates and requests for each announced child until that child's `replay_complete`". This still supports "no `state_update` for the child precedes it". Relabel the RFD -> Completed |
| ACP-RESUME-226 | 55,297 -> 55,296 | `:296` changed only capitalization ("Agent and thought message IDs") |
| ACP-CLOSE-001 | 452-454,474-490 -> 453-455,475-491 | |
| ACP-CLOSE-002 | 474-478 -> 475-479 | |
| ACP-CLOSE-203 | 478 -> 479 | |
| ACP-CLOSE-204 | 52,480 -> 52,481 | `:481` adds "It still answers `session/prompt` requests that were pending", which matches the row's "never left unanswered" |
| ACP-CLOSE-205 | 476 -> 477 | |
| ACP-CLOSE-003 | 492-495 -> 493-496 | |
| ACP-DELETE-204 / ACP-ARCHIVE-201 | 478,480 -> 479,481 | |
| ACP-ADDDIRS-001 | 497-526 -> 500-529 | |
| ACP-ADDDIRS-202 | 501,524 -> 504,527 | `:527` "may differ" -> "**MAY** differ" (a Client rule; the agent still accepts) |
| ACP-ADDDIRS-203 | 522,528 -> 525,531 | |
| ACP-ADDDIRS-204 | 526,528 -> 529,531 | |
| ACP-SYSPROMPT-001 | 558-562,568 -> 561-565,571 | |
| ACP-SYSPROMPT-202 | 561-562,568 -> 564-565,571 | |
| ACP-SESSION-006 | 780,784 -> 784,788 | |
| ACP-CONFIG-203 | 138,356-358 -> 138,355-357 | |
| ACP-OPTIONS-009 | 646 -> 649 | |
| ACP-OPTIONS-004/005/006/007/011 | 596 -> 599 | |
| ACP-OPTIONS-008 | 100-103,105,596 -> 100-103,105,599 | |
| ACP-PATCH-211 | 476 -> 477 | |

### Ledger

| Entry (statement prefix) | base -> target |
|---|---|
| [21] "At the end of the connection (stdin EOF)..." | 57 -> 57. The line changed, but the cited clause "When the connection ends, its sessions stop being active" did not. The reason still holds |
| [32] "Replay and resynchronization apply metadata patches..." | 330-332 -> 329-331 |
| [56] elicitation cancel on close | 476 -> 477 |
| [59] "Agents SHOULD preserve the IDs of the other replayed entities..." | 297 -> 296 |
| [60] "Replay applies top-level `_meta`..." | 330-335 -> 329-334 |
| [61] "...SHOULD send a `cursor_update` for each cursor..." | 339 -> 338 |
| [62] "A resume without replay announces no cursors..." | 342 -> 341 |
| [63] "A session that was not active before a `session/resume`..." | 52,390 -> 52,391 |
| [64] "Agents SHOULD report known replay gaps..." | 392 -> 393 |
| [65] "If connection loss made a pending permission request..." | 440,441 -> 441,442 |
| [66] "Closing, deleting or archiving an active session frees..." | 476 -> 477 |
| [67] "`append` SHOULD get system-level precedence..." | 560,561,565 -> 563,564,568. `:568` says "the Agent **MAY** keep" (was "may"). See also L4 |
| [68] "Agents SHOULD NOT treat model output..." | 627,628 -> 630,631. See also L5 |
| [69] "On `session/resume` and `session/fork`, `mcpServers` is the complete set..." | 638 -> 641 |
| [70] "Agents SHOULD launch stdio MCP servers in the session's `cwd`..." | 696,715 -> 700,719 |
| [71] "...`command` with `args` as separate arguments, without a shell" | 782 -> 786 |
| [72] "Agents SHOULD NOT include `env` or `headers` values in model context..." | 784 -> 788 |
| [73] "Agents SHOULD send `headers` only to the configured origin." | 785 -> 789 |
| [129] "Closing a parent session stops the work of all its descendants..." | 476 -> 477. Also relabel `docs/rfds/subagents.mdx` -> `(Completed RFD)` (subagents unit) |

ledger[30]'s citation 333-335 -> 332-334 also moves. Its reason changes too: see section 3.

**ACP-SUBAGENT-018 (citation added, not a new row):** new target `:498` says "A [child session](...#restricted-methods) is the exception. Agents **SHOULD** reject a `session/close` that names one with `-32602`." ACP-SUBAGENT-018 (ADVISORY) already probes `session/close` on a child and expects `-32602`, and `subagents.mdx:384` agrees. Add `docs/protocol/v2/draft/session-setup.mdx:498` to its citation. The row is owned by the subagents unit.

## 3. Changed text, tier or gate (10 rows, 1 ledger entry)

### Meaning changes

**ACP-SYSPROMPT-002** (CAPABILITY `capabilities.session.systemPrompt`, tier unchanged)
- Old: "The error code is recorded, not asserted (`-32602` is only RECOMMENDED)."
- New: the error MUST be `-32602` on both the `session/new` and the `session/resume` probe (`_tck_unsupported` mode).
- Base `:566`: "JSON-RPC `-32602` (Invalid params) is the **RECOMMENDED** error for malformed or unsupported values".
- Target `:569`: "if the Agent cannot apply a supplied `systemPrompt`, it **MUST** return an error and **MUST NOT** create, resume, or fork the session. When the cause is the value itself, such as an unadvertised mode, an unsupported content block type, or content that exceeds its limits, the error **MUST** be `-32602` (Invalid params)".
- Corroborated by `error.mdx:52`: "A `systemPrompt` with an unadvertised mode, an unsupported content block type, or content that exceeds the Agent's limits gets `-32602`."
- New citation: `session-setup.mdx:562,569; error.mdx:52; schema .../SystemPromptMode`.

**ACP-SYSPROMPT-003**: same change for the non-text (`resource_link`) content probe ("an unsupported content block type").
- New citation: `session-setup.mdx:565,569; error.mdx:52; schema .../SystemPrompt/properties/content`.
- The row text should add "with `-32602`".

**ACP-RESUME-220** (CAPABILITY `capabilities.session`, tier unchanged): **decision 1**
- Old: judges `state_update`, `notice` and `prompt_suggestions_update` before `replay_complete`, and only records `session_info_update`, `usage_update`, `config_option_update` and `available_commands_update` because "the docs say both that an agent need not replay them and that it holds every update that is not history".
- Deleted base `:239`: "Agents need not replay historical `usage_update`, `session_info_update`, `config_option_update`, or `available_commands_update` notifications".
- New target `:235` (under "Replay does not include:"): "Historical `usage_update`, `session_info_update`, `config_option_update`, and `available_commands_update` notifications. They describe past values and **SHOULD NOT** be replayed."
- Target `:383`: "From the time the Agent receives the replay request until it sends `replay_complete`, each `session/update` it sends for that session **MUST** be [replayed history](#replay-contents). The Agent holds every other update ... Examples are ... `notice`, `available_commands_update`, `config_option_update`, and the updates of current-state synchronization." `session_info_update` (`:444`) and `usage_update` (`:449`) are current-state synchronization updates.
- Proposed: judge all seven kinds before `replay_complete`. New citation: `session-setup.mdx:232-238,343-345,383`.
- The test change is to `test_only_replayed_history_precedes_replay_complete`: move `_STATE_SYNC_KINDS` into the misplaced set. The docstring cites base `:239`.
- Alternative if the user prefers caution: keep RESUME-220 as it is and add an ADVISORY row for the four kinds that cites `:235` (SHOULD NOT). See Discrepancies D1.

**ACP-MCP-201** (INFORMATIONAL -> **ADVISORY**, no capability): **decision 2**
- The current text says the spec "lets it either fail the request or continue without that server".
- Base `:774`: "If a server fails to launch or connect, the Agent either fails the request or continues without that server. If it continues, it **SHOULD** tell the user".
- Target `:778`: "Agents **SHOULD** connect to all MCP servers specified by the Client. If a server fails to launch or connect, the Agent **SHOULD** continue without that server and tell the user, for example with a [notice](...)."
- Proposed text: "`session/new` with a stdio MCP server whose (absolute) `command` cannot be launched succeeds: the agent SHOULD continue without that server. Whether a `notice` for the session follows is recorded, never judged (a notice is only an example)." Gated in the test on `capabilities.session.mcp.stdio`, as today.
- Citation: `session-setup.mdx:647-662,778; schema .../McpServerStdio`.

**ACP-MCP-202** (INFORMATIONAL -> **ADVISORY**): same retier for the unreachable http server (`http://127.0.0.1:1/tck-nonexistent`), gated on `capabilities.session.mcp.http`.
- Citation: `session-setup.mdx:702-745,778; schema .../McpServerHttp`.

### Wording-only changes (tier and test unchanged)

- **ACP-CLOSE-206**:
  - Target `:481`: "After the close response, the Agent sends no notifications or requests for the session on that connection. It still answers `session/prompt` requests that were pending." (base: "no other messages"). The `CloseSessionRequest` schema description says the same.
  - Row text "no `session/update` and no agent -> client request" -> "no notification and no agent -> client request".
  - `_assert_no_session_messages_after` already flags any method-bearing message whose `params.sessionId` matches, so the test needs no change. Citation 480 -> 481.
- **ACP-MCP-203**:
  - Target `:637`: "including a transport they did not advertise and `sse`, which this protocol version does not define" (base: "and v1's `sse`").
  - Row text "v1's `sse`, which the spec names explicitly" -> "`sse`, which the spec names as undefined in this protocol version".
  - Citation 634,642 -> 637,645.
- **ACP-MCP-204**:
  - The rationale "an agent that launches servers before validating may fail with a launch error instead, which the spec allows without naming a code" no longer matches `:778`. Failing the request on a launch error now goes against a SHOULD.
  - Keep the row ADVISORY, because `:639` ("Agents reject duplicates with `-32602`") still carries no agent keyword. The schema `McpServerStdio/properties/name` now repeats it, also without a keyword.
  - Citation 636,774 -> 639,778.
- **ACP-CURSOR-001**:
  - Base `:341` "A full replay rebuilds the session's cursors, like its other entities" was removed. Target `:340`: "On a full replay, the Client **SHOULD** discard the cursors it held for the session and build them again from the replayed `cursor_update` notifications."
  - The row's "whose full replay rebuilds the session's cursors" should become "on which the client discards its cursors and rebuilds them from the replayed `cursor_update`s (`:340`); a replayed update carries its anchor like a first update (`:338`)". The judgement does not change.
  - Citation 339,341,379 -> 338,340,378.
- **ACP-RESUME-218**:
  - Target `:379`: "The Agent **MUST** send it for an empty replay too. It is then the first `session/update` the Agent sends for that session after it receives the request." (base: "empty history", "after the request").
  - Row text "(empty history, where it is required too)" -> "(empty replay ...)".
  - Citation 216,344-346,379-380 -> 216,343-345,378-379.

### Ledger reason change

**ledger[30]** ("To send the current metadata of an entity the Client may already hold, the Agent removes stale keys..."):
- The reason relies on "on a full replay it rebuilds rather than merges (`session-setup.mdx:300`)". That sentence was removed. Base `:299-301`: "A full replay is authoritative: Clients **SHOULD** rebuild all of the session's entities ... rather than merging". Target `:299-300`: "A Client attaching to a session can rebuild its transcript from a full replay. It contains the history the Agent retained, not necessarily everything the Client saw live."
- Proposed reason: "Not observable: a client cannot know which keys the agent considers current, so a stale key left behind cannot be told from one the agent still holds."
- Citation 333-335 -> 332-334.

## 4. Removed

None. No agent rule the registry or ledger relies on was deleted. The deleted text was:
- base `:239` (the "need not replay" permission), replaced by the stricter `:235`;
- base `:299-301` and `:341` (Client-side rebuild rules), rewritten;
- base `:421`, which had a typo: "No `replay_complete` means that the replay of every session is complete". It is replaced by target `:421`: "Each marker covers only its own session. The successful `session/resume` response confirms that the Agent finished the replay for the requested session and all the children it included." ACP-RESUME-223 already requires each announced child's `replay_complete` before the response, so nothing changes.

## 5. New

### ACP-SESSION-210 (provisional; first free number above SESSION-209)

- **Tier:** CAPABILITY `capabilities.session`, following the registry's baseline-session convention for MUSTs.
- **Text:** "When the last `state_update` for a new session that arrives before its `session/new` response reports a state other than `idle`, the agent sends a `state_update` for that session after the response: an agent whose new session is not `idle` MUST send the session's `state_update` after the response (a client may drop notifications for a session it does not know yet). SKIPs when no such pre-response `state_update` arrived."
- **Citation:** `docs/protocol/v2/draft/session-setup.mdx:105; docs/protocol/v2/draft/prompt-lifecycle.mdx:1335; schema/v2/schema.unstable.json#/$defs/NewSessionResponse`.
- **Spec:** target `:105`: "An Agent whose new session is not `idle`, for example because it started work when the session was created, **MUST** send the session's `state_update` after the response." The `NewSessionResponse` schema description says the same. `prompt-lifecycle.mdx:1335` restates it without a keyword.
- **Observation:** passive, on any plain `session/new`. Trigger: the last pre-response `state_update` for the new `sessionId` has `state` in `running`, `requires_action` or `unknown`, meaning the session was not idle when the response went out. Then require at least one `state_update` for that session after the response, within a quiet period.
  - An agent that reports non-idle only after the response is conforming and is not judged.
  - An agent that is not idle but never says so before the response cannot be detected. Record it in the row text.
- **Fixtures:**
  - Conforming agents never trigger it, so it SKIPs for them.
  - Add a negative fixture: `running` before the response, nothing after.
  - Add a positive control: `running` before the response, then `running` or `idle` after.

### ACP-MCP-205 (provisional): decision 5

- **Tier:** ADVISORY. The test is gated on `capabilities.session.mcp.stdio`.
- **Text:** "`session/new` with a stdio MCP server whose `command` is a relative path is rejected with `-32602`. ADVISORY: the sentence naming the agent's answer carries no RFC keyword (the MUST binds the value the client sends), and an agent that tries to launch it and fails may instead continue without the server (`:778`). The probe breaks the client rule that `command` be absolute on purpose."
- **Citation:** `docs/protocol/v2/draft/session-setup.mdx:660-661,778; schema/v2/schema.unstable.json#/$defs/McpServerStdio/properties/command`.
- **Spec:** target `:659-662`: "The path to the MCP server executable. It **MUST** be an absolute path. Agents reject a request with a relative `command` with `-32602`." Base `:657` said only "The absolute path to the MCP server executable".
- **Probe safety:** use `./nonexistent-tck-mcp-server`. The `./` prefix stops a `PATH` lookup and resolves inside the TCK's temporary `cwd`, so nothing real can run.
- **Alternative:** the ACP-SESSION-204/209 pattern: one CAPABILITY row for the rejection and one ADVISORY row for the code. I recommend against it here, because `:778` gives a non-validating agent a legitimate path to success.
- **Fixtures:** the conforming fixture base (`_setup_rejection` in `tests/fixtures/agents/v2/_base.py`) does not check `command` today. It would need a relative-command rejection, plus a negative fixture that accepts one.

### Optional extension: ACP-RESUME-222 to child sessions (an older gap, not caused by this range)

- Target `:413` says the replay-complete rules "apply to each session separately". `:416`: "After receiving the resume request, the Agent holds live updates and requests for each announced child until that child's `replay_complete`". Base `:414` already said that requests follow the child's `replay_complete`.
- RESUME-222 judges only requests for the resumed session. It could also judge requests naming an announced child before that child's `replay_complete`. That would be ADVISORY: `:389`'s SHOULD applied per session.
- Low priority. Leave it out unless the user wants it.

## 6. New deliberate non-requirements (proposed ledger entries)

**L1 (follows from this range, needed if decision 2 is taken).**
- statement: "If an MCP server fails to launch or connect and the Agent continues without it, the Agent SHOULD tell the user, for example with a notice."
- citation: `docs/protocol/v2/draft/session-setup.mdx:778`.
- reason: "Not observable as a violation: the channel is not fixed (a notice is only an example), so the absence of a `notice` is no evidence. ACP-MCP-201 records whether one followed."

The following are older gaps found by the full audit. They are optional.

**L2.**
- statement: "The session's `cwd` MUST be used for the session regardless of where the Agent subprocess was spawned, MUST remain the base for relative-path resolution, and MUST be part of the session's effective root set."
- citation: `session-setup.mdx:617-619`.
- reason: "Not observable from a client: it needs the model to resolve a relative path or act on files, which a driven TCK cannot trigger reliably. The stdio MCP launch directory is a separate SHOULD (ledger 'Agents SHOULD launch stdio MCP servers in the session's `cwd`')."

**L3.**
- statement: "Replaying a command reports its message; it does not execute the command again."
- citation: `session-setup.mdx:293-294`.
- reason: "Not observable: a replayed command message looks the same whether or not the agent re-ran it, and its side effects are internal to the agent."

**L4.** Extend ledger[67], or add a new entry.
- statement: "Agents SHOULD document what workspace or environment context they keep under `override`."
- citation: `session-setup.mdx:564`.
- reason: "Out of scope: a documentation duty, not a wire behaviour."

**L5.** Extend ledger[68] with `:623`, or add a new entry.
- statement: "The effective root set `[cwd, ...additionalDirectories]` SHOULD serve as a boundary for tool operations on the file system."
- reason: same as ledger[68].

**Not proposed:**
- `:434-436` "The snapshot and subsequent live state changes **MUST** be delivered in order, without replacing a newer state with a stale snapshot" is also in neither the registry nor the ledger. It is unobservable, because a client cannot tell a stale snapshot from a genuine transition. Ledger it if the user wants it to be exhaustive: statement as quoted, citation `:435-436`.
- A newly capitalized SHOULD in the schema (`McpServer/anyOf` "other": "Receivers that do not understand this transport **SHOULD** preserve the raw payload ...") binds intermediaries in practice. An agent that does not understand a transport MUST reject it with `-32602` (`:637`), so it never stores one. No entry.
- The retry of a forgotten idempotency key (`:57`) belongs to the prompt-lifecycle unit (see Open questions).

**Ledger reasons checked against the rule that a reason must not rest on a TCK choice:**
- ledger[69], [70] and [73] are already marked "Deferred" with real blockers (the stub records only its first launch, no HTTP MCP stub exists).
- ledger[56] is "Deferred" (elicitation needs an MCP stub that forwards it).
- ledger[65] ("the TCK's stdio session is one process") states a structural limit, not a choice.
- None rest on a TCK choice.

## Test impact

- `src/tck/v2/conformance/test_session_capabilities.py`:
  - `test_only_replayed_history_precedes_replay_complete` (RESUME-220, decision 1): judge `_STATE_SYNC_KINDS`; rewrite the docstring, which cites base `:239`/`:384`.
  - `_assert_new_session_refused` / `_assert_resume_refused` (SYSPROMPT-002/003): assert `INVALID_PARAMS` instead of recording the code. Update the comment block and docstring, which cite base `:559,562,566` and "only RECOMMENDED".
  - `test_new_session_with_{stdio,http}_mcp_server_recorded` (MCP-201/202): assert success. Update docstrings, the section header "(ACP-MCP-201/202 INFORMATIONAL ...)", and the `:774` cite.
  - New tests for SESSION-210 (in `test_session.py`, next to SESSION-206/207) and MCP-205.
- **Fixtures (`tests/fixtures/agents/v2/`):**
  - New negative fixture for the SYSPROMPT `-32602` code: rejects with, say, `-32603`.
  - New fixture that fails `session/new` when an MCP server cannot launch (MCP-201) or connect (MCP-202).
  - New negative fixture and positive control for SESSION-210.
  - New relative-command fixtures, and a change to `_base.py` `_setup_rejection` (MCP-205).
  - A fixture that sends one of the four kinds before `replay_complete` (RESUME-220).
  - Check that no expected-PASS fixture emits those four kinds before `replay_complete` (`_base.py` sends session info after it, per its docstring line 36).
- **CLI expectations:**
  - `tests/v2/cli/_expectations.py` and `tests/v2/test_registry.py` tier/id sets. MCP-201/202 appear in INFORMATIONAL-related sets at `_expectations.py:304-305,455-456,558-559` and `test_registry.py:429-430`; move them for the retier.
  - `tests/v2/cli/session_lifecycle/test_session_capabilities.py:671` (MCP loop) and the sysprompt fixture tests (`:186-280`).
  - New ids in the registry tests.
- **Cross-check:** RESUME-220 (some upstream agents may emit `available_commands_update` or `session_info_update` early during a load or replay) and MCP-201/202 (an agent that fails `session/new` on a dead MCP server becomes an ADVISORY FAIL, so the verdict is unaffected) may move. SYSPROMPT-002/003 are CAPABILITY: an upstream agent that advertises `systemPrompt` and rejects with another code would now FAIL.
- **Docstring and comment line references:** about 70 hardcoded `session-setup.mdx:<base line>` references in `src/tck/v2/conformance/*.py`, `tests/v2/**` and `tests/fixtures/agents/v2/*.py` (grep `session-setup.mdx:[0-9]`). `spec-impact --fix` does not rewrite them; remap them with the shift table in section 2. Most are at or below base line 195, or at `:613`/`:634`/`:636`/`:774`/`:784` (-> 616/637/639/778/788).
- **`README.md` "What is covered"**: update it if it describes MCP-201/202 as informational, or system-prompt code handling.

## Discrepancies

- **D1 (inside the doc, RESUME-220): `:235` vs `:383`.** `:235` puts historical `usage_update`/`session_info_update`/`config_option_update`/`available_commands_update` under a SHOULD NOT (do not replay). `:383` requires (MUST) that everything before `replay_complete` be replayed history "as Replay Contents defines it", and Replay Contents excludes them. So a historical one sent before `replay_complete` breaks both a SHOULD NOT and a MUST, and a current one breaks the MUST. A client cannot tell historical from current. The MUST is the stricter reading, and `:383`'s own examples name two of the kinds. I recommend following it (decision 1) and recording the tension in the row text.
- **D2 (MCP launch failure vs relative-command rejection):** `:778` (SHOULD continue without a failed server) and `:661` (reject a relative `command` with `-32602`, no keyword) point in different directions for an agent that does not validate paths. This is why MCP-205 is proposed as ADVISORY.
- **D3 (schema vs docs, minor):** `McpServerStdio/properties/command` says "Must be an absolute path" (lowercase), while docs `:660` say "**MUST**". Same rule; the docs govern.
- None between the docs and the schema on `ReplayComplete`, `CloseSessionRequest`, `NewSessionResponse` or `ResumeSessionRequest`: the target schema descriptions repeat the doc changes (hold live updates after receipt; "no notifications or requests"; the non-idle `state_update` MUST; "MAY keep" the stored prompt).

## Open questions (for other units)

- **prompt-lifecycle unit:** `:57` now says "A later `session/resume` reports current activity, not whether an unanswered prompt was inserted or its `idempotencyKey` was retained. Retrying with a forgotten key is a new submission". This affects only cross-connection idempotency rows and ledger entries (`ACP-PROMPT-2xx` idempotency, the retry ledger entries). It is not observable in one stdio process, the same reason as ledger[21].
- **Tracked Preview RFDs that overlap this doc** and need their own units: `rfds/v2/session-resume-replay`, `rfds/v2/session-replay-complete`, `rfds/v2/required-session-methods`, `rfds/v2/background-work` (all Draft -> Preview). Docs take precedence; those units should check them against target `session-setup.mdx:181-449`.
- **subagents unit:** relabel `docs/rfds/subagents.mdx` -> `(Completed RFD)` in ACP-RESUME-002/209/223/224, ACP-SUBAGENT-203's text and ledger[129]. Add `session-setup.mdx:498` to ACP-SUBAGENT-018.
- **session-fork unit:** ACP-FORK-202 cites `docs/rfds/session-fork.mdx:67 (Draft RFD)`. The new `docs/protocol/v2/draft/session-fork.mdx` page may now state that rule.
- **error unit:** ACP-ERROR-003/004 and ACP-SUBAGENT-018 also cite changed `error.mdx` lines.
