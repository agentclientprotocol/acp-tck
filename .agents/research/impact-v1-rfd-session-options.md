# Impact on v1: tracked RFD `docs/rfds/session-options.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol-2 @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target), against
base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`; acp-tck working tree on `spec-update-6cfd016`
(`src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, `src/tck/v1/conformance/test_initial_config.py`).
Reference SDKs were not consulted, because no rule here depends on runtime behaviour the spec leaves implicit.
**Confidence:** high. Every v1 agent-side rule in the RFD is now stated in the v1 draft docs and/or the
schema, so the docs govern everywhere and the tier cap never applies.

RFD stage: `docs/docs.json` puts `rfds/session-options` under **Draft** at base and **Preview** at target.
All RFD line numbers below are at the target. Doc lines are `docs/protocol/v1/draft/session-config-options.mdx`
(written "SCO") at the target unless stated otherwise.

## Answer

The whole RFD was read. For v1 it states 19 agent-side rules (v2-only rules at RFD:174-200 do not apply).
Each one is now also stated in the v1 docs or schema, so **no rule is RFD-only**. There is no tier cap, no
retier, and no need for a new row or ledger entry because of the RFD.

| Category | Count | Items |
|---|---|---|
| unchanged | 16 | ACP-OPTIONS-001..011 and the 3 SCO ledger entries (rules 1-15 below); rule 16 (`sessionId: null`) is an uncovered gap that predates this range |
| citation-only change | (the doc researcher owns this) | SCO line shifts (+1 from 507, +3 from 562). No row cites the RFD, and adding it is optional |
| changed text | 1 | Boolean gating on `session/options` and initial entries now uses the correct capability path. The "upstream discrepancy" prose in ACP-CONFIG-003 and ACP-OPTIONS-006 (and a test docstring) is stale |
| removed | 1 | "Omitted and `null` are equivalent to an empty list" for initial `configOptions` and `session/options` `additionalDirectories`. It is replaced by a client MUST (send an array if the field is included). No row, test or ledger entry relied on it |
| new | 0 | |
| new deliberate non-requirement | 0 | |

Decisions for the user:
1. **ACP-OPTIONS-003, `-32002`:** the RFD now carries Preview weight and says **MUST** return `-32002`
   (RFD:87). The docs give the code with no keyword (SCO:508), and `error.mdx` makes it a **SHOULD**
   (error.mdx:52 via :71). Docs take precedence, so I recommend keeping the row as it is: it requires an
   error and does not assert the code. Record the RFD/docs discrepancy. Optionally add an ADVISORY check of
   the code; this gap predates the range.
2. After this audit, bump `rfd_audit` in `spec-tracker/maps/v1.toml` to `6cfd016a...`.

## Rule-by-rule classification

### Unchanged (the docs govern; the RFD is secondary context)

| # | Rule (agent side) | RFD (Preview) | Governing doc/schema at target | TCK coverage |
|---|---|---|---|---|
| 1 | An agent that advertises `sessionCapabilities.options` MUST implement `session/options` | :64 | SCO:475 (declarative); initialization.mdx:480-485; `$defs/SessionOptionsCapabilities` | ACP-OPTIONS-001 (CAPABILITY) |
| 2 | ...and MUST accept `configOptions` on every setup request it supports | :64, :168 | SCO:475 now lists all four methods, including `session/fork` (at base the list was new/load/resume only); session-setup.mdx:456 | ACP-OPTIONS-004/005/006 (new and fork; -006 also load/resume) |
| 3 | Unknown `sessionId` on `session/options` -> `-32002` | :87 (**MUST**) | SCO:508 (no keyword); error.mdx:71 -> :52 (**SHOULD**) | ACP-OPTIONS-003 requires an error and does not assert the code. See Discrepancies and decision 1 |
| 4 | With a `sessionId`, return what restore would return, with the same `cwd` rules | :87 | SCO:508 | Ledger (SCO:507 -> 508) |
| 5 | The response's `configOptions` follows the `NewSessionResponse` rules; v1 adds `modes` | :113, :167 | SCO:536; `$defs/SessionOptionsResponse` | ACP-OPTIONS-001 (schema validation) |
| 6 | `session/options` MUST NOT create a session, send `session/update`, or add a `session/list` entry, even when the agent starts its runtime | :115, :117 | SCO:538; `$defs/SessionOptionsRequest` description | ACP-OPTIONS-002 (cites SCO:537 -> 538) |
| 7 | MUST NOT resume a session, change an existing one, or write history | :115, :117 | SCO:538 | Ledger (SCO:537 -> 538) |
| 8 | SHOULD NOT connect to MCP servers | :115 | SCO:510 | ACP-OPTIONS-009 (ADVISORY; cites 507,509 -> 508,510) |
| 9 | Apply entries in list order, on top of the restored or fork configuration | :141, :145, :147 | SCO:562 | Ledger (SCO:559 -> 562) |
| 10 | SHOULD NOT send `config_option_update` for the entries | :151 | SCO:570 | ACP-OPTIONS-007 (567 -> 570) |
| 11 | SHOULD NOT send other `session/update`s caused by the entries before the new/fork response | :152 | SCO:571 | ACP-OPTIONS-008 (568 -> 571) |
| 12 | A schema-invalid entry MUST fail with `-32602` | :157 | SCO:566 | ACP-OPTIONS-004 (563 -> 566) |
| 13 | A duplicate `configId` MUST fail with `-32602` | :158 | SCO:567 | ACP-OPTIONS-005 (564 -> 567) |
| 14 | An unknown id, mismatched type, or disallowed or refused value MUST be ignored | :159 | SCO:568 | ACP-OPTIONS-006 (565 -> 568) |
| 15 | The setup response's `configOptions` MUST hold the actual values | :160 | SCO:569 | ACP-OPTIONS-011 (566 -> 569); ACP-OPTIONS-010 is INFORMATIONAL |
| 16 | `sessionId` omitted and `null` are equivalent and mean a new session | :84 | SCO:503-505; `$defs/SessionOptionsRequest/properties/sessionId` (`anyOf [SessionId, null]`) | **None** (no row, no ledger entry). The text is identical at base, so the gap predates the range. See Open questions |

Rule 17 (v1 entry `type` is optional and defaults to `id`; RFD:168, SCO:544) is unchanged too. The existing
probes exercise it, because they send entries without `type` (`test_initial_config.py:256-282`).

Line shifts are listed for convenience only. The `session-config-options` researcher owns citation
re-mapping. `session-setup.mdx:456` is unchanged.

Optional, not required: now that the RFD is Preview, rows could add it as secondary context, e.g.
`docs/rfds/session-options.mdx:157-160 (Preview RFD)` on ACP-OPTIONS-004..006/011. The contract
(`docs/requirements.md`, "Docs take precedence") does not require this when the docs state the rule. I
recommend leaving the rows as they are.

### Changed text: boolean gating names the real capability

- Old (base): RFD "Agents only return `type: "boolean"` options ... when the Client advertises
  `sessionCapabilities.configOptions.boolean`". Base SCO:535 and the base schema descriptions
  (`SessionOptionsResponse`, `InitialSessionConfigOption`) used the same nonexistent path, with no keyword.
- New (target): RFD:169: "Boolean options stay gated on `clientCapabilities.session.configOptions.boolean`.
  Agents **MUST NOT** return `type: "boolean"` options from `session/options` unless the Client advertised it."
  The governing docs say the same: SCO:536 "Agents **MUST NOT** return `type: "boolean"` options unless the
  Client advertised [`clientCapabilities.session.configOptions.boolean`]". So do the descriptions of
  `$defs/SessionOptionsResponse` and `$defs/InitialSessionConfigOption`. At the target there is no
  `sessionCapabilities.configOptions` string anywhere in `docs/protocol/v1`, `schema/v1` or `docs/rfds`.
- Impact: the tier does not change. ACP-CONFIG-003 stays MANDATORY on the general rule at SCO:207-209, which
  is unchanged, and SCO:536 is now an explicit MUST NOT as well. The stale "upstream discrepancy" sentences
  must go:
  - `src/tck/v1/requirements.py:843-845` (ACP-CONFIG-003 text; its citation `session-config-options.mdx:...,535` -> `536`);
  - `src/tck/v1/requirements.py:980-983` (ACP-OPTIONS-006 text, the parenthetical about the gate name);
  - `src/tck/v1/conformance/test_initial_config.py:14` (module docstring).
  This overlaps the `session-config-options` doc researcher's scope. It is listed here so it is not missed.
  Whoever makes the edit, it should be made only once.

### Removed: "omitted and `null` are equivalent to an empty list"

- Initial `configOptions`. Base RFD:123 said "Omitted and `null` are equivalent to an empty list", and so did
  the base schema descriptions on `NewSessionRequest`/`LoadSessionRequest`/`ResumeSessionRequest`/
  `ForkSessionRequest.configOptions`. Base SCO did not say it. The target RFD:123 says "If a Client includes
  `configOptions` in a session setup request, it **MUST** send an array of initial option values. A Client
  with no values to set can omit the field or send `[]`." SCO:542 and the four schema descriptions say the same.
- `session/options` `additionalDirectories`. Base RFD:83, base SCO (~:498) and the base schema said "Omitted
  and `null` are equivalent to an empty list". The target RFD:83 and SCO:497-501 say "If a Client includes
  this field, it **MUST** send an array of absolute paths. Omit the field or send `[]` ..."; the schema
  `$defs/SessionOptionsRequest/properties/additionalDirectories` matches.
- What it means: an agent-side receiver rule ("treat `null` as `[]`") became a client-side MUST. Client rules
  get no row and no ledger entry (`docs/requirements.md`, ledger "Agent-side only"). Nothing in the TCK
  depends on the old rule: no test sends `null` for either field, and v1 tests never send
  `additionalDirectories` on `session/options`. The TCK, as the client, already follows the new MUST.
- Ledger entry `x-deserialize-default-on-null` (`spec-tracker/maps/v1.toml:428-431`, citing `mcpServers`
  and `McpServerStdio.args`): not affected. Both fields still carry `"x-deserialize-default-on-null": true`
  at the target. The prose no longer blesses `null`, which makes that entry's reason stronger ("a TCK
  sending `null` would itself emit schema-invalid traffic"). No change, unless the owner of that entry
  decides to add these two fields to its citation, which is not needed.

### Client-only rules in the RFD (no row and no ledger entry by contract)

RFD:64 (do not call without the capability), :82-83 (`cwd` absolute, `additionalDirectories` an array of
absolute paths), :117 (do not poll), :123 (`configOptions` an array), :143 (send entries in option order;
reworded, still a client SHOULD), :169 (do not send boolean entries without the capability), :170 (send
`sessionId` only when the agent has load, resume or fork). Where the TCK breaks one on purpose, the row
already says so: ACP-OPTIONS-004 sends schema-invalid entries, and ACP-OPTIONS-003 probes only when
`sessionId` is allowed.

### Not applicable to v1

RFD:174-200 (v2 capability path, required `type`, unsupported value type -> `-32602`, `replayFrom`
ordering, multi-connection `config_option_update`, `availableCommands`). RFD:171-172 ("no initial mode
field"; "no `availableCommands` in the v1 response") states no agent obligation.

## Test impact

- No behaviour change to any test, fixture or CLI expectation is needed for this RFD.
- Text-only edits: ACP-CONFIG-003 and ACP-OPTIONS-006 descriptions, plus the docstring at
  `test_initial_config.py:14` (see "Changed text"). Citation line re-mapping of the ACP-OPTIONS rows and the
  SCO ledger entries is left to the doc researcher.
- The target schema adds `not: {type: "boolean"}` to the `value_id` branch of
  `$defs/InitialSessionConfigOption`. That makes `{"type":"boolean","value":"<string>"}` schema-invalid,
  which means `-32602` (rule 12) instead of "ignore". The current probes are not affected:
  ACP-OPTIONS-006's "string value for a boolean option" sends `{"configId": ..., "value": ...}` with no
  `type` (`test_initial_config.py:280-282`), which is still well-formed and so still ignored. ACP-OPTIONS-004's
  `{"configId":"x","value":42}` was invalid before and still is. The vendored schema
  `src/tck/v1/schema/schema.unstable.json` takes the new `not` with the re-vendor.

## Discrepancies

1. **Unknown `sessionId` code: MUST vs SHOULD.** RFD:87 (Preview) says "the Agent **MUST** return `-32002`".
   SCO:508 says "A session the Agent does not know gets `-32002`" (no keyword). error.mdx:71 says it "gets
   `-32002`, as for unknown sessions", and error.mdx:52 says "the Agent **SHOULD** respond with `-32002`".
   Per docs precedence the docs win, and ACP-OPTIONS-003 already reflects that. The RFD line is unchanged in
   range; only its stage changed.
2. The RFD's "MUST implement / MUST accept" (RFD:64) is declarative in SCO:475, which has no keyword.
   ACP-OPTIONS-001's text already says so. The tier is CAPABILITY either way.

## Open questions

- Coverage gap that predates the range: `session/options` with `"sessionId": null` must behave like no
  `sessionId` (a new session) per SCO:503-505 and the schema `anyOf [SessionId, null]`. No row and no ledger
  entry covers it. It is observable (the call succeeds and validates as `SessionOptionsResponse`), and sending
  it is legal client traffic. If wanted, it would be a CAPABILITY row gated on
  `agentCapabilities.sessionCapabilities.options`, or an extra probe in ACP-OPTIONS-001. This belongs with the
  `session-config-options` doc researcher or the orchestrator, not with the RFD.
- Also optional: no test checks that `configOptions: []` on `session/new` is accepted (SCO:542 "send `[]`
  when there are no values to set", read with SCO:475 "accept"). This was implied before the range as well.
