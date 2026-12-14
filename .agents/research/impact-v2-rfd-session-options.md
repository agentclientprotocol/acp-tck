# Impact (v2): tracked RFD `docs/rfds/session-options.mdx`

**Sources checked:** agent-client-protocol @ base `3ea94133`, target `6cfd016a` (checkout HEAD, not pulled);
acp-tck working tree on `spec-update-6cfd016` (`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`,
`src/tck/v2/conformance/test_session_options.py`, `test_initial_config.py`, `test_errors.py`). SDKs not
consulted (see Open questions, item 3).
**Confidence:** high for the mapping and stage; medium for decision D1 (it turns on how much weight a
Preview RFD's FAQ gets when the docs contradict themselves).

## Answer

- **Stage:** Draft -> **Preview** (`docs/docs.json:225-249` at target: `"group": "Preview"` holds
  `rfds/session-options` at :249). The RFD's revision history says it "Moved to Preview. The capability,
  method, and initial `configOptions` remain unstable" (`docs/rfds/session-options.mdx:287`).
- **Rows or ledger entries that cite this RFD: none.** `grep -rn "rfds/session-options"` over `src/`,
  `spec-tracker/`, `docs/`, `tests/` and `README.md` finds nothing. No stage label needs refreshing. All
  v2 `ACP-OPTIONS-*` rows and the four related ledger entries cite the v2 draft docs/schema only.
- **Every v2 agent rule in the RFD is also in the v2 draft docs or schema**, except one MAY (agents may
  read workspace files, RFD :115) that needs nothing. So the tier cap does not bind anything, and the RFD
  adds **no new rows and no new ledger entries**.
- Counts over the 25 agent-side rules the RFD states for v2 (table below): **unchanged 22** (doc-covered,
  row/ledger already right; the doc unit owns their line-number refresh), **changed in range 2** (fork
  added to the capability intro; `additionalDirectories`/`configOptions` null wording, which is a client
  rule), **RFD-only 1** (MAY, nothing), **new 0**, **removed 0**, **new ledger 0**.
- **Decisions for the user:**
  - **D1 (`ACP-OPTIONS-201`, unsupported value `type`):** the docs still contradict themselves
    (session-config-options.mdx:585 vs :587). The RFD, now Preview, separates the two cases: it gives
    "a `boolean` entry for a `select` option" as the "type does not match" example (:159) and says
    in its FAQ "Malformed values still fail with `-32602`, and so do unsupported value types in v2.
    Those are Client bugs, not stale state" (:238). Options: (a) keep INFORMATIONAL and add the RFD to
    the row as secondary context, or (b) promote it to `CAPABILITY` (`capabilities.session.options`) and
    assert `-32602`, using the Preview RFD to settle the docs' ambiguity. I recommend (a), because docs
    take precedence and they are still self-contradictory and the schema descriptions still leave the
    case out. Choose (b) only if the user accepts the RFD as the tie-breaker.
  - **D2 (optional citation):** you could add `docs/rfds/session-options.mdx:64 (Preview RFD)` as
    secondary context to `ACP-OPTIONS-001`. Its text says "The docs state this declaratively, with no
    RFC keyword", and the RFD says "**MUST** implement `session/options`". The tier stays `CAPABILITY`
    either way.
- The `ACP-OPTIONS-003` discrepancy (error.mdx left `session/options` out) is **resolved** at target.
  `impact-v2-error.md` (decision 3) owns it. The RFD agrees with it, see Discrepancies.

## Per-rule classification (RFD rules that bind a v2 agent)

Docs = `docs/protocol/v2/draft/session-config-options.mdx` at `6cfd016a` unless stated. "Unchanged" means
the docs state the rule, the TCK already covers it (row or ledger), and neither the RFD's wording nor its
stage move changes the row. The doc unit (`impact-v2-session-config-options.md`) owns line-number refreshes.

| # | RFD rule (target line) | v2 docs/schema stating it | Covering row / ledger | Class |
|---|---|---|---|---|
| 1 | Agent advertising `session.options` **MUST** implement `session/options` (:64) | :485 ("support `session/options`", declarative); initialization.mdx:376-381 | ACP-OPTIONS-001 (CAPABILITY) | unchanged (D2 optional citation) |
| 2 | ...and **MUST** accept `configOptions` on every setup request it supports (:64, :177 "`session/new`, `session/resume`, and, when the Agent supports it, `session/fork`") | :485 now lists `session/fork` too (at base the intro listed only new/resume; :559 already covered fork) | ACP-OPTIONS-004/005/006 (already probe fork) | changed docs text, no row change |
| 3 | `cwd` required and absolute; `additionalDirectories` array of absolute paths, if sent (:82-83) | :503-511; schema `SessionOptionsRequest` (`required: [cwd]`, `AbsolutePath`) | client rules; schema validation | unchanged for agents (the null text was removed, see Discrepancies) |
| 4 | `sessionId` omitted == `null` == new session (:84) | :513-516; schema `SessionOptionsRequest.properties.sessionId` | no row (Open question 2) | unchanged |
| 5 | With `sessionId`, return what `session/resume` would return; same `cwd` rules (:87) | :518 | ledger v2.toml:642 (not observable) | unchanged |
| 6 | Unknown session **MUST** get `-32002` (:87) | :518 ("gets `-32002`", no keyword); error.mdx:72 (new; "as for unknown sessions" -> error.mdx:56 **MUST**) | ACP-OPTIONS-003 (CAPABILITY) | unchanged here; row text change owned by impact-v2-error.md decision 3 |
| 7 | `configOptions` same type/rules as `NewSessionResponse`; v2 adds `availableCommands` (:113, :182) | :553; schema `SessionOptionsResponse` | ACP-OPTIONS-001 delegates to CONFIG-001/210, COMMANDS-201, CLIENTCAP-203 | unchanged (Open question 4) |
| 8 | **MUST NOT** create/resume a session, send `session/update`, add a `session/list` entry, change an existing session (:115) | :555; schema `SessionOptionsRequest` description | ACP-OPTIONS-002; ledger v2.toml:647 (change/history half) | unchanged |
| 9 | Agent **MAY** read workspace files and its own configuration (:115) | not in docs | none | **RFD-only, MAY**: nothing (permissive, nothing to test) |
| 10 | **SHOULD NOT** connect to MCP servers (:115) | :520; schema | ACP-OPTIONS-009 (ADVISORY) | unchanged |
| 11 | **MAY** start runtime, but stores no session, writes no history, adds no list entry (:117, FAQ :248-250) | :555 | ACP-OPTIONS-002; ledger v2.toml:647 | unchanged |
| 12 | Response is a snapshot (:119) | :555 | (premise of ledger :642) | unchanged, no rule |
| 13 | Apply entries in list order, each checked against the current option set (:141) | :578 | ledger v2.toml:652 | unchanged |
| 14 | Restored session: entries on top of restored config (:145); fork: on top of fork's start config (:147) | :578 | ledger v2.toml:652 | unchanged |
| 15 | **SHOULD NOT** send `config_option_update` for entries (:151; v2 scopes it to the requesting connection, :180) | :589 | ACP-OPTIONS-007 (ADVISORY) | unchanged |
| 16 | **SHOULD NOT** send other `session/update` caused by entries before the `session/new`/`session/fork` response (:152) | :590 | ACP-OPTIONS-008 (ADVISORY) | unchanged (the RFD's example list also has "a mode change", the docs do not; no rule difference) |
| 17 | Entry not matching schema **MUST** fail with `-32602` (:157) | :584 | ACP-OPTIONS-004 | unchanged |
| 18 | Duplicate `configId` **MUST** fail with `-32602` (:158) | :586 | ACP-OPTIONS-005 | unchanged |
| 19 | Unknown `configId` / mismatched `type` / disallowed or runtime-refused value **MUST** be ignored (:159) | :587; schema `New/Resume/ForkSessionRequest.configOptions` | ACP-OPTIONS-006 | unchanged |
| 20 | Response `configOptions` **MUST** hold actual values (:160) | :588 | ACP-OPTIONS-011 (+ OPTIONS-010 informational) | unchanged |
| 21 | v2 entries **MUST** include `type` (:177): a client rule; the agent consequence is `-32602` (schema mismatch) | :561 | ACP-OPTIONS-004 (the no-`type` probe) | unchanged |
| 22 | Unsupported value `type` **MUST** fail with `-32602` (:178; FAQ :238) | :585 (contradicted by :587); schema does **not** state it | ACP-OPTIONS-201 (INFORMATIONAL) | unchanged tier; **D1** |
| 23 | `session/resume`: apply before replay and before response (:179) | :580; schema `ResumeSessionRequest.configOptions` | ledger v2.toml:652 | unchanged |
| 24 | **SHOULD** send `config_option_update` on other connections where a resumed session is active (:180) | :591; schema | ledger v2.toml:657 (Deferred) | unchanged |
| 25 | Capability: `{}` = supported, omitted/`null` = unsupported (:176); `availableCommands` advisory, **MAY** be partial or omitted (:200) | initialization.mdx:376-381; :553 | gate of every OPTIONS row; permissive | unchanged |

The v1-only rules (:166-172: `modes`, the boolean client capability, the `sessionId`-only-with-load/resume/fork
client rule, no `availableCommands`) do not apply to v2. ACP-OPTIONS-006's claim that neither boolean
probe "needs a client capability in v2" still holds: the v2 docs gate no boolean option on a client
capability (session-config-options.mdx:115, :175-184 at target). Client-only rules (:64 second sentence,
:143, :200 last sentence, :117 "Clients SHOULD NOT ... on a timer") are not agent requirements.

## Changes in range that touch v2 (RFD diff, 11 lines)

- :83 `additionalDirectories`: "Omitted and `null` are equivalent to an empty list" became "If a Client
  includes this field, it **MUST** send an array of absolute paths. Omit the field or send `[]`...". This
  is a client rule. The docs (:507-511) and schema changed the same way.
- :89 notes that v2 names the option id `configId`. Editorial.
- :123 initial values: the "Omitted and `null` ..." sentence became the client **MUST** send an array. Same
  as docs :559 and the schema `configOptions` descriptions.
- :143 the client ordering SHOULD widened to "an earlier setup response". Same as docs :578. A client rule.
- :169 v1 only (boolean gating, now RFC keywords). Not v2.
- :210-216 "Implementation details and plan" became "Implementations". No rules.
- :287 revision entry: moved to Preview, still unstable.

None of these changes an agent obligation in v2.

## Test impact

- **None required by this unit.** No row, ledger entry, test, fixture or CLI expectation cites the RFD.
- If D1 = (b): `ACP-OPTIONS-201` becomes a CAPABILITY row asserting `-32602`, and
  `src/tck/v2/conformance/test_initial_config.py` (the `_tck_unsupported` probe near :470-490, which today
  records rejection or acceptance) must FAIL on acceptance or on a code other than `-32602`. The
  conforming fixture must reject it with `-32602`, and a non-conforming fixture variant is needed. The
  README "What is covered" for v2 may need a line.
- If D2 is taken: only the `ACP-OPTIONS-001` citation and text change, and no test changes.
- `ACP-OPTIONS-003` (`data.sessionId`): see impact-v2-error.md decision 3. Nothing extra from this RFD.

## Discrepancies

1. **Unsupported value `type` vs mismatched `type` (unchanged; it now matters more because the RFD is
   Preview).** Docs :585 say "An entry with a value `type` the Agent does not support **MUST** fail the
   request with `-32602`", and docs :587 say "An entry ... whose `type` does not match the option's type
   ... **MUST** be ignored". The target schema descriptions of `NewSessionRequest`/`ResumeSessionRequest`/
   `ForkSessionRequest.configOptions` state only the ignore rule. `InitialSessionConfigOption`'s open
   branch states `-32602` for `session/set_config_option` only. The RFD keeps both MUSTs (:159, :178)
   but separates them by example (:159) and by intent (:238). See D1.
2. **`-32002` keyword strength (no conflict in outcome).** RFD :87 says "**MUST** return `-32002`", and
   docs :518 say "gets `-32002`" with no keyword. At target, error.mdx:72 (new) lists `session/options`
   "as for [unknown sessions]", which brings in error.mdx:56's **MUST**. All three agree that only a
   session that *does not exist* errors: RFD :87 "If the session does not exist", and error.mdx:72 "The
   session only has to exist. It doesn't have to be active on the connection". That supports
   impact-v2-error.md's proposed N4 (an existing, non-active session succeeds). The RFD says nothing about
   `data.sessionId`. Only error.mdx:56 (via "as for") requires it.
3. **`null` for `additionalDirectories` / `configOptions`.** The RFD and docs dropped "Omitted and `null`
   are equivalent", but the target schema keeps `"x-deserialize-default-on-null": true` on
   `SessionOptionsRequest.additionalDirectories` and on the three `configOptions` properties. This only
   matters if the TCK sends `null`, and it does not. No agent obligation. The doc unit can record it.
4. RFD :152's example list has "a mode change", and docs :590 do not. This is wording only.

## Open questions

1. (Doc unit) Relative `cwd` on `session/options`: docs :504 say "Must be an absolute path" (lowercase),
   and :518 "The same `cwd` rules as those methods apply" (literally for the `sessionId` case), with
   session-setup.mdx:616 "Agents reject a request with a relative `cwd` with `-32602`". No v2 row probes
   `session/options` with a relative `cwd` (ACP-SESSION-204 covers `session/new` only). This was a gap
   before this range. Route it to the session-config-options doc unit. It is not an RFD-only rule.
2. (Doc unit) `sessionId: null` == omitted (docs :514-515, schema): no row sends `null`. Low value. It
   belongs to the doc unit if anyone wants it.
3. SDKs not consulted for D1. Both SDKs only model the wire type. The agents the RFD names as
   implementations (`claude-agent-acp`, `codex-acp`, RFD :215) are outside the configured skills. If the
   user wants runtime evidence for D1, someone would have to inspect those repos.
4. (Doc unit) Docs :553 "`configOptions` uses the same type and rules as on `NewSessionResponse`", and
   the target's new "Initial state" sentence ("An Agent whose session has configuration options **MUST**
   include them ..." in setup responses). Whether that MUST carries over to `session/options` is
   ambiguous. Even if it does, the snapshot rule (:555) means a client cannot observe it. If the doc unit
   decides that "same rules" brings it in, a ledger entry would be the likely outcome.
