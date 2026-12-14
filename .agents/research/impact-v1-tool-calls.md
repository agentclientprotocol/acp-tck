# Impact: v1 `docs/protocol/v1/draft/tool-calls.mdx` (3ea94133 -> 6cfd016a)

**Sources checked:** agent-client-protocol-2 (spec) @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (base `3ea94133`); TCK `src/tck/v1/requirements.py`, `spec-tracker/maps/v1.toml`. Depth: diff mode (whole doc read at target; hunks and dependent rules classified). Reference SDKs not consulted (nothing relies on implicit runtime behaviour).
**Confidence:** high. The change is small and all citations were re-read at the target.

## Answer

Four hunks in `tool-calls.mdx` (one prose rewording, the "Sessions" stabilization, one lowercase `must` -> **MUST**, one rewording of the parent->child message sentence). They remove the "(unstable)" and "Draft only" markers, but no TCK tier or capability gate changes.

- **Citation-only changes (everything):** 4 registry rows, all with substance, tier and gate unchanged: ACP-PERM-001 and ACP-PERM-002 (line shift only), ACP-CLIENTCAP-007 and ACP-SUBAGENT-002 (line shift, RFD relabel to Completed, optional prose touch); and 7 ledger entries (all `tool-calls.mdx` lines shifted by -1 after the hunk at line 133; 2 also re-point the RFD lines and relabel it).
- **Changed text/tier/gate:** none. ACP-SUBAGENT-002 keeps `CAPABILITY` + `inferred:subagents`. The keyword sweep only makes `tool-calls.mdx:348-351` agree with `subagents.mdx`, which already stated the MUST.
- **Removed:** none. **New rows:** none. **New ledger entries:** none (one optional, see Open questions).
- **Decisions for the user:** none mandatory. One confirm-only item: the "Unstable feature" prose in ACP-CLIENTCAP-007 text (and the "Sessions (unstable)" name in the `_helpers.py` docstring) is now stale. It belongs to the subagents stabilization work, so the owner of that unit should decide the wording once for all 19 SUBAGENT rows plus CLIENTCAP-007.

Line shifts: the hunk at base `-133,2 +133,1` removes one line, so every base line number after 133 is target line - 1 (verified by reading both revisions).

## Hunks (target `6cfd016a`)

| Hunk | Old | New (target line) |
|---|---|---|
| Updating (`name`) | `...so ACP v1 cannot clear a previously reported name.` | `tool-calls.mdx:132-133` "Omission and `null` both leave the existing name unchanged, so a previously reported name cannot be cleared." |
| Heading | `### Sessions (unstable)` + `**Draft only.**` | `tool-calls.mdx:336` `### Sessions` (anchor `#sessions`; old `#sessions-unstable`). Banner removed, line 338 starts "A session content item links..." |
| `sessionId` field | "It must already be known..." | `tool-calls.mdx:348-351` "The referenced session. It **MUST** already be known through ordinary session setup or a `subagent_update` announcement." |
| Trailing sentence | "A message a parent sends a child is reported as a session-directed message (`#session-directed-messages-unstable`), not through a tool call." | `tool-calls.mdx:357-359` "The reference does not report a message a parent sends a child. The Agent reports that message as a [session-directed message](/protocol/v1/draft/prompt-turn#session-directed-messages)." |

## Classification

### Citation-only change (registry, `src/tck/v1/requirements.py`)

| Id | Old citation fragment | New citation fragment | Notes |
|---|---|---|---|
| ACP-PERM-001 (tier ADVISORY, unchanged) | `tool-calls.mdx:247` | `tool-calls.mdx:246` | Rule text: "Agents **SHOULD NOT** give an option a `name` that contradicts its `kind`, and **SHOULD** act on a selected option according to its known `kind`." (`tool-calls.mdx:246`). `security.mdx:12` is outside this unit. |
| ACP-PERM-002 (ADVISORY, unchanged) | `tool-calls.mdx:249` | `tool-calls.mdx:248` | "Agents **SHOULD NOT** treat an outcome they don't recognize as approval." Also the comment `tests/.../test_permissions.py` cites `tool-calls.mdx:249` (see Test impact). |
| ACP-CLIENTCAP-007 (MANDATORY, unchanged) | `tool-calls.mdx:358` | `tool-calls.mdx:357` | Deciding sentence still has no RFC keyword: "Agents send it only when the Client advertises the `subagents` capability." (`:357`). The row's claim "That clause carries no RFC keyword there" stays true. The MUST NOT for the three update kinds is `subagents.mdx` (other unit). Also in the same row: `docs/rfds/subagents.mdx:76-78` stays `76-78`; `:663-664` -> `:661-662` (Completed RFD; text now reads "In v1, `session` content is covered by the `subagents` Client capability like the rest of this RFD. In v2, it is part of the baseline and needs no capability."). Relabel `(Preview RFD)` -> `(Completed RFD)`. |
| ACP-SUBAGENT-002 (CAPABILITY, `inferred:subagents`, unchanged) | `tool-calls.mdx:349-352,364-365` | `tool-calls.mdx:348-351,363-364` | Rows' deciding sentence now also in this doc: "It **MUST** already be known through ordinary session setup or a `subagent_update` announcement." (`:349-350`). Suggest the row text add that `tool-calls.mdx:349` states the MUST itself (the row text currently attributes the MUST only to `subagents.mdx`). RFD fragment `docs/rfds/subagents.mdx:647-650` -> `:645-648` (Completed RFD; "A replayed reference to a session that is not available follows the historical replay rules." is at `:647-648`, so the "Preview RFD" replay-exemption discrepancy the row records is still current). `subagents.mdx:90,94,517` shift with that doc's own hunks: that is the subagents unit's job (target: the `session` bullet is `subagents.mdx:92`, the Agent-capability sentence `:61` region moved, see its report). |

Gate re-check for ACP-SUBAGENT-002: still `inferred:subagents`. `subagents.mdx` at target still says "There is no Agent capability" (unchanged sentence per diff), so no `initialize` marker exists for an agent that emits `session` content. Retiering from the sweep is not needed: the row was already stated as a docs MUST by `subagents.mdx:88`.

### Citation-only change (ledger, `spec-tracker/maps/v1.toml`, section `# --- tool-calls.mdx ---`)

All lines are now at target; the `@ <commit>` suffix also moves to `6cfd016a` when the entry is updated.

| Statement | Old citation | New citation | Reason still valid? |
|---|---|---|---|
| SHOULD NOT name contradicts kind | `tool-calls.mdx:247` | `:246` | yes |
| perform only the approved operation, request again | `:250` | `:249` | yes |
| agent owns remembered decisions; SHOULD state scope; SHOULD NOT apply beyond | `:238-242,251` | `:237-241,250` | yes |
| SHOULD NOT reduce oversight | `:252` | `:251` | yes |
| `ToolCallLocation.line` 1-based | `:382-386; overview.mdx:234; schema.unstable.json#/$defs/ToolCallLocation/properties/line` | `tool-calls.mdx:381-385` (overview and schema fragments: other units) | yes: statement still has no keyword (`:381-384` "Optional 1-based line number ... Omission and `null` are equivalent") |
| `content` on `tool_call_update` replaces whole array | `:362-363; docs/rfds/subagents.mdx:655-657 (Preview RFD)` | `tool-calls.mdx:361-362; docs/rfds/subagents.mdx:653-655 (Completed RFD)` | yes. Docs still state it without a keyword (`:361-362`). The RFD adds "or the update removes them. An update that omits `content` leaves them in place." (`rfds/subagents.mdx:654-655`). Reason text says "the Preview RFD says..." -> reword to "the RFD (Completed) says" (or lean on the docs: replacing the whole array implies an omitted reference is removed). |
| session addressed by name/handle: reference only if resolvable; MUST NOT guess | `:363-365; docs/rfds/subagents.mdx:659-661 (Preview RFD)` | `tool-calls.mdx:362-364; docs/rfds/subagents.mdx:657-659 (Completed RFD)` | yes. Docs `:362-364` still carry no keyword ("the Agent adds a reference only if it can resolve the handle to a known session"). The MUST NOT stays RFD-only (`rfds/subagents.mdx:659` "It **MUST NOT** guess the session."), RFD stage Completed (docs.json `rfds/subagents` and `announcements/subagents-stabilized`). Statement text "(MUST NOT, Preview RFD)" -> "(MUST NOT, Completed RFD)". Reason (internal mapping, unobservable) is unchanged. |

### Unchanged (nothing to do)

- Ledger/registry statements whose cited text did not move other than the -1 shift: counted above as citation-only.
- Rules in `tool-calls.mdx` outside the hunks, no row or ledger entry cites them and none were touched: `:14` (SHOULD report tool call), `:48` (name SHOULD / SHOULD NOT change), `:137` (MAY request permission), `:193` (Clients MAY auto-allow), `:195` (MUST respond `cancelled`), `:245` (Clients SHOULD describe), `:247` (auto-approval SHOULD NOT rely on title), `:387` (Clients SHOULD NOT auto-open locations outside root set). Pre-existing coverage state is not re-audited in diff mode. The `:195` cancelled-outcome MUST is the one most worth a separate coverage check (hypothesis: it is covered by a cancel row citing `prompt-turn.mdx`/`overview.mdx`, not verified here).
- The `name` clear/omit text (`:132-133`): wording only ("ACP v1 cannot clear" -> "a previously reported name cannot be cleared"). Meaning, and the schema (`schema/v1/schema.json` `ToolCallUpdate.name`: "Omitting it or sending `null` both mean that the existing name is left unchanged."), are the same. No row or ledger entry exists for it and none is needed: there is no RFC keyword, and it describes how a Client applies updates, which a TCK client cannot judge against agent behaviour.
- The reworded parent->child message sentence (`:357-359`): same meaning as before ("reported as a session-directed message, not through a tool call"); no keyword; not cited by any row or ledger entry. The corresponding rule for the message itself lives in `prompt-turn.mdx` (other unit).

### Changed text, tier, gate: none. Removed: none. New rows: none.

## Cross-doc dependencies

- `subagents.mdx` now links `/protocol/v1/draft/tool-calls#sessions` (anchor renamed from `#sessions-unstable` in the same range), and its "Draft only" banner is gone. Schema: `SessionReference` is now also in the stable `schema/v1/schema.json` (`schema.json:1084`; base `schema.json` had 0 hits), its description says "must already be known" (lowercase, Rust doc). Docs say **MUST**; no conflict.
- Stabilization: `docs/announcements/subagents-stabilized.mdx` says the Subagent Sessions RFD "has moved to Completed" and that in v1 "Clients opt in with `clientCapabilities.subagents: {}`". So v1 gating is unchanged: the capability is client-advertised and there is still no Agent capability. That is why the existing tier/gate decisions stand.

## Test impact

- `src/tck/v1/requirements.py`: update citations for ACP-PERM-001, ACP-PERM-002, ACP-CLIENTCAP-007, ACP-SUBAGENT-002 as above; relabel the RFD citations `(Preview RFD)` -> `(Completed RFD)` (the "Preview RFD" mentions in the ACP-CLIENTCAP-007 and ACP-SUBAGENT-002 text too, `src/tck/v1/requirements.py` around lines 1384 and 1485-1501); optionally drop "Unstable feature:" from the ACP-CLIENTCAP-007 text (about line 1378) once the stabilization wording is settled project-wide.
- `src/tck/v1/conformance/_helpers.py:875` docstring: `"Sessions (unstable)"` -> `"Sessions"`.
- `src/tck/v1/conformance/test_permissions.py:12`: comment cites `tool-calls.mdx:249` -> `:248`.
- `spec-tracker/maps/v1.toml:362-395`: update all seven ledger citations and commit suffixes; relabel the two RFD citations (Completed); reword the "Preview RFD" phrasing in the reasons/statements.
- No behaviour, fixtures, or CLI expectations change: `tests/v1/cli/_expectations.py` lists ACP-CLIENTCAP-007, ACP-PERM-001/-002 and the subagent rows with unchanged verdicts; `tests/v1/test_subagent_helpers.py` and `tests/v1/cli/subagents/test_subagents.py` need no edits from this doc alone. No `docs/` or README line cites `tool-calls.mdx` lines (grep found none), but README "What is covered" mentions of unstable subagents belong to the stabilization unit.

## Discrepancies

- Lowercase `must` (schema Rust doc for `SessionReference`) vs **MUST** (docs `tool-calls.mdx:349`): no real conflict, same rule.
- ACP-SUBAGENT-002's recorded docs-vs-RFD discrepancy (replayed `session` reference exemption exists only in the RFD, `rfds/subagents.mdx:647-648`) persists at the target; the RFD is now Completed, so by the tier rules the docs govern. The docs still state no exemption (unchanged). The row's rationale "kept on the Preview RFD's basis" should now read Completed RFD; whether to keep the exemption is a decision for whoever owns the subagents unit (flag only).

## Open questions

- Optional ledger entry (not required): the reworded `:357-359` "The reference does not report a message a parent sends a child." is not covered by any row or ledger entry and was not before. If the user wants it recorded: statement "A tool call's `session` reference does not carry a parent->child message; the Agent reports it as a session-directed message", reason "Not observable: an agent may legitimately also keep a tool call for the same delegation (`subagents.mdx:315`), and the TCK cannot tell a message carried by tool-call input from a missing `session_message`." Route to the subagents/prompt-turn reports.
- Pre-existing coverage of `tool-calls.mdx:14,48,195,245,247,387` was not audited in diff mode (see Unchanged).
- ACP-SUBAGENT-002 and ACP-CLIENTCAP-007 also cite `subagents.mdx`, `initialization.mdx`, `prompt-turn.mdx`, and schema fragments whose citations move with other units' hunks; those are reported by the owners of those units, not here.
