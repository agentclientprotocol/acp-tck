# Impact: v2 `docs/protocol/v2/draft/initialization.mdx` (core, full audit)

**Sources checked:** agent-client-protocol checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`,
base `3ea94133`, target `6cfd016a` (= HEAD, not pulled per brief); schema v2 `2.0.0-alpha.16` -> `2.0.0-beta.7`
(`schema/v2/Cargo.toml`). TCK registry `src/tck/v2/requirements.py`, ledger `spec-tracker/maps/v2.toml` at branch
`spec-update-6cfd016`. Reference SDKs not consulted (no row needs runtime behaviour the spec leaves implicit; the one
ambiguity found is routed as an open question).
**Confidence:** high for the classifications and line remaps. Medium for the two proposed `session.rewind` rows,
because the new-surface researcher owns that decision.

All target line numbers are `docs/protocol/v2/draft/initialization.mdx` at `6cfd016a` unless stated otherwise.

## Answer

The audit covered 33 registry rows and 3 ledger entries that cite the doc. It also covered 2 related rows that
implement rules from the doc without citing it: `ACP-INIT-215` and `ACP-INIT-204`.

| Category | Count | Ids |
|---|---|---|
| unchanged | 17 rows, 2 ledger | INIT-001, 003, 201, 202, 204, 205, 206, 207, 208, 210, 211, 212, 214; EXT-204; SCHEMA-001; CLIENTCAP-008; SUGGEST-001; ledger "in-flight initialize" (88,90); ledger "all combinations" (147) |
| citation-only | 13 rows, 1 ledger | ERROR-005, INIT-213, INIT-004, PROMPT-003, PROMPTCAP-001/002/003/201, CLIENTCAP-203, FORK-201, SYSPROMPT-202, OPTIONS-001, COMMANDS-202; ledger "SHOULD specify capabilities" (273 -> 285) |
| changed text / tier / gate | 5 | **INIT-215 retier ADVISORY -> MANDATORY**; AUTH-007, LIST-208, LIST-209 (stabilised, so drop the "Unstable" prose; RFDs now Completed); CONFIG-002 (rule now limited to sessions the Client created or resumed) |
| removed | 0 | none |
| new | 2 proposed (+1 optional) | `session.rewind` gate: no `session_rewound`, and no cursor `capabilities.rewind`, without the Client capability (new-surface researcher has the final say); optional: lower-version repeat of `initialize` |
| new deliberate non-requirement | 1 proposed | `Implementation.title` is plain text |

**Decisions for the user:**

1. **Retier `ACP-INIT-215` from ADVISORY to MANDATORY.** `error.mdx:66` now reads "They **MUST** also reject an
   `initialize` repeated after another request with `-32600`". At base the sentence had no keyword. Related choice:
   keep `ACP-INIT-213` (the repeat is rejected) and `ACP-INIT-215` (the code is `-32600`) as two MANDATORY rows, or
   merge them. I recommend keeping both, because they give separate diagnostics and the fixtures already split them.
2. **The two `session.rewind` gate rows.** They are stated in the docs, so the RFD tier cap does not apply. Proposed
   as `CAPABILITY capabilities.session`, following the `ACP-CLIENTCAP-008` pattern. The new-surface researcher
   confirms or replaces them.
3. **Optional: should a repeated `initialize` with a lower version become a probe?** If so, fold it into
   `ACP-INIT-212`. It would judge only the response; the post-state is ambiguous (see Discrepancies D1).
4. **Optional: the ledger entry for "title is plain text".**

## Unchanged

The cited lines are identical at the target, and the rule text and tier still hold.

| Id | Citation (target, same as base) | Note |
|---|---|---|
| ACP-INIT-001 | :24,51 | |
| ACP-INIT-201 | :110 | |
| ACP-INIT-003 | :108,110 | :108 now adds "The range is 0 to 65535." This backs the row's "in range for the uint16" claim in the docs, not only in the schema. `#/$defs/ProtocolVersion` is unchanged (`uint16`, 0..65535). The text MAY add the doc range. |
| ACP-INIT-202 | :108,110,112 | |
| ACP-INIT-205 | :112-127 | `#/$defs/ErrorCode` gained `-32003` and `-32004`. `-32022` is unchanged. |
| ACP-INIT-206 | :108 | The out-of-range probes `-1` and `65536` now match the explicit doc range at :108. |
| ACP-INIT-207 | :129 | |
| ACP-INIT-208 | :110 | |
| ACP-INIT-210 | :88,91 | |
| ACP-INIT-211 | :92 | Its note "A retry after `-32022` is deliberately not exercised" still stands. :129 still says the Client SHOULD close after a version mismatch. |
| ACP-INIT-212 | :139 | :139 is byte-identical. See D1 for the new lower-version repeat scenario. Observation only, not a decision: the row is MANDATORY, but "The Agent handles each one like the first" has no RFC keyword. This was already true at base. |
| ACP-INIT-214 | :131 | |
| ACP-INIT-204 | schema `AgentCapabilities`/`SessionCapabilities` | The test derives the markers from the schema (`find_non_object_markers`), so after the re-vendor it covers the new `quota` marker automatically. No change. |
| ACP-EXT-204 | :156; `extensibility.mdx:54-55,160` | Those extensibility lines are unchanged. |
| ACP-SCHEMA-001 | whole doc | The rule is unchanged. The root of the target schema gained `allOf` and `x-methods`, but v2 `validation.py` validates through `$defs`, not the root (see Open questions). |
| ACP-CLIENTCAP-008 | :206-215; `extensibility.mdx:39` | The spec text went from lowercase "must not" to "**MUST NOT**" at :213-214 and at `extensibility.mdx:39`. This supports the current CAPABILITY tier. Lines unchanged, still "Session (unstable)" (:198). |
| ACP-SUGGEST-001 | :210-212,217-238 | |
| ledger "in-flight `initialize`" | :88,90 | :90 now reads "Agents **MUST** reject them with `-32600`" (was "Agents reject them"). The statement is unchanged. The reason (agent scheduling) is a real blocker, not a TCK choice. |
| ledger "SHOULD support all combinations" | :147 | The reason "combinatorial / out of scope" is not a TCK choice. |

## Citation-only changes

Only line numbers moved; the cited text is the same, apart from the wording noted. `spec-impact --fix` should
produce these, and they are listed to check its "Needs review" output.

| Id | Old | New (target) | Text at target |
|---|---|---|---|
| ACP-ERROR-005 | `error.mdx:29,62`; :90 | `error.mdx:29,66`; :90 | :90 now also says Agents **MUST** reject. The row is already MANDATORY through `error.mdx`. |
| ACP-INIT-213 | `error.mdx:29,62`; :139 | `error.mdx:29,66`; :139 | |
| ACP-INIT-004 | :454 | :474 | "Both Clients and Agents **MUST** provide information about their implementation in the `info` field." |
| ACP-PROMPT-003 | :388 | :408 | baseline `text` and `resource_link` MUST (`content.mdx:180` belongs to the content researcher) |
| ACP-PROMPTCAP-001/002/003/201 | :386-411 | :406-431 | the "Session prompt capabilities" section up to `embeddedContext`. :410 wording "richer" -> "more" is not normative. |
| ACP-CLIENTCAP-203 | :254-261 | :254-262 | :260-261 "Agents **MUST NOT** send `skill` entries without this capability" (lowercase at base; tier already CAPABILITY) |
| ACP-FORK-201 | :342-346 | :370-374 | still **Unstable**. The link now points to `/protocol/v2/draft/session-fork` instead of the RFD. |
| ACP-SYSPROMPT-202 | :378-384 | :398-404 | |
| ACP-OPTIONS-001 | :348-353 | :376-381 | still **Unstable** |
| ACP-COMMANDS-202 | :417-418 | :437-438 | "An Agent that sends `skill` entries in `availableCommands` **MUST** advertise this capability." |
| ledger "Agent SHOULD specify capabilities" | :273 | :285 | The reason's "(line 149)" still points to :149, which is correct. |

## Changed text, tier or gate

### ACP-INIT-215: retier ADVISORY -> MANDATORY (decision)

- Old: ADVISORY, citing `error.mdx:29,62`. The base sentence had no keyword: "They also reject an `initialize`
  repeated after another request with `-32600`."
- New: MANDATORY, citing `error.mdx:29,66` and :139. Target `error.mdx:66`: "They **MUST** also reject an
  `initialize` repeated after another request with `-32600`."
- Row text: unchanged. The test docstring "(ADVISORY; error.mdx:29,62)" must change (see Test impact).
- The error.mdx researcher should see the same row; this report covers it because it is the `-32600` half of the
  repeat rule at :139.

### ACP-AUTH-007: stabilised

- Citation :288-292 -> :300-305. Target text: "The Agent supports
  [`auth/status`](/protocol/v2/draft/authentication#authentication-status) and can send `auth/status_update`. Omitted
  or `null` means the Agent does not advertise support. Supplying `{}` means the Agent supports both."
- **Unstable.** is gone, and so is the UNSTABLE banner in `#/$defs/AgentAuthCapabilities/properties/status`.
  `auth.status` is now also in the stable `schema/v2/schema.json`.
- Row text: drop "Unstable method." Tier and gate are unchanged.
- The RFD citation `docs/rfds/get-auth-state.mdx:299,303 (Draft RFD)` must be relabelled `(Completed RFD)` or
  replaced by `authentication.mdx#authentication-status`; that is the authentication researcher's call.

### ACP-LIST-208, ACP-LIST-209: stabilised `session.title`

- Citation :361-366 -> :354-360, because the field moved up the list. Target :354-360: "The
  [`session/set_title`](/protocol/v2/draft/session-titles) method is available. ... Agents report titles through
  `session/list` and `session_info_update` whether or not they advertise this capability." The base said "without
  this capability"; the meaning is the same.
- **Unstable.** is gone here and in the schema, and `title` is now in stable `schema.json` `SessionCapabilities`.
- Row text: drop "Unstable feature." LIST-208's discrepancy note cites `docs/rfds/session-set-title.mdx:156 (Draft
  RFD)`. That RFD is now Completed, and the docs it was absorbed into are `session-titles.mdx`. The session-list /
  session-titles researcher should re-derive that note. Tier and gate are unchanged.

### ACP-CONFIG-002: rule limited to sessions the Client created or resumed

- Citation :312-313 -> :331-333.
- Old: "Agents that advertise config options **MUST** also support `session/set_config_option`."
- New (:331-333): "Agents that advertise config options for a session the Client created or resumed **MUST** also
  support `session/set_config_option`." This matches `session-config-options.mdx:249`. The reason it gives is that
  child sessions' options are read-only.
- The tier, gate and test are unaffected: the test advertises config options on a `session/new` session. Row text
  MAY add "for a session the Client created or resumed".

## Removed

None.

## New

### N1, N2: the `session.rewind` Client-capability gate (the new-surface researcher has the final say)

Target :272-277:

> `session.rewind` ... The Client handles `session_rewound` session updates. Omitted or `null` means unsupported, and
> `{}` means supported. Agents **MUST NOT** send `session_rewound` without this capability, and **MUST NOT**
> advertise `capabilities.rewind` on a cursor without it.

The rule is restated at `extensibility.mdx:42`, and the schema has it at
`#/$defs/ClientSessionCapabilities/properties/rewind` and `#/$defs/SessionRewindCapabilities` (both new). The
feature's RFD `rfds/session-rewind.mdx` is a **Draft RFD**, but these two MUST NOTs are stated in the draft docs, so
the RFD tier cap does not apply.

| # | Proposed id | Text | Tier / gate | Citation |
|---|---|---|---|---|
| N1 | `ACP-CLIENTCAP-2xx` | The agent MUST NOT send a `session_rewound` session update unless the client advertised `capabilities.session.rewind`. Omitting `session` or `rewind`, or setting either to `null`, is not advertising, and `session: {}` advertises nothing. Unstable feature: an agent that sends none passes vacuously. | CAPABILITY `capabilities.session` (same pattern as CLIENTCAP-008) | :272-277; `extensibility.mdx:42`; `schema.unstable.json#/$defs/SessionRewindCapabilities`; `#/$defs/SessionRewound` |
| N2 | `ACP-CLIENTCAP-2xx` (or one row with N1) | The agent MUST NOT advertise `capabilities.rewind` (an object) on a cursor (`cursor_update`) unless the client advertised `capabilities.session.rewind`. Unstable feature: vacuous pass when no cursor arrives. | CAPABILITY `capabilities.session` | :274-276; `extensibility.mdx:42`; `#/$defs/CursorCapabilities/properties/rewind` |

**How a test observes it:** the TCK's default connection (`capabilities: {}`) is enough. Optionally add
`session.rewind: null` and `session: {}` connections, as CLIENTCAP-008 does. Run a `session/new`, a prompt turn, a
`session/resume` replay and a quiet period:

- N1 FAILs on any `session_rewound`.
- N2 FAILs on any `cursor_update` whose `capabilities.rewind` is an object.

Neither depends on a TCK choice: the TCK legitimately omits the capability. A conforming agent sends neither. The
positive side (with `session.rewind: {}`) belongs to the new-surface researcher's `session/rewind` rows.

### N3 (optional, decision): repeated `initialize` with a lower version

New client MAYs: :106 ("After the Agent selects a lower version, the Client **MAY** send that version, or a lower
version it supports, instead when it repeats `initialize` ..."), :133 and :137 (repeat "with the selected version,
or a lower version it supports"). At base the only sanctioned repeat used the selected version.

The agent's obligation is unchanged: :139 "The Agent handles each one like the first". A repeat with a lower version
is now a sanctioned client move, and it can draw `-32022`. Proposal: no new id. Extend `ACP-INIT-212`'s test with
one repeat of `initialize(1)` after a successful `initialize(2)`, and judge only the response, the same way as
`ACP-INIT-202`: a result selecting <= 1, or `-32022`. Do not judge the post-state (D1).

### Quota marker: no new row from this doc

:314-319 defines only the meaning of the marker: "**Unstable.** The [`quota/status`](/rfds/quotas-and-limits) method
and the `quota/status_update` notification are available. Omitted or `null` ...". There is no agent obligation
beyond "available". `quota/status` itself is defined only in a **Draft RFD**, and `#/$defs/QuotaCapabilities` is new.
The new-surface researcher decides any `quota/status` row. See Open questions for `ACP-ERROR-006`.

## New deliberate non-requirement (proposed)

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/initialization.mdx:481-486; schema/v2/schema.unstable.json#/$defs/Implementation @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "The `title` in an implementation's `info` is plain text."
reason = "Not observable: any string is valid plain text, so a client cannot tell intended markup from literal characters."
```

Target :483: "The title is plain text." There is no RFC keyword; this is a new declarative constraint on the sender.
The neighbouring SHOULD at :484-485 ("the receiver **SHOULD** use `name`") is a display rule for the receiver (UI or
client), so it gets no ledger entry. It was not in the ledger at base either.

## Remaining doc rules checked, no row needed

- Client-only rules, so no ledger entry: :24, :82 (second half), :106, :129 (Client SHOULD close), :133, :137,
  :139 (MUST NOT repeat after another request), :168, :310 (`providers`), :484-485.
- Pure MAY / descriptive text: :92 (agent side is INIT-211), :98 ("**MAJOR**" -> "major" is not RFC), :141 (now
  "Agents that implement only an earlier protocol version might not accept a repeated `initialize`"), :149
  ("**UNSUPPORTED**" -> "unsupported", meaning unchanged), :177 (`auth.terminal`: "the Agent **MAY** advertise
  `type: "terminal"`", lowercase at base; the agent-side MUST NOT is AUTH-002 in `authentication.mdx`), :327-329.
- :82 "Returning a non-empty list means the Agent **MUST** implement both `auth/login` and `auth/logout`": unchanged.
  AUTH-003 and AUTH-004 cover it through `authentication.mdx`.

## Test impact

- **INIT-215 retier:**
  - `src/tck/v2/requirements.py` tier.
  - `src/tck/v2/conformance/test_initialize.py:716` docstring "(ADVISORY; error.mdx:29,62)".
  - `tests/v2/test_registry.py:353` (ADVISORY set).
  - `tests/v2/cli/_expectations.py:233` (`_ADVISORY_IDS`; move to the MANDATORY set if one exists there).
  - `tests/v2/cli/connection_setup/test_initialize.py:137-140`: docstring "only the ADVISORY code row fails". Its
    fixture `late_initialize_wrong_code.py` now makes the run non-conformant.
  - `tests/fixtures/agents/v2/late_initialize_wrong_code.py:3` and `accepts_initialize_after_request.py:3` docstrings
    cite `error.mdx:29,62` / `:62`; change them to `:66`.
  - Cross-check: an upstream agent that rejects a late `initialize` with a code other than `-32600` would become a
    MANDATORY FAIL. Re-observe it in the cross-check refresh. Current `--expect` lines (`cross-check/run.sh:244-245`)
    do not list INIT-215.
- **AUTH-007, LIST-208, LIST-209:** row text only ("Unstable" prose, RFD labels). Check the test docstrings, for
  example `test_session_capabilities.py:1305` "unstable `session/set_title`".
- **CONFIG-002:** optional row text. No test change.
- **N1/N2 (if adopted):**
  - New test(s) beside CLIENTCAP-008.
  - A fixture agent that sends `session_rewound`, or a cursor with `capabilities.rewind`, to a client without the
    capability.
  - Registry id sets in `tests/v2/test_registry.py` and the CLI expectations.
  - README v2 "What is covered" list.
- **N3 (if adopted):** an `ACP-INIT-212` test extension. A fixture that answers a lower-version repeat with something
  other than a result <= 1 or `-32022`.
- Citation remaps: registry and ledger only. No test asserts these line numbers.

## Discrepancies

- **D1: `-32022` on a repeated `initialize`, :129 vs :139.** :129: "A version-mismatch error does not initialize the
  connection. The Agent **MUST NOT** begin version-specific operations on that connection, and the Client **SHOULD**
  close it". :139: "A repeat that fails leaves the previous successful initialization in effect."
  - At base, a sanctioned repeat used the selected version, so it could not draw `-32022`.
  - At the target (:106, :133, :137), a repeat with a lower version can draw it.
  - The spec does not say whether the earlier successful initialization survives a `-32022` repeat. Until upstream
    clarifies, no row should judge the state after such a repeat.
- **Schema-only rule:** `#/$defs/SessionRewindCapabilities` adds "An Agent SHOULD NOT rewind a session on its own when
  the Client did not advertise it." The docs do not state it, but it does not conflict with them. The new-surface
  researcher should handle it.
- Otherwise the doc and schema agree on `auth.status`, `session.title`, `quota`, `session.rewind`, the config-option
  scope (`session-config-options.mdx:249`) and the `protocolVersion` range (`ProtocolVersion` 0..65535).

## Open questions

- **`ACP-ERROR-006` probe list (error.mdx researcher).** It probes unadvertised `session/*` baseline, delete,
  archive, fork, options and `providers/list`, under `error.mdx:44` ("receives a capability-gated method it did not
  advertise, **MUST** respond with `-32601`"). The markers now defined at :300-305 (`auth.status`, stable), :314-319
  (`quota`, new) and :354-360 (`session.title`, stable) gate `auth/status`, `quota/status` and `session/set_title`.
  None of them is probed today; consider adding them.
- **Re-vendor / validation.** The root of the target `schema.unstable.json` now has `allOf` (an `rpcEnvelope` and
  per-direction method dispatch) and `x-methods`. `src/tck/v2/validation.py` builds validators per `$def`, and
  `_request_and_notification_method_defs` reads `AgentResponse`'s `anyOf`. Check after the re-vendor that these
  `$defs` keep their shape. It does not affect any row's semantics here.
- D1 above, if the user wants a requirement on the state after a failed lower-version repeat; it would need an
  upstream clarification.
