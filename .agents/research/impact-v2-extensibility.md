# Impact: v2 `docs/protocol/v2/draft/extensibility.mdx` (core, full audit), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, checkout HEAD),
base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`; acp-tck working tree on branch `spec-update-6cfd016`
(`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_extensibility.py`).
Reference SDKs not consulted (no rule here depends on behaviour the spec leaves implicit; the upstream intent
behind the one removal is stated in commit `ccbce156` and the spec repo's `AGENTS.md`).
**Confidence:** high. Every hunk is a one-for-one line replacement, so all line citations into this doc stay
valid; the one removal is backed by an explicit upstream commit message.

## Answer

All seven hunks are one-for-one line replacements (the table is 14 lines -> 14 lines), so **every line number in
the doc is unchanged** and `spec-impact --fix` should leave all citations into this doc as written.

Counts, over the 23 registry rows and 12 ledger entries that cite the doc, plus the doc's own rules:

| Category | Count | Items |
| --- | --- | --- |
| unchanged | 21 rows, 12 ledger entries | everything not listed below |
| citation-only change | 1 | `ACP-CLIENTCAP-202` (its `schema/v2/meta.unstable.json:29-39` range, not the extensibility cite) |
| changed text/tier/gate | 0 | one optional retier to decide: `ACP-META-001` (see D2) |
| removed | 1 | `ACP-META-202` |
| new | 1 | session-rewind gate (`ACP-CLIENTCAP-2xx`), likely also proposed by the initialization researcher |
| new deliberate non-requirement | 0 | |

Decisions for the user:

- **D1. Remove `ACP-META-202`.** Its sole basis, "Receivers treat any other value as omitted" (base `:77`), was
  removed on purpose. Upstream now says malformed-value handling is SDK leniency and not protocol behaviour.
  Recommend: delete it with no replacement row (see "Removed").
- **D2. `ACP-META-001` tier (optional).** `:100` went from "Clients may propagate" to "Clients **MAY**
  propagate". Recommend keeping it ADVISORY: no agent-side keyword was added. Raising it to CAPABILITY would rest
  only on RFC 2119 §5, which says implementations must interoperate with a peer that uses a MAY option.
- **D3. Add the session-rewind gate row** (new, CAPABILITY `capabilities.session`, mirroring
  `ACP-CLIENTCAP-008`). Check for a duplicate with the initialization-unit report, because
  `initialization.mdx:272-277` is the primary statement.

## Unchanged

Line numbers are identical at the target, and the cited sentences still say the same thing.

| Id | Tier / gate | Extensibility cite | Note |
| --- | --- | --- | --- |
| ACP-SUBAGENT-206 | CAPABILITY `inferred:subagents` | `:238-243` | Text unchanged. |
| ACP-STATE-203 | CAPABILITY `capabilities.session` | `:238-243` | |
| ACP-PROMPT-211 | CAPABILITY `capabilities.session` | `:65-68` | "the receiver **MUST** reject it with `-32602`" (`:65-66`), unchanged. |
| ACP-CLIENTCAP-008 | CAPABILITY `capabilities.session` | `:39` | Was lowercase "must not", now "Agents **MUST NOT** send `prompt_suggestions_update` without it" (`:39`). Already CAPABILITY, and the feature is still marked "(experimental)", so neither tier nor the row's "Unstable feature" text changes. |
| ACP-CLIENTCAP-203 | CAPABILITY `capabilities.session` | `:40` | Same keyword change: "Agents **MUST NOT** send `skill` command entries without it" (`:40`). The client half ("Clients **MUST NOT** send `skill` content blocks…") binds clients only. |
| ACP-JSONRPC-004 | MANDATORY | `:205-216` | Unchanged. |
| ACP-JSONRPC-005 | ADVISORY | `:205-216` | Unchanged. |
| ACP-AUTH-206 | MANDATORY | `:236-245` | Unchanged. |
| ACP-AUTH-008 | CAPABILITY `capabilities.auth.status` | `:238-243` | Unchanged. |
| ACP-ENUM-201 | CAPABILITY `capabilities.session` | `:238-243` | The `SESSION_UPDATE` set in `src/tck/v2/protocol.py` lacks the new `session_rewound` kind (see Test impact). |
| ACP-ENUM-203 | CAPABILITY `capabilities.session` | `:54-58,240,252` | Unchanged. |
| ACP-ENUM-204 | ADVISORY | `:245-248` | "receivers reject values outside them" (`:245`) still has no RFC keyword, so it stays ADVISORY. |
| ACP-EXT-001 | MANDATORY | `:168,177,190,234` | Unchanged. |
| ACP-META-001 | ADVISORY | `:75,77,100-105,107` | `:77` lost only the "Receivers treat any other value as omitted" sentence. The "object with string keys" definition the row needs is still there. `:100` keyword change: see D2. |
| ACP-META-203 | CAPABILITY `capabilities.session` | `:100-103,111-118` | `:100` "When present, their values **MUST** use the corresponding W3C format" is unchanged. `:111` adds `usage_update` and the experimental `cursor_update` to the upsert (patch) list. The test already skips `null` everywhere (`test_extensibility.py`, the META-203 test), so it needs no change. |
| ACP-META-204 | ADVISORY | `:105,262` | Unchanged. |
| ACP-EXT-002 | ADVISORY | `:234` | Unchanged. |
| ACP-EXT-202 | ADVISORY | `:256-264` | Unchanged (see the audit observation on its tier). |
| ACP-EXT-204 | MANDATORY | `:54-55,160` | Unchanged. The `initialization.mdx:156` part belongs to the initialization researcher. |
| ACP-EXT-203 | ADVISORY | `:168,234` | Unchanged. |
| ACP-SCHEMA-002 | ADVISORY | `:107,238-245` | Unchanged (see the audit observation on its tier). |

Ledger entries (`spec-tracker/maps/v2.toml:292-352`): all 12 are **unchanged** (same lines, same statements):

- `:16-19,26`: `:16` now reads "selects the baseline protocol" (was "the v2 protocol"). In `:26`, "may" became
  **MAY** twice. "Senders **MUST NOT** depend on feature-specific presentation, acknowledgement, or action" is
  unchanged, so the statement is still accurate.
- `:60-63,162`: `:162` dropped "or change their documented handling of malformed values". It still says "A
  malformed value for a known discriminator **MUST NOT** be treated as an unknown variant", and `:60-63` is
  unchanged. The statement holds.
- `:160,243`, `:105` (Deferred, MCP keys), `:105,262`, `:218,256,264`, `:252`, and the five metadata-patch
  entries citing `:154`/`:156`. The `:337` reason's pointer to `extensibility.mdx:116` is unchanged too.
- Ledger-reason check: none of the 12 reasons rests on a TCK choice. The `:105` entry is marked "Deferred" and
  names a real blocker: no prompt can force a tool call. One pre-existing nit, not caused by this range: the
  `:154` "Intermediaries **MUST** keep removals and clears" entry binds intermediaries. `docs/requirements.md`
  says to leave such rules out of the ledger, so it could be dropped in a later cleanup.

## Citation-only change

- **ACP-CLIENTCAP-202.** Its extensibility cite `:168,177` is unchanged. Its other cite,
  `schema/v2/meta.unstable.json:29-39 (agent->client method inventory)`, shifted: `meta.unstable.json` gained
  `quota/status` (agent methods) and `quota/status_update` (client methods). At the target, `clientMethods` is
  lines 31-39 and `protocolMethods` is lines 40-42, so the range becomes **`:31-42`**. `spec-impact --fix` remaps
  only `.mdx` lines, so this has to be fixed by hand. `CLIENT_METHODS` is loaded from the vendored
  `meta.unstable.json` (`src/tck/v2/protocol.py:321`), so it picks up `quota/status_update` when the schema is
  re-vendored. Optional: the schema root now carries `x-methods.client` with the same inventory. A citation could
  point there instead, but `tests/v2/test_registry.py` would have to accept non-`$defs` pointers.

## Removed

- **ACP-META-202** (ADVISORY): "A `session/prompt` whose `_meta` is not an object … is treated as if `_meta` were
  omitted".
  - Base `extensibility.mdx:77`: "`_meta` is an object with string keys (`{ [key: string]: unknown }`).
    Receivers treat any other value as omitted. …"
  - Target `:77`: "`_meta` is an object with string keys (`{ [key: string]: unknown }`). Except for
    [metadata patches](#metadata-patches), omitted and `null` are equivalent and mean no metadata. …"
  - No other v2 draft page or schema description states it at the target (`git grep "as omitted|any other value"`
    over `docs/protocol/v2/draft/` finds only the unrelated idempotency-key rule at `prompt-lifecycle.mdx:460`).
  - Intent: upstream commit `ccbce156` ("docs(unstable): remove malformed-value handling from the spec text"):
    "Tolerant deserialization (`DefaultOnError`, `VecSkipError`, and the `x-deserialize-*` schema markers) is SDK
    leniency … It is not protocol behavior and can change, so the spec pages and schema descriptions no longer say
    what a receiver does with a malformed value." The spec repo's `AGENTS.md:42,70` (target) adds: "Don't say what
    a receiver does with a malformed value ('is treated as omitted', …). Say what a conforming sender sends."
  - The schema still marks `PromptRequest._meta` with `x-deserialize-default-on-error: true`, as at the base.
    Upstream says to ignore that marker as SDK leniency (`AGENTS.md:42`).
  - **No replacement row recommended.** One reading would support a "`-32602` for a string `_meta`" row:
    `:162` "does not relax validation of known properties", plus `error.mdx` "Malformed parameters … get
    `-32602`" (no RFC keyword). Upstream's own `AGENTS.md:41` says the opposite. It tells authors to use
    `DefaultOnError` where "the fallback means less (no metadata …)", so reference agents accept a string `_meta`.
    A `-32602` row would turn intended SDK leniency into a FAIL. The receiver behaviour is now unspecified, which
    is not a rule, so it gets no ledger entry either.

## New

- **ACP-CLIENTCAP-2xx (provisional): session-rewind gate.**
  - Text: "The agent MUST NOT send a `session_rewound` session update, and MUST NOT advertise
    `capabilities.rewind` on a cursor (a `cursor_update`'s `capabilities.rewind` non-null), unless the client
    advertised `capabilities.session.rewind`. Omitting `session` or `rewind`, or setting either to `null`, is not
    advertising, and `session: {}` advertises nothing. Experimental feature: an agent that sends neither passes
    vacuously."
  - Tier: CAPABILITY, `capabilities.session`, same reasoning as `ACP-CLIENTCAP-008`. The rule is a docs MUST NOT
    that binds every agent, and the test needs the session surface. It is stated in the docs, so the RFD tier
    cap does not apply.
  - Citations:
    - `docs/protocol/v2/draft/initialization.mdx:272-277` (primary): "Agents **MUST NOT** send `session_rewound`
      without this capability, and **MUST NOT** advertise `capabilities.rewind` on a cursor without it."
    - `docs/protocol/v2/draft/extensibility.mdx:42`: "The Client advertises `session.rewind`. Agents **MUST NOT**
      send `session_rewound`, or advertise `capabilities.rewind` on a cursor, without it. No Agent capability is
      required."
    - `schema/v2/schema.unstable.json#/$defs/SessionRewindCapabilities`
    - `schema/v2/schema.unstable.json#/$defs/CursorRewindCapabilities`
    - `schema/v2/schema.unstable.json#/$defs/SessionRewound`
    - The RFD `rfds/session-rewind` is a **(Draft RFD)** (`docs/docs.json:221`, Draft group). Give it as context
      only.
  - How to observe: passively, like `ACP-CLIENTCAP-008`. Over a `session/new`, a prompt turn and a quiet period,
    on the default connection (`capabilities: {}`), one with `session.rewind: null` and one with `session: {}`,
    FAIL on any `session_rewound` update and on any `cursor_update` whose `capabilities.rewind` is non-null. The
    mock client never advertises `session.rewind` by default, so the rule is always in force. No new mock-client
    behaviour is needed.
  - Dedup: the initialization and prompt-lifecycle (cursors) researchers may propose the same row. Keep one row.
    Rule B: v1 has no rewind, so it is a `2xx` id.

## Doc rules with no row and no ledger entry (full-audit classification)

All are **unchanged** in substance and need no entry:

- `:25` "Callers **MUST** follow that feature's requirements. An omitted or `null` support marker means
  unsupported." This is a meta-rule. Its agent-as-caller instances are tested per feature (`ACP-CLIENTCAP-003`,
  `-008`, `-203`, and the new rewind row).
- `:33`, `:35`, `:40` (client half), `:41` (client half): these bind clients. `:41` changed from "A method that
  accepts a `cursorId` still needs its own capability" to "A method that also works without a `cursorId` still
  needs its own capability, such as `session.fork`". Still client-side.
- `:34` "Agents **MUST NOT** request other modes": covered by `ACP-CLIENTCAP-003` and the elicitation ledger
  entry (`v2.toml:442`). Elicitation unit.
- `:36`, `:38`, `:41` (receiver MAYs): client-side MAYs.
- `:37`: the "Markdown plans (experimental)" row was replaced by "Plans: … A `plan_update` replaces the whole
  plan with that ID, even if the new plan type is unknown". Client-side. It restates `agent-plan.mdx:166`
  (agent-plan unit, now that plan operations are stable).
- `:38` "Optional `usage` on an idle `state_update`, not on the prompt response": a sender-side shape. Any
  `usage` key on a `session/prompt` result is already caught by schema validation and `ACP-SCHEMA-002`. The
  prompt-lifecycle unit owns the end-turn token usage rules.
- `:44` "These rules apply to this protocol version only …" (was "These rules are specific to v2 …"):
  descriptive.
- `:260` "An Agent **MUST NOT** send `capabilities.session: { "_meta": ... }` unless it supports all seven
  baseline session methods": present at the base too. It is enforced transitively: any `capabilities.session`
  object turns on every `capabilities.session`-gated baseline row (header of `src/tck/v2/requirements.py:13-19`).
- `:118` "Clients **MUST NOT** merge nested objects", and the `:111-117` patch semantics: client-side.

**`x-methods`, `x-state`, `x-scope`:** the doc says nothing about them (`git grep` over `docs/protocol/v2/draft/`
finds no match). Its only related point is indirect: the method-name reservation (`:168`) is what
`ACP-CLIENTCAP-202` checks against the method inventory, which now also appears as the root `x-methods`. Upstream
`AGENTS.md:42` classes `x-deserialize-*` markers as SDK leniency, not protocol. That bears on
`src/tck/v2/validation.py` carve-out 5 (see Open questions).

## Test impact

- **ACP-META-202 removal:**
  - delete the row (`src/tck/v2/requirements.py` around `:5016`);
  - delete the test `test_non_object_meta_on_prompt_is_treated_as_omitted` and its mention in the module
    docstring (`src/tck/v2/conformance/test_extensibility.py:11,130-155`);
  - delete the id from `tests/v2/test_registry.py:321,376`.
  - A grep for `META-202` finds nothing in `tests/v2/cli/`, fixtures, `cross-check/run.sh`, `.github/`, `README.md`
    or `docs/`.
- **New rewind row:**
  - a test beside `ACP-CLIENTCAP-008` in `src/tck/v2/conformance/test_client_capabilities.py` /
    `test_prompt_suggestions.py`;
  - a non-conforming v2 fixture that sends `session_rewound` (and one with cursor `capabilities.rewind`);
  - CLI expectation id sets and the `test_registry.py` id lists.
  - `SESSION_UPDATE` in `src/tck/v2/protocol.py` (around `:80-109`) needs `session_rewound`. Without it, a stray
    update is also flagged by `ACP-ENUM-201`. That set is maintained by hand, so the re-vendor or prompt-lifecycle
    slice should add it.
- **ACP-CLIENTCAP-202:** citation line fix only. `CLIENT_METHODS` updates itself from the re-vendored
  `meta.unstable.json`.
- No other row, test or fixture changes for this doc.

## Discrepancies

- **Meta-patches RFD vs docs.** `rfds/v2/meta-patches.mdx:43-49` (Preview RFD) lists the patched upsert updates
  without `usage_update` and `cursor_update`. Docs `extensibility.mdx:111` include both, and the docs govern. The
  meta-patches researcher owns this.
- **Schema hint vs docs.** `PromptRequest._meta` (and every `_meta`) still carries
  `x-deserialize-default-on-error: true`, which encodes "malformed -> omitted". The doc no longer says that.
  Upstream explicitly says the marker is not protocol (`AGENTS.md:42`). Recorded, not a conflict to resolve.
- **Pre-existing, not caused by this range:** `ACP-SCHEMA-002` (`:107` "**MUST NOT** add any custom fields at
  the root") and `ACP-EXT-202` (`:264` "**MUST NOT** be added as properties directly") are ADVISORY although the
  doc says MUST NOT. A plausible reason: an unknown root key could be a newer ACP field the vendored schema lacks,
  so a FAIL could be a false positive. Neither row text states this. No change proposed.

## Open questions

- `src/tck/v2/validation.py` carve-out 5 honours `x-deserialize-default-on-null` ("use the default / treat as
  omitted") so that an agent-sent `null` for `AuthMethodTerminal.args`/`env` passes. Both are typed `array`
  without `null`, at base and target. Upstream now says `x-deserialize-*` markers are not protocol behaviour, so
  the carve-out tolerates a sender defect on a basis upstream has disowned. Whether to keep this deliberate
  leniency is a decision. Route to the authentication/validation owner.
- `SessionRewindCapabilities` (schema only) says "An Agent **SHOULD NOT** rewind a session on its own when the
  Client did not advertise it". This is not in the docs. Route to the initialization or prompt-lifecycle
  researcher. It is probably unobservable apart from the `session_rewound` MUST NOT above.
