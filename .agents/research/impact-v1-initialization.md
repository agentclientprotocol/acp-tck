# Impact: v1 `docs/protocol/v1/draft/initialization.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** `agent-client-protocol` spec checkout at `6cfd016aa671d049c7ae35a0354f09b68168050c`
(working tree = target, clean; base `3ea94133`), whole doc at target, hunks via `git diff`, plus
`agent-plan.mdx`, `authentication.mdx`, `subagents.mdx`, `prompt-turn.mdx`, `session-config-options.mdx`,
`overview.mdx:8` and `schema/v1/schema.unstable.json` at target. TCK at branch `spec-update-6cfd016`:
`src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, `src/tck/common/plugin.py`. Reference SDKs not
consulted (no requirement here relies on runtime behaviour the spec leaves implicit).
**Confidence:** high. Every row citing the doc was found by grep and re-checked against the target text.
Line remaps were checked line by line. The only judgement calls are listed under "Decisions".

## Answer

Every registry row and ledger entry that cites `initialization.mdx`, plus the rows that the unit notes name
(19 rows from the grep, plus `ACP-CLIENTCAP-006`, which governs the `plan` marker but does not cite this doc):

| Category | Rows / entries |
|---|---|
| unchanged | 6 rows (`ACP-INIT-001/002/003`, `ACP-AUTH-002/006`, `ACP-CLIENTCAP-003`), 1 ledger (`:107`) |
| citation-only change | 14 rows (`ACP-INIT-004`, `ACP-PROMPT-001/002/003`, `ACP-PROMPTCAP-001/002/003`, `ACP-OPTIONS-001`, `ACP-CLIENTCAP-004/005/008/009`, `ACP-SUGGEST-001`, `ACP-AUTH-007`), 1 ledger (`:322 -> :336`) |
| changed text (no tier or gate change) | 4 rows (`ACP-CLIENTCAP-006`, `ACP-CLIENTCAP-007`, `ACP-PLAN-002`, `ACP-CONFIG-003`) |
| removed | none |
| new | 2 candidate rows from the `session.rewind` marker text (the new-surface researcher has the final say) |
| new deliberate non-requirement | none |

No tier or gate changes. The upstream keyword sweep moved this doc's capability rules from lowercase "must not" to
**MUST NOT**. The affected rows (`ACP-CLIENTCAP-004/005/007/008/009`) were already `MANDATORY`, so the sweep only
strengthens their sources. Under the new RFC 8174 paragraph (`overview.mdx:8`), only all-caps words are
normative.

**Decisions for the user:**

1. **Rewind marker rows** (new-surface researcher's unit; listed here as input): add `MANDATORY` rows for
   (a) no `session_rewound` without `clientCapabilities.session.rewind` and (b) no `capabilities.rewind` on a
   cursor without it? The docs themselves state both as **MUST NOT**, so the RFD tier cap does not apply.
2. **`ACP-CLIENTCAP-007`'s `session`-content clause** stays `MANDATORY` while its docs sentence still has no RFC
   keyword (`subagents.mdx:59`, `tool-calls.mdx:357`). The new `overview.mdx:8` paragraph makes it explicit that
   lowercase or declarative text is not a keyword. The RFD that stated it is now Completed. Recommendation: keep it
   as is (it is part of the capability's definition) and drop the "Preview RFD" wording. Flagged because it is
   now harder to defend.
3. **`providers` / `mcpCapabilities.acp` / `quota` markers** are newly documented here. The doc text is
   declarative only, and their behaviour lives in Draft RFDs. Recommendation: no row and no ledger entry from this
   doc. `quota` belongs to the new-surface researcher.

## Unchanged

| Id / entry | Citation (target, same lines) | Note |
|---|---|---|
| `ACP-INIT-001` | `initialization.mdx:57` | `InitializeResponse` gains the optional `quota` through `AgentCapabilities`. The re-vendor picks that up, and the row needs no change. |
| `ACP-INIT-002` | `initialization.mdx:99` `#version-negotiation` | |
| `ACP-INIT-003` | `initialization.mdx:97-101` | |
| `ACP-AUTH-002` | `initialization.mdx:123-127` `#terminal-authentication` | Line 125 is now "the Agent **MAY** advertise `type: \"terminal\"`" (a MAY for the `true` case). The MUST still comes from `schema/v1/schema.unstable.json#/$defs/AuthMethodTerminal` ("Agents MUST advertise this method only when the client enabled its terminal authentication capability"), so `MANDATORY` stands. The `authentication.mdx:126-128` cite moves to `:127-129` (authentication unit's remap). That text is still lowercase "may advertise ... only when". |
| `ACP-AUTH-006` | `initialization.mdx:123-127` | Same MAY capitalization. No effect. |
| `ACP-CLIENTCAP-003` | `initialization.mdx:160-166` `#elicitation` | |
| ledger `initialization.mdx:107` | `:107` | "Agents SHOULD support all possible combinations". The reason ("combinatorial") does not rest on a TCK choice. |

The doc's core rules are unchanged at the same lines: the client MUST send its latest version (97), the agent
answers with the same version or its latest (99), and omitted capabilities are UNSUPPORTED (109). Every
capability-gated row depends on line 109. The plugin's object-marker semantics (present and not
`null`/`false` = advertised, `src/tck/common/plugin.py:501-508`) still match every marker the doc defines.

## Citation-only changes

All in `docs/protocol/v1/draft/initialization.mdx` at `6cfd016a` unless noted.

| Id / entry | Old | New | Anchor |
|---|---|---|---|
| `ACP-INIT-004` | `:57,452` | `:57,519` | `#implementation-information` |
| `ACP-PROMPT-001` | `:340` | `:378` | `#prompt-capabilities` (baseline `text`/`resource_link`) |
| `ACP-PROMPT-002` | `:389` | `:431` | `#session-capabilities` (baseline methods) |
| `ACP-PROMPT-003` | `:340` | `:378` | `#prompt-capabilities` |
| `ACP-PROMPTCAP-001` | `:342-346` | `:380-384` | `#prompt-capabilities` (`image`) |
| `ACP-PROMPTCAP-002` | `:348-350` | `:386-388` | (`audio`) |
| `ACP-PROMPTCAP-003` | `:352-354` | `:390-392` | (`embeddedContext`) |
| `ACP-OPTIONS-001` | `:424-429` | `:480-485` | `#session-capabilities` (`options`, still **Unstable.**; the "Unstable feature" text stays) |
| `ACP-CLIENTCAP-004` | `:228-234` | `:227-233` | `#session-notices`. Now "Agents **MUST NOT** send notices without this capability" (231) |
| `ACP-CLIENTCAP-005` | `:210-216` | `:209-215` | `#session-compaction`. Now "Agents **MUST NOT** send these updates to a Client that does not advertise it" (213-214; "v1" dropped) |
| `ACP-CLIENTCAP-008` | `:244-256` | `:257-269` | `#prompt-suggestions-unstable`. Now **MUST NOT** (267). Still unstable, so "Unstable feature" stays |
| `ACP-CLIENTCAP-009` | `:289-297` | `:302-310` | `#session-cursors-unstable`. Now **MUST NOT** (307). Still unstable |
| `ACP-SUGGEST-001` | `:250-255,258-279` | `:263-268,271-292` | `#prompt-suggestions-unstable` |
| `ACP-AUTH-007` | `:376-380` | `:420-423` | `#authentication-capabilities`; see below |
| ledger `initialization.mdx:322` | `:322` | `:336` | `#agent-capabilities`. The reason cites "line 109", which is still 109 |

**`ACP-AUTH-007` (primary source moves from the RFD to the docs; tier and gate unchanged).** The doc drops
"**Unstable.**", links `auth/status` to the new docs section instead of the RFD (`:420-423`), and removes the
"Omitted or `null` ... empty object" sentence. Those semantics now live in `authentication.mdx:286` ("If
`agentCapabilities.auth.status` is omitted or `null`, the Agent does not support `auth/status` and Clients
**MUST NOT** call it. Supplying `{}` means...") and in the schema description of
`AgentAuthCapabilities/properties/status`. The row's rules are now in the docs:

- `authentication.mdx:331`: "Agents that advertise `agentCapabilities.auth.status` **MUST** accept `auth/status` at any time after `initialize`."
- `authentication.mdx:333`: "The Agent **MUST NOT** reject the request with `-32000` (Authentication required)".

Proposed citation: `authentication.mdx:286,331,333; initialization.mdx:420-423;` the three existing schema pointers;
`docs/rfds/get-auth-state.mdx:<remapped> (Completed RFD)` as secondary context, or drop it. The tier stays
`CAPABILITY` behind the real gate `agentCapabilities.auth.status`. The authentication-unit researcher owns the
exact `authentication.mdx` lines and `ACP-AUTH-008`.

## Changed text (no tier or gate change)

**`ACP-CLIENTCAP-007`** (`MANDATORY`, no gate)
- Citation `initialization.mdx:308-314` becomes `:245-251` (`#subagents`). The section moved up and lost
  "(unstable)" (`:243`). The rule now reads "Agents **MUST NOT** send these updates without this capability"
  (`:249-250`).
- Text: drop "Unstable feature: an agent that does not expose subagents never sends these and passes vacuously".
  Keep the vacuous-pass note without "Unstable". Replace "(the Preview RFD states it too)" with "(the Completed
  RFD states it too)", or drop it.
- RFD citation `docs/rfds/subagents.mdx:76-78,663-664 (Preview RFD)` becomes `(Completed RFD)`; the subagents
  unit remaps the lines.
- `session` content clause: the docs still state it without a keyword. `subagents.mdx:59`: "It sends
  [`session` tool call content] only to a Client that advertised it". `tool-calls.mdx:357`: "Agents send it only
  when the Client advertises the `subagents` capability". See Decision 2. The row's own explanation ("carries no
  RFC keyword there, but the capability is defined as what the client handles") is still accurate.

**`ACP-CLIENTCAP-006`** (`MANDATORY`; does not cite this doc)
- Drop "Unstable feature:" from the text: plan operations are stable (the doc's `#plan-operations` no longer says
  unstable, and `agent-plan.mdx` dropped "(unstable)").
- Optionally add `initialization.mdx:172-178` to the citation. The rule itself is `agent-plan.mdx:53`: "Agents
  **MUST NOT** send `plan_update` or `plan_removed` unless the Client advertised `plan`. If the Client omits `plan`
  or sends `null`, ...". That line was 53 at the base too; the agent-plan unit confirms it.

**`ACP-PLAN-002`** (`ADVISORY`)
- Drop "Unstable feature:"; keep "an agent that sends no plan passes vacuously". Also drop or reword "an agent
  that does not implement plan operations may keep sending `plan`": that is still what the SHOULD allows, but the
  "unstable" framing is gone.
- Citation `initialization.mdx:172-179` becomes `:172-178` (`#plan-operations`). `agent-plan.mdx:57` becomes
  `:55`: "When the Client advertises `plan`, the Agent **SHOULD** send its plans with `plan_update` instead of
  `plan`." The tier stays `ADVISORY`.
- Doc wording change, for the record: the old text "the Agent sends plans with the `plan` update instead" is now
  "Omitted or `null` means the Client does not advertise support. The Agent then sends structured checklists with
  the `plan` update" (`:176-177`). It now limits the fallback to checklists, in line with `agent-plan.mdx:53`.

**`ACP-CONFIG-003`** (`MANDATORY`)
- Citation `initialization.mdx:189-198` becomes `:188-197` (`#boolean-config-options`). Line 196 is now
  "Agents **MAY** include `type: \"boolean\"` options in `configOptions` payloads" (the MAY applies once the
  client advertised; "v1" dropped). The `MUST NOT` the row relies on is in `session-config-options.mdx` (unit
  owner remaps it, now `:536`).
- Text: the row's closing "Upstream discrepancy: the `session/options` docs and schema descriptions name the gate
  `sessionCapabilities.configOptions.boolean`, which does not exist" is **stale**. At the target,
  `session-config-options.mdx:536` reads "Agents **MUST NOT** return `type: \"boolean\"` options unless the Client
  advertised [`clientCapabilities.session.configOptions.boolean`]". The `SessionOptionsResponse` schema
  description says the same. A grep for `sessionCapabilities.configOptions` in v1 docs and schema returns
  nothing. This is changelog 1.37.0, "fix session options capability path" (#3085). Remove the sentence; the
  session-config-options unit should confirm.

## New (what this doc states about the new capability markers)

The unit notes give the new-surface researcher (rewind/quota) the final say on rows. The candidates below are the
input from this doc.

**N1 (proposed `ACP-CLIENTCAP-010`), `MANDATORY`, no gate.** "The agent MUST NOT send a `session_rewound`
session update unless the client advertised `clientCapabilities.session.rewind` (omitting `session` or `rewind`,
or setting either to `null`, is not advertising), live or during `session/load` replay."
- Citation: `initialization.mdx:321-328` `#session-rewind-unstable`: "Agents **MUST NOT** send `session_rewound`
  without this capability". Also `schema/v1/schema.unstable.json#/$defs/SessionRewindCapabilities` ("Agents MUST
  only send that update to a Client that advertised this capability") and `#/$defs/SessionRewound`.
- Tier: the docs state it, so the RFD cap does not apply. That matches `ACP-CLIENTCAP-008/009` (unstable,
  `MANDATORY`, vacuous pass).
- Observation: the same whole-connection scan as `ACP-CLIENTCAP-004` (`clientCapabilities: {}`). The
  `ACP-CURSOR-001` connection (`session.cursors: {}`, no `rewind`) can be judged too. The TCK never sends
  `session/rewind`, so a conforming agent passes vacuously. A non-conforming fixture would emit `session_rewound`
  on a prompt turn.

**N2 (proposed `ACP-CURSOR-00x` or `ACP-CLIENTCAP-011`), `MANDATORY`, no gate.** "No `cursor_update` carries a
non-null `capabilities.rewind` unless the client advertised `clientCapabilities.session.rewind`."
- Citation: `initialization.mdx:325-326`: "and **MUST NOT** advertise `capabilities.rewind` on a cursor without
  it". Also `schema/v1/schema.unstable.json#/$defs/CursorRewindCapabilities` ("Agents MUST only advertise it to a
  Client that advertised the `session.rewind` Client capability") and `prompt-turn.mdx:634`.
- Observation: over the existing `ACP-CURSOR-001` connection, which advertises `session.cursors: {}` and not
  `session.rewind`. Live and replayed `cursor_update`s are scanned for a present, non-null `capabilities.rewind`.
  The rule is observable as the TCK stands. A vacuous pass when no cursor is announced.

**Not rows from this doc:**
- `#session-rewind-unstable` "A Client that advertises it also advertises `session.cursors`" (`:326-327`): binds
  clients only.
- `quota` (`:369-374`, **Unstable.**): marker semantics only, no RFC keyword. The methods are defined only by the
  Draft RFD `quotas-and-limits` (untracked). Left to the new-surface researcher.
- `providers` (`:362-367`) and `mcpCapabilities.acp` (`:407-411`), both **Unstable.**: both were already in the
  base schema; this doc now describes them. The text is declarative, and their behaviour is only in Draft RFDs
  (`custom-llm-endpoint`, `mcp-over-acp`). See Decision 3.
- `mcpCapabilities` / `sessionCapabilities` entries (`:348-356`): descriptive only.
- `sessionCapabilities.list` / `resume` / `close` (stable) and `fork` (unstable), listed at `:435-439`, `:499-503`,
  `:505-510` and `:493-497`: the markers already gate `ACP-LIST-001/002/004`, `ACP-RESUME-001/002`,
  `ACP-CLOSE-001/002`, `ACP-SUBAGENT-019` and `ACP-CURSOR-003`. The gate paths and semantics ("Omitted or `null`
  ... empty object") match the plugin. Optionally add these lines as a secondary citation. Nothing is required.
- `sessionCapabilities.title` (`:447-453`, now stable and linking to `session-titles.mdx`): no row is gated on it.
  "Agents report titles ... whether or not they advertise this capability" is descriptive. The `session/set_title`
  ledger entry (`v1.toml:605`, `(Draft RFD)`) belongs to the session-titles unit.
- MAYs (`:125` terminal auth methods, `:196` boolean options, `:231` "may instead use an agent message",
  lowercase): pure MAY or non-normative. No ledger entry.
- `:513` `load_session` -> `loadSession`: editorial.

## New deliberate non-requirements

None. Both existing ledger entries for this doc still hold, and neither reason rests on a TCK choice.

## Test impact

- **Registry:** `src/tck/v1/requirements.py`. Citation remaps (mostly done by `spec-impact --fix` at re-vendor;
  the `:308-314 -> :245-251` subagents block moved, so check it by hand). Text edits on `ACP-CLIENTCAP-006/007`,
  `ACP-PLAN-002` and `ACP-CONFIG-003`. RFD labels on `ACP-AUTH-007` and `ACP-CLIENTCAP-007`.
- **Ledger:** `spec-tracker/maps/v1.toml:269`, `:322` becomes `:336`.
- **"Unstable" wording in code and fixtures** (the features are now stable):
  - `src/tck/v1/conformance/test_plan.py:6,66,71` ("unstable plan operations").
  - `src/tck/v1/conformance/test_authentication.py:2` ("the unstable `auth/status` query").
  - `src/tck/v1/conformance/_helpers.py:698` (subagents "unstable"), `:875` ("Sessions (unstable)" heading,
    now `tool-calls.mdx` "Sessions"), and `:881/1093/1190/1270` ("Preview Subagents RFD", "Session-directed
    messages (unstable)"; the heading lost "(unstable)"). These are the subagents unit's lines and are listed
    here only because they are the same sweep.
  - Fixture docstrings: `tests/fixtures/agents/v1/emits_plan_update_unadvertised.py:2` and
    `emits_subagent_update_unadvertised.py:2` ("(unstable)").
  - `README.md:298`: "Subagents (unstable)".
- **If N1/N2 are adopted:** a new test in `test_client_capabilities.py` (N1) or `test_cursors.py` (N2), plus a
  non-conforming fixture each, the CLI test id sets under `tests/v1/cli/client_capabilities/` (and the cursors
  one), and the README "What is covered" line `ACP-CLIENTCAP-001..009`. The mock client already advertises `{}`
  and the cursors connection already exists, so no new connection is needed.
- **No change:** `test_initialize.py`, `test_prompt_capabilities.py`, `plugin.py` (gate semantics unchanged).

## Discrepancies

- `prompt-turn.mdx:14-38` presents its `sessionUpdate` table as "the complete set of variants defined in the
  current draft `SessionUpdate` schema", but it has no `session_rewound` row. The schema has it
  (`SessionUpdate`, `"const": "session_rewound"`), and `initialization.mdx:322-325` names it. Only
  `initialization.mdx` mentions `session_rewound` among the v1 docs. Upstream doc gap; the prompt-turn unit or
  the new-surface unit should record it.
- `initialization.mdx:125` / `authentication.mdx:128-129` (lowercase "may advertise ... only when") vs. the
  schema `AuthMethodTerminal` ("MUST advertise this method only when"): only the schema states the MUST.
  Unchanged from the base, and `ACP-AUTH-002` already cites the schema first. Recorded for completeness.
- The schema adds a rule the doc does not have: `SessionRewindCapabilities`, "An Agent SHOULD NOT rewind a
  session on its own when the Client did not advertise it". Left to the new-surface unit.

## Open questions

- `ACP-AUTH-008`: its `AuthState` rule cites only the Draft RFD, which is now Completed and absorbed into
  `authentication.mdx#authentication-status`. That is the authentication unit's call (retier check: the rule is
  no longer RFD-only).
- The `get-auth-state` ledger entries (`v1.toml:175-205`) and the `session-set-title` entry (`v1.toml:605`) need
  their primary citations moved to the docs (authentication and session-titles units).
- The `ACP-CONFIG-003` stale-discrepancy removal needs the session-config-options unit to confirm.
