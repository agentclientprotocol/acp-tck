# Impact: v2 `docs/protocol/v2/draft/slash-commands.mdx` (3ea94133 -> 6cfd016a, full audit)

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`
base `3ea94133`, target `6cfd016a` (not pulled). Schema `$defs` compared directly: `AvailableCommand`, `Command`,
`Skill`, `AvailableCommandsUpdate`, `AvailableCommandInput`, `NewSessionResponse` (+ the `availableCommands` property
on `Resume`/`Fork`/`SessionOptions` responses). `docs/docs.json` for the agent-skills RFD stage. TCK at `c9bf32a`.
**Confidence:** high. Every hunk is wording, an RFC-keyword sweep on client-side rules, or a removed client/serialization
note. No agent-side rule changed tier or gate. The schema changes are description text only.

## Answer

The whole doc (261 lines) was audited, plus 7 registry rows and 7 ledger entries that cite it.

- **unchanged:** 2 rows (ACP-RESUME-210's slash-commands part, ACP-ENUM-201) and 1 ledger entry citation (`:12`).
- **citation-only change:** 5 rows (ACP-PROMPTCAP-201, ACP-PROMPTCAP-202, ACP-CLIENTCAP-203, ACP-COMMANDS-201,
  ACP-COMMANDS-202) and 5 ledger entries. 3 ledger `reason` strings also need their slash-commands line refs updated.
- **changed text, tier or gate:** 0 for agent rules that rows or the ledger hold. The text did change in these places,
  with no tier impact: `null` went from passive voice to an explicit **MUST NOT** (L42); client "should" became
  **SHOULD** (L113, L124); `name`/`hint` are now "plain-text"; `description` "may contain Markdown".
- **removed:** 3 sentences, none of which any row or ledger entry relied on: "Empty lists are omitted when serializing
  setup responses"; "...and are skipped like any other invalid command item"; "A Client treats an invalid value in one
  of these fields as absent and keeps the entry".
- **new:** 0 from the diff.
- **new deliberate non-requirement:** 0.

The full audit found two **pre-existing gaps** that the diff did not cause. Each needs a user decision (see
Discrepancies D1, D2):

1. The rule "Custom input types **MUST** begin with `_`" (L124) is neither judged nor in the ledger.
2. ACP-COMMANDS-201's text says each command type is `command`, `skill` or "a `_`-prefixed custom type", but its test
   only schema-validates the entry. The schema's `other` branch accepts any string. ACP-ENUM-201 catches a
   non-`_` custom type only inside an `available_commands_update` sent during its turn, so for setup responses and
   `session/options` the row claims more than it checks.

## Rule-by-rule audit (target line numbers)

| Target line | Rule | Binds | Tier keyword | TCK coverage | Category |
|---|---|---|---|---|---|
| 6 | intro (sentence "These commands provide quick access…" dropped) | n/a | none | n/a | wording |
| 12 | Agent with commands MUST include them in `availableCommands` in setup responses | Agent | MUST | ACP-RESUME-210 (inferable case), ledger `:12` (as stated) | unchanged |
| 37-40 | `availableCommands` optional; omission or `[]` = none; Clients replace | descriptive / Client | none | ACP-COMMANDS-201 cites | citation-only (37-43 -> 37-42) |
| base 39-40 | "Empty lists are omitted when serializing setup responses" | serialization note | none | none (grep: no row/test relies on it; session-setup report confirms the same drop at session-setup.mdx:138) | **removed** |
| 42 | "Agents **MUST NOT** send `null` for this field" (was "`null` is not a valid outbound value") | Agent | MUST NOT (was passive) | implicitly covered by schema-validating rows (see Details) | changed text, no tier impact |
| 44 | advisory `availableCommands` from `session/options` | descriptive | none | ACP-COMMANDS-201, ACP-CLIENTCAP-203 (via session-config-options.mdx) | unchanged |
| 48 | Agent MAY announce commands via `available_commands_update` | Agent | MAY | none (pure MAY) | unchanged |
| 88, 128 | notification list is a complete replacement; `[]` clears | semantics | none | n/a | unchanged |
| 92-97 | required `type` discriminator | Agent (schema) | required | ACP-COMMANDS-201 (schema) | citation-only |
| 99-103 | `name`: now "plain-text"; MUST NOT contain whitespace, MUST be unique | Agent | MUST | ACP-COMMANDS-201 | citation-only ("plain-text" is a client rendering rule, content.mdx:16) |
| 105-107 | `description`: "It may contain Markdown." | Client rendering | lowercase may (informative) | n/a | wording (content.mdx:18-22 makes rendering a Client SHOULD) |
| 113 | Custom command types MUST begin with `_` | Agent | MUST | ACP-ENUM-201 (updates only); ACP-COMMANDS-201 claims it but does not check it (D2) | unchanged |
| 113 | Clients SHOULD preserve unknown types (was lowercase should); MUST NOT display as slash command | Client | SHOULD / MUST NOT | not agent-side (not ledgered by policy) | changed text (client) |
| 113 | untyped / mis-shaped entries "are invalid" (dropped "and are skipped like any other invalid command item") | Agent (validity) / Client (skip) | none | ACP-COMMANDS-201 (schema) | client half **removed**; agent half unchanged |
| 119-122 | `hint`: now "Plain-text hint…"; Client can display it | Client rendering | none | n/a | wording |
| 124 | Custom input types MUST begin with `_` | Agent | MUST | **none** (D1) | unchanged text, pre-existing gap |
| 124 | Clients SHOULD preserve unrenderable input specs (was should) | Client | SHOULD | not agent-side | changed text (client) |
| 151 | `/name` invocation; Client SHOULD require whitespace or end after the name; "Commands can be accompanied" (was "may") | Agent decides / Client SHOULD | SHOULD (client) | not agent-side | wording |
| 153 | prompt insertion contract applies to commands | Agent | (by reference) | ledger (unsafe) | citation-only (152 -> 153) |
| 155-157 | locally handled command: live-only user message; on replay, same message ID, not executed again | Agent/adapter | none | ledger (unsafe; same blocker) | unchanged (154-156 -> 155-157) |
| 161-164 | from idle MUST report active state then `idle`; SHOULD `stopReason: "end_turn"` | Agent | MUST / SHOULD | ledger (unsafe) | citation-only (160-163 -> 161-164) |
| 172 | Agent MUST NOT send `skill` entries unless Client advertised `session.commands.skill` | Agent | MUST NOT | ACP-CLIENTCAP-203 | citation-only (171 -> 172) |
| 174 | Agent that sends `skill` entries MUST advertise `session.prompt.skill` | Agent | MUST | ACP-COMMANDS-202 | citation-only (173 -> 174) |
| 187-193 | skill `name`: now "plain-text"; no whitespace; unique across commands and skills | Agent | MUST | ACP-COMMANDS-201 | citation-only (186-192 -> 187-193) |
| 195-200 | skill `description`: "It may contain Markdown"; SHOULD send shorter user-facing description | Agent | SHOULD | ledger (not observable) | citation-only (194-197 -> 195-199) |
| 202-208 | `path` optional absolute path | descriptive | none | ACP-COMMANDS-201 (schema `AbsolutePath`) | unchanged |
| 210 | no `input` on skill; `path`/`_meta`: omission == `null` | descriptive | none | n/a | unchanged |
| base 208 | "A Client treats an invalid value in one of these fields as absent and keeps the entry." | Client | none | none | **removed** |
| 212 | Agents SHOULD advertise only skills the user can invoke | Agent | SHOULD | ledger (unsafe) | citation-only (210 -> 212) |
| 214 | Clients treat skill fields as untrusted | Client | none | not agent-side | unchanged |
| 238-241 | `skill: {}` = one block, first; `skill: {inline: {}}` = any number, any position | Agent | (via 257) | ledger (unsafe), ACP-PROMPTCAP-202 (first position) | citation-only (238-239 -> 240-241) |
| 255 | block `name` is a skill entry name; no input | Client | none | ACP-PROMPTCAP-202 cites | citation-only (253 -> 255) |
| 256 | Agent MUST treat each block as an explicit invocation ("for the turn" -> "for that prompt") | Agent | MUST | ledger (unsafe) | citation-only (254 -> 256); wording only |
| 257 | Clients MUST NOT send a disallowed `skill` block; Agent MUST reject it, or an unresolvable name, with `-32602`, without inserting | Agent | MUST | ACP-PROMPTCAP-201, ACP-PROMPTCAP-202, ledger (position) | citation-only (255 -> 257) |
| 258 | block is part of the inserted user message, reported in `user_message` and replayed; MAY replace with text for non-skill Clients | Agent | (descriptive) / MAY | ledger (unsafe) | citation-only (256 -> 258) |
| 259, 261 | resource link to a skill file does not invoke it; picker UI is the Client's | Client | none | n/a | unchanged |

RFD: `/rfds/agent-skills` (linked at L170) is **Draft** at both base and target (`docs/docs.json` group
`RFDs > Draft`), so it is untracked. No row cites it.

## Registry rows

| Id | Old slash-commands citation | New citation (target) | Category | Notes |
|---|---|---|---|---|
| ACP-PROMPTCAP-201 | `slash-commands.mdx:255` | `slash-commands.mdx:257` | citation-only | Other citations in the row belong to other units |
| ACP-PROMPTCAP-202 | `slash-commands.mdx:253,255` | `slash-commands.mdx:255,257` | citation-only | `content.mdx:244-250` -> `262-268` per my reading (content.mdx unit owns it) |
| ACP-CLIENTCAP-203 | `slash-commands.mdx:171` | `slash-commands.mdx:172` | citation-only | |
| ACP-RESUME-210 | `slash-commands.mdx:12` | `slash-commands.mdx:12` | unchanged | session-setup part handled by the session-setup report (`110,138,355-357`) |
| ACP-COMMANDS-201 | `slash-commands.mdx:12,37-43,91-113,186-192` | `slash-commands.mdx:12,37-42,90-113,187-193` | citation-only | The row **text** also says "`slash-commands.mdx:101`" for the "without the leading `/`" clause, which is now **line 100**. The upstream discrepancy it cites still holds at target: `AvailableCommand`'s `other` branch `name` is "Plain-text command name. MUST NOT contain whitespace…" without the clause, while `Command.name` keeps "without the leading `/`". See also D2 |
| ACP-COMMANDS-202 | `slash-commands.mdx:173` | `slash-commands.mdx:174` | citation-only | |
| ACP-ENUM-201 | `slash-commands.mdx:113` | `slash-commands.mdx:113` | unchanged | |

Schema pointers (`#/$defs/AvailableCommand`, `Command`, `Skill`, `AvailableCommandsUpdate`) still resolve. The only
changes are description text: "Plain-text", "May contain Markdown", `should` -> `SHOULD` on the client preserve rule,
and agent/client capitalisation. `type`, `required`, `anyOf` and the `x-deserialize-*` hints are identical at base and
target. No row needs text changes beyond the `:101` -> `:100` reference.

## Ledger (`spec-tracker/maps/v2.toml`)

| Line | Statement (short) | Old citation | New citation | Category |
|---|---|---|---|---|
| 587-589 | Agent with commands MUST include them in setup responses | `slash-commands.mdx:12; session-setup.mdx:110` | unchanged | unchanged. The **reason** text "(slash-commands.mdx:49)" should become **`:48`** (the MAY-announce sentence moved) |
| 592-594 | Command invocation follows insertion contract; local command reports active then `idle` | `slash-commands.mdx:152,160-163` | `slash-commands.mdx:153,161-164` | citation-only |
| 597-599 | SHOULD send shorter user-facing skill description | `slash-commands.mdx:194-197` | `slash-commands.mdx:195-199` | citation-only. "It may contain Markdown" was added inside the field; the SHOULD sentence is unchanged (198-199) |
| 602-604 | SHOULD advertise only invocable skills | `slash-commands.mdx:210` | `slash-commands.mdx:212` | citation-only |
| 607-609 | `skill: {}` position rule -> `-32602` | `slash-commands.mdx:238-239,255` | `slash-commands.mdx:240-241,257` | citation-only |
| 612-614 | `skill` block = explicit invocation; reported in `user_message`/replay | `content.mdx:252; slash-commands.mdx:254,256` | `content.mdx:270; slash-commands.mdx:256,258` | citation-only. The content.mdx mapping is my reading (content unit owns it). The statement's "for the prompt" already matches the new "for that prompt". The **reason** text "slash-commands.mdx:152,160-163" -> **`153,161-164`** |
| 222-224 | (prompt-lifecycle.mdx:466 entry) | n/a | n/a | not my citation, but its **reason** text "slash-commands.mdx:152,160-163" -> **`153,161-164`** |

The reasons are still valid at target. The unsafe ones still rest on invoking an arbitrary advertised command or skill,
and the not-observable one on the client being unable to see the skill's frontmatter. None rests on a TCK choice.

## Details

### L42 `null` (changed text, already covered)

- Base L43: "`null` is not a valid outbound value for this field." Target L42: "Agents **MUST NOT** send `null` for
  this field."
- This adds no new obligation. At base, `session-setup.mdx:138` already said "Agents **MUST NOT** send `null` for
  these fields", and the schema already said "Senders MUST use an array, not `null`"
  (`#/$defs/NewSessionResponse/properties/availableCommands`, unchanged except that base's "Receivers treat `null`
  like omission." was dropped).
- `availableCommands` is `type: "array"` with no `x-deserialize-default-on-null` hint on `New`/`Resume`/`Fork`/
  `SessionOptions` responses or on `AvailableCommandsUpdate`, at both revisions. `tck.v2.validation` honors only
  `default-on-null`, so a `null` fails whole-result validation. That validation runs in ACP-SESSION-001 (`session/new`),
  ACP-RESUME-001, ACP-FORK-201 and ACP-OPTIONS-001; update messages get the general update validation.
- ACP-COMMANDS-201 deliberately validates only items, so it does not see this.
- Recommendation: no new row. Optionally add `slash-commands.mdx:42` to ACP-SESSION-001's citation. Not required.

### Removed sentences

- "Empty lists are omitted when serializing setup responses" (base L39-40). No row, test or fixture relies on it
  (grep for "omitted when serializ" / "empty lists" in `src/tck/v2`, `tests/v2` and the ledger: none). The
  session-setup report records the matching drop at `session-setup.mdx:138`.
- "…and are skipped like any other invalid command item" (base L113) and "A Client treats an invalid value in one of
  these fields as absent and keeps the entry" (base L208). Both are receiver behaviour. The TCK already does not honor
  `x-deserialize-skip-invalid-items` / `default-on-error`, because the agent authored the value (validation.py module
  docstring, item 5). Nothing changes.

## Test impact

No test logic changes are required by the diff. Line references in comments and docstrings go stale and should be
refreshed with the citations:

- `src/tck/v2/conformance/test_prompt_capabilities.py:15` `:255` -> `:257`; `:203` `:253,255` -> `:255,257`
- `src/tck/v2/conformance/test_slash_commands.py:106` `:173` -> `:174`
- `tests/fixtures/agents/v2/_base.py:114` `:171` -> `:172`; `:116` `:255` -> `:257`; `:666` `:171` -> `:172`;
  `:1463` `:255` -> `:257`
- `tests/fixtures/agents/v2/skills_unadvertised.py:4` `:171` -> `:172`
- `tests/fixtures/agents/v2/skills_without_prompt_skill.py:4` `:173` -> `:174`
- `tests/fixtures/agents/v2/accepts_unknown_skill.py:4` `:255` -> `:257`
- `tests/fixtures/agents/v2/skill_duplicates_command_name.py:4` `:186-188` -> `:187-190`
- `tests/fixtures/agents/v2/commands_duplicate_names.py:3` and `commands_name_with_whitespace.py:3` `:101-103`: still
  covers the MUST (now `101-102`); optional tidy to `:100-102`.
- `tests/fixtures/agents/v2/commands_untyped_in_update.py:4` `:113`: unchanged.

CLI expectations (`tests/v2/cli/_expectations.py`) are unaffected. If D1/D2 are taken up, they need new fixtures: a
command with `input.type: "rich"` and a command with `type: "macro"` in `session/new`, each failing ACP-COMMANDS-201
only.

## Discrepancies

- **D1 (pre-existing TCK gap, unchanged spec text).** `slash-commands.mdx:124`: "Custom input types **MUST** begin
  with `_`." This is an agent rule.
  - Schema `#/$defs/AvailableCommandInput` has an `other` branch accepting any `type` string except `"text"`, so schema
    validation cannot catch `input.type: "rich"`.
  - ACP-ENUM-201's site list does not include it (`src/tck/v2/open_enums.py` has no input-type check, and
    `tck.v2.protocol` has no input-type set). It is not in the ledger either.
  - Proposal (decision): extend ACP-COMMANDS-201 to also require each `command` entry's `input.type`, when `input` is
    a non-null object, to be `"text"` or `_`-prefixed (cite `slash-commands.mdx:115-124`;
    `schema/v2/schema.unstable.json#/$defs/AvailableCommandInput`). Same tier and gate: CAPABILITY,
    `inferred:availableCommands`.
  - Alternative: a separate row `ACP-COMMANDS-203` with the same gate. Either is observable on the lists
    ACP-COMMANDS-201 already collects.
- **D2 (pre-existing row/test mismatch).** ACP-COMMANDS-201's text says the `type` discriminator is "`command`,
  `skill` (unstable) or a `_`-prefixed custom type". Its test
  (`src/tck/v2/conformance/test_slash_commands.py:73-99`) only runs `validate_def_value("AvailableCommand", …)`, and
  the `other` branch accepts `type: "macro"`.
  - ACP-ENUM-201 checks the command type only inside `available_commands_update` updates seen during its turn
    (`src/tck/v2/open_enums.py:77-81`). It does not check setup-response or `session/options` lists.
  - Proposal: add `is_valid_open_enum_value(command["type"], AVAILABLE_COMMAND_TYPE)` to the ACP-COMMANDS-201 test
    (no registry text change), or reword the row.
  - This is not caused by the spec update. Route it as a fix in this update or as a follow-up.
- **Upstream (still present at target).** `AvailableCommand`'s `other` branch `name` description omits "without the
  leading `/`", while `Command.name` and doc L100 keep it. ACP-COMMANDS-201 already records this; update its line
  reference to `:100`.

## Open questions

- D1 and D2 need a user or orchestrator decision: fix them in this update, or log them as follow-ups.
- The `content.mdx` mappings given above (ledger `content.mdx:252` -> `270`; ACP-PROMPTCAP-202 `content.mdx:244-250`
  -> `262-268`) should be confirmed against the content.mdx impact report, which owns them.
