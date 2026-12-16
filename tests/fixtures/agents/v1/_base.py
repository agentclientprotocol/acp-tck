"""Shared core for the conforming fixture agent, reused by several fixture scripts.

Not part of the installed `tck` package: fixture scripts are launched as standalone
subprocesses (`python .../conforming.py`), so they import this module by inserting their own
directory onto `sys.path` rather than a package-relative import.

"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path, PurePath
from typing import Any, Callable

PROTOCOL_VERSION = 1

# The five `ContentBlock` variants (`schema/v1/schema.unstable.json#/$defs/ContentBlock`, discriminated by `type`) --
# used by `_content_block_error` below to give `session/prompt` schema-shape strictness
# equivalent to `_handle_authenticate`'s `methodId` check.
_VALID_CONTENT_BLOCK_TYPES = {"text", "image", "audio", "resource", "resource_link"}

# Capability-gated methods keyed under `agentCapabilities.sessionCapabilities`.
_SESSION_CAPABILITY_KEYS = {
    "session/list": "list",
    "session/resume": "resume",
    "session/close": "close",
    "session/delete": "delete",
    "session/archive": "archive",
    "session/unarchive": "archive",
    "session/options": "options",
    "session/set_title": "title",
    "session/status": "status",
}

# `schema/v1/schema.unstable.json#/$defs/SessionArchiveFilter`: the values every agent
# advertising `archive` supports (omitted/`null` means `exclude`).
_ARCHIVE_FILTERS = {"exclude", "include", "only"}


def _content_block_error(block: Any) -> str | None:
    """`None` if `block` is a structurally valid `ContentBlock`, else a short description of what
    is wrong. Deliberately cheap: required-field presence and type only, not exhaustive schema
    validation."""
    if not isinstance(block, dict):
        return f"content block must be an object, got {type(block).__name__}"
    block_type = block.get("type")
    if block_type not in _VALID_CONTENT_BLOCK_TYPES:
        return f"unknown content block type {block_type!r}"
    if block_type == "text" and not isinstance(block.get("text"), str):
        return "'text' block missing a string 'text' field"
    if block_type in ("image", "audio") and not (
        isinstance(block.get("data"), str) and isinstance(block.get("mimeType"), str)
    ):
        return f"'{block_type}' block missing a string 'data' and/or 'mimeType' field"
    if block_type == "resource_link" and not (
        isinstance(block.get("uri"), str) and isinstance(block.get("name"), str)
    ):
        return "'resource_link' block missing a string 'uri' and/or 'name' field"
    if block_type == "resource" and not isinstance(block.get("resource"), dict):
        return "'resource' block missing an object 'resource' field"
    return None


class ConformingAgent:
    """A minimal, deterministic, offline ACP v1 agent.

    Handles `initialize`, `session/new`, `session/prompt`, `session/cancel`, `$/cancel_request`
    (answers a pending prompt with `-32800`), and the harness-only `_tck/env` extension method
    used to prove env-var overrides reach the child.
    Any other method gets `-32601`. Exits cleanly on stdin EOF (the `for` loop over
    `sys.stdin` simply ends).

    `capabilities`, if given, is merged verbatim into the `initialize` result's
    `agentCapabilities` (used by `conforming_full.py` to advertise `loadSession` and every
    `sessionCapabilities` marker; `conforming.py` passes `None`, i.e. `{}`, so every
    capability-conditional test SKIPs against it). The `session/load`, `session/resume`,
    `session/list`, `session/delete`, and `session/close` handlers below are implemented
    unconditionally (not gated on whether
    `capabilities` mentions them) since the conformance suite itself only ever calls them
    behind a `@pytest.mark.capability(...)` marker that already SKIPs when unadvertised --
    keeping the logic ungated here just means it's available to any fixture that wants it via
    subclassing (see the `ACP-LOAD-*`/`ACP-RESUME-*` defect fixtures).

    A session-scoped request naming a session this connection never created, loaded, or
    resumed (or already closed) is answered by `_unknown_session`: `-32002` with
    `data.sessionId` (`error.mdx` "Unknown sessions"). `session/load` and `session/resume`
    behave the same; defect fixtures override `_unknown_session` or the handlers to break it.
    `session/close` and `session/delete` of an unknown id succeed silently; `session/archive`
    and `session/unarchive` of one get `-32002`. An archived session stays in `_sessions` (so it
    can still be listed, unarchived and deleted) with an `archived` flag; `session/list` honors
    the `archived` filter and reports the flag only when `archive` is advertised.

    Each prompt's blocks are kept in the session's history as `user_message_chunk`s (never sent
    live), followed by the agent's reply, so `session/load` replays the whole conversation.

    A closed session stays known and listed (`_closed_sessions`, not `_sessions`, which holds the
    active ones): `session/set_title`, `session/status` (`saved`), `session/options` and
    `session/list` still find it, `session/load`/`session/resume` reopen it, `session/delete`
    removes it, and every request that needs an active session still gets `-32002`.

    `session/set_title` (when `title` is advertised) answers an unknown id with `-32002` +
    `data.sessionId` and a title that is empty after trimming with `-32602`; otherwise it stores
    the trimmed title, echoes it and reports it in `session/list`. The agent never generates a
    title. `session/status` (when `status` is advertised) reports `open` for an active session,
    `saved` for a closed one and `-32002` + `data.sessionId` for an unknown one; `quota/status`
    (when `quota` is advertised) answers `{pools: []}`. With `auth.status` advertised,
    `authenticate` and `logout` are followed by an `auth/status_update` when the snapshot
    changed since the last one sent. `session/list` reports the session's absolute
    `additionalDirectories` when that capability is advertised.

    Three further `error.mdx` behaviors are on by default, each switchable off by a defect
    fixture's class attribute: `_require_initialize` (any request but `initialize` before
    initialization gets `-32600`; the harness-only `_tck/*` probes are exempt),
    `_gate_unadvertised` (`session/load` without `loadSession`, and `session/list`/`resume`/
    `close`/`delete`/`archive`/`unarchive` without the matching `sessionCapabilities` key, and
    `auth/status` without `auth.status`, get `-32601`), and
    `_validate_set_params` (an unknown `modeId`, `configId` or select value on a known session
    gets `-32602`).

    `session/load` and `session/resume` validate a supplied `systemPrompt` like `session/new`
    does and answer `-32602` without loading the session (`session-setup.mdx:431`). With
    `_persist_sessions` on, sessions are also kept in `<cwd>/.tck-fixture-sessions.json`, so a
    later connection to a fresh process can load or resume one (off by default: it writes a
    file into the session's `cwd`).

    Initial config option values (`configOptions` on `session/new`, `session/load` and
    `session/resume`) are handled as `session-config-options.mdx:566-569` says: an entry that does
    not match the schema, or a repeated `configId`, gets `-32602` before anything happens; an entry
    whose id is unknown, whose type does not match the option's or whose value is not allowed is
    ignored; the rest are applied in order, and the setup response reports the resulting values.
    Defect fixtures switch each rule off with the class attributes `_validate_initial_config`,
    `_reject_duplicate_initial_config` and `_ignore_inapplicable_initial_config`.
    """

    _require_initialize = True
    _gate_unadvertised = True
    _validate_set_params = True
    _persist_sessions = False
    _validate_initial_config = True
    _reject_duplicate_initial_config = True
    _ignore_inapplicable_initial_config = True

    def __init__(
        self,
        *,
        on_start: Callable[[], None] | None = None,
        on_message: Callable[[str], None] | None = None,
        capabilities: dict[str, Any] | None = None,
        agent_name: str = "tck-fixture-conforming",
        modes: dict[str, Any] | None = None,
        config_options: list[dict[str, Any]] | None = None,
        auth_methods: list[dict[str, Any]] | None = None,
        require_auth: bool = False,
        emit_mode_update: bool = False,
        mode_update_field: str = "currentModeId",
        ignore_boolean_gating: bool = False,
    ) -> None:
        self._session_count = 0
        self._pending_prompt: dict[str, Any] | None = None
        self._on_start = on_start
        self._on_message = on_message
        self._capabilities = capabilities if capabilities is not None else {}
        self._agent_name = agent_name
        self._sessions: dict[str, dict[str, Any]] = {}
        self._closed_sessions: dict[str, dict[str, Any]] = {}
        self._last_auth_snapshot: dict[str, Any] | None = None
        self._modes = modes
        self._config_options = config_options
        self._auth_methods = auth_methods
        self._require_auth = require_auth
        self._authenticated = False
        self._emit_mode_update = emit_mode_update
        self._mode_update_field = mode_update_field
        self._ignore_boolean_gating = ignore_boolean_gating
        self._client_capabilities: dict[str, Any] = {}
        self._initialized = False
        self._mcp_processes: list[subprocess.Popen] = []

    def run(self) -> None:
        if self._on_start is not None:
            self._on_start()
        for raw_line in sys.stdin:
            line = raw_line.rstrip("\n")
            if not line:
                continue
            if self._on_message is not None:
                self._on_message(line)
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue  # malformed input is a harness test concern, not ours to crash on
            if isinstance(message, dict):
                self._handle(message)

    def _handle(self, message: dict[str, Any]) -> None:
        method = message.get("method")
        if method is None:
            return  # a response, or otherwise not a request/notification -- ignore
        params = message.get("params") or {}
        if "id" in message:
            if not self._reject_request(method, message["id"], params):
                self._handle_request(method, message["id"], params)
        else:
            self._handle_notification(method, params)

    def _method_advertised(self, method: str) -> bool:
        """Whether `method`'s capability gate (if it has one) is advertised."""
        if method == "session/load":
            return self._capabilities.get("loadSession") is True
        if method == "auth/status":
            return (self._capabilities.get("auth") or {}).get("status") is not None
        if method == "quota/status":
            return self._capabilities.get("quota") is not None
        key = _SESSION_CAPABILITY_KEYS.get(method)
        if key is None:
            return True
        return (self._capabilities.get("sessionCapabilities") or {}).get(key) is not None

    def _set_params_error(self, method: str, params: dict[str, Any]) -> str | None:
        """Why a `session/set_mode`/`session/set_config_option` on a known session names a mode,
        config option or select value this agent does not offer, else `None`."""
        if method == "session/set_mode":
            available = (self._modes or {}).get("availableModes") or []
            if params.get("modeId") not in {m.get("id") for m in available}:
                return f"unknown modeId {params.get('modeId')!r}"
            return None
        option = next(
            (o for o in self._visible_config_options() or [] if o.get("id") == params.get("configId")),
            None,
        )
        if option is None:
            return f"unknown configId {params.get('configId')!r}"
        if option.get("type") in (None, "select"):
            values = set()
            for entry in option.get("options") or []:
                # flat `{value, name}` entries, or `{group, name, options: [...]}` groups
                for choice in entry.get("options") or [entry]:
                    values.add(choice.get("value"))
            if params.get("value") not in values:
                return f"unsupported value {params.get('value')!r} for {option['id']!r}"
        return None

    def _reject_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> bool:
        """The `error.mdx` checks that sit in front of every handler (so a fixture overriding
        `_handle_request` keeps them). Answers the request and returns `True` if it is rejected."""
        if method == "initialize":
            self._initialized = True
            return False
        if self._require_initialize and not self._initialized and not method.startswith("_tck/"):
            self._error(msg_id, -32600, "Invalid request: initialize must come first")
            return True
        if self._gate_unadvertised and not self._method_advertised(method):
            self._error(msg_id, -32601, "Method not found")
            return True
        if (
            self._validate_set_params
            and method in ("session/set_mode", "session/set_config_option")
            and params.get("sessionId") in self._sessions
        ):
            problem = self._set_params_error(method, params)
            if problem is not None:
                self._error(msg_id, -32602, f"Invalid params: {problem}")
                return True
        return False

    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "initialize":
            self._client_capabilities = params.get("clientCapabilities") or {}
            self._reply(msg_id, self._initialize_result())
        elif method == "session/new":
            self._handle_new_session(msg_id, params)
        elif method == "session/prompt":
            self._handle_prompt(msg_id, params)
        elif method == "session/load":
            self._handle_load(msg_id, params)
        elif method == "session/resume":
            self._handle_resume(msg_id, params)
        elif method == "session/list":
            self._handle_list(msg_id, params)
        elif method == "session/delete":
            self._handle_delete(msg_id, params)
        elif method == "session/close":
            self._handle_close(msg_id, params)
        elif method == "session/archive":
            self._handle_archive(msg_id, params, archived=True)
        elif method == "session/unarchive":
            self._handle_archive(msg_id, params, archived=False)
        elif method == "session/options":
            self._handle_options(msg_id, params)
        elif method == "session/set_mode":
            self._handle_set_mode(msg_id, params)
        elif method == "session/set_config_option":
            self._handle_set_config_option(msg_id, params)
        elif method == "authenticate":
            self._handle_authenticate(msg_id, params)
        elif method == "logout":
            self._handle_logout(msg_id, params)
        elif method == "auth/status":
            self._handle_auth_status(msg_id, params)
        elif method == "session/set_title":
            self._handle_set_title(msg_id, params)
        elif method == "session/status":
            self._handle_session_status(msg_id, params)
        elif method == "quota/status":
            self._reply(msg_id, {"pools": []})
        elif method == "_tck/env":
            self._reply(msg_id, {"value": os.environ.get(params.get("name", ""))})
        elif method == "_tck/big":
            # Harness-only probe (`_`-prefixed, per Req 42): reply with a `size`-byte string so
            # tests can exercise the line-limit handling in `AgentProcess._read_raw_line`
            # without needing a dedicated fixture.
            size = params.get("size", 2_000_000)
            self._reply(msg_id, {"value": "x" * size})
        else:
            self._error(msg_id, -32601, "Method not found")

    def _handle_notification(self, method: str, params: dict[str, Any]) -> None:
        if method == "session/cancel" and self._pending_prompt is not None:
            if self._pending_prompt["session_id"] == params.get("sessionId"):
                pending = self._pending_prompt
                self._pending_prompt = None
                self._reply(pending["id"], {"stopReason": "cancelled"})
        elif method == "$/cancel_request" and self._pending_prompt is not None:
            if self._pending_prompt["id"] == params.get("requestId"):
                pending = self._pending_prompt
                self._pending_prompt = None
                self._error(pending["id"], -32800, "Request cancelled")
        # other/unknown notifications (including unrecognized `_`-prefixed ones, and
        # `$/cancel_request` for an unknown id) are ignored

    def _initialize_result(self) -> dict[str, Any]:
        # Only version 1 is supported, so the response is always 1 -- never echo a version
        # the agent does not actually support (protocol-surface report, Req #5).
        result: dict[str, Any] = {
            "protocolVersion": PROTOCOL_VERSION,
            "agentCapabilities": dict(self._capabilities),
            "agentInfo": {"name": self._agent_name, "version": "0.0.0"},
        }
        if self._auth_methods is not None:
            result["authMethods"] = self._auth_methods
        return result

    def _client_advertised_boolean_config(self) -> bool:
        session_caps = self._client_capabilities.get("session")
        if not isinstance(session_caps, dict):
            return False
        return session_caps.get("configOptions", {}).get("boolean") is not None

    def _visible_config_options(self) -> list[dict[str, Any]] | None:
        """`self._config_options`, filtered to honor Req 33: a `type: "boolean"` option is
        dropped unless the client advertised `clientCapabilities.session.configOptions.boolean`
        -- unless `ignore_boolean_gating` is set (used by the `boolean_option_unadvertised.py`
        defect fixture, which deliberately violates this MUST NOT for ACP-CONFIG-003)."""
        if self._config_options is None:
            return None
        if self._ignore_boolean_gating or self._client_advertised_boolean_config():
            return list(self._config_options)
        return [opt for opt in self._config_options if opt.get("type") != "boolean"]

    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._require_auth and not self._authenticated:
            self._error(msg_id, -32000, "Authentication required")
            return
        if not isinstance(params.get("cwd"), str):
            self._error(msg_id, -32602, "Invalid params: missing 'cwd'")
            return
        system_prompt_error = self._system_prompt_error(params.get("systemPrompt"))
        if system_prompt_error is not None:
            self._error(msg_id, -32602, f"Invalid params: {system_prompt_error}")
            return
        if self._refuses_initial_config(msg_id, params):
            return
        self._launch_mcp_servers(params.get("mcpServers") or [])
        self._session_count += 1
        session_id = f"sess-{self._session_count:04d}"
        self._sessions[session_id] = {
            "cwd": params.get("cwd"),
            "history": [],
            "additionalDirectories": self._absolute_directories(params.get("additionalDirectories")),
        }
        self._persist(session_id)
        self._apply_initial_config(params)
        result: dict[str, Any] = {"sessionId": session_id}
        if self._modes is not None:
            result["modes"] = self._modes
        visible_config = self._visible_config_options()
        if visible_config is not None:
            result["configOptions"] = visible_config
        self._reply(msg_id, result)

    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        """`session/options`: the modes and config options a session would start with, without
        creating or resuming one, sending an update or connecting to an MCP server. With a
        `sessionId` it answers for that session, an unknown one getting `-32002`."""
        if not isinstance(params.get("cwd"), str):
            self._error(msg_id, -32602, "Invalid params: missing 'cwd'")
            return
        session_id = params.get("sessionId")
        if session_id is not None:
            self._restore(session_id, params.get("cwd"))
            if session_id not in self._sessions and session_id not in self._closed_sessions:
                self._unknown_session(msg_id, session_id)
                return
        result: dict[str, Any] = {}
        if self._modes is not None:
            result["modes"] = self._modes
        visible_config = self._visible_config_options()
        if visible_config is not None:
            result["configOptions"] = visible_config
        self._reply(msg_id, result)

    def _initial_config_error(self, entries: Any) -> str | None:
        """Why `entries` (a request's `configOptions`) must fail the request, else `None`: an
        entry that is not `{configId: str, value: str}` or `{configId: str, type: "boolean",
        value: bool}`, or a repeated `configId` (`session-config-options.mdx:566-567`)."""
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
            value = entry.get("value")
            if entry.get("type") == "boolean":
                well_formed = isinstance(value, bool)
            else:
                well_formed = isinstance(value, str)
            if not well_formed and self._validate_initial_config:
                return f"configOptions entry {entry['configId']!r} has a value that does not match its type"
            if entry["configId"] in seen and self._reject_duplicate_initial_config:
                return f"configOptions names {entry['configId']!r} twice"
            seen.add(entry["configId"])
        return None

    def _refuses_initial_config(self, msg_id: Any, params: dict[str, Any]) -> bool:
        """Answer `-32602` and return `True` if the request's `configOptions` must fail it."""
        error = self._initial_config_error(params.get("configOptions"))
        if error is None:
            return False
        self._error(msg_id, -32602, f"Invalid params: {error}")
        return True

    def _apply_initial_config(self, params: dict[str, Any]) -> None:
        """Apply the request's `configOptions` entries in order. An entry whose id is unknown,
        whose type does not match the option's or whose value is not allowed is ignored
        (`session-config-options.mdx:568`)."""
        for entry in params.get("configOptions") or []:
            if not isinstance(entry, dict):
                continue
            option = next(
                (o for o in self._visible_config_options() or [] if o.get("id") == entry.get("configId")),
                None,
            )
            if option is None:
                continue
            is_boolean = option.get("type") == "boolean"
            if self._ignore_inapplicable_initial_config:
                if is_boolean != (entry.get("type") == "boolean"):
                    continue
                if not is_boolean and entry.get("value") not in self._select_values(option):
                    continue
            option["currentValue"] = entry.get("value")

    @staticmethod
    def _select_values(option: dict[str, Any]) -> set[Any]:
        values = set()
        for entry in option.get("options") or []:
            # flat `{value, name}` entries, or `{group, name, options: [...]}` groups
            for choice in entry.get("options") or [entry]:
                values.add(choice.get("value"))
        return values

    @staticmethod
    def _store_path(cwd: Any) -> Path | None:
        return Path(cwd) / ".tck-fixture-sessions.json" if isinstance(cwd, str) else None

    def _persist(self, session_id: str) -> None:
        session = self._sessions.get(session_id)
        path = self._store_path(session["cwd"]) if session is not None else None
        if not self._persist_sessions or path is None:
            return
        stored = self._read_store(path)
        stored[session_id] = {"cwd": session["cwd"], "history": session["history"]}
        path.write_text(json.dumps(stored))

    @staticmethod
    def _read_store(path: Path) -> dict[str, Any]:
        try:
            return json.loads(path.read_text())
        except (OSError, ValueError):
            return {}

    def _restore(self, session_id: Any, cwd: Any) -> None:
        """Bring a session persisted by an earlier process into `_sessions`, if there is one."""
        path = self._store_path(cwd)
        if (
            not self._persist_sessions
            or path is None
            or session_id in self._sessions
            or session_id in self._closed_sessions
        ):
            return
        stored = self._read_store(path).get(session_id)
        if isinstance(stored, dict):
            self._sessions[session_id] = {"cwd": stored["cwd"], "history": stored["history"]}

    def _refuses_system_prompt(self, msg_id: Any, params: dict[str, Any]) -> bool:
        """Answer `-32602` and return `True` if `params` carries a `systemPrompt` this agent
        cannot apply, before the session is loaded or resumed."""
        error = self._system_prompt_error(params.get("systemPrompt"))
        if error is None:
            return False
        self._error(msg_id, -32602, f"Invalid params: {error}")
        return True

    def _system_prompt_error(self, system_prompt: Any) -> str | None:
        """`None` if `system_prompt` is absent/null or one this agent can apply: `append` mode
        (or `override` when advertised) with only text blocks. An agent MUST error on anything
        else (ACP-SYSPROMPT-002/003)."""
        if system_prompt is None:
            return None
        if not isinstance(system_prompt, dict):
            return "systemPrompt must be an object"
        supported_modes = {"append"}
        sp_caps = self._capabilities.get("sessionCapabilities", {}).get("systemPrompt") or {}
        if (sp_caps.get("mode") or {}).get("override") is not None:
            supported_modes.add("override")
        if system_prompt.get("mode") not in supported_modes:
            return f"unsupported systemPrompt mode {system_prompt.get('mode')!r}"
        content = system_prompt.get("content")
        if not isinstance(content, list) or any(
            not isinstance(block, dict) or block.get("type") != "text" for block in content
        ):
            return "systemPrompt content must be text blocks only"
        return None

    def _launch_mcp_servers(self, servers: list[Any]) -> None:
        """Launch every stdio MCP server entry and send it an MCP `initialize` request, so the
        TCK's stub server can observe the connection (ACP-SESSION-004). The reply is discarded;
        the child exits on its own once this process's end of its stdin closes."""
        for server in servers:
            if not isinstance(server, dict) or "type" in server or not server.get("command"):
                continue  # only stdio entries (no `type`) are launched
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

    def _handle_set_mode(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        mode_id = params.get("modeId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        if self._modes is not None:
            self._modes["currentModeId"] = mode_id
        self._reply(msg_id, {})
        if self._emit_mode_update:
            self._notify(
                "session/update",
                {
                    "sessionId": session_id,
                    "update": {
                        "sessionUpdate": "current_mode_update",
                        self._mode_update_field: mode_id,
                    },
                },
            )

    def _handle_set_config_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        config_id = params.get("configId")
        value = params.get("value")
        if self._config_options is not None:
            for option in self._config_options:
                if option.get("id") == config_id:
                    option["currentValue"] = value
                    break
        self._reply(msg_id, {"configOptions": self._visible_config_options() or []})

    def _handle_authenticate(self, msg_id: Any, params: dict[str, Any]) -> None:
        # `methodId` is schema-required and must name one of the ids this agent actually
        # advertised in `initialize`'s `authMethods` -- fixture strictness: a lenient fixture
        # that authenticates on any (or no) methodId hides whether the TCK's own `authenticate`
        # request has the right shape, and lets a wrong `--tck-auth-method` silently "succeed"
        # instead of leaving the agent gated (see `gated_by_auth.py`).
        method_id = params.get("methodId")
        valid_ids = {m.get("id") for m in (self._auth_methods or [])}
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
        """`auth/status_update` with the current snapshot when `auth.status` is advertised and it
        differs from the last one sent on this connection (`AuthStatusUpdateNotification`)."""
        if not self._method_advertised("auth/status"):
            return
        snapshot = self._auth_status_snapshot()
        if snapshot != self._last_auth_snapshot:
            self._last_auth_snapshot = snapshot
            self._notify("auth/status_update", snapshot)

    def _handle_auth_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        # A pure query, answered whether or not the connection is authenticated
        # (`schema/v1/schema.unstable.json#/$defs/AuthStatusRequest`).
        self._reply(msg_id, self._auth_status_snapshot())

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        # Fixture strictness: validate every content block's shape, instead of silently
        # accepting anything -- this is the fixture's own outgoing-request-shape policy.
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        prompt = params.get("prompt")
        if not isinstance(prompt, list) or not prompt:
            self._error(msg_id, -32602, "Invalid params: 'prompt' must be a non-empty array")
            return
        for block in prompt:
            block_error = _content_block_error(block)
            if block_error is not None:
                self._error(msg_id, -32602, f"Invalid params: {block_error}")
                return
        first_text = next(
            (
                block.get("text", "")
                for block in prompt
                if isinstance(block, dict) and block.get("type") == "text"
            ),
            "",
        )
        self._record_prompt(session_id, prompt)
        self._send_update(session_id, first_text)
        if first_text == "__hang__":
            # Deliberately do not respond until `session/cancel` arrives for this session --
            # this is how the cancel flow is made testable (see task spec, fixture #1). The
            # update above still goes out immediately, so it always precedes the eventual
            # (cancelled) response.
            self._pending_prompt = {"id": msg_id, "session_id": session_id}
            return
        self._reply(msg_id, {"stopReason": "end_turn"})

    def _record_prompt(self, session_id: str, prompt: list[dict[str, Any]]) -> None:
        """Keep each block of the prompt in the session's history as a `user_message_chunk`, so a
        `session/load` replays it. It is not sent live: an agent need not report the user's prompt
        (`docs/protocol/v1/draft/prompt-turn.mdx:659`)."""
        session = self._sessions[session_id]
        for block in prompt:
            session["history"].append(
                {"sessionId": session_id, "update": {"sessionUpdate": "user_message_chunk", "content": block}}
            )

    def _send_update(self, session_id: str, text: str) -> None:
        update_params = {
            "sessionId": session_id,
            "update": {
                "sessionUpdate": "agent_message_chunk",
                "content": {"type": "text", "text": text},
            },
        }
        session = self._sessions.get(session_id)
        if session is not None:
            session["history"].append(update_params)
            self._persist(session_id)
        self._notify("session/update", update_params)

    def _setup_result(self, params: dict[str, Any]) -> dict[str, Any]:
        """Apply the `session/load`/`session/resume` request's initial `configOptions` and return the
        result: the config options the session now has, reported only when the request carried any."""
        if params.get("configOptions") is None:
            return {}
        self._apply_initial_config(params)
        visible_config = self._visible_config_options()
        return {"configOptions": visible_config} if visible_config is not None else {}

    def _handle_load(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._refuses_system_prompt(msg_id, params) or self._refuses_initial_config(msg_id, params):
            return
        session_id = params.get("sessionId")
        self._restore(session_id, params.get("cwd"))
        self._reopen(session_id, params)
        session = self._sessions.get(session_id)
        if session is None:
            self._unknown_session(msg_id, session_id)
            return
        for update_params in session["history"]:
            self._notify("session/update", update_params)
        self._reply(msg_id, self._setup_result(params))

    def _handle_resume(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._refuses_system_prompt(msg_id, params) or self._refuses_initial_config(msg_id, params):
            return
        session_id = params.get("sessionId")
        self._restore(session_id, params.get("cwd"))
        self._reopen(session_id, params)
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        # Deliberately no replay -- ACP-RESUME-002 requires history-kind updates not be sent
        # before this response.
        self._reply(msg_id, self._setup_result(params))

    def _handle_list(self, msg_id: Any, params: dict[str, Any]) -> None:
        # The fixture never paginates, so it never issues a cursor and every one is invalid.
        if params.get("cursor") is not None:
            self._error(msg_id, -32602, "Invalid params: unknown cursor")
            return
        archive_filter = params.get("archived")
        archive_advertised = self._method_advertised("session/archive")
        if archive_advertised and archive_filter is not None and archive_filter not in _ARCHIVE_FILTERS:
            self._error(msg_id, -32602, f"Invalid params: unsupported archived filter {archive_filter!r}")
            return
        cwd_filter = params.get("cwd")
        sessions = []
        for session_id, session in [*self._sessions.items(), *self._closed_sessions.items()]:
            if cwd_filter is not None and session.get("cwd") != cwd_filter:
                continue
            archived = session.get("archived", False)
            if archive_advertised and not self._archive_filter_matches(archive_filter, archived):
                continue
            info: dict[str, Any] = {"sessionId": session_id, "cwd": session.get("cwd")}
            if session.get("additionalDirectories") and self._additional_directories_advertised():
                info["additionalDirectories"] = list(session["additionalDirectories"])
            if "title" in session:
                info["title"] = session["title"]
            if archive_advertised:
                info["archived"] = archived
            sessions.append(info)
        self._reply(msg_id, {"sessions": sessions})

    @staticmethod
    def _archive_filter_matches(archive_filter: str | None, archived: bool) -> bool:
        if archive_filter == "include":
            return True
        return archived if archive_filter == "only" else not archived

    def _handle_archive(self, msg_id: Any, params: dict[str, Any], *, archived: bool) -> None:
        session_id = params.get("sessionId")
        session = self._sessions.get(session_id)
        if session is None:
            self._unknown_session(msg_id, session_id)
            return
        if archived:
            self._cancel_pending_prompt(session_id)  # archiving frees the session as if closed
        session["archived"] = archived  # idempotent in both directions
        self._reply(msg_id, {})

    def _handle_delete(self, msg_id: Any, params: dict[str, Any]) -> None:
        # SHOULD succeed silently even for an unknown sessionId -- `dict.pop` with a default
        # already gives us that for free.
        session_id = params.get("sessionId")
        session = self._sessions.pop(session_id, None) or self._closed_sessions.pop(session_id, None)
        path = self._store_path(session["cwd"]) if session is not None else None
        if self._persist_sessions and path is not None:
            stored = self._read_store(path)
            if stored.pop(session_id, None) is not None:
                path.write_text(json.dumps(stored))
        self._reply(msg_id, {})

    def _handle_close(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        self._cancel_pending_prompt(session_id)
        session = self._sessions.pop(session_id, None)
        if session is not None:
            self._closed_sessions[session_id] = session
        self._reply(msg_id, {})

    def _reopen(self, session_id: Any, params: dict[str, Any]) -> None:
        """Make a closed session active again for `session/load`/`session/resume`, which may
        carry its `additionalDirectories` anew."""
        session = self._closed_sessions.pop(session_id, None)
        if session is not None:
            self._sessions[session_id] = session
        session = self._sessions.get(session_id)
        if session is not None and "additionalDirectories" in params:
            session["additionalDirectories"] = self._absolute_directories(params["additionalDirectories"])

    def _additional_directories_advertised(self) -> bool:
        return (self._capabilities.get("sessionCapabilities") or {}).get("additionalDirectories") is not None

    @staticmethod
    def _absolute_directories(value: Any) -> list[str]:
        """The absolute-path entries of a request's `additionalDirectories`."""
        if not isinstance(value, list):
            return []
        return [entry for entry in value if isinstance(entry, str) and PurePath(entry).is_absolute()]

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        session = self._sessions.get(session_id) or self._closed_sessions.get(session_id)
        if session is None:
            self._unknown_session(msg_id, session_id)
            return
        title = params.get("title")
        if not isinstance(title, str) or not title.strip():
            self._error(msg_id, -32602, "Invalid params: title must be a non-empty string")
            return
        session["title"] = title.strip()
        self._reply(msg_id, {"title": session["title"]})

    def _handle_session_status(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id in self._sessions:
            self._reply(msg_id, {"status": "open"})
        elif session_id in self._closed_sessions:
            self._reply(msg_id, {"status": "saved"})
        else:
            self._unknown_session(msg_id, session_id)

    def _cancel_pending_prompt(self, session_id: Any) -> None:
        if self._pending_prompt is not None and self._pending_prompt["session_id"] == session_id:
            pending = self._pending_prompt
            self._pending_prompt = None
            self._reply(pending["id"], {"stopReason": "cancelled"})

    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        self._write({"jsonrpc": "2.0", "id": msg_id, "result": result})

    def _error(self, msg_id: Any, code: int, message: str, data: Any = None) -> None:
        error: dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            error["data"] = data
        self._write({"jsonrpc": "2.0", "id": msg_id, "error": error})

    def _unknown_session(self, msg_id: Any, session_id: Any) -> None:
        self._error(msg_id, -32002, "Resource not found", {"sessionId": session_id})

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        self._write({"jsonrpc": "2.0", "method": method, "params": params})

    @staticmethod
    def _write(obj: dict[str, Any]) -> None:
        sys.stdout.write(json.dumps(obj, separators=(",", ":")) + "\n")
        sys.stdout.flush()


class SendsClientRequestAgent(ConformingAgent):
    """Shared base for the `ACP-CLIENTCAP-00*` defect fixtures: on `session/prompt`, sends one
    agent -> client request (`_client_method`/`_client_params`, set by a subclass) mid-turn,
    waits for whatever reply the mock client sends back (the TCK's mock client advertises
    `clientCapabilities: {}` and answers with `-32601`, per `_helpers.run_prompt`, since none of
    `fs`/`terminal`/`elicitation` is ever advertised in `test_client_capabilities.py`), and only
    then completes the turn normally with `stopReason: "end_turn"` -- regardless of how the
    client answered, since the point of the fixture is that the *request itself* should never
    have been sent, not how the client reacts to it.

    Modeled directly on `asks_permission.py`'s `AsksPermissionAgent`: same
    intercept-ID-less-replies-in-`_handle`, same outstanding-request bookkeeping, same
    cancel-notification passthrough.
    """

    _client_method: str = ""
    _client_params: dict[str, Any] = {}

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._awaiting_client_reply: dict[str, Any] | None = None
        self._req_id_counter = 0

    def _handle(self, message: dict[str, Any]) -> None:
        if message.get("method") is None:
            self._handle_client_response(message)
            return
        super()._handle(message)

    def _handle_client_response(self, message: dict[str, Any]) -> None:
        pending = self._awaiting_client_reply
        if pending is None or message.get("id") != pending["req_id"]:
            return  # not a reply to our own outstanding request
        self._awaiting_client_reply = None
        self._reply(pending["prompt_id"], {"stopReason": "end_turn"})

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        self._req_id_counter += 1
        req_id = f"tck-clientcap-{self._req_id_counter}"
        self._awaiting_client_reply = {"prompt_id": msg_id, "req_id": req_id}
        client_params = dict(self._client_params)
        client_params.setdefault("sessionId", session_id)
        self._write(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "method": self._client_method,
                "params": client_params,
            }
        )

    def _handle_notification(self, method: str, params: dict[str, Any]) -> None:
        if method == "session/cancel" and self._awaiting_client_reply is not None:
            return  # nothing else to do; no reply expected before the client answers our request
        super()._handle_notification(method, params)
