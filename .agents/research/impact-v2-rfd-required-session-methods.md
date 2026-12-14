# Impact: tracked RFD `docs/rfds/v2/required-session-methods.mdx` (v2)

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (target; base
`3ea94133`), acp-tck working tree on `spec-update-6cfd016` (`src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`, `docs/requirements.md`).
**Confidence:** high. Every agent-binding rule in the RFD is restated in the v2 draft docs and schema, and every
one already has a covering v2 row.

## Answer

- **Stage:** Preview at the target. `docs/docs.json:225-239` (group "Preview" > "v2" contains
  `rfds/v2/required-session-methods`). Moved from Draft in range. The only diff is the revision-history line
  `required-session-methods.mdx:108` ("2026-11-20: Moved to Preview with the other v2 RFDs.").
- **Rows/ledger entries citing this RFD:** **none** (`grep required-session-methods` / `grep rfds/v2` over
  `src/tck/v2/requirements.py`, `spec-tracker/maps/v2.toml` and `tests/v2` returns nothing). So there are **no
  stage labels to refresh**.
- **Counts:** unchanged 7 (rules R1-R7 below, all docs-stated and already covered); citation-only 0 (beyond those
  owned by the doc researchers); changed 0; removed 0; new rows 0; new ledger entries 0.
- **Tier cap does not apply** to any rule: each is stated in the docs/schema, so the docs govern. The covering rows
  are already `CAPABILITY` behind the real gate `capabilities.session` (or `inferred:configOptions`), which is the
  tier the docs give.
- **Decisions for the user:** none. One minor doc/RFD scope difference to record (D1). Two stale examples in our own
  contributor docs (open question 1).

## Full audit: rules the RFD places on agents

The RFD's only normative statements on agents are `:38-47` (MUST, baseline methods once `capabilities.session` is
advertised) and `:66-67` (lowercase "must", `session/set_config_option`). `:49-64` and `:85-90` are plan items for
the schema/docs (not agent rules); `:54-64` describes the remaining optional capabilities; `:77-79` and `:98-99`
(`capabilities.session` stays optional) permit, not require.

| # | RFD rule (target line) | Docs/schema that state it (primary) | Covering v2 row | Category |
|---|---|---|---|---|
| R1 | With `capabilities.session`, MUST support `session/new` (`:38-41`) | `initialization.mdx:288-291` and `:323-325` ("Supplying `{}` means the Agent supports the baseline session methods: `session/new`, ..."); `overview.mdx:61,63,88-95`; `session-setup.mdx:86` ("The Agent **MUST** respond with a unique Session ID"); schema `#/$defs/AgentCapabilities/properties/session`, `#/$defs/SessionCapabilities` descriptions | ACP-SESSION-001 (CAPABILITY `capabilities.session`) | unchanged |
| R2 | ... `session/list` (`:42`) | `session-list.mdx:10` ("Agents that advertise `capabilities.session` **MUST** support `session/list`."); `initialization.mdx:290,324`; `overview.mdx:104-110` | ACP-LIST-001 (CAPABILITY `capabilities.session`) | unchanged (citation lines owned by session-list report) |
| R3 | ... `session/resume` (`:43`) | `session-setup.mdx:146-147` ("Agents that advertise `capabilities.session` **MUST** support `session/resume`"); `initialization.mdx:290,324`; `overview.mdx:111-118` | ACP-RESUME-001 (CAPABILITY `capabilities.session`; `-32601` FAILs) | unchanged |
| R4 | ... `session/close` (`:44`) | `session-setup.mdx:453-455` ("Agents that advertise `capabilities.session` **MUST** support `session/close`"); `initialization.mdx:291,324`; `overview.mdx:119-125` | ACP-CLOSE-001 (CAPABILITY `capabilities.session`) | unchanged (citation shift `452-454` -> `453-455` owned by session-setup report) |
| R5 | ... `session/prompt` (`:45`) | `initialization.mdx:291,324-325`; `overview.mdx` `session/prompt` field (`:96-102`); `initialization.mdx:408` (baseline content MUST) | ACP-PROMPT-003 and the PROMPT/STATE rows (CAPABILITY `capabilities.session`) | unchanged |
| R6 | ... `session/cancel` (`:46`) | `initialization.mdx:291,325`; `cancellation.mdx`, `prompt-lifecycle.mdx` cancellation sections | ACP-CANCEL-001 et al. (CAPABILITY `capabilities.session`) | unchanged |
| R7 | ... `session/update` (`:47`) (agent -> client notification; "support" = emits it) | `initialization.mdx:291,325`; schema `#/$defs/UpdateSessionNotification` | ACP-PROMPT-002 (CAPABILITY `capabilities.session`) | unchanged |
| R8 | "Agents must support `session/set_config_option` for any session where they advertise config options." (`:66-67`, lowercase "must") | `initialization.mdx:331-333` ("Agents that advertise config options for a session the Client created or resumed **MUST** also support `session/set_config_option`."); `overview.mdx:138-146` ("required when the Agent advertises config options") | ACP-CONFIG-002 (CAPABILITY `inferred:configOptions`) | unchanged here; the init report (`impact-v2-initialization.md`, "ACP-CONFIG-002") already owns the citation move `:312-313` -> `:331-333` and the "created or resumed" text narrowing. See D1. |

Non-agent / plan statements checked for consistency with the target schema and docs (no row, no ledger entry
needed; the ledger excludes non-agent rules and pure MAYs, `docs/requirements.md:151-152`):

- `:15-17`, `:49-50`, `:85-86`: remove `session.load/list/resume/close` capability fields. Target schema agrees:
  `SessionCapabilities.properties` is `_meta, additionalDirectories, delete, mcp, prompt, systemPrompt, title` in
  `schema/v2/schema.json`, plus `archive, fork, options, status` in `schema.unstable.json`. No
  `Session{List,Resume,Close,Load}Capabilities` `$def` exists in either.
- `:50-52`: `session/load` removed from v2. Target v2 draft docs never mention `session/load` or `loadSession`
  (grep over `docs/protocol/v2/draft/*.mdx` is empty).
- `:54-64`: remaining optional capabilities (`prompt`, `mcp`, `delete`, `additionalDirectories`, unstable `fork`).
  These match `initialization.mdx:327-329` (MAY nested capabilities) and the schema. `fork` is present only in
  `schema.unstable.json`, so it is still unstable. The docs add capabilities the RFD does not list (`title`,
  `archive`, `systemPrompt`, `options`, `status`). That is an extension, not a conflict.
- `:77-79`, `:98-99`: `capabilities.session` stays optional. Matches `initialization.mdx:288-289` ("Omitted or
  `null` means the Agent does not support session methods").
- `:101-104`: `session/delete` stays optional. Matches `initialization.mdx:348-352` and the
  `capabilities.session.delete`-gated DELETE rows.

In range, the baseline statements in the docs are unchanged except for line shifts. The
`initialization.mdx` diff touches only the `set_config_option` sentence (R8) near these lines.

## Stage-label refresh

None needed: no v2 row or ledger entry cites `docs/rfds/v2/required-session-methods.mdx`. Nothing needs adding
either: the docs state every rule, so under docs precedence (`docs/requirements.md:53-58`) the RFD would only be
secondary context. If a row ever cites it, label it `(Preview RFD)`.

## Test impact

None from this unit. No row text, tier, gate or citation changes are attributable to this RFD. Citation shifts for
ACP-LIST-001, ACP-CLOSE-001 and ACP-CONFIG-002 are owned by the session-list, session-setup and initialization
reports respectively.

## Discrepancies

- **D1 (minor scope difference, docs govern).** The RFD (`:66-67`) requires `session/set_config_option` "for any
  session where they advertise config options". The target docs (`initialization.mdx:331-333`) limit it to "a session
  the Client created or resumed". So under the docs, sessions the Client did not create or resume (for example child
  sessions surfaced by subagents) are outside the MUST. Follow the docs. ACP-CONFIG-002 only probes sessions the TCK
  created via `session/new`, so it falls inside both scopes and its behaviour is unaffected. The init report
  already proposes the row-text narrowing.
- **Keyword strength (no impact).** For `session/new`, `session/prompt`, `session/cancel` and `session/update`, the
  docs state the baseline descriptively ("Supplying `{}` means the Agent supports ...", `initialization.mdx:288-291,
  323-325`). The RFD uses **MUST** (`:38-39`). The docs use explicit **MUST** only for list/resume/close
  (`session-list.mdx:10`, `session-setup.mdx:146,453`). Both readings give the same tier: a requirement gated on an
  advertised capability is `CAPABILITY` `capabilities.session`, which every covering row already uses.

## Open questions

1. **Stale examples in our contributor docs (not this unit's scope).** `docs/requirements.md:135` and
   `docs/spec-updates.md:43` give `rfds/v2/*` under "Draft > v2" as the example of a nested stage. At the target
   they sit under "Preview > v2" (`docs/docs.json:225-239`). The stage rule still holds; only the example is
   outdated. Route to whoever updates `docs/` in this spec update.
2. **`rfd_audit` marker.** `spec-tracker/maps/v2.toml:28` (`rfd_audit = "3ea94133..."`). This RFD is now audited in
   full at `6cfd016a` with no findings. The orchestrator can count it toward moving the marker once all tracked
   RFDs are done.
