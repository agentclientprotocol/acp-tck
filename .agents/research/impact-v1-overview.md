# Impact: v1 `docs/protocol/v1/draft/overview.mdx` (core doc), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, = checkout HEAD) vs `3ea94133bb4e7cfdb1105df75660ff83e66acf62` (base); acp-tck @ `e44fea0` (`src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`, tests/fixtures). Reference SDKs not consulted: no requirement here depends on behaviour the spec leaves implicit beyond what existing rows already cite.
**Confidence:** high. The doc's diff is small and additive. Every registry and ledger citation of it was checked against the target text.

## Answer

Counts for the requirements attributed to `overview.mdx` (6 registry rows, 1 ledger entry):

| Category | Count | Ids |
|---|---|---|
| unchanged | 0 | (none: every citation shifts lines) |
| citation-only change | 6 rows + 1 ledger | ACP-JSONRPC-002, ACP-JSONRPC-003, ACP-JSONRPC-005, ACP-PROMPT-004, ACP-PLAN-003, ACP-EXT-001; ledger `ToolCallLocation.line` 1-based |
| changed text / tier / gate | 0 | |
| removed | 0 | |
| new | 0 | |
| new deliberate non-requirement | 0 | |

I also re-checked the dependents that rest on this doc's JSON-RPC, schema and extensibility model without citing it: ACP-JSONRPC-001, -004, -006, -007, ACP-SCHEMA-001, -002, ACP-EXT-002. None of them changes because of `overview.mdx`. Some do change because of other docs, which other researchers own (see Cross-references).

Decisions for the user:

1. **RFC 2119 / RFC 8174 paragraph (new, line 8).** It confirms how the TCK already reads tiers, so I propose no retier. Proposal: add one sentence to `docs/requirements.md` § Tiers. It should say three things:
   - Tiers come from keywords only when they are in all capitals.
   - The rule covers schema descriptions too, not only the protocol pages.
   - A statement with no keyword is tiered case by case, as the registry already does.

   See Details §1.
2. **Optional:** cite `overview.mdx:12-14` on ACP-JSONRPC-001 too. Today that MANDATORY row cites only the Rust model. Details §2 explains why it matters once the paragraph exists.

## Citation-only changes

Line remap base -> target. The sections and their wording are byte-identical apart from the shift (+2 lines from the RFC paragraph, +74 lines from the method lists added above).

| Id / entry | Old citation | New citation (target) | Deciding text (unchanged) |
|---|---|---|---|
| ACP-JSONRPC-002 (MANDATORY) | `overview.mdx:238-242` | `overview.mdx:314-318` (`#error-handling`) | "All methods follow standard JSON-RPC 2.0 error handling: Successful responses include a `result` field; Errors include an `error` object with `code` and `message`; Notifications never receive responses (success or error)" |
| ACP-JSONRPC-003 (MANDATORY) | `overview.mdx:242` | `overview.mdx:318` (`#error-handling`) | "Notifications never receive responses (success or error)" |
| ACP-JSONRPC-005 (ADVISORY) | `overview.mdx:238-242` | `overview.mdx:314-318` | as above |
| ACP-PROMPT-004 (MANDATORY) | `overview.mdx:233` | `overview.mdx:309` (`#argument-requirements`) | "All file paths in the protocol **MUST** be absolute." |
| ACP-PLAN-003 (MANDATORY) | `overview.mdx:233` | `overview.mdx:309` | as above |
| ACP-EXT-001 (MANDATORY) | `overview.mdx:10-12` | `overview.mdx:12-14` (`#communication-model`) | "The protocol follows the JSON-RPC 2.0 specification ... Methods are request-response pairs that expect a result or error." |
| Ledger `[[not_requirement]]` "`ToolCallLocation.line` is a 1-based line number." (`spec-tracker/maps/v1.toml:384-387`) | `overview.mdx:234` | `overview.mdx:310` | "Line numbers are 1-based" (still no keyword). The entry's reason ("carries no RFC 2119 keyword") is now explicitly backed by `overview.mdx:8`. |

Not part of this unit: other parts of these rows' citations (e.g. `error.mdx`, `extensibility.mdx`, `tool-calls.mdx`, `session-list.mdx`, `agent-plan.mdx`, `docs/rfds/plan-operations.mdx`, which moved Preview -> Completed) belong to those docs' researchers.

## Hunks reviewed with no requirement impact

| Hunk (target lines) | Change | Impact |
|---|---|---|
| 8 | New RFC 2119/8174 paragraph | Interpretive. See Details §1. No row changes tier. |
| 57-58 | Punctuation in the `initialize` link | none |
| 94-126 | `session/list`, `session/resume`, `session/close`, `session/delete` listed as optional Agent methods, each "requires `agentCapabilities.sessionCapabilities.<x>` capability" | Restates gates the registry already uses (`sessionCapabilities.list`/`resume`/`close`/`delete`). The rules are owned by `session-list.mdx`, `session-setup.mdx` and `session-delete.mdx`. |
| 137-144 | `auth/status` listed, "requires `agentCapabilities.auth.status`" | Matches the existing `agentCapabilities.auth.status` gate. Owned by `authentication.mdx`. |
| 154-162 | `session/set_config_option` listed, no capability | Matches `inferred:configOptions`. Owned by `session-config-options.mdx`. |
| 164-170 | `session/set_title` listed, "requires `agentCapabilities.sessionCapabilities.title`" | The v1 registry has no title rows. The new `session-titles.mdx` researcher owns this; the gate path to use is `agentCapabilities.sessionCapabilities.title`. |
| 274-281 | `auth/status_update` listed as a Client notification (Agent -> Client, no response) | Owned by `authentication.mdx` `#status-updates`. |
| 295-303 | `session/update` list adds config-option, session-info and usage updates. "Subagent sessions" loses "(unstable)". Adds "[Session rewinds](/rfds/session-rewind) (unstable)" | Navigation only. Subagent stabilization belongs to `subagents.mdx`. Session rewind is a **Draft RFD** (`docs/docs.json` group Draft at target), so it is not tracked; the new-surface researcher covers it. |

The unit note expected "new retry/unstable-method tables". **They do not exist** in `overview.mdx` at the target. I also found no added "retr..." line anywhere in the v1 `docs/protocol/v1/draft` diff. The only Draft-RFD reference in this doc is the `session-rewind` link at line 303. `quota/status` is not mentioned here.

## Details

### 1. RFC 2119 paragraph (`overview.mdx:8`)

> The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **NOT RECOMMENDED**, **MAY**, and **OPTIONAL** in the protocol pages and schema descriptions are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals, as shown here.

What it changes for tiering:

- **Lowercase must/should/may are not keywords.** This is the RFC 8174 rule, now written down. Where a base doc used lowercase and the target capitalizes it (the `fc697836` sweep, e.g. `extensibility.mdx:84` "should" -> **SHOULD**, `error.mdx:49` "recommended" -> **RECOMMENDED**), the per-doc researcher re-derives the tier.
  - In this unit's dependents, ACP-JSONRPC-004 and ACP-EXT-001 already treated `extensibility.mdx:84` as a "should" (ADVISORY for the `-32601` code). The capitalization confirms that, so the tier is unchanged.
  - The row texts say `"should"` in quotes. They could read **SHOULD**, but that is cosmetic and belongs to the extensibility researcher.
- **Schema descriptions are explicitly in scope.** A capitalized MUST in a `$defs` `description` is now as normative as one in the docs. Example: `SessionRewound` at the target says "The Agent MUST send this update for every rewind ...". The TCK already treats the draft schema as a primary source (`docs/requirements.md` § Citations), so nothing changes. It does mean schema-description MUSTs are not "weaker than docs".
- **Keyword-less declaratives are not demoted.** RFC 8174 only says lowercase words carry their ordinary meaning. It does not make declarative definitions non-normative.
  - The registry already tiers such statements case by case, and the paragraph agrees with all of them:
    - ADVISORY: ACP-ERROR-007, ACP-SUBAGENT-020, ACP-SUBAGENT-013.
    - CAPABILITY via opt-in: ACP-OPTIONS-001.
    - MANDATORY via capability definition: ACP-CLIENTCAP-007.
  - The ledger also uses "no RFC 2119 keyword" as a reason (`v1.toml:387`, `:392`).
  - So no retier is needed. The proposed `docs/requirements.md` sentence would only make this convention explicit, so future updates do not misread the paragraph as "keyword-less ⇒ not a requirement".

### 2. MANDATORY rows resting on keyword-less overview text

Three MANDATORY rows cite only keyword-less overview sentences from this doc:

- ACP-JSONRPC-002: `:314-318`.
- ACP-JSONRPC-003: `:318`.
- ACP-EXT-001: `:12-14`. It also cites `extensibility.mdx:69` **MUST**.

They stay MANDATORY because `overview.mdx:12` incorporates JSON-RPC 2.0 ("The protocol follows the JSON-RPC 2.0 specification"), whose own capitalized keywords bind:

- "The Server MUST NOT reply to a Notification" (JSON-RPC 2.0 §4.1).
- Response `result`/`error`: "REQUIRED ... MUST NOT exist ..." (§5).
- `id` "MUST be the same as the value of the id member in the Request Object" (§5).

(These JSON-RPC 2.0 quotes are from the public spec, not from a checkout. The wording is well known, but it was not checked against a pinned copy here.)

ACP-JSONRPC-001 (id echo, MANDATORY) cites only `agent-client-protocol-schema/src/v1/rpc.rs:11-13`. Adding `docs/protocol/v1/draft/overview.mdx:12-14` would give it a docs citation for the same incorporation. This is optional; the tier is unchanged either way.

### 3. Dependents re-checked (escalated core-doc review)

| Id | Overview dependency | Result |
|---|---|---|
| ACP-JSONRPC-001 | JSON-RPC model (`:12-14`) | unchanged (optional citation, §2) |
| ACP-JSONRPC-004 | Error-handling model. Code rule from `error.mdx:43` / `extensibility.mdx:84` | unchanged here. `extensibility.mdx:84` is now **SHOULD** (extensibility researcher). |
| ACP-JSONRPC-006, -007 | Notification model | unchanged here (`cancellation.mdx`, not in this unit) |
| ACP-SCHEMA-001 | Message validity against the schema | unchanged here. The re-vendored schema adds `session_rewound` to `SessionUpdate` (and other unstable `$defs`). A conforming agent's new updates validate after re-vendor. |
| ACP-SCHEMA-002 | Extensibility summary (`:326-334`, unchanged) | unchanged here |
| ACP-EXT-002 | Extensibility summary | unchanged here |
| ACP-PROMPT-004 | `:309` absolute paths | No new agent-emitted file-path field in the target v1 schema: the only new path-like property in a new `$def` is `QuotaPool.uri`, which is not a file path. Coverage list unchanged. |

`## Conventions` (`:324`, camelCase/snake_case) is unchanged, keyword-less, and enforced in practice by schema validation (ACP-SCHEMA-001). It needs no row and no ledger entry. `## Message flow` (`:19-45`) is "a typical flow" and non-normative. It is unchanged.

## Test impact

- `src/tck/v1/requirements.py`: remap the overview citations in ACP-JSONRPC-002 (`:59`), -003 (`:84`), -005 (`:111`), ACP-PROMPT-004 (`:337`), ACP-PLAN-003 (`:1949`), ACP-EXT-001 (`:2158`) as in the table above. No tier, gate or text change from this doc.
- `spec-tracker/maps/v1.toml:385`: `overview.mdx:234` -> `overview.mdx:310`.
- Docstring line references to `overview.mdx:242` -> `overview.mdx:318`:
  - `src/tck/v1/conformance/test_jsonrpc.py:182`
  - `tests/fixtures/agents/v1/answers_mcp_notification.py:6`
  - `tests/fixtures/agents/v1/answers_malformed_mcp_notification.py:7`
- `spec-tracker/maps/v1.toml:49-55` (core_doc entry): the reason text is still accurate, no change.
- No CLI expectation or fixture id-set changes come from this doc.
- If decision 1 is taken, update `docs/requirements.md` § Tiers (one sentence).

## Discrepancies

None between docs, schema and registry for this doc. The overview's capability notes for the newly listed methods match the gate paths the v1 registry already uses. The exception is `sessionCapabilities.title`, which has no rows yet; that gap belongs to the session-titles researcher.

## Open questions

- ACP-JSONRPC-004 and ACP-EXT-001 row texts quote `"should"` in lowercase, while `extensibility.mdx:84` now says **SHOULD**. This is cosmetic and goes to the extensibility researcher.
- The "Unstable feature" prose in subagent-related rows (ACP-CLIENTCAP-001, -007, ACP-SUBAGENT-001, -006, -015, -016, -020) should be re-checked. The overview drops "(unstable)" for subagent sessions, but the subagents/prompt-turn researcher owns the actual stabilization.
- The `session/rewind` and `session_rewound` surface (Draft RFD, `overview.mdx:303`) goes to the new-surface researcher.
