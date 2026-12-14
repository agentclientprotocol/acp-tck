# Impact: tracked RFD `docs/rfds/v2/terminal-output.mdx` (v2), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; checkout HEAD),
diffed against base `3ea94133`; acp-tck `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml` on branch
`spec-update-6cfd016`. Reference SDKs not consulted: no rule here depends on runtime behaviour the spec leaves implicit.
**Confidence:** high. The RFD is short. Every agent-binding rule in it maps 1:1 onto the v2 draft docs/schema, and
the doc-side remaps are already in `impact-v2-tool-calls.md`.

## Answer

- **Stage:** Preview at target (`docs/docs.json:225` group "Preview" > `:228` "v2" > `:242` `rfds/v2/terminal-output`).
  It was Draft at base. The only hunk is the revision-history line `docs/rfds/v2/terminal-output.mdx:197`
  ("2026-11-20: Moved to Preview with the other v2 RFDs.").
- **No v2 row or ledger entry cites this RFD**, so there are no stage labels to refresh. I grepped `src/`,
  `spec-tracker/`, `docs/`, `tests/`, `cross-check/` and `README.md` for `terminal-output` and `rfds/v2/terminal`. The
  only hit is a docstring in `tests/v2/cli/session_replay/test_resume.py:229` that uses "terminal-output" as a plain
  word, not as a citation.
- **Counts for this unit:** unchanged 10 (all docs-governed; the tier cap does not apply), citation-only 0 (the
  doc-line remaps for the covering rows belong to the tool-calls unit), changed 0, removed 0, new rows 0, new ledger
  entries 0 (1 optional, see R12).
- **Decisions for the user:**
  1. None that this unit owns. The signal-name SHOULD (R8) used to exist only as lowercase "should" in this RFD. The
     docs now state it as **SHOULD**, so the tier cap is moot and the decision is already filed as
     `impact-v2-tool-calls.md` D3 (ledger L3 vs ADVISORY row). This RFD adds nothing that changes that decision.
  2. Optional (R12): the RFD's lowercase "Agents should update both [terminal exit status and tool call status] when
     both states change" is not in the docs. Recommendation: nothing (no row, no ledger entry). An optional ledger
     entry is drafted below in case the user wants every Preview-RFD statement accounted for.

## Rules the RFD places on agents, and where the docs state them

The RFD's line numbers are at the target. The docs are `docs/protocol/v2/draft/tool-calls.mdx` at the target unless
noted.

| # | RFD rule (RFD line) | RFD keyword | Docs/schema statement (governs) | Covering row / ledger | Classification |
|---|---|---|---|---|---|
| R1 | `terminalId` unique in session, stable, **MUST NOT** be reused (`:31`) | MUST NOT | `tool-calls.mdx:501-503` (same MUST NOT) | ledger `v2.toml:741-743` (unobservable). Tool-calls report remaps it `:496,497 -> :502,503` | unchanged (docs) |
| R2 | v2 `terminal` `ToolCallContent` `{type, terminalId}`, display anchor only (`:37-46`) | shape | `tool-calls.mdx:490-500`; schema `$defs/Terminal` | schema validation of updates (ACP-PROMPT-002 per tool-calls report) | unchanged (docs) |
| R3 | `terminal_update` is an upsert keyed by required `terminalId`, with patch semantics (`:74-79`) | shape | `tool-calls.mdx:529-532`; schema `$defs/TerminalUpdate` (only `terminalId` required) | ACP-PATCH-206 (`terminalId` present) | unchanged (docs) |
| R4 | Agents **SHOULD** include `command` on the first update "when the terminal represents a command" (`:83`) | SHOULD | `tool-calls.mdx:534-535` "Agents **SHOULD** provide it on the first update when applicable" | ledger `v2.toml:746-748` (not decidable). Tool-calls report remaps it `:528,529 -> :534,535` | unchanged (docs). Wording differs but the meaning is the same (D1) |
| R5 | `cwd`: every supplied path **MUST** be absolute (`:84`) | MUST | `tool-calls.mdx:536-537`; schema `TerminalUpdate.cwd` -> `AbsolutePath` | ACP-PATCH-206 | unchanged (docs) |
| R6 | `size`: optional, required `cols`/`rows` (`:85`) | shape | `tool-calls.mdx:538-539` adds "each at least 1"; schema `$defs/TerminalSize` `minimum: 1`, `maximum: 65535` | schema validation (tool-calls report row :539 -> ACP-PROMPT-002) | unchanged (docs). The RFD omits the minimum (D2) |
| R7 | `output.data` is RFC 4648 base64, `contentEncoding: "base64"` (`:86`) | shape | `tool-calls.mdx:542-544`; schema `$defs/TerminalOutput/properties/data` | ACP-PATCH-207 | unchanged (docs) |
| R8 | "Agents should use conventional platform signal names", e.g. `SIGTERM`/`SIGKILL`/`SIGINT` (`:87`) | lowercase should | `tool-calls.mdx:552-554` "Agents **SHOULD** use the conventional platform signal name"; schema `$defs/TerminalExitStatus/properties/signal` description (same SHOULD) | none yet: `impact-v2-tool-calls.md` D3 (L3 ledger or ADVISORY `ACP-PATCH-217`) | docs-governed **SHOULD** (newly keyworded in the docs in this range, base `tool-calls.mdx` had only "Conventional POSIX signal names include ..."). The RFD text did not change. Owned by tool-calls D3 |
| R9 | Top-level `_meta` patches stored metadata by key (`:88`) | declarative | `tool-calls.mdx:555-557` -> `extensibility.mdx#metadata-patches` | meta-patches / extensibility units | unchanged (out of this unit's scope) |
| R10 | `terminal_output_chunk.data` is one *independently* base64-encoded chunk (`:114`) | shape (implied agent obligation) | `tool-calls.mdx:572-573`; schema `$defs/TerminalOutputChunk/properties/data` | ACP-PATCH-207 | unchanged (docs) |
| R11 | `command` permission subject: `command` and `cwd` required, `cwd` **MUST** be absolute (`:137`) | MUST | `tool-calls.mdx:306-307`; schema `$defs/CommandPermissionSubject` (`AbsolutePath`) | ACP-PERM-202 (tool-calls report remaps it `:302-303,357 -> :306-307,362`) | unchanged (docs) |
| R12 | "The terminal's exit status is independent of its tool call's status. Agents should update both when both states change." (`:90`) | lowercase should | Docs keep only the independence: `tool-calls.mdx:554` "Terminal exit and tool call status are independent." The "update both" half is **not in the docs**. The nearest docs text is `tool-calls.mdx:622` "If foreground work is waiting on the process, the Agent reports the tool call's outcome as it would for any other process exit" (cancel context) | none | **RFD-only**, no RFC keyword. Tier cap: a SHOULD would be ADVISORY at most. Recommendation: **nothing** (see below) |

Rules in the RFD that bind no agent, so no row and no ledger entry (`docs/requirements.md` "Agent-side only"):

- Clients **MUST NOT** rely on `terminalId == toolCallId` (`:33`; docs `:503-504`).
- Clients retain state for a first-seen `terminalId` (`:48`; docs `:504-505`).
- Clients **MUST NOT** merge or splice the previous snapshot (`:86`; docs `:546`).
- Clients **MUST NOT** concatenate encoded chunks before decoding, and decoders keep parser state across chunks
  (`:114-116`; docs `:574-577`).
- Generic conversion **MUST NOT** map v1 and v2 terminal content by wire shape alone, and a cross-version adapter must
  reject or emulate (`:164-169`). This binds adapters and bridges, not agents, and the v2 draft docs do not state it.
- "Why is there no capability?" (`:191-193`). Display terminals have no `initialize` marker. The docs agree:
  `initialization.mdx` has no terminal-output capability, only `auth.terminal` (`:172-177`), which is unrelated. So
  ACP-PATCH-206/207/216 correctly use the session baseline gate `capabilities.session`.
- `terminal/cancel` (`:13`, delegated to Background Work). The docs state it at `tool-calls.mdx:589-622` and the
  ACP-TERMCANCEL-2xx rows cover it. It belongs to the background-work and tool-calls units.

### R12 detail and the optional ledger entry

The rule is not observable as pass/fail. Whether the referencing tool call's state "changed" when the process exited
is internal to the agent: a tool call may legitimately stay `in_progress` after its terminal exits, or finish before
it. The docs replaced the sentence with the bare independence statement. The upstream RFC 2119 sweep keyworded the
neighbouring signal-name sentence but left this one out, which reads as a deliberate omission (hypothesis).
Recommended: nothing. If the user wants it ledgered anyway:

```toml
[[not_requirement]]
citation = "docs/rfds/v2/terminal-output.mdx:90 (Preview RFD) @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "Agents should update both a terminal's exit status and its tool call's status when both states change."
reason = "Not decidable: the two states are independent (tool-calls.mdx:554), and whether a referencing tool call's state changed when its terminal exited is internal to the agent. The docs do not state the rule and the RFD gives it no RFC 2119 keyword."
```

## Stage-label refresh

None needed. No row or ledger entry cites `docs/rfds/v2/terminal-output.mdx`, either as `(Draft RFD)` or otherwise.

## Test impact

None from this unit. The covering rows (ACP-PATCH-206, -207, -216, ACP-PERM-202) and the ledger entries
(`v2.toml:741-748`) change only in their doc-line citations, and those remaps are owned by `impact-v2-tool-calls.md`.
No fixture or CLI expectation depends on the RFD.

## Discrepancies

- **D1 (wording only):** for the `command` SHOULD, the RFD says "when the terminal represents a command" (`:83`) and
  the docs say "when applicable" (`tool-calls.mdx:534-535`). The meaning is the same. Follow the docs. The ledger
  `v2.toml:746-748` reason already covers both.
- **D2 (docs stricter):** for `size`, the RFD does not state a minimum (`:85`). The docs (`tool-calls.mdx:539`) and the
  schema (`TerminalSize` `minimum: 1`) require `cols`/`rows` >= 1. There is no conflict. Follow the docs and schema.
- **D3 (keyword strength):** for signal names, the RFD has a lowercase "should" (`:87`), while the docs and schema
  description say **SHOULD**. Follow the docs. The decision sits in tool-calls D3.
- **D4 (dropped sentence):** the RFD's "Agents should update both when both states change" (`:90`) is absent from the
  docs, which say only that the two are independent (`tool-calls.mdx:554`). Follow the docs (see R12).
- The base docs' client SHOULD to ignore invalid base64 (base `tool-calls.mdx:576-578`) was removed in this range.
  The RFD never stated it, and it binds clients. The tool-calls report already notes it was never cited.

## Open questions

None for this unit. The adjacent ownership is: signal-name decision -> tool-calls D3; `terminal/cancel` -> the
background-work and tool-calls units; top-level `_meta` patches -> the meta-patches unit.
