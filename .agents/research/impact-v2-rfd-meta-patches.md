# Impact: v2 tracked RFD `docs/rfds/v2/meta-patches.mdx` (full audit), 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target, checkout HEAD;
base `3ea94133bb4e7cfdb1105df75660ff83e66acf62`); acp-tck working tree on `spec-update-6cfd016`
(`src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml`, `src/tck/v2/conformance/test_extensibility.py`,
`docs/requirements.md`); `.agents/research/impact-v2-extensibility.md` for the related doc audit.
Reference SDKs not consulted: every rule the RFD states is restated in the v2 docs, and none depends on runtime
behaviour the spec leaves implicit.
**Confidence:** high. The RFD is short, every agent-side rule maps one-to-one onto `extensibility.mdx:109-156`
(or `session-setup.mdx:329-334`), and nothing in the TCK cites the RFD.

## Answer

- **Stage.** Preview at the target: `docs/docs.json:243` is inside the `Preview > v2` group (`"group": "Preview"`
  then `"group": "v2"`). The only diff in range is the revision-history line
  `rfds/v2/meta-patches.mdx:173` "2026-11-20: Moved to Preview with the other v2 RFDs." (commit `2d9c2c26`).
- **No v2 row or ledger entry cites this RFD.** A grep for `meta-patches`/`meta_patches` over `src/`,
  `spec-tracker/`, `docs/`, `README.md` and `tests/` finds nothing (hits only under `.agents/`). So there is
  **no `(Preview RFD)` stage label to refresh**.
- **Every rule the RFD places on agents is stated in the v2 draft docs.** Docs take precedence, so the tier cap
  never applies, and each rule is already covered by an existing ledger entry (or binds clients, intermediaries or
  adapters and needs no entry). No row changes.

| Category | Count | Items |
| --- | --- | --- |
| unchanged | 6 agent-side rules (5 ledger entries + 1 row note) | see "Unchanged" |
| citation-only change | 0 | |
| changed text/tier/gate | 0 | |
| removed | 0 | |
| new row | 0 | |
| new deliberate non-requirement | 0 required; 1 optional (pre-existing docs gap, see O1) | `params._meta` placement rule |

Decisions for the user: **none required.** One optional item: O1, a ledger entry for the docs sentence "Put data
about a single notification ... in the `session/update` notification's `params._meta`"
(`extensibility.mdx:156`). That gap predates this range and belongs to the extensibility unit. One discrepancy to
record, not to act on: D1, the RFD's patch list omits `usage_update` and `cursor_update`.

## Rule-by-rule audit of the RFD

The "Who it binds" column follows `docs/requirements.md:151-152`: only agent-side rules go in rows or the
ledger.

| RFD rule (target lines) | Who it binds | Docs statement (governs) | TCK coverage | Classification |
| --- | --- | --- | --- | --- |
| Patch semantics: omitted = unchanged, `null` = clear, object patches by top-level key, `{}` is a no-op, key `null` = remove, other values replace whole, "Clients **MUST NOT** merge nested objects", nested `null` is data (`:31-36`) | Client (receiver/storage) | `extensibility.mdx:111-118` | None needed (client-side). `ACP-META-203` relies on it to skip `null` values (`requirements.py:5039`, cite `:111-118`) | unchanged; nothing |
| A key set to `null` never holds stored data, even on the first update; empty stored metadata = none (`:37-38`) | Client | `extensibility.mdx:152` | None needed | unchanged; nothing |
| Patch scope list (`:42-49`) | Defines which agent-sent updates are patches | `extensibility.mdx:111` (superset, see D1); schema `_meta` descriptions on each upsert type | `ACP-META-203` (indirectly) | unchanged; discrepancy D1 |
| Non-patch `_meta` keeps its meaning (`:51`, FAQ `:163-169`: `plan_update` and `params._meta` are not patches) | Definition | `extensibility.mdx:156` ("Other `_meta` fields are not patches, including the `_meta` of `plan_update`"); `schema.unstable.json#/$defs/PlanUpdate/properties/_meta` ("Omitted and `null` are equivalent") | None needed | unchanged; nothing |
| "Data about a single notification rather than the entity belongs in the `session/update` notification's `params._meta`" (`:51`; FAQ `:169`) | Agent (sender), no RFC keyword | `extensibility.mdx:156` "Put data about a single notification, rather than the entity, in the `session/update` notification's `params._meta`." | **None** (no row, no ledger entry) | unchanged in range; pre-existing gap, see O1 |
| Replay applies patches as live delivery does, never resets; an update replacing another field leaves unmentioned keys (`:89`) | Client (applies) / Agent (replays) | `extensibility.mdx:154`; `session-setup.mdx:329-332` | Ledger `v2.toml:339-342` and `v2.toml:487-490` | unchanged |
| "Replaying the original updates in order reproduces the stored metadata, provided their removals are kept" (`:90`) | Descriptive | Implied by `extensibility.mdx:154` | None needed | unchanged; nothing |
| To resend current metadata the Agent removes stale keys (key `null`s, or `_meta: null` then the object) (`:91`; FAQ `:151-153`) | Agent, no RFC keyword | `extensibility.mdx:154`; `session-setup.mdx:332-334` | Ledger `v2.toml:329-332`, `v2.toml:487-490` | unchanged |
| Empty current metadata: send `_meta: null`, not `{}` (`:92`) | Agent, no RFC keyword | `extensibility.mdx:154` "Send `_meta: null`, not `{}`, when the current metadata is empty." | Ledger `v2.toml:334-337` | unchanged |
| When the Client is known to hold no metadata, the current object alone is enough (`:93`) | Permission to the agent | Not stated separately in the docs. It follows from `:154`, which limits stale-key removal to entities "the Client may already hold" | None needed: a permission, not a rule (`docs/requirements.md:152`, pure MAYs are left out) | nothing |
| "Intermediaries that combine updates **MUST** keep removals and clears" (`:94`) | Intermediary | `extensibility.mdx:154` (same MUST) | Ledger `v2.toml:344-347` | unchanged. Pre-existing nit, already raised by the extensibility researcher: `docs/requirements.md:152` says intermediary rules stay out of the ledger, so the entry could be dropped in a later cleanup. Not caused by this range |
| Conformance-case table; "SDKs that store entity state should cover..." (`:113-129`) | SDK/client test guidance | Not in docs (RFD-only, lowercase "should") | None needed: binds client SDKs, not agents | nothing |
| v1<->v2 adapter compatibility (`:133-135`, incl. a stateless adapter "must document that it is lossy") | Adapters/intermediaries | Not in docs | None needed: not agent-side | nothing |
| "an implementation must not copy metadata that is not a patch, such as a `session/list` entry's `_meta`, into a patch unchanged" (`:137`, lowercase "must not") | Agent (sender) | `extensibility.mdx:156` "Do not copy such metadata into a patch unchanged, for example from a `session/list` entry into a `session_info_update`" | Ledger `v2.toml:349-352` | unchanged. The docs govern; neither text uses an RFC keyword, so the tier cap is moot |
| v1 left unchanged (`:111`) | v1 only | n/a for v2 | n/a | out of scope for this unit |

Classifications for the five agent-side ledger entries above (`v2.toml:329-332`, `:334-337`, `:339-342`,
`:349-352`, `:487-490`): **unchanged**. They cite the docs (`extensibility.mdx:154/156`, `session-setup.mdx`), not
the RFD. Their statements still match the target text: the extensibility audit found every line of that doc
unchanged in number, and `session-setup.mdx:329-334` at the target still says what `:489` restates. None of their
reasons rests on a TCK choice. Their `session-setup.mdx` line ranges shift up by one at the target: the replay
paragraph is base `:330-335` and target `:329-334`. That is a line remap for `spec-impact --fix` and belongs to
the session-setup unit, not to a content change. They need no secondary RFD citation, because `docs/requirements.md:129-131` says to
cite the RFD only as secondary context, and that is optional.

## Unchanged (registry)

- `ACP-META-203` (CAPABILITY `capabilities.session`, `extensibility.mdx:100-103,111-118`): its "`null` is a
  metadata-patch removal" carve-out still matches `:117`. The docs patch list (`:111`) gained `usage_update` and
  `cursor_update` in this range. The test already skips `null` at every site, so it does not change. See O2 for a
  pre-existing over-breadth.
- No other row touches metadata-patch semantics.

## Proposed stage-label refreshes

None: no row or ledger entry cites `rfds/v2/meta-patches.mdx`. If a later change adds the RFD as secondary
context to the ledger entries above, label it `docs/rfds/v2/meta-patches.mdx:<line> (Preview RFD)`.

## Test impact

None from this unit: no test, fixture, CLI expectation or registry list changes. If O1 is adopted, it adds one
`[[not_requirement]]` table to `spec-tracker/maps/v2.toml`, with no code change.

## Discrepancies

- **D1. Patch scope list (RFD vs docs/schema).** The RFD `rfds/v2/meta-patches.mdx:42-49` (Preview RFD) lists
  `tool_call_update` (incl. the permission `toolCall`), `terminal_update`, `user_message`/`agent_message`/
  `agent_thought`, `session_info_update`, `compaction_update`, `subagent_update` and `session_message`. The docs
  list at the target, `extensibility.mdx:111`, adds **`usage_update`** and the experimental **`cursor_update`**.
  Both additions came in this range: the base `:111` ends at "`subagent_update`, and `session_message`". The other
  docs agree with `:111`:
  - `prompt-lifecycle.mdx:1062` "Top-level `_meta` on `usage_update` is a metadata patch."
  - `prompt-lifecycle.mdx:974` "`_meta` follows the metadata patch rules" (`cursor_update`).
  - The target schema descriptions of `UsageUpdate._meta` and `CursorUpdate._meta` carry the patch wording
    ("Omitted leaves the stored metadata unchanged. `null` clears it ...").

  The docs govern; the RFD was not updated when the docs grew. No TCK effect: nothing keys off the list.
- **D2 (cosmetic).** For a literal-`null` workaround, the RFD FAQ (`:149`) suggests "`false`, `{}`, or a value of
  its own", and the docs (`extensibility.mdx:152`) suggest wrapping, "for example `{ "value": null }`". These are
  compatible suggestions, not a conflict.
- **D3 (scope of "first object alone").** RFD `:93` allows sending the current object alone when the Client is
  known to hold no metadata. The docs do not state this separately, though it is implied by `:154`. No conflict.

## Open questions

- **O1 (optional ledger entry, extensibility owner).** `extensibility.mdx:156` "Put data about a single
  notification, rather than the entity, in the `session/update` notification's `params._meta`" (RFD `:51`, Preview
  RFD, same rule). It binds the agent as sender and has no RFC keyword. It has no row and no ledger entry, and the
  gap predates this range (the line is unchanged). Proposed entry:
  - citation: `docs/protocol/v2/draft/extensibility.mdx:156 @ 6cfd016a...`
  - statement: "Data about a single notification rather than the entity goes in the `session/update`
    notification's `params._meta`, not in an upsert's top-level `_meta`."
  - reason: "Not decidable: whether a key describes the entity or one notification is the sender's intent, and
    either placement is schema-valid."

  Dedup with the extensibility unit before adding it.
- **O2 (pre-existing, extensibility owner).** `ACP-META-203` text says "A `null` value is a metadata-patch removal
  (`:111-118`), not a value". It skips `null` everywhere, including at non-patch sites, where
  `extensibility.mdx:156` says "a key set to `null` there is ordinary data". So a `traceparent: null` in, for
  example, a response `_meta` is arguably a W3C-format violation (`:100`) that the test does not judge. The test
  errs toward PASS, so it produces no false FAIL. Wording or scope tweak optional; no change proposed by this unit.
