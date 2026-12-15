# ACP spec gaps

Gaps, contradictions and missing RFC keywords in the ACP specification found during the TCK's spec update.

Pinned spec commit: `6cfd016aa671d049c7ae35a0354f09b68168050c`

## `auth/login` is classed Idempotent but may show a second login flow; the agent's retry outcomes have no keyword

Affects: v2.

The retry-class table defines Idempotent as: "Sending the request again with the same parameters has no effect beyond the first. This includes read-only requests." Its retry rule is: "The sender **MAY** send it again as is. The response reports current state." (`docs/protocol/v2/draft/overview.mdx:273`).

The per-method table classes `auth/login` as Idempotent, but its cell says: "Leads to the same authenticated state. The Agent may show the user a second login flow." (`docs/protocol/v2/draft/overview.mdx:283`). A second user-facing login flow is an effect beyond the first request, which the class definition at `docs/protocol/v2/draft/overview.mdx:273` rules out.

The outcomes the per-method table assigns to the agent carry no RFC keyword:

- `auth/login`: "Leads to the same authenticated state." (`docs/protocol/v2/draft/overview.mdx:283`)
- `session/set_config_option`: "Sets the same value and returns the complete current options." (`docs/protocol/v2/draft/overview.mdx:289`)
- `session/set_title`: "Sets the same value again." (`docs/protocol/v2/draft/overview.mdx:293`)

The only RFC keyword in the Idempotent row binds the sender ("The sender **MAY** send it again as is", `docs/protocol/v2/draft/overview.mdx:273`). No sentence states with a keyword what the agent owes on a repeat.

## Cancel and rewind are classed Idempotent, yet a repeat after the fact gets `-32602`

Affects: v2.

The Idempotent class promises: "Sending the request again with the same parameters has no effect beyond the first" and "The response reports current state." (`docs/protocol/v2/draft/overview.mdx:273`).

The per-method table puts these methods in that class, but says a repeat gets an error:

- `tool_call/cancel`, `terminal/cancel`: "Has no second effect. Once the tool call is final or the terminal has exited, the retry gets `-32602`, and the `tool_call_update` or `terminal_update` reports what happened." (`docs/protocol/v2/draft/overview.mdx:294`)
- `session/rewind`: "**Draft only.** Has no second effect. A rewind invalidates its cursor, so a retry after it took effect gets `-32602`." (`docs/protocol/v2/draft/overview.mdx:296`)

The tool-calls page says the same for cancel: "The Agent responds with `-32602` if the tool call is unknown, already final, or not cancellable. This includes a request that the Client sends again after the first one was accepted and the tool call has since reached a final status." (`docs/protocol/v2/draft/tool-calls.mdx:465`), and for terminals: "This includes a request that the Client sends again after the first one was accepted and the process has since exited." (`docs/protocol/v2/draft/tool-calls.mdx:621`).

An error response does not report current state, so these methods do not meet the class definition at `docs/protocol/v2/draft/overview.mdx:273`. The text does not say whether the class rule or the per-method cell governs.

## Initial config option with an unsupported value `type`: fail with `-32602` or ignore?

Affects: v2 (session options, unstable).

For initial values on session setup, the list at `docs/protocol/v2/draft/session-config-options.mdx:584-591` states two MUSTs that both cover an entry whose value `type` the Agent does not know:

- "An entry with a value `type` the Agent does not support **MUST** fail the request with `-32602`." (`docs/protocol/v2/draft/session-config-options.mdx:585`)
- "An entry whose `configId` is unknown, whose `type` does not match the option's type, or whose value is not allowed when it is applied **MUST** be ignored." (`docs/protocol/v2/draft/session-config-options.mdx:587`)

An entry with a value `type` the Agent does not support (for example a custom `_x` type) also has a `type` that does not match the option's type, so one MUST requires failing the request and the other requires ignoring the entry. The text does not say which applies.

The session-options RFD is in the Preview stage (`docs/docs.json:249`, under the "Preview" group at `docs/docs.json:225`). It keeps both rules:

- Its error list makes ignoring apply to "A well-formed entry whose `configId` is unknown, whose `type` does not match the option's type (for example, a `boolean` entry for a `select` option), or whose value is not allowed at the point it is applied" (`docs/rfds/session-options.mdx:159`). The example is a mismatch between two known types.
- Its v2 section says: "An entry with a value `type` the Agent does not support **MUST** fail the request with `-32602`, as on v2 `session/set_config_option`." (`docs/rfds/session-options.mdx:178`)
- Its FAQ says: "Malformed values still fail with `-32602`, and so do unsupported value types in v2. Those are Client bugs, not stale state." (`docs/rfds/session-options.mdx:238`)

The schema descriptions leave out the unsupported-type case. `NewSessionRequest`, `ResumeSessionRequest` and `ForkSessionRequest` `configOptions` say: "The Agent returns `-32602` (Invalid params) for a malformed entry or a duplicate `configId`. It MUST ignore an entry if the `configId` is unknown, the `type` does not match the option, or the option does not accept the value at that point." (`schema/v2/schema.unstable.json` `#/$defs/NewSessionRequest/properties/configOptions`, line 10055; `#/$defs/ResumeSessionRequest/properties/configOptions`, line 10836; `#/$defs/ForkSessionRequest/properties/configOptions`, line 10590). `InitialSessionConfigOption` says: "Unlike `session/set_config_option`, an unknown `configId`, a `type` that does not match the option, or a value that is not allowed is ignored instead of rejected." (`schema/v2/schema.unstable.json` `#/$defs/InitialSessionConfigOption`, line 10340). Its open `other` branch states `-32602` only for `session/set_config_option`: "Agents MUST reject a `session/set_config_option` request with a value type they do not support with `-32602`." (`schema/v2/schema.unstable.json` `#/$defs/InitialSessionConfigOption`, line 10396).

## No keyword says `session/set_config_option` is accepted while foreground work is active

Affects: v2.

The config-options page says:

- "The current value of a config option can be changed at any point during a session." (`docs/protocol/v2/draft/session-config-options.mdx:248`, no RFC keyword)
- "Agents that advertise config options for a session the Client created or resumed **MUST** support `session/set_config_option` for it." (`docs/protocol/v2/draft/session-config-options.mdx:250`)
- "Whether a change made while foreground work is active applies to that work or only to later work is up to the Agent." (`docs/protocol/v2/draft/session-config-options.mdx:254`)

The text at `docs/protocol/v2/draft/session-config-options.mdx:254` assumes the change is accepted during foreground work. But no sentence states with an RFC keyword that the Agent accepts (does not reject) a `session/set_config_option` request while foreground work is active. The MUST at `docs/protocol/v2/draft/session-config-options.mdx:250` does not mention timing.

## Historical metadata updates during replay: SHOULD NOT vs MUST

Affects: v2.

Under "Replay does not include:", the session-setup page says: "Historical `usage_update`, `session_info_update`, `config_option_update`, and `available_commands_update` notifications. They describe past values and **SHOULD NOT** be replayed." (`docs/protocol/v2/draft/session-setup.mdx:235`).

The replay-complete section says: "From the time the Agent receives the replay request until it sends `replay_complete`, each `session/update` it sends for that session **MUST** be [replayed history](#replay-contents). The Agent holds every other update for the session and sends it after `replay_complete`. Examples are the chunks of a message that is still streaming, `notice`, `available_commands_update`, `config_option_update`, and the updates of [current-state synchronization](#current-state-synchronization)." (`docs/protocol/v2/draft/session-setup.mdx:383`). Current-state synchronization includes `session_info_update` (`docs/protocol/v2/draft/session-setup.mdx:444`) and `usage_update` (`docs/protocol/v2/draft/session-setup.mdx:449`).

"Replayed history" links to Replay contents (`docs/protocol/v2/draft/session-setup.mdx:224`), which excludes these four kinds (`docs/protocol/v2/draft/session-setup.mdx:232-235`). So a historical `config_option_update` (or one of the other three kinds) sent before `replay_complete` breaks both the SHOULD NOT at `docs/protocol/v2/draft/session-setup.mdx:235` and the MUST at `docs/protocol/v2/draft/session-setup.mdx:383`. The two sentences give the same message two different requirement levels.

Related schema text: the `replay_complete` variant of the `SessionUpdate` union says: "Every update for the session between the `session/resume` request and this update is replayed history. Every update after it is not." (`schema/v2/schema.unstable.json` `#/$defs/SessionUpdate`, line 7068; the same text is in `schema/v2/schema.json` line 5257). This contradicts the docs: "If that session is already active on the connection, a live `user_message` the Agent sent before it received the request can arrive after the Client sent it. The Client can therefore receive that message just before `replay_complete` even if the replay was empty." (`docs/protocol/v2/draft/session-setup.mdx:385`). It also contradicts the session-replay-complete RFD (Preview, `docs/docs.json:245`): "On an already-active session, a live update the Agent sent before it received the request can still be in flight." (`docs/rfds/v2/session-replay-complete.mdx:79`). And it contradicts the `ReplayComplete` `$def` in the same schema: "If the session is already active on the connection, a live update the Agent sent earlier can still arrive after the Client sends the request. The marker signals the end of the requested replay, not its start." (`schema/v2/schema.unstable.json` `#/$defs/ReplayComplete`, line 8461).

## Relative stdio MCP `command`: the agent-side rejection has no keyword

Affects: v2.

The `command` field of a stdio MCP server says: "The path to the MCP server executable. It **MUST** be an absolute path. Agents reject a request with a relative `command` with `-32602`." (`docs/protocol/v2/draft/session-setup.mdx:660-661`).

The MUST is about the value the Client sends. The agent-side sentence, "Agents reject a request with a relative `command` with `-32602`", has no RFC keyword.

The same page also says: "Agents **SHOULD** connect to all MCP servers specified by the Client. If a server fails to launch or connect, the Agent **SHOULD** continue without that server and tell the user" (`docs/protocol/v2/draft/session-setup.mdx:778`). An Agent that does not validate `command` and fails to launch the relative path follows this SHOULD and creates the session successfully.

The schema says: "Path to the MCP server executable. Must be an absolute path.\n\nAgents reject a request with a relative `command` with `-32602`." (`schema/v2/schema.unstable.json` `#/$defs/McpServerStdio/properties/command`, line 10258). "Must" is not upper-case, so it is not an RFC keyword, and the rejection sentence has no keyword either.

## `session/set_title` on a nonexistent session: does the unknown-session MUST (with `data.sessionId`) apply?

Affects: v2 and v1.

v2: "If a session-scoped request names a session that does not exist or is not active on the connection, the Agent **MUST** respond with `-32002` and set `data.sessionId` to the requested ID." (`docs/protocol/v2/draft/error.mdx:56`). Then: "`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on the connection. A session that does not exist gets `-32002`." (`docs/protocol/v2/draft/error.mdx:60`).

The text does not say whether the exception covers only the "not active" half of the MUST at `docs/protocol/v2/draft/error.mdx:56` or the whole rule. "A session that does not exist gets `-32002`" has no RFC keyword and does not mention `data.sessionId`. The session-titles page says: "A session that does not exist gets `-32002` (Resource not found), as for [unknown sessions](/protocol/v2/draft/error#unknown-sessions)." (`docs/protocol/v2/draft/session-titles.mdx:109`). That links back to the section whose MUST includes `data.sessionId`, but it has no keyword either.

v1 has the same text: "`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on the connection. A session that does not exist gets `-32002`." (`docs/protocol/v1/draft/error.mdx:57`). In v1 the umbrella rule is a SHOULD: "the Agent **SHOULD** respond with `-32002` and set `data.sessionId` to the requested ID" (`docs/protocol/v1/draft/error.mdx:53`). The v1 session-titles page says only: "A session that does not exist gets `-32002` (Resource not found)." (`docs/protocol/v1/draft/session-titles.mdx:103`).

## Session titles: agent obligations stated without keywords

Affects: v2 and v1.

These agent-side statements on the session-titles pages carry no RFC keyword:

- Empty title. v2: "A title the Agent doesn't accept gets `-32602` (Invalid params), with a message that explains why. Agents choose their own rules for a valid title. A title that is empty after normalization always gets this error." (`docs/protocol/v2/draft/session-titles.mdx:110`). v1 has the same text (`docs/protocol/v1/draft/session-titles.mdx:104`). The error page repeats it without a keyword: "So does a title the Agent rejects in `session/set_title`." (`docs/protocol/v2/draft/error.mdx:50`, `docs/protocol/v1/draft/error.mdx:47`).
- Renaming an existing session that is not active. v2: "The session to rename. It doesn't have to be [active](/protocol/v2/draft/session-setup#session-lifecycle) on this connection, so Clients can rename sessions they found through `session/list`." (`docs/protocol/v2/draft/session-titles.mdx:74-77`), and "The session has to exist, but it doesn't have to be active on the connection." (`docs/protocol/v2/draft/error.mdx:60`). v1: `docs/protocol/v1/draft/session-titles.mdx:69-71` and `docs/protocol/v1/draft/error.mdx:57`. Separately, "Agents **MAY** refuse to rename a session they can't safely update, such as a session that isn't saved, or one that another process holds and would overwrite." (`docs/protocol/v2/draft/session-titles.mdx:111`, `docs/protocol/v1/draft/session-titles.mdx:105`).
- Response timing: "The Agent responds once it has stored the title. If it can't store the title, it returns an error instead." (`docs/protocol/v2/draft/session-titles.mdx:85`, `docs/protocol/v1/draft/session-titles.mdx:79`).
- Title set during work. v2: "Clients **MAY** call `session/set_title` while the session has foreground work. Setting the title doesn't affect that work." (`docs/protocol/v2/draft/session-titles.mdx:118`). v1: "Clients **MAY** call `session/set_title` while a prompt turn is in progress. Setting the title doesn't affect the turn." (`docs/protocol/v1/draft/session-titles.mdx:112`). The MAY binds the Client. The agent-side "doesn't affect" has no keyword.

## `session/options` for an existing session that is not active: success has no keyword

Affects: v2 and v1 (session options, unstable).

v2: "`session/options` with the `sessionId` of a session that does not exist gets `-32002`, as for [unknown sessions](#unknown-sessions). The session only has to exist. It doesn't have to be active on the connection." (`docs/protocol/v2/draft/error.mdx:72`). v1 has the same text (`docs/protocol/v1/draft/error.mdx:71`).

The `-32002` case takes its strength from the unknown-sessions rule it refers to (v2 MUST, `docs/protocol/v2/draft/error.mdx:56`; v1 SHOULD, `docs/protocol/v1/draft/error.mdx:53`). That rule also covers a session that is "not active on the connection". The carve-out, "The session only has to exist. It doesn't have to be active on the connection.", has no RFC keyword. v2 uses the same wording for `session/fork`: "The source session only has to exist. It doesn't have to be active on the connection." (`docs/protocol/v2/draft/error.mdx:70`).

## `auth/status` `not_required`: no agent-side keyword that `session/new` will not fail with `-32000`

Affects: v2.

The states table defines "`not_required` | No authentication is needed, for example because the Agent uses a local model." (`docs/protocol/v2/draft/authentication.mdx:403`). The text after it says: "For `authenticated` and `not_required`, the Client can create a session. For `unauthenticated`, the Client can offer sign-in first. For `unknown`, a Client **MAY** call `session/new` and handle a `-32000` (Authentication required) error." (`docs/protocol/v2/draft/authentication.mdx:406`).

"The Client can create a session" is about the Client and has no keyword. No sentence binds the Agent not to fail `session/new` with `-32000` after it reported `not_required`. The general rule is in lower case: "When the Agent requires authentication, any request except `initialize`, `auth/login`, `auth/logout`, and `auth/status` may fail with `-32000` (Authentication required)." (`docs/protocol/v2/draft/authentication.mdx:197`).

## `auth/status_update` from an agent that did not advertise `auth.status`: not forbidden by a keyword

Affects: v2.

The authentication page grants the permission only to advertising agents: "Agents that advertise `capabilities.auth.status` **MAY** send `auth/status_update` at any time after `initialize`." (`docs/protocol/v2/draft/authentication.mdx:494`). The schema reference says: "Only sent by Agents that advertise the `auth.status` capability." (`docs/protocol/v2/draft/schema.mdx:2120`; same text in `schema/v2/schema.unstable.json` `#/$defs/AgentNotification`, line 6492). The `AuthStatusUpdateNotification` description repeats the MAY for advertising agents (`schema/v2/schema.unstable.json` `#/$defs/AuthStatusUpdateNotification`, line 9171). `AuthStatusCapabilities` says: "Supplying `{}` means the Agent supports the `auth/status` method and can send `auth/status_update` notifications." (`schema/v2/schema.unstable.json` `#/$defs/AuthStatusCapabilities`, line 3818).

No sentence says with an RFC keyword that an Agent which did not advertise `auth.status` **MUST NOT** send `auth/status_update`. "Only sent by" is descriptive.

## A request with `id: null` is rejected with `-32600`: no keyword

Affects: v2.

"Unlike base JSON-RPC, request IDs **MUST** be a string or an integer, never `null`." (`docs/protocol/v2/draft/overview.mdx:17-18`) binds the sender. The receiver side is: "A receiver rejects a message that has a `method` and an `id` of `null` with `-32600` (Invalid request) and `id: null`. It does not treat the message as a notification." (`docs/protocol/v2/draft/overview.mdx:20`). This has no RFC keyword.

## Error codes stated without keywords: tool-call and terminal cancel, session setup and list rejections

Affects: v2.

- Cancel of an unknown, final or non-cancellable item: "The Agent responds with `-32602` if the tool call is unknown, already final, or not cancellable." (`docs/protocol/v2/draft/tool-calls.mdx:465`). "The Agent responds with `-32602` if the terminal is unknown, has already exited, or is not cancellable." (`docs/protocol/v2/draft/tool-calls.mdx:621`). No RFC keyword.
- Cancel of an item that does not advertise `cancel`: "An Agent that implements the method answers `-32602`, not `-32601`, for an item that does not advertise it." (`docs/protocol/v2/draft/error.mdx:46`). No RFC keyword. The preceding unknown-method MUST (`docs/protocol/v2/draft/error.mdx:44`) is about `-32601`.
- General invalid parameters: "Malformed parameters and unsupported values get `-32602`. For example, an invalid `session/list` cursor, or in `session/set_config_option` an unknown `configId`, an invalid value, or a value `type` that is unsupported or doesn't match the option." (`docs/protocol/v2/draft/error.mdx:50`). No RFC keyword. The session setup and list rejections it covers are also keyword-less where they are defined:
  - "Malformed `replayFrom` values also result in `-32602`." (`docs/protocol/v2/draft/session-setup.mdx:221-222`)
  - "**MUST** be an absolute path. Agents reject a request with a relative `cwd` with `-32602`." (`docs/protocol/v2/draft/session-setup.mdx:616`; the MUST is about the value, the rejection has no keyword)
  - "Each server `name` **MUST** be unique within `mcpServers`. Agents reject duplicates with `-32602`." (`docs/protocol/v2/draft/session-setup.mdx:639`; same pattern)
  - `session/list` `cwd`: "Must be an absolute path. Agents reject a relative path with `-32602`." (`docs/protocol/v2/draft/session-list.mdx:66-67`)

  Some cases do have their own MUST: an invalid `session/list` cursor (`docs/protocol/v2/draft/session-list.mdx:159`), and `session/set_config_option` (`docs/protocol/v2/draft/session-config-options.mdx:250`).

## Background list: removing an item that never ended is not covered by a MUST

Affects: v2.

"**Items are announced before they are listed and finalized before they are removed.** The Agent **MUST** send a `terminal_update` for a terminal, a `tool_call_update` for a tool call, or a `subagent_update` for a child, before the first snapshot that lists it. When a terminal exits or a tool call ends, the Agent **MUST** send its `exitStatus` or final status before the snapshot that removes it." (`docs/protocol/v2/draft/prompt-lifecycle.mdx:220`).

The finalize-before-removal MUST applies only "When a terminal exits or a tool call ends". No MUST covers a snapshot that drops a terminal without `exitStatus` or a tool call that is not final. What covers that case is the snapshot rule, "A concrete list replaces the previous one" (`docs/protocol/v2/draft/prompt-lifecycle.mdx:217`), and a Client permission: "Once the session is `idle`, a Client **MAY** treat a `pending`, `in_progress`, or `paused` tool call, or a terminal without `exitStatus`, that is not in the latest reported list as abandoned." (`docs/protocol/v2/draft/prompt-lifecycle.mdx:230`).

## Failed lower-version repeated `initialize`: does the earlier initialization stay in effect?

Affects: v2.

Version-mismatch error: "If no supported version is less than or equal to the requested version, the Agent **MUST** reject `initialize` with error code `-32022`" (`docs/protocol/v2/draft/initialization.mdx:112`). "A version-mismatch error does not initialize the connection. The Agent **MUST NOT** begin version-specific operations on that connection, and the Client **SHOULD** close it and inform the user." (`docs/protocol/v2/draft/initialization.mdx:129`).

Repeating initialization: "The Client **MAY** repeat `initialize` any number of times before its first other request, waiting for each response before sending the next. The Agent handles each one like the first and treats the latest successful `initialize` as authoritative. A repeat that fails leaves the previous successful initialization in effect." (`docs/protocol/v2/draft/initialization.mdx:139`).

Take a repeated `initialize`, sent after a successful one, that asks for a version below every version the Agent supports. It fails with `-32022`. `docs/protocol/v2/draft/initialization.mdx:139` says the earlier initialization stays in effect. `docs/protocol/v2/draft/initialization.mdx:129` says a version-mismatch error does not initialize the connection and forbids version-specific operations on that connection. The text does not say which applies.

## New unstable surface: rewind, quota and `-32003` documentation gaps

Affects: v1 and v2, as noted per item. The session-rewind and quotas-and-limits RFDs are in the Draft stage (`docs/docs.json:220-221`, under the "Draft" group at `docs/docs.json:207`).

- **No docs page defines `session/rewind`.** Outside the generated schema reference (`docs/protocol/v1/draft/schema.mdx:1521`, `docs/protocol/v2/draft/schema.mdx:1564`), the draft docs only link the method to the Draft RFD: the cursor capability rows (`docs/protocol/v1/draft/prompt-turn.mdx:634`, `docs/protocol/v2/draft/prompt-lifecycle.mdx:988`), and in v2 the retry table and the unstable-features table (`docs/protocol/v2/draft/overview.mdx:296`, `docs/protocol/v2/draft/overview.mdx:363`). The behavioural MUSTs exist only in schema descriptions (`schema/v1/schema.unstable.json` `#/$defs/RewindSessionRequest`, line 8643; `#/$defs/SessionRewound`, line 6486; `schema/v2/schema.unstable.json` `#/$defs/RewindSessionRequest`, line 10608; `#/$defs/SessionRewound`, line 8907) and in the RFD. The RFD's plan promises pages: "Describe `session/rewind`, the cursor capability, and the `session_rewound` update on a draft Session Rewind page for each version, like the draft Session Fork pages." (`docs/rfds/session-rewind.mdx:231`).
- **The session-update tables omit `session_rewound`.** The v1 table (`docs/protocol/v1/draft/prompt-turn.mdx:14-36`) is followed by "This is the complete set of variants defined in the current draft [`SessionUpdate` schema]" (`docs/protocol/v1/draft/prompt-turn.mdx:38`). The v2 table (`docs/protocol/v2/draft/prompt-lifecycle.mdx:16-43`) is followed by "This is the complete set of standard variants defined in the current draft [`SessionUpdate` schema]" (`docs/protocol/v2/draft/prompt-lifecycle.mdx:45`). Neither table lists `session_rewound`, yet both schemas define it as a `SessionUpdate` variant (`schema/v1/schema.unstable.json` `#/$defs/SessionUpdate`, line 5264; `schema/v2/schema.unstable.json` `#/$defs/SessionUpdate`, line 7140). The client capability gating it is documented at `docs/protocol/v1/draft/initialization.mdx:321-328` and `docs/protocol/v2/draft/initialization.mdx:273-275`.
- **Clearing invalidated cursors.** The general rule: "The Agent can stop accepting a cursor at any time. It **SHOULD** then send a `cursor_update` that clears the cursor's `capabilities`, if the session is active on a connection." (`docs/protocol/v1/draft/prompt-turn.mdx:688-690`, `docs/protocol/v2/draft/prompt-lifecycle.mdx:1031-1033`). `SessionRewound` says: "The rewind invalidates the cursor that the update names and every cursor anchored to a removed entity. The Agent sends no `cursor_update` for them." (`schema/v1/schema.unstable.json` `#/$defs/SessionRewound`, line 6487; `schema/v2/schema.unstable.json` `#/$defs/SessionRewound`, line 8908). Neither text says whether the rewind-specific statement overrides the SHOULD.
- **`-32003` gating differs (v2).** The unstable-features table lists "`quota/status`, `quota/status_update`, `-32003` (Quota exceeded)" with negotiation "Agent `quota` capability" (`docs/protocol/v2/draft/overview.mdx:367`). The error page gives `-32003` with no capability condition: "A request or a prompt that fails because a quota limit was reached gets `-32003` (Quota exceeded)." (`docs/protocol/v2/draft/error.mdx:75`). The Draft RFD says: "An Agent MAY report `Quota exceeded` without advertising `quota`." (`docs/rfds/quotas-and-limits.mdx:489`). The v1 error page also states it without a gate (`docs/protocol/v1/draft/error.mdx:73`).
- **The v1 schema lacks `QuotaExceededErrorData`.** The v1 `ErrorCode` `-32003` entry says: "The error data is a [`QuotaExceededErrorData`]." (`schema/v1/schema.unstable.json` `#/$defs/ErrorCode`, line 4846). No `QuotaExceededErrorData` `$def` exists in `schema/v1/schema.unstable.json` or `schema/v1/schema.json`. v2 defines it (`schema/v2/schema.unstable.json` `#/$defs/QuotaExceededErrorData`, line 5898) and references it from `#/$defs/ErrorData` (line 5840).

## `session/fork` history rules carry no RFC keyword

Affects v1 and v2. The page states the fork's core guarantees declaratively, with no RFC keyword:

- Source unchanged: "The source session does not change." (`docs/protocol/v2/draft/session-fork.mdx:6`, `docs/protocol/v1/draft/session-fork.mdx:6`); "The source session does not change, and its cursors stay valid." (`docs/protocol/v2/draft/session-fork.mdx:107`, `docs/protocol/v1/draft/session-fork.mdx:101`).
- Fork contents: "The new session starts with everything before the fork point and nothing after it." (`docs/protocol/v2/draft/session-fork.mdx:113`, `docs/protocol/v1/draft/session-fork.mdx:106`); "With a `cursorId`, ... the new session's history is the source session's history before the cursor." (`docs/protocol/v2/draft/session-fork.mdx:119`, `docs/protocol/v1/draft/session-fork.mdx:112`); "The fork point does not move when the source session continues." (`docs/protocol/v2/draft/session-fork.mdx:125`, `docs/protocol/v1/draft/session-fork.mdx:118`).
- No cursor inheritance: "The new session does not inherit the source session's cursors." (`docs/protocol/v2/draft/session-fork.mdx:108`, `docs/protocol/v1/draft/session-fork.mdx:102`).

The only keywords in the section bind the no-`cursorId` case (`docs/protocol/v2/draft/session-fork.mdx:129`, `docs/protocol/v1/draft/session-fork.mdx:122`).

## "The new session does not inherit the source session's cursors" cannot be verified, because cursor ids are unique only within a session

Affects v1 and v2. `docs/protocol/v2/draft/session-fork.mdx:108` (v1: `docs/protocol/v1/draft/session-fork.mdx:102`) says the fork does not inherit the source's cursors. But a `cursorId` is "unique within the session and never reused for another position" (`docs/protocol/v2/draft/prompt-lifecycle.mdx:971`, `docs/protocol/v1/draft/prompt-turn.mdx:617`), so the same string may legitimately name a position in the fork too. A client cannot tell an inherited cursor from a coincidentally equal id, so accepting a source `cursorId` on the fork proves nothing.

## "SHOULD fork at the latest position it can" has no checkable outcome

Affects v1 and v2. `docs/protocol/v2/draft/session-fork.mdx:129` (v1: `docs/protocol/v1/draft/session-fork.mdx:122`): "Without a `cursorId`, the Agent chooses the position to fork at. ... it **SHOULD** fork at the latest position it can. The response does not report the position." "It can" leaves the achievable position to the agent, and the response does not report the chosen one, so no observation can show that a later position was possible.

## `session_message` participant rules exist only in the Completed Subagents RFD; the docs do not state them

Affects v1 and v2. The docs describe the two views of a message between sessions only as SHOULDs on reporting: "Agents **SHOULD** report each message as the incoming view in the child's transcript: a `session_message` with the outer `sessionId` set to the child and `senderSessionId` set to the parent." and "If the parent's conversation also records the message, Agents **SHOULD** report the outgoing view in the parent's transcript and link the two views with `senderMessageId` and `recipientMessageId`." (`docs/protocol/v1/draft/subagents.mdx:285-286`, `docs/protocol/v2/draft/subagents.mdx:266-267`).

The consistency rules for those views appear only in the Subagents RFD, which is Completed:

- "When both views carry references, they **MUST** name each other" (`docs/rfds/subagents.mdx:470`).
- "Known participant information must remain consistent with the enclosing transcript and earlier updates for that message. When both IDs are known, they identify different sessions and the outer `params.sessionId` matches one of them." (`docs/rfds/subagents.mdx:483-486`; lowercase "must", no RFC keyword).

The docs that absorbed the RFD do not restate that the two participants differ, that the outer `sessionId` is one of them, or that the two views' references agree.

## Replayed `session` references to unavailable sessions: the RFD exempts them, the docs do not

Affects v1 and v2. A `session` tool-call content item "**MUST** already be known through ordinary session setup or a `subagent_update` announcement" (`docs/protocol/v1/draft/tool-calls.mdx:349`, `docs/protocol/v2/draft/tool-calls.mdx:776`), and "The announcement rule applies again on every load or resume" (`docs/protocol/v1/draft/subagents.mdx:525`; v2: "on every resume", `docs/protocol/v2/draft/subagents.mdx:473`).

The Completed Subagents RFD exempts replayed references: "A replayed reference to a session that is not available follows the historical replay rules." (`docs/rfds/subagents.mdx:647-648`). The docs state no such exemption for `session` content, but they do exempt the analogous replayed `session_message`: "A recorded `session_message` can still be replayed with the participant IDs and content the Agent has, even when the other participant's association or history is unavailable." (`docs/protocol/v1/draft/subagents.mdx:542`, `docs/protocol/v2/draft/subagents.mdx:489`). Whether a replayed reference to an unavailable session is allowed is therefore unspecified in the docs.

## `annotations.lastModified` format has no RFC keyword

Affects v2. The docs define the format declaratively: "`lastModified` is the time the underlying resource was last modified, as an ISO 8601 string such as `2025-01-12T15:00:58Z`." (`docs/protocol/v2/draft/content.mdx:42`). The schema description uses a capitalized but non-uppercase "Should": "Should be an ISO 8601 formatted string (e.g., \"2025-01-12T15:00:58Z\"), as in MCP." (`schema/v2/schema.unstable.json:903`, `#/$defs/Annotations/properties/lastModified`). Neither is an RFC 2119 keyword.

## `planId` uniqueness has no RFC keyword, unlike sibling identifier fields

Affects v1 and v2. "A unique identifier for this plan within the session." (`docs/protocol/v2/draft/agent-plan.mdx:58`, `docs/protocol/v1/draft/agent-plan.mdx:59`); schema: "Unique identifier for a plan within a session." (`schema/v2/schema.unstable.json:7972`, `#/$defs/PlanId`). Other identifier fields state uniqueness with a keyword: "Each `methodId` **MUST** be unique within the list" (`docs/protocol/v2/draft/authentication.mdx:54`), "Identifier for this configuration option. **MUST** be unique within ..." (`docs/protocol/v2/draft/session-config-options.mdx:96`), "Each `groupId` **MUST** be unique within the option." (`docs/protocol/v2/draft/session-config-options.mdx:155`). Uniqueness is also not checkable by a client: a repeated `planId` denotes an update to the same plan (`docs/protocol/v2/draft/agent-plan.mdx:10`).

## `session/list` `cwd` filter: "Must be an absolute path" is not an RFC keyword

Affects v1 and v2. "Filter sessions by working directory. Must be an absolute path." (`docs/protocol/v2/draft/session-list.mdx:66`, `docs/protocol/v1/draft/session-list.mdx:87`) uses a capitalized but non-uppercase "Must", which RFC 8174 does not treat as a keyword (`docs/protocol/v2/draft/overview.mdx:8`). Compare `docs/protocol/v2/draft/session-setup.mdx:660`, where the same constraint on an MCP `command` reads "It **MUST** be an absolute path."

## Tool-call location `path` is described as absolute with no RFC keyword

Affects v2. `ToolCallLocation.path` is documented as "The absolute file path being accessed or modified" (`docs/protocol/v2/draft/tool-calls.mdx:805`), with no RFC keyword, while other agent-sent paths state it with one, e.g. "every `git_patch` path **MUST** be absolute" (`docs/protocol/v2/draft/tool-calls.mdx:670-673`).
