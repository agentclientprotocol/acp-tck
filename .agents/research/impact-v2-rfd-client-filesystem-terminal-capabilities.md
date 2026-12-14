# Impact: tracked RFD `rfds/v2/client-filesystem-terminal-capabilities` (v2), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; diff base
`3ea94133`); acp-tck working tree on `spec-update-6cfd016` (`src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`). Reference SDKs not consulted (no rule here relies on runtime behaviour the spec leaves
implicit).
**Confidence:** high. The RFD is a removal RFD, the v2 docs and schema already implement the removal, and no
registry row or ledger entry cites the RFD.

## Answer

The RFD is read in full (100 lines). The only change in range is a revision-history line,
`docs/rfds/v2/client-filesystem-terminal-capabilities.mdx:98`: "2026-11-20: Moved to Preview with the other v2
RFDs." Its stage at the target is **Preview**, from `docs/docs.json` group `RFDs > Preview > v2`.

Counts:

| Category | Count | Items |
|---|---|---|
| unchanged | 1 | The removal's observable agent effect is already judged by `ACP-CLIENTCAP-202`, which rests on the docs and schema and not on this RFD (see below). |
| citation-only change | 0 | None from this unit. `ACP-CLIENTCAP-202`'s `meta.unstable.json:29-39` -> `:31-39` fix is owned by `impact-v2-extensibility.md`. |
| changed text/tier/gate | 0 | |
| removed | 0 | |
| new row | 0 | |
| new deliberate non-requirement | 0 | |
| stage-label refresh | 0 | No v2 row or ledger entry cites this RFD (`grep -rn "client-filesystem" src spec-tracker docs tests README.md` finds no hits). |

**No decisions for the user.**

## Rule-by-rule audit

The RFD has no RFC 2119 keyword aimed at agents. Its only "must" (line 79) binds cross-version adapters. Each
statement that touches agent behaviour:

| # | RFD statement (target line) | Binds | Stated in v2 docs/schema? | Classification |
|---|---|---|---|---|
| R1 | v2 removes `clientCapabilities.fs` and top-level `clientCapabilities.terminal` (:11, :41-44, :74) | schema | Yes. `schema/v2/schema.unstable.json#/$defs/ClientCapabilities` has only `auth`, `elicitation`, `session`, `_meta`. `FileSystemCapabilities` is gone (:75). `docs/protocol/v2/draft/initialization.mdx:166-200` (`#client-capabilities`) lists only `auth.terminal`, `elicitation` and `session`. The docs govern. | No agent rule. On the agent side, a client that still sends `fs`/`terminal` sends unknown fields, which the agent must ignore (`extensibility.mdx:160`). That is already judged by **ACP-EXT-204** (MANDATORY; `initialization.mdx:156`, `extensibility.mdx:54-55,160`). Unchanged. |
| R2 | v2 removes the Client methods `fs/read_text_file`, `fs/write_text_file`, `terminal/create|output|release|wait_for_exit|kill` (:46-54, :76) | schema | Yes. `schema/v2/meta.unstable.json:31-39` (`clientMethods`) has none of them. `docs/protocol/v2/draft/overview.mdx` `## Client` (baseline, optional and notification lists, around :197-260) has none either. | The observable agent effect is an agent calling one of them on a v2 connection, which is an undefined method. **ACP-CLIENTCAP-202** (CAPABILITY `capabilities.session`) already covers it, and its text names the case: "`fs/*`/`terminal/*` do not exist as v2 methods at all, so calling either FAILs here as an undefined method". Its primary cites are the schema inventory and `extensibility.mdx:168,177`, not this RFD, so the docs-precedence rule is already satisfied. Unchanged by this unit. |
| R3 | Remove v1 Client-owned terminal tool-call content. The Terminal Output RFD replaces it with an Agent-owned display reference (:56, :77) | schema/docs | Yes. `docs/protocol/v2/draft/tool-calls.mdx:488-505` (`#display-only-terminals`): "A terminal content item references an Agent-owned terminal by ID ... The item is only a display anchor." | No rule from this RFD. Terminal content rules belong to the `rfds/v2/terminal-output` and `tool-calls` units. |
| R4 | "it should require minimal changes on the agent side, as they just no longer have to check these capabilities" (:58) | descriptive | n/a | No rule. Nothing to do. |
| R5 | `capabilities.auth.terminal` is not removed (:60, :88-90) | scope note | Yes. `initialization.mdx:172-178` (`#terminal-authentication`) and `#/$defs/ClientAuthCapabilities/properties/terminal`. | No rule here. Auth-terminal gating belongs to the authentication/initialization units. Unchanged. |
| R6 | "Keep v1 unchanged." (:78) | v1 | n/a | No v2 impact. The v1 `fs`/`terminal` rows are out of this unit's scope. |
| R7 | An adapter normalizing v1 `initialize` to v2 must reject advertised `fs`/`terminal: true` instead of silently dropping them (:79). v2->v1 maps them to unsupported (:80). Adapters must reject removed method variants and terminal content unless they implement them (:81). | cross-version adapters (intermediaries) | No. Only the RFD states these. | Not an agent rule. Ledger scope is agent-side only (`docs/requirements.md` "The ledger of deliberate non-requirements": "Leave out rules that bind clients, intermediaries or UIs"). **Nothing** to add. |
| R8 | Update v2 initialization, overview, tool-call and schema docs "so Agents do not check these v1 capability fields or call these v1 methods for v2 connections" (:82) | doc-editing instruction (implied agent behaviour) | Done by omission. None of the four docs mentions the removed fields or methods (`grep -rn "fs/\|read_text_file\|terminal/create\|clientCapabilities" docs/protocol/v2/draft/` finds no hits). | The implied "agent does not call them" is R2, covered by ACP-CLIENTCAP-202. "Does not check the fields" is unobservable and has no normative keyword, so it gets no ledger entry. Nothing to add. |

Tier cap: the RFD states no agent rule alone. R7 is RFD-only but binds adapters, so the cap never applies.

## Stage-label refresh

None needed for this unit. No `src/tck/v2/requirements.py` row and no `spec-tracker/maps/v2.toml` entry cites
`docs/rfds/v2/client-filesystem-terminal-capabilities.mdx`. The only other in-spec reference is the v2 overview
RFD's index link (`docs/rfds/v2/overview.mdx:33`), which belongs to that unit.

## Test impact

None. No test, fixture, CLI expectation or doc changes because of this unit. `ACP-CLIENTCAP-202`'s
`CLIENT_METHODS` is derived from the re-vendored `meta.unstable.json`, which still has no `fs/*` or execution
`terminal/*` method at the target, so its behaviour is unchanged. Its citation-line fix is tracked in
`impact-v2-extensibility.md`.

Optional design idea (not a requirement, not proposed): ACP-EXT-204's unknown-field probe could use the literal v1
names `fs: {readTextFile: true, writeTextFile: true}` and `terminal: true` at the `capabilities` root. That would
exercise the exact leftover a v1-style client sends. The rule and tier are unchanged either way.

## Discrepancies

None found. The RFD, the v2 schema (`ClientCapabilities`, `meta.unstable.json` `clientMethods`) and the v2 docs
(`initialization.mdx#client-capabilities`, `overview.mdx#client`, `tool-calls.mdx#display-only-terminals`) agree.

One non-conflict worth noting: the RFD says adapters "must reject" v1 `fs`/`terminal` advertisements (:79). A native
v2 agent that receives the same fields must *ignore* them as unknown properties (`extensibility.mdx:160`). The two
rules bind different actors, so they do not conflict, and ACP-EXT-204 correctly expects the agent to ignore them.

## Open questions

None.
