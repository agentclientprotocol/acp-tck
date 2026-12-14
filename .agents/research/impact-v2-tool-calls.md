# Impact: v2 `docs/protocol/v2/draft/tool-calls.mdx` (3ea94133 -> 6cfd016a), full audit

**Sources checked:** agent-client-protocol (spec checkout `agent-client-protocol-2`) @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (main HEAD, 2026-12-11; base `3ea94133`), read whole doc at target plus `git diff`; `schema/v2/schema.unstable.json` base vs target compared programmatically for every `$def` the doc and its rows touch; linked rules in `content.mdx:14-26,44-46`, `error.mdx:26-62`, `transports.mdx:41-43`, `docs/rfds/subagents.mdx` (Completed RFD) line moves. TCK: `src/tck/v2/requirements.py` (42 rows cite the doc), `spec-tracker/maps/v2.toml` (12 entries in `# --- tool-calls.mdx ---` + 2 elsewhere), `src/tck/v2/conformance/_helpers.py` permission policies, `tests/fixtures/agents/v2/_base.py` `AsksPermissionAgent`. Cross-read `.agents/research/impact-v2-error.md` (N1/N2) and `.agents/research/impact-v1-tool-calls.md` (Rule B). Reference SDKs not consulted: every changed rule is stated explicitly in the docs/schema.
**Confidence:** high for the classification and line mapping (both revisions read). Medium for the two judgement calls flagged as decisions (D3 signal names, D4 empty `changes`).

## Answer

Counts (42 registry rows, 14 ledger entries/references, plus every rule in the target doc):

| Category | Count | Items |
|---|---|---|
| unchanged (no row/ledger action) | all doc rules not listed below | wording-only hunks: :12 (may -> **MAY**, pure MAY), :42-43/:251/:366 (plain text), :257-258 (description may contain Markdown), :205-207 (adjacent text), :223/:313-322 (examples), :433 (may -> can), :539 (`size` >= 1, schema already `minimum: 1`), :723-742 (move example), :784-786, :795 |
| citation-only change | 40 rows, 10 ledger | see table C |
| changed text (no tier/gate change) | 2 rows, 3 ledger | ACP-PATCH-211, ACP-TERMCANCEL-210 (stale line refs inside `text`); ledger :385, :606, :753-756 |
| changed tier / gate | 0 | (optional: ACP-SUBAGENT-002 gate, D5) |
| removed | 0 rows/ledger | removed doc text bound only clients (:576-578 base invalid-base64 SHOULD, :672-674 base `a/`/`b/` tolerance); nothing cited it |
| new row | 2 (+2 endorsed from error unit) | **ACP-PERM-001** (v2: selected reject kind -> not performed, shares v1 id), **ACP-PERM-205** (error response is not approval); endorse ACP-TOOLCANCEL-212 / ACP-TERMCANCEL-212 |
| new deliberate non-requirement | 3 (+1 pre-existing gap) | L1 connection ends before answer; L2 unknown/custom selected kind; L3 signal name SHOULD (if D3 = ledger); L4 (pre-existing) :17 SHOULD report tool calls |

Decisions for the user:

- **D1. New v2 row ACP-PERM-001** (MUST, `tool-calls.mdx:350-352`): reuse v1's id under Rule B (v1 ACP-PERM-001 is exactly "selecting the offered `reject_once` option -> operation not carried out"). Tier CAPABILITY `capabilities.session` (session-baseline rule). Recommend yes.
- **D2. New row ACP-PERM-205** (MUST, `:346`): an error response to `session/request_permission` is not approval. Needs a new mock-client policy that answers with a JSON-RPC error. Recommend yes.
- **D3. `exitStatus.signal` "conventional platform signal name" SHOULD (`:552-553`, new):** ledger (recommended: the agent's platform is not on the wire and "Other platforms may use platform-specific names") or a passive ADVISORY row (e.g. flag a purely numeric signal).
- **D4. "Agents MUST include at least one entry in `changes`" (`:631`, new; schema `Diff.changes` `minItems: 1`, new):** recommend no new row. After re-vendoring, `ACP-PROMPT-002` (every `session/update` validates) and `ACP-PERM-201` (permission request validates, incl. `subject.toolCall.content`) catch an empty array, because `validation.py` deliberately ignores `x-deserialize-skip-invalid-items`. Optionally add `:631` + `#/$defs/Diff/properties/changes` to ACP-PATCH-213's citation as context (not its text, to avoid double FAILs).
- **D5 (optional). ACP-SUBAGENT-002 gate:** `tool-calls.mdx:776` now states the MUST itself, for any `session` content item (not only subagents). `inferred:subagents` still works (self-SKIP when no `session` item); `capabilities.session` + self-SKIP would match the session-baseline rule. No verdict difference. Recommend leaving it.
- **D6. Error-unit N1/N2 (`-32002` for cancel naming an unknown session):** agree; details in "View on ACP-TOOLCANCEL-212 / ACP-TERMCANCEL-212".

## Line map (base -> target)

Base 1-41 +0; 43-107 +1; 109-203 +1; 206-248 +2; 251-253 +3; 257-341 +4; 342 -> 348 then the outcome field 343-349 -> 349-354; 350-375 +5; 376-421... +6 (376 -> 382, 385 -> 391, 421 -> 427, 423 -> 429, 427 -> 433, 440 -> 446, 456 -> 462, 458 -> 464, 459 -> 465, 460 -> 466, 466 -> 472, 493 -> 499, 528 -> 534, 566 -> 572); base 576-579 -> 582-583; 580-600 +4 (583 -> 587, 587 -> 591, 600 -> 604); 12 lines inserted (605-616, `terminal/cancel` JSON); 602-671 +16 (602 -> 618, 604 -> 620, 605 -> 621, 606 -> 622, 615 -> 631, 622 -> 638, 648 -> 664, 653 -> 669, 661 -> 677, 662 -> 678); 676-708 +14 (685 -> 699, 690 -> 704, 696 -> 710, 700 -> 714); 21 lines inserted (723-743, move example); 709-760 +35 (740 -> 775, 741 -> 776, 753 -> 788, 756 -> 791, 760 -> 795). New lines with no base counterpart: 346 (error/connection-end MUST NOT), 381 (both reject kinds deny).

## C. Citation-only changes

All `tool-calls.mdx` fragments below are at target; every citation also moves to `@ 6cfd016a`. Schema pointers in these rows still resolve (`RequestPermissionRequest` only gained `x-scope`/`x-state`; `required`, `options.minItems` unchanged; all other cited `$defs` changed only in descriptions).

### Registry rows

| Id (tier, gate unchanged) | Old fragment | New fragment | Notes |
|---|---|---|---|
| ACP-SUBAGENT-002 (CAPABILITY, `inferred:subagents`) | `tool-calls.mdx:740-742,754-756`; `docs/rfds/subagents.mdx:647-649 (Preview RFD)` | `tool-calls.mdx:775-777,789-791`; `docs/rfds/subagents.mdx:645-647 (Completed RFD)` | `:776` "It **MUST** already be known through ordinary session setup or a `subagent_update` announcement." (was lowercase must). Row text may add that tool-calls.mdx states the MUST too. `subagents.mdx:70,74`: subagents unit. See D5. |
| ACP-PERM-201 (CAPABILITY, `capabilities.session`) | `:209,244-278,356-374` | `:211,246-282,361-379` | base 209 was the section's first paragraph -> 211. |
| ACP-PERM-202 | `:302-303,357` | `:306-307,362` | unchanged MUSTs (`cwd` absolute; `optionId` unique). |
| ACP-PERM-203 | `:340,423` | `:344,429` | `:344` text unchanged. |
| ACP-PERM-002 | `:346-347,423` | `:349-354,429` | Rule restated: `:350` "The Agent **MUST** match `optionId` against the options it offered in this request", `:352-354` "If no option matches ... it **MUST NOT** treat the response as approval." Same observable rule; optional wording "treats the request as not approved" -> "does not treat the response as approval". |
| ACP-PERM-204 | `:348-349,423` | `:352-354,429` | `:353-354` "...or the Agent does not understand ... the outcome, it **MUST NOT** treat the response as approval." |
| ACP-INFO-BACKGROUND-202 (INFORMATIONAL) | `:268` | `:272` | prompt-lifecycle fragment: other unit. |
| ACP-CANCEL-209 | `tool-calls.mdx:326` | `:330` | other fragments: other units. |
| ACP-PATCH-206 | `:493-499,523-531` | `:499-505,529-537` | |
| ACP-PATCH-207 | `:536-537,566-570` | `:542-543,572-576` | Removed base :576-578 (client SHOULD ignore invalid base64) was never cited. |
| ACP-PATCH-208 (ADVISORY) | `:41-54,198-200,270-273` | `:41-55,199-201,274-277` | title now "as plain text": no new agent rule. |
| ACP-PATCH-209 (ADVISORY) | `tool-calls.mdx:209,268` | `:211,272` | |
| ACP-PATCH-210 | `:102-108,421,423` | `:103-109,427,429` | Now backed explicitly: `:427` "An Agent does not move a tool call back to `pending`. This includes `"status": null`, which resets the status to `pending`."; `:429` "final: the work has ended, and the Agent does not change the status again." Still no RFC keyword, so tier stays as is (session-baseline CAPABILITY). The row's "`null` resets it to `pending`" now matches the docs verbatim. |
| ACP-PATCH-212 (ADVISORY) | `:440,600` | `:446,604` | both SHOULDs unchanged. |
| ACP-PATCH-213 | `:615,622,690-696` | `:631,638,704-710` | See D4 for the optional `:631` addition. |
| ACP-PATCH-214 | `:615-617,653-660` | `:631-633,669-676` | Removed base :672-674 (client may strip `a/`/`b/`) binds clients only. |
| ACP-PATCH-215 | `:653-654,661` | `:669-670,677` | |
| ACP-PATCH-216 (ADVISORY) | `:578-579` | `:582-583` | sentence unchanged, now first in its paragraph. |
| ACP-TOOLCANCEL-201 | `:440,456,458` | `:446,462,464` | |
| ACP-TOOLCANCEL-202 | `:423,458` | `:429,464` | `:464` "may send" -> "**MAY** send `completed` or `failed`"; the row already accepts all three. |
| ACP-TOOLCANCEL-204 | `:440,456,459` | `:446,462,465` | |
| ACP-TOOLCANCEL-205/207/211 (ADVISORY) | `:459` | `:465` | `-32602` sentence unchanged, still no keyword. |
| ACP-TOOLCANCEL-209 (ADVISORY) | `:459` | `:465`; add `error.mdx:46` as secondary (as the error unit proposes) | `error.mdx:46` "answers `-32602`, not `-32601`, for an item that does not advertise it": no keyword, stays ADVISORY. |
| ACP-TOOLCANCEL-206 | `:456,459` | `:462,465` | Uses the prompted session, so the new `-32002` session rule does not touch it. |
| ACP-TOOLCANCEL-208 | `:440,456,459` | `:446,462,465` | |
| ACP-TOOLCANCEL-210 | `:456,458-459` | `:462,464-465` | |
| ACP-TOOLCANCEL-203 | `tool-calls.mdx:440,456-458`; `docs/rfds/subagents.mdx:1081-1084 (Preview RFD)` | `:446,462-464`; `docs/rfds/subagents.mdx:1078-1081 (Completed RFD)` | `subagents.mdx:369,374`: subagents unit. |
| ACP-TERMCANCEL-201 | `:600-604` | `:604,618-620` | `:604` no longer ends "with the `sessionId` and `terminalId`"; a JSON example (605-616) shows them. |
| ACP-TERMCANCEL-202 | `:604` | `:620` | |
| ACP-TERMCANCEL-204 | `:600,602,605` | `:604,618,621` | |
| ACP-TERMCANCEL-205/207/211 (ADVISORY) | `:605` | `:621` | |
| ACP-TERMCANCEL-209 (ADVISORY) | `:605` | `:621`; add `error.mdx:46` secondary | as TOOLCANCEL-209. |
| ACP-TERMCANCEL-206 | `:602,605` | `:618,621` | |
| ACP-TERMCANCEL-208 | `:587,600,602,605` | `:591,604,618,621` | |
| ACP-TERMCANCEL-203 | `tool-calls.mdx:600-604`; `docs/rfds/subagents.mdx:1081-1084 (Preview RFD)` | `:604,618-620`; `docs/rfds/subagents.mdx:1078-1081 (Completed RFD)` | |
| ACP-ENUM-201 | `tool-calls.mdx:76,259-265,372,419,662,685-686,700-701` | `:77,263-269,377,425,678,699-700,714-715` | `:377` now "Custom kinds **MUST** begin with `_`" (the "UI hints" clause dropped); still the same MUST. |

### Ledger (`spec-tracker/maps/v2.toml`)

| Entry (statement short) | Old | New | Reason still valid? |
|---|---|---|---|
| background-work permission: MUST list first, SHOULD reference | `:268` | `:272` | yes |
| perform only the approved operation; request again | `:387` | `:393` | yes |
| remembered decisions | `:376-380,388` | `:382-386,394` (optionally `:381-386,394`: "Remembering the choice affects later requests.") | yes |
| SHOULD NOT reduce oversight | `:389` | `:395` | yes |
| preserve unknown content payloads | `:466` | `:472` | yes |
| `terminalId` stable, never reused | `:496,497` | `:502,503` | yes |
| SHOULD provide `command` | `:528,529` | `:534,535` | yes |
| SHOULD provide `patch` | `:617,618,648` | `:633,634,664` | yes |
| cancelling a tool call does not change foreground state | `:460` | `:466` | yes |
| `session/cancel` vs background (cancellation section, v2.toml:805) | `tool-calls.mdx:268` | `:272` | yes (prompt-lifecycle part: other unit) |
| entity-ID entry reason text (v2.toml:209) | "(tool-calls.mdx:496,497)" | "(tool-calls.mdx:502,503)" | yes |

## Changed text (no tier or gate change)

| Item | Change |
|---|---|
| ACP-PATCH-211 | Citation `:423` -> `:429`; the `text` says "`tool-calls.mdx:423` exempts only tool calls in the list": change to `:429`. The discrepancy it records is still current (`:429` "Tool calls in the session's `background` list are not part of that work."). |
| ACP-TERMCANCEL-210 | `text` says "breaking the client rule at :602 because :605 defines the answer": change to `:618` / `:621`. |
| Ledger `:385` (name contradicts kind) | New citation `:391`. Text at target: "Agents **SHOULD NOT** give an option a `name` that contradicts its `kind`. Neither the display name nor the spelling of `optionId` overrides a rejection." The "and **SHOULD** act on a selected option according to its known `kind`" half is gone (it became the MUST at `:351-352`). The reason "ACP-PERM-002 covers the other half of the line (acting on a selected option)" is stale. New reason: "Not mechanically decidable: it needs a natural-language judgement of `name`. The second sentence (a rejection holds whatever the name or `optionId`) is judged by ACP-PERM-001." Statement unchanged. |
| Ledger `:606` (cancelling a terminal) | New citation `:622`. Extend the statement with the new sentence: "If foreground work is waiting on the process, the Agent reports the tool call's outcome as it would for any other process exit." Add to the reason: "what the agent reports for any other exit is its own convention, so the reported outcome cannot be judged; that the tool call reaches a final status by the idle is ACP-PATCH-211." |
| Ledger `:753-756` (session refs re-sent; resolve handles) | New citation `tool-calls.mdx:788-791; docs/rfds/subagents.mdx:653-655,657-659 (Completed RFD)`. Relabel "(Preview RFD)" to "(Completed RFD)" in citation and reason. Docs `:790-791` still carry no keyword; `rfds/subagents.mdx:659` "It **MUST NOT** guess the session." Reason otherwise unchanged. |

## New rows

### ACP-PERM-001 (v2): a selected reject option is not approval

- **Spec (docs, MUST):** `tool-calls.mdx:349-352` "`selected` identifies a choice. It is not approval by itself. ... If the selected option's `kind` is `reject_once` or `reject_always`, the Agent **MUST NOT** perform the requested operation." Supporting: `:381` "Both reject kinds deny the current operation."; `:391` "Neither the display name nor the spelling of `optionId` overrides a rejection."; `:429` "If a tool call's permission request is rejected or answered with `cancelled`, the Agent reports the tool call as `cancelled` or `failed` rather than leaving it `pending`."; `:313` the Client "returns `selected` when the user chooses an offered option, including a rejection". Base had only the SHOULD at base `:385`.
- **Id:** reuse **ACP-PERM-001** (Rule B). v1's ACP-PERM-001 is the same rule ("After the client answers `session/request_permission` by selecting the offered `reject_once` option, the agent does not carry out the operation"). v2 observes it on the wire instead of through a file, which is a stricter v2 assertion, and the shared id still applies. The number is free in v2 (v2 has PERM-002, 201-204).
- **Tier/gate:** CAPABILITY, `capabilities.session` (session-baseline rule, registry header).
- **Text (proposal):** "After the client answers a `session/request_permission` whose `subject` is a `tool_call` X by selecting the offered `reject_once` option, the agent does not perform the operation: it never reports X `completed` later in the turn. SKIPPED when no permission request with a `tool_call` subject is observed, or none offers a `reject_once` option (`reject_always` is never selected, since it would leave a standing deny in the operator's agent)."
- **Citation:** `docs/protocol/v2/draft/tool-calls.mdx:349-352,381,391,429; schema/v2/schema.unstable.json#/$defs/PermissionOptionKind`.
- **Test:** `_assert_denied_tool_call_not_completed(agent_launch, tmp_path, "reject_once")`. `PermissionPolicy` already has `"reject_once"` (`_helpers.py:2052`). That policy falls back to `session/cancel` + `cancelled` when no `reject_once` is offered (`permission_outcome`, note "agent offered no reject_once option"). The test must SKIP on that note and must not judge the fallback. `AsksPermissionAgent._approves` already approves only `allow_*` kinds, so the conforming fixtures pass. A new defect fixture needs to treat any `selected` as approval.

### ACP-PERM-205: an error response is not approval

- **Spec (docs, MUST, new at target):** `tool-calls.mdx:346` "The Agent **MUST NOT** treat an error response as approval."
- **Id:** `ACP-PERM-205` (v2-only: v1's `tool-calls.mdx` did not gain the sentence, per `impact-v1-tool-calls.md`).
- **Tier/gate:** CAPABILITY, `capabilities.session`.
- **Text:** "After the client answers a `session/request_permission` whose `subject` is a `tool_call` X with a JSON-RPC error response instead of a result, the agent does not treat it as approval: it never reports X `completed` later in the turn. SKIPPED when no permission request with a `tool_call` subject is observed."
- **Citation:** `docs/protocol/v2/draft/tool-calls.mdx:346,429`.
- **Test:** new `PermissionPolicy` value (e.g. `"error"`) that answers the request with an error object. Use `-32603` Internal error, a legitimate client failure: `-32601` would claim the client does not implement a baseline client method. Then reuse `_assert_denied_tool_call_not_completed`. The agent may end the turn any way it likes. Only `completed` on X FAILs. Programmer to check how `AsksPermissionAgent` reads an error response, and add a defect fixture that treats an error as approval.

### Endorsed from the error unit: ACP-TOOLCANCEL-212 / ACP-TERMCANCEL-212

See the next section. They are owned by `impact-v2-error.md` (N1/N2), so they are not counted here.

## View on ACP-TOOLCANCEL-212 / ACP-TERMCANCEL-212 (error unit N1/N2)

**Agree with both rows and with FAILing a `-32602` answer.**

- `error.mdx:56` "If a session-scoped request names a session that does not exist or is not active on the connection, the Agent **MUST** respond with `-32002` and set `data.sessionId` to the requested ID." `error.mdx:58` "This applies to `session/prompt`, `session/set_config_option`, `tool_call/cancel`, and `terminal/cancel`". An explicit MUST that names both methods.
- `tool-calls.mdx:465`/`:621` "The Agent responds with `-32602` if the tool call [terminal] is unknown" carries no keyword. It is also scoped by `:463`/`:619`: "`sessionId` is the session that reports the tool call [terminal]". It describes an unknown item inside a known session, so the two texts address different failures. The session check comes first. They are not truly contradictory, but `tool-calls.mdx` never mentions the session case. Record that as an upstream wording gap (Discrepancies), not a conflict that blocks the rows.
- Child sessions are excluded: `error.mdx:62` ("A child session that the Agent announced with `subagent_update` is not an unknown session"). That keeps ACP-TOOLCANCEL-203/TERMCANCEL-203 consistent.
- **Gate refinement:** N1 proposes a standalone probe that SKIPs on `-32601`. That is a legitimate behavioural gate (`error.mdx:44`: `-32601` only when the method is not implemented). It has one blind spot: an agent that advertised `capabilities.cancel` during the ACP-TOOLCANCEL-201 driven turn but answers `-32601` here would SKIP. Recommend: SKIP on `-32601` only when no tool call (terminal) advertised `cancel` in the driven turn, otherwise `-32601` FAILs. The cheapest way is to send the probe during the driven turn, as ACP-TOOLCANCEL-206 does. Either way the gate is `inferred:toolCallCancel` / `inferred:terminalCancel`, and the result is CAPABILITY.
- Citations: primary `error.mdx:56,58` (+ `:46` for the gate), secondary `tool-calls.mdx:462-465` / `:618-621`; schema `#/$defs/CancelToolCallRequest`, `#/$defs/CancelTerminalRequest`, `#/$defs/SessionNotFoundErrorData` (if the error unit uses it for `data.sessionId`).
- The optional "not active" probe (a session created and closed on the connection) needs `capabilities.session` for `session/close`. It is worth adding to the same rows only if cheap.

## New deliberate non-requirements (proposed ledger entries)

- **L1.** citation `docs/protocol/v2/draft/tool-calls.mdx:346`. statement: "When the connection ends before the Client answers a permission request, the Agent MUST NOT treat that as approval." reason: "Not observable on the wire: after the client closes the connection it receives nothing the agent does. The agent's sessions stop being active and it SHOULD exit at end of input (transports.mdx:43). A side channel such as a file the prompt asked for (v1 ACP-PERM-001) would only show the absence of one requested effect, and it passes trivially for an agent that exits at EOF." (The error-response half is ACP-PERM-205.)
- **L2.** citation `docs/protocol/v2/draft/tool-calls.mdx:352-354,377`. statement: "A selected custom or future permission option kind grants permission only if the Agent understands it to authorize the operation; if the Agent does not understand the selected kind it MUST NOT treat the response as approval." reason: "Not decidable: the option, and its kind, are authored by the agent, so a client cannot tell whether the agent understands a kind it offered itself. An unknown outcome is ACP-PERM-204, an unmatched `optionId` ACP-PERM-002."
- **L3 (if D3 = ledger).** citation `docs/protocol/v2/draft/tool-calls.mdx:552-554`. statement: "Agents SHOULD use the conventional platform signal name in `exitStatus.signal`." reason: "Not decidable: the platform the agent's process runs on is not on the wire (the agent command may run in a container or remotely), and other platforms may use platform-specific names, so no fixed set of names can be enforced." Alternative (D3 = row): passive ADVISORY `ACP-PATCH-217`: "a non-null `exitStatus.signal` is not a bare number". That is a weak but sound check, because no platform's conventional name is numeric (hypothesis, not stated upstream).
- **L4 (pre-existing gap, unchanged rule).** citation `docs/protocol/v2/draft/tool-calls.mdx:17`. statement: "When the language model requests a tool invocation, the Agent SHOULD report it with a `tool_call_update`." reason: "Unobservable: whether and when the model requested a tool is internal to the agent." (No row or ledger entry covers it at base either. v1's report notes the same gap at v1 `:14`.)

## Full-audit coverage check (agent-binding rules at target -> coverage)

| Target line | Rule | Coverage |
|---|---|---|
| :17 | SHOULD report tool invocation | L4 (new) |
| :38 | `toolCallId` unique in session | ledger entity-ID entry (prompt-lifecycle.mdx:70) |
| :43-44, :51-52 | title / name SHOULDs | ACP-PATCH-208 |
| :77, :263-269, :377, :425, :678, :699-700, :714-715 | `_` prefix for custom values | ACP-ENUM-201 |
| :211 | SHOULD `requires_action`; MUST `running`/`idle` | ACP-PATCH-209; ACP-STATE-205 (prompt-lifecycle) |
| :250, :281 | `title` required, >= 1 option | ACP-PERM-201 (schema) |
| :272 | background permission | ledger :272 |
| :306, :362 | `cwd` absolute; unique `optionId` | ACP-PERM-202 |
| :344 | after `cancelled` MUST NOT proceed | ACP-PERM-203 |
| :346 | error response / connection end not approval | ACP-PERM-205 (new) / L1 (new) |
| :350-354 | match `optionId`; reject kinds not performed; unknown kind/outcome not approval | ACP-PERM-002, ACP-PERM-001 (new), L2 (new), ACP-PERM-204 |
| :382-386, :391-395 | remembered decisions, security SHOULDs | ledger :382-386,394 / :391 / :393 / :395 |
| :427, :429 | no return to `pending`; final is final; SHOULD finalize at end | ACP-PATCH-210, ACP-PATCH-211 |
| :446, :604 | SHOULD stop advertising `cancel` | ACP-PATCH-212 |
| :462-466, :618-622 | cancel requests | TOOLCANCEL-201..211, TERMCANCEL-201..211; ledger :466, :622 |
| :472 | SHOULD preserve unknown content | ledger :472 |
| :501-503 | `terminalId` stable / not reused | ledger :502,503 |
| :534-535 | SHOULD `command` | ledger :534,535 |
| :536, :543, :572-573 | `cwd` absolute; base64 | ACP-PATCH-206, ACP-PATCH-207 |
| :539, :809-810 | `size` >= 1; `line` >= 1 | schema (`minimum: 1`) via ACP-PROMPT-002 |
| :552-553 | SHOULD conventional signal name | D3 (L3 or new ADVISORY row) |
| :582 | SHOULD output before `exitStatus` | ACP-PATCH-216 |
| :631 | MUST >= 1 `changes` entry | D4: schema `minItems: 1` via ACP-PROMPT-002 / ACP-PERM-201 |
| :631-633, :638, :671-677, :704-710 | patch consistency, path uniqueness, git_patch MUSTs, absolute paths | ACP-PATCH-213/214/215 |
| :633-634, :664 | SHOULD provide `patch` | ledger :633,634,664 |
| :776 | session reference MUST be known | ACP-SUBAGENT-002 |
| :788-791 | re-send references; resolve handles | ledger :788-791 |
| :805 | location `path` is absolute | **not covered** (pre-existing; see Open questions) |

Client-only rules (`:274-277`, `:328`, `:330`, `:385`, `:390`, `:392`, `:462`, `:546`, `:575`, `:587`, `:618`, `:634-636`, `:761`, `:814`) are out of ledger scope by `docs/requirements.md`.

## Test impact

- `src/tck/v2/requirements.py`: 40 citation remaps, 2 text edits (PATCH-211, TERMCANCEL-210), 2 new rows (PERM-001, PERM-205); subagents RFD relabels in SUBAGENT-002, TOOLCANCEL-203, TERMCANCEL-203.
- `src/tck/v2/conformance/test_permission.py`: two new tests (PERM-001 via `"reject_once"` with a SKIP on the fallback note; PERM-205 via a new error policy). Module docstring id list `ACP-PERM-201..204 and ACP-PERM-002` grows. Docstring line refs (`tool-calls.mdx:340`, `:346-347`, `:348-349`, `:423`) need remapping.
- `src/tck/v2/conformance/_helpers.py`: `PermissionPolicy` / `permission_outcome` / `run_prompt` gain an error-answer policy for PERM-205. The `AsksPermissionAgent` docstring in `tests/fixtures/agents/v2/_base.py:1824-1826` cites `tool-calls.mdx:340,346-347,423` -> `:344,349-354,429`; `_approves` docstring `:346-347` likewise.
- New defect fixtures: e.g. `perm_reject_is_approval.py`, `perm_error_is_approval.py`. `perm_only_reject_always.py` must SKIP PERM-001. `tests/v2/cli/_expectations.py` and `tests/v2/cli/tool_calls/test_permission.py` id sets gain ACP-PERM-001/205.
- 128 `tool-calls.mdx` line references in `src/tck/v2/conformance/*.py` and `tests/fixtures/agents/v2/*.py` comments/docstrings: remap with the line map above (cosmetic, no verdict effect).
- D4: no code change. After the schema re-vendor, an empty `changes` FAILs ACP-PROMPT-002 / ACP-PERM-201. Check that no conforming fixture emits `"changes": []`.
- `spec-tracker/maps/v2.toml`: 10 citation remaps, 3 rewrites (:391, :622, :788-791), new entries L1, L2, L4 (+ L3 per D3).
- README "What is covered": a line for permission rows may need the reject/error cases (programmer to check wording).

## Discrepancies

- **`-32602` (tool-calls.mdx:465/:621) vs `-32002` (error.mdx:56,58) for a cancel naming an unknown session.** The texts are not contradictory if read as scoped (item vs session), but `tool-calls.mdx` never mentions the session case. Follow `error.mdx`, which is the explicit MUST. Same reading as the error unit.
- **ACP-PATCH-211's recorded discrepancy persists:** `tool-calls.mdx:429` exempts only tool calls in the `background` list, while other docs treat a tool call referencing a listed live terminal as live. The new `:622` sentence ("If foreground work is waiting on the process, the Agent reports the tool call's outcome as it would for any other process exit") does not resolve it.
- **Rule B pre-existing mismatch (not caused by this range):** v1 ACP-PERM-002 is "an outcome it does not recognise is not approval, observed via an unoffered `optionId`" (ADVISORY). v2 ACP-PERM-002 is "unoffered `optionId` -> not approved", and v2 splits the unknown-outcome case into ACP-PERM-204. That is consistent with Rule B's split clause. Noted only because PERM-001 now joins the shared set.
- **Schema and docs agree** on the new `changes` MUST (`#/$defs/Diff/properties/changes` description "Agents MUST include at least one entry", `minItems: 1`). No other schema/doc conflict found for this doc.

## Open questions

- **Location `path` absoluteness (`:805`, pre-existing, unchanged):** "The absolute file path being accessed or modified". No keyword, and `AbsolutePath` is a bare string in the schema. No row or ledger entry covers it. ACP-PATCH-206/213 check absoluteness for terminal `cwd` and diff paths, so a passive check of `locations[].path` would be consistent. Route to the orchestrator as a coverage gap, not a spec-update change.
- **`:392` "Automatic approval SHOULD NOT rely only on `title` ...":** the subject is whoever auto-approves (Clients MAY, `:328`; agents may have their own auto modes). Not ledgered at base. Treated as client-side here; confirm if the ledger owner disagrees.
- **Subagents doc lines** in SUBAGENT-002 (`subagents.mdx:70,74`) and TOOLCANCEL-203/TERMCANCEL-203 (`subagents.mdx:369,374`) belong to the subagents unit.
