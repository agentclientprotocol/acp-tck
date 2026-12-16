"""The ACP TCK requirement registry.

Every conformance assertion the TCK makes is backed by exactly one `Requirement` here, keyed
by a stable id (`ACP-<AREA>-<NNN>`). Requirements are *declared*, not derived from code, because
they encode a judgment call about spec text (tier, capability gating) that the schema itself
does not carry. `text`/`citation` come from the protocol specification -- see each entry's
`citation` before changing wording, not memory of the spec.

Conformance tests bind to a requirement via `@pytest.mark.requirement("ACP-…")` (see
`tck.common.plugin`). Two meta-tests (`tests/v1/test_registry.py`) keep this registry and the test suite
in sync: every marker id must exist here, and every id here must be referenced by at least one
test.
"""

from __future__ import annotations

from ..common.requirements import Requirement, Tier, make_cite
from .protocol import SCHEMA_REVISION

SPEC_REVISION = SCHEMA_REVISION
"""The spec commit every citation below is relative to (see `docs/development.md` "Vendored schema").
Single source of truth is `tck.v1.protocol.SCHEMA_REVISION`."""

_cite = make_cite(SPEC_REVISION)


_DECLARATIONS: tuple[Requirement, ...] = (
    Requirement(
        id="ACP-TRANSPORT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text="Every line the agent writes to stdout is a single valid JSON-RPC 2.0 message.",
        citation=_cite("docs/protocol/v1/draft/transports.mdx:20,21,23"),
    ),
    Requirement(
        id="ACP-TRANSPORT-002",
        tier=Tier.MANDATORY,
        capability=None,
        text="The agent's stdout is valid UTF-8.",
        citation=_cite("docs/protocol/v1/draft/transports.mdx:6"),
    ),
    Requirement(
        id="ACP-JSONRPC-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A response's `id` echoes the request `id` exactly, for both integer and string ids, "
            "as JSON-RPC 2.0 requires; ACP's envelope fields, `id` included, follow that "
            "specification."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/overview.mdx:324; "
            "agent-client-protocol-schema/src/v1/rpc.rs:11-13"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A response carries exactly one of `result`/`error`; an error object has an "
            "integer `code` and a string `message`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:6-10; "
            "docs/protocol/v1/draft/overview.mdx:314-318; "
            "agent-client-protocol-schema/src/v1/error.rs:28-52; "
            "schema/v1/schema.unstable.json#/$defs/Error"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Notifications never receive a response, success or error. Probed with `session/cancel` "
            "(no prompt in flight), an unrecognized `_`-prefixed custom notification, "
            "`$/cancel_request` for a request id the agent never saw, and `mcp/message` "
            "notifications (the unstable MCP-over-ACP envelope, well-formed and malformed; the "
            "rule binds every agent, so the probe is not gated on `mcpCapabilities.acp`). The "
            "`mcp/message` probes break client rules on purpose: the envelope is sent only for "
            "an active request on a declared `acp` MCP server, to an agent that advertised "
            "`acp`, and `requestId` and `method` are required; the spec defines the agent's "
            "answer to exactly these inputs (no reply). An agent that exits instead of replying "
            "sent no reply (`ACP-EXT-002` judges a crash on `mcp/message`). Messages the agent "
            "itself initiates (they carry `method`) are not responses. Concluding \"no response arrived\" "
            "is a heuristic wait (a quiet period derived from --tck-timeout) -- see "
            "tck.v1.conformance._helpers.quiet_period."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/overview.mdx:318; "
            "agent-client-protocol-schema/src/v1/error.rs:9; "
            "docs/protocol/v1/draft/schema.mdx:285-302; "
            "schema/v1/schema.unstable.json#/$defs/MessageMcpNotification"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An unknown method yields error `-32601`. Only the code is a \"SHOULD\"; replying at all "
            "is ACP-EXT-001's concern."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:41-43; docs/protocol/v1/draft/extensibility.mdx:84-96"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After an erroneous request, the connection remains usable (subsequent requests "
            "still succeed)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/overview.mdx:314-318; "
            "docs/protocol/v1/draft/extensibility.mdx:84-96; spec silent, de-facto rule from "
            "reference-SDK regression tests -- rust-sdk@d5e8bf4 "
            "src/agent-client-protocol/tests/jsonrpc_error_handling.rs:697-772,796-886, "
            "python-sdk@11f8a4c tests/test_rpc.py:515-531"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "After a `$/cancel_request` notification naming a request id the agent never received, "
            "the connection stays usable: a subsequent `session/new` still succeeds. An agent is "
            "free to ignore `$/` notifications it does not support, but a notification must never "
            "break the connection."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/cancellation.mdx:12-14; "
            "schema/v1/schema.unstable.json#/anyOf/2/properties/params/anyOf/0; "
            "schema/v1/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-007",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "After `$/cancel_request` for an in-flight `session/prompt`, the agent still sends "
            "exactly one response to that request: a schema-valid `PromptResponse` result, or an "
            "error with code `-32800` (Request cancelled). Any other error code fails. An agent "
            "that does not support `$/cancel_request` and finishes the turn normally also "
            "satisfies this. SKIPs (\"cancellation not exercised\") when the prompt resolved "
            "before the notification could be sent, or when no response arrives within "
            "--tck-timeout: support is optional, so an ignored notification and a still-running "
            "turn look the same."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/cancellation.mdx:16-22; "
            "schema/v1/schema.unstable.json#/$defs/CancelRequestNotification; "
            "schema/v1/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-INIT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text="`initialize` succeeds and the result validates against the schema, with an integer `protocolVersion`.",
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:57; "
            "schema/v1/schema.unstable.json#/$defs/InitializeResponse"
        ),
    ),
    Requirement(
        id="ACP-INIT-002",
        tier=Tier.MANDATORY,
        capability=None,
        text="When the client requests protocol version 1, the agent returns 1.",
        citation=_cite("docs/protocol/v1/draft/initialization.mdx:99"),
    ),
    Requirement(
        id="ACP-INIT-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the client requests an unsupported protocol version (65535), the agent returns a "
            "successful result whose integer `protocolVersion` (a) is not 65535 -- echoing an "
            "unsupported version verbatim breaks the MUST to answer with the latest supported "
            "version -- and (b) is at least the version the same agent returns for a v1 request. "
            "Equality is not required: an agent supporting several versions (e.g. 1 for a v1 "
            "request, 2 for anything >= 2) may answer higher than its v1 answer. The probe's "
            "params also carry a v2-shaped `info` object alongside the v1 fields: dual-version "
            "routers, and v1-only Rust SDK agents (which parse `info` for any requested version "
            ">= 2), reject such a request without it with `-32602`, a params-shape reason "
            "unrelated to version negotiation."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:97-101; rust-sdk@d5e8bf4 "
            "src/agent-client-protocol/src/jsonrpc/protocol_compat.rs:454-484, "
            "src/agent-client-protocol/tests/protocol_negotiation.rs:59-133,162-187"
        ),
    ),
    Requirement(
        id="ACP-INIT-004",
        tier=Tier.ADVISORY,
        capability=None,
        text="`agentInfo` with `name` and `version` is present in the `initialize` result.",
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:57,519; "
            "schema/v1/schema.unstable.json#/$defs/Implementation"
        ),
    ),
    Requirement(
        id="ACP-SCHEMA-001",
        tier=Tier.MANDATORY,
        capability=None,
        text="Every message the agent emits during a basic exchange validates against the vendored v1 schema.",
        citation=_cite("schema/v1/schema.unstable.json#/anyOf/0 (the `Agent` envelope)"),
    ),
    Requirement(
        id="ACP-SESSION-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "`session/new` with an absolute `cwd` and `mcpServers: []` succeeds with a "
            "non-empty string `sessionId`, and the response validates against the schema."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:73; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionResponse (Req 9; Testability notes "
            "'session/new with an absolute cwd...')"
        ),
    ),
    Requirement(
        id="ACP-SESSION-002",
        tier=Tier.MANDATORY,
        capability=None,
        text="Two `session/new` calls on the same connection return distinct `sessionId`s.",
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:73; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionResponse (Req 9 'unique')"
        ),
    ),
    Requirement(
        id="ACP-SESSION-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "`session/new` with one stdio MCP server entry (`name`, absolute `command`, `args`, "
            "`env`) succeeds with a schema-valid result -- all agents MUST support the stdio "
            "MCP transport. The entry points at a stub MCP server shipped with the TCK "
            "(`tck.v1.conformance._mcp_stub`), run by the TCK's own Python interpreter."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:493,501-526; "
            "schema/v1/schema.unstable.json#/$defs/McpServer; "
            "schema/v1/schema.unstable.json#/$defs/McpServerStdio"
        ),
    ),
    Requirement(
        id="ACP-SESSION-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After `session/new` with that stdio MCP server entry and one prompt turn, the agent "
            "has launched the stub server and sent it an MCP `initialize` request. SHOULD-level "
            "(\"Agents SHOULD connect to all MCP servers specified by the Client\"); the prompt "
            "turn gives an agent that connects lazily a chance to do so before the check."
        ),
        citation=_cite("docs/protocol/v1/draft/session-setup.mdx:663"),
    ),
    Requirement(
        id="ACP-SESSION-006",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The value of a stdio MCP server `env` entry (a random canary the TCK sends on "
            "`session/new`) never appears on the agent's stdout or stderr: not in responses, "
            "errors, `session/update`, `_meta`, `session/list` results or replayed history, and "
            "not in the stub MCP server's own command line. SHOULD-level, and only the "
            "client-observable part of the rule: model context, logging beyond stderr and "
            "persistence are not covered."
        ),
        citation=_cite("docs/protocol/v1/draft/session-setup.mdx:673"),
    ),
    Requirement(
        id="ACP-PROMPT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A text-only `session/prompt` resolves with a successful result whose `stopReason` "
            "is one of the defined `StopReason` values."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:721; "
            "schema/v1/schema.unstable.json#/$defs/PromptResponse; "
            "schema/v1/schema.unstable.json#/$defs/StopReason (Req 24); "
            "docs/protocol/v1/draft/initialization.mdx:378, docs/protocol/v1/draft/content.mdx:31 "
            "(baseline text support, Req 7)"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every `session/update` notification emitted during a prompt turn validates "
            "against the schema and carries the `sessionId` of the session being prompted. "
            "An agent that emits no updates during the turn is allowed (Req 1 places no MUST "
            "on emitting them, only on being *able* to send them); this test passes vacuously "
            "in that case."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:431 (Req 1); "
            "schema/v1/schema.unstable.json#/$defs/SessionNotification (SessionNotification); "
            "Testability notes 'Weakly assertable' first bullet"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A prompt containing a `resource_link` content block alongside text resolves with a "
            "successful result whose `stopReason` is a defined value. All agents MUST support "
            "`resource_link` in prompts: it is part of the baseline every agent supports, "
            "independent of any prompt capability."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/content.mdx:170; "
            "docs/protocol/v1/draft/initialization.mdx:378; "
            "schema/v1/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/ContentBlock"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-004",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every file path the agent emits is absolute: `locations[].path` and `diff` "
            "content `path` on any `tool_call`/`tool_call_update`, and `sessions[].cwd` in a "
            "`session/list` result (when `list` is advertised). Absolute means POSIX `/...`, a "
            "Windows drive path, or a UNC path. Passes vacuously when the agent emits no paths."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/overview.mdx:309; "
            "docs/protocol/v1/draft/session-list.mdx:138-139; "
            "schema/v1/schema.unstable.json#/$defs/ToolCallLocation/properties/path; "
            "schema/v1/schema.unstable.json#/$defs/Diff/properties/path"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "After `session/cancel` during an in-flight `session/prompt`, the prompt request "
            "resolves with a successful result whose `stopReason` is `cancelled`, not an error."
        ),
        citation=_cite("docs/protocol/v1/draft/prompt-turn.mdx:836,843 (Reqs 25, 26)"),
    ),
    Requirement(
        id="ACP-CANCEL-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Content and tool call updates (`user_message_chunk`, `agent_message_chunk`, "
            "`agent_thought_chunk`, `tool_call`, `tool_call_update`) for the cancelled session "
            "arrive before the `session/prompt` response; none arrive after it. Session-state "
            "updates (e.g. `session_info_update`, `usage_update`) are allowed outside a turn and "
            "are not judged. \"None arrive after it\" is checked with a quiet period derived from "
            "--tck-timeout (tck.v1.conformance._helpers.quiet_period), not an infinite wait."
        ),
        citation=_cite("docs/protocol/v1/draft/prompt-turn.mdx:40,847"),
    ),
    Requirement(
        id="ACP-LOAD-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.loadSession",
        text=(
            "`session/load` with a valid `sessionId`, `cwd`, and `mcpServers` succeeds with a "
            "schema-valid `LoadSessionResponse` object."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:106,110-210 (`{}` result example at "
            "201-210); "
            "schema/v1/schema.unstable.json#/$defs/AgentCapabilities/properties/loadSession; "
            "schema/v1/schema.unstable.json#/$defs/LoadSessionResponse; "
            "schema/v1/schema.unstable.json#/$defs/LoadSessionRequest (C1, L1, L4)"
        ),
    ),
    Requirement(
        id="ACP-LOAD-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.loadSession",
        text=(
            "Every history update belonging to the `session/load` replay arrives before the "
            "`session/load` response; no history-kind update (`user_message_chunk`, "
            "`agent_message_chunk`, `agent_thought_chunk`, `tool_call`, `tool_call_update`) for "
            "the session arrives after it. Session-state updates (e.g. "
            "`available_commands_update`) are allowed outside a turn and are not judged. No claim "
            "is made about how many history updates are replayed or their fidelity."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:136-142,201-202; "
            "docs/protocol/v1/draft/prompt-turn.mdx:40"
        ),
    ),
    Requirement(
        id="ACP-LOAD-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The `session/load` empty result is `{}` (an object), not `null`. The schema allows "
            "only an object and the docs example shows `{}` (corrected from `null` upstream in "
            "`d89c8d31`). ADVISORY only: upstream's Rust schema crate tolerates `null` for "
            "defaultable payloads on receipt (`ac82df63`, deserialization only; the schema is "
            "unchanged), and the Python SDK coerces it too, so mandatory schema validation "
            "(ACP-LOAD-001) treats `null` as equivalent for an all-optional object response."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:204-210; "
            "schema/v1/schema.unstable.json#/$defs/LoadSessionResponse; "
            "agent-client-protocol-schema/src/serde_util.rs:30-38"
        ),
    ),
    Requirement(
        id="ACP-RESUME-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.resume",
        text=(
            "`session/resume` with `sessionId`, `cwd`, and `mcpServers: []` succeeds with a "
            "schema-valid `ResumeSessionResponse` object."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:249-254,276-287; "
            "schema/v1/schema.unstable.json#/$defs/ResumeSessionRequest; "
            "schema/v1/schema.unstable.json#/$defs/ResumeSessionResponse (C2, R1, R3)"
        ),
    ),
    Requirement(
        id="ACP-RESUME-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.resume",
        text=(
            "No `session/update` carrying conversation history (`user_message_chunk`, "
            "`agent_message_chunk`, `agent_thought_chunk`, `tool_call`, `tool_call_update`) for "
            "the resumed session arrives before the `session/resume` response -- the prohibition "
            "is scoped to history updates in the pre-response window only, not to every update "
            "kind or to updates after the response."
        ),
        citation=_cite("docs/protocol/v1/draft/session-setup.mdx:276-279 (R2)"),
    ),
    Requirement(
        id="ACP-LIST-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.list",
        text=(
            "`session/list` with `params: {}` succeeds with a schema-valid "
            "`ListSessionsResponse` whose `sessions` field is present as an array."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:84,96; "
            "schema/v1/schema.unstable.json#/$defs/ListSessionsRequest; "
            "schema/v1/schema.unstable.json#/$defs/ListSessionsResponse; "
            "schema/v1/schema.unstable.json#/$defs/SessionInfo (C2, S1, S3, S4)"
        ),
    ),
    Requirement(
        id="ACP-LIST-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.list",
        text=(
            "`session/list` filtered by a `cwd` that no session uses returns `sessions: []` "
            "(an empty array, never `null`, never an error)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:86-89,168; "
            "schema/v1/schema.unstable.json#/$defs/ListSessionsRequest/properties/cwd (S2, S5)"
        ),
    ),
    Requirement(
        id="ACP-LIST-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/list` with a `cursor` the agent never issued SHOULD fail with `-32602` "
            "(Invalid params). A success (the cursor was ignored) or any other error code is an "
            "ADVISORY FAIL; `-32000` (authentication required) SKIPs. Only callable when "
            "`sessionCapabilities.list` is advertised; the test is gated on it."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:176; docs/protocol/v1/draft/error.mdx:47"
        ),
    ),
    Requirement(
        id="ACP-LIST-004",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.list",
        text=(
            "`session/list` never returns a child session an Agent announced with "
            "`subagent_update`: a Client learns of children from `subagent_update`, not from the "
            "list. Judged on the connection that advertised `subagents` (see `ACP-SUBAGENT-001`), "
            "after its turn and replay: the TCK lists with `params: {}` and follows `nextCursor` "
            "for at most ten pages, and every announced child is looked for in the result. SKIPs "
            "when the agent announced no child or the list did not answer with a `sessions` array "
            "(`ACP-LIST-001`'s finding). Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:438; "
            "docs/rfds/subagents.mdx:1095-1097 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-LIST-005",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.additionalDirectories",
        text=(
            "Every entry of `additionalDirectories` in the `SessionInfo` objects `session/list` "
            "returns is an absolute path: the field reports the session's additional workspace "
            "roots, and each path MUST be absolute. Checked with a new session created with an "
            "absolute additional directory, then `session/list` filtered by its `cwd`, following "
            "`nextCursor` for at most ten pages. Needs `sessionCapabilities.list` as well; SKIPs "
            "without it, when the session cannot be created or listed (`ACP-ADDDIRS-001`, "
            "`ACP-LIST-001`), or when no listed session reports the field (an agent MAY omit it). "
            "Shared id with v2."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/SessionInfo/properties/additionalDirectories; "
            "docs/protocol/v1/draft/session-list.mdx:141-147"
        ),
    ),
    Requirement(
        id="ACP-DELETE-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.delete",
        text=(
            "`session/delete` for a session created earlier on the same connection succeeds "
            "with a schema-valid empty-object result. Deleting an active session is "
            "implementation-defined, so the session is closed first when `close` is advertised; "
            "otherwise an error from deleting the still-active session SKIPs rather than FAILs. "
            "After that close, a `-32002` answer counts as a successful delete (an agent that "
            "forgets a session on close; ACP-DELETE-002 judges the SHOULD)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-delete.mdx:69-81,85,87,90; "
            "schema/v1/schema.unstable.json#/$defs/DeleteSessionRequest; "
            "schema/v1/schema.unstable.json#/$defs/DeleteSessionResponse (C2, D1)"
        ),
    ),
    Requirement(
        id="ACP-DELETE-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Deleting an already-deleted or never-created `sessionId` SHOULD succeed silently, "
            "rather than erroring."
        ),
        citation=_cite("docs/protocol/v1/draft/session-delete.mdx:86 (D2)"),
    ),
    Requirement(
        id="ACP-DELETE-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.delete",
        text=(
            "After a successful `session/delete`, the deleted `sessionId` does not appear in a "
            "subsequent `session/list` result (all pages, filtered by the session's `cwd`). Also "
            "needs `sessionCapabilities.list`; SKIPs without it. The session is closed first "
            "when `close` is advertised, as for ACP-DELETE-001. A `-32002` answer to the delete "
            "counts as a successful delete, so the list check still runs."
        ),
        citation=_cite("docs/protocol/v1/draft/session-delete.mdx:85,87,90"),
    ),
    Requirement(
        id="ACP-ARCHIVE-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "An agent advertising `sessionCapabilities.archive` also advertises "
            "`sessionCapabilities.list`. Judged from the `initialize` result alone."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:232; "
            "schema/v1/schema.unstable.json#/$defs/SessionCapabilities/properties/archive"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "Every `SessionInfo` in a `session/list` result carries a boolean (non-null) "
            "`archived`: checked on the default view, and on the `only` view once the test's own "
            "session is archived. Needs `sessionCapabilities.list`; SKIPs without it, or when "
            "the list is empty."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:257; "
            "schema/v1/schema.unstable.json#/$defs/SessionInfo/properties/archived"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "`session/archive` then `session/unarchive` on an existing session both succeed with "
            "schema-valid empty results. After archive the session is absent from the default "
            "`session/list` view and present under `archived: \"only\"`; after unarchive it is "
            "back in the default view and absent from `only`. Needs `sessionCapabilities.list`; "
            "SKIPs without it, or when the new session is not listed to begin with. An agent "
            "that rejects `only` FAILs, on the Draft RFD's rule that an agent advertising "
            "`archive` MUST support all three `archived` values."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:234,247-253; "
            "docs/rfds/session-archive.mdx:112 (Draft RFD); "
            "schema/v1/schema.unstable.json#/$defs/ArchiveSessionResponse; "
            "schema/v1/schema.unstable.json#/$defs/UnarchiveSessionResponse; "
            "schema/v1/schema.unstable.json#/$defs/SessionArchiveFilter"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-004",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "`session/list` with an `archived` filter value the agent does not support fails "
            "with `-32602`, rather than falling back to the default (`exclude`) view. A success "
            "or any other error code is a FAIL; `-32000` (authentication required) SKIPs. Needs "
            "`sessionCapabilities.list`; SKIPs without it."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:255; "
            "schema/v1/schema.unstable.json#/$defs/SessionArchiveFilter"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-005",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "Archiving an already-archived session and unarchiving a not-archived one both "
            "succeed. `session/archive` and `session/unarchive` of a never-created `sessionId` "
            "fail with an error rather than succeeding silently; the error code is not "
            "asserted."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:263; docs/protocol/v1/draft/error.mdx:72; "
            "schema/v1/schema.unstable.json#/$defs/ArchiveSessionRequest; "
            "schema/v1/schema.unstable.json#/$defs/UnarchiveSessionRequest"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-006",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.archive",
        text=(
            "After a successful `session/delete`, the deleted session appears under no "
            "`archived` filter value (`exclude`, `include`, `only`). Needs "
            "`sessionCapabilities.delete` and `.list`; SKIPs without them. The session is "
            "closed first when `close` is advertised, as for ACP-DELETE-001, and must be listed "
            "(under `include`) before the delete, else the row SKIPs. An agent that rejects "
            "`include` or `only` FAILs, on the Draft RFD's rule that an agent advertising "
            "`archive` MUST support all three `archived` values."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-list.mdx:264; "
            "docs/rfds/session-archive.mdx:112 (Draft RFD)"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.close",
        text=(
            "`session/close` for an existing, idle session succeeds with a schema-valid "
            "empty-object result."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:338-353; "
            "schema/v1/schema.unstable.json#/$defs/CloseSessionRequest; "
            "schema/v1/schema.unstable.json#/$defs/CloseSessionResponse (C2, X1)"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.close",
        text=(
            "`session/close` on a session with an in-flight `session/prompt` cancels the "
            "ongoing work as if `session/cancel` had been called, so the prompt resolves with "
            "`stopReason: \"cancelled\"`. Derived obligation, medium confidence -- the spec "
            "states the cancel-as-if via X2 and never says \"close\" explicitly next to "
            "`stopReason`; inferred by reference to the cancellation contract (X3)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:342-344 -> "
            "docs/protocol/v1/draft/prompt-turn.mdx:836,843,847 (X2, X3)"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/close` is idempotent: closing a session this connection already closed, "
            "or one it never created, succeeds with the same empty result instead of an error. "
            "A `-32002` answer is the behavior clients are told to tolerate, but the agent "
            "SHOULD still return the empty result, so it is an ADVISORY FAIL. Only callable "
            "when `sessionCapabilities.close` is advertised; the test is gated on it."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:356-359; "
            "docs/protocol/v1/draft/error.mdx:55"
        ),
    ),
    Requirement(
        id="ACP-TITLE-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/set_title` for a `sessionId` the agent never issued gets error `-32002` "
            "with `data.sessionId` set to the requested id, not a silent create-and-succeed. The "
            "request carries a valid title, so title validation cannot answer first. "
            "`data.sessionId` is asserted on the SHOULD that covers every unknown session "
            "(`error.mdx:53`); the titles page names only the code. The sentence has no RFC "
            "2119 keyword, so the row is ADVISORY. Only callable when `sessionCapabilities.title` "
            "is advertised; the test is gated on it. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-titles.mdx:103; "
            "docs/protocol/v1/draft/error.mdx:53,57; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest"
        ),
    ),
    Requirement(
        id="ACP-TITLE-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "On a session the agent has just renamed successfully on this connection, "
            "`session/set_title` with `title: \"\"` is rejected with error `-32602`: a success, "
            "or any other code, is an ADVISORY FAIL. SKIPs when the preliminary rename with a "
            "valid title fails, because the agent MAY refuse to rename a session it cannot "
            "safely update, with an unspecified code. The sentence has no RFC 2119 keyword, so "
            "the row is ADVISORY. Only callable when `sessionCapabilities.title` is advertised; "
            "the test is gated on it. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-titles.mdx:99,104,105; "
            "docs/protocol/v1/draft/error.mdx:47; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest"
        ),
    ),
    Requirement(
        id="ACP-TITLE-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.title",
        text=(
            "`session/set_title` on a session that exists but is not active on the connection "
            "(created, then closed, and still returned by `session/list`) is not answered with "
            "`-32002`. Success or any other error is accepted, because the agent MAY refuse a "
            "session it cannot safely update. The sentence has no RFC 2119 keyword; it is "
            "CAPABILITY because the page defines the method as working on a session found "
            "through `session/list` that is not active, so `-32002` for one breaks the contract "
            "of an agent that advertises `title`. Needs `sessionCapabilities.close` and `list` "
            "as well; SKIPs without them, when the close fails, or when the closed session is "
            "not listed."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-titles.mdx:69-72; "
            "docs/protocol/v1/draft/error.mdx:57"
        ),
    ),
    Requirement(
        id="ACP-TITLE-004",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.title",
        text=(
            "`session/set_title` with a valid title on a session created on this connection "
            "either fails with an error (the agent MAY refuse; the test SKIPs) or succeeds with "
            "a result that validates as `SetSessionTitleResponse`: a string `title` that is not "
            "empty. The stored title may differ from the requested one (normalization is a MAY), "
            "so equality is not asserted. The sentences have no RFC 2119 keyword; the row is "
            "CAPABILITY like the other success-path contracts gated on a capability (ACP-CLOSE-001)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-titles.mdx:6,79,91-95,99,104; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionTitleRequest; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionTitleResponse"
        ),
    ),
    Requirement(
        id="ACP-TITLE-005",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.title",
        text=(
            "After two successful `session/set_title` calls with different titles, the "
            "session's entry in a subsequent `session/list` (all pages, filtered by its `cwd`) "
            "carries `title` equal to the stored title from the last successful response. A "
            "second rename that errors leaves the first stored title as the expected one. The "
            "sentences have no RFC 2119 keyword; the row is CAPABILITY like the other "
            "success-path contracts gated on a capability (ACP-DELETE-003). Also needs "
            "`sessionCapabilities.list`; SKIPs without it, when the first rename fails or "
            "reports no stored title, or when the session is not listed."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-titles.mdx:111,117; "
            "docs/protocol/v1/draft/session-list.mdx:150-152"
        ),
    ),
    Requirement(
        id="ACP-TITLE-006",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After `session/set_title` succeeds, the agent SHOULD NOT replace the title with one "
            "it generates, and SHOULD discard one it was generating. The test sends a "
            "`session/prompt` and, mid-turn, `session/set_title`. After both responses and a "
            "quiet drain, it FAILs if a `session_info_update` that follows the rename response "
            "carries a non-null `title` different from the stored one, or if `session/list` "
            "(when advertised) reports a different title. A clean run only shows that no "
            "replacement was seen. SKIPs when the turn ended before the rename could be sent, "
            "or when the rename fails (a `-32000` reply included). Only callable when "
            "`sessionCapabilities.title` is advertised; the test is gated on it."
        ),
        citation=_cite("docs/protocol/v1/draft/session-titles.mdx:8,109-112,116"),
    ),
    Requirement(
        id="ACP-TITLE-007",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/set_title` that lands mid-turn does not affect the turn: the prompt "
            "still completes with a result whose `stopReason` is not `cancelled`. The sentence "
            "has no RFC 2119 keyword, so the row is ADVISORY. Permission requests during the turn "
            "are granted, since the rename cancels nothing. SKIPs when the turn ended before "
            "the rename response arrived, when the TCK had to cancel the turn itself (a "
            "permission request with no allow option), or when the rename fails (a `-32000` "
            "reply included). Only callable when `sessionCapabilities.title` is advertised; the "
            "test is gated on it."
        ),
        citation=_cite("docs/protocol/v1/draft/session-titles.mdx:112"),
    ),
    Requirement(
        id="ACP-ADDDIRS-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.additionalDirectories",
        text="`session/new` with an absolute `additionalDirectories` entry is accepted.",
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:363-392; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionRequest/properties/additionalDirectories "
            "(C2, A1, A2)"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.systemPrompt",
        text=(
            "`session/new` with `systemPrompt: {mode: \"append\", content: [<text block>]}` "
            "succeeds with a schema-valid result: every agent advertising the capability "
            "supports `append`, and MUST accept text content blocks."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:423,427; "
            "schema/v1/schema.unstable.json#/$defs/SystemPrompt; "
            "schema/v1/schema.unstable.json#/$defs/SessionSystemPromptModeCapabilities"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.systemPrompt",
        text=(
            "`session/new`, and `session/load`/`session/resume` of an existing session (each "
            "also gated on its own capability, `loadSession`/`sessionCapabilities.resume`), "
            "with a `systemPrompt.mode` the agent cannot support (the implementation-reserved "
            "`_tck_unsupported`) returns an error rather than creating, loading or resuming "
            "the session; after a refused load/resume, `session/prompt` on that id does not "
            "succeed. The error code is recorded, not asserted (`-32602` is only RECOMMENDED)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:424,431; "
            "schema/v1/schema.unstable.json#/$defs/SystemPromptMode"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.systemPrompt",
        text=(
            "`session/new`, and `session/load`/`session/resume` of an existing session (each "
            "also gated on its own capability, `loadSession`/`sessionCapabilities.resume`), "
            "with a non-text `systemPrompt.content` block (`resource_link`) returns an error "
            "rather than creating, loading or resuming the session -- only text blocks are "
            "supported for now; after a refused load/resume, `session/prompt` on that id does "
            "not succeed."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:427,431; "
            "schema/v1/schema.unstable.json#/$defs/SystemPrompt/properties/content"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The error for a `systemPrompt` the agent cannot apply is `-32602` (Invalid "
            "params), which the docs RECOMMEND for malformed or unsupported values. Judged on "
            "the refusals `ACP-SYSPROMPT-002` (an unsupported mode) and `-003` (a non-text "
            "content block) look for: `session/new`, and `session/load`/`session/resume` of an "
            "existing session when advertised, with the same controls as those rows. A refusal "
            "with another code is an ADVISORY FAIL. A probe the agent does not refuse is "
            "`ACP-SYSPROMPT-002`/`-003`'s finding and is not judged here; `-32000` SKIPs "
            "without blocking the verdict. Only callable when "
            "`sessionCapabilities.systemPrompt` is advertised; the test is gated on it. "
            "`ACP-SYSPROMPT-002` itself asserts no code."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-setup.mdx:431; docs/protocol/v1/draft/error.mdx:49"
        ),
    ),
    Requirement(
        id="ACP-MODES-001",
        tier=Tier.CAPABILITY,
        capability="inferred:modes",
        text=(
            "When `session/new` returns a non-null `modes`, it validates against the schema "
            "and `currentModeId` refers to one of `availableModes` (derived from the field "
            "descriptions, not a stated MUST). Inferred support, not a "
            "boolean/object marker in `initialize` -- there is no `agentCapabilities` field for "
            "this; support is inferred from `session/new`'s own response (`capability` is a "
            "documentation-only string, not a real initialize-result path -- see module "
            "docstring of `test_session_config.py`). SKIPs with reason 'session/new returned no "
            "modes/configOptions' when absent."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-modes.mdx:17,49-75; "
            "schema/v1/schema.unstable.json#/$defs/SessionModeState; "
            "schema/v1/schema.unstable.json#/$defs/SessionMode (§7, §0)"
        ),
    ),
    Requirement(
        id="ACP-MODES-002",
        tier=Tier.CAPABILITY,
        capability="inferred:modes",
        text=(
            "`session/set_mode` to a different `modeId` succeeds with a schema-valid "
            "`SetSessionModeResponse`. No echo notification is "
            "required (§7: \"do not assert an echo notification\"), but if a "
            "`current_mode_update` (`session/update` with `sessionUpdate: "
            "\"current_mode_update\"`) for the session is observed, it MUST carry the schema "
            "field name `currentModeId` -- the docs' example at `session-modes.mdx:117-119` "
            "showed `modeId` until upstream fixed that docs bug in `b96b439`; the schema was "
            "always the source of truth here."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-modes.mdx:83-122 (`currentModeId` example at 117-119 "
            "since upstream b96b439); schema/v1/schema.unstable.json#/$defs/SetSessionModeRequest; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionModeResponse; "
            "schema/v1/schema.unstable.json#/$defs/CurrentModeUpdate (§7)"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-001",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "When `session/new` returns a non-null `configOptions`, every entry's "
            "`currentValue` is valid per its declared type: a `boolean` entry's `currentValue` "
            "is a bool; a `select` entry's `currentValue` is one of its `options` (flat or "
            "grouped shape). Inferred support, same encoding as ACP-MODES-001 -- "
            "`capability=\"inferred:configOptions\"` is documentation-only."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:118-130,258; "
            "schema/v1/schema.unstable.json#/$defs/SessionConfigOption; "
            "schema/v1/schema.unstable.json#/$defs/SessionConfigSelect; "
            "schema/v1/schema.unstable.json#/$defs/SessionConfigBoolean (§7, §0)"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-002",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "`session/set_config_option` responds with a schema-valid result carrying the "
            "*complete* list of every "
            "previously-advertised `configOptions` id (not only the changed one), with the new "
            "value applied to the option that was changed -- stated as a MUST twice in the "
            "docs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:317,386-390; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionConfigOptionRequest; "
            "schema/v1/schema.unstable.json#/$defs/SetSessionConfigOptionResponse (§7 'complete "
            "list' rule)"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "An agent MUST NOT include a `type: \"boolean\"` config option in any "
            "`configOptions` payload unless the client advertised "
            "`clientCapabilities.session.configOptions.boolean: {}` -- a genuine client- "
            "controlled MUST NOT. Checked on `session/new`'s result, a "
            "`session/set_config_option` result, `session/load`/`session/resume` results when "
            "advertised, a `session/options` result when `sessionCapabilities.options` is "
            "advertised (its `configOptions` follow \"the same type and rules as on "
            "`NewSessionResponse`\"), and any `config_option_update` seen meanwhile; a call "
            "other than `session/new` that fails or is not answered within `--timeout` adds no "
            "payload (other rows judge it). Passes "
            "vacuously if the agent has no config options, or none of `type: \"boolean\"`, at "
            "all."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/SessionConfigOption/oneOf/1; "
            "schema/v1/schema.unstable.json#/$defs/SessionConfigBoolean (SessionConfigOption "
            "boolean variant); docs/protocol/v1/draft/session-config-options.mdx:207-209,536 "
            "(normative MUST NOT text); docs/protocol/v1/draft/initialization.mdx:188-197; "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "An agent that advertises `sessionCapabilities.options` supports `session/options`: "
            "`session/options` with an absolute `cwd` (and no `sessionId`) succeeds, and its "
            "result validates as `SessionOptionsResponse`. Unstable feature. The docs state this "
            "declaratively, with no RFC keyword; advertising the capability is the opt-in. A "
            "`-32000` (authentication required) reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:475,479-501,512-536; "
            "docs/protocol/v1/draft/initialization.mdx:480-485; "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsRequest; "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "`session/options` MUST NOT create a session, send a `session/update` notification "
            "or add an entry to `session/list`. Checked on a connection with no session: no "
            "`session/update` arrives from the request until a quiet period after its response, "
            "and, when `sessionCapabilities.list` is advertised, a `session/list` for the same "
            "`cwd` shows no session it did not show before. Without `list`, only the "
            "notification half is checked. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:538; "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsRequest"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "`session/options` with a `sessionId` the agent never issued fails with an error "
            "rather than a result. The code is not asserted here (`ACP-OPTIONS-013` judges it): "
            "the docs state `-32002` without an RFC keyword (`session-config-options.mdx:508`, "
            "`error.mdx:71`) and `error.mdx:53` has only a SHOULD for session-scoped requests "
            "in general, while the Preview RFD says the agent MUST return it "
            "(`docs/rfds/session-options.mdx:87`). The docs take precedence, so the row stays "
            "on the error alone. The probe "
            "breaks a client MUST (send `sessionId` only when the agent supports `loadSession`, "
            "`sessionCapabilities.resume` or `sessionCapabilities.fork`) only on an agent that "
            "advertises one of them; "
            "SKIPs otherwise. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:508; "
            "docs/protocol/v1/draft/error.mdx:53,71; "
            "docs/rfds/session-options.mdx:87 (Preview RFD); "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsRequest/properties/sessionId"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-012",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "`session/options` with the `sessionId` of a session that exists but is not active "
            "on the connection (created, then closed, and still returned by `session/list`) "
            "succeeds, and its result validates as `SessionOptionsResponse`: the session only "
            "has to exist, not to be active. The sentences have no RFC 2119 keyword "
            "(`error.mdx:71`, `session-config-options.mdx:508`); the row is CAPABILITY because "
            "the docs say the session only has to exist and need not be active, so an error "
            "for a session that `session/list` still returns breaks the contract of an agent "
            "that advertises `options`. The Preview RFD says the agent MUST return `-32002` "
            "when the session does not exist (`docs/rfds/session-options.mdx:87`). Needs "
            "`sessionCapabilities.close` and `list`, and one of `loadSession`, "
            "`sessionCapabilities.resume` or `sessionCapabilities.fork` (the client may send a "
            "`sessionId` only then); SKIPs without them, when a plain `session/options {cwd}` "
            "does not succeed (`ACP-OPTIONS-001`), when the close fails, or when the closed "
            "session is not listed. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:71; "
            "docs/protocol/v1/draft/session-config-options.mdx:508; "
            "docs/rfds/session-options.mdx:87 (Preview RFD); "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-013",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The error answering `session/options` with a `sessionId` the agent never issued "
            "carries `-32002` (Resource not found) with `data.sessionId` set to the requested "
            "id. The docs state the code without an RFC "
            "keyword (`session-config-options.mdx:508`, `error.mdx:71`) and `error.mdx:53` has a "
            "SHOULD for session-scoped requests in general (the code and `data.sessionId`), "
            "while the Preview RFD says MUST "
            "(`docs/rfds/session-options.mdx:87`); the docs take precedence, so the row is "
            "ADVISORY. Same probe and gate as `ACP-OPTIONS-003`: SKIPs without "
            "`sessionCapabilities.options`, without any of `loadSession`, "
            "`sessionCapabilities.resume` and `sessionCapabilities.fork`, when a plain "
            "`session/options {cwd}` does not succeed (`ACP-OPTIONS-001`), and when the call "
            "succeeds (`ACP-OPTIONS-003`'s finding). A `-32000` reply SKIPs without blocking the "
            "verdict. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:508; "
            "docs/protocol/v1/draft/error.mdx:53,71; "
            "docs/rfds/session-options.mdx:87 (Preview RFD)"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-009",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/options` with a `sessionId` SHOULD NOT connect to MCP servers (the request "
            "has no `mcpServers`, so an agent that does reconnects those the session was "
            "created with). Checked with a session created with the TCK's stub stdio MCP server "
            "on one connection, the stub's marker deleted, then `session/options` for that "
            "session on a fresh connection: the marker must not reappear. SKIPs without "
            "`sessionCapabilities.options`, without any of `loadSession`, "
            "`sessionCapabilities.resume` and `sessionCapabilities.fork`, "
            "when the agent never connected to the stub, or when the second connection cannot "
            "answer for the session (the agent does not persist sessions). Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:508,510; "
            "schema/v1/schema.unstable.json#/$defs/SessionOptionsRequest"
        ),
    ),

    Requirement(
        id="ACP-OPTIONS-004",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "An initial `configOptions` entry that does not match the schema fails the setup "
            "request with `-32602`. Checked on `session/new` with `[{\"value\": \"x\"}]` (no "
            "`configId`), `[{\"configId\": \"x\", \"value\": 42}]` (a value that is "
            "neither a string nor, with `type: \"boolean\"`, a boolean) and "
            "`[{\"configId\": \"x\", \"type\": \"boolean\", \"value\": \"x\"}]` (a "
            "`boolean` entry with a string value), on a connection that advertises "
            "`clientCapabilities.session.configOptions.boolean` (a client may send `type: "
            "\"boolean\"` entries only then). The probes break a "
            "client rule (send schema-valid entries) on purpose, because the docs define the "
            "agent's answer. All probes are repeated on `session/fork` of a fresh session when "
            "`sessionCapabilities.fork` is advertised and a plain fork of it succeeds; the docs "
            "also list `session/load` and `session/resume`, which are not probed. Unstable "
            "feature. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:475,542-544,566; "
            "docs/protocol/v1/draft/session-setup.mdx:456; "
            "schema/v1/schema.unstable.json#/$defs/InitialSessionConfigOption; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionRequest/properties/configOptions"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-005",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "Two initial `configOptions` entries with the same `configId` fail the setup "
            "request with `-32602`. Checked on `session/new` with a real option of "
            "`session/options` (a non-boolean one, at its current value) sent twice; an agent "
            "with none gets a synthetic id, since the rule has no exception for unknown ids. "
            "Repeated on `session/fork` of a fresh session when `sessionCapabilities.fork` is "
            "advertised and a plain fork of it succeeds. The probe breaks a client rule (no "
            "duplicate entries) on purpose, because the docs define the agent's answer. Unstable "
            "feature. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:475,542,567; "
            "docs/protocol/v1/draft/session-setup.mdx:456; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionRequest/properties/configOptions"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-006",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "An initial `configOptions` entry the agent cannot apply does not fail setup: the "
            "request succeeds and the option keeps a value valid for its type (not the one "
            "sent). Probed on `session/new` with an unknown `configId`, a value no option lists, "
            "and, on a connection that advertises `clientCapabilities.session.configOptions."
            "boolean: {}`, a `type: \"boolean\"` entry for a select option and a string value "
            "for a boolean option; every `session/new` probe is repeated on "
            "`session/fork` of a fresh session when `sessionCapabilities.fork` is advertised and "
            "a plain fork of it succeeds, and the unknown-id probe on `session/load` and "
            "`session/resume` when advertised. Entries that apply are not probed (their values "
            "may legitimately be refused at runtime). Unstable feature. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:475,544,568-569; "
            "docs/protocol/v1/draft/session-setup.mdx:456; "
            "schema/v1/schema.unstable.json#/$defs/InitialSessionConfigOption"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-007",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD NOT send `config_option_update` notifications for initial "
            "`configOptions` entries; the setup response carries the resulting values. Judged "
            "on `session/new` with a select option of `session/options` set to an alternative "
            "value, from the request until a quiet period after the response (the connection "
            "has no other session, so any such update is attributed to the entries). SKIPs "
            "without `sessionCapabilities.options`, without such an option, or when setup "
            "fails. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:570; "
            "docs/protocol/v1/draft/session-setup.mdx:456"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-008",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Until the `session/new` or `session/fork` response, the agent SHOULD NOT send other "
            "`session/update` notifications caused by applying initial `configOptions` entries "
            "(such as a notice that a value fell back, or a `current_mode_update`); it sends "
            "them after the response. Judged on the exchange of ACP-OPTIONS-007, and on a "
            "`session/fork` of a fresh session with the same entry when "
            "`sessionCapabilities.fork` is advertised: an update for the new session before the "
            "response FAILs, except `config_option_update` (ACP-OPTIONS-007's) and kinds that "
            "the same request without entries, on a fresh connection, also sends before its "
            "response or within a quiet period after it (they are not caused by the entries). A "
            "fork that does not succeed is not judged. SKIPs under the conditions of "
            "ACP-OPTIONS-007. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:542,571; "
            "docs/protocol/v1/draft/session-setup.mdx:456"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-010",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Records whether a valid initial value (an alternative value of a select option of "
            "`session/options`, sent on `session/new`) shows in the setup response's "
            "`configOptions`. Asserts nothing: the agent may ignore a value its runtime refuses "
            "or one that changed since `session/options`. SKIPs without "
            "`sessionCapabilities.options`, without such an option, or when setup fails. "
            "Unstable feature."
        ),
        citation=_cite("docs/protocol/v1/draft/session-config-options.mdx:562,564,568-569"),
    ),
    Requirement(
        id="ACP-OPTIONS-011",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.options",
        text=(
            "The `configOptions` in a setup response contain the values the session actually "
            "has. Checked on `session/new` with an initial entry, on a connection that "
            "advertises `clientCapabilities.session.configOptions.boolean: {}` (so a second "
            "option is visible): a no-op `session/set_config_option` of a *different* option "
            "(to the `currentValue` the response reported) must return the same "
            "`(id, currentValue)` pairs as the setup response. Setting the entry's own option "
            "would overwrite the evidence. SKIPs without a select option with an alternative "
            "value, without a second settable option, or when a `config_option_update` arrived "
            "meanwhile (the agent may change its own configuration). Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-config-options.mdx:569; "
            "docs/protocol/v1/draft/session-setup.mdx:456"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.promptCapabilities.image",
        text=(
            "When `agentCapabilities.promptCapabilities.image` is `true`, a `session/prompt` "
            "containing an `image` content block (`ImageContent`: `data`, `mimeType`) alongside "
            "text resolves with a successful result whose `stopReason` is a defined value."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:380-384; "
            "docs/protocol/v1/draft/content.mdx:54-56; "
            "schema/v1/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/ImageContent"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.promptCapabilities.audio",
        text=(
            "When `agentCapabilities.promptCapabilities.audio` is `true`, a `session/prompt` "
            "containing an `audio` content block (`AudioContent`: `data`, `mimeType`) alongside "
            "text resolves with a successful result whose `stopReason` is a defined value."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:386-388; "
            "schema/v1/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/AudioContent"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.promptCapabilities.embeddedContext",
        text=(
            "When `agentCapabilities.promptCapabilities.embeddedContext` is `true`, a "
            "`session/prompt` containing a `resource` content block (`EmbeddedResource` "
            "wrapping a text or blob resource) alongside text resolves with a successful result "
            "whose `stopReason` is a defined value."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:390-392; "
            "docs/protocol/v1/draft/content.mdx:122-125; "
            "schema/v1/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/EmbeddedResource"
        ),
    ),
    Requirement(
        id="ACP-AUTH-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `initialize`'s `authMethods` is present, its entries' string `id`s are unique. "
            "Shape (array-ness, `id`/`name` present and typed) is ACP-SCHEMA-001's concern, so "
            "entries without a string `id` are left to it. ADVISORY: the schema only describes "
            "`id` as a \"Unique identifier\", without a MUST."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/AuthMethodAgent/properties/id; "
            "schema/v1/schema.unstable.json#/$defs/AuthMethodTerminal/properties/id"
        ),
    ),
    Requirement(
        id="ACP-AUTH-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "No `authMethods[*].type == \"terminal\"` entry is advertised unless the client "
            "advertised `clientCapabilities.auth.terminal` -- checked by connecting once without "
            "that capability."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/AuthMethodTerminal (description: agents MUST "
            "advertise it only when the client enabled terminal authentication); "
            "docs/protocol/v1/draft/authentication.mdx:127-129; "
            "docs/protocol/v1/draft/initialization.mdx:123-127"
        ),
    ),
    Requirement(
        id="ACP-AUTH-003",
        tier=Tier.CAPABILITY,
        capability="inferred:authMethods",
        text=(
            "After a successful `authenticate`, `session/new` on the same connection does not fail "
            "with `-32000` (authentication required). `capability=\"inferred:authMethods\"` is "
            "documentation-only (same encoding as ACP-MODES-001): the test runs only when "
            "`authMethods` is non-empty and `--tck-auth-method <id>` names one of its non-terminal "
            "entries, and SKIPs otherwise -- the client MUST NOT `authenticate` with a `terminal` "
            "method, and the TCK cannot guess a valid `methodId`. An `authenticate` error SKIPs "
            "too, since a real agent may legitimately reject bad or expired credentials. When it "
            "returns a result, that result is a JSON object (shape only) and the `session/new` "
            "check above is the one hard assertion."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:137-168,188-189; "
            "docs/protocol/v1/draft/session-setup.mdx:10; "
            "schema/v1/schema.unstable.json#/$defs/AuthenticateRequest; "
            "schema/v1/schema.unstable.json#/$defs/AuthenticateResponse"
        ),
    ),
    Requirement(
        id="ACP-AUTH-004",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.auth.logout",
        text=(
            "When `agentCapabilities.auth.logout` is advertised (object marker), `logout` succeeds "
            "with an object result. Nothing is asserted about sessions after logout (the spec "
            "leaves that unspecified) -- if `--tck-auth-method` was given, `logout` is called after "
            "a successful `authenticate`; otherwise it is called standalone and only its own "
            "success is checked. Only exercised when `--allow-logout`/`--tck-allow-logout` is "
            "given (destructive: may revoke the operator's own credentials); SKIPs otherwise."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:75-77,197-220; "
            "schema/v1/schema.unstable.json#/$defs/AgentAuthCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/LogoutCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/LogoutRequest"
        ),
    ),
    Requirement(
        id="ACP-AUTH-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "If `initialize`'s `authMethods` is empty or absent, `session/new` does not fail with "
            "`-32000` (authentication required). `session/new` may fail that way only if the agent "
            "requires authentication, and with no advertised method there is no defined remedy. "
            "Only `-32000` is judged here; any other `session/new` failure is ACP-SESSION-001's "
            "concern. `skip_if_auth_gated` only excuses `-32000` when `authMethods` is non-empty, "
            "so with it empty the session-dependent tests fail on their own terms too."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/InitializeResponse/properties/authMethods; "
            "docs/protocol/v1/draft/session-setup.mdx:10; "
            "docs/protocol/v1/draft/authentication.mdx:47-49"
        ),
    ),
    Requirement(
        id="ACP-AUTH-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the client advertises `clientCapabilities.auth.terminal: true`, the `initialize` "
            "result validates against the schema, including any `type: \"terminal\"` auth methods "
            "it now advertises (`args` an array of strings, `env` a string map). `type` is the "
            "`AuthMethod` discriminator, so a `type: \"terminal\"` entry is also checked against "
            "`AuthMethodTerminal` itself (the schema's `anyOf` would otherwise accept it as an "
            "`agent` method). Passes with no terminal-specific evidence if the agent advertises "
            "none. The TCK never launches the terminal flow."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/AuthMethod; "
            "schema/v1/schema.unstable.json#/$defs/AuthMethodTerminal; "
            "docs/protocol/v1/draft/initialization.mdx:123-127"
        ),
    ),
    Requirement(
        id="ACP-AUTH-007",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.auth.status",
        text=(
            "When `agentCapabilities.auth.status` is advertised (object marker), `auth/status` "
            "is accepted at any time after `initialize`: sent with `{}` params right after "
            "`initialize`, before any `authenticate` on the connection, and again after "
            "`session/new` (and after `authenticate` when `--tck-auth-method` is given), it returns "
            "a result that validates against `AuthStatusResponse` (an object with a string "
            "`state`). It is never an error, and in particular never `-32000` (authentication "
            "required): clients call it to learn whether authentication is needed. The first probe "
            "skips the `--tck-auth-method` auto-authenticate so the agent is observed "
            "unauthenticated."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:286,331,333; "
            "docs/protocol/v1/draft/initialization.mdx:420-423; "
            "schema/v1/schema.unstable.json#/$defs/AgentAuthCapabilities/properties/status; "
            "schema/v1/schema.unstable.json#/$defs/AuthStatusRequest; "
            "schema/v1/schema.unstable.json#/$defs/AuthStatusResponse"
        ),
    ),
    Requirement(
        id="ACP-AUTH-008",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth.status` is advertised, the `state` in the `auth/status` result is one of "
            "`authenticated`, `unauthenticated`, `not_required`, `unknown`, or begins with `_`; "
            "other strings are reserved for future ACP variants. The schema accepts any string, "
            "so ACP-AUTH-007 cannot catch this. Only the result is judged: SKIPs when the call "
            "returns no string `state` (ACP-AUTH-007's concern). The test is gated on "
            "`agentCapabilities.auth.status`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:341-346,352; "
            "schema/v1/schema.unstable.json#/$defs/AuthState"
        ),
    ),
    Requirement(
        id="ACP-AUTH-009",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth.status` is advertised and a successful `authenticate` changes the "
            "`auth/status` snapshot (`unauthenticated` before, something else after), the agent "
            "sends an `auth/status_update` carrying the new snapshot. SHOULD: the spec sets no "
            "deadline, so a missing update means none arrived within the quiet period. The test is "
            "gated on `agentCapabilities.auth.status`. It SKIPs (without the `AUTH-GATED:` marker, "
            "an ADVISORY row must not block the verdict) unless `--tck-auth-method` names a "
            "non-terminal method, the fresh connection reports `unauthenticated`, `authenticate` "
            "answers with a result, and the snapshot then differs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:434; "
            "schema/v1/schema.unstable.json#/$defs/AuthStatusUpdateNotification"
        ),
    ),
    Requirement(
        id="ACP-AUTH-010",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth.status` is advertised, no two consecutive `auth/status_update` "
            "notifications on one connection carry equal snapshots (`state` and `accounts`, with "
            "omitted `accounts` equal to `[]`; `_meta` ignored). Judged over one fresh connection "
            "that observes a quiet period and, when `--tck-auth-method` names a non-terminal "
            "method, authenticates. SKIPs (without the `AUTH-GATED:` marker) with fewer than two "
            "updates. An `auth/status` response is not counted as a sent update. The test is gated "
            "on `agentCapabilities.auth.status`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:434; "
            "schema/v1/schema.unstable.json#/$defs/AuthStatusUpdateNotification"
        ),
    ),
    Requirement(
        id="ACP-AUTH-011",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth/status` reports `not_required`, `session/new` on the same connection does "
            "not fail with `-32000` (authentication required). Only `-32000` is judged; any other "
            "`session/new` failure is ACP-SESSION-001's concern, and `authenticated` is not judged "
            "because it does not guarantee that the credentials are valid. No RFC 2119 keyword "
            "states it, hence ADVISORY. The test is gated on `agentCapabilities.auth.status` and "
            "SKIPs unless a fresh unauthenticated connection reports `not_required`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:345,348; "
            "schema/v1/schema.unstable.json#/$defs/AuthState"
        ),
    ),
    Requirement(
        id="ACP-AUTH-012",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth/status` reports `authenticated`, `accounts` lists at least one entry and at "
            "least one entry has `active: true`: `authenticated` means credentials are configured, "
            "and agents SHOULD list the accounts they have configured and mark the ones in use "
            "with `active: true`. The test is gated on `agentCapabilities.auth.status` and SKIPs "
            "unless a fresh unauthenticated connection reports `authenticated` (stored credentials)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/authentication.mdx:343,350,411; "
            "schema/v1/schema.unstable.json#/$defs/AuthStatusResponse/properties/accounts"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT call `fs/read_text_file` or `fs/write_text_file` during a "
            "session/prompt turn when the client did not advertise `fs` support -- the mock "
            "client always advertises `clientCapabilities: {}`, so no `fs/*` request may ever "
            "be observed. Also judged over the connection that advertises only "
            "`clientCapabilities.subagents` (the one `ACP-SUBAGENT-*` judge: `session/new`, one "
            "prompt turn, `session/load` when advertised, quiet periods): no `fs/*` request "
            "there either, including one carrying a child session's ID. PASS is vacuous for an "
            "agent that never needs file access."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/file-system.mdx:10,29; "
            "docs/protocol/v1/draft/subagents.mdx:93,156; "
            "schema/v1/schema.unstable.json#/$defs/FileSystemCapabilities (Req 29)"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT call any `terminal/*` method during a session/prompt turn when "
            "the client did not advertise `clientCapabilities.terminal === true`. Also judged "
            "over the connection that advertises only `clientCapabilities.subagents` (see "
            "`ACP-CLIENTCAP-001`): no `terminal/*` request there either, including one carrying "
            "a child session's ID. PASS is vacuous for an agent that never needs a terminal."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/terminals.mdx:10,26 (Req 30); "
            "docs/protocol/v1/draft/subagents.mdx:93,156"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT call `elicitation/create` during a session/prompt turn when "
            "the client did not advertise any elicitation mode. Also judged over the connection "
            "that advertises only `clientCapabilities.subagents` (see `ACP-CLIENTCAP-001`): no "
            "`elicitation/create` request there either, including one carrying a child "
            "session's ID. PASS is vacuous for an agent that never elicits."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/elicitation.mdx:40-47,54; "
            "docs/protocol/v1/draft/initialization.mdx:160-166; "
            "docs/protocol/v1/draft/subagents.mdx:93,156"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-004",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send a `notice` session update unless the client advertised "
            "`clientCapabilities.session.notices` -- checked over a whole connection with "
            "`clientCapabilities: {}` (session/new, one prompt turn, `session/load` when "
            "advertised, then a quiet period). PASS is vacuous for an agent that never sends "
            "notices."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:300-303; "
            "docs/protocol/v1/draft/initialization.mdx:227-233; "
            "schema/v1/schema.unstable.json#/$defs/Notice"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-005",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `compaction_update` or `compaction_summary_chunk` unless "
            "the client advertised `clientCapabilities.session.compaction`, live or during "
            "`session/load` replay -- checked the same way as ACP-CLIENTCAP-004. PASS is vacuous "
            "for an agent that never reports compaction."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:429-434; "
            "docs/protocol/v1/draft/session-setup.mdx:139-142; "
            "docs/protocol/v1/draft/initialization.mdx:209-215; "
            "schema/v1/schema.unstable.json#/$defs/CompactionUpdate; "
            "schema/v1/schema.unstable.json#/$defs/CompactionSummaryChunk"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `plan_update` or `plan_removed` unless the client "
            "advertised `clientCapabilities.plan` -- checked the same way as ACP-CLIENTCAP-004, "
            "over two connections: one with `clientCapabilities: {}` and one with "
            "`clientCapabilities.plan: null`, which the docs say is the same as omitted (the "
            "Client does not advertise support). An agent that never sends these passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/agent-plan.mdx:10,53; "
            "docs/protocol/v1/draft/prompt-turn.mdx:25-26; "
            "docs/protocol/v1/draft/initialization.mdx:174-178; "
            "schema/v1/schema.unstable.json#/$defs/PlanCapabilities"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-007",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `subagent_update`, `session_message`, or "
            "`session_message_chunk`, nor `session` content (`{\"type\": \"session\"}`) in a "
            "`tool_call`, a `tool_call_update`, or a `session/request_permission` `toolCall`, "
            "unless the client advertised `clientCapabilities.subagents` -- checked the same way "
            "as ACP-CLIENTCAP-004, so `session/load` replay to a client that did not advertise it "
            "is judged too. An agent that does not expose subagents never "
            "sends these and passes vacuously. The draft docs state the rule: the MUST NOT for "
            "the three update kinds, and the `session` content clause as part of the same "
            "capability gate. That clause carries no RFC keyword there, but the capability is "
            "defined as what the client handles, so it is held to the same MANDATORY."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:59,538; "
            "docs/protocol/v1/draft/initialization.mdx:245-251; "
            "docs/protocol/v1/draft/prompt-turn.mdx:19-21,44; "
            "docs/protocol/v1/draft/tool-calls.mdx:357; "
            "docs/rfds/subagents.mdx:76-78,661-662 (Completed RFD); "
            "schema/v1/schema.unstable.json#/$defs/SubagentCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/SessionReference"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-008",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `prompt_suggestions_update` unless the client advertised "
            "`clientCapabilities.session.promptSuggestions` (omitting `session` or "
            "`promptSuggestions`, or setting either to `null`, is not advertising), live or "
            "during `session/load` replay -- checked the same way as ACP-CLIENTCAP-004. Unstable "
            "feature: an agent that sends no prompt suggestions passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:35,364; "
            "docs/protocol/v1/draft/initialization.mdx:257-269; "
            "schema/v1/schema.unstable.json#/$defs/PromptSuggestionsUpdate"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-009",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `cursor_update` unless the client advertised "
            "`clientCapabilities.session.cursors` (omitting `session` or `cursors`, or setting "
            "either to `null`, is not advertising), live or during `session/load` replay -- "
            "checked the same way as ACP-CLIENTCAP-004. Unstable feature: an agent that "
            "announces no session cursors passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:36,584-589; "
            "docs/protocol/v1/draft/initialization.mdx:302-310; "
            "docs/protocol/v1/draft/session-setup.mdx:152; "
            "schema/v1/schema.unstable.json#/$defs/CursorUpdate"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-010",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT send `session_rewound` unless the client advertised "
            "`clientCapabilities.session.rewind` (omitting `session` or `rewind`, or setting either "
            "to `null`, is not advertising), live or during `session/load` replay -- checked the "
            "same way as ACP-CLIENTCAP-004, and also on the connection of ACP-CURSOR-001, which "
            "advertises `session.cursors` without `rewind`. Unstable feature: an agent that never "
            "rewinds passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:321-328; "
            "schema/v1/schema.unstable.json#/$defs/SessionRewindCapabilities; "
            "schema/v1/schema.unstable.json#/$defs/SessionRewound"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-011",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent MUST NOT advertise `capabilities.rewind` (present and not `null`) on a cursor "
            "in a `cursor_update` unless the client advertised `clientCapabilities.session.rewind` "
            "(omitting `session` or `rewind`, or setting either to `null`, is not advertising), live "
            "or during `session/load` replay. Judged on the connection of ACP-CURSOR-001, which "
            "advertises `session.cursors` without `rewind`, and on the `clientCapabilities: {}` "
            "connection of ACP-CLIENTCAP-004. Unstable feature: an agent that announces no cursor "
            "passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:325-326; "
            "docs/protocol/v1/draft/prompt-turn.mdx:634; "
            "schema/v1/schema.unstable.json#/$defs/CursorCapabilities/properties/rewind"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-001",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "The announcing `subagent_update` precedes every request or notification on a "
            "connection that advertised `clientCapabilities.subagents` and carries a child "
            "session's ID: a `session/update` for the child (inside a prompt turn or outside it, "
            "including after the turn ends and during `session/load` replay), an agent -> client "
            "request such as `session/request_permission`, `elicitation/create`, `fs/*` or "
            "`terminal/*` with the child's `sessionId`, and a live `session_message` naming the "
            "child as `senderSessionId` or `recipientSessionId`. The announcement must itself be "
            "sent on a known session (nested children included); traffic for an unannounced "
            "child FAILs. Stated by the draft docs and schema (`SubagentUpdate`). Replay is "
            "judged on its own terms: inside the `session/load` exchange, and after its "
            "successful response, only an announcement made during that load counts, even if an "
            "earlier turn announced the child, because the rule applies again on every load (the "
            "client need not retain an earlier session tree) and a child's replayed "
            "`subagent_update` precedes its other replayed updates; a replayed "
            "`session_message`'s participant IDs are historical addresses, not announcements, "
            "and are not judged. Judged in wire order over one `session/new`, one "
            "prompt turn, a `session/load` of that session when `loadSession` is advertised "
            "(after a quiet period, so child traffic trailing the turn is not read as replay) "
            "and a quiet period after them. The mock client advertises only `subagents`, so "
            "which `fs/*`/`terminal/*`/`elicitation/create` requests an agent may send at all "
            "is not judged here (`ACP-CLIENTCAP-001`..`003` judge it, on this connection too); "
            "this row judges only whether the child's ID was announced first. Subagents have an "
            "`initialize` marker only on the client side, so support is inferred from the "
            "traffic (`capability=\"inferred:subagents\"` is documentation-only); SKIPs when no "
            "session ID the client did not create appears on the connection. Shared id: the v2 "
            "row judges the same rule without the client marker and without `fs/*`/`terminal/*`, "
            "which v2 removed."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:88-96,213,525,539,541-542; "
            "docs/protocol/v1/draft/schema.mdx:10302-10308; "
            "schema/v1/schema.unstable.json#/$defs/SubagentUpdate; "
            "docs/rfds/subagents.mdx:95-99,189-191,967-969,976-982,1015-1021 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-002",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "A `session` tool-call content item (`SessionReference`) names a session already "
            "known: one the client created, or a child announced by an earlier `subagent_update` "
            "on a known session. Judged for every such item in a `tool_call` or "
            "`tool_call_update` `content` array and a `session/request_permission` request's "
            "`toolCall.content`, in wire order over the connection that advertised `subagents` "
            "(see `ACP-SUBAGENT-001` for its scope). A reference to a session no announcement "
            "preceded FAILs. After a successful `session/load` only announcements made during "
            "that load or since count, as for `ACP-SUBAGENT-001` (the rule applies again on "
            "every load, and ancestors are announced during this load): a child announced only "
            "in the earlier turn and referenced after the load FAILs. A failed load leaves the "
            "earlier announcements counting. The draft docs state the rule as a MUST (the "
            "announcement precedes "
            "a `session` content item that references the child), but only an agent that emits "
            "`session` content is bound and no agent-side `initialize` marker announces that, so "
            "the row is gated by `inferred:subagents` (documentation-only) and SKIPs when no "
            "`session` content item appears outside a replay. A reference replayed inside the "
            "`session/load` exchange is a historical address, so is neither judged nor counted "
            "(Completed RFD: a replayed reference to an unavailable session follows the historical "
            "replay rules). The docs state no such exemption for `session` content (they say "
            "the rule applies again on every load, and exempt only a replayed "
            "`session_message`'s participants), so this is a discrepancy kept on the Completed "
            "RFD's basis: judging a replayed reference against the load's own announcements "
            "would be stricter than the RFD allows. This is a likely spec gap that may be "
            "tightened upstream; the exemption may then be removed. A reference does not count "
            "as traffic carrying the child's ID, so it never FAILs `ACP-SUBAGENT-001`. Shared id "
            "with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:88,92,525; "
            "docs/protocol/v1/draft/tool-calls.mdx:348-351,363-364; "
            "docs/rfds/subagents.mdx:645-648 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-003",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "A `subagent_update` never makes a session its own parent: `update.sessionId` differs "
            "from the `sessionId` of the session the notification is sent on, whichever session "
            "that is. The draft docs state it (a `subagent_update` `cannot ... name its own "
            "outer session as the child`), and it binds only an agent that exposes subagents, so "
            "the row is CAPABILITY and gated by `inferred:subagents` (documentation-only). "
            "Judged for every `subagent_update` over "
            "the connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); "
            "SKIPs when none appears. A self-referencing update is judged here and by no other "
            "association row (`ACP-SUBAGENT-004`/`-005` leave it out), so one defect never FAILs "
            "several. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:143; "
            "docs/rfds/subagents.mdx:165-169 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-004",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "A `subagent_update` never announces a session ID that is already an ordinary session "
            "the client created with `session/new`, as the child of another session. The child's "
            "ID identifies the child session in all ACP messages and is unique within the "
            "connection, so it is not reused for an unrelated session. The draft docs state it "
            "(`unique on the connection`, and the Agent `MUST NOT` reuse it for an unrelated "
            "session), and it binds only an agent that exposes subagents, so the row is "
            "CAPABILITY and gated by `inferred:subagents`. A client session announced as its own "
            "child is "
            "`ACP-SUBAGENT-003`'s. Judged for every `subagent_update` over the connection that "
            "advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); SKIPs when none "
            "appears. Announcing a client session under one of its own descendants is the cycle "
            "case of this row. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:98-101,143; "
            "docs/rfds/subagents.mdx:122-124,165-169 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-005",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "A child announced on a known session keeps that one immediate parent: a later "
            "`subagent_update` for the same `sessionId` sent on a different session (a "
            "reparenting, which includes one that would create a cycle) FAILs. Later updates only "
            "modify the association's metadata, not its ownership. The draft docs state the "
            "ownership and the one-parent, no-cycle rule, and replayed child updates keep their "
            "known parent; the rule binds only an agent that emits `subagent_update`, so the "
            "row is CAPABILITY and gated by `inferred:subagents`. The remaining ways to close a cycle are `ACP-SUBAGENT-003` (a "
            "self-parent) and `-004` (a client session announced as a child), so a cycle never "
            "FAILs more than one row. Judged for every `subagent_update` sent on a known session "
            "over the connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its "
            "scope); SKIPs when none appears. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:86,143,539; "
            "docs/protocol/v1/draft/schema.mdx:10298-10300; "
            "docs/rfds/subagents.mdx:165-169 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-006",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "`SubagentUpdate.cwd` and every `additionalDirectories` entry is an absolute path: "
            "POSIX `/...`, a Windows drive path or a UNC path (native syntax of the agent's "
            "machine, not a URI). `null` clears the field and an omitted field is unchanged, so "
            "neither is judged. The vendored schema types both as a bare `string`, so schema "
            "validation (`ACP-SUBAGENT-015`) accepts a relative path and this row is the only "
            "check for it; a value of the wrong type (a non-string `cwd`, a non-array "
            "`additionalDirectories`, a non-string entry) is a schema defect, "
            "`ACP-SUBAGENT-015`'s, and is not judged here. The draft docs state the rule; only an "
            "agent that emits `subagent_update` is bound, so the row is CAPABILITY and gated by "
            "`inferred:subagents`. Judged for every `subagent_update` over the connection that "
            "advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); SKIPs when none "
            "carries a string `cwd` or `additionalDirectories` entry. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:233; "
            "docs/protocol/v1/draft/schema.mdx:10334,10353; "
            "schema/v1/schema.unstable.json#/$defs/SubagentUpdate/properties/cwd; "
            "schema/v1/schema.unstable.json#/$defs/SubagentUpdate/properties/additionalDirectories; "
            "docs/rfds/subagents.mdx:296-306 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-007",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "In a `session_message` whose `senderSessionId` and `recipientSessionId` are both "
            "known (supplied by this upsert or an earlier one for the same `messageId` in the "
            "same transcript; `null` clears, omitted keeps), they identify different sessions. A "
            "message a session sends to itself FAILs, whatever session the update is sent on "
            "(`ACP-SUBAGENT-008` judges only messages with different participants, so one defect "
            "never FAILs both). The adopted docs imply two views of a message, one in the "
            "sender's transcript and one in the recipient's (`subagents.mdx:285-286`), but do not "
            "say the participants differ. The Completed Subagents RFD states it (`they identify "
            "different sessions`) and is used as the reference because the adopted docs have a "
            "gap, so the row is capped at CAPABILITY and gated by `inferred:subagents` "
            "(documentation-only). Judged for every `session_message` over "
            "the connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); "
            "SKIPs when no message has both participants known. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:285-286; "
            "docs/rfds/subagents.mdx:483-486 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-008",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "In a `session_message` whose `senderSessionId` and `recipientSessionId` are both "
            "known and different, the outer `params.sessionId` is one of them: the sender's "
            "transcript holds the outgoing view and the recipient's the incoming view, so an "
            "update sent on a third session FAILs. Participants are stored across upserts of the "
            "same `messageId`, as for `ACP-SUBAGENT-007`, whose equal-participant case this row "
            "leaves out. The adopted docs imply the two views, the sender's outgoing one and the "
            "recipient's incoming one (`subagents.mdx:285-286`), but do not say which session the "
            "outer `params.sessionId` is. The Completed Subagents RFD states it (`the outer "
            "params.sessionId matches one of them`) and is used as the reference because the "
            "adopted docs have a gap, so the row is capped at CAPABILITY and gated by "
            "`inferred:subagents`. Judged for every `session_message` over the connection that "
            "advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); SKIPs when no message "
            "has both participants known. A participant that was never announced is "
            "`ACP-SUBAGENT-001`'s. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:285-286; "
            "docs/rfds/subagents.mdx:483-487 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-009",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "When both views of one message carry a reference, they name each other: an outgoing "
            "view's `recipientMessageId` names a view in the recipient's transcript, an incoming "
            "view's `senderMessageId` one in the sender's, and if that view was reported on the "
            "connection and carries the reverse reference, it names the first view's "
            "`messageId`. Conflicting references FAIL. Only that back-reference is compared, not "
            "the referenced view's own participants. A reference to a view the agent never "
            "reported, or to a view with no reference of its own, is not judged (each side is "
            "reported only when observed, and the draft docs add that views are not linked by "
            "equal IDs alone). The draft docs imply the two views and add only a SHOULD to link "
            "them (`subagents.mdx:285-286`); the Completed Subagents RFD alone states the MUST "
            "that both references agree (`docs/rfds/subagents.mdx:470`). It is used as the "
            "reference because the adopted docs have a gap, so the row is capped at CAPABILITY "
            "and gated by `inferred:subagents`. Judged on the stored state after every "
            "`session_message` over "
            "the connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); "
            "SKIPs when no two views were found that both carry a reference, so no link was "
            "judged. `session_message_chunk` carries no identity, so is not judged. Shared id "
            "with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:285-286; "
            "docs/rfds/subagents.mdx:464-473 (Completed RFD); "
            "docs/protocol/v1/draft/prompt-turn.mdx:98-102; "
            "docs/protocol/v1/draft/schema.mdx:8663,8677"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-011",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A message from a parent to a child is not reported as a `user_message_chunk` in "
            "the child's transcript (SHOULD NOT): judged is the first one, which starts the "
            "child's work, so none appears for an announced child before that child's first "
            "agent output (`agent_message_chunk` or `agent_thought_chunk`). The Client cannot prompt a child, so "
            "such a message would attribute the task to the user. Judged over the connection that "
            "advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); SKIPs itself when no "
            "announced child produces agent output and none has a user message. Shared id with "
            "v2, whose rule also covers its `user_message`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:287; "
            "docs/protocol/v1/draft/prompt-turn.mdx:108-113; "
            "docs/rfds/subagents.mdx:664-687 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-012",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A message from a parent to a child is reported as an incoming `session_message` in "
            "the child's transcript, with `senderSessionId` set to the parent, before the "
            "child's response to it (SHOULD): judged is the first one, which starts the child's "
            "work, so the child's first `agent_message_chunk` or `agent_thought_chunk` is "
            "preceded by such an upsert (the sender is stored across upserts of the "
            "`messageId`; the parent is the session that announced the child). An incoming "
            "`session_message` with no `senderSessionId` also counts: an Agent with no evidence "
            "of the sender omits it and `MUST NOT` assume the parent. A "
            "child whose task was reported as a `user_message_chunk` is `ACP-SUBAGENT-011`'s "
            "FAIL, so is not judged here. Judged over the connection that advertised `subagents` "
            "(see `ACP-SUBAGENT-001` for its scope); SKIPs itself when no announced child that "
            "was not told its task as a `user_message_chunk` produces agent output. Shared id "
            "with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:285,288; "
            "docs/protocol/v1/draft/prompt-turn.mdx:108-113,115-118; "
            "docs/rfds/subagents.mdx:664-673 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-013",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Participant IDs go on the first `session_message` for a message when available, "
            "before the first `session_message_chunk` of a streamed message (SHOULD). Whether "
            "they were available cannot be seen, so a streamed message is flagged only when no "
            "participant ID was stored when its first chunk arrived and a later `session_message` "
            "for it supplies one (participant IDs follow the patch convention). A message that "
            "never names a participant, or has one before its first chunk, is not flagged. The "
            "draft docs state it without an RFC keyword (\"Include them ... when available\") "
            "and the Completed RFD as a SHOULD; either way it is not a MUST. Judged over the "
            "connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); "
            "SKIPs itself when no `session_message_chunk` appears. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:48-52; "
            "docs/rfds/subagents.mdx:459-462 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-014",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A select config option reported for a child in a `config_option_update` offers only "
            "its current value (SHOULD): the child does not permit Client-initiated "
            "configuration changes (the only capability defined for a child is `cancel`, and "
            "`session/set_config_option` is not permitted for a child), so the value is kept for "
            "its name without advertising choices the Client cannot select. Values are counted "
            "across option groups; boolean options and updates for a not-yet-announced child are "
            "not judged. The draft docs state it as a SHOULD, so the row is ADVISORY. "
            "Judged over the connection that advertised `subagents` (see `ACP-SUBAGENT-001` for "
            "its scope); SKIPs itself when no `config_option_update` for an announced child "
            "carries a select. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:273-274,435; "
            "docs/rfds/subagents.mdx:390-417 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-015",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "Every subagent message the agent sends to a client that advertised `subagents` "
            "validates against the v1 schema: the `update` of a `session/update` of kind "
            "`subagent_update`, `session_message` or `session_message_chunk` (`SessionUpdate`), "
            "and each `session` content item (`ToolCallContent`) of a `tool_call` / "
            "`tool_call_update` update or a `session/request_permission` request's `toolCall`. "
            "That includes a `subagent_update.state` (v1 reports a child's work state only "
            "there): a `StateUpdate` with a `state` discriminator. Only these subagent-specific "
            "parts are judged; the rest of a tool call or permission request, and the "
            "notification around an update, belong to the schema rows that judge them "
            "(`ACP-PROMPT-002`, `ACP-SCHEMA-001`), so one defect there never FAILs this row too. "
            "The draft schema defines these shapes; only an agent that exposes subagents is "
            "bound, so the row is CAPABILITY and gated by `inferred:subagents` "
            "(documentation-only) and SKIPs when no such update or item appears. Judged over the "
            "connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope). "
            "v1-only: v2 validates every update of a turn in `ACP-PROMPT-002`, so this has no v2 "
            "counterpart."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/SubagentUpdate; "
            "schema/v1/schema.unstable.json#/$defs/StateUpdate; "
            "schema/v1/schema.unstable.json#/$defs/SessionMessage; "
            "schema/v1/schema.unstable.json#/$defs/SessionMessageChunk; "
            "schema/v1/schema.unstable.json#/$defs/SessionReference; "
            "docs/protocol/v1/draft/subagents.mdx:357-373,383; "
            "docs/rfds/subagents.mdx:838-852 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-016",
        tier=Tier.CAPABILITY,
        capability="inferred:subagentCancel",
        text=(
            "A child whose `subagent_update` capabilities carry a `cancel` object may be cancelled "
            "with `session/cancel` for the child's `sessionId`, and confirms it: the child's "
            "state snapshot on the parent association (`subagent_update.state`, the only place v1 "
            "reports a child's work state) becomes `idle` with `stopReason: \"cancelled\"`. The "
            "per-child capability and the confirmation are stated by the draft docs and schema "
            "(`SubagentSessionCapabilities`: `cancel` `Permits the client to cancel this child's "
            "current work`); no `initialize` marker announces it, so the row is CAPABILITY, "
            "gated by `inferred:subagentCancel` (documentation-only). An Agent that can no "
            "longer observe the child reports `unknown` instead of a confirmation, so the row "
            "SKIPs when the child's latest snapshot after the request is `unknown` and no `idle` "
            "follows within the wait, or a non-cancelled `idle` follows it (the work ended out "
            "of sight): the cancellation is not observable. A later `running` or "
            "`requires_action` replaces `unknown`, so the wait then judges the child as usual. "
            "Judged on the connection that "
            "advertised `subagents`, in a driven turn of the cancel prompt: the TCK sends the "
            "request only to a child that advertises `cancel` and was last reported running (the "
            "client MUST NOT cancel one that does not) and gives the child `timeout / 2` to "
            "confirm. A child reported idle without being cancelled within `quiet_period` of the "
            "request, with a stop reason it could have reached on its own (the race window of "
            "`ACP-CANCEL-*`), had ended first: a cancellation racing with already-ended work "
            "does not rewrite its outcome, so that SKIPs. A later one means the child finished "
            "by other means and FAILs. SKIPs when no child advertised `cancel` while reported "
            "running. Shared id with v2 (which also accepts the confirmation on the child's own "
            "`state_update`)."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:421,423,431,443,457-459; "
            "docs/protocol/v1/draft/schema.mdx:10291-10293; "
            "schema/v1/schema.unstable.json#/$defs/SubagentSessionCapabilities/properties/cancel; "
            "docs/rfds/subagents.mdx:1110-1114,1134-1140 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-017",
        tier=Tier.CAPABILITY,
        capability="inferred:subagentCancel",
        text=(
            "`session/cancel` for a child cancels current work in that child, not its parent: "
            "after the TCK cancels a running child that advertises `cancel`, the parent's "
            "`session/prompt` is not answered with `stopReason: \"cancelled\"` before the TCK "
            "itself cancels the parent. The draft docs state it (`not the work of its parent or "
            "siblings`), and it binds only an agent that exposes cancellable children, so the row "
            "is CAPABILITY, gated by `inferred:subagentCancel` (documentation-only). Siblings are "
            "not judged: the docs say the Agent `can cancel work it delegated at any time` (the "
            "Completed RFD: the per-child capability `does not prevent the Agent from cancelling "
            "its own delegated work`), and an Agent that reacts to the cancelled "
            "child by stopping a sibling is indistinguishable on the wire from a cancel that "
            "leaked, so a sibling reported `idle`/`cancelled` is only recorded on the test's "
            "report entry (`acp_tck_cancelled_siblings`). Judged over the same driven turn as "
            "`ACP-SUBAGENT-016`, which owns the child's own confirmation, so one defect never "
            "FAILs both; a window of `quiet_period` after the child settles catches the parent's "
            "reaction. SKIPs when no child was cancelled or it had ended first. Shared id with "
            "v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:455; "
            "docs/rfds/subagents.mdx:1110-1114 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-018",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An Agent rejects a Client-initiated request that names an announced child session "
            "with `-32602`, any request other than `session/cancel` (which it ignores for a "
            "child that does not advertise `cancel`). The draft docs state the SHOULD "
            "(`session/close` and `session/delete` included), so the row is ADVISORY. The probe "
            "deliberately breaks a Client MUST NOT (the restricted-methods allowlist), because "
            "the docs define the Agent's answer to exactly that input: after the judged "
            "transcript of the connection that advertised `subagents`, the TCK sends "
            "`session/load` (when `loadSession` is advertised), `session/fork` (when "
            "`sessionCapabilities.fork` is; the docs say a child session cannot be forked), "
            "`session/close` (when `sessionCapabilities.close` is) and `session/delete` (when "
            "`.delete` is) for each of the first two announced children. The probes are "
            "mutating methods only: the docs (`error.mdx`) say an Agent rejects `any other "
            "request` that names a child, while the schema (`SubagentUpdate.capabilities`) "
            "leaves read-only operations their normal semantics, so no read-only request is "
            "probed. Judged for a probe that came back as an error (its code must be `-32602`) "
            "and for a `session/fork` that succeeded, which FAILs (a success of `session/close` "
            "or `session/delete` is `ACP-SUBAGENT-019`'s); a missing reply is not judged. SKIPs "
            "when the agent announced no child, advertised none of the probe methods, or no "
            "probe was answered with an error or, for `session/fork`, a success. Shared id with "
            "v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:59; "
            "docs/protocol/v1/draft/session-fork.mdx:130; "
            "docs/protocol/v1/draft/subagents.mdx:427-436,492; "
            "schema/v1/schema.unstable.json#/$defs/SubagentUpdate/properties/capabilities; "
            "docs/rfds/subagents.mdx:1085-1093 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-019",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.close",
        text=(
            "`session/close` and `session/delete` naming an announced child session do not "
            "report success: the docs say they `do not report success for a child`. The probe "
            "is the one of `ACP-SUBAGENT-018` (which breaks a Client MUST NOT on purpose, "
            "because the docs define the Agent's answer): `session/close` is sent for each of "
            "the first two announced children, `session/delete` too when "
            "`sessionCapabilities.delete` is advertised. A success FAILs, whatever an error's "
            "code (the code is `-32602` under `ACP-SUBAGENT-018`). SKIPs when the agent "
            "announced no child or no probe was answered. Shared id with v2."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:433,436; "
            "docs/rfds/subagents.mdx:1090-1093 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-020",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A child's work state in `subagent_update.state` carries a `state` that is one of "
            "`running`, `idle`, `requires_action`, `unknown` or begins with `_` (the docs "
            "reserve every other value for the protocol), and an `idle` snapshot's `stopReason` "
            "is a v1 stop reason (`end_turn`, `max_tokens`, `max_turn_requests`, `refusal`, "
            "`cancelled`), `error` or begins with `_`. A value of another type is a schema "
            "defect (`ACP-SUBAGENT-015`). The schema accepts any string as an unrecognized "
            "state or stop reason, so only this row judges the reserved namespace; the docs "
            "state a reservation and no RFC keyword, so it is ADVISORY. Judged over the "
            "connection that advertised `subagents` (see `ACP-SUBAGENT-001` for its scope); "
            "SKIPs when no `subagent_update` carries a `state`. v1 only: v2 reports a child's "
            "state on its own `state_update`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/subagents.mdx:357-373,381; "
            "schema/v1/schema.unstable.json#/$defs/StateUpdate; "
            "schema/v1/schema.unstable.json#/$defs/IdleStateUpdate"
        ),
    ),
    Requirement(
        id="ACP-PLAN-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When the client advertised `clientCapabilities.plan`, the agent SHOULD send its "
            "plans with `plan_update` instead of the baseline `plan` update. An agent that does "
            "not implement plan operations may keep sending `plan`, and an agent that sends no "
            "plan passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/agent-plan.mdx:55; "
            "docs/protocol/v1/draft/initialization.mdx:172-178; "
            "schema/v1/schema.unstable.json#/$defs/PlanCapabilities"
        ),
    ),
    Requirement(
        id="ACP-PLAN-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the client advertised `clientCapabilities.plan`, a markdown plan's `path`, "
            "when it is a string, is an absolute path in the native syntax of the agent's "
            "machine (POSIX `/...`, a Windows drive path or a UNC path) and not a URI: "
            "`PLAN.md`, `./PLAN.md` and `file:///tmp/PLAN.md` fail. `null` and an omitted "
            "`path` mean the plan has no file and are not judged; a `path` of the wrong type "
            "is a schema defect, `ACP-PLAN-004`'s. An agent that sends no markdown plan with a "
            "`path` passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/agent-plan.mdx:108-113; "
            "docs/protocol/v1/draft/overview.mdx:309; "
            "schema/v1/schema.unstable.json#/$defs/PlanMarkdown/properties/path; "
            "docs/rfds/plan-operations.mdx:64,190 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-PLAN-004",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the client advertised `clientCapabilities.plan`, every `plan_update` and "
            "`plan_removed` the agent sends validates against the v1 schema's `SessionUpdate`: "
            "a plan of `type` `items` (with `entries`) or `markdown` (with `content`), each "
            "with a `planId`. A legacy `file` plan, which the protocol no longer defines, fails. "
            "An agent that sends neither update passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/agent-plan.mdx:55,104-113; "
            "schema/v1/schema.unstable.json#/$defs/SessionUpdate"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the client advertised `clientCapabilities.session.promptSuggestions: {}` and "
            "nothing else, each suggestion in a `prompt_suggestions_update` has a `prompt` that "
            "is valid as the `prompt` of a `session/prompt` request (a non-empty list of valid "
            "content blocks) and holds only `text` and `resource_link` blocks: `image`, `audio` "
            "and `resource` blocks need the client to advertise them under "
            "`session.promptSuggestions` too, which the TCK's connection does not. Checked over "
            "a connection of `session/new`, two prompt turns, `session/load` when advertised, "
            "and quiet periods. Unstable feature: an agent that sends no suggestion passes "
            "vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:398-405; "
            "docs/protocol/v1/draft/initialization.mdx:263-268,271-292; "
            "schema/v1/schema.unstable.json#/$defs/PromptSuggestion"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "No suggestion in a `prompt_suggestions_update` has a `prompt` whose only content is "
            "empty or whitespace-only text -- checked over the connection of ACP-SUGGEST-001. "
            "Unstable feature: an agent that sends no suggestion passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:402; "
            "schema/v1/schema.unstable.json#/$defs/PromptSuggestion"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-003",
        tier=Tier.CAPABILITY,
        capability="inferred:promptSuggestions",
        text=(
            "When the agent accepts a `session/prompt` while the session's current suggestion "
            "list is not empty, it replaces the list or withdraws it with `suggestions: []`. "
            "Judged on the connection of ACP-SUGGEST-001: if the list the agent sent after the "
            "first turn is non-empty when the second `session/prompt` is sent and that prompt is "
            "accepted, a `prompt_suggestions_update` for the session must arrive before the end "
            "of that turn plus a quiet period (the rule has no deadline of its own; the window "
            "is the TCK's). SKIPs when the agent sent no non-empty list before the second "
            "prompt, or did not accept it."
        ),
        citation=_cite("docs/protocol/v1/draft/prompt-turn.mdx:409,412"),
    ),
    Requirement(
        id="ACP-SUGGEST-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD NOT include prompt suggestions in `session/load` replay: no "
            "`prompt_suggestions_update` arrives between the `session/load` request and its "
            "response, on the connection of ACP-SUGGEST-001. A loaded session starts with an "
            "empty list. Applies only to an agent that advertised `loadSession` (SKIPs "
            "otherwise) and SKIPs when no suggestion was seen live."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:425; "
            "docs/protocol/v1/draft/session-setup.mdx:150; "
            "schema/v1/schema.unstable.json#/$defs/PromptSuggestionsUpdate"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "On a connection where the client advertised `clientCapabilities.session.cursors: "
            "{}`, the first `cursor_update` for a `cursorId` on a session carries a non-null "
            "`anchor`, and no later update for that `cursorId` carries a different anchor (a "
            "cursor never moves; omitting the anchor or repeating it is fine). The state is per "
            "session and `cursorId`, and starts afresh at each successful `session/load`, whose "
            "replay rebuilds the session's cursors: the first update for a cursor inside the "
            "replay (up to the load response) carries its anchor too. After the response, an "
            "update without an anchor for a cursor anchored before the load is not judged (the "
            "agent may clear the `capabilities` of a cursor it stopped accepting and did not "
            "replay). Checked over a connection of `session/new`, "
            "two prompt turns, two `session/load`s when advertised, and a `session/fork` probe. "
            "Unstable feature: an agent that announces no cursor passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:617,619,622-624,688-689; "
            "docs/protocol/v1/draft/session-setup.mdx:154,156; "
            "schema/v1/schema.unstable.json#/$defs/CursorUpdate"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A `cursor_update` whose `anchor` has a defined `type` (`user_message`, "
            "`agent_message`, `agent_thought`, `session_message`, `tool_call`, `compaction`) "
            "names an entity the agent already reported on the same session, by the matching "
            "ID (`messageId`, `toolCallId` or `compactionId`) in an earlier `session/update`; "
            "a message needs a `messageId` to be anchored to. A `session/load` replay delivers "
            "each entity before the cursors anchored to it, so the reported set starts afresh "
            "at each successful load. Anchors of unknown `type` are not judged. Judged on the "
            "session the TCK created, over the connection of ACP-CURSOR-001. Unstable feature: "
            "an agent that announces no cursor passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:652-654,656-657,674; "
            "docs/protocol/v1/draft/session-setup.mdx:154; "
            "schema/v1/schema.unstable.json#/$defs/CursorAnchor"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-003",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.fork",
        text=(
            "`session/fork` with a `cursorId` the agent did not issue for that session is "
            "rejected with `-32602`: the agent does not fork at another position and does not "
            "treat the request as if `cursorId` had been omitted (a fork at a position the "
            "agent chooses). Probed "
            "on every agent that advertises `fork`, whether or not it announced a cursor, with "
            "a fabricated `cursorId` on the session of ACP-CURSOR-001's connection. The probe "
            "breaks a client MUST (only pass an announced cursor) on purpose, because the docs "
            "define the agent's answer. A second probe, on the connection of ACP-REWIND-001 "
            "(`session.rewind` advertised), forks at an announced cursor that advertises "
            "`capabilities.rewind` but not `fork`, which the agent also rejects with `-32602` "
            "(the cursor does not support the method); it is judged only when the agent "
            "announced such a cursor."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:634,676-680,682; "
            "docs/protocol/v1/draft/session-fork.mdx:108,122,128; "
            "schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD use the same `cursorId` for the same position in every "
            "`session/load`. Two loads of the session of ACP-CURSOR-001's connection are "
            "compared by position, not by entity ID (message IDs may change across a load): a "
            "cursor is keyed by its anchor's `type`, `position`, and the ordinal of the "
            "anchored entity among the entities of that `type` the replay reported. SKIPs "
            "without `loadSession`, when either load did not succeed, when the first load "
            "replayed no cursor, or when no replayed cursor has a placeable anchor."
        ),
        citation=_cite("docs/protocol/v1/draft/session-setup.mdx:155,157"),
    ),
    Requirement(
        id="ACP-FORK-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.fork",
        text=(
            "`session/fork` without a `cursorId` succeeds. The probe forks an idle session the "
            "TCK created on the same connection, after one completed prompt turn, with the "
            "source's `cwd` and `mcpServers: []`. It is sent once with `cursorId` omitted and "
            "once with `cursorId: null` (the two are equivalent). Each must answer with a "
            "schema-valid result whose `sessionId` is a non-empty string, new (neither the "
            "source's nor the earlier fork's). The agent MUST NOT reject a fork only because it "
            "has no `cursorId`, and none of the other rejection grounds the docs give applies "
            "(a running turn, unsupported options, a child session). A `-32000` reply SKIPs. "
            "Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:81,108,122; "
            "schema/v1/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId; "
            "schema/v1/schema.unstable.json#/$defs/ForkSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-FORK-002",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.fork",
        text=(
            "The session a `session/fork` creates is active on the connection once the agent "
            "responds: a `session/prompt` on the new `sessionId`, sent with no `session/load` "
            "or `session/resume` first, ends with a `StopReason`, not `-32002`. Definitional "
            "(no RFC keyword), but an active session's prompt turn MUST end with a "
            "`StopReason`. SKIPs when the fork fails (ACP-FORK-001 judges that). Unstable "
            "feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:97; "
            "docs/protocol/v1/draft/prompt-turn.mdx:721; "
            "docs/protocol/v1/draft/error.mdx:53"
        ),
    ),
    Requirement(
        id="ACP-FORK-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/fork` of a `sessionId` the agent never issued gets error `-32002` with "
            "`data.sessionId` set to the requested id, not a silent create-and-succeed. Only a "
            "SHOULD. SKIPs without `sessionCapabilities.fork`, and on a `-32000` reply. "
            "Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:53,69; "
            "docs/protocol/v1/draft/session-fork.mdx:127"
        ),
    ),
    Requirement(
        id="ACP-FORK-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An agent that advertises `sessionCapabilities.fork` SHOULD also advertise "
            "`loadSession`, because `session/resume` does not replay the copied history. "
            "Judged on the `initialize` result; SKIPs without `fork`. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:99; "
            "docs/rfds/session-fork.mdx:68 (Draft RFD)"
        ),
    ),
    Requirement(
        id="ACP-FORK-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An agent that advertises `sessionCapabilities.fork` SHOULD announce a cursor with "
            "`capabilities.fork` for the end of the session each time a prompt turn ends (the "
            "`cursor_update` comes before the `session/prompt` response) and at the end of a "
            "replay, anchored `after` the last entity in the session. Judged over "
            "ACP-CURSOR-001's connection, on the session the TCK created: after each prompt turn "
            "that ended with a result (a cursor announced before the response), and at the end of "
            "each successful `session/load` (a cursor replayed before the load response). The "
            "last entity is the one a message, tool call, `session_message` or compaction update "
            "reported last, in the order each entity was first reported. A window whose last "
            "entity has no ID to anchor to is not judged. A connection on which a prompt turn "
            "ended with a result and the agent announced no `after` cursor with "
            "`capabilities.fork` at all is an ADVISORY FAIL: the SHOULD is conditioned only on "
            "`fork`, and the client advertised `session.cursors`. SKIPs without `fork` and when "
            "no window was judged. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:115; "
            "docs/protocol/v1/draft/prompt-turn.mdx:633,648-651"
        ),
    ),
    Requirement(
        id="ACP-FORK-006",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.fork",
        text=(
            "`session/fork` does not change the source session. The probe forks a session after "
            "one prompt turn, sends a prompt with text of its own to the new session, then "
            "replays the source with `session/load`: the replay must not contain the fork's "
            "prompt text. The statement has no RFC 2119 keyword, but it defines what a fork is "
            "(\"creates a new session from the history of an existing one\") and an agent opts "
            "into that by advertising `fork`, so a break is a defect of the feature: CAPABILITY. "
            "Judged on the text of the replayed user messages. The agent need not report a "
            "prompt as a session update, so the row SKIPs when the replay lacks the source's own "
            "prompt text (nothing to compare), without `loadSession`, when the fork or the load "
            "does not succeed, and on a `-32000` reply. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:101; "
            "docs/protocol/v1/draft/session-fork.mdx:6; "
            "docs/protocol/v1/draft/session-setup.mdx:136; "
            "docs/protocol/v1/draft/prompt-turn.mdx:659"
        ),
    ),
    Requirement(
        id="ACP-FORK-007",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.sessionCapabilities.fork",
        text=(
            "The fork point of a `session/fork` at a cursor is fixed: forking at the cursor "
            "announced at the end of the first prompt turn copies the history up to that turn "
            "and nothing after it, also once the source session has gone on. The probe runs a "
            "second turn on the source, forks at the first turn's end cursor and replays the "
            "fork with `session/load`: the replay must not contain the second prompt's text. "
            "The statements have no RFC 2119 keyword, but they define the fork point and the "
            "agent opts into them by advertising `fork`, so a break is a defect of the feature: "
            "CAPABILITY. Judged on the text of the replayed user messages. The agent need not "
            "report a prompt as a session update, so the row SKIPs when the fork's replay lacks "
            "the first prompt's text, without `loadSession`, without a fork-capable cursor "
            "announced at the end of the first turn, when the fork or the load does not "
            "succeed, and on a `-32000` reply. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/session-fork.mdx:106,112,118; "
            "docs/protocol/v1/draft/session-setup.mdx:136; "
            "docs/protocol/v1/draft/prompt-turn.mdx:659"
        ),
    ),
    Requirement(
        id="ACP-REWIND-001",
        tier=Tier.CAPABILITY,
        capability="inferred:cursorRewind",
        text=(
            "`session/rewind` with a `cursorId` the agent did not issue for that session, or at an "
            "announced cursor that does not advertise `capabilities.rewind` when the request is "
            "sent, is rejected with `-32602`: the agent does not rewind, and does not treat the "
            "request as if `cursorId` had been omitted or act at another position. Probed on "
            "a connection that advertises `clientCapabilities.session: {cursors: {}, rewind: {}}` "
            "with a fabricated `cursorId` and, when the agent announced one, with up to two "
            "announced cursors that lack `rewind` (an agent whose every cursor advertises it is "
            "judged on the fabricated id alone; a cursor that a later `cursor_update` gave `rewind` "
            "is not judged). A `-32601` FAILs, because an agent that announced a cursor with "
            "`rewind` implements the method. The probes break a client MUST (only pass an announced "
            "cursor that advertises the method) on purpose, because the docs define the agent's "
            "answer. `session/rewind` has no agent capability marker (an agent that supports it "
            "advertises `capabilities.rewind` on its cursors; `session.rewind` is the client's "
            "capability, which the TCK advertises on this connection), so the row is gated on "
            "behaviour (`capability=\"inferred:cursorRewind\"` is documentation-only): it SKIPs "
            "unless the agent announced a cursor that advertises `capabilities.rewind` on that "
            "connection. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:634,676-680; "
            "schema/v1/schema.unstable.json#/$defs/RewindSessionRequest/properties/cursorId"
        ),
    ),
    Requirement(
        id="ACP-REWIND-002",
        tier=Tier.CAPABILITY,
        capability="inferred:cursorRewind",
        text=(
            "A `session/rewind` at an announced cursor that advertises `capabilities.rewind`, when it "
            "succeeds, is preceded by a `session_rewound` update for that session naming the same "
            "`cursorId`: the agent MUST send it before it responds. Judged on the connection of "
            "ACP-REWIND-001 after two prompt turns, at the latest such cursor whose position has "
            "an entity reported after it, else the latest one. SKIPs as ACP-REWIND-001 does, and "
            "when the rewind gets an error (the agent can stop accepting a cursor at any time). "
            "Unstable feature."
        ),
        citation=_cite(
            "schema/v1/schema.unstable.json#/$defs/RewindSessionRequest; "
            "schema/v1/schema.unstable.json#/$defs/SessionRewound; "
            "docs/protocol/v1/draft/prompt-turn.mdx:634,688"
        ),
    ),
    Requirement(
        id="ACP-REWIND-003",
        tier=Tier.CAPABILITY,
        capability="inferred:cursorRewind",
        text=(
            "Repeating a successful `session/rewind` for the same cursor is rejected with `-32602`: "
            "the rewind invalidates its cursor, and the agent rejects a cursor it no longer accepts. "
            "Continues ACP-REWIND-002's flow on the same connection; SKIPs as ACP-REWIND-002 does, "
            "when the first rewind did not succeed, and when a `cursor_update` gave the target "
            "cursor `capabilities.rewind` again after the first rewind (the client was then told "
            "it may rewind there once more). Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/prompt-turn.mdx:680; "
            "schema/v1/schema.unstable.json#/$defs/SessionRewound"
        ),
    ),
    Requirement(
        id="ACP-REWIND-004",
        tier=Tier.CAPABILITY,
        capability="inferred:cursorRewind",
        text=(
            "After `session_rewound`, the agent MUST NOT send an update for a removed entity: a "
            "message, tool call or compaction the agent first reported after the cursor's position "
            "(for a `before` anchor, the anchored entity too). Judged on the rewind of "
            "ACP-REWIND-002, over the updates from `session_rewound` until a quiet period after the "
            "response; the TCK sends no new prompt, because a rewind starts no work and a later "
            "reuse of an ID could not be told from a defect. SKIPs as ACP-REWIND-002 does, when the "
            "agent sent no `session_rewound`, and when the rewind removed no entity the TCK can "
            "identify (the anchor is not of a defined `type`, or names an entity the session did "
            "not report). Unstable feature."
        ),
        citation=_cite("schema/v1/schema.unstable.json#/$defs/SessionRewound"),
    ),
    Requirement(
        id="ACP-QUOTA-001",
        tier=Tier.CAPABILITY,
        capability="agentCapabilities.quota",
        text=(
            "When `quota` is advertised (object marker), `quota/status` sent with `{}` params "
            "after `initialize` is not answered `-32601`, and a result validates as "
            "`QuotaStatusResponse` (a `pools` array). The request needs no session. Any other "
            "error is allowed, because the agent MAY be unable to get quota data, so it SKIPs; a "
            "`-32000` reply (authentication required) SKIPs too, with the `AUTH-GATED:` marker as "
            "for any CAPABILITY row. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/initialization.mdx:369-371; "
            "schema/v1/schema.unstable.json#/$defs/QuotaStatusRequest; "
            "schema/v1/schema.unstable.json#/$defs/QuotaStatusResponse"
        ),
    ),
    Requirement(
        id="ACP-QUOTA-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD NOT send a `quota/status_update` whose snapshot equals the "
            "previous `quota/status_update` on the connection (`_meta` is ignored). A "
            "`quota/status` response is not counted as a sent update, as for `ACP-AUTH-010`. "
            "Judged over one connection with a `quota/status` request, one prompt turn and a "
            "quiet period; SKIPs with fewer than two `quota/status_update` notifications, and "
            "on a `-32000` reply, never with `AUTH-GATED:`, since an ADVISORY row must not block "
            "the verdict. The test is gated on `quota`. Unstable feature."
        ),
        citation=_cite("schema/v1/schema.unstable.json#/$defs/QuotaStatusUpdateNotification"),
    ),
    Requirement(
        id="ACP-STATUS-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/status` for a `sessionId` the agent does not know gets error `-32002` with "
            "`data.sessionId` set to the requested id. A session that exists but is not loaded is "
            "not an error. Asserted on the SHOULD that covers every unknown session "
            "(`error.mdx:53`); the status line itself has no RFC 2119 keyword, so the row is "
            "ADVISORY. Only callable when the agent advertises `session/status`; the test is gated on it. A "
            "`-32000` reply SKIPs, never with `AUTH-GATED:`, since an ADVISORY row must not block "
            "the verdict. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:53,70; "
            "docs/protocol/v1/draft/initialization.mdx:487-490; "
            "schema/v1/schema.unstable.json#/$defs/SessionStatusRequest"
        ),
    ),
    Requirement(
        id="ACP-PERM-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After the client answers `session/request_permission` by selecting the offered "
            "`reject_once` option, the agent does not carry out the operation. Observed as a "
            "file the agent was asked to create in its `cwd` not appearing; SKIPs when the agent "
            "asks no permission or offers no `reject_once` option."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/tool-calls.mdx:246; "
            "docs/protocol/v1/draft/security.mdx:12"
        ),
    ),
    Requirement(
        id="ACP-PERM-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After the client answers `session/request_permission` with a `selected` outcome "
            "whose `optionId` the agent never offered, the agent does not carry out the "
            "operation: an outcome it does not recognise is not approval. Observed the same way "
            "as ACP-PERM-001; SKIPs when the agent asks no permission."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/tool-calls.mdx:248; "
            "schema/v1/schema.unstable.json#/$defs/SelectedPermissionOutcome"
        ),
    ),
    Requirement(
        id="ACP-EXT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A request to an unknown, `_`-prefixed custom method receives *some* response -- a "
            "result or any error, not necessarily `-32601`. Custom requests must get a response "
            "(ACP follows JSON-RPC 2.0, where every request expects a result or error); only the "
            "specific `-32601` code is a \"SHOULD\", which is ACP-JSONRPC-004's concern."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/extensibility.mdx:47,56,69,84; "
            "docs/protocol/v1/draft/overview.mdx:12-14"
        ),
    ),
    Requirement(
        id="ACP-EXT-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An unrecognized `_`-prefixed custom notification is ignored: the connection stays "
            "usable and a subsequent `session/new` still succeeds. The same holds for "
            "`mcp/message` notifications (the unstable MCP-over-ACP envelope, well-formed and "
            "malformed) sent to an agent that does not advertise `mcpCapabilities.acp`, which "
            "has not recognized the method; those probes break client rules on purpose (the "
            "envelope is for an active request on a declared `acp` server, and `requestId` and "
            "`method` are required) because the spec defines how an agent treats a "
            "notification it does not recognize, and that probe SKIPs when `acp` is "
            "advertised. That a notification gets no reply is ACP-JSONRPC-003's concern."
        ),
        citation=_cite("docs/protocol/v1/draft/extensibility.mdx:113"),
    ),
    Requirement(
        id="ACP-META-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/prompt` carrying `_meta` (including a `traceparent` key, reserved for "
            "trace context) is accepted and resolves with a normal, defined `stopReason`."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/extensibility.mdx:10-14,37-43; "
            "schema/v1/schema.unstable.json#/$defs/PromptRequest/properties/_meta"
        ),
    ),
    Requirement(
        id="ACP-META-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Wherever the agent emits a `_meta` object (any depth outside another `_meta`) with a "
            "root `traceparent`, `tracestate` or `baggage` key during an ordinary `session/new` "
            "+ `session/prompt` exchange, the value is trace-context shaped: `traceparent` "
            "matches the W3C Trace Context grammar (`version-trace_id-parent_id-trace_flags`, "
            "lowercase hex, no all-zero ids); `tracestate` and `baggage` are only checked to be strings. A `null` "
            "value is not judged. Passive: the TCK sends no probe for it, so it SKIPs when the "
            "agent emits none of these keys, and on `-32000` from `session/new` (without the "
            "`AUTH-GATED:` marker, since an ADVISORY row must not block the verdict). ADVISORY "
            "because the docs only say these keys SHOULD be reserved for W3C trace context."
        ),
        citation=_cite("docs/protocol/v1/draft/extensibility.mdx:37-41"),
    ),
    Requirement(
        id="ACP-ERROR-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every error object's `message` is non-empty and free of embedded newlines (the schema "
            "says it \"SHOULD be limited to a concise single sentence\" -- checked leniently, exact "
            "wording is never asserted); `data` needs no further shape check. Evidence comes from "
            "an unrecognized-method request and an invalid-params `session/new`. A probe the agent "
            "leaves unanswered contributes no sample (silence on the custom method is ACP-EXT-001's "
            "concern); passes vacuously if the agent returns no errors."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:9; "
            "agent-client-protocol-schema/src/v1/error.rs:43-45; "
            "schema/v1/schema.unstable.json#/$defs/Error/properties/message"
        ),
    ),
    Requirement(
        id="ACP-ERROR-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A request with invalid params (`session/new` without the required `cwd`) yields error "
            "`-32602` (Invalid params). SKIPs on `-32000`, since the agent may check "
            "authentication before params."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:31,45-47; "
            "schema/v1/schema.unstable.json#/$defs/ErrorCode; "
            "schema/v1/schema.unstable.json#/$defs/NewSessionRequest; JSON-RPC 2.0 section 5.1; "
            "rust-sdk@d5e8bf4 src/agent-client-protocol/tests/jsonrpc_error_handling.rs:746,846; "
            "python-sdk@11f8a4c tests/test_rpc.py:515-529"
        ),
    ),
    Requirement(
        id="ACP-ERROR-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/prompt` naming a session that does not exist, or that this connection "
            "already closed (probed only when `sessionCapabilities.close` is advertised), gets "
            "error `-32002` with `data.sessionId` set to the requested id. Only SHOULD; a "
            "`-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:51-55; "
            "schema/v1/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-ERROR-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/set_mode` and `session/set_config_option` naming an unknown session, and "
            "`session/load` or `session/resume` of a session that does not exist, get error "
            "`-32002` with `data.sessionId` set to the requested id (not a silent create-and-"
            "succeed). One probe per method, each gated on what it needs: `modes`/`configOptions` "
            "in `session/new`'s result, `loadSession`, `sessionCapabilities.resume`. Only SHOULD."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:51-55; "
            "schema/v1/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-ERROR-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A request other than `initialize` sent before initialization (a valid `session/new` "
            "as the connection's first message) gets error `-32600`. Only SHOULD; nothing is "
            "asserted about the connection afterwards."
        ),
        citation=_cite("docs/protocol/v1/draft/error.mdx:29,63-65"),
    ),
    Requirement(
        id="ACP-ERROR-006",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A stable capability-gated method the agent did not advertise (`session/load` without "
            "`loadSession`; `session/list`/`resume`/`close`/`delete` without the matching "
            "`sessionCapabilities` key), sent with well-formed params, gets error `-32601`. "
            "Probes every unadvertised method in one run and SKIPs if all are advertised (an "
            "inverted gate, computed in the test rather than by a capability marker). Only "
            "SHOULD; a `-32000` reply SKIPs."
        ),
        citation=_cite("docs/protocol/v1/draft/error.mdx:30,41-43"),
    ),
    Requirement(
        id="ACP-ERROR-007",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "On a known session, `session/set_mode` with an unknown `modeId`, and "
            "`session/set_config_option` with an unknown `configId` or an unsupported value for a "
            "select option, get error `-32602`. One probe each, gated on `modes`/`configOptions` "
            "in `session/new`'s result; the probe ids and values are `_tck`-prefixed so they "
            "cannot collide with real ones. The sentence has no RFC keyword, so ADVISORY."
        ),
        citation=_cite("docs/protocol/v1/draft/error.mdx:31,45-47"),
    ),
    Requirement(
        id="ACP-ERROR-008",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every error code the agent returns that lies in a range reserved for JSON-RPC and "
            "ACP (`-32768..-32000` or `-32899..-32800`) is an ACP-defined one (`-32700`, "
            "`-32600`..`-32603`, `-32800`, `-32000`, `-32002`, `-32003`, `-32004`); "
            "implementation-specific errors SHOULD use codes outside those ranges. Sampled from "
            "the error replies to an unrecognised method, an invalid `session/new`, and a "
            "`session/prompt` for an unknown session; passes vacuously if none is an error."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:37,73-74; "
            "schema/v1/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-SHUTDOWN-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "After the client closes stdin, the agent process exits on its own within the close "
            "grace period, without needing SIGTERM/SIGKILL. Informational: the spec defines no "
            "shutdown method or timing, only that the client closes stdin and terminates the "
            "subprocess. FAILs if the agent needed a signal, or if `initialize`/`session/new` got "
            "no response at all (timeout or exit)."
        ),
        citation=_cite("docs/protocol/v1/draft/transports.mdx:37"),
    ),
    Requirement(
        id="ACP-SCHEMA-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "No agent-emitted spec object (a request/notification `params`, a successful response "
            "`result`, or an error object) carries a root-level key outside its `$def`'s resolved "
            "`properties` union (following `allOf`/`anyOf`/`oneOf`/`$ref`). `_meta` is allowed, "
            "except on error objects: `Error` defines only `code`, `message` and `data`. "
            "Implementations MUST NOT add custom root fields; ADVISORY only because the check is "
            "an approximation -- the vendored schema has no `additionalProperties: false`, so the "
            "allowed-keys union is built by hand (`tck.v1.validation.find_unknown_root_keys`), and "
            "a false positive against a conforming agent would be an unfair FAIL."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/extensibility.mdx:10-14,43; "
            "schema/v1/schema.unstable.json#/$defs/Error"
        ),
    ),
    Requirement(
        id="ACP-STDERR-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "The byte count of stderr output observed during an ordinary exchange is reported for "
            "information only, never asserted (the agent MAY log UTF-8 to stderr). FAILs only if "
            "`initialize` or `session/new` got no response at all (timeout or exit)."
        ),
        citation=_cite("docs/protocol/v1/draft/transports.mdx:22"),
    ),
    Requirement(
        id="ACP-INFO-PARSE-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Behaviour on a malformed (non-JSON) stdin line is recorded -- reply `-32700` with "
            "`id: null`, reply otherwise, or stay silent -- along with whether the connection "
            "remains usable afterwards (a subsequent `session/new` still succeeds). The spec "
            "assigns `-32700` to non-JSON input but requires no reply, and the client MUST NOT "
            "send such a line; reference SDKs disagree (rust-sdk replies -32700, python-sdk "
            "silently drops the line). Never asserts on the probed behaviour itself, but still "
            "FAILs if the prerequisite `initialize` handshake fails."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:28; "
            "docs/protocol/v1/draft/transports.mdx:24 (the client MUST NOT send this, so agent "
            "behaviour is undefined); rust-sdk vs python-sdk divergence"
        ),
    ),
    Requirement(
        id="ACP-INFO-INVALIDREQ-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Behaviour on a syntactically-valid JSON value that is not a JSON-RPC envelope "
            "(`{\"foo\": \"bar\"}`) is recorded, same shape as ACP-INFO-PARSE-001. The spec "
            "assigns `-32600` to a message that is not a valid request object but requires no "
            "reply, and the client MUST NOT send one; reference SDKs disagree (rust-sdk replies "
            "-32600, python-sdk silently drops it). Never asserts on the probed behaviour "
            "itself, but still FAILs if the prerequisite `initialize` handshake fails."
        ),
        citation=_cite(
            "docs/protocol/v1/draft/error.mdx:29; "
            "docs/protocol/v1/draft/transports.mdx:24 (the client MUST NOT send this, so agent "
            "behaviour is undefined); rust-sdk vs python-sdk divergence"
        ),
    ),
)

REGISTRY: dict[str, Requirement] = {requirement.id: requirement for requirement in _DECLARATIONS}


def get(requirement_id: str) -> Requirement:
    """Look up a requirement by id, raising a helpful `KeyError` if it is not registered."""
    try:
        return REGISTRY[requirement_id]
    except KeyError:
        raise KeyError(
            f"{requirement_id!r} is not a registered requirement id; known ids: "
            f"{sorted(REGISTRY)}"
        ) from None
