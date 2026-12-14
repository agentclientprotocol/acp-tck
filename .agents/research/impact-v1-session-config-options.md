# Impact: v1 `docs/protocol/v1/draft/session-config-options.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol (spec) checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`,
base `3ea94133`, target `6cfd016a` (read with `git show`/`git diff`, checkout not modified); TCK registry
`src/tck/v1/requirements.py`, ledger `spec-tracker/maps/v1.toml`, tests `src/tck/v1/conformance/test_initial_config.py`,
`test_session_options.py`, `test_session_config.py`, fixtures `tests/fixtures/agents/v1/_base.py`. No SDK checkout was
needed: the one runtime question (how a `type: "boolean"` entry with a string value is handled) is settled by the spec
repo's own Rust schema model (commit `9f2340fb`, #2981).
**Confidence:** high. The hunks are small, every rule was re-read at the target, and schema, docs and Rust model agree.

## Answer

Mode: diff (whole doc read; hunks plus dependent rules classified). Rows: `ACP-CONFIG-001..003`, `ACP-OPTIONS-001..011`.
Ledger: the 8 `session-config-options.mdx` entries, plus `x-deserialize-default-on-null`.

| Category | Count | Items |
| --- | --- | --- |
| unchanged | 2 rows, 6 ledger | `ACP-CONFIG-001`, `ACP-CONFIG-002`; ledger `:236,238`, `:240`, `:248`, `:258-262`, `x-deserialize-default-on-null` (reason can optionally be tightened), and the speed entries keep their wording though speed is now stable |
| citation-only change | 9 rows, 4 ledger | `ACP-OPTIONS-001,002,003,005,007,008,009,010,011`; ledger `:507->:508`, `:537->:538`, `:559->:562`, `:572-581->:575-584` |
| changed text (no tier/gate change) | 3 rows | `ACP-CONFIG-003` (drop stale "upstream discrepancy"), `ACP-OPTIONS-006` (drop the same stale parenthetical), `ACP-OPTIONS-004` (optional new probe, **decision**) |
| removed | 0 | |
| new | 0 | |
| new deliberate non-requirement | 0 | (every new sentence in the hunks binds the client) |

**Confirmed:** the `ACP-CONFIG-003` "upstream discrepancy" is fixed upstream. At the target, `session-config-options.mdx:536`
names `clientCapabilities.session.configOptions.boolean` with a **MUST NOT**, and `git grep sessionCapabilities.configOptions`
finds 0 hits in the v1 docs and schema at `6cfd016a` (3 at `3ea94133`). Upstream fix: `e2224625` "fix session options
capability path and RFD anchor" (#3085). The same stale claim appears in `ACP-OPTIONS-006`'s text and in the
`test_initial_config.py` module docstring.

**Decisions for the user:**
1. `ACP-OPTIONS-004`: add a third probe, `[{"configId": "x", "type": "boolean", "value": "x"}]`, expecting `-32602`. Send it
   on a connection that advertises `clientCapabilities.session.configOptions.boolean`. At the base this entry was
   schema-valid (it matched the `value_id` variant), and the Rust model deliberately accepted it as a value id. So the
   docs' "a `value` that does not match its `type`" rule had no unambiguous probe. At the target the schema's new
   `not {type: const "boolean"}` clause and the Rust model both reject it. Tier stays `CAPABILITY`. Recommended.
2. No retiers. The only sentence that gained a keyword on the agent side, `:536`, is already enforced as `MANDATORY` by
   `ACP-CONFIG-003`, through the unconditional MUST NOT at `:207-209`.

## Classification

### Unchanged

| Id / entry | Citation (unchanged lines) | Note |
| --- | --- | --- |
| `ACP-CONFIG-001` | `:118-130,258` | Lines before `:293` did not move (the `:296` hunk is 3 lines for 3 lines). The schema pointers `SessionConfigOption`, `SessionConfigSelect` and `SessionConfigBoolean` are byte-identical at the target. It was flagged only through `SessionConfigOptionCategory`'s `$ref` closure (the speed description lost its UNSTABLE banner). |
| `ACP-CONFIG-002` | `:317,386-390` | `SetSessionConfigOptionRequest` gained the `not boolean` clause on its `value_id` variant. The test sends `type: "boolean"` only with a bool (`test_session_config.py:198-203`), so its request stays valid. `SetSessionConfigOptionResponse` is unchanged. |
| ledger `:236,238` (speed: `true` is faster; select values slowest to fastest) | `:236,238` | Speed is stable at the target: the "(unstable)" marker was removed from the table row `:227` and the heading `:234`, the speed-config-category RFD is Draft -> **Completed**, and the schema's `SessionConfigOptionCategory` `speed` variant lost its UNSTABLE banner. The statement never said "unstable", and the "not observable" reason still holds. |
| ledger `:240` (no `speed` for model/thought/mode) | `:240` | Same. |
| ledger `:258-262` | `:258-262` | |
| ledger `:248` | `:248` | |
| ledger `x-deserialize-default-on-null` | schema pointers into `NewSessionRequest`/`McpServerStdio` (not this doc) | The marker is still on every field that had it at the base, including `SessionOptionsRequest.additionalDirectories` and all four `*.configOptions` (checked in both schemas). The doc and schema prose "Omitted and `null` are equivalent" for these fields became a **client MUST**: "If a Client includes this field, it **MUST** send an array ..." (`:499`, `:542`). The reason ("a TCK sending `null` would itself emit schema-invalid traffic") is strengthened, and it rests on the protocol, not on a TCK choice. Optional wording: add "and the docs require clients that include the field to send an array (`session-config-options.mdx:499,542`)". |

### Citation-only changes (target line numbers at `6cfd016a`)

| Id / entry | Old | New | Anchor / note |
| --- | --- | --- | --- |
| `ACP-OPTIONS-001` | `:475,479-500,511-535` | `:475,479-501,512-536` | `#options-before-a-session-exists-unstable`, `#querying-options`. `initialization.mdx:424-429 -> :480-485` (initialization unit). `:475` now lists `session/fork` among the setup methods. That is not a change for this row. |
| `ACP-OPTIONS-002` | `:537` | `:538` | text identical |
| `ACP-OPTIONS-003` | `:507` | `:508` | The docs already named `session/fork` at the base. The schema description `SessionOptionsRequest.sessionId` now also adds `session/fork` (`sessionCapabilities.fork`), which matches the row text. |
| `ACP-OPTIONS-009` | `:507,509` | `:508,510` | |
| `ACP-OPTIONS-005` | `:475,541,564` | `:475,542,567` | `:567` "Two entries with the same `configId` **MUST** fail the request with `-32602`." is unchanged. |
| `ACP-OPTIONS-007` | `:567` | `:570` | |
| `ACP-OPTIONS-008` | `:541,568` | `:542,571` | |
| `ACP-OPTIONS-010` | `:559,561,565-566` | `:562,564,568-569` | |
| `ACP-OPTIONS-011` | `:566` | `:569` | |
| ledger "With a `sessionId`, `session/options` returns what load/resume would return" | `:507` | `:508` | |
| ledger "`session/options` MUST NOT resume ... writes nothing to history" | `:537` | `:538` | |
| ledger "agent applies initial entries in list order ..." | `:559` | `:562` | The hunk touched only the client SHOULD in this paragraph (old: "in the order the Agent listed the options in the `session/options` response"; new: "in the order the Agent lists the options in `configOptions`, whether they read it from the `session/options` response or from an earlier setup response"). The agent-side sentences the entry restates are verbatim. The reason still holds. |
| ledger "transition: send both mode option and `modes`, keep in sync" | `:572-581` | `:575-584` | |

`docs/protocol/v1/draft/session-setup.mdx:456` (cited by `ACP-OPTIONS-004..008,011`) does not move at the target. Its
line 456 is still the "Agents that advertise `sessionCapabilities.options` accept a `configOptions` list ..." paragraph.
The session-setup unit owns it.

### Changed text (tier and gate unchanged)

**`ACP-CONFIG-003`** (`MANDATORY`, no gate)
- Old: "Agents only return `type: \"boolean\"` options when the Client advertises `sessionCapabilities.configOptions.boolean`."
  (base `:535`, no keyword, a path that does not exist).
- New `:536`: "Agents **MUST NOT** return `type: \"boolean\"` options unless the Client advertised
  [`clientCapabilities.session.configOptions.boolean`](#boolean-config-options)." The `SessionOptionsResponse` description now
  reads "Agents MUST NOT return `type: \"boolean\"` options unless the Client advertised
  `clientCapabilities.session.configOptions.boolean`."
- Change: delete the closing sentence "Upstream discrepancy: the `session/options` docs and schema descriptions name the
  gate `sessionCapabilities.configOptions.boolean`, which does not exist; the client capability that gates it is
  `clientCapabilities.session.configOptions.boolean`." Citation: `session-config-options.mdx:207-209,536` (was `:535`), and
  `initialization.mdx:188-197` (was `:189-198`, initialization unit). The schema pointers are unchanged. The tier stays
  `MANDATORY` because the docs state it twice (`:207-209` and now `:536`).

**`ACP-OPTIONS-006`** (`CAPABILITY`, `agentCapabilities.sessionCapabilities.options`)
- Delete the parenthetical "(the docs and schema descriptions name the gate `sessionCapabilities.configOptions.boolean`, a
  path that does not exist; the real one is the client capability)". The client gate is now explicit at `:544` ("Clients
  **MUST NOT** send `type: \"boolean\"` entries unless they advertised `clientCapabilities.session.configOptions.boolean`")
  and in the `InitialSessionConfigOption` description.
- Citation `:475,541,565-566` becomes `:475,544,568-569`. The base `:541` paragraph is split into `:542` (the array rule)
  and `:544` (entry shape, `type` defaults to `id`, boolean gate).
- The probes are still valid at the target:
  - `{"configId": <select>, "type": "boolean", "value": true}` matches the boolean variant, so it is schema-valid and
    has a type mismatch, so the agent MUST ignore it.
  - `{"configId": <boolean>, "value": "acp-tck-not-a-value"}` has no `type`, so it matches `value_id` and the new `not`
    clause does not apply (it requires `type` to be present). It is schema-valid and has a type mismatch, so the agent
    MUST ignore it.

  `:568`: "An entry whose `configId` is unknown, whose `type` does not match the option's type, or whose value is not
  allowed when it is applied **MUST** be ignored."

**`ACP-OPTIONS-004`** (`CAPABILITY`, `agentCapabilities.sessionCapabilities.options`): **decision**
- The rule is unchanged, `:566`: "An entry that does not match the schema, such as a missing `configId` or a `value` that
  does not match its `type`, **MUST** fail the request with `-32602`."
- What changed is the schema. `InitialSessionConfigOption.anyOf[1]` (`value_id`) gained
  `"not": {"properties": {"type": {"const": "boolean"}}, "required": ["type"]}`. Commit `9f2340fb` (#2981) did the same to
  `SetSessionConfigOptionRequest` and to the Rust model: `agent-client-protocol-schema/src/v1/agent.rs`,
  `deserialize_config_value_id_fallback` returns "expected a boolean config value" when `type == "boolean"`. Its tests
  now assert that `{"configId": "fast", "type": "boolean", "value": "false"}` in `NewSessionRequest.configOptions` is an
  error. At the base the same Rust test asserted that `{"type":"boolean","value":"not a bool"}` *succeeds* as a value id.
- Proposal: add the probe `("a boolean entry with a string value", [{"configId": "x", "type": "boolean", "value": "x"}])`
  on `session/new`, and on `session/fork` when it is probed. Send it on a connection advertising
  `clientCapabilities.session.configOptions.boolean`, so the only client rule the probe breaks is the deliberate
  schema one. Row text: add it to the probe list. Citation: `:475,542-544,566`, plus the existing schema pointers. Tier
  and gate unchanged.
- Rejected alternative: keep the row as is. It is still correct, just narrower than the rule.

### Removed / new / new non-requirements

None. Every new or retiered sentence in the hunks binds the client. The ledger is agent-side only, so they get no entry:
- `:296-298`: `value` **MUST** be a listed value or a boolean.
- `:499`: `additionalDirectories`, if included, **MUST** be an array of absolute paths.
- `:542`: `configOptions`, if included, **MUST** be an array.
- `:544`: **MUST NOT** send boolean entries without the capability.
- `:562`: SHOULD send entries in `configOptions` order.

The "removed malformed-value text" sweep (`ccbce156`, `f3bc3b3f`) touched nothing in this doc. The only "malformed"
wording near this doc is in the four `*Request.configOptions` schema descriptions: "Malformed entries and duplicate
`configId` values fail the request with `-32602`" became "The Agent returns `-32602` (Invalid params) for a malformed
entry or a duplicate `configId`". Neither version has a keyword. The docs MUSTs at `:566-567` govern, and the rows
already take their tier from them.

## Test impact

- `src/tck/v1/requirements.py`: change the `ACP-CONFIG-003` and `ACP-OPTIONS-006` texts and remap the citations listed
  above (`spec-impact --fix` handles the line-only ones; `:535`, `:541` and `:559` sit inside hunks and need hand
  review).
- `src/tck/v1/conformance/test_initial_config.py:12-15`: the module docstring repeats the stale gate-path claim. Reword it
  to "on a connection that advertises `clientCapabilities.session.configOptions.boolean` (`session-config-options.mdx:544`)".
- If decision 1 is accepted:
  - `test_malformed_initial_entries_fail_with_invalid_params` gets a third probe, run on a `_BOOLEAN_CLIENT` connection.
    Either the whole test moves to that connection, or a second `connected_agent` block is added. Setup targets have to
    be recomputed on that connection.
  - Fixtures: the conforming base already rejects it (`tests/fixtures/agents/v1/_base.py:396-401`: a `type == "boolean"`
    entry must have a bool value, else `-32602`). `options_accepts_malformed.py` and `options_fork_accepts_malformed.py`
    (`_validate_initial_config = False`) already fail it. No CLI id-set changes.
- Vendored schema refresh (re-vendor slice) brings the `not` clause in. Any TCK-sent `session/set_config_option` or
  initial entry with `type: "boolean"` and a non-bool value would now be schema-invalid outgoing traffic. A grep found
  none outside the intended malformed probes.
- `tests/v1/cli/_expectations.py`: no change expected.

## Discrepancies

- None remaining at the target. The base had two, and both are fixed:
  - The wrong gate path `sessionCapabilities.configOptions.boolean`, fixed by #3085.
  - Docs `:563` (base) "a `value` that does not match its `type` MUST fail" against a schema/Rust model that accepted
    `type: "boolean"` with a string as a value id, fixed by #2981.
- The `session-options` RFD (**Preview RFD**) is secondary context only; another researcher owns it.
  `docs/rfds/session-options.mdx:238` ("Malformed values still fail with `-32602` ...") agrees with the docs.

## Open questions

- Not this unit, for the error unit: `session/set_config_option` with `{"type": "boolean", "value": "<string>"}` is now
  schema-invalid too. The only agent-side text for it is `error.mdx:47` ("Malformed parameters ... get `-32602`", no
  keyword). `ACP-ERROR-007` (ADVISORY) could gain this probe. Its tier would be ADVISORY on the ERROR-007 precedent.
- Cross-check: if decision 1 is accepted, whether the pinned Rust SDK (`v5.3.0`) agents advertise
  `sessionCapabilities.options`, and whether their schema crate includes #2981 (first in `schema-v1.35.0`), decides
  whether the new probe moves their `ACP-OPTIONS-004` outcome. Re-observe in the cross-check refresh; do not predict.
