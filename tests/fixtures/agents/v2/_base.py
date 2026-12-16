"""Shared core for the conforming ACP v2 fixture agent.

Not part of the installed `tck` package: fixture scripts are launched as standalone
subprocesses (`python .../conforming.py`), so they import this module by inserting their own
directory onto `sys.path` rather than a package-relative import. Independent of v1's `_base.py`.

Wire shapes come from the vendored `src/tck/v2/schema/schema.unstable.json` -- verify against it,
not memory, before changing a field name. v2 renames vs. v1: the agent's identity is `info` (not
`agentInfo`) and its capabilities are `capabilities` (not `agentCapabilities`).

Negotiates as a v2-only endpoint (`_handle_initialize`): a malformed `protocolVersion` gets
`-32602`, one below 2 gets `-32022` with `data: {requested, supported: [2]}`, and 2 or above
selects 2. A failed `initialize` leaves the connection uninitialized: every other request gets
`-32600` and notifications are ignored (`_require_initialize`), until a retried `initialize`
succeeds. A second `initialize` is handled like the first until another request arrives; after
that it gets `-32600` (initialization.mdx:135-141, error.mdx:66). The agent sends nothing while
uninitialized.

Implements the full `capabilities.session` baseline (advertising `session`, even as `{}`, commits
the agent to `session/new`, `list`, `resume`, `close`, `prompt`, `cancel`, `update`), plus:

- `__hang__` cancel sentinel (as in v1's `conforming.py`): a prompt that is a single `__hang__`
  text block withholds its terminating idle update until `session/cancel` (`_handle_cancel`) or
  `session/close` (`_handle_close_session`) arrives. It runs before `_mid_turn_action`,
  preempting it for that prompt only. A prompt arriving while a session hangs is held, not
  inserted (`_prompt_while_busy`), and `session/cancel`/`session/close` answer every held prompt
  `-32800` (`_cancel_held_prompts`) before the handler runs, so a fixture overriding
  `_handle_cancel`/`_handle_close_session` keeps that behaviour.
- No batches (`transports.mdx:67`): any top-level JSON array line (empty or not) is rejected with
  one `-32600`/`id: null` object and no element is processed (`_handle_batch`, the hook that
  array-handling defect fixtures override).
- `session/resume` replay: each `session/update` is recorded per session (`_record_history`);
  `replayFrom: {"type": "start"}` replays it verbatim, omitted/`null` replays nothing, and any
  other or malformed cursor gets `-32602` (`_replay_from_rejection`). A resume with
  `replayFrom: {"type": "start"}` ends the replay with one `replay_complete`
  (`_send_replay_complete`, session-setup.mdx:378-380), before the session info and the snapshot.
  Every successful resume sends a `session_info_update` (`_send_resume_session_info`) and a current-state `state_update`
  (`_send_resume_snapshot`) before the response. Resume
  accepts a session that is live or closed on this connection (the routes
  `_helpers.obtain_resumable_session` tries first), and answers any other id with `-32002`
  (`_unknown_session`). The first `*_chunk` update for a `messageId`
  is preceded by a synthesized whole-message primer (`content: []`), which keeps history
  schema-correct for chunk-emitting subclasses. Each step is an overridable hook so the
  `resume_*.py` defect fixtures can break exactly one.
- `session/close` keeps the session in `session/list` (resumable) but refuses further prompts.
  `session/delete` (only when `capabilities.session.delete` is advertised, else `-32601`) removes
  it entirely, first cancelling a hanging `__hang__` turn as close does; an unknown id succeeds
  silently.
- `session/archive`/`session/unarchive` (only when `capabilities.session.archive` is advertised,
  else `-32601`): archiving closes an active session first (cancelling a hanging `__hang__` turn
  before the response, `_close_for_archive`) and flags it archived; both are idempotent and an id
  that is neither live nor closed is `-32002` (`_unknown_session`). With the capability,
  `session/list` reports a boolean `archived` on every session, honours the `archived` filter
  (`exclude`/omitted, `include`, `only`) and rejects any other value with `-32602`
  (`_archive_filter_rejection`); `session/delete` also forgets the flag.
- A message with a `method` and `"id": null` is one Invalid Request: `-32600` with `id: null`, never
  dispatched and never treated as a notification (`_handle_null_id_request`, overview.mdx:20).
- `session/list` lists the most recently active session first and reports each one's RFC 3339
  `updatedAt` (`_touch`) and, once titled, its `title`. It rejects a relative `cwd` filter (`_list_cwd_rejection`) and any cursor
  (`_list_cursor_rejection`, since it never issues one) with `-32602`; each is an overridable hook.
- A session-scoped request (`session/prompt`, `session/set_config_option`, `session/resume`,
  `tool_call/cancel`, `terminal/cancel`) naming a session that is not active is answered by
  `_unknown_session`: `-32002` with `data.sessionId` (`error.mdx:56-58`); for the two cancels it
  comes before the item check (`-32602`). Defect fixtures override it, or the handlers, to break it.
  `session/close` and `session/delete` of an unknown id still succeed.
- `session/fork` (only when `capabilities.session.fork` is advertised) creates a live session with
  a copy of the source's history (its own from then on: the fork's turns never reach the source);
  a source it never created is `-32002` via `_unknown_session`, a child session (one a
  `subagent_update` announced, `_is_child_session`) is `-32602` (error.mdx:62,
  session-fork.mdx:137), and a `cursorId` is `-32602` unless `_cursor_rejected` says it was issued
  (it issues none). A `null` `cursorId` is the same as an omitted one.
  `systemPrompt` on `session/new` and `session/resume` is
  accepted only in an advertised mode with text content, else `-32602` and the session is
  neither created nor resumed (session-setup.mdx:569).
- `persist_sessions` (opt-in, default `False`): each created session's `cwd` is also written to
  `<cwd>/.tck-fixture-sessions.json`, so `session/resume` on a fresh process can restore it
  (`_restore`). Its message history (not cursors), recorded `idempotencyKey`s and message counter
  go to `<cwd>/.tck-fixture-history.json` (`_save_session_state`) and are restored with it; the
  closed state is not persisted. Off by default because it writes files into the session's `cwd`.
- `idempotencyKey` on `session/prompt` (prompt-lifecycle.mdx:458-494): a key that is present but
  not a string of 1 to 255 characters is `-32602` (`_key_rejection`); a key recorded for a message
  of the session answers with that message's `messageId` and inserts nothing
  (`_recorded_message_id`, `_answer_recorded_key`); the key is recorded when the message is
  inserted (`_record_key`) and never for a rejected prompt (`_after_prompt_rejection`). Keys are
  scoped to their session (`_key_scope`), never echoed, and persist with `persist_sessions`
  (`_persist_idempotency_keys`). Two requests for one key held while a `__hang__` turn runs are
  both answered by the cancel (`_prompt_while_busy`). Each step is a hook a defect fixture can
  override.
- `session/new`/`session/resume` params are validated by `_setup_rejection`, each rule an
  overridable hook so a defect fixture can drop exactly one: a relative `cwd` (`_cwd_rejection`,
  session-setup.mdx:616), a relative `additionalDirectories` entry when the capability is
  advertised (`_additional_directories_rejection`, session-setup.mdx:531), an MCP transport that is not
  advertised under `session.mcp` (`_mcp_transport_rejection`, session-setup.mdx:637), duplicate MCP server
  names (`_mcp_duplicate_name_rejection`, session-setup.mdx:639) and a stdio `command` that is not an absolute path
  (`_mcp_command_rejection`, `docs/protocol/v2/draft/session-setup.mdx:660-661`) -- all `-32602`. An absolute `command` that names nothing
  runnable is accepted: `session/new` succeeds and the server is simply not launched. Stdio MCP servers of a
  successful `session/new` are launched and sent an MCP `initialize` (`_launch_mcp_servers`), so
  the TCK's stub server can observe the connection.
- `session/set_title` (only when `capabilities.session.title` is advertised, else `-32601`) stores
  the trimmed title of a live or closed session and returns it; a title empty after trimming is
  `-32602`, any other id `-32002` (`error.mdx:50,60`). The title stays with the session after it
  is closed (`_titles`), `session/list` reports it and a resume sends it. For a session live on the
  connection it first sends a `session_info_update` with the stored title (`_notify_title_change`,
  session-list.mdx:164-167).
- `session/status` (only when `capabilities.session.status` is advertised, else `-32601`) reports
  `open` for a live session, `saved` for a closed one and `-32002` with `data.sessionId` for any
  other id, without side effects. `quota/status` (only when `capabilities.quota` is advertised,
  else `-32601`) answers a one-pool snapshot (`_quota_snapshot`).
- `session/options` (only when `capabilities.session.options` is advertised, else `-32601`) answers
  with the lists a new session would carry (`_options_result`) without creating or resuming a
  session, sending an update or launching an MCP server; a `sessionId` the agent does not know is
  `-32002` (`_handle_options`).
- Initial `configOptions` on `session/new`, `session/resume` and `session/fork` are handled as
  `session-config-options.mdx:584-588` says (`_initial_config_error`, `_apply_initial_config`): a
  malformed entry, a value `type` other than `id`/`boolean` and a repeated `configId` get `-32602`
  before anything happens; an entry whose id is unknown, whose type does not match the option's or
  whose value is not allowed is ignored; the rest are applied in order, and the setup response
  reports the resulting values. Defect fixtures switch each rule off with the class attributes
  `_validate_initial_config`, `_reject_unsupported_initial_type`, `_reject_duplicate_initial_config`
  and `_ignore_inapplicable_initial_config`.
- `session/set_config_option` rejects an unknown `configId` or an invalid value with `-32602`
  (state untouched), otherwise updates `currentValue`, sends the duplicate
  `config_option_update`, and replies with the complete list (`_reply_config_set`);
  `session/new`/`session/resume`/`session/fork` include `configOptions` (and `availableCommands`,
  from the opt-in `available_commands` argument) whenever any are configured
  (`_initial_state_fields`, session-setup.mdx:110). The opt-in `skill_commands` argument adds
  `type: "skill"` entries to those lists only for a client that advertised
  `capabilities.session.commands.skill` (slash-commands.mdx:172); `session.prompt.skill`, if the
  fixture advertises it, accepts a `skill` block naming one of them and rejects any other name
  with `-32602` (`_unknown_skill_rejection`, slash-commands.mdx:257).
  A valid `additionalDirectories`/`mcpServers` is accepted and otherwise ignored.
- `emit_rich_turn_updates` (opt-in, default `False`; only `conforming_full.py` sets it):
  `_send_rich_turn_updates` fires once per turn after the running update, emitting two
  `agent_message_chunk`s sharing a `messageId`, a `tool_call_update` create (with one absolute
  `locations` entry, overview.mdx:324) plus a content patch,
  a one-entry items `plan_update`, a markdown `plan_update` with an absolute `path`, a
  `terminal_update` + `terminal_output_chunk` sharing a `terminalId`, and an `available_commands_update` -- the content patch also carries a `diff`
  item -- so the patch/enum requirements observe something instead of SKIPping.
  `AsksPermissionAgent` also reports `requires_action`/`running` around its permission request.
- `report_background_work` (opt-in, default `False`; only `reports_background_work.py` and the
  `background_*.py` defect fixtures set it): every `state_update` carries the session's
  `background` list (`_with_background`), and each turn that does not end `cancelled` runs one
  background tool call (`_run_background_work`): announced, listed on a repeated `running`
  snapshot, then finalized, so the turn-ending idle removes it (prompt-lifecycle.mdx:217-220).
- `background_on_resume` (opt-in, default `False`, needs `report_background_work`): every
  resume leaves the session with one unfinished background tool call, listed on the snapshot and
  announced by a `tool_call_update` before it (`_resume_background`, session-setup.mdx:432).
- `background_outlives_turn` (opt-in, default `None`, needs `report_background_work`): the turn's
  background tool call is still listed on the turn-ending idle instead of finished before it.
  `"finish"` then finalizes it, takes it off the list and re-sends the idle snapshot
  (`_finish_outlasting_background`, prompt-lifecycle.mdx:219); `"keep"` leaves it listed for the
  rest of the session (one item per session), through a `__hang__` turn's cancel too
  (`_start_hung_background_work`, prompt-lifecycle.mdx:1471), so a fork has live source work to
  not inherit (`_fork_background`, session-setup.mdx:50).
- `background_after_idle` (opt-in, default `False`, needs `report_background_work`): after each
  turn that does not end `cancelled`, once the idle is out, one more background tool call starts
  while the session is `idle`: announced, listed on a repeated idle, then finalized and taken off
  the list on another (`_start_background_after_idle`, prompt-lifecycle.mdx:219).
- `cancellable_work` (opt-in, default `False`; `conforming_full.py` and the `*_cancel_*` defect
  fixtures set it): a `__hang__` turn also starts one tool call and one terminal that advertise
  `capabilities.cancel` and stay live (`_start_cancellable_work`). `tool_call/cancel` and
  `terminal/cancel` answer `{}` for an open one and then confirm it with a `cancelled` tool call
  or an `exitStatus` (`_confirm_tool_call_cancel`/`_confirm_terminal_cancel`), and `-32602` for
  any other id (tool-calls.mdx:464-465,620-621). Whatever is still open when the turn ends
  (`session/cancel`, close) is finalized first (`_finish_cancellable_work`). Without the option
  both methods are `-32601`.
- `uncancellable_work` (opt-in, default `False`; `conforming_full.py` and the `*uncancellable*`
  fixtures set it): a `__hang__` turn also starts one tool call (`tool-fixed-*`) and one terminal
  (`term-fixed-*`) that advertise no `capabilities` and stay live until the turn ends
  (`_start_uncancellable_work`), when they complete. With `cancellable_work`, the cancel methods
  answer them `-32602` like any other id that is not open and cancellable.
- `auth/status` (only when `capabilities.auth.status` is advertised, else `-32601`): a pure
  query answered with or without a login (`_handle_auth_status`), the hook the `auth_status_*.py`
  defect fixtures override. With it advertised, `auth/login` and `auth/logout` are each followed
  by an `auth/status_update` carrying the new snapshot when it differs from the last one sent on
  the connection, never two equal ones in a row (`_send_auth_status_update`,
  authentication.mdx:494).
- `terminal_auth_method`: appended to `authMethods` only when the `initialize` request's
  `capabilities.auth.terminal` object marker is present (the same gate the conformance test
  applies), so the default connection stays the negative control while a positive-capability
  connection sees it.
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = 2
UNSUPPORTED_PROTOCOL_VERSION = -32022


def _is_well_formed_protocol_version(value: Any) -> bool:
    """`ProtocolVersion` is a uint16; anything else is malformed and gets `-32602`."""
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 65535


class ConformingAgent:
    """A minimal, deterministic, offline ACP v2 agent.

    Handles `initialize` (v2-only negotiation, see `_handle_initialize`) and the full
    `capabilities.session` baseline: `session/new`, `session/list`, `session/resume`,
    `session/close`, `session/prompt`, `session/cancel`. Any other method gets `-32601`. Exits
    cleanly on stdin EOF (the `for` loop over `sys.stdin` simply ends).

    `capabilities`, if given, is merged verbatim into the `initialize` result's `capabilities`
    (empty by default, which advertises no `session` support; `{"session": {}}` commits the agent
    to the baseline session methods).
    """

    # A request other than `initialize` before initialization completes gets `-32600`
    # (error.mdx:66). `serves_before_initialize.py` switches it off.
    _require_initialize = True
    # A repeated `initialize` after another request gets `-32600` (error.mdx:66).
    # `accepts_initialize_after_request.py` switches it off.
    _reject_late_initialize = True
    # A repeated `initialize` before any other request is handled like the first
    # (initialization.mdx:137-139). `rejects_repeated_initialize.py` switches it off.
    _allow_repeated_initialize = True
    # A failed `initialize` can be retried (initialization.mdx:92).
    # `no_retry_after_failed_initialize.py` switches it off.
    _allow_initialize_retry = True
    # Initial `configOptions` entries on `session/new`/`session/resume`/`session/fork`
    # (session-config-options.mdx:584-587): a malformed entry, a value `type` the agent does not
    # support and a repeated `configId` get `-32602`; an entry for an unknown `configId`, of the
    # wrong type or with a value not allowed is ignored. `options_accepts_malformed.py`,
    # `options_ignores_unsupported_type.py`, `options_accepts_duplicate.py` and
    # `options_rejects_unknown_entry.py` switch one rule off.
    _validate_initial_config = True
    _reject_unsupported_initial_type = True
    _reject_duplicate_initial_config = True
    _ignore_inapplicable_initial_config = True

    # Recorded `idempotencyKey`s survive a restart together with the persisted history
    # (prompt-lifecycle.mdx:484). `forgets_key_across_connections.py` switches it off.
    _persist_idempotency_keys = True

    # Versions reported in a `-32022`'s `data.supported`. A subclass that answers other versions
    # itself (e.g. `conforming_dual.py`) widens this.
    SUPPORTED_VERSIONS: tuple[int, ...] = (PROTOCOL_VERSION,)

    # `sessionUpdate` kinds that belong to the replayable conversation history, split into
    # whole-message and their `_chunk` counterparts.
    _WHOLE_MESSAGE_KINDS = {"user_message", "agent_message", "agent_thought"}
    _CHUNK_MESSAGE_KINDS = {"user_message_chunk", "agent_message_chunk", "agent_thought_chunk"}

    def __init__(
        self,
        *,
        capabilities: dict[str, Any] | None = None,
        agent_name: str = "tck-fixture-conforming-v2",
        config_options: list[dict[str, Any]] | None = None,
        auth_methods: list[dict[str, Any]] | None = None,
        require_auth: bool = False,
        emit_rich_turn_updates: bool = False,
        terminal_auth_method: dict[str, Any] | None = None,
        report_background_work: bool = False,
        persist_sessions: bool = False,
        available_commands: list[dict[str, Any]] | None = None,
        skill_commands: list[dict[str, Any]] | None = None,
        background_on_resume: bool = False,
        cancellable_work: bool = False,
        uncancellable_work: bool = False,
        background_outlives_turn: str | None = None,
        background_after_idle: bool = False,
    ) -> None:
        self._background_after_idle = background_after_idle
        self._persist_sessions = persist_sessions
        self._background_outlives_turn = background_outlives_turn
        self._outlasting_background: dict[Any, str] = {}  # sessionId -> toolCallId to finish
        self._cancellable_work = cancellable_work
        self._open_tool_calls: dict[Any, list[str]] = {}  # sessionId -> cancellable, not final
        self._open_terminals: dict[Any, list[str]] = {}  # sessionId -> cancellable, running
        self._uncancellable_work = uncancellable_work
        self._fixed_items: dict[Any, list[tuple[str, str]]] = {}  # sessionId -> (kind, id), live
        self._available_commands: list[dict[str, Any]] = [dict(cmd) for cmd in (available_commands or [])]
        self._skill_commands: list[dict[str, Any]] = [dict(cmd) for cmd in (skill_commands or [])]
        self._background_on_resume = background_on_resume
        self._session_count = 0
        self._message_count = 0
        self._tool_call_count = 0
        self._plan_count = 0
        self._terminal_count = 0
        self._emit_rich_turn_updates = emit_rich_turn_updates
        self._report_background_work = report_background_work
        self._background: dict[Any, list[dict[str, Any]]] = {}  # sessionId -> listed items
        self._capabilities = capabilities if capabilities is not None else {}
        # The `capabilities` of the last `initialize` request that succeeded, for fixtures that
        # act only for a client that advertised something (`_suggests.py`).
        self._client_capabilities: dict[str, Any] = {}
        self._agent_name = agent_name
        self._sessions: dict[str, str] = {}  # live sessionId -> cwd
        self._closed_sessions: dict[str, str] = {}  # closed but still listed sessionId -> cwd
        self._titles: dict[str, str] = {}  # sessionId -> title set with `session/set_title`
        self._activity: dict[str, int] = {}  # sessionId -> tick of its last activity (`_touch`)
        self._clock = 0
        self._clock_base = time.time() - 86400  # `updatedAt` = this + the tick, a second apart
        self._child_sessions: set[str] = set()  # sessionIds a `subagent_update` announced
        self._last_auth_snapshot: dict[str, Any] | None = None  # the last `auth/status_update` sent
        self._archived: set[str] = set()  # archived sessionIds (live or closed)
        self._hanging_sessions: dict[Any, bool] = {}  # sessionId -> awaiting session/cancel
        # sessionId -> (id, params) of each prompt held while that session hangs, in order
        self._held_prompts: dict[Any, list[tuple[Any, dict[str, Any]]]] = {}
        # `_key_scope(sessionId)` -> `idempotencyKey` -> `messageId` of the message inserted with it
        self._recorded_keys: dict[Any, dict[str, str]] = {}
        # `session/new`/`session/resume`'s `configOptions`, mutated in place by
        # `session/set_config_option` (each entry's own dict, deep-copied from the constructor
        # argument so callers can safely reuse the same literal across several agent instances).
        self._config_options: list[dict[str, Any]] = [dict(opt) for opt in (config_options or [])]
        self._mcp_processes: list[subprocess.Popen] = []  # launched stdio MCP servers
        self._history: dict[str, list[dict[str, Any]]] = {}  # sessionId -> replayable updates
        self._primed_message_ids: dict[str, set[Any]] = {}  # sessionId -> messageIds already primed
        # `initialize`'s `authMethods` -- `auth/login`/`auth/logout` keyed by `methodId` (v1
        # keyed the equivalent field `id`; v2 renamed it, see
        # `schema/v2/schema.unstable.json#/$defs/AuthMethodId`). `require_auth` mirrors v1's `_base.py`: `session/new` errors
        # with `-32000` until a successful `auth/login` flips `self._authenticated`.
        self._auth_methods = auth_methods
        self._require_auth = require_auth
        self._authenticated = False
        # A `type: "terminal"` descriptor to append to `authMethods`, but only
        # for a connection whose `initialize` request actually advertised
        # `capabilities.auth.terminal` (see `_initialize_result`/`_client_wants_terminal_auth`
        # below) -- `ACP-AUTH-002`'s own gate, so this never leaks onto the default connection.
        self._terminal_auth_method = terminal_auth_method
        # Initialization completes with the first successful `initialize` response (`_reply`);
        # it stays in effect when a later `initialize` fails. `_request_seen` closes the repeat
        # window: set by the first request other than `initialize` on an initialized connection.
        # `_init_failed` is set by a failed `initialize`.
        self._initialized = False
        self._init_failed = False
        self._request_seen = False
        self._pending_initialize: tuple[Any] | None = None  # (id,) of the `initialize` in flight

    def run(self) -> None:
        for raw_line in sys.stdin:
            line = raw_line.rstrip("\n")
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                self._handle_malformed_line()
                continue
            if isinstance(message, dict):
                self._handle(message)
            elif isinstance(message, list):
                self._handle_batch(message)

    def _handle_malformed_line(self) -> None:
        """A non-JSON stdin line: ignored by default (no rule requires a reply, and the client
        must not send one). Hook for fixtures that answer it."""

    def _handle_batch(self, items: list[Any]) -> None:
        """ACP has no batches: any array, empty or not, is one Invalid Request answered with a
        single error object (`id: null`); no element is dispatched."""
        self._write_line(
            {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        )

    def _handle(self, message: dict[str, Any]) -> None:
        method = message.get("method")
        if method is None:
            self._handle_response(message)
            return
        if "id" in message and message["id"] is None:
            self._handle_null_id_request()
            return
        params = message.get("params") or {}
        if method == "initialize":
            if "id" in message and not self._initialize_refused(message["id"]):
                self._pending_initialize = (message["id"],)
                self._handle_request(method, message["id"], params)
                if self._pending_initialize is not None:  # no success reply was written
                    self._init_failed = True
                    self._pending_initialize = None
            return
        if self._require_initialize and not self._initialized:
            if "id" in message:
                self._error(message["id"], -32600, "Invalid Request: connection not initialized")
            return
        if "id" in message:
            self._request_seen = True
            self._handle_request(method, message["id"], params)
        elif method == "session/cancel":
            self._cancel_held_prompts(params.get("sessionId"))
            self._handle_cancel(params)

    def _handle_null_id_request(self) -> None:
        """A message with a `method` and `"id": null` is an Invalid Request: it is not a
        notification, is not dispatched and is answered `-32600` with `id: null` (overview.mdx:20).
        Hook for the fixtures that treat it as a notification or run it."""
        self._write(
            {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Invalid Request: a request id must not be null"},
            }
        )

    def _prompt_while_busy(self, msg_id: Any, params: dict[str, Any]) -> None:
        """A prompt for a session whose `__hang__` prompt is still running: held until the hang
        ends (prompt-lifecycle.mdx:419-423). The hang only ends by cancel or close, which answer
        it `-32800`, so a held prompt is never inserted. A retry of a held `idempotencyKey` is
        held with it and answered by the same cancel (prompt-lifecycle.mdx:472; `ACP-PROMPT-215`)."""
        self._held_prompts.setdefault(params.get("sessionId"), []).append((msg_id, params))

    def _cancel_held_prompts(self, session_id: Any) -> None:
        """Answer every prompt held for `session_id` `-32800`: `session/cancel` and
        `session/close` cover prompts not yet inserted (prompt-lifecycle.mdx:423,1471)."""
        for msg_id, _ in self._held_prompts.pop(session_id, []):
            self._error(msg_id, -32800, "Request cancelled")

    def _initialize_refused(self, msg_id: Any) -> bool:
        """Answer an `initialize` this connection must not take, and return `True`: one repeated
        after another request, a repeat before any other request, or a retry after a failure,
        each unless its fixture switch is off."""
        if self._initialized and self._request_seen and self._reject_late_initialize:
            self._error(msg_id, -32600, "Invalid Request: initialize repeated after another request")
            return True
        if self._initialized and not self._request_seen and not self._allow_repeated_initialize:
            self._error(msg_id, -32600, "Invalid Request: initialize repeated")
            return True
        if self._init_failed and not self._initialized and not self._allow_initialize_retry:
            self._error(msg_id, -32600, "Invalid Request: connection not initialized")
            return True
        return False

    def _handle_response(self, message: dict[str, Any]) -> None:
        """Hook for a subclass that itself sent an agent -> client request mid-turn (a
        permission request, or an arbitrary probe method) to notice the client's reply and
        resume the turn. No-op by default -- `ConformingAgent` itself never sends one."""
        pass

    def _handle_cancel(self, params: dict[str, Any]) -> None:
        """`session/cancel` notification: resolve a hanging `__hang__` prompt (see
        `_handle_prompt`/`_is_hang_prompt`) for this session as `cancelled`. No-op if this
        session has no such prompt outstanding -- e.g. every non-hang prompt, which always
        finishes on its own before `session/cancel` could ever be sent."""
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id, "cancelled")

    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "initialize":
            self._handle_initialize(msg_id, params)
        elif method == "session/new":
            self._handle_new_session(msg_id, params)
        elif method == "session/list":
            self._handle_list_sessions(msg_id, params)
        elif method == "session/resume":
            self._handle_resume_session(msg_id, params)
        elif method == "session/close":
            self._cancel_held_prompts(params.get("sessionId"))
            self._handle_close_session(msg_id, params)
        elif method == "session/delete" and self._session_capability("delete") is not None:
            self._handle_delete_session(msg_id, params)
        elif method in ("session/archive", "session/unarchive") and (
            self._session_capability("archive") is not None
        ):
            if method == "session/archive":
                self._cancel_held_prompts(params.get("sessionId"))
            self._handle_archive_session(msg_id, params, archived=method == "session/archive")
        elif method == "session/fork" and self._session_capability("fork") is not None:
            self._handle_fork_session(msg_id, params)
        elif method == "session/set_title" and self._session_capability("title") is not None:
            self._handle_set_title(msg_id, params)
        elif method == "session/options" and self._session_capability("options") is not None:
            self._handle_options(msg_id, params)
        elif method == "session/set_config_option":
            self._handle_set_config_option(msg_id, params)
        elif method == "session/prompt":
            self._handle_prompt(msg_id, params)
        elif method == "tool_call/cancel" and self._cancellable_work:
            self._handle_tool_call_cancel(msg_id, params)
        elif method == "terminal/cancel" and self._cancellable_work:
            self._handle_terminal_cancel(msg_id, params)
        elif method == "auth/login":
            self._handle_login(msg_id, params)
        elif method == "auth/logout":
            self._handle_logout(msg_id, params)
        elif method == "auth/status" and self._auth_capability("status") is not None:
            self._handle_auth_status(msg_id, params)
        elif method == "session/status" and self._session_capability("status") is not None:
            self._handle_session_status(msg_id, params)
        elif method == "quota/status" and self._capabilities.get("quota") is not None:
            self._reply(msg_id, self._quota_snapshot())
        else:
            self._error(msg_id, -32601, "Method not found")

    def _handle_initialize(self, msg_id: Any, params: dict[str, Any]) -> None:
        """v2-only negotiation (initialization.mdx:108-112): a malformed `protocolVersion` gets
        `-32602`; one below 2 gets `-32022`; 2 or above selects 2. Only the success reply
        initializes the connection (`_reply`)."""
        requested = params.get("protocolVersion")
        if not _is_well_formed_protocol_version(requested):
            self._error(msg_id, -32602, "Invalid params: protocolVersion must be an integer in 0..65535")
            return
        if requested < PROTOCOL_VERSION:
            self._reject_unsupported_version(msg_id, requested)
            return
        client_capabilities = params.get("capabilities")
        self._client_capabilities = client_capabilities if isinstance(client_capabilities, dict) else {}
        self._reply(msg_id, self._initialize_result(params))

    def _reject_unsupported_version(self, msg_id: Any, requested: int) -> None:
        self._write(
            {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {
                    "code": UNSUPPORTED_PROTOCOL_VERSION,
                    "message": "Unsupported protocol version",
                    "data": {"requested": requested, "supported": list(self.SUPPORTED_VERSIONS)},
                },
            }
        )

    def _initialize_result(self, params: dict[str, Any]) -> dict[str, Any]:
        """The v2 `initialize` result (protocolVersion 2)."""
        result: dict[str, Any] = {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": dict(self._capabilities),
            "info": {"name": self._agent_name, "version": "0.0.0"},
        }
        auth_methods = list(self._auth_methods) if self._auth_methods is not None else []
        if self._terminal_auth_method is not None and self._client_wants_terminal_auth(params):
            auth_methods.append(self._terminal_auth_method)
        if auth_methods:
            result["authMethods"] = auth_methods
        return result

    @staticmethod
    def _client_wants_terminal_auth(params: dict[str, Any]) -> bool:
        """`ACP-AUTH-002`'s own object-marker gate, mirrored here: `True` iff
        the `initialize` request's `capabilities.auth.terminal` path resolves to a present,
        non-`null` value (an empty object still counts)."""
        capabilities = params.get("capabilities")
        if not isinstance(capabilities, dict):
            return False
        auth = capabilities.get("auth")
        if not isinstance(auth, dict):
            return False
        return auth.get("terminal") is not None

    def _handle_login(self, msg_id: Any, params: dict[str, Any]) -> None:
        method_id = params.get("methodId")
        valid_ids = {m.get("methodId") for m in (self._auth_methods or [])}
        if not isinstance(method_id, str) or method_id not in valid_ids:
            self._error(msg_id, -32602, "Invalid params: unknown or missing methodId")
            return
        self._authenticated = True
        self._reply(msg_id, {})
        self._send_auth_status_update()

    def _handle_logout(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._authenticated = False
        self._reply(msg_id, {})
        self._send_auth_status_update()

    def _auth_status_snapshot(self) -> dict[str, Any]:
        if self._authenticated:
            return {"state": "authenticated", "accounts": [{"label": "TCK", "active": True}]}
        return {"state": "unauthenticated" if self._require_auth else "not_required"}

    def _send_auth_status_update(self) -> None:
        """`auth/status_update` with the current snapshot, when `auth.status` is advertised and it
        differs from the last one sent on this connection (authentication.mdx:494)."""
        if self._auth_capability("status") is None:
            return
        snapshot = self._auth_status_snapshot()
        if snapshot != self._last_auth_snapshot:
            self._last_auth_snapshot = snapshot
            self._notify("auth/status_update", snapshot)

    def _auth_capability(self, name: str) -> Any:
        auth = self._capabilities.get("auth")
        return auth.get(name) if isinstance(auth, dict) else None

    def _handle_auth_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        # A pure query, answered whether or not the connection is authenticated
        # (`schema/v2/schema.unstable.json#/$defs/AuthStatusRequest`).
        self._reply(msg_id, self._auth_status_snapshot())

    def _session_capability(self, name: str) -> Any:
        session = self._capabilities.get("session")
        return session.get(name) if isinstance(session, dict) else None

    def _system_prompt_rejection(self, system_prompt: Any) -> str | None:
        """Why `systemPrompt` cannot be applied, or `None` if it can (or is absent). Only an
        advertised mode with text-only content is accepted (session-setup.mdx:562-569)."""
        if system_prompt is None:
            return None
        advertised = self._session_capability("systemPrompt")
        if advertised is None:
            return "systemPrompt is not supported"
        modes = {"append"}
        if isinstance(advertised, dict) and (advertised.get("mode") or {}).get("override") is not None:
            modes.add("override")
        if not isinstance(system_prompt, dict) or system_prompt.get("mode") not in modes:
            return "unsupported systemPrompt mode"
        content = system_prompt.get("content")
        if not isinstance(content, list) or not all(
            isinstance(block, dict) and block.get("type") == "text" for block in content
        ):
            return "unsupported systemPrompt content"
        return None

    def _setup_rejection(self, params: dict[str, Any]) -> str | None:
        """Why a `session/new`/`session/resume` request must be answered `-32602`, or `None`."""
        return (
            self._cwd_rejection(params.get("cwd"))
            or self._additional_directories_rejection(params.get("additionalDirectories"))
            or self._mcp_transport_rejection(params.get("mcpServers"))
            or self._mcp_duplicate_name_rejection(params.get("mcpServers"))
            or self._mcp_command_rejection(params.get("mcpServers"))
            or self._initial_config_error(params.get("configOptions"))
        )

    @staticmethod
    def _cwd_rejection(cwd: Any) -> str | None:
        if isinstance(cwd, str) and not os.path.isabs(cwd):
            return "cwd must be an absolute path"
        return None

    def _additional_directories_rejection(self, directories: Any) -> str | None:
        """Agents that advertise `session.additionalDirectories` reject a non-absolute entry;
        the field is ignored otherwise (session-setup.mdx:531)."""
        if self._session_capability("additionalDirectories") is None:
            return None
        if isinstance(directories, list) and any(
            not isinstance(entry, str) or not os.path.isabs(entry) for entry in directories
        ):
            return "additionalDirectories entries must be absolute paths"
        return None

    def _mcp_transport_rejection(self, servers: Any) -> str | None:
        """Only `stdio`, `http` and `acp`, each only when advertised under `session.mcp`, are
        supported; anything else (`sse`, an unadvertised or reserved type) is rejected (session-setup.mdx:637)."""
        advertised = self._session_capability("mcp")
        supported = {
            transport
            for transport in ("stdio", "http", "acp")
            if isinstance(advertised, dict) and advertised.get(transport) is not None
        }
        for server in servers if isinstance(servers, list) else []:
            transport = server.get("type") if isinstance(server, dict) else None
            if transport not in supported:
                return f"unsupported MCP server transport {transport!r}"
        return None

    @staticmethod
    def _mcp_duplicate_name_rejection(servers: Any) -> str | None:
        if not isinstance(servers, list):
            return None
        names = [server.get("name") for server in servers if isinstance(server, dict)]
        if len(names) != len(set(names)):
            return "MCP server names must be unique"
        return None

    @staticmethod
    def _mcp_command_rejection(servers: Any) -> str | None:
        """A stdio server's `command` must be an absolute path; a relative one is rejected
        (`docs/protocol/v2/draft/session-setup.mdx:660-661`).
        An absolute path that names nothing runnable is not: the request succeeds and the server is
        not launched (`_launch_mcp_servers`)."""
        for server in servers if isinstance(servers, list) else []:
            command = server.get("command") if isinstance(server, dict) and server.get("type") == "stdio" else None
            if isinstance(command, str) and not os.path.isabs(command):
                return f"stdio MCP server command must be an absolute path, got {command!r}"
        return None

    def _launch_mcp_servers(self, servers: list[Any]) -> None:
        """Launch every stdio MCP server entry and send it an MCP `initialize` request, so the
        TCK's stub server can observe the connection (`ACP-SESSION-006`). The reply is discarded; the
        child exits on its own once this process's end of its stdin closes."""
        for server in servers:
            if not isinstance(server, dict) or server.get("type") != "stdio":
                continue
            if not server.get("command"):
                continue
            env = dict(os.environ)
            for var in server.get("env") or []:
                if isinstance(var, dict):
                    env[str(var.get("name"))] = str(var.get("value"))
            try:
                proc = subprocess.Popen(
                    [server["command"], *server.get("args", [])],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    env=env,
                )
                initialize = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {},
                        "clientInfo": {"name": self._agent_name, "version": "0.0.0"},
                    },
                }
                proc.stdin.write((json.dumps(initialize) + "\n").encode())
                proc.stdin.flush()
            except OSError:
                continue
            self._mcp_processes.append(proc)

    def _before_new_response(self, session_id: str) -> None:
        """Hook: runs after the session exists and before the `session/new` response. Nothing is
        sent by default (session-setup.mdx:105)."""

    def _new_session_result(self, session_id: str) -> dict[str, Any]:
        return {"sessionId": session_id, **self._initial_state_fields()}

    def _initial_state_fields(self) -> dict[str, Any]:
        """`configOptions`/`availableCommands` for a setup response, each only when the session
        has any (session-setup.mdx:110, 138)."""
        fields: dict[str, Any] = {}
        if self._config_options:
            fields["configOptions"] = self._current_config_options()
        commands = [dict(cmd) for cmd in self._available_commands]
        if self._skills_advertised_by_client():
            commands += [dict(cmd) for cmd in self._skill_commands]
        if commands:
            fields["availableCommands"] = commands
        return fields

    def _skills_advertised_by_client(self) -> bool:
        """Whether the client supplied `capabilities.session.commands.skill` (`{}` counts; omitted
        or `null` at any level does not, slash-commands.mdx:172)."""
        session_caps = self._client_capabilities.get("session")
        commands = session_caps.get("commands") if isinstance(session_caps, dict) else None
        return isinstance(commands, dict) and commands.get("skill") is not None

    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._require_auth and not self._authenticated:
            self._error(msg_id, -32000, "Authentication required")
            return
        rejection = self._setup_rejection(params) or self._system_prompt_rejection(
            params.get("systemPrompt")
        )
        if rejection is not None:
            self._error(msg_id, -32602, f"Invalid params: {rejection}")
            return
        self._session_count += 1
        session_id = f"sess-{self._session_count:04d}"
        self._sessions[session_id] = params.get("cwd", "")
        self._touch(session_id)
        self._persist(session_id)
        self._launch_mcp_servers(params.get("mcpServers") or [])
        self._apply_initial_config(params)
        self._before_new_response(session_id)
        self._reply(msg_id, self._new_session_result(session_id))

    def _initial_config_error(self, entries: Any) -> str | None:
        """Why `entries` (a setup request's `configOptions`) must fail the request, else `None`: an
        entry that is not `{configId: str, type: "id", value: str}` or `{configId: str, type:
        "boolean", value: bool}` or of another `type` (`-32602`, session-config-options.mdx:584-585),
        or a repeated `configId` (session-config-options.mdx:586)."""
        if entries is None:
            return None
        if not isinstance(entries, list):
            return "configOptions must be an array"
        seen: set[str] = set()
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("configId"), str):
                if self._validate_initial_config:
                    return f"configOptions entry without a string configId: {entry!r}"
                continue
            value_type, value = entry.get("type"), entry.get("value")
            if value_type == "id":
                well_formed = isinstance(value, str)
            elif value_type == "boolean":
                well_formed = isinstance(value, bool)
            else:
                well_formed = False
                if isinstance(value_type, str) and not self._reject_unsupported_initial_type:
                    continue
            if not well_formed and self._validate_initial_config:
                return f"configOptions entry {entry['configId']!r} has a missing, unsupported or mismatched type or value"
            if entry["configId"] in seen and self._reject_duplicate_initial_config:
                return f"configOptions names {entry['configId']!r} twice"
            seen.add(entry["configId"])
        return None

    def _apply_initial_config(self, params: dict[str, Any]) -> None:
        """Apply the request's `configOptions` entries in order, as `session/set_config_option` would.
        An entry whose id is unknown, whose type does not match the option's or whose value is not
        allowed is ignored (session-config-options.mdx:587)."""
        for entry in params.get("configOptions") or []:
            if not isinstance(entry, dict):
                continue
            option = next((o for o in self._config_options if o.get("configId") == entry.get("configId")), None)
            if option is None:
                continue
            if self._ignore_inapplicable_initial_config and not self._config_value_is_valid(
                option, entry.get("type"), entry.get("value")
            ):
                continue
            option["currentValue"] = entry.get("value")

    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        """`session/options` (only when `capabilities.session.options` is advertised, else `-32601`):
        the options a session would start with, without creating or resuming one, sending an update
        or connecting to an MCP server (session-config-options.mdx:518-520,555). A relative `cwd`
        or `additionalDirectories` entry or a missing `cwd` is `-32602`; a `sessionId` the agent
        does not know is `-32002`."""
        if not isinstance(params.get("cwd"), str):
            self._error(msg_id, -32602, "Invalid params: missing 'cwd'")
            return
        rejection = self._cwd_rejection(params["cwd"]) or self._additional_directories_rejection(
            params.get("additionalDirectories")
        )
        if rejection is not None:
            self._error(msg_id, -32602, f"Invalid params: {rejection}")
            return
        session_id = params.get("sessionId")
        if session_id is not None and not self._session_known(session_id, params["cwd"]):
            self._unknown_session(msg_id, session_id)
            return
        self._reply(msg_id, self._options_result(params))

    def _handle_session_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        """`session/status` (only when `capabilities.session.status` is advertised): `open` for a
        live session, `saved` for a closed one, `-32002` with `data.sessionId` for any other id
        (error.mdx:71). It changes nothing."""
        session_id = params.get("sessionId")
        if session_id in self._sessions:
            state = "running" if session_id in self._hanging_sessions else "idle"
            self._reply(msg_id, {"status": "open", "state": {"state": state}})
        elif session_id in self._closed_sessions:
            self._reply(msg_id, {"status": "saved"})
        else:
            self._unknown_session(msg_id, session_id)

    @staticmethod
    def _quota_snapshot() -> dict[str, Any]:
        """Hook: the `quota/status` result, one pool with one meter."""
        return {
            "pools": [
                {
                    "poolId": "plan",
                    "label": "Plan usage",
                    "state": "available",
                    "meters": [{"meterId": "5h", "label": "5-hour limit", "usedPercent": 12.5, "window": "PT5H"}],
                }
            ]
        }

    def _options_result(self, params: dict[str, Any]) -> dict[str, Any]:
        """Hook: the `session/options` result, the same lists a new session would carry."""
        return self._initial_state_fields()

    def _session_known(self, session_id: Any, cwd: Any) -> bool:
        """Whether the agent still has `session_id` (live, closed or persisted by an earlier
        process), without making it live."""
        if session_id in self._sessions or session_id in self._closed_sessions:
            return True
        path = self._store_path(cwd)
        return (
            self._persist_sessions
            and path is not None
            and isinstance(session_id, str)
            and isinstance(self._read_store(path).get(session_id), str)
        )

    @staticmethod
    def _store_path(cwd: Any) -> Path | None:
        return Path(cwd) / ".tck-fixture-sessions.json" if isinstance(cwd, str) and cwd else None

    @staticmethod
    def _read_store(path: Path) -> dict[str, str]:
        try:
            stored = json.loads(path.read_text())
        except (OSError, ValueError):
            return {}
        return stored if isinstance(stored, dict) else {}

    def _persist(self, session_id: str) -> None:
        cwd = self._sessions.get(session_id)
        path = self._store_path(cwd)
        if not self._persist_sessions or path is None:
            return
        stored = self._read_store(path)
        stored[session_id] = cwd
        path.write_text(json.dumps(stored))

    @staticmethod
    def _history_store_path(cwd: Any) -> Path | None:
        return Path(cwd) / ".tck-fixture-history.json" if isinstance(cwd, str) and cwd else None

    def _save_session_state(self, session_id: Any) -> None:
        """Write the session's message history (cursors excluded), recorded keys and the message
        counter next to its persisted `cwd`, for `_restore`."""
        cwd = self._sessions.get(session_id) or self._closed_sessions.get(session_id)
        path = self._history_store_path(cwd)
        if not self._persist_sessions or path is None or not isinstance(session_id, str):
            return
        stored = self._read_store(path)
        keys = self._recorded_keys.get(self._key_scope(session_id), {})
        stored[session_id] = {
            "history": [
                entry
                for entry in self._history.get(session_id, [])
                if entry.get("sessionUpdate") in self._WHOLE_MESSAGE_KINDS | self._CHUNK_MESSAGE_KINDS
            ],
            "keys": dict(keys) if self._persist_idempotency_keys else {},
            "messageCount": self._message_count,
        }
        path.write_text(json.dumps(stored))

    def _restore_session_state(self, session_id: Any, cwd: Any) -> None:
        path = self._history_store_path(cwd)
        state = self._read_store(path).get(session_id) if path is not None else None
        if not isinstance(state, dict):
            return
        self._history[session_id] = list(state.get("history") or [])
        for update in self._history[session_id]:
            if update.get("sessionUpdate") in self._CHUNK_MESSAGE_KINDS:
                self._primed_message_ids.setdefault(session_id, set()).add(update.get("messageId"))
        self._recorded_keys.setdefault(self._key_scope(session_id), {}).update(state.get("keys") or {})
        self._message_count = max(self._message_count, int(state.get("messageCount") or 0))

    def _restore(self, session_id: Any, cwd: Any) -> bool:
        """Bring a session persisted by an earlier process into `_sessions`, if there is one.
        Returns whether it was restored by this call."""
        path = self._store_path(cwd)
        if not self._persist_sessions or path is None or not isinstance(session_id, str):
            return False
        if session_id in self._sessions or session_id in self._closed_sessions:
            return False
        stored_cwd = self._read_store(path).get(session_id)
        if not isinstance(stored_cwd, str):
            return False
        self._sessions[session_id] = stored_cwd
        self._touch(session_id)
        self._restore_session_state(session_id, stored_cwd)
        return True

    def _handle_list_sessions(self, msg_id: Any, params: dict[str, Any]) -> None:
        # All params optional; `SessionInfo` requires only `sessionId`/`cwd`. Filter by `cwd`
        # when given ("returns the first page" is trivially satisfied here -- no pagination, ever).
        archive_advertised = self._session_capability("archive") is not None
        rejection = (
            self._list_cwd_rejection(params.get("cwd"))
            or self._list_cursor_rejection(params.get("cursor"))
            or (self._archive_filter_rejection(params.get("archived")) if archive_advertised else None)
        )
        if rejection is not None:
            self._error(msg_id, -32602, f"Invalid params: {rejection}")
            return
        cwd_filter = params.get("cwd")
        archive_filter = params.get("archived")
        sessions = []
        known = sorted(
            {**self._closed_sessions, **self._sessions}.items(),
            key=lambda item: self._activity.get(item[0], 0),
            reverse=True,  # the most recent activity first (session-list.mdx, `ListSessionsResponse`)
        )
        for session_id, cwd in known:
            if cwd_filter is not None and cwd != cwd_filter:
                continue
            archived = session_id in self._archived
            if archive_advertised and not self._archive_filter_matches(archive_filter, archived):
                continue
            info: dict[str, Any] = {"sessionId": session_id, "cwd": cwd, "updatedAt": self._updated_at(session_id)}
            if session_id in self._titles:
                info["title"] = self._titles[session_id]
            if archive_advertised:
                info["archived"] = archived
            sessions.append(info)
        self._reply(msg_id, {"sessions": sessions})

    def _touch(self, session_id: Any) -> None:
        """Record activity on `session_id`: it becomes the most recently active session."""
        self._clock += 1
        self._activity[session_id] = self._clock

    def _updated_at(self, session_id: Any) -> str:
        """The RFC 3339 time of the session's last activity, a second after the previous tick's."""
        moment = datetime.fromtimestamp(self._clock_base + self._activity.get(session_id, 0), timezone.utc)
        return moment.strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def _archive_filter_rejection(archive_filter: Any) -> str | None:
        """Hook: `exclude`, `include`, `only` and omitted/`null` are the supported `archived`
        filter values; any other is `-32602`, never treated as `exclude` (`ACP-ARCHIVE-004`)."""
        if archive_filter is None or archive_filter in ("exclude", "include", "only"):
            return None
        return f"unsupported archived filter {archive_filter!r}"

    @staticmethod
    def _archive_filter_matches(archive_filter: Any, archived: bool) -> bool:
        if archive_filter == "include":
            return True
        return archived if archive_filter == "only" else not archived

    @staticmethod
    def _list_cwd_rejection(cwd: Any) -> str | None:
        """Hook: a `cwd` filter must be an absolute path; a relative one is `-32602`
        (`ACP-LIST-205`)."""
        if cwd is None or (isinstance(cwd, str) and os.path.isabs(cwd)):
            return None
        return f"cwd filter must be an absolute path, got {cwd!r}"

    @staticmethod
    def _list_cursor_rejection(cursor: Any) -> str | None:
        """Hook: this agent never issues a cursor, so any supplied one is invalid and `-32602`
        (`ACP-LIST-003`)."""
        if cursor is None:
            return None
        return f"invalid cursor {cursor!r}"

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id not in self._sessions and session_id not in self._closed_sessions:
            self._unknown_session(msg_id, session_id)
            return
        title = params.get("title")
        stored = title.strip() if isinstance(title, str) else ""
        if not stored:
            self._error(msg_id, -32602, "Invalid params: the title must be a non-empty string")
            return
        self._titles[session_id] = stored
        if session_id in self._sessions:
            self._notify_title_change(session_id, stored)
        self._reply(msg_id, {"title": stored})

    def _notify_title_change(self, session_id: Any, title: str) -> None:
        """Hook: the `session_info_update` for a title set on a live session, sent before the
        `session/set_title` response (session-list.mdx:164-167). Live, not recorded."""
        self._notify(
            "session/update",
            {"sessionId": session_id, "update": {"sessionUpdate": "session_info_update", "title": title}},
        )

    def _handle_resume_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        # A session is resumable while it is live or closed on this connection; a deleted or
        # never-created one is `-32002` (`error.mdx:58`).
        session_id = params.get("sessionId")
        restored = self._restore(session_id, params.get("cwd"))
        if session_id not in self._sessions and session_id not in self._closed_sessions:
            self._unknown_session(msg_id, session_id)
            return
        rejection = (
            self._replay_from_rejection(params.get("replayFrom"))
            or self._setup_rejection(params)
            or self._system_prompt_rejection(params.get("systemPrompt"))
        )
        if rejection is not None:
            if restored:  # a refused resume must not leave the session live
                self._sessions.pop(session_id, None)
            self._error(msg_id, -32602, f"Invalid params: {rejection}")
            return
        if session_id in self._closed_sessions:
            self._sessions[session_id] = self._closed_sessions.pop(session_id)
        self._touch(session_id)
        self._apply_initial_config(params)
        if self._should_replay(params.get("replayFrom")):
            self._replay_history(session_id)
        if self._ends_replay(params.get("replayFrom")):
            self._send_replay_complete(session_id)
        self._send_resume_session_info(session_id)
        self._resume_background(session_id)
        self._send_resume_snapshot(session_id)
        self._reply(msg_id, self._resume_result())

    @staticmethod
    def _replay_from_rejection(replay_from: Any) -> str | None:
        """Omitted/`null` (no replay) and `{"type": "start"}` are the only cursors this agent
        supports; any other well-formed cursor is unsupported and anything else is malformed --
        both `-32602` (session-setup.mdx:218-222)."""
        if replay_from is None:
            return None
        if not isinstance(replay_from, dict) or not isinstance(replay_from.get("type"), str):
            return "malformed replayFrom"
        if replay_from["type"] != "start":
            return f"unsupported replayFrom cursor type {replay_from['type']!r}"
        return None

    @staticmethod
    def _should_replay(replay_from: Any) -> bool:
        return isinstance(replay_from, dict) and replay_from.get("type") == "start"

    @staticmethod
    def _ends_replay(replay_from: Any) -> bool:
        """Hook: whether the resume carried a `replayFrom` cursor, so it must end with a
        `replay_complete` (a rejected cursor never gets here)."""
        return isinstance(replay_from, dict) and replay_from.get("type") == "start"

    def _send_replay_complete(self, session_id: Any) -> None:
        """Hook: the one `replay_complete` marking the end of the replay (session-setup.mdx:378).
        Live, not recorded."""
        self._notify(
            "session/update", {"sessionId": session_id, "update": {"sessionUpdate": "replay_complete"}}
        )

    def _replay_history(self, session_id: Any) -> None:
        for update in self._history.get(session_id, []):
            # Replay via `_notify` directly (not `_send_update`): a replayed update must not
            # itself be re-recorded into history.
            self._notify("session/update", {"sessionId": session_id, "update": update})

    def _send_resume_session_info(self, session_id: Any) -> None:
        """Hook: the current `session_info_update` every successful resume sends after any
        replay and before responding (session-setup.mdx:444-447). Live state, not recorded."""
        self._notify(
            "session/update",
            {
                "sessionId": session_id,
                "update": {
                    "sessionUpdate": "session_info_update",
                    "title": self._titles.get(session_id, "TCK fixture session"),
                },
            },
        )

    def _resume_background(self, session_id: Any) -> None:
        """For `background_on_resume`: the session has one unfinished background tool call when
        it is resumed. List it (so the snapshot reports it) and announce it
        (session-setup.mdx:432). Idempotent across repeated resumes. With
        `background_outlives_turn="keep"` the session's still-listed work is announced again."""
        if self._background_outlives_turn == "keep":
            for item in self._background.get(session_id, []):
                self._announce_background_item(session_id, item["toolCallId"])
            return
        if not self._background_on_resume:
            return
        item = {"type": "tool_call", "toolCallId": "tool-bg-resume"}
        listed = self._background.setdefault(session_id, [])
        if item not in listed:
            listed.append(item)
        self._announce_resume_background(session_id, item["toolCallId"])

    def _announce_resume_background(self, session_id: Any, tool_call_id: str) -> None:
        """Hook: the `tool_call_update` sent before the snapshot that lists a resumed item."""
        self._announce_background_item(session_id, tool_call_id)

    def _send_resume_snapshot(self, session_id: Any) -> None:
        """The current-state `state_update` every successful resume sends before responding.
        Not recorded into history: it is live state, not conversation."""
        state = "running" if session_id in self._hanging_sessions else "idle"
        update: dict[str, Any] = {"sessionUpdate": "state_update", "state": state}
        if self._report_background_work:
            update = self._with_background(session_id, update)
        self._notify("session/update", {"sessionId": session_id, "update": update})

    def _resume_result(self) -> dict[str, Any]:
        return self._initial_state_fields()

    def _handle_fork_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        source_id = params.get("sessionId")
        if self._is_child_session(source_id):
            self._error(msg_id, -32602, "Invalid params: a child session cannot be forked")
            return
        if source_id not in self._sessions and source_id not in self._closed_sessions:
            self._unknown_session(msg_id, source_id)  # ACP-FORK-003
            return
        if self._fork_cursor_rejected(msg_id, params):
            return
        rejection = self._initial_config_error(params.get("configOptions"))
        if rejection is not None:
            self._error(msg_id, -32602, f"Invalid params: {rejection}")
            return
        self._session_count += 1
        session_id = f"sess-{self._session_count:04d}"
        self._sessions[session_id] = params.get("cwd", "")
        self._touch(session_id)
        self._history[session_id] = [dict(update) for update in self._history.get(source_id, [])]
        self._primed_message_ids[session_id] = set(self._primed_message_ids.get(source_id, set()))
        self._fork_background(source_id, session_id)
        self._apply_initial_config(params)
        self._reply(msg_id, {"sessionId": session_id, **self._fork_state_fields()})

    def _is_child_session(self, session_id: Any) -> bool:
        """Whether `session_id` names a child (subagent) session of this agent: one a
        `subagent_update` announced. Such a session is never forked (session-fork.mdx:137)."""
        return session_id in self._child_sessions

    def _fork_cursor_rejected(self, msg_id: Any, params: dict[str, Any]) -> bool:
        """Answer `-32602` and return `True` when `session/fork` names a `cursorId` the source did
        not issue (`ACP-CURSOR-003`). The `fork_*` defect fixtures that replace
        `_handle_fork_session` call this too, so they stay conforming on that point."""
        cursor_id = params.get("cursorId")
        if cursor_id is None or not self._cursor_rejected(params.get("sessionId"), cursor_id):
            return False
        self._error(msg_id, -32602, f"Invalid params: unknown cursorId {cursor_id!r}")
        return True

    def _cursor_rejected(self, session_id: Any, cursor_id: Any) -> bool:
        """Hook: this agent issues no cursor, so every `cursorId` is one it did not issue
        (prompt-lifecycle.mdx:1023). `_cursors.py` overrides it to know the cursors it announced."""
        return True

    def _fork_background(self, source_id: Any, session_id: Any) -> None:
        """Hook: a fork starts with no background work (session-setup.mdx:50), so nothing of the
        source's list is carried over."""

    def _fork_state_fields(self) -> dict[str, Any]:
        """Hook: `configOptions`/`availableCommands` on the fork response
        (session-setup.mdx:110; `ACP-FORK-205`)."""
        return self._initial_state_fields()

    def _handle_close_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        # ACP-CANCEL-208: closing a session with a still-hanging `__hang__` prompt MUST cancel
        # that work as if `session/cancel` had been sent -- same resolution path, just triggered
        # by a different wire event, before the close itself is acknowledged.
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id, "cancelled")
        if session_id in self._sessions:
            self._closed_sessions[session_id] = self._sessions.pop(session_id)
        self._reply(msg_id, {})

    def _close_for_archive(self, session_id: Any) -> None:
        """Hook: archiving an active session cancels its work and closes it as `session/close`
        does (`ACP-ARCHIVE-201`): a hanging `__hang__` turn ends `cancelled` first."""
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id, "cancelled")
        if session_id in self._sessions:
            self._closed_sessions[session_id] = self._sessions.pop(session_id)

    def _handle_archive_session(self, msg_id: Any, params: dict[str, Any], *, archived: bool) -> None:
        # ACP-ARCHIVE-005: idempotent both ways; a session that is neither live nor closed
        # (never created, or deleted) is `-32002`, unlike `session/delete`.
        session_id = params.get("sessionId")
        if session_id not in self._sessions and session_id not in self._closed_sessions:
            self._unknown_session(msg_id, session_id)
            return
        if archived:
            self._close_for_archive(session_id)
            self._archived.add(session_id)
        else:
            self._archived.discard(session_id)
        self._reply(msg_id, {})

    def _handle_delete_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        # ACP-DELETE-204: deleting an active session cancels its work as if `session/close` had
        # been called -- a still-hanging `__hang__` prompt ends `cancelled` before the response.
        # ACP-DELETE-001/003/205: the session leaves `session/list` and can no longer be resumed.
        # ACP-DELETE-002: an unknown/already-deleted sessionId still succeeds silently.
        session_id = params.get("sessionId")
        if self._hanging_sessions.pop(session_id, None) is not None:
            self._finish_turn(session_id, "cancelled")
        cwd = self._sessions.pop(session_id, None) or self._closed_sessions.pop(session_id, None)
        self._history.pop(session_id, None)
        self._titles.pop(session_id, None)
        self._activity.pop(session_id, None)
        self._archived.discard(session_id)
        path = self._store_path(cwd)
        if self._persist_sessions and path is not None:
            stored = self._read_store(path)
            if stored.pop(session_id, None) is not None:
                path.write_text(json.dumps(stored))
        history_path = self._history_store_path(cwd)
        if self._persist_sessions and history_path is not None:
            stored = self._read_store(history_path)
            if stored.pop(session_id, None) is not None:
                history_path.write_text(json.dumps(stored))
        self._recorded_keys.pop(self._key_scope(session_id), None)
        self._reply(msg_id, {})

    def _current_config_options(self) -> list[dict[str, Any]]:
        return [dict(option) for option in self._config_options]

    def _handle_set_config_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        # ACP-CONFIG-002: replies with the *complete*, updated `configOptions` list, not just
        # the entry that changed. ACP-CONFIG-207/208/209: an unknown `configId`, or a value that
        # is invalid for the option (undeclared select value, mismatched or unsupported `type`),
        # gets `-32602` with the configuration untouched (session-config-options.mdx:250).
        session_id = params.get("sessionId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        config_id = params.get("configId")
        option = next((o for o in self._config_options if o.get("configId") == config_id), None)
        if option is None:
            self._error(msg_id, -32602, "Invalid params: unknown configId")
            return
        value = params.get("value")
        if not self._config_value_is_valid(option, params.get("type"), value):
            self._error(msg_id, -32602, "Invalid params: invalid value for configId")
            return
        option["currentValue"] = value
        self._reply_config_set(msg_id, session_id, config_id)

    @staticmethod
    def _config_value_is_valid(option: dict[str, Any], value_type: Any, value: Any) -> bool:
        if option.get("type") == "boolean":
            return value_type == "boolean" and isinstance(value, bool)
        if option.get("type") == "select":
            declared: list[Any] = []
            for entry in option.get("options", []):
                declared.extend(entry["options"] if "options" in entry else [entry])
            return value_type == "id" and any(value == item.get("value") for item in declared)
        return False

    def _config_set_options(self, config_id: Any) -> list[dict[str, Any]]:
        """Hook: the list a successful set answers with and notifies."""
        return self._current_config_options()

    def _reply_config_set(self, msg_id: Any, session_id: Any, config_id: Any) -> None:
        """Hook: session-config-options.mdx:393-397 -- the duplicate `config_option_update`
        goes out before the response."""
        options = self._config_set_options(config_id)
        self._send_update(session_id, {"sessionUpdate": "config_option_update", "configOptions": options})
        self._reply(msg_id, {"configOptions": options})

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        # Minimal conforming sequence: result{messageId} -> user_message ->
        # state_update{running} -> agent_message_chunk -> state_update{idle,
        # stopReason:"end_turn"}. The response is an acceptance receipt only (no `stopReason`).
        #
        # Split into small overridable steps (`_reply_to_prompt`, `_send_user_message_update`,
        # `_send_running_update`, `_stop_reason`, `_send_idle_update`) so single-defect fixtures
        # under `tests/fixtures/agents/v2/` can override exactly one step. `_prompt_rejection`
        # (reject the prompt outright, e.g. `rejects_image_when_advertised.py`) and
        # `_mid_turn_action` (fire something -- a permission request, an arbitrary agent->client
        # probe -- after the running update; returning `True` defers the rest of the turn to a
        # later `_handle_response` call instead of finishing it immediately, for
        # `AsksPermissionAgent`) both no-op/pass-through by default.
        session_id = params.get("sessionId")
        # A session that was never created, or was closed, is not active.
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        prompt = params.get("prompt") or []
        key = params.get("idempotencyKey")
        rejection = self._key_rejection(key) or self._prompt_rejection(prompt)
        if rejection is not None:
            code, error_message = rejection
            self._after_prompt_rejection(session_id, params)
            self._error(msg_id, code, error_message)
            return
        recorded = self._recorded_message_id(session_id, key)
        if recorded is not None:
            self._answer_recorded_key(msg_id, session_id, recorded, params)
            return
        if session_id in self._hanging_sessions:
            self._prompt_while_busy(msg_id, params)
            return
        self._touch(session_id)
        self._message_count += 1
        message_id = f"msg-{self._message_count:04d}"
        self._record_key(session_id, key, message_id)
        self._reply_to_prompt(msg_id, message_id)
        self._send_user_message_update(session_id, message_id, prompt)
        if self._is_hang_prompt(prompt):
            self._start_hung_background_work(session_id)
        self._send_running_update(session_id)
        self._send_rich_turn_updates(session_id)
        if self._is_hang_prompt(prompt):
            # Cancel sentinel: withhold the terminating idle until `session/cancel` (or
            # `session/close`) arrives for this session -- see `_handle_cancel`/
            # `_handle_close_session`. Preempts `_mid_turn_action` for this one prompt only.
            self._start_cancellable_work(session_id)
            self._start_uncancellable_work(session_id)
            self._hanging_sessions[session_id] = True
            return
        if self._mid_turn_action(session_id):
            return  # the subclass deferred the rest of the turn to `_handle_response`
        self._finish_turn(session_id)

    @staticmethod
    def _is_hang_prompt(prompt: list[Any]) -> bool:
        """`True` iff `prompt` is the `__hang__` cancel sentinel: a single text block whose text
        is exactly `"__hang__"` (mirrors v1's `conforming.py` sentinel)."""
        return any(
            isinstance(block, dict) and block.get("type") == "text" and block.get("text") == "__hang__"
            for block in prompt
        )

    def _send_rich_turn_updates(self, session_id: Any) -> None:
        """Opt-in (`emit_rich_turn_updates=True`) emission of a two-chunk agent message, a
        tool_call create + follow-up patch, a plan update and a terminal that exits -- so the
        ACP-PATCH-2xx/ACP-ENUM-2xx rows have something real to scan instead of vacuously
        SKIPping. The tool call and the terminal advertise `capabilities.cancel` while live and
        clear it when they finish (`ACP-PATCH-212`). No-op (default) for every fixture that
        doesn't opt in."""
        if not self._emit_rich_turn_updates:
            return
        self._message_count += 1
        chunk_message_id = f"msg-{self._message_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "agent_message_chunk",
                "messageId": chunk_message_id,
                "content": {"type": "text", "text": "Let me "},
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "agent_message_chunk",
                "messageId": chunk_message_id,
                "content": {"type": "text", "text": "check that."},
            },
        )
        self._tool_call_count += 1
        tool_call_id = f"tool-{self._tool_call_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "title": "Reading a file",
                "kind": "read",
                "status": "in_progress",
                "locations": [{"path": "/tmp/a.txt", "line": 1}],
                "capabilities": {"cancel": {}},
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "status": "completed",
                "capabilities": None,
                "content": [
                    {"type": "content", "content": {"type": "text", "text": "done"}},
                    {
                        "type": "diff",
                        "changes": [{"operation": "modify", "path": "/tmp/a.txt", "fileType": "text"}],
                        "patch": {
                            "format": "git_patch",
                            "text": "diff --git /tmp/a.txt /tmp/a.txt\n--- /tmp/a.txt\n+++ /tmp/a.txt\n"
                            "@@ -1 +1 @@\n-old\n+new\n",
                        },
                    },
                ],
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "available_commands_update",
                "availableCommands": [
                    {"type": "command", "name": "tck", "description": "A fixture command"}
                ],
            },
        )
        self._plan_count += 1
        plan_id = f"plan-{self._plan_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "plan_update",
                "plan": {
                    "type": "items",
                    "planId": plan_id,
                    "entries": [
                        {
                            "content": "Check the file",
                            "priority": "medium",
                            "status": "completed",
                        }
                    ],
                },
            },
        )
        # One markdown plan with an absolute native `path` (ACP-PLAN-003).
        self._plan_count += 1
        self._send_update(
            session_id,
            {
                "sessionUpdate": "plan_update",
                "plan": {
                    "type": "markdown",
                    "planId": f"plan-{self._plan_count:04d}",
                    "content": "## Steps\n- [x] Check the file",
                    "path": "/tmp/plan.md",
                },
            },
        )
        # One terminal_update (absolute cwd, ACP-PATCH-206) plus one terminal_output_chunk
        # (independently-decodable base64 data, ACP-PATCH-207), sharing a terminalId -- otherwise
        # both SKIP "no <variant> observed" against this fixture.
        self._terminal_count += 1
        terminal_id = f"term-{self._terminal_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "terminal_update",
                "terminalId": terminal_id,
                "command": "echo hi",
                "cwd": "/tmp",
                "capabilities": {"cancel": {}},
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "terminal_output_chunk",
                "terminalId": terminal_id,
                "data": base64.b64encode(b"hi\n").decode("ascii"),
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "terminal_update",
                "terminalId": terminal_id,
                "exitStatus": {"exitCode": 0},
                "capabilities": None,
            },
        )

    @staticmethod
    def _key_rejection(key: Any) -> tuple[int, str] | None:
        """Hook: an `idempotencyKey` that is present (not omitted or `null`) but not a string of 1
        to 255 characters is `-32602`, never treated as omitted (prompt-lifecycle.mdx:460;
        `ACP-PROMPT-213`)."""
        if key is None or (isinstance(key, str) and 1 <= len(key) <= 255):
            return None
        return -32602, "Invalid params: idempotencyKey must be a string of 1 to 255 characters"

    @staticmethod
    def _key_scope(session_id: Any) -> Any:
        """Hook: what a key is recorded under. A key is scoped to its session
        (prompt-lifecycle.mdx:480; `ACP-PROMPT-217`)."""
        return session_id

    def _recorded_message_id(self, session_id: Any, key: Any) -> str | None:
        """Hook: the `messageId` of the message inserted with `key` in this session, else `None`
        (prompt-lifecycle.mdx:470-471; `ACP-PROMPT-212`/`214`)."""
        if not isinstance(key, str):
            return None
        return self._recorded_keys.get(self._key_scope(session_id), {}).get(key)

    def _record_key(self, session_id: Any, key: Any, message_id: str) -> None:
        """Record `key` with the message inserted for it (prompt-lifecycle.mdx:470)."""
        if not isinstance(key, str):
            return
        self._recorded_keys.setdefault(self._key_scope(session_id), {})[key] = message_id
        self._save_session_state(session_id)

    def _after_prompt_rejection(self, session_id: Any, params: dict[str, Any]) -> None:
        """Hook: a rejected prompt records nothing for its key (prompt-lifecycle.mdx:475;
        `ACP-PROMPT-219`)."""

    def _answer_recorded_key(
        self, msg_id: Any, session_id: Any, message_id: str, params: dict[str, Any]
    ) -> None:
        """Hook: a retry of a recorded key (whatever its prompt: agents are not required to compare
        prompts, prompt-lifecycle.mdx:476) gets the original `messageId` and inserts nothing."""
        self._reply(msg_id, {"messageId": message_id})

    def _prompt_rejection(self, prompt: list[Any]) -> tuple[int, str] | None:
        """Hook: return `(code, message)` to reject this prompt outright with a JSON-RPC error
        instead of accepting it (e.g. `rejects_image_when_advertised.py`). By default a block
        the agent cannot take is rejected with `-32602` and nothing is inserted: an unknown
        type or an unadvertised `image`/`audio`/`resource`/`skill`
        (`_unsupported_content_rejection`, `ACP-PROMPT-211`/`ACP-PROMPTCAP-201`), then an embedded
        `resource` with neither `text` nor `blob` (a closed site, `ACP-ENUM-204`)."""
        return (
            self._unsupported_content_rejection(prompt)
            or self._unknown_skill_rejection(prompt)
            or self._contentless_resource_rejection(prompt)
        )

    # Baseline content types, and the prompt capability each optional type needs
    # (initialization.mdx:406-431).
    _BASELINE_PROMPT_TYPES = frozenset({"text", "resource_link"})
    _PROMPT_CAPABILITY_FOR_TYPE = {
        "image": "image",
        "audio": "audio",
        "resource": "embeddedContext",
        "skill": "skill",
    }

    def _unsupported_content_rejection(self, prompt: list[Any]) -> tuple[int, str] | None:
        """`-32602` for a block that is neither baseline nor advertised, or of an unknown type
        (prompt-lifecycle.mdx:332)."""
        advertised = self._session_capability("prompt")
        for block in prompt:
            block_type = block.get("type") if isinstance(block, dict) else None
            if block_type in self._BASELINE_PROMPT_TYPES:
                continue
            capability = self._PROMPT_CAPABILITY_FOR_TYPE.get(block_type)
            if (
                capability is None
                or not isinstance(advertised, dict)
                or advertised.get(capability) is None
            ):
                return -32602, f"Invalid params: unsupported content type {block_type!r}"
        return None

    def _unknown_skill_rejection(self, prompt: list[Any]) -> tuple[int, str] | None:
        """`-32602` for a `skill` block whose `name` is not one of the agent's skill entries
        (slash-commands.mdx:257). Only reached once `skill` is advertised."""
        listed = {cmd.get("name") for cmd in self._skill_commands}
        for block in prompt:
            if isinstance(block, dict) and block.get("type") == "skill" and block.get("name") not in listed:
                return -32602, f"Invalid params: no invocable skill named {block.get('name')!r}"
        return None

    @staticmethod
    def _contentless_resource_rejection(prompt: list[Any]) -> tuple[int, str] | None:
        for block in prompt:
            if isinstance(block, dict) and block.get("type") == "resource":
                resource = block.get("resource")
                if not (isinstance(resource, dict) and ("text" in resource or "blob" in resource)):
                    return -32602, "Invalid params: embedded resource has neither text nor blob"
        return None

    def _mid_turn_action(self, session_id: Any) -> bool:
        """Hook fired once, right after the running update, before the reply chunk/idle. Return
        `True` to defer finishing the turn to a later `_handle_response` call (the action itself
        must arrange to call `_finish_turn` once it resolves); `False` (the default -- also used
        by an action that fires-and-forgets, not waiting for any reply) to finish the turn
        immediately, in the same call."""
        return False

    def _finish_turn(self, session_id: Any, stop_reason: str | None = None) -> None:
        """Send the closing `agent_message_chunk` and the terminating idle. `stop_reason`
        defaults to `self._stop_reason()` when omitted -- callers that already know the outcome
        (e.g. `AsksPermissionAgent`, once the permission answer is in) can pass it explicitly."""
        stop_reason = stop_reason if stop_reason is not None else self._stop_reason()
        self._finish_cancellable_work(session_id)
        if self._report_background_work and stop_reason != "cancelled":
            self._run_background_work(session_id)
        self._message_count += 1
        reply_message_id = f"msg-{self._message_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "agent_message_chunk",
                "messageId": reply_message_id,
                "content": {"type": "text", "text": "ok"},
            },
        )
        self._send_idle_update(session_id, stop_reason)
        self._finish_outlasting_background(session_id)
        if self._report_background_work and self._background_after_idle and stop_reason != "cancelled":
            self._start_background_after_idle(session_id)

    def _start_hung_background_work(self, session_id: Any) -> None:
        """For `background_outlives_turn="keep"`: a `__hang__` turn lists the session's background
        work on its first `running` snapshot, and it stays listed when `session/cancel` ends the
        turn: that work is not covered (prompt-lifecycle.mdx:1471)."""
        if self._report_background_work and self._background_outlives_turn == "keep":
            self._list_background_item(session_id)

    def _start_cancellable_work(self, session_id: Any) -> None:
        """For `cancellable_work`: one tool call and one terminal that advertise
        `capabilities.cancel` and stay open until cancelled or the turn ends."""
        if not self._cancellable_work:
            return
        self._tool_call_count += 1
        tool_call_id = f"tool-live-{self._tool_call_count:04d}"
        self._terminal_count += 1
        terminal_id = f"term-live-{self._terminal_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "title": "Waiting on a long task",
                "kind": "execute",
                "status": "in_progress",
                "capabilities": {"cancel": {}},
            },
        )
        self._send_update(
            session_id,
            {
                "sessionUpdate": "terminal_update",
                "terminalId": terminal_id,
                "command": "sleep 600",
                "cwd": "/tmp",
                "capabilities": {"cancel": {}},
            },
        )
        self._open_tool_calls.setdefault(session_id, []).append(tool_call_id)
        self._open_terminals.setdefault(session_id, []).append(terminal_id)

    def _start_uncancellable_work(self, session_id: Any) -> None:
        """For `uncancellable_work`: one tool call and one terminal that do not advertise
        `capabilities.cancel` and stay live until the turn ends."""
        if not self._uncancellable_work:
            return
        self._tool_call_count += 1
        tool_call_id = f"tool-fixed-{self._tool_call_count:04d}"
        self._terminal_count += 1
        terminal_id = f"term-fixed-{self._terminal_count:04d}"
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "title": "Applying a migration",
                "kind": "execute",
                "status": "in_progress",
            },
        )
        self._send_update(
            session_id,
            {"sessionUpdate": "terminal_update", "terminalId": terminal_id, "command": "make", "cwd": "/tmp"},
        )
        self._fixed_items.setdefault(session_id, []).extend(
            [("tool_call", tool_call_id), ("terminal", terminal_id)]
        )

    def _finish_fixed_item(self, session_id: Any, item_id: str) -> None:
        """Complete a live `uncancellable_work` item (no-op once it is finished)."""
        items = self._fixed_items.get(session_id, [])
        for kind, fixed_id in list(items):
            if fixed_id != item_id:
                continue
            items.remove((kind, fixed_id))
            if kind == "tool_call":
                update = {"sessionUpdate": "tool_call_update", "toolCallId": item_id, "status": "completed"}
            else:
                update = {"sessionUpdate": "terminal_update", "terminalId": item_id, "exitStatus": {"exitCode": 0}}
            self._send_update(session_id, update)

    def _item_session_active(self, session_id: Any) -> bool:
        """Whether `tool_call/cancel`/`terminal/cancel` may name `session_id`: a live session, or
        a subagent's child session, announced with `subagent_update` (`error.mdx:62`) or holding
        items of its own (a fixture registers those in `_open_tool_calls`/`_open_terminals`
        without creating it). A closed session is not."""
        try:
            if session_id in self._sessions:
                return True
            if session_id in self._closed_sessions:
                return False
            return (
                session_id in self._child_sessions
                or session_id in self._open_tool_calls
                or session_id in self._open_terminals
            )
        except TypeError:  # an unhashable `sessionId`
            return False

    def _handle_tool_call_cancel(self, msg_id: Any, params: dict[str, Any]) -> None:
        """`tool_call/cancel` (tool-calls.mdx:464-465): `{}` once accepted, then the
        confirmation; `-32002` for a session that is not active (`_unknown_session`), checked
        first (error.mdx:56-58), then `-32602` for an id that is not an open cancellable tool
        call."""
        session_id, tool_call_id = params.get("sessionId"), params.get("toolCallId")
        if not self._item_session_active(session_id):
            self._unknown_session(msg_id, session_id)
            return
        if tool_call_id not in self._open_tool_calls.get(session_id, []):
            self._error(msg_id, -32602, "Unknown, final or not cancellable tool call")
            return
        self._reply(msg_id, {})
        self._confirm_tool_call_cancel(session_id, tool_call_id)

    def _confirm_tool_call_cancel(self, session_id: Any, tool_call_id: str) -> None:
        """Hook: the final `tool_call_update` that confirms an accepted cancel."""
        self._close_tool_call(session_id, tool_call_id)

    def _close_tool_call(self, session_id: Any, tool_call_id: str) -> None:
        self._open_tool_calls[session_id].remove(tool_call_id)
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "status": "cancelled",
                "capabilities": None,
            },
        )

    def _handle_terminal_cancel(self, msg_id: Any, params: dict[str, Any]) -> None:
        """`terminal/cancel` (tool-calls.mdx:620-621): `{}` once accepted, then the confirmation;
        `-32002` for a session that is not active (`_unknown_session`), checked first
        (error.mdx:56-58), then `-32602` for an id that is not a running cancellable terminal."""
        session_id, terminal_id = params.get("sessionId"), params.get("terminalId")
        if not self._item_session_active(session_id):
            self._unknown_session(msg_id, session_id)
            return
        if terminal_id not in self._open_terminals.get(session_id, []):
            self._error(msg_id, -32602, "Unknown, exited or not cancellable terminal")
            return
        self._reply(msg_id, {})
        self._confirm_terminal_cancel(session_id, terminal_id)

    def _confirm_terminal_cancel(self, session_id: Any, terminal_id: str) -> None:
        """Hook: the `terminal_update` that sets `exitStatus` for an accepted cancel."""
        self._close_terminal(session_id, terminal_id)

    def _close_terminal(self, session_id: Any, terminal_id: str) -> None:
        self._open_terminals[session_id].remove(terminal_id)
        self._send_update(
            session_id,
            {
                "sessionUpdate": "terminal_update",
                "terminalId": terminal_id,
                "exitStatus": {"signal": "SIGTERM"},
                "capabilities": None,
            },
        )

    def _finish_cancellable_work(self, session_id: Any) -> None:
        """The turn ends: whatever `_start_cancellable_work` or `_start_uncancellable_work` left
        open is finalized first."""
        for tool_call_id in list(self._open_tool_calls.get(session_id, [])):
            self._close_tool_call(session_id, tool_call_id)
        for terminal_id in list(self._open_terminals.get(session_id, [])):
            self._close_terminal(session_id, terminal_id)
        for _kind, item_id in list(self._fixed_items.get(session_id, [])):
            self._finish_fixed_item(session_id, item_id)

    def _run_background_work(self, session_id: Any) -> None:
        """One background tool call: announced, listed on a repeated `running` snapshot, then
        finalized and taken off the list, so the next snapshot (the turn-ending idle) removes
        it."""
        listed = self._background.setdefault(session_id, [])
        if self._background_outlives_turn == "keep" and listed:
            return
        tool_call_id = self._list_background_item(session_id)
        self._send_running_update(session_id)
        if self._background_outlives_turn is not None:
            if self._background_outlives_turn == "finish":
                self._outlasting_background[session_id] = tool_call_id
            return
        self._finalize_background_item(session_id, tool_call_id)
        listed.remove({"type": "tool_call", "toolCallId": tool_call_id})

    def _list_background_item(self, session_id: Any) -> str:
        """Announce a new background tool call and put it on the session's list. In `keep` mode a
        session has at most one."""
        listed = self._background.setdefault(session_id, [])
        if self._background_outlives_turn == "keep" and listed:
            return listed[0]["toolCallId"]
        self._tool_call_count += 1
        tool_call_id = f"tool-bg-{self._tool_call_count:04d}"
        self._announce_background_item(session_id, tool_call_id)
        listed.append({"type": "tool_call", "toolCallId": tool_call_id})
        return tool_call_id

    def _finish_outlasting_background(self, session_id: Any) -> None:
        """For `background_outlives_turn="finish"`: the work ends after the turn's idle. Its final
        status is sent, it leaves the list, and the state is re-sent with the updated list
        (prompt-lifecycle.mdx:219-220)."""
        tool_call_id = self._outlasting_background.pop(session_id, None)
        if tool_call_id is None:
            return
        self._finalize_background_item(session_id, tool_call_id)
        self._background[session_id].remove({"type": "tool_call", "toolCallId": tool_call_id})
        self._resend_background_state(session_id)

    def _start_background_after_idle(self, session_id: Any) -> None:
        """Hook for `background_after_idle`: background work starts while the session is `idle`.
        The item is announced, the state is re-sent with it listed (prompt-lifecycle.mdx:219),
        then it ends and the state is re-sent without it, leaving nothing live."""
        tool_call_id = self._list_background_item(session_id)
        self._resend_background_state(session_id)
        self._finalize_background_item(session_id, tool_call_id)
        self._background[session_id].remove({"type": "tool_call", "toolCallId": tool_call_id})
        self._resend_background_state(session_id)

    def _resend_background_state(self, session_id: Any) -> None:
        """Hook: the repeated `idle` snapshot (no new stop reason) that follows a change of the
        background list (prompt-lifecycle.mdx:219)."""
        self._send_idle_update(session_id, None)

    def _announce_background_item(self, session_id: Any, tool_call_id: str) -> None:
        """Hook: the `tool_call_update` sent before the first snapshot that lists the item."""
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": tool_call_id,
                "title": "Watching for changes",
                "kind": "other",
                "status": "in_progress",
            },
        )

    def _finalize_background_item(self, session_id: Any, tool_call_id: str) -> None:
        """Hook: the final status sent before the snapshot that removes the item."""
        self._send_update(
            session_id,
            {"sessionUpdate": "tool_call_update", "toolCallId": tool_call_id, "status": "completed"},
        )

    def _with_background(self, session_id: Any, update: dict[str, Any]) -> dict[str, Any]:
        """Hook: `update` (a `state_update`) carrying the session's current `background` list."""
        return {**update, "background": [dict(item) for item in self._background.get(session_id, [])]}

    def _reply_to_prompt(self, msg_id: Any, message_id: str) -> None:
        self._reply(msg_id, {"messageId": message_id})

    def _send_user_message_update(self, session_id: Any, message_id: str, prompt: Any) -> None:
        self._send_update(
            session_id,
            {"sessionUpdate": "user_message", "messageId": message_id, "content": prompt},
        )

    def _send_running_update(self, session_id: Any) -> None:
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})

    def _stop_reason(self) -> str:
        return "end_turn"

    def _send_idle_update(self, session_id: Any, stop_reason: str | None) -> None:
        update: dict[str, Any] = {"sessionUpdate": "state_update", "state": "idle"}
        if stop_reason is not None:
            update["stopReason"] = stop_reason
        self._send_update(session_id, update)

    def _record_history(self, session_id: Any, update: dict[str, Any]) -> None:
        """Append `update` to `session_id`'s replayable history (R9), primed with a synthetic
        whole-message entry (`content: []`) the first time a `*_chunk` update's `messageId` is
        seen -- so a replay of chunk-built history is itself schema-shaped, even though this
        fixture never actually emits a chunk itself."""
        kind = update.get("sessionUpdate")
        if kind not in self._WHOLE_MESSAGE_KINDS and kind not in self._CHUNK_MESSAGE_KINDS:
            return
        history = self._history.setdefault(session_id, [])
        if kind in self._CHUNK_MESSAGE_KINDS:
            message_id = update.get("messageId")
            primed = self._primed_message_ids.setdefault(session_id, set())
            if message_id not in primed:
                primed.add(message_id)
                whole_kind = kind[: -len("_chunk")]
                history.append(
                    {"sessionUpdate": whole_kind, "messageId": message_id, "content": []}
                )
        history.append(dict(update))
        self._save_session_state(session_id)

    def _send_update(self, session_id: Any, update: dict[str, Any]) -> None:
        if self._report_background_work and update.get("sessionUpdate") == "state_update":
            update = self._with_background(session_id, update)
        if update.get("sessionUpdate") == "subagent_update" and isinstance(update.get("sessionId"), str):
            self._child_sessions.add(update["sessionId"])
        self._record_history(session_id, update)
        self._notify("session/update", {"sessionId": session_id, "update": update})

    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        self._note_success_reply(msg_id)
        self._write({"jsonrpc": "2.0", "id": msg_id, "result": result})

    def _note_success_reply(self, msg_id: Any) -> None:
        """A success reply to the `initialize` in flight completes initialization. A fixture that
        writes its own `initialize` result instead of calling `_reply` calls this."""
        if self._pending_initialize == (msg_id,):
            self._initialized = True
            self._init_failed = False
            self._pending_initialize = None

    def _error(self, msg_id: Any, code: int, message: str, data: Any = None) -> None:
        error: dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            error["data"] = data
        self._write({"jsonrpc": "2.0", "id": msg_id, "error": error})

    def _unknown_session(self, msg_id: Any, session_id: Any) -> None:
        self._error(msg_id, -32002, "Resource not found", {"sessionId": session_id})

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        self._write({"jsonrpc": "2.0", "method": method, "params": params})

    def _write(self, obj: dict[str, Any]) -> None:
        self._write_line(obj)

    @staticmethod
    def _write_line(obj: dict[str, Any] | list[Any]) -> None:
        sys.stdout.write(json.dumps(obj, separators=(",", ":")) + "\n")
        sys.stdout.flush()


class AsksPermissionAgent(ConformingAgent):
    """Conforming, but sends `session/request_permission` mid-turn (after the running update)
    and only finishes the turn once the client answers -- the normal shape a real tool-using
    agent produces (`title`/`options` required, each option carrying `optionId`/`name`/`kind`).
    Reports `requires_action` while blocked and honors the outcome (`_after_permission`).

    `session/cancel` while blocked stops waiting: it withdraws the request with
    `$/cancel_request` and ends the work as for a `cancelled` outcome, without the answer
    (prompt-lifecycle.mdx:1477). `session/close` withdraws it the same way before responding
    (session-setup.mdx:477). A late answer is ignored. The self-test for `ACP-PERM-201`/
    `ACP-PATCH-209`/`ACP-STATE-205`/`ACP-CANCEL-209`/`ACP-CANCEL-213`/`ACP-CLOSE-205`.

    With `permission_tool_call=True` the request carries a `tool_call` subject that creates a
    `pending` tool call. The tool call ends `completed` only when the answer selects an offered
    `allow_*` option, else `cancelled` (tool-calls.mdx:344,349-354,429): the self-test for
    `ACP-PERM-203`/`ACP-PERM-002`. An approved tool call reports `in_progress` before
    `completed`.

    With `per_request_option_ids=True` (opt-in) each request's `optionId`s carry the request's
    number (`allow-once-2`), so an id offered on an earlier request is absent from a later one:
    the self-test for the `stale_option` policy. The default keeps constant ids, which that
    policy cannot probe.
    """

    def __init__(
        self, *, permission_tool_call: bool = False, per_request_option_ids: bool = False, **kwargs: Any
    ) -> None:
        super().__init__(**kwargs)
        self._per_request_option_ids = per_request_option_ids
        self._offered_options: dict[Any, list[dict[str, Any]]] = {}  # request id -> options sent
        self._answered_options: list[dict[str, Any]] = []  # the options of the request being answered
        self._perm_counter = 0
        self._pending_permission: dict[str, Any] | None = None
        self._permission_tool_call = permission_tool_call
        self._permission_tool_call_id: str | None = None  # the subject's tool call, until settled
        self._permission_approved = False

    def _mid_turn_action(self, session_id: Any) -> bool:
        perm_id = self._next_permission_id()
        self._pending_permission = {"perm_id": perm_id, "session_id": session_id}
        if self._permission_tool_call:
            self._tool_call_count += 1
            self._permission_tool_call_id = f"tool-perm-{self._tool_call_count:04d}"
        # ACP-PATCH-209: report `requires_action` while blocked on the client's answer.
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "requires_action"})
        self._send_permission_request(perm_id, session_id)
        return True  # defer finishing the turn to `_handle_response`, below

    def _send_permission_request(self, perm_id: Any, session_id: Any) -> None:
        params: dict[str, Any] = {
            "sessionId": session_id,
            "title": "Allow this action?",
            "options": self._permission_options(),
        }
        self._offered_options[perm_id] = params["options"]
        subject = self._permission_subject()
        if subject is not None:
            params["subject"] = subject
        self._write(
            {"jsonrpc": "2.0", "id": perm_id, "method": "session/request_permission", "params": params}
        )

    def _permission_subject(self) -> dict[str, Any] | None:
        """Hook: the request's `subject`. With `permission_tool_call`, a `tool_call` subject (the
        tool call's first report, so it carries the title); else none."""
        if self._permission_tool_call_id is None:
            return None
        return {
            "type": "tool_call",
            "toolCall": {
                "toolCallId": self._permission_tool_call_id,
                "title": "Editing a file",
                "kind": "edit",
                "status": "pending",
            },
        }

    def _approves(self, outcome: dict[str, Any]) -> bool:
        """Whether `outcome` selects an `allow_*` option offered in the request being answered; an
        unmatched `optionId` is not approval (tool-calls.mdx:349-354)."""
        return outcome.get("outcome") == "selected" and any(
            option.get("optionId") == outcome.get("optionId")
            and str(option.get("kind")).startswith("allow")
            for option in self._answered_options
        )

    def _permission_tool_call_status(self, outcome: Any) -> str:
        """Hook: the final status of the permission's tool call for `outcome`."""
        return "completed" if outcome != "cancelled" and self._permission_approved else "cancelled"

    def _settle_permission_tool_call(self, session_id: Any, outcome: Any) -> None:
        tool_call_id, self._permission_tool_call_id = self._permission_tool_call_id, None
        if tool_call_id is not None:
            if self._permission_tool_call_status(outcome) == "completed":
                # An approved operation runs before it completes.
                self._send_update(
                    session_id,
                    {"sessionUpdate": "tool_call_update", "toolCallId": tool_call_id, "status": "in_progress"},
                )
            self._send_update(
                session_id,
                {
                    "sessionUpdate": "tool_call_update",
                    "toolCallId": tool_call_id,
                    "status": self._permission_tool_call_status(outcome),
                },
            )

    def _next_permission_id(self) -> Any:
        """Hook: the JSON-RPC `id` of the next permission request."""
        self._perm_counter += 1
        return f"perm-{self._perm_counter}"

    def _permission_options(self) -> list[dict[str, Any]]:
        suffix = f"-{self._perm_counter}" if self._per_request_option_ids else ""
        return [
            {"optionId": f"allow-once{suffix}", "name": "Allow", "kind": "allow_once"},
            {"optionId": f"reject-once{suffix}", "name": "Reject", "kind": "reject_once"},
        ]

    def _handle_response(self, message: dict[str, Any]) -> None:
        pending = self._pending_permission
        if pending is None or message.get("id") != pending["perm_id"]:
            return  # not a reply to our own outstanding permission request
        self._pending_permission = None
        self._answered_options = self._offered_options.get(pending["perm_id"], [])
        result = message.get("result") or {}
        answer = result.get("outcome") if isinstance(result.get("outcome"), dict) else {}
        self._permission_approved = self._approves(answer)
        self._after_permission(pending["session_id"], answer.get("outcome"))

    def _send_cancel_request(self, pending: dict[str, Any]) -> None:
        self._notify("$/cancel_request", {"requestId": pending["perm_id"]})

    def _on_cancel_while_blocked(self, pending: dict[str, Any]) -> None:
        """Hook: `session/cancel` arrived while `pending` is unanswered. Stops waiting, withdraws
        it, and ends the work as for a `cancelled` outcome."""
        self._pending_permission = None
        self._send_cancel_request(pending)
        self._after_permission(pending["session_id"], "cancelled")

    def _withdraw_on_close(self, pending: dict[str, Any]) -> None:
        """Hook: withdraw `pending` before the `session/close` response."""
        self._send_cancel_request(pending)

    def _handle_cancel(self, params: dict[str, Any]) -> None:
        pending = self._pending_permission
        if pending is not None and pending["session_id"] == params.get("sessionId"):
            self._on_cancel_while_blocked(pending)
            return
        super()._handle_cancel(params)

    def _handle_close_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        # ACP-CLOSE-203/205: closing a session blocked on our permission request withdraws it,
        # then cancels that work, so its cancelled idle goes out before the close response.
        self._withdraw_pending_permission(params.get("sessionId"))
        super()._handle_close_session(msg_id, params)

    def _handle_delete_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        # ACP-DELETE-204: deleting cancels the work as `session/close` does, so a permission
        # request it is blocked on is withdrawn and the cancelled idle sent before the response.
        self._withdraw_pending_permission(params.get("sessionId"))
        super()._handle_delete_session(msg_id, params)

    def _close_for_archive(self, session_id: Any) -> None:
        # Archiving closes the session, so a permission request it is blocked on is withdrawn too.
        self._withdraw_pending_permission(session_id)
        super()._close_for_archive(session_id)

    def _withdraw_pending_permission(self, session_id: Any) -> None:
        pending = self._pending_permission
        if pending is not None and pending["session_id"] == session_id:
            self._pending_permission = None
            self._withdraw_on_close(pending)
            self._settle_permission_tool_call(pending["session_id"], "cancelled")
            self._send_idle_update(pending["session_id"], "cancelled")

    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        """Hook: a `cancelled` outcome ends the blocked work without resuming (`idle` straight
        from `requires_action`); anything else reports `running` before resuming output
        (`ACP-STATE-205`) and finishes with `end_turn`. A `permission_tool_call` is settled
        first, or right after `running`."""
        if outcome == "cancelled":
            self._settle_permission_tool_call(session_id, outcome)
            self._send_idle_update(session_id, "cancelled")
            return
        self._send_update(session_id, {"sessionUpdate": "state_update", "state": "running"})
        self._settle_permission_tool_call(session_id, outcome)
        self._finish_turn(session_id, "end_turn")


class SendsClientRequestAgent(ConformingAgent):
    """Conforming, but fires one arbitrary agent -> client request mid-turn (after the running
    update) and continues immediately -- it never waits for a reply, since the CLIENTCAP
    fixtures built on this only care *whether/what* was sent, not how the mock client answered
    it. Subclasses provide the method name (`_client_request_method`) and, optionally, its
    params (`_client_request_params`, empty `{}` by default).
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._probe_counter = 0

    def _client_request_method(self) -> str:
        raise NotImplementedError

    def _client_request_params(self, session_id: Any) -> dict[str, Any]:
        return {}

    def _mid_turn_action(self, session_id: Any) -> bool:
        self._probe_counter += 1
        self._write(
            {
                "jsonrpc": "2.0",
                "id": f"probe-{self._probe_counter}",
                "method": self._client_request_method(),
                "params": self._client_request_params(session_id),
            }
        )
        return False  # fire-and-forget: finish the turn immediately, in the same call
