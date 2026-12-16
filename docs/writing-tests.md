# Writing requirements and tests

How to add a requirement and its conformance test. The id, tier and citation rules are in
[requirements.md](requirements.md); the prompt driver is in [mock-client.md](mock-client.md). The steps below are
the same for v1 and v2; substitute the version package (`src/tck/v1/` or `src/tck/v2/`).

## Adding a requirement and a test

1. Add a `Requirement(...)` to `_DECLARATIONS` in `src/tck/v{1,2}/requirements.py`: an id
   (`ACP-<AREA>-<NNN>`, see [Ids](requirements.md#ids)), a `Tier`, the capability gate if the tier is
   `CAPABILITY`, one-sentence `text`, and the upstream `citation` ([Citations](requirements.md#citations)). Take the
   rule from the spec text, not from memory of the protocol.
2. Write the test under `src/tck/v{1,2}/conformance/`, marked `@pytest.mark.requirement("ACP-...")`, with a
   docstring that starts with the id(s). Use `connected_agent()` from `_helpers.py` to spawn the agent; `async def`
   tests work without extra setup.
3. If the row applies only when the agent advertises a capability in `initialize`, add `@pytest.mark.capability(path)`
   (below). If the feature has no `initialize` marker, use an [`inferred:` gate](requirements.md#inferredfeature-gates)
   instead: no marker, and the test skips itself.
4. If the test sends a probe the agent is not expected to recognize, follow the [probe rules](#probes).
5. Run the [tests](testing.md). The registry tests (`tests/v{1,2}/test_registry.py`) fail if the id is not referenced by a
   test, if a test references an unregistered id, and, because they pin the id set and the per-tier id sets by
   hand, if you did not update those. `tests/v{1,2}/cli/_expectations.py` keeps hand-written tier sets that must
   match the registry too.
6. Add a non-conforming fixture that trips only the new row, and assert it in the CLI tests
   ([Fixtures](#fixtures), [CLI test layout](#cli-test-layout)).

## Markers

### `capability`

`@pytest.mark.capability("agentCapabilities.some.path")` makes the test SKIP with a "capability not advertised"
reason unless the path is advertised in the `initialize` result. The path is dotted from the result root, and the
row's `capability` field names the same path.

- By default the path is an *object marker*: advertised if the value is present and neither `null` nor `false`
  (so `{}` counts).
- `boolean=True` is for a plain boolean flag: advertised only if the value is exactly `true`.

See `capability_is_supported()` in `src/tck/common/plugin.py`. If `initialize` itself failed, a capability-gated
test FAILs rather than SKIPs, so a broken agent cannot score well by never advertising anything.

**Never pass an `inferred:<feature>` path to the marker.** That string is documentation only
([`inferred:` gates](requirements.md#inferredfeature-gates)); the marker would SKIP on every agent and the run would
false-PASS. `pytest.skip` inside the test instead, when the agent shows no use of the feature.
`tests/common/test_capability_markers.py` fails if a conformance test does it.

### `revokes`

`@pytest.mark.revokes("auth", reason=...)` marks a test that takes away something other tests rely on (today only
the logout tests). The common plugin moves every such test to the end of the run, after all other tests, keeping
collection order otherwise (also among the revoking tests themselves). Several may be collected. A revoking test that
runs after an earlier one may find that what was taken away stops it from setting up (for example, it can no longer
log in): it must then SKIP with a reason that says so, not FAIL. Do not use it for archiving or deleting the TCK's
own sessions.

## Probes

A probe is traffic the TCK sends that a conforming client would not.

- A custom method, notification or value must be `_`-prefixed (`_tck/does_not_exist`, `_tck_unadvertised_method`,
  `_tck_unknown`). The extensibility rule requires custom names to start with `_`, and the TCK holds its own probe
  traffic to it, so a probe cannot collide with anything the agent knows.
- A probe may break a rule that binds the client (send a relative `cwd`, an unadvertised `methodId`, an invalid
  block) **only where the spec defines the agent's answer to exactly that input**. Say so in the row text and the
  test docstring: which client rule is broken, why, and what the spec says the agent does.

## Error-code policy

Spec sentences that say an agent rejects something often do not carry an RFC keyword on the code, or do not name
it at all. Split the row accordingly:

- A `MANDATORY` or `CAPABILITY` row asserts **error versus success**: the request is rejected with a JSON-RPC
  error and not answered with a result (and, where it matters, nothing was inserted, loaded or created).
- The **exact code** is asserted in that row only where a MUST names it.
- A declarative or SHOULD-level code goes in a **separate `ADVISORY` row** with its own id. It SKIPs when nothing
  was rejected, since that is the other row's concern.

Examples, all in v2: `ACP-AUTH-208` (rejected) and `ACP-AUTH-210` (`-32602`); `ACP-SESSION-204` and
`ACP-SESSION-209`; `ACP-LIST-205` and `ACP-LIST-207`.

## SKIP or FAIL

A SKIP says "nothing was judged", so it must be honest.

- **SKIP** when a precondition legitimately does not hold, with a reason that says which: the capability is not
  advertised, the agent has no session to restore, the probe needs an advertised `authMethods` and there are none.
- **FAIL** when an agent defect breaks the test's own setup. If the agent cannot complete `initialize`, create a
  session or finish a turn, the rows that depend on it fail, they do not skip. An uncaught `AgentTimeout` or
  `AgentExited` is a FAIL.
- **Unavoidable races** SKIP rather than guess. A cancellation that could not land (the turn ended before
  `session/cancel` was sent, or a plausible self-reached stop reason arrived within the race window) SKIPs with
  "cancellation not exercised"; see [mock-client.md](mock-client.md#cancel-races). `--cancel-prompt` makes this
  less likely against a real agent (the child-cancel rows use `--subagent-cancel-prompt`, falling back to it).
- **`AUTH-GATED:`** in a SKIP message marks a test the agent's authentication requirement kept from running
  (`skip_if_auth_gated`, and `skip_if_login_times_out` for a login that never answers). It sets
  `blocked_by_auth`, which forces the run NOT CONFORMANT. A failed login inside an authentication row does not
  carry the marker and does not block the verdict.
  **An `ADVISORY` or `INFORMATIONAL` row never adds the marker**, since it must not decide the verdict. Every
  auth-caused SKIP in a test whose rows are all ADVISORY or INFORMATIONAL (a `-32000` to its own probe, a setup
  `session/new` or other request answered `-32000`, the `--auth-method` login in `connected_agent`/`login_if_needed`,
  a login that fails or never answers) SKIPs with the same reason, minus the `AUTH-GATED:` prefix. Tests do not
  choose: the plugin derives it from the test's `requirement` markers (`tck.common.plugin.auth_gate_prefix`), and the
  shared helpers (`skip_if_auth_gated`, `skip_if_auth_required`, `new_session`, `connected_agent`, `login_if_needed`,
  `skip_if_login_times_out`) raise through `tck.common.plugin.auth_skip`. A per-run connection shared by several tests
  re-raises the SKIP that ended it with `reraise_cached`, which rebuilds the message for each test, so a row's marker
  follows its own tiers and not those of the test that opened the connection. A test bound to any `MANDATORY` or
  `CAPABILITY` row keeps the marker for all of its SKIPs, so a test must not mix an ADVISORY or INFORMATIONAL row with
  a verdict-deciding one if the ADVISORY row's SKIPs should stay unmarked. Use the shared helpers (`skip_if_auth_required`
  with the method that answered `-32000`) in every test rather than a private `-32000` SKIP; the one exception is a
  failed login inside an authentication row.
  Any request except `initialize` and the `auth/*` ones may fail with `-32000` (v2 `authentication.mdx:197`), so a
  row that asserts on the reply to a session method (`session/list`, `session/close`, `session/delete`,
  `session/archive`, `session/resume`, `session/set_config_option`, `session/rewind`, `tool_call/cancel`, ...) or
  to `session/prompt` routes that reply through `skip_if_auth_required` first, never straight into its assertion. In
  v2 the helpers do it (`list_sessions`, `close_session`, `delete_session`, `set_config_option`, `resume_session`,
  `run_prompt` for the prompt and for a non-prompt `on_action` request); a caller that judges the rest of its row without
  that reply passes `skip_on_auth=False`. A call that runs inside a per-run shared connection must not SKIP there, so its
  rows call `skip_if_auth_required` on the stored reply instead.
- **`VERSION-MISMATCH:`** marks a test whose judgement depends on the agent speaking the targeted protocol version
  when it negotiated a different one (or rejected `initialize` with `-32022`). It sets
  `blocked_by_version_mismatch`, also forcing NOT CONFORMANT. Rows that judge only the negotiation outcome are
  judged normally and do not skip. Tests marked `@pytest.mark.negotiation` still run when `initialize` was
  rejected with `-32022`. Only v2's version-tolerant `ACP-INIT-*` rows carry it. v1 marks none: its negotiation
  rule ("respond with the latest version it supports") predates `-32022` and cannot judge a v2-only agent.

## Fixtures

`tests/fixtures/agents/v{1,2}/` holds fixture agents that the CLI tests run the TCK against.

- Pure stdlib, deterministic, offline. A fixture is launched as a standalone subprocess and shares code with its
  siblings through its directory's `_base.py`.
- `conforming.py` is the baseline. Every other fixture has **one defect** and trips exactly the row(s) named in its
  filename and docstring.
- The docstring lists the rows the fixture FAILs and any intended cascade (rows that fail as a consequence, and
  rows that deliberately do not).
- The CLI tests under `tests/v{1,2}/cli/` assert each fixture's **exact FAIL set**, so a change that moves a row
  for the wrong fixture is caught.
- Some tests scope the run with `-k` to the module(s) that own the ids they assert on. That flips the printed
  verdict to NOT CONFORMANT (every unselected MANDATORY row is NOT_TESTED). When a run is scoped, the fixture's
  docstring says its FAIL set holds "within its `-k` scope".
- Cover both sides: `conforming.py` (or a fixture that advertises the capability) PASSes the row, and the defect
  fixture FAILs it.
- A conforming fixture that answers some methods with `-32000` (`session_methods_require_auth.py`,
  `methods_require_auth_full.py`, which gates the methods named in `TCK_FIXTURE_GATED_METHODS`) has no FAIL: the rows
  that need a gated method SKIP. The marked SKIPs set `blocked_by_auth`, so its verdict is still NOT CONFORMANT.

### CLI test layout

The CLI tests for the rows of `src/tck/vN/conformance/test_X.py` live in `tests/vN/cli/<domain>/test_X.py`. Both
versions have the same domains, and CI runs each domain as its own job:

| Domain | Conformance modules |
|---|---|
| `connection_setup` | `transport`, `initialize`, `authentication`, `quota` |
| `wire_format` | `jsonrpc`, `batch`, `errors`, `extensibility`, `enums`, `content` (v2 only), `diagnostics`, `informational` |
| `session_lifecycle` | `session`, `session_capabilities` (except replay), `session_titles` |
| `session_replay` | `session/load` and `session/resume` replay (`test_load.py`, `test_resume.py`), `cursors`, `rewind`, `session_fork` (v1 only) |
| `session_config` | `session_config`, `initial_config`, `session_options`, `slash_commands` |
| `prompt_turn` | `prompt`, `prompt_capabilities`, `prompt_suggestions`, `idempotency`, `background`, `plan`, `cancel` |
| `tool_calls` | `permission(s)`, `patches`, `item_controls` |
| `client_capabilities` | `client_capabilities` |
| `subagents` | `subagents`, `subagent_controls` |
| `conforming_agents` | full runs of the conforming fixtures (`test_conforming.py`) |
| `tck_runner` | `acp-tck` itself: its command line and `--report-json` |

A test goes with the module whose rows it asserts on. Helpers shared by several domains live in
`tests/vN/cli/_runner.py` (`_run_cli`, the summary-table parsers) and the shared id sets in
`tests/vN/cli/_expectations.py`; a helper one domain uses stays in that domain. Every directory is a package
(`__init__.py`), so the two versions can use the same file names; import the shared modules relatively
(`from .._runner import _run_cli`). A new domain needs the same directory in both versions: CI lists the domains
from the directories and fails if the two versions differ.
