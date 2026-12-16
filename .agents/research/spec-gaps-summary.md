# ACP spec gaps: summary

Short, categorized version of `.agents/spec_gaps.md` (26 gaps, none added or dropped), for filing upstream issues.

Pinned spec commit: `6cfd016aa671d049c7ae35a0354f09b68168050c` (all paths are relative to the ACP repo at that commit; `<v>` = `v1` or `v2`, pages under `docs/protocol/<v>/draft/`). All cited line numbers were checked to exist at that commit; a few were spot-checked for text. Each gap sits in one primary category; cross-references are noted.

Why keywords matter to the TCK: a rule without an RFC 2119 keyword cannot be tiered MUST/SHOULD/MAY, so it cannot be asserted as a conformance requirement without guessing.

## A. Contradictions between rules (docs, schema, RFD)

**A1. `auth/login` is "Idempotent" but may show a second login flow.** Affects v2.
The Idempotent class means a repeat "has no effect beyond the first" (`overview.mdx:273`), but the `auth/login` row says "The Agent may show the user a second login flow" (`overview.mdx:283`). Also, the agent-side outcomes in the table (`auth/login`, `session/set_config_option` `overview.mdx:289`, `session/set_title` `overview.mdx:293`) have no keyword; the only keyword in the row binds the sender (MAY resend). Implementers cannot tell what the agent owes on a repeat.

**A2. Cancel and rewind are "Idempotent", yet a repeat gets `-32602`.** Affects v2.
The class promises no effect beyond the first and that "the response reports current state" (`overview.mdx:273`). The rows for `tool_call/cancel`/`terminal/cancel` (`overview.mdx:294`) and `session/rewind` (`overview.mdx:296`) say a late repeat gets `-32602`; `tool-calls.mdx:465` and `tool-calls.mdx:621` say the same. An error does not report state. The text does not say whether the class or the row wins, so a TCK cannot decide what a conforming repeat looks like.

**A3. Initial config option with an unsupported value `type`: fail with `-32602` or ignore?** Affects v2 (session options, unstable).
Two MUSTs overlap: an entry with an unsupported value `type` MUST fail with `-32602` (`session-config-options.mdx:585`), and an entry whose `type` does not match the option's type MUST be ignored (`session-config-options.mdx:587`). An unsupported custom type (e.g. `_x`) also does not match, so both apply. The Preview session-options RFD keeps both rules (`docs/rfds/session-options.mdx:159`, `docs/rfds/session-options.mdx:178`, `docs/rfds/session-options.mdx:238`; RFD stage Preview per `docs/docs.json:249`). The schema descriptions omit the unsupported-type case for `NewSessionRequest`/`ResumeSessionRequest`/`ForkSessionRequest` `configOptions` (`schema/v2/schema.unstable.json` lines 10055, 10836, 10590) and `InitialSessionConfigOption` (line 10340), and the `-32602` for unsupported type is stated only for `session/set_config_option` (line 10396).

**A4. Historical metadata updates during replay: SHOULD NOT vs MUST.** Affects v2.
`session-setup.mdx:235` says historical `usage_update`, `session_info_update`, `config_option_update`, `available_commands_update` SHOULD NOT be replayed. `session-setup.mdx:383` says every update before `replay_complete` MUST be replayed history, and those kinds are excluded from that definition (`session-setup.mdx:224`, `session-setup.mdx:232-235`). A historical `config_option_update` before `replay_complete` therefore breaks one rule and obeys the other: one message, two levels.
Schema conflict on the same topic: the `replay_complete` variant says every update before it is replayed history (`schema/v2/schema.unstable.json` `#/$defs/SessionUpdate`, line 7068; `schema/v2/schema.json` line 5257). That contradicts `session-setup.mdx:385`, the Preview RFD (`docs/rfds/v2/session-replay-complete.mdx:79`; Preview per `docs/docs.json:245`) and the `ReplayComplete` `$def` (`schema/v2/schema.unstable.json`, line 8461), which allow a live update sent earlier to arrive late.

## B. Agent obligations stated without an RFC 2119 keyword

**B1. `session/set_config_option` while foreground work is active.** Affects v2.
`session-config-options.mdx:254` assumes the change is accepted during foreground work, and `session-config-options.mdx:248` says it can be changed "at any point". No sentence says with a keyword that the Agent accepts it; the MUST at `session-config-options.mdx:250` does not mention timing.

**B2. Relative stdio MCP `command` rejection.** Affects v2.
The value MUST be absolute, but "Agents reject a request with a relative `command` with `-32602`" has no keyword (`session-setup.mdx:660-661`; schema `schema/v2/schema.unstable.json` `#/$defs/McpServerStdio/properties/command`, line 10258, also lowercase "Must"). `session-setup.mdx:778` (SHOULD continue without a server that fails to launch) lets an agent that skips validation create the session anyway. Whether rejection is required is unclear.

**B3. Session titles: several agent obligations without keywords.** Affects v1 and v2.
(a) A title empty after normalization "always gets" `-32602` (v2 `session-titles.mdx:110`, v1 `session-titles.mdx:104`; also `error.mdx:50` / v1 `error.mdx:47`). (b) Renaming an existing, non-active session (v2 `session-titles.mdx:74-77`, `error.mdx:60`; v1 `session-titles.mdx:69-71`, `error.mdx:57`), next to a MAY refuse (v2 `session-titles.mdx:111`, v1 `session-titles.mdx:105`). (c) The Agent responds once the title is stored, else errors (v2 `session-titles.mdx:85`, v1 `session-titles.mdx:79`). (d) Setting the title "doesn't affect" ongoing work; the MAY binds only the Client (v2 `session-titles.mdx:118`, v1 `session-titles.mdx:112`).

**B4. `session/options` (and `session/fork`) on an existing but non-active session.** Affects v1 and v2 (session options, unstable).
"The session only has to exist. It doesn't have to be active on the connection." has no keyword (v2 `error.mdx:72`, v1 `error.mdx:71`; v2 `session/fork` `error.mdx:70`). The `-32002` case borrows strength from the unknown-session rule (v2 MUST `error.mdx:56`, v1 SHOULD `error.mdx:53`), but success for a non-active session has none.

**B5. `auth/status` `not_required`: nothing forbids a later `-32000` from `session/new`.** Affects v2.
"The Client can create a session" binds the Client only (`authentication.mdx:406`; state defined at `authentication.mdx:403`). The general `-32000` rule uses lowercase "may" (`authentication.mdx:197`).

**B6. `auth/status_update` from an agent that did not advertise `auth.status`.** Affects v2.
Permission is granted only to advertising agents (MAY, `authentication.mdx:494`); "Only sent by Agents that advertise..." is descriptive (`schema.mdx:2120`, `schema/v2/schema.unstable.json` lines 6492, 9171, 3818). No MUST NOT exists, so a non-advertising agent sending it cannot be called a violation by keyword.

**B7. `id: null` rejected with `-32600`.** Affects v2.
The sender-side MUST (`overview.mdx:17-18`) has a receiver counterpart ("rejects ... with `-32600` and `id: null`", `overview.mdx:20`) with no keyword.

**B8. Error codes without keywords (cancel, setup, list).** Affects v2.
No keyword on: cancel of an unknown/final/non-cancellable tool call or terminal (`tool-calls.mdx:465`, `tool-calls.mdx:621`); `-32602` rather than `-32601` for an item that does not advertise `cancel` (`error.mdx:46`; the neighbouring MUST at `error.mdx:44` is only about `-32601`); the general invalid-params list (`error.mdx:50`); malformed `replayFrom` (`session-setup.mdx:221-222`); relative `cwd` (`session-setup.mdx:616`); duplicate MCP server `name` (`session-setup.mdx:639`); relative `session/list` `cwd` (`session-list.mdx:66-67`). Some cases do have a MUST: invalid list cursor (`session-list.mdx:159`) and `session/set_config_option` (`session-config-options.mdx:250`).

**B9. `session/fork` history guarantees are declarative only.** Affects v1 and v2.
Source unchanged, fork contents, fork point stable, no cursor inheritance (v2 `session-fork.mdx:6`, `session-fork.mdx:107`, `session-fork.mdx:108`, `session-fork.mdx:113`, `session-fork.mdx:119`, `session-fork.mdx:125`; v1 `session-fork.mdx:6`, `session-fork.mdx:101`, `session-fork.mdx:102`, `session-fork.mdx:106`, `session-fork.mdx:112`, `session-fork.mdx:118`). The only keywords bind the no-`cursorId` case (v2 `session-fork.mdx:129`, v1 `session-fork.mdx:122`).

**B10. `annotations.lastModified` format.** Affects v2.
"as an ISO 8601 string" (`content.mdx:42`); the schema says "Should be" (capitalized, not a keyword; `schema/v2/schema.unstable.json:903`, `#/$defs/Annotations/properties/lastModified`).

**B11. `planId` uniqueness.** Affects v1 and v2.
No keyword (v2 `agent-plan.mdx:58`, v1 `agent-plan.mdx:59`; schema `schema/v2/schema.unstable.json:7972`), unlike `methodId` (`authentication.mdx:54`), config option ids (`session-config-options.mdx:96`), `groupId` (`session-config-options.mdx:155`). Uniqueness is also hard for a client to check, since a repeated `planId` means an update to the same plan (`agent-plan.mdx:10`).

**B12. Notifications "are not retried".** Affects v2.
"The sender doesn't send it again" (`overview.mdx:276`, per-notification rows `overview.mdx:317-320`) has no keyword, though resending a chunk "duplicates content" (`overview.mdx:317`).

**B13. `session/list` "does not restore or modify" sessions.** Affects v1 and v2.
Bold "not" instead of MUST NOT (v2 `session-list.mdx:214`, v1 `session-list.mdx:224`).

**B14. Per-notification metadata in `params._meta`.** Affects v2.
"Put data about a single notification ... in the `session/update` notification's `params._meta`" is an imperative with no keyword (`extensibility.mdx:156`).

## C. Unclear or underspecified behaviour

**C1. `session/set_title` on a nonexistent session: does the unknown-session MUST (with `data.sessionId`) apply?** Affects v1 and v2.
v2 `error.mdx:56` is a MUST with `data.sessionId`; `error.mdx:60` makes `session/set_title` an exception for the "not active" case and says a nonexistent session "gets `-32002`" without a keyword or `data.sessionId`. `session-titles.mdx:109` links back but adds no keyword. Unclear whether the exception covers only "not active" or the whole rule. v1 has the same text (`error.mdx:57`, `session-titles.mdx:103`) and a SHOULD umbrella (`error.mdx:53`).

**C2. Background list: removal of an item that never ended is not covered by a MUST.** Affects v2.
The MUST finalizes items before removal only "When a terminal exits or a tool call ends" (`prompt-lifecycle.mdx:220`). A snapshot that drops an unfinished item is covered only by "A concrete list replaces the previous one" (`prompt-lifecycle.mdx:217`) and a Client MAY (`prompt-lifecycle.mdx:230`).

**C3. "The new session does not inherit the source session's cursors" is unverifiable.** Affects v1 and v2.
`session-fork.mdx:108` (v1 `session-fork.mdx:102`) conflicts in testability with cursor ids being unique only within a session (v2 `prompt-lifecycle.mdx:971`, v1 `prompt-turn.mdx:617`): the same string may validly name a position in the fork, so accepting it proves nothing.

**C4. "SHOULD fork at the latest position it can" has no checkable outcome.** Affects v1 and v2.
(v2 `session-fork.mdx:129`, v1 `session-fork.mdx:122`.) "It can" is left to the agent and the response does not report the chosen position.

**C5. "The last one sent on the connection": does a status response count?** Affects v1 and v2.
`auth/status_update` SHOULD only be sent when status differs from the last one sent (v1 `authentication.mdx:434`, v2 `authentication.mdx:494`); the `QuotaStatusUpdateNotification` schema description says the same for snapshots (`schema/v1/schema.unstable.json#/$defs/QuotaStatusUpdateNotification`). Neither says whether an `auth/status` or `quota/status` response counts, so an update equal to the preceding response may or may not be redundant.

## D. Docs vs schema vs RFD gaps (RFD-only rules, missing docs, schema holes)

**D1. New unstable surface: rewind, quota and `-32003`.** Affects v1 and v2, per item. The session-rewind and quotas-and-limits RFDs are Draft (`docs/docs.json:220-221`, group at `docs/docs.json:207`), so they are proposals. Five sub-gaps in one entry:
1. No docs page defines `session/rewind` (v1 and v2). Only the generated schema reference (`docs/protocol/v1/draft/schema.mdx:1521`, `docs/protocol/v2/draft/schema.mdx:1564`) and links to the RFD exist (`prompt-turn.mdx:634`, `prompt-lifecycle.mdx:988`, `overview.mdx:296`, `overview.mdx:363`). The behavioural MUSTs live only in schema descriptions (`schema/v1/schema.unstable.json` lines 8643, 6486; `schema/v2/schema.unstable.json` lines 10608, 8907) and the RFD, which promises pages (`docs/rfds/session-rewind.mdx:231`).
2. The `SessionUpdate` tables omit `session_rewound` while claiming to be complete (v1 `prompt-turn.mdx:14-36`, `prompt-turn.mdx:38`; v2 `prompt-lifecycle.mdx:16-43`, `prompt-lifecycle.mdx:45`); both schemas define it (`schema/v1/schema.unstable.json` line 5264, `schema/v2/schema.unstable.json` line 7140).
3. Clearing invalidated cursors: the general SHOULD to send `cursor_update` (v1 `prompt-turn.mdx:688-690`, v2 `prompt-lifecycle.mdx:1031-1033`) vs `SessionRewound` "The Agent sends no `cursor_update` for them" (`schema/v1/schema.unstable.json` line 6487, `schema/v2/schema.unstable.json` line 8908). It is not stated whether the specific text overrides the SHOULD.
4. `-32003` gating (v2): the unstable table gates it on the Agent `quota` capability (`overview.mdx:367`), the error page does not (`error.mdx:75`; v1 `error.mdx:73`), the Draft RFD says an Agent MAY report it without advertising `quota` (`docs/rfds/quotas-and-limits.mdx:489`).
5. The v1 schema refers to `QuotaExceededErrorData` (`schema/v1/schema.unstable.json` `#/$defs/ErrorCode`, line 4846) but does not define it in `schema/v1/schema.unstable.json` or `schema/v1/schema.json`; v2 does (`schema/v2/schema.unstable.json` lines 5898, 5840).

**D2. `session_message` participant rules exist only in the Completed Subagents RFD.** Affects v1 and v2.
Docs only have the SHOULDs on reporting incoming/outgoing views (v1 `subagents.mdx:285-286`, v2 `subagents.mdx:266-267`). The consistency rules (views MUST name each other, `docs/rfds/subagents.mdx:470`; participants differ and the outer `sessionId` is one of them, lowercase "must", `docs/rfds/subagents.mdx:483-486`) were not carried into the docs.

**D3. Replayed `session` references to unavailable sessions: the RFD exempts them, the docs do not.** Affects v1 and v2.
A `session` content item MUST already be known (v1 `tool-calls.mdx:349`, v2 `tool-calls.mdx:776`), and the announcement rule applies again on load/resume (v1 `subagents.mdx:525`, v2 `subagents.mdx:473`). The Completed RFD exempts replayed references to unavailable sessions (`docs/rfds/subagents.mdx:647-648`); the docs exempt only the analogous replayed `session_message` (v1 `subagents.mdx:542`, v2 `subagents.mdx:489`). So the docs leave the `session` content case unspecified.

## Counts

| Category | Gaps |
|---|---|
| A. Contradictions between rules | 4 |
| B. Agent obligations without an RFC 2119 keyword | 14 |
| C. Unclear or underspecified behaviour | 5 |
| D. Docs vs schema vs RFD gaps | 3 (D1 bundles five sub-gaps) |
| **Total** | **26** (matches the 26 `##` sections of the source) |

Notes on ambiguity: B8 and B3 each bundle several keyword-less sentences under one source entry, and D1 bundles five items; they are kept as single gaps to match the source. A1 and A4 each also contain a keyword or schema sub-issue; they are filed under contradictions, the stronger problem.
