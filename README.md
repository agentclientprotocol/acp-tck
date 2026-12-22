# acp-tck

![Status: experimental](https://img.shields.io/badge/status-experimental-orange)
[![Latest release](https://img.shields.io/github/v/tag/agentclientprotocol/acp-tck?sort=semver&label=release+tag)](https://github.com/agentclientprotocol/acp-tck/tags)

A Test Compatibility Kit for the [Agent Client Protocol](https://agentclientprotocol.com) (ACP). It launches an agent
implementation as a stdio subprocess, drives it through the protocol - initialize, session lifecycle, prompt turns,
cancellation, error handling, transport hygiene - and reports which requirements pass, fail, don't apply, or were never
exercised.

Targets **v1** by default, with an opt-in **v2** suite via `--protocol-version 2`.
Both **v1** and **v2** target unstable spec versions (v1-unstable is a superset of v1-stable, so any v1-stable compatible agent will be judged CONFORMANT).

See ["What is covered"](#what-is-covered) below for the exact per-version breakdown.

> [!NOTE]
> This project is in an experimental state. It does not provide 100% coverage. Requirements, CLI options, the JSON
> report format, and verdicts may change without notice, and a result from this TCK is not an official statement of ACP conformance.
> v2 is in Preview upstream (schema `2.0.0-beta.N`). The v2 suite checks the v2 *draft* pages and the unstable schema, which may still change, so it is especially likely to change.

## Install and run

Needs [uv](https://docs.astral.sh/uv/); it fetches Python 3.14 if you don't have it. Run the TCK straight from GitHub,
with no checkout:

```bash
uvx --from git+https://github.com/agentclientprotocol/acp-tck@<release tag> acp-tck [args] -- <agent command> [agent args...]
```

Replace `<release tag>` with a tag from [the tags page](https://github.com/agentclientprotocol/acp-tck/tags) (the
latest is on the badge above), or a commit SHA, so results are reproducible. Without `@...`, uv runs the latest
`main`, and may keep reusing a cached copy of it until you pass `--refresh`.

To keep `acp-tck` on your PATH instead:

```bash
uv tool install git+https://github.com/agentclientprotocol/acp-tck@<release tag>
acp-tck [args] -- <agent command> [agent args...]
```

Everything after `--` is the agent's own command line, launched as a stdio subprocess - a fresh process per test, so one
crash can't cascade into unrelated failures. To run the TCK from a checkout instead, see
[`docs/development.md`](docs/development.md#running-the-tck-from-source).

### Examples

Run the v1 suite against an agent from inside its own project directory, using defaults for everything else:

```bash
uvx --from git+https://github.com/agentclientprotocol/acp-tck@<release tag> acp-tck -- node ./dist/index.js
```

Run the v2 suite with a scratch working directory for the agent, longer timeouts (real
agents are slower than the TCK's own fixtures), and the full JSON report written for later inspection:

```bash
uvx --from git+https://github.com/agentclientprotocol/acp-tck@<release tag> acp-tck \
  --protocol-version 2 \
  --agent-cwd /tmp/acp-tck-wd \
  --timeout 90 --test-timeout 300 \
  --report-json report.json \
  -- node /path/to/some-agent/dist/index.js
```

## Options

### `--protocol-version {1,2}`

Selects which protocol version's conformance suite to run (default `1`); see ["What is covered"](#what-is-covered) for
what each suite checks. If the agent under test never actually negotiates the requested version, version-dependent tests
are `SKIPPED` with a `VERSION-MISMATCH` hint and the run is forced `NOT CONFORMANT` - symmetrically for both directions
(a v1-only agent run under `--protocol-version 2`, or a v2-only agent run under `--protocol-version 1`).

### `--agent-cwd DIR`

Working directory for the agent process (default: inherit from the `acp-tck` process itself). Useful when the agent
expects to be launched from within a particular project or workspace directory.

### `--agent-env KEY=VAL`

An environment variable overlaid on the agent's process environment. Repeatable - pass the flag once per variable to set
several.

### `--timeout S`

Deadline in seconds (default `30`). A prompt turn gets it as a whole-turn deadline: the turn must end within it, however
much the agent streams. Any other request gets it as the wait for its single response. An agent that misses it is
treated as unresponsive.

### `--startup-timeout S`

Deadline in seconds for the agent's very first response (default `30`), kept separate from `--timeout` so a
slow-starting agent (e.g. one doing heavyweight initialization work) doesn't force every later response deadline to be
raised too.

### `--test-timeout S`

Wall-clock deadline in seconds for a single test, regardless of its own internal timeouts (default `120`). Guards
against a test that would otherwise hang indefinitely - e.g. an agent that stops responding partway through a multi-step
exchange. On expiry the test fails with a message identifying the watchdog, and the agent process is still shut down
normally.

### `--cancel-prompt TEXT`

Prompt text the cancellation tests send, replacing the default (a request for a long, detailed explanation). Pick
something that keeps a real agent busy long enough for `session/cancel` to land while the turn is still in flight -
otherwise those tests report `SKIPPED` ("cancellation not exercised"), which means exactly that, not a conformance
failure.

Protocol version 2 also uses it for the `tool_call/cancel` and `terminal/cancel` tests (`ACP-TOOLCANCEL-*`,
`ACP-TERMCANCEL-*`), which judge only an agent that advertises `capabilities.cancel` on a tool call or terminal that is
still running. The TCK sends this prompt, watches for such an item (for up to `--timeout` seconds, or until the turn
ends), cancels the first tool call and the first terminal it finds, then sends `session/cancel` for the turn. Once a
tool call (or terminal) has advertised `cancel`, it also sends one `tool_call/cancel` (`terminal/cancel`) for an id no
update announced and one for the first live item of that kind that does not advertise `cancel`, which the agent must
reject. After an accepted cancel, once the item reports a final status, it sends one more cancel for it, which the agent
must also reject (`ACP-TOOLCANCEL-210`/`ACP-TERMCANCEL-210`). After an answered cancel it also re-sends the
`tool_call/cancel` (`terminal/cancel`) request with an unknown `sessionId` (`_tck_unknown_session`), which must get
`-32002` (`ACP-TOOLCANCEL-212`/`ACP-TERMCANCEL-212`). With the default essay prompt an agent essentially never
has such an item, so those tests report `SKIPPED` ("no tool call advertised `capabilities.cancel` while still live"). To
exercise them, choose a prompt that makes the agent start a long-running cancellable command or background task.

The subagent cancellation tests use it too unless `--subagent-cancel-prompt` is given (below).

### `--subagent-cancel-prompt TEXT`

Prompt text for the child-cancel turn, replacing `--cancel-prompt` there (default: `--cancel-prompt`). It drives
`ACP-SUBAGENT-016`/`017` (both versions) and, in version 2, `ACP-SUBAGENT-202`/`204` (a cancelled child's pending
requests are withdrawn) and the child tool call and terminal rows `ACP-TOOLCANCEL-203`/`ACP-TERMCANCEL-203`. They judge
an agent that exposes a child that advertises `capabilities.cancel` (or has a tool call or terminal that does). The TCK
sends this prompt, cancels such a child with `session/cancel` for its `sessionId`, then cancels the turn itself. Choose
a prompt that makes the agent delegate to a long-running subagent; with the default essay prompt they report `SKIPPED`
("no child advertised `capabilities.cancel` while reported running"). A prompt that produces no child leaves them
`SKIPPED`.

### `--subagent-prompt TEXT`

Prompt text for the turn on the connection that advertises `clientCapabilities.subagents`, replacing a short built-in
text (default: unchanged). That one turn is what the `ACP-SUBAGENT-*` rows and `ACP-LIST-004` judge (in version 1 also
`session/load` replay when the agent supports it); after it, the TCK probes the announced children directly (requests
naming a child, `session/fork`/`close`/`delete` of a child, `session/list`). Without a child they report `SKIPPED`, so pick a
prompt that makes the agent delegate to a subagent. A prompt that produces no child leaves them `SKIPPED`, since
exposing subagents is optional.

The turn must finish within `--timeout` as a whole, like any prompt turn, and an agent that does not fails the dependent
rows instead of skipping them. A real delegating turn is often slower than the default, so raise `--timeout` (and
`--test-timeout`, which also bounds it) when you use this option.

In version 1 the same connection and turn also judge `ACP-CLIENTCAP-001`..`003`. A prompt that makes the agent do real
work there may provoke `fs/*`, `terminal/*` or elicitation requests the connection never advertised, which fails those
rows.

In version 2 the text also drives turns of its own, each on its own connection and bound by `--timeout` the same way:
`ACP-SUBAGENT-203` prompts it and closes the session once a child permission request is held, and
`ACP-RESUME-223`..`226` prompt it before the `session/resume` whose replay they judge. Without the option those rows use
an ordinary prompt; `ACP-RESUME-223`, `225` and `226` then need a child to judge and report `SKIPPED` without one.

### `--auth-method ID`

Authenticates with this method id (one advertised in `initialize`'s `authMethods`) right after `initialize`, before any
session-dependent test runs. Needed for any agent that gates `session/new` behind authentication - without it,
session-dependent tests report `SKIPPED` with an "AUTH-GATED" hint and the run is forced `NOT CONFORMANT`, since those
requirements were never actually exercised. The same holds for an agent that gates only some requests (such as
`session/list`) with `-32000`: the rows that need them SKIP, they do not FAIL.
ADVISORY and INFORMATIONAL rows SKIP for the same reason without the `AUTH-GATED` marker, so they never force
that verdict.

If the login never answers within the timeout (an interactive login may stay pending), the tests SKIP with
`AUTH-GATED:` and a hint instead of failing, and the run is blocked the same way. Use a non-interactive method or raise
the timeouts.

### `--allow-logout`

Opts in to actually calling logout against the agent under test (`ACP-AUTH-004`): `logout` on v1 and `auth/logout`
on v2. Off by default because it may revoke the operator's own credentials for whatever account the agent is
authenticated as; without it, the logout requirements report `SKIPPED` instead of exercising the method. With it,
the logout tests (`ACP-AUTH-004`, and in version 2 also `ACP-AUTH-211`, which logs out twice) run last, after every
other test. A
`SKIPPED` `CAPABILITY`-tier requirement doesn't affect conformance - only a *failed* one does - so omitting
`--allow-logout` never by itself makes a run `NOT CONFORMANT`.

### `--close-grace S`

Grace period in seconds budgeted at each stage of the shutdown ladder (close stdin, then `SIGTERM`, then `SIGKILL`) when
tearing down the agent process after a test (default `2.0`). Each stage stops early as soon as the agent actually exits,
rather than always waiting out the full grace period, so raising this only matters for a slow-to-exit agent.

### `--report-json PATH`

Writes the full JSON report to `PATH` - see ["Reading the report"](#reading-the-report) below for its shape.

### `-k EXPR`

Runs only tests matching a pytest `-k` expression.

### `-v`

Verbose pytest output.

### `--version`, `--help`

Print the installed `acp-tck` version, or usage help, and exit.

## Reading the report

The terminal output groups every requirement by tier and prints its aggregated status, followed by per-tier counts and a
`VERDICT: CONFORMANT` / `VERDICT: NOT CONFORMANT (...)` line. `--report-json PATH` writes the same information as JSON,
plus failure diagnostics:

- `agent_command`, `agent_info`, `agent_capabilities`, `protocol_version`, `schema_revision`, `tck_version`,
  `started_at`/`finished_at`.
- `requirements`: one entry per requirement, always - including ones no test ever ran (`status: "NOT_TESTED"`) - with
  its tier, spec citation, aggregated status, and every bound test's outcome (`nodeid`, `status`, `message`,
  `duration_s`, `properties`). A `FAIL` outcome additionally carries `transcript` (the full wire traffic for that test)
  and `stderr` (truncated to the last 20 kB), so a failure is diagnosable from the JSON alone.
- `verdict`: `{"conformant": bool, "blocked_by_auth": bool, "blocked_by_version_mismatch": bool, "tier_counts": {...}}`.

## The tier / status / verdict model

(The contract for how requirements are named, tiered and counted is in [`docs/requirements.md`](docs/requirements.md).)

### Tier

Every requirement has a **tier**

#### MANDATORY

A spec MUST. A failure or an untested `MANDATORY` requirement makes the run non-conformant.

#### CAPABILITY

Only applies if the agent advertised the relevant capability in `initialize`; otherwise it's reported
`SKIPPED` ("not applicable"), which does **not** affect conformance. If the agent *did* advertise it, though, a failure
does count against conformance - advertised capabilities must work.

#### ADVISORY

A spec SHOULD. Always reported, never affects the verdict.

#### INFORMATIONAL

Spec silent, or reference implementations disagree. The test never asserts on the probed behaviour itself; it records
what was observed via `record_property`, and that note is surfaced alongside the status in both the terminal table (e.g.
`ACP-INFO-PARSE-001   PASS  (silent; conn after: usable (sessionId=...))`) and the JSON report's
`properties` field. It can still `FAIL` if the prerequisite handshake it rides on top of (e.g. `initialize`, or the
`session/new` a probe needs) itself fails - that is a real conformance problem the probe correctly surfaces, not a
probe bug. Never affects the verdict either way.

### Status

Each test produces one of `PASS` / `FAIL` / `SKIPPED`; a setup/teardown error (including a harness-level agent timeout
or crash) is reported as `FAIL`. A requirement's status is the worst across every test bound to it (`FAIL` > `PASS` >
`SKIPPED`); a requirement no test ever ran is `NOT_TESTED` - deliberately counted as a failure for the `MANDATORY` tier
(see "Verdict" below), so a dead agent that never gets past `initialize` can't score 100% by starving every other check
of a record.

### Verdict

`conformant` is `true` iff there is no `MANDATORY` `FAIL`, no `MANDATORY` `NOT_TESTED`, no `CAPABILITY`
`FAIL`, the run was not `blocked_by_auth` (i.e. no session-dependent test was skipped because the agent requires
authentication and no `--auth-method` was given - see ["Options"](#options) above), and not
`blocked_by_version_mismatch` (i.e. no version-dependent test was skipped because the agent under test never actually
negotiated the `--protocol-version` this run targets - checked for both v1 and v2 runs).

### Exit code

`0` iff `conformant`, `1` otherwise (including "the agent never responded to anything" - every
`MANDATORY` requirement ends up `FAIL`/`NOT_TESTED`, but the run still completes and still writes a report). No agent
command after `--` is a usage error (`2`).

## Protocol scope

For opt-in checks of a client's **stored v2 entity metadata**, see the separate
[client metadata adapter runner](docs/client-metadata.md). It feeds deterministic
updates into a client-supplied adapter and checks snapshots, including retention of
untouched keys. It does not contribute to the agent conformance verdict below.

The codebase is structured as a version-agnostic core plus one package per protocol version (`src/tck/common/` +
`src/tck/v1/` + `src/tck/v2/`, see [`docs/development.md`](docs/development.md#layout)), so each version's suite does
not require forking the harness, report model, or pytest plugin. ACP **v1** is the default. ACP **v2** is available
via `--protocol-version 2`. For the precise, current requirement set, `src/tck/v{1,2}/requirements.py` is the source
of truth.

## What is covered

### v1

v1 is checked against the upstream *draft* v1 schema (the unstable superset, including RFD-gated fields and methods).
Those extras are optional for agents, but are validated against the draft shapes when used. The schema is pinned to the
spec commit recorded in `src/tck/v1/schema/VENDORED.md`.

- `initialize` handshake and version negotiation, including the unsupported-version probe (`ACP-INIT-003`)
- Session lifecycle: `session/new` (including stdio MCP servers: accepted and connected to), `session/load`,
  `session/resume`, `session/list`, `session/delete`, `session/close`, `session/archive`/`unarchive`,
  `session/fork` without a cursor (it succeeds, the new session is active, an unknown source gets `-32002`, `fork` comes
  with `loadSession`, the source session stays unchanged), `session/set_title` (including a rename during a turn), `additionalDirectories` (absolute in `session/list`),
  `systemPrompt` (a refusal is `-32602`)
- `session/prompt` turns and `session/cancel`, including the cancellation race handling described above
- Session `modes` and `configOptions`, `session/options` (including for an inactive session and an unknown one), and
  initial `configOptions` values on session setup (including a `boolean` entry with a string value)
- Prompt content capabilities (`image`/`audio`/`embeddedContext`)
- Permission requests (a rejected or unrecognised answer is not approval) and plan updates (markdown plans with an
  absolute `path`)
- Prompt suggestions (`prompt_suggestions_update`) and session cursors (`cursor_update` anchors, a fork-capable cursor
  announced at the end of each turn and replay, and `session/fork` rejecting a cursor the agent never issued and
  forking at the end-of-turn cursor with a fork point that stays fixed; `session/fork` also rejects a cursor that
  only advertises `rewind`)
- Session rewind (unstable): `session/rewind` has no agent capability, so an agent that announces a cursor
  advertising `capabilities.rewind` to a client that advertised `session.rewind` is held to it: a cursor it never
  issued, or one that lacks `rewind`, gets `-32602`; a successful rewind is preceded by `session_rewound` naming the
  cursor; repeating it gets `-32602`; and no update follows for a removed entity (`ACP-REWIND-*`, which SKIP when
  the agent announces no such cursor)
- Authentication surface: `authMethods` (including `terminal` methods when the client enables them), `authenticate`,
  `logout`, `auth/status` (also after `session/new`) and `auth/status_update` (sent after a login that changes the
  status, never repeated, `not_required` and `authenticated` consistent with `session/new` and `accounts`)
- Quota (unstable): an agent that advertises `quota` must answer `quota/status` after `initialize` with a valid
  snapshot, not `-32601` (`ACP-QUOTA-001`), and should not send a `quota/status_update` equal to the previous update
  (`ACP-QUOTA-003`, which SKIPs with fewer than two updates; a `quota/status` response is not an update)
- Client-capability negatives: the agent must never call `fs/*`, `terminal/*`, or `elicitation/create`, or send
  notice, compaction, plan, subagent, prompt-suggestion, cursor or `session_rewound` updates (or a cursor advertising
  `capabilities.rewind`), when the client didn't advertise the matching capability (`ACP-CLIENTCAP-001`..`011`; a
  `plan: null` client counts as not advertising `plan`)
- Subagents: over a connection that advertises `clientCapabilities.subagents`, an agent that exposes a
  child must announce it before any traffic for it, keep the association and `session` references consistent, report
  absolute directories and schema-valid state, reject requests that name a child, and never list one in `session/list`
  (`ACP-SUBAGENT-*`, `ACP-LIST-004`; they SKIP when the agent exposes no child)
- Error codes: unknown sessions (`session/set_title` and `session/status` included, and an empty title), requests before `initialize`,
  unadvertised methods, unknown modes and config values, reserved-range codes
- Extensibility and hygiene: `_`-prefixed custom methods must get a response (`ACP-EXT-001`), custom notifications
  are ignored, `_meta` passthrough, agent-sent W3C trace-context `_meta` keys (`traceparent`, `tracestate`,
  `baggage`) carrying trace-context values (`ACP-META-002`, SKIPs when the agent emits none), unknown top-level keys
  (including on error objects), error message shape and `-32602` for invalid params
- Transport/JSON-RPC hygiene: stdio framing, envelope validation, unrecognised-method handling, no replies to
  notifications, `$/cancel_request` (unknown ids, and an in-flight `session/prompt`)
- `INFORMATIONAL` probes (reported only, spec silent or reference agents disagree): malformed JSON, structurally-invalid
  requests, stderr volume, shutdown promptness
- Not yet covered: the agent's use of advertised `fs/*` and `terminal/*` client capabilities (only the negatives
  above)

### v2

v2 is in Preview upstream (schema `2.0.0-beta.N`). The TCK checks the v2 *draft* pages and the unstable schema, which may
still change, and the unstable schema includes RFD-gated fields and methods. Those extras are optional for agents, but are
validated against the draft shapes when used. The schema is pinned to the spec commit recorded in
`src/tck/v2/schema/VENDORED.md`.

- `initialize` and version negotiation, including a v2-only agent's required behavior when asked for `1`, and the
  initialization rules (requests before `initialize`, repeated `initialize`: one repeated after another request is
  rejected with `-32600`, and a failed repeat, `-32022` included, leaves the earlier initialization in effect)
- `session/new` baseline, MCP server config (a dead MCP server does not fail `session/new`; a relative stdio
  `command` is rejected with `-32602`), `additionalDirectories`, `systemPrompt` (an unsupported mode or content block
  is rejected with `-32602`), and the state of a new session that is not idle (reported after the response)
- Core `session/prompt` turn/`state_update` lifecycle (turn completion via `state_update`, not the prompt response;
  an `error` idle carries its `error`), prompts sent during active work, and background work lists
- `session/cancel` (confirmed via a terminating `cancelled` idle `state_update`), including a turn blocked on a
  permission request, a prompt sent right after `session/cancel` (accepted, never rejected or cancelled by it, and
  its turn does not end before the cancelled idle), and `$/cancel_request`
- Prompt content capabilities (`image`/`audio`/`embeddedContext`), and rejection of unknown or unadvertised content
- Prompt `idempotencyKey` (a retry returns the original `messageId` without a second insertion; a key is scoped to its
  session, a fork of it included), prompt suggestions, and skills (`skill` commands and prompt blocks)
- `session/request_permission` flow (a selected `reject_once`, an unoffered or stale `optionId`, an unknown outcome
  or an error answer is never approval; `in_progress` after a grant) and tool-call status rules, `tool_call/cancel`
  and `terminal/cancel` (including `-32002` for a session no one created)
- Subagents: child announcement, mirroring and idle state, requests that name a child (including a `session/fork` of
  one, which is rejected), `session/list` never returning one, a cancelled parent's foreground children confirming
  with a `cancelled` idle, pending child requests withdrawn when the parent is closed or the child is stopped, and
  children in resume replay (`ACP-SUBAGENT-*`; they SKIP when the agent exposes no child)
- Agent -> client method rules (including the `_`/`$/`-prefix extensibility rule)
- Client-capability negatives: the agent must never request `elicitation/create` in a mode the client didn't
  advertise, or send a prompt suggestion, a `skill` command entry, `session_rewound` or a cursor advertising
  `capabilities.rewind` when the client didn't advertise the matching `session.*` capability (`ACP-CLIENTCAP-*`)
- stdio transport and the JSON-RPC envelope (request ids, `id: null` requests rejected with `-32600`, no batching: JSON
  arrays are rejected)
- Session management: `session/resume` (including replay ordering and `replay_complete`), session cursors,
  `session/list` (most recent first, absolute `additionalDirectories`), `session/set_title` (unknown-session and empty-title errors, stored and listed titles, a rename during a
  turn, a repeated rename), `session/close`/`delete`, `session/fork` (with or without a cursor, `"cursorId": null`
  included; the source session stays unchanged, a fork at a cursor keeps its fork point, and the agent should announce
  a fork cursor at the end of each turn and replay; `session/fork` also rejects a cursor that only advertises
  `rewind`), `session/archive`/`unarchive`,
  `session/set_config_option` (retries, changes during a turn, a `boolean` set with a string)/`configOptions` (unique ids,
  `_`-prefixed custom types), `session/options` (including for an inactive session) and initial `configOptions` values,
  slash commands (custom command and input types must be `_`-prefixed)
- Session rewind (unstable): `session/rewind` has no agent capability, so an agent that announces a cursor
  advertising `capabilities.rewind` to a client that advertised `session.rewind` is held to it: a cursor it never
  issued, or one that lacks `rewind`, gets `-32602`; a successful rewind is preceded by `session_rewound` naming the
  cursor; repeating it gets `-32602`; and no update follows for a removed entity (`ACP-REWIND-*`, which SKIP when
  the agent announces no such cursor)
- Authentication: `authMethods`, `auth/login` (also sent again after a successful one) and `auth/logout`, `auth/status`
  and `auth/status_update` (sent after a login that changes the status, never repeated, `not_required` and
  `authenticated` consistent with `session/new` and `accounts`)
- Quota (unstable): an agent that advertises `quota` must answer `quota/status` after `initialize` with a valid
  snapshot, not `-32601` (`ACP-QUOTA-001`), and should not send a `quota/status_update` equal to the previous update
  (`ACP-QUOTA-003`, which SKIPs with fewer than two updates; a `quota/status` response is not an update)
- Keyed upsert/patch semantics (messages, tool calls, terminals), diff and `git_patch` paths and operations (a patch's
  Git headers must agree with its `changes`), tool-call location paths, markdown plan paths, open-enum emitter rules
  (custom values must be `_`-prefixed, including content block types, `Role` and `IconTheme`), and content hints
  (an icon's `sizes`, `annotations.lastModified`; `ADVISORY`)
- Error codes (unknown sessions, `session/status` of an unknown session included, unadvertised methods such as
  `auth/status`, `session/set_title`, `quota/status` and `session/status`, reserved ranges), extensibility/`_meta` (including trace
  context keys), schema hygiene, error shape, shutdown promptness
- `INFORMATIONAL` probes: malformed JSON, structurally-invalid requests, stderr volume, how a prompt sent during active
  work is handled, `session/cancel` with no foreground work, and how `background` lists name process-backed work and
  fare under `session/cancel`

## Contributing / docs

Contributor docs are in [`docs/`](docs/README.md): repo layout, setup and conventions; requirement ids, tiers and
citation rules; how to add a requirement and its test; the mock-client prompt driver; the harness API; and how to
update the TCK to a new spec revision. Coding agents also read [`AGENTS.md`](AGENTS.md).
