# Impact: v2 `docs/protocol/v2/draft/session-config-options.mdx` (3ea94133 -> 6cfd016a, full audit)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, = checkout HEAD) and
`3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base): the doc, `docs/protocol/v2/draft/error.mdx`,
`overview.mdx:267-300`, `session-setup.mdx:100-112`, `schema/v2/schema.unstable.json` (structural and description
diff of every `*Config*`, `SessionOptions*` and setup request/response `$def`), Rust model
`agent-client-protocol-schema/src/v2/agent.rs`, `docs/rfds/session-options.mdx` (Preview RFD),
`docs/docs.json` stages. acp-tck @ `spec-update-6cfd016` working tree: `src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_session_{config,options}.py`,
`test_initial_config.py`, `tests/fixtures/agents/v2/_base.py`. Reference SDKs not consulted (no rule here
relies on behaviour the spec leaves implicit, except the optional N5, flagged).
**Confidence:** high for the classification and line maps; medium for the tier of the optional candidates.

All `:<n>` below are lines of `docs/protocol/v2/draft/session-config-options.mdx` at the target unless another file
is named.

## Answer

Counts: **unchanged 0** (every registry row and ledger entry citing the doc needs at least a line re-map),
**citation-only 23 rows + 9 ledger entries**, **changed text 3 rows** (`ACP-CONFIG-002`, `ACP-CONFIG-208`,
`ACP-OPTIONS-003`), **removed 1 rule** (a client SHOULD, nothing in the registry), **new rows: 3 recommended +
3 candidates**, **new ledger entries: 1 recommended + 2 optional**.

Decisions for the user:

1. **New uniqueness rules (#2889):** `configId` unique within `configOptions` (:96-97) and `groupId` unique within
   an option (:155), both **MUST**. Recommended: a new row (`ACP-CONFIG-214`, CAPABILITY `inferred:configOptions`),
   not an extension of `ACP-CONFIG-210`.
2. **Gap that was already there (not new in this range):** "Custom option types **MUST** begin with `_`" (:244) is not tested. The
   shape test explicitly lets any other `type` pass. Recommended: a new row (`ACP-CONFIG-215`, CAPABILITY), with
   `ACP-CANCEL-207` as the precedent.
3. **`ACP-OPTIONS-003`: assert `data.sessionId`.** I agree with the error researcher (error.mdx:72 "as for unknown
   sessions" -> error.mdx:56 MUST).
4. **`session/options` on a closed but existing session succeeds:** I agree. New row `ACP-OPTIONS-012`
   (CAPABILITY `capabilities.session.options`), modelled on `ACP-FORK-204`.
5. **`ACP-CONFIG-213` (retry, overview candidate):** acceptable as ADVISORY. Details and one change in
   [New](#new-rows).
6. **`ACP-CONFIG-208` boolean-type/string-value probe:** add it. Correction to the brief: **the v2 schema did not
   change here.** The "reject `type: "boolean"` on the id variant" fix (#2981, commit 9f2340fb) touched only
   `schema/v1/*` and `src/v1/agent.rs`. v2's `SetSessionConfigOptionRequest`/`InitialSessionConfigOption` were
   already strict at base, so this is a probe that was missing before, not a new rule.
7. **`ACP-CONFIG-002` narrowing to "a session the Client created or resumed":** text-only, optional. No test
   change.

## Citation-only changes

| Id | Old lines | New lines (target) | Notes |
|----|-----------|--------------------|-------|
| ACP-CONFIG-201 | 93-154 | 93-155 | Text OK. The group text moved and gained the `groupId` uniqueness rule (see N1) |
| ACP-CONFIG-001 | 116-119,125-133,549 | 118-121,127-134,553 | :127-134 lost the client SHOULD (Removed) |
| ACP-CONFIG-206 | 251,388,474 | 254,391,477 | Old 388 was the `### From the Agent` heading. Suggest `254,393,477` |
| ACP-CONFIG-207 | 249 | 250 | error.mdx:48 -> :50 (error unit) |
| ACP-CONFIG-209 | 249,474-478 | 250,477-481 | Optionally add :238 ("`currentValue` ... changes only through a setup response, a `session/set_config_option` response, or a `config_option_update`"), the premise the row's baseline relies on |
| ACP-CONFIG-210 | 125-133,549 | 127-134,553 | Unless the user folds N1 into it |
| ACP-CONFIG-211 | 390 | 393 | |
| ACP-CONFIG-212 | 392-394 | 395-397 | |
| ACP-LIST-209 | 392-394 | 395-397 | |
| ACP-COMMANDS-201 | 549 | 553 | |
| ACP-CLIENTCAP-203 | 549 | 553 | |
| ACP-ERROR-006 | 482 | 485 | |
| ACP-OPTIONS-001 | 482,486-512,518-549 | 485,489-515,522-553 | :507-511 `additionalDirectories` reworded (client-side; see Details) |
| ACP-OPTIONS-002 | 514,551 | 518,555 | Optionally add error.mdx:72. N2 can reuse its closed-session flow |
| ACP-OPTIONS-009 | 514,516 | 518,520 | |
| ACP-OPTIONS-004 | 482,555,578 | 485,561,584 | :561 = "Clients **MUST** include `type` in each entry". Probe `{"type":"boolean","value":"yes"}` is still schema-invalid |
| ACP-OPTIONS-005 | 482,555,580 | 485,559-561,586 | |
| ACP-OPTIONS-006 | 482,555,581 | 485,559-561,587 | :485 now names `session/fork` explicitly. The row already probes fork |
| ACP-OPTIONS-007 | 583 | 589 | |
| ACP-OPTIONS-008 | 584 | 590 | |
| ACP-OPTIONS-010 | 555,572,581-582 | 559-561,578,587-588 | |
| ACP-OPTIONS-011 | 482,582 | 485,588 | |
| ACP-OPTIONS-201 | 482,579,581 | 485,585,587 | The conflict is still there (see Discrepancies). Stays INFORMATIONAL |

`ACP-SESSION-208`, `ACP-RESUME-210` and `ACP-FORK-205` do not cite this doc, but :10 now restates their rule
(old :10 was a **MAY**). The session-setup unit may add `session-config-options.mdx:10` as a second citation. Their
tier is unchanged: the MUST was already in `session-setup.mdx:110` at base.

Ledger (`spec-tracker/maps/v2.toml`), all citation-only, statements still accurate:

| Ledger line | Old cite | New cite |
|-------------|----------|----------|
| 617 thought_level order | :209 | :210 |
| 622 speed `true` faster / slowest-to-fastest | :215,217 | :216,218 (heading lost "(unstable)"; the statement never said unstable) |
| 627 `speed` not for model/mode | :219 | :220 |
| 632 operate with `currentValue` | :237 | :238 |
| 637 `config_option_update` on each connection | :390 | :393 |
| 642 `session/options` with `sessionId` = resume result | :514 | :518 |
| 647 `session/options` doesn't change a session | :551 | :555 |
| 652 initial entries applied in order | :572,574 | :578,580 |
| 657 resume entries -> update on other connections | :585 | :591 |

## Changed text, tier, or gate

### ACP-CONFIG-002: scope narrowed (text only)

- Old :249: "Agents that advertise config options for a session **MUST** support `session/set_config_option` for it."
- New :250: "Agents that advertise config options for a session **the Client created or resumed** **MUST** support
  `session/set_config_option` for it." New :252: "For a child session ... No capability defined today permits
  `session/set_config_option`, so a child's options are read-only."
- Schema matches (`SetSessionConfigOptionRequest` description at target).
- Effect: none on the test, which judges a session created with `session/new`. Row text MAY add "for a session the
  client created or resumed". Citation `250,254,309,385-389`. Tier and gate unchanged. I agree with the
  initialization report.

### ACP-CONFIG-208: add malformed-value probes (rule unchanged, test widened)

- Rule (:250, unchanged): "Agents **MUST** reject an unknown `configId` or invalid value, including an unsupported
  value `type` or a `type` that doesn't match the option, with `-32602`". error.mdx:50: "Malformed parameters and
  unsupported values get `-32602`. For example ... in `session/set_config_option` ... an invalid value".
  :290: "For `boolean` options, this **MUST** be a boolean."
- The current probes (`test_session_config.py:401-406`) are all schema-valid: undeclared id, `boolean`+`true` for a
  select, `id`+string for a boolean, and `_tck_unsupported`. None sends a payload whose `value` does not match its own
  `type`.
- Proposed extra probe: on a boolean option, `{"type": "boolean", "value": "true"}`. A string `"true"` tests the
  lenient-coercion failure mode most directly. Optional sibling: on a select option, `{"type": "id", "value": true}`.
  Both are schema-invalid at base and target: the `id` branch needs `type: "id"` plus a string, the `boolean` branch
  needs a boolean, and the `other` branch excludes `id`/`boolean` via `not`
  (`schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest`, structurally identical at both
  revisions). The Rust v2 model rejects both: `agent-client-protocol-schema/src/v2/agent.rs:4425-4439`, "`value`
  must be a boolean for `type: boolean`".
- Row text: add "or a `value` that does not match its own `type` (`boolean` with a string, `id` with a non-string)".
  Citation adds `:290` and `error.mdx:50`. Tier and gate unchanged. `ACP-CONFIG-209` needs no new probe.
- The base fixture already passes: `_config_value_is_valid` requires `isinstance(value, bool)`
  (`tests/fixtures/agents/v2/_base.py:1161-1163`).

### ACP-OPTIONS-003: assert `data.sessionId`

- Target error.mdx:72: "`session/options` with the `sessionId` of a session that does not exist gets `-32002`, as for
  [unknown sessions](#unknown-sessions)." error.mdx:56: "the Agent **MUST** respond with `-32002` and set
  `data.sessionId` to the requested ID." Base error.mdx:64-70 had no `session/options` bullet. That missing bullet
  was the stated reason for only recording `data.sessionId`.
- :518 (unchanged wording): "A session the Agent does not know gets `-32002`." Session-options RFD (Preview):
  `docs/rfds/session-options.mdx:87` "If the session does not exist, the Agent **MUST** return `-32002`". Secondary
  only, and it does not mention `data`.
- New text: drop the "Upstream discrepancy ... omits `session/options`" clause and the "recorded, not asserted"
  sentence. Assert `error.data.sessionId == <sent id>`. Citation `:518; error.mdx:56,72`. Tier and gate unchanged.
  Precedent: `ACP-FORK-203` asserts it on the same "as for unknown sessions" wording.
- Test: `test_session_options.py:168-189` (assert instead of `record_property`), plus its docstring.

## Removed

- Base :131-132, "Clients **SHOULD** hide a group that ends up empty, for example after skipping values they
  couldn't parse." It binds the client. No row or ledger entry cites it. No TCK impact.

## New rows

### N1 (recommended) `ACP-CONFIG-214`: `configId` and `groupId` uniqueness

- Spec: :96-97 "Identifier for this configuration option. **MUST** be unique within `configOptions`." (base :96 said
  only "Unique identifier", with no keyword). :155 "Each `groupId` **MUST** be unique within the option." (new).
  Schema `SessionConfigOption.configId` description at target: "MUST be unique within `configOptions`." Upstream
  commit a30eeede (#2889).
- Text: "Within one `configOptions` list every `configId` is unique, and within one grouped `select` option every
  `groupId` is unique. Not schema-enforced. Checked on `session/new`'s `configOptions` and, when `session.options`
  is advertised, on a `session/options` result's." The carriers are the same as `ACP-CONFIG-210`'s. Optionally also
  every `configOptions` list already observed: `session/set_config_option` response, `config_option_update`.
- Tier CAPABILITY, gate `inferred:configOptions` (SKIPs without options). Citation `:96-97,155,553`. No v1
  counterpart, so a `2xx` id.
- Alternative: extend `ACP-CONFIG-210` (also "uniqueness"). I recommend against it. A FAIL on a duplicate `configId`
  breaks `session/set_config_option` addressing, which is a different defect from a duplicate value.
- Number: 213 is reserved by the overview candidate. The orchestrator allocates the final number.
- Cross-check: this is the unclaimed gap "C" in `.agents/research/impact-v2-rfd-overview.md:80-82`, and that report
  reaches the same conclusion (CAPABILITY, `inferred:configOptions`). It suggests the wider carrier set, wherever
  CONFIG-201/203/206 already read `configOptions`: `session/new`, `session/resume`, `config_option_update`. That
  set is fine, and it adds coverage at no extra cost. The baseline is the CONFIG-210 carriers, and the wider set
  needs the user's decision.

### N2 (recommended) `ACP-OPTIONS-012`: `session/options` for an existing, inactive session succeeds

- Spec: error.mdx:72 "The session only has to exist. It doesn't have to be active on the connection." :518 "A
  session the Agent does not know gets `-32002`" (only unknown sessions). Both are declarative, with no RFC keyword.
  Advertising `session.options` is the opt-in, as for `ACP-OPTIONS-001` and `ACP-FORK-204`.
- Text: "`session/options` with the `sessionId` of a session that exists but is not active on the connection
  (created, then closed, and still listed by `session/list`) succeeds and validates as `SessionOptionsResponse`.
  SKIPs when the closed session is not listed (its existence cannot be established). Unstable feature. A `-32000`
  reply SKIPs."
- Tier CAPABILITY, gate `capabilities.session.options`. Citation `:518; error.mdx:72`, secondary
  `docs/rfds/session-options.mdx:87 (Preview RFD)`.
- Observation: `ACP-OPTIONS-002` already creates a session, closes it, lists, and calls `session/options` with its id
  (`test_session_options.py:~120-165`). N2 can be bound to the same flow as a second marker, judged only when the
  list showed the session. The conforming fixture already answers (`_session_known` includes closed sessions,
  `_base.py:762-773`).
- Agrees with the error report's N4.

### N3 (recommended) `ACP-CONFIG-215`: custom option types begin with `_` (an untested rule that predates this range)

- Spec (:244, unchanged since base :243): "Custom option types **MUST** begin with `_`. Unknown non-underscore option
  types are reserved for future ACP variants." Schema `SessionConfigOption` `other` branch describes the same thing.
- The current shape check explicitly skips other types: `test_session_config.py:117`, "any other `type` is a
  custom/`_`-prefixed variant -- nothing further to check here". The schema's `other` branch accepts any string, so
  `type: "slider"` passes today. No ledger entry covers it.
- Text: "Every `configOptions` entry's `type` is `select`, `boolean`, or begins with `_`. A non-`_` type this
  revision does not define is reserved for future ACP and non-conformant today. Checked on the same carriers as
  `ACP-CONFIG-201` (and `session/options` when advertised)." Tier CAPABILITY, gate `inferred:configOptions`.
  Citation `:244; schema/v2/schema.unstable.json#/$defs/SessionConfigOption`.
- Precedent: `ACP-CANCEL-207` (stop reasons), which has the same caveat: an agent built against a later draft that
  adds a type would FAIL. Mention the caveat in the row text.
- Related: category names (:198, "Category names that do not begin with `_` are reserved for the ACP spec") have
  **no** RFC keyword, so do not fold them in. At most an ADVISORY row, or nothing.

### Candidate C1 (overview's `ACP-CONFIG-213`): retry returns the same state. My view: add, ADVISORY

- Source: `overview.mdx:273` (Idempotent: "Sending the request again with the same parameters has no effect beyond
  the first ... The response reports current state") and `overview.mdx:289` (`session/set_config_option`: "Sets the
  same value and returns the complete current options."). session-config-options.mdx has no retry sentence. It
  supplies the response shape (:254, :309).
- ADVISORY fits. There is no RFC keyword, and :254 allows "a `currentValue` different from the one requested", so
  only equality with the *first response* is meaningful, not equality with the sent value.
- One change to the overview proposal: the first call's duplicate `config_option_update` may legitimately arrive
  after its response (only a SHOULD, `ACP-CONFIG-212`). Do not SKIP on any update between the calls. Wait a quiet
  period after the first response, and SKIP only when an update arrives whose `(configId, currentValue)` pairs differ
  from the first response's. Otherwise every agent that sends the duplicate late SKIPs.
- Assert: the second call succeeds, and its pairs equal the first response's. Reuse `ACP-CONFIG-209`'s option
  picking.

### Candidate C2 (optional) `set_config_option` while a turn is in flight succeeds (another rule that predates this range)

- :248 "The current value of a config option can be changed at any point during a session." :254 "Whether a change
  made while foreground work is active applies to that work or only to later work is up to the Agent." Together
  with the :250 MUST ("support `session/set_config_option` for it"), the agent must accept the call during a turn.
  Neither the registry nor the ledger covers it.
- Observation: send `session/prompt` and then, without awaiting it, `session/set_config_option` (a real change). The
  set must succeed. No timing assumption is needed: the set must succeed whether or not the turn already ended.
  Record whether the turn was still active when the set was answered.
- Tier: CAPABILITY `inferred:configOptions` if the user reads :248+:250 as binding, else ADVISORY. *Hypothesis:* some
  agents serialize requests per session and answer only after the turn. That is still a success, just late, so the
  test needs a timeout of at least one turn. The reference SDKs were not checked for request concurrency.

### Candidate C3 (optional, low value) explicit empty arrays are accepted

- :510 "Omit the field or send `[]` to use `cwd` as the only workspace root" (`session/options.additionalDirectories`).
  :559 "Omit the field or send `[]` when there are no values to set" (setup `configOptions`). Both name `[]` as
  conforming client input. An agent rejecting it would break conforming clients.
- Possible probe: `session/new` with `configOptions: []` and `session/options` with `additionalDirectories: []` both
  succeed (CAPABILITY `capabilities.session.options`). I recommend **not** adding it unless the user wants it. The
  rule is implicit (schema-valid input), and the brief's "optional arrays" change only forbids `null` from clients.
  The TCK never sends `null` for these (grep: no `None`/`null` values in `test_session_options.py` or
  `test_initial_config.py`), so nothing breaks.

## New deliberate non-requirements

- **L1 (recommended):** a gap that predates this range.
  `citation = "docs/protocol/v2/draft/session-config-options.mdx:228 @ 6cfd016a..."`.
  `statement = "Agents SHOULD place higher-priority options first in the configOptions list."`.
  `reason = "Not observable: an option's priority is the agent's own judgement and the wire carries no measure of it."`
- **L2 (optional, matches the initialization unit's `title` entry):**
  `citation = ":101,143,153"`.
  `statement = "A config option's name, a select value's name and a group's name are plain text."`.
  `reason = "Not observable: any string is valid plain text, so a client cannot tell intended markup from literal characters."`
  The "description may contain Markdown" lines (:105-106, :147) use lowercase "may" and bind no one, so they need no
  entry.
- **L3 (optional):** :194-195 "Categories are for UX purposes only and **MUST NOT** be required for correctness."
  Reason: not observable. Whether an agent depends on the client understanding categories is internal, and the
  client-side half ("Clients **MUST** handle missing or unknown categories") binds clients.
- Not ledgered, because they bind clients: :252 (child options are read-only; the agent side is error.mdx:62,
  owned by the error/subagents units; `ACP-SUBAGENT-014` may add :252 as a citation), :559/:561 (array, `type`
  required), :510 (absolute paths), :578 (client entry order), :485 (clients MUST NOT call without capability).

## Rules audited as unchanged in substance (no row or ledger action)

Line 10: MAY -> MUST, now matching `session-setup.mdx:110`. It is covered by SESSION-208/RESUME-210/FORK-205; the
unobservable-as-stated part mirrors the slash-commands ledger entry at `v2.toml:587`. If the user wants the ledger
to be explicit, widen that entry's statement to "configuration options or slash commands".

Lines 115-134: covered by schema and CONFIG-201/001/210. Lines 191-212 and 222-224: categories are a MAY, and the
rest is client rules or already ledgered. Line 238 adds "a setup response" as a channel that changes values. That
supports CONFIG-209/OPTIONS-011 and changes no tier. Line 244 (client preserve-raw SHOULD): client rule. Lines 393
and 395-397: CONFIG-211/212. Lines 485-591: every agent rule maps to an OPTIONS row or a ledger entry above.

Speed is stabilized: the heading and table lost "(unstable)", and `speed` is now in stable `schema/v2/schema.json`
`SessionConfigOptionCategory`. No row text mentions speed, so the only effect is ledger re-cites.

## Test impact

- `src/tck/v2/requirements.py`: re-map the citations of the 26 rows above. Change the text of CONFIG-002 (optional),
  CONFIG-208 and OPTIONS-003. New rows N1-N3, plus C1/C2/C3 if accepted.
- `src/tck/v2/conformance/test_session_config.py`: CONFIG-208 probes (:396-411), docstrings :14 (251->254),
  :315 (549->553), :450 (474-478->477-481). New tests for N1 (next to `test_select_values_are_unique_within_an_option`,
  :506), N3 (inside or next to `_assert_config_options_shape_valid`, :117; keep CONFIG-201 itself unchanged), and C1.
- `src/tck/v2/conformance/test_session_options.py`: OPTIONS-003 assertion and docstring (:168-189), docstring :5
  (482->485), N2 bound to the OPTIONS-002 flow. `test_initial_config.py:5` (482->485).
- Fixtures (`tests/fixtures/agents/v2/`): re-map the line refs in `_base.py:100,211,693-694,724,740,1143,1176` and in
  `options_ignores_unsupported_type.py:3`, `config_update_after_response.py:4`,
  `config_set_no_update_notification.py:3`, `config_set_unknown_id_accepted.py:4`,
  `config_set_invalid_value_mutates.py:4`, `config_duplicate_select_values.py:3` (128-130 -> 131-133),
  `set_title_info_update_after_response.py:4`, `options_notice_before_response.py:4`,
  `options_fork_notice_before_response.py:4`, `config_set_invalid_value_wrong_code.py:4`.
- New negative fixtures needed:
  - CONFIG-208 string-boolean accepted;
  - OPTIONS-003 `-32002` without `data.sessionId`;
  - N2: closed session answered `-32002`;
  - N1: duplicate `configId`, and duplicate `groupId`;
  - N3: `type: "slider"` option;
  - C1, if added: a second set returns a different state.

  The conforming fixtures need no change. Verified: they set `data.sessionId` (`_base.py:1797`), know closed
  sessions, reject string booleans, use distinct ids/groups, and emit no custom types.
- `tests/v2/cli/_expectations.py` and the conforming id sets: add the new ids.
- `README.md` "What is covered" for v2, if the new rows change what it says about config options.

## Discrepancies

- **Brief vs schema:** "id-valued config-value variant now rejects `type: "boolean"`" is a **v1** change (commit
  9f2340fb, #2981: `schema/v1/schema{,.unstable}.json`, `src/v1/agent.rs`). In v2,
  `SetSessionConfigOptionRequest` and `InitialSessionConfigOption` are structurally identical at base and target, and
  both already reject it. The v1 researcher should own the v1 consequence.
- **`ACP-OPTIONS-201` conflict still present:** :585 "An entry with a value `type` the Agent does not support
  **MUST** fail the request with `-32602`" vs :587 "An entry ... whose `type` does not match the option's type ...
  **MUST** be ignored". The Preview RFD's error list (`docs/rfds/session-options.mdx:155-160`) has no unsupported-type
  bullet and ignores "a well-formed entry whose ... `type` does not match". It sides with "ignore", but docs take
  precedence and contradict themselves. Keep INFORMATIONAL. The schema `configOptions` descriptions still omit the
  unsupported-type `-32602`.
- **error.mdx `data.sessionId` for `session/options`:** resolved upstream (decision 3).
- None found between docs and the Rust model for the rows audited.

## Open questions

- Id allocation: N1/N3 here vs the overview's `ACP-CONFIG-213`. Coordinate final numbers.
- C2 tier (CAPABILITY vs ADVISORY) needs a user decision. A Rust/Python SDK check of whether per-session requests
  are served during a pending `session/prompt` would inform it. Not done.
- Whether the session-setup unit adds :10 to SESSION-208/RESUME-210/FORK-205, and whether the subagents unit adds :252
  to SUBAGENT-014 (routing only).
