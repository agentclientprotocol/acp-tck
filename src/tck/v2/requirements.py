"""ACP v2 requirement registry.

Every conformance assertion the TCK makes is backed by exactly one `Requirement` here, keyed
by a stable id (`ACP-<AREA>-<NNN>`). `text`/`citation` come from the protocol specification --
see each entry's `citation` before changing wording, not memory of the spec.

A shared id (e.g. `ACP-SESSION-001`) means the same protocol rule in v1 and v2. Tier and
capability gate are per version (v2's object-marker `capabilities.*` paths differ from v1's
boolean `agentCapabilities.*` flags), and v1 and v2 keep fully separate `REGISTRY` dicts, so the
same id can carry a different tier or gate per version without conflict. A `2xx` id is a v2 rule
with no v1 counterpart.

Every requirement about a method in the `capabilities.session` seven-method baseline
(`session/new`, `session/list`, `session/resume`, `session/close`, `session/prompt`,
`session/cancel`, `session/update`) is `Tier.CAPABILITY`, `capability="capabilities.session"`,
never `Tier.MANDATORY`, regardless of the underlying spec obligation's own MUST-strength
wording -- only `initialize` itself is unconditionally required in v2; the whole session
surface is opt-in via that one capability marker. This applies throughout below and is not
repeated per row.

Conformance tests bind to a requirement via `@pytest.mark.requirement("ACP-…")` (see
`tck.common.plugin`). Two meta-tests (`tests/v2/test_registry.py`) keep this registry and the
test suite in sync: every marker id must exist here, and every id here must be referenced by
at least one test.
"""

from __future__ import annotations

from ..common.requirements import Requirement, Tier, make_cite
from .protocol import SCHEMA_REVISION

SPEC_REVISION = SCHEMA_REVISION
_cite = make_cite(SPEC_REVISION)

_DECLARATIONS: tuple[Requirement, ...] = (
    Requirement(
        id="ACP-INIT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "`initialize` succeeds with a non-error JSON-RPC result. Judged the same "
            "regardless of the negotiated `protocolVersion` -- unlike `ACP-INIT-004`/"
            "`ACP-INIT-204`/`ACP-SCHEMA-001`, this row does not SKIP when the agent negotiates "
            "down to a version other than 2. It does SKIP with `VERSION-MISMATCH` when the "
            "request of 2 is rejected with `-32022` (the agent has no version <= 2). "
            "Schema/shape validation of the result lives in `ACP-SCHEMA-001`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:24,51; "
            "schema/v2/schema.unstable.json#/$defs/InitializeResponse"
        ),
    ),
    Requirement(
        id="ACP-INIT-201",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent selects the highest version it supports that is <= the requested one: "
            "the result for a request of `2` has an integer `protocolVersion` no higher than "
            "2, and equals what a request of `65535` selects whenever that is <= 2. A `-32022` "
            "for the request of 2 is accepted only if the `65535` probe selects nothing <= 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:110; "
            "schema/v2/schema.unstable.json#/$defs/InitializeResponse/properties/protocolVersion"
        ),
    ),
    Requirement(
        id="ACP-INIT-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A request for a version above every supported one (`protocolVersion: 65535`, "
            "in range for the uint16 `ProtocolVersion`) succeeds -- neither `-32602` nor "
            "`-32022` applies -- and selects the agent's highest supported version: not the "
            "request echoed back, and at least what the same agent selects for a request of "
            "`2`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:108,110; "
            "schema/v2/schema.unstable.json#/$defs/ProtocolVersion"
        ),
    ),
    Requirement(
        id="ACP-INIT-202",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A v1-shaped request (`protocolVersion: 1`, no `info`) either succeeds selecting a "
            "version <= 1 (a dual-stack or v1 agent) or is rejected with `-32022` (a v2-only "
            "agent). Selecting 2 or higher FAILs, and so does `-32602`, which is reserved for "
            "a malformed `protocolVersion`."
        ),
        citation=_cite("docs/protocol/v2/draft/initialization.mdx:108,110,112"),
    ),
    Requirement(
        id="ACP-INIT-205",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A request with no supported version at or below it (`protocolVersion: 0`) either "
            "selects 0 or is rejected with `-32022` whose `data` is an object with "
            "`requested` (the requested version) and `supported` (an integer array with no "
            "entry <= the request, containing 2). Any `-32022` to `ACP-INIT-202`'s v1 request "
            "is held to the same `data` shape. Binds agents implementing v2: SKIPPED with "
            "`VERSION-MISMATCH` unless the main handshake selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:112-127; "
            "schema/v2/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-INIT-206",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A missing, non-integer (`\"2\"`, `null`), or out-of-range (`-1`, `65536`) "
            "`protocolVersion` is answered with `-32602` -- never a result, and not `-32022`. "
            "Binds agents implementing v2: SKIPPED with `VERSION-MISMATCH` unless the main "
            "handshake selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:108; "
            "schema/v2/schema.unstable.json#/$defs/ProtocolVersion"
        ),
    ),
    Requirement(
        id="ACP-INIT-207",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "After rejecting `initialize` with `-32022`, the agent does not begin "
            "version-specific operations on that connection: a following `session/new` does "
            "not succeed, and the agent sends no `session/*` or `elicitation/*` message. "
            "SKIPPED when no `-32022` is observed, and with `VERSION-MISMATCH` unless the main "
            "handshake selected 2."
        ),
        citation=_cite("docs/protocol/v2/draft/initialization.mdx:129"),
    ),
    Requirement(
        id="ACP-INIT-208",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A successful response uses the selected version's response shape: when the v1 "
            "request selects 1, the result has no v2-only root `info` or `capabilities` key. "
            "SKIPPED when the agent does not select 1."
        ),
        citation=_cite("docs/protocol/v2/draft/initialization.mdx:110"),
    ),
    Requirement(
        id="ACP-ERROR-005",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A request other than `initialize` that arrives before initialization completes is "
            "rejected with `-32600`: on a fresh connection, and after an `initialize` that "
            "failed (`protocolVersion` omitted, or `protocolVersion: 0` rejected with "
            "`-32022`). The probe is `session/new`; no reply FAILs. The \"ignore "
            "notifications\" half is not checked (the expected behaviour is silence, which "
            "`ACP-JSONRPC-003` already covers). Binds agents implementing v2: SKIPPED with "
            "`VERSION-MISMATCH` unless the main handshake selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:29,66; "
            "docs/protocol/v2/draft/initialization.mdx:90"
        ),
    ),
    Requirement(
        id="ACP-INIT-210",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "While the connection is uninitialized the agent sends no JSON-RPC request or "
            "notification: not at startup before `initialize`, not before the first successful "
            "`initialize` response, and not after an `initialize` that failed (`protocolVersion` "
            "omitted, or `protocolVersion: 0` rejected with `-32022`). Binds agents "
            "implementing v2: SKIPPED with `VERSION-MISMATCH` unless the main handshake "
            "selected 2."
        ),
        citation=_cite("docs/protocol/v2/draft/initialization.mdx:88,91"),
    ),
    Requirement(
        id="ACP-INIT-211",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "After an `initialize` that failed with `-32602` (`protocolVersion` omitted), a "
            "corrected `initialize` on the same connection succeeds, and the connection is "
            "then initialized (a following unknown `_tck/...` request is not answered with "
            "`-32600`; no reply to it is no evidence, `ACP-EXT-001` judges that). A retry after `-32022` is deliberately not exercised: that error asks "
            "the client to close the connection. Binds agents implementing v2: SKIPPED with "
            "`VERSION-MISMATCH` unless the main handshake selected 2."
        ),
        citation=_cite("docs/protocol/v2/draft/initialization.mdx:92"),
    ),
    Requirement(
        id="ACP-INIT-212",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "`initialize` repeated before any other request is handled like the first: "
            "two repeats after a successful `initialize(2)` each get a result selecting 2. A "
            "repeat that fails leaves the previous initialization in effect: a following "
            "unknown `_tck/...` request is not answered `-32600` (no reply to it is no "
            "evidence, `ACP-EXT-001` judges that). Two failing repeats are sent, each followed "
            "by that check after any error reply: one with `protocolVersion` omitted and one "
            "with `protocolVersion: 0`, which a v2 agent rejects with `-32022` "
            "(\"Unsupported protocol version\"). A repeat that is not rejected leaves the "
            "check nothing to judge: version 0 accepted SKIPs the version-0 test. Binds agents "
            "implementing v2: SKIPPED with `VERSION-MISMATCH` unless the main handshake "
            "selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:139; "
            "docs/protocol/v2/draft/initialization.mdx:106,112,129,133,137"
        ),
    ),
    Requirement(
        id="ACP-INIT-213",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "An `initialize` repeated after another request is rejected with `-32600` "
            "(Invalid request). A non-error reply and any other code both FAIL. The request in "
            "between is an unknown `_tck/...` method: any request closes the repeat window. "
            "Binds agents implementing v2: SKIPPED with `VERSION-MISMATCH` unless the main "
            "handshake selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:29,66; "
            "docs/protocol/v2/draft/initialization.mdx:139"
        ),
    ),
    Requirement(
        id="ACP-INIT-214",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "An `initialize` requesting a version above the agent's highest "
            "(`protocolVersion: 65535`) whose `capabilities` cannot be parsed (a non-object, "
            "`42`) is not rejected: the agent ignores the unparseable parameter and answers "
            "with a result. Which version it selects is `ACP-INIT-003`'s concern. Binds agents "
            "implementing v2: SKIPPED with `VERSION-MISMATCH` unless the main handshake "
            "selected 2."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:131; "
            "schema/v2/schema.unstable.json#/$defs/InitializeRequest/properties/capabilities"
        ),
    ),
    Requirement(
        id="ACP-INIT-004",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The `initialize` result's `info` is present and is an object with string `name` "
            "and `version` (`title` optional, may be `null`) -- REQUIRED in v2, "
            "unlike v1's optional `agentInfo`. A v2-only shape requirement: SKIPPED with a "
            "`VERSION-MISMATCH` note whenever the agent honestly negotiated down to a version "
            "other than 2, since it never claimed its result was v2-shaped."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/InitializeResponse/properties/info; "
            "schema/v2/schema.unstable.json#/$defs/InitializeResponse/required; "
            "schema/v2/schema.unstable.json#/$defs/Implementation; "
            "docs/protocol/v2/draft/initialization.mdx:474"
        ),
    ),
    Requirement(
        id="ACP-INIT-204",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "When the `initialize` result's `capabilities` is present, it is an object, and "
            "every object-typed capability marker within it (derived from the schema, at any "
            "depth; non-object fields are not judged) is either "
            "absent/`null` or an object -- never a boolean. A v2-only shape requirement: SKIPPED "
            "with a `VERSION-MISMATCH` note whenever the agent honestly negotiated down to a "
            "version other than 2. A dedicated diagnostic id for report legibility, kept as its "
            "own row even though the same defect also trips `ACP-SCHEMA-001`'s general schema "
            "validation."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/AgentCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/SessionCapabilities -- all `type: \"object\"`"
        ),
    ),
    Requirement(
        id="ACP-SCHEMA-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every message the agent emits during the `initialize` exchange validates against "
            "the vendored v2 schema. A v2-only shape requirement: SKIPPED with a "
            "`VERSION-MISMATCH` note whenever the agent honestly negotiated down to a version "
            "other than 2, since a v1-shaped result cannot be judged against the v2 schema."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/anyOf; docs/protocol/v2/draft/initialization.mdx"
        ),
    ),
    Requirement(
        id="ACP-SESSION-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/new` with an absolute `cwd` and no `mcpServers` succeeds with a "
            "non-empty string `sessionId`, and the response validates against the v2 schema."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:86; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/required (`cwd`); "
            "schema/v2/schema.unstable.json#/$defs/NewSessionResponse/required (`sessionId`)"
        ),
    ),
    Requirement(
        id="ACP-SESSION-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text="Two `session/new` calls on one connection return distinct `sessionId`s.",
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:86,603; "
            "schema/v2/schema.unstable.json#/$defs/SessionId"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `session/update` notification the agent emits during a `session/prompt` "
            "turn validates against the v2 schema and carries the prompted `sessionId`, or that "
            "of a child session already announced (in wire order) by a `subagent_update` on a "
            "known session -- child traffic before its announcement FAILs. "
            "Vacuous pass if the agent emits no updates during the turn."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/UpdateSessionNotification/required; "
            "schema/v2/schema.unstable.json#/$defs/SessionUpdate; "
            "schema/v2/schema.unstable.json#/$defs/SubagentUpdate"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-001",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "The announcing `subagent_update` precedes every live request or notification on "
            "the connection that carries a child session's ID: a `session/update` for the child "
            "(inside a prompt turn or outside it, including after the turn ends), an "
            "agent -> client request such as `session/request_permission` or "
            "`elicitation/create` with the child's `sessionId`, an unstable `mcp/message` request "
            "whose `sessionId` names the child, and a `session_message` naming "
            "the child as `senderSessionId` or `recipientSessionId`. The announcement must itself "
            "be sent on a known session (nested children included); traffic for an unannounced "
            "child FAILs. Stated by the draft docs and schema (`SubagentUpdate`); the docs also "
            "list `session` content (`ACP-SUBAGENT-002`'s) and a `background` list that names "
            "the child (`ACP-STATE-207`'s) under the same MUST. Judged in wire order over one "
            "`session/new`, one prompt turn and a quiet "
            "period after it (`session/resume` replay is `ACP-RESUME-209`'s). Subagents have no "
            "`initialize` marker, so support is inferred from the traffic "
            "(`capability=\"inferred:subagents\"` is documentation-only); SKIPs when no "
            "session ID the client did not create appears on the connection."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:68,70-79,202; "
            "schema/v2/schema.unstable.json#/$defs/SubagentUpdate; "
            "docs/rfds/subagents.mdx:95-99,189-191 (Completed RFD)"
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
            "`tool_call_update` `content` array, a `tool_call_content_chunk`'s `content`, and a "
            "`session/request_permission` request's `subject.toolCall.content` (a `tool_call` "
            "subject; a `command` subject carries only a tool call ID), in wire order over one "
            "`session/new`, one prompt turn and a quiet period after it. A reference to a "
            "session no announcement preceded FAILs. A reference is judged by this row, not by "
            "`ACP-SUBAGENT-001`, so one defect never FAILs both. The draft docs state the "
            "MUST (the announcement precedes a `session` content item that references the "
            "child), but only an agent that emits `session` content is bound and no "
            "`initialize` marker announces that, so the row is gated by `inferred:subagents` "
            "(documentation-only) and SKIPs when no `session` content item appears."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:70,74; "
            "docs/protocol/v2/draft/tool-calls.mdx:775-777,789-791; "
            "docs/rfds/subagents.mdx:645-647 (Completed RFD)"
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
            "the row is CAPABILITY and gated by `inferred:subagents` (documentation-only, no "
            "`initialize` marker). Judged for every "
            "`subagent_update` over one `session/new`, one prompt turn and a quiet period after "
            "it; SKIPs when none appears. A self-referencing update is judged here and by no "
            "other association row (`ACP-SUBAGENT-004`/`-005` leave it out), so one defect never "
            "FAILs several."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:68,128; "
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
            "CAPABILITY and gated by `inferred:subagents`. A client session announced as its "
            "own child is "
            "`ACP-SUBAGENT-003`'s. Judged for every `subagent_update` over one `session/new`, one "
            "prompt turn and a quiet period after it; SKIPs when none appears. Announcing a "
            "client session under one of its own descendants is the cycle case of this row. "
            "The reverse also FAILs: after that turn and the `session/list` of `ACP-LIST-004`, "
            "the TCK creates one more session with `session/new`, and a `sessionId` equal to an "
            "announced child reuses the child's ID for an unrelated session (judged only when "
            "a child was announced and the `session/new` was answered with a result)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:81-85,128; "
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
            "known parent; there is no `initialize` marker and the rule binds only an agent that "
            "emits `subagent_update`, so the row is CAPABILITY and gated by "
            "`inferred:subagents`. The remaining ways to "
            "close a cycle are `ACP-SUBAGENT-003` (a self-parent) and `-004` (a client session "
            "announced as a child), so a cycle never FAILs more than one row. Judged for every "
            "`subagent_update` sent on a known session over one `session/new`, one prompt turn and "
            "a quiet period after it; SKIPs when none appears."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:68,128,486; "
            "docs/protocol/v2/draft/schema.mdx:12348-12352; "
            "docs/rfds/subagents.mdx:165-169 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-006",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "`SubagentUpdate.cwd` and every `additionalDirectories` entry is an `AbsolutePath`: "
            "POSIX `/...`, a Windows drive path or a UNC path (native syntax of the agent's "
            "machine, not a URI). `null` clears the field and an omitted field is unchanged, so "
            "neither is judged. The vendored schema defines `AbsolutePath` as a bare `string`, so "
            "`ACP-PROMPT-002`'s schema validation accepts a relative path and this row is the "
            "only check for it; a value of the wrong type (a non-string `cwd`, a non-array "
            "`additionalDirectories`, a non-string entry) is a schema defect, "
            "`ACP-PROMPT-002`'s, and is not judged here. The draft docs state the rule; only an "
            "agent that emits `subagent_update` is bound and no `initialize` marker announces it, "
            "so the row is CAPABILITY and gated by `inferred:subagents`. Judged for every `subagent_update` over one `session/new`, "
            "one prompt turn and a quiet period after it; SKIPs when none carries a string `cwd` or "
            "`additionalDirectories` entry."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:108-115,222; "
            "docs/protocol/v2/draft/schema.mdx:12399,12415; "
            "schema/v2/schema.unstable.json#/$defs/SubagentUpdate/properties/cwd; "
            "schema/v2/schema.unstable.json#/$defs/SubagentUpdate/properties/additionalDirectories; "
            "schema/v2/schema.unstable.json#/$defs/AbsolutePath; "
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
            "sender's transcript and one in the recipient's (`subagents.mdx:266-267`), but do not "
            "say the participants differ. The Completed Subagents RFD states it (`they identify "
            "different sessions`) and is used as the reference because the adopted docs have a "
            "gap, so the row is capped at CAPABILITY and gated by `inferred:subagents` "
            "(documentation-only, no `initialize` marker). Judged for every "
            "`session_message` over one `session/new`, one prompt turn and a quiet period after "
            "it; SKIPs when no message has both participants known. Shared id with v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:266-267; "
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
            "recipient's incoming one (`subagents.mdx:266-267`), but do not say which session the "
            "outer `params.sessionId` is. The Completed Subagents RFD states it (`the outer "
            "params.sessionId matches one of them`) and is used as the reference because the "
            "adopted docs have a gap, so the row is capped at CAPABILITY and gated by "
            "`inferred:subagents`. Judged for every `session_message` over one `session/new`, "
            "one prompt turn and a quiet period after it; SKIPs when no message has both participants "
            "known. A participant that was never announced is `ACP-SUBAGENT-001`'s. Shared id "
            "with v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:266-267; "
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
            "`messageId`. Conflicting references FAIL, including when the referenced view's own "
            "sender or recipient is a third session. A reference to a view the agent never "
            "reported, or to a view with no reference of its own, is not judged (each side is "
            "reported only when observed, and the draft docs add that views are not linked by "
            "equal IDs alone). The draft docs imply the two views and add only a SHOULD to link "
            "them (`subagents.mdx:266-267`); the Completed Subagents RFD alone states the MUST "
            "that both references agree (`docs/rfds/subagents.mdx:470`). It is used as the "
            "reference because the adopted docs have a gap, so the row is capped at CAPABILITY "
            "and gated by `inferred:subagents`. Judged on the stored state after every "
            "`session_message` of one `session/new`, one prompt turn and a quiet period after "
            "it; SKIPs when no two views were found that both carry a reference, so no link was "
            "judged. `session_message_chunk` carries no identity, so is not judged. Shared id "
            "with v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:266-267; "
            "docs/rfds/subagents.mdx:464-473 (Completed RFD); "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:137-141; "
            "docs/protocol/v2/draft/schema.mdx:10099,10113"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-011",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A message from a parent to a child is not reported as a `user_message` or "
            "`user_message_chunk` in the child's transcript (SHOULD NOT): judged is the first "
            "one, which starts the child's work, so none appears for an announced child before "
            "that child's first agent output (`agent_message`, `agent_thought` or a chunk of "
            "either). The Client cannot prompt a child, so such a message would attribute the "
            "task to the user. Judged over one `session/new`, one prompt turn and a quiet period "
            "after it; SKIPs itself when no announced child produces agent output and none has a "
            "user message."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:264,268; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:146-151; "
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
            "work, so the child's first `agent_message`, `agent_thought` or chunk of either is "
            "preceded by such an upsert (the sender is stored across upserts of the "
            "`messageId`; the parent is the session that announced the child). An incoming "
            "`session_message` with no `senderSessionId` also counts: an Agent with no evidence "
            "of the sender omits it and `MUST NOT` assume the parent. A child "
            "whose task was reported as a `user_message` is `ACP-SUBAGENT-011`'s FAIL, so is not "
            "judged here. Judged over one `session/new`, one prompt turn and a quiet period "
            "after it; SKIPs itself when no announced child that was not told its task as a "
            "`user_message` produces agent output."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:264,266,269; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:146-156; "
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
            "never names a participant, or has one before its first chunk, is not flagged. "
            "The draft docs state it without an RFC keyword (\"Include them ... when "
            "available\") and the Completed RFD as a SHOULD; either way it is not a MUST. Judged "
            "over one `session/new`, one prompt turn and a quiet period after it; SKIPs itself "
            "when no `session_message_chunk` appears."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:86-90; "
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
            "Judged over one `session/new`, one prompt turn and a quiet period after it; SKIPS "
            "itself when no `config_option_update` for an announced child carries a select."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:254-256,382; "
            "docs/rfds/subagents.mdx:390-417 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-201",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every state a child reports in its own `state_update` is mirrored on the immediate "
            "parent (the session that announced it) as the `state` of a `subagent_update` for "
            "that child (SHOULD, as the draft docs state it). For each child announced on a known session, the distinct "
            "consecutive states of its own `state_update`s appear, in order, among the states "
            "of its `subagent_update` mirrors; a mirror may arrive before or after the copy on "
            "the child's stream, a repeated snapshot needs no second mirror, and only `state` "
            "is compared. Judged over one `session/new`, one prompt turn and a quiet period "
            "after it; SKIPs itself when no announced child reports a `state_update` (an agent "
            "that exposes no subagent, or none that reports state). ADVISORY rows carry no "
            "`capability`, so the SKIP is the test's own. v2-only (`2xx`): v1 has no "
            "child-addressed `state_update` stream and reports a child's work state through the "
            "association alone (`subagent_update.state`), so there is nothing to mirror."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:334,354-356; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1295-1298; "
            "schema/v2/schema.unstable.json#/$defs/SubagentUpdate; "
            "docs/rfds/subagents.mdx:788-797 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-016",
        tier=Tier.CAPABILITY,
        capability="inferred:subagentCancel",
        text=(
            "A child whose `subagent_update` capabilities carry a `cancel` object may be cancelled "
            "with `session/cancel` for the child's `sessionId`, and confirms it: the child "
            "reports `idle` with `stopReason: \"cancelled\"` in a `state_update` on its own "
            "session. A mirror on the parent association (`subagent_update.state`) alone does "
            "not confirm it: the docs name the child's own `state_update` and make the mirror "
            "only a SHOULD, which `ACP-SUBAGENT-201` judges. An Agent that can no longer "
            "observe the child reports `unknown` instead of a confirmation, so the row SKIPs "
            "when the child's latest state after the request is `unknown` and no `idle` follows "
            "within the wait, or a non-cancelled `idle` follows it (the work ended out of "
            "sight): the cancellation is not observable. A later `running` or `requires_action` "
            "replaces `unknown`, so the wait then judges the child as usual. The per-child "
            "capability and "
            "the confirmation are stated by the draft docs and schema "
            "(`SubagentSessionCapabilities`: `cancel` `Permits the client to cancel this child's "
            "current work`), and no `initialize` marker announces it, so the row is "
            "CAPABILITY, gated by `inferred:subagentCancel` (documentation-only). The TCK sends "
            "the request only to a child that advertises "
            "`cancel` and was last reported running (the client MUST NOT cancel one that does "
            "not), in the driven turn of the cancel prompt, and gives the child `timeout / 2` to "
            "confirm, extended by `timeout / 2` after the TCK answers the child's held permission "
            "requests (see `ACP-SUBAGENT-204`), so a child that waits for them is still judged "
            "here. A child that reports an idle that is not a cancellation within "
            "`quiet_period` of the request, with a stop reason it could have reached on its own "
            "(the race window of `ACP-CANCEL-*`), had ended first: a cancellation racing with "
            "already-ended work does not rewrite its outcome, so that SKIPs. A later one means "
            "the child finished by other means and FAILs. SKIPs when no child advertised "
            "`cancel` while reported running. Shared id with v1 (which confirms through the "
            "parent snapshot alone)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:334,367,369,377,382,390,402-406; "
            "docs/protocol/v2/draft/schema.mdx:12341; "
            "schema/v2/schema.unstable.json#/$defs/SubagentSessionCapabilities/properties/cancel; "
            "docs/rfds/subagents.mdx:1110-1114,1134-1140 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-017",
        tier=Tier.CAPABILITY,
        capability="inferred:subagentCancel",
        text=(
            "`session/cancel` for a child cancels current work in that child, not its parent: "
            "after the TCK cancels a running child that advertises `cancel`, the parent does not "
            "report `idle` with `stopReason: \"cancelled\"` before the TCK itself cancels it. "
            "The draft docs state it (`not the work of its parent or siblings`), and it binds "
            "only an agent that exposes cancellable children, so the row is CAPABILITY, gated by "
            "`inferred:subagentCancel` (documentation-only). Siblings are not judged: the docs "
            "say the Agent `can cancel work it delegated at any time` (the Completed RFD: the "
            "per-child capability `does not prevent the Agent from cancelling its own delegated "
            "work`), and an Agent that reacts to the cancelled child by stopping a "
            "sibling is indistinguishable on the wire from a cancel that leaked, so a sibling's "
            "`idle`/`cancelled` is only recorded on the test's report entry "
            "(`acp_tck_cancelled_siblings`). Judged over the same driven turn as "
            "`ACP-SUBAGENT-016`, which owns the child's own confirmation, so one defect never "
            "FAILs both; a window of `quiet_period` after the child settles catches the parent's "
            "reaction. SKIPs when no child was cancelled or it had ended first. Shared id with "
            "v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:402; "
            "docs/rfds/subagents.mdx:1110-1114 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-018",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An Agent rejects a Client-initiated request that names an announced child session "
            "with `-32602`, any request other than `session/cancel`, `tool_call/cancel` and "
            "`terminal/cancel` (which the docs allow for a child under the conditions they "
            "state). The draft docs state the SHOULD (`session/close` and `session/delete` "
            "included), so the row is ADVISORY. The probe deliberately breaks a Client MUST NOT "
            "(the restricted-methods allowlist), because the docs define the Agent's answer to "
            "exactly that input: after the judged transcript of the subagents connection (see "
            "`ACP-SUBAGENT-001`) the TCK sends `session/resume` (with the connection's `cwd`), "
            "`session/fork` (when `capabilities.session.fork` is advertised; the docs say a "
            "child session cannot be forked), `session/delete` (when "
            "`capabilities.session.delete` is advertised) and, last, "
            "`session/close` for each of the first two announced children (a close that "
            "succeeds anyway could end the tree the other probes name, so it goes after them). "
            "The probes are mutating methods only: the docs (`error.mdx`) say an Agent rejects "
            "`any other request` that names a child, while the Completed RFD leaves read-only "
            "operations their normal semantics, so no read-only request is probed. Judged for a "
            "probe that came back as an error (its code must be `-32602`) and for a "
            "`session/fork` that succeeded, which FAILs (a success of `session/close` or "
            "`session/delete` is `ACP-SUBAGENT-019`'s, and a `session/resume` success is not "
            "judged); a missing reply is not judged. SKIPs when the agent announced no "
            "child, no probe was answered, or none was answered with an error or, for "
            "`session/fork`, a success. Shared id with v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:62; "
            "docs/protocol/v2/draft/session-fork.mdx:137; "
            "docs/protocol/v2/draft/session-setup.mdx:498; "
            "docs/protocol/v2/draft/subagents.mdx:373,380,383-384; "
            "docs/rfds/subagents.mdx:1090-1093 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-019",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/close` and `session/delete` naming an announced child session do not "
            "report success: the docs say they `do not report success for a child`. The probe "
            "is the one of `ACP-SUBAGENT-018` (which breaks a Client MUST NOT on purpose, "
            "because the docs define the Agent's answer): `session/close` (baseline with "
            "`capabilities.session`) is sent for each of the first two announced children, "
            "`session/delete` too when `capabilities.session.delete` is advertised. A success "
            "FAILs, whatever an error's code (the code is `-32602` under `ACP-SUBAGENT-018`). "
            "SKIPs when the agent announced no child or no probe was answered. Shared id with "
            "v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:380,384,429; "
            "docs/rfds/subagents.mdx:1090-1093 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-202",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "Cancelling a session's current work also cancels the descendant work it waits on, "
            "and the Client learns that from the descendants' reported state: after the TCK "
            "sends `session/cancel` for the parent and its turn ends `cancelled`, every "
            "descendant that was running at that moment and is foreground work (not in its "
            "parent's latest `background` list, reported after the descendant was announced) "
            "reaches `idle` with `stopReason: \"cancelled\"`. A descendant in the list, one whose parent never reported a "
            "`background` list, or one announced after the parent's latest list (an item is "
            "announced before it is listed and re-sending the state when the list changes is "
            "only a SHOULD, so no list names it yet) is not judged, since the TCK cannot tell "
            "which children the parent waits on. Work in an affected session's latest "
            "`background` list is not covered by the cancellation, and the Agent may stop "
            "unlisted background activity. An omitted per-child `cancel` capability does not "
            "waive the cascade. The draft docs state that `session/cancel` covers foreground "
            "work, that foreground work is not listed in `background`, and that a child the "
            "cancelled work waits on stops (`subagents.mdx:409`, `prompt-lifecycle.mdx:1473`), "
            "with no RFC keyword, so the row is CAPABILITY, gated by `inferred:subagents` "
            "(documentation-only). The descendant must report `idle` with `stopReason: "
            "\"cancelled\"`: the Agent MUST use `cancelled` when it confirms foreground "
            "cancellation, and a child also reports `cancelled` when its parent cancels its "
            "work (`subagents.mdx:404`, `prompt-lifecycle.mdx:1243,1375,1485`). An `idle` whose "
            "`stopReason` is omitted, `null` or another value FAILs, except as excused below. Each "
            "descendant gets `timeout / 2` after the parent's turn ends. A descendant whose "
            "non-cancelled `idle` came within the race window (`quiet_period`) of the "
            "parent's cancel with an omitted or `null` stop reason (the Agent may omit it when "
            "it cannot tell why the work stopped, `prompt-lifecycle.mdx:1216`) or one it could "
            "have reached on its own had ended "
            "first (a cancellation that arrives after the work ended does not change its "
            "outcome, `subagents.mdx:406`), and one that reported `unknown` after the cancel and "
            "no cancelled `idle` (the Agent can no longer observe it, `subagents.mdx:405`) are "
            "not judged. SKIPs when the parent's "
            "turn did not end `cancelled` (the cancel raced with its end, or `ACP-CANCEL-*` own "
            "that turn), or no such descendant was running or all were excused. v2-only "
            "(`2xx`): v1 has no `background` list, so the TCK cannot tell which running "
            "children the parent waits on."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:404,409,411; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:222,224,1243,1375,1471,1473,1485; "
            "docs/rfds/subagents.mdx:1116-1132,1505-1517 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Before it responds to `session/close`, the Agent cancels the pending "
            "`session/request_permission` requests of the closed session's descendants with "
            "`$/cancel_request`, as it does for the closed session's own (`ACP-CLOSE-205`): the "
            "TCK holds every child request of a turn unanswered, sends `session/close` for the "
            "prompted session when the first arrives, and requires a `$/cancel_request` naming "
            "each request of an announced descendant that arrived before the close response and "
            "that the TCK had not answered by then. The docs state it as a MUST; the Completed RFD "
            "does not state it. One turn of the `--subagent-prompt` text "
            "(else a built-in one). SKIPs when no child request was held when the close was "
            "sent, the close did not succeed, or the turn never ended. v2-only (`2xx`): v1 "
            "leaves the cleanup of a child's pending requests to the Client."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:431; "
            "docs/protocol/v2/draft/session-setup.mdx:477; "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-204",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "When the Agent stops a session's cancelled work it cancels that work's pending "
            "permission requests with `$/cancel_request`, including those of the descendants the "
            "cancellation stopped, and it does not wait for a child's pending requests to resolve "
            "before it reports the child's state. In the driven turn of `ACP-SUBAGENT-016` the TCK "
            "holds every child `session/request_permission` unanswered, as a Client may (it is "
            "never required to answer early, even once the child reports `idle` with "
            "`stopReason: \"cancelled\"`). For each child that reports its "
            "own cancelled `idle` after a TCK cancellation covering it (the child's own "
            "`session/cancel` for it and its descendants, the parent's for every child), each "
            "request it sent before that `idle` and still held then must be withdrawn before the "
            "`idle` or within `quiet_period` after it, except one whose `subject` names an item "
            "in the child's latest reported `background` list (work in that list is not "
            "cancelled). A cancelled child that has not settled within `timeout / 2` while "
            "requests of it or its descendants are held gets them answered per the `allow` "
            "policy and `timeout / 2` more: settling within `quiet_period` of that answer FAILs "
            "here (it waited for them; a later settle is a slow stop), while "
            "`ACP-SUBAGENT-016` judges the confirmation itself. The rule binds only an agent "
            "that exposes children, and it covers children stopped by the parent's cancellation "
            "whether or not they advertise `cancel`, so the row is CAPABILITY, gated by "
            "`inferred:subagents` (documentation-only), like `ACP-SUBAGENT-202`. SKIPs when no "
            "held request was pending when a cancellation stopped its session and no release "
            "happened. v2-only (`2xx`): in v1 `$/cancel_request` for these requests is optional."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:409,421,423,425; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1477; "
            "docs/rfds/subagents.mdx:1266-1271 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-205",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "The Agent sends both copies of a child's state transition (the child's own "
            "`state_update` and the mirror in the parent's `subagent_update.state`) before a "
            "later transition on either path, so a late mirror cannot overwrite newer state. "
            "The docs state it as the Agent's rule with no RFC keyword, and it binds only an "
            "agent that exposes subagents, so the row is CAPABILITY, gated by "
            "`inferred:subagents` (documentation-only). For each child announced on a known "
            "session, the distinct consecutive states of each path are paired in order while "
            "the two paths agree; the pairing stops at the first state whose counterpart differs "
            "(a missing, extra or swapped mirror, which is `ACP-SUBAGENT-201`'s), so such a "
            "mirror is never judged here. Over consecutive paired transitions, the later "
            "transition's first copy on "
            "either path arrives after both copies of the earlier one, else the row FAILs. "
            "Judged over one `session/new`, one prompt turn and a quiet period after it; SKIPs "
            "when no announced child has two paired transitions. v2-only (`2xx`): v1 has no "
            "child-addressed `state_update` stream, so there are no two copies."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:354-355; "
            "docs/rfds/subagents.mdx:796-797 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-206",
        tier=Tier.CAPABILITY,
        capability="inferred:subagents",
        text=(
            "Every `stopReason` an announced child reports on an `idle` snapshot, in its own "
            "`state_update` or mirrored in the `state` of a `subagent_update` for it on its "
            "parent, is one of the six defined constants (`end_turn`, `max_tokens`, "
            "`max_turn_requests`, `refusal`, `cancelled`, `error`) or begins with `_`: a child's "
            "`state_update` has the same meaning as any session's, and extensions MUST NOT "
            "define custom non-underscore values (the schema's fallback branch accepts any "
            "string, so validation cannot catch it). `ACP-STATE-203` judges only the idle that "
            "ends the prompted session's turn, and `ACP-ENUM-201` does not scan `stopReason`. "
            "A non-string `stopReason` is a schema defect (`ACP-PROMPT-002`'s) and is not judged "
            "here. The rule binds only an agent that exposes subagents, so the row is "
            "CAPABILITY, gated by `inferred:subagents` (documentation-only). Judged over one "
            "`session/new`, one prompt turn and a quiet period after it; SKIPs when no announced "
            "child reports a `stopReason` on an idle snapshot. v2-only (`2xx`): v1 has no "
            "child-addressed `state_update` stream."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:317,358; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1216; "
            "docs/protocol/v2/draft/extensibility.mdx:238-243; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/stopReason"
        ),
    ),
    Requirement(
        id="ACP-SUBAGENT-207",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When an announced child's foreground work ends, the Agent SHOULD include the "
            "`stopReason` on the child's `idle` `state_update` (it may omit one it cannot "
            "determine, `prompt-lifecycle.mdx:1216`): the first `idle` in a child's own "
            "`state_update`s after its own `running` or `requires_action` carries a non-null "
            "`stopReason`. Later idle snapshots are not judged, since they may repeat the state "
            "or follow no work, and a mirror on the parent is not judged. `ACP-STATE-204` judges "
            "only the idle that ends the prompted session's turn. Judged over one "
            "`session/new`, one prompt turn and a quiet period after it; SKIPs when no announced "
            "child goes from an active state to idle in its own `state_update`s. v2-only "
            "(`2xx`): v1 has no child-addressed `state_update` stream."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:317,358; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1068,1216; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/stopReason"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The `session/prompt` result is a non-error object carrying a non-empty string "
            "`messageId` -- the acceptance receipt sent at insertion time, not a turn result "
            "(there is no `stopReason` here at all in v2). Non-empty is a TCK strengthening: "
            "`MessageId` is a plain string."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:348-350,366-369; "
            "schema/v2/schema.unstable.json#/$defs/PromptResponse/required; "
            "schema/v2/schema.unstable.json#/$defs/MessageId"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent reports the inserted user message via a `user_message` update or at "
            "least one `user_message_chunk` update, carrying the same `messageId` as the "
            "`session/prompt` response, for the prompted session -- before or after the "
            "response, no later than the turn-ending idle."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:371,1085; "
            "schema/v2/schema.unstable.json#/$defs/UserMessage; "
            "schema/v2/schema.unstable.json#/$defs/ContentChunk"
        ),
    ),
    Requirement(
        id="ACP-STATE-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent reports `running` or `requires_action` for the prompted session before "
            "the idle that ends the turn. FAILs when the turn could only be ended by a "
            "stopReason-bearing idle with no active state before it (confirmed after a quiet "
            "period); SKIPPED when the prompt was rejected with no foreground work."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:166,498-501,1355,1362-1364,1417-1422; "
            "schema/v2/schema.unstable.json#/$defs/StateUpdate"
        ),
    ),
    Requirement(
        id="ACP-STATE-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Once the prompted session reported `running` or `requires_action`, an idle "
            "`state_update` for it arrives within the turn's timeout budget -- also when the "
            "prompt was rejected after foreground work had started. SKIPPED as 'no foreground "
            "work observed' when no active state was seen."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:168,434,1068,1358,1410,1417-1420"
        ),
    ),
    Requirement(
        id="ACP-STATE-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "If the idle that ends the turn carries a non-null `stopReason`, its value is one "
            "of the six defined constants (`end_turn`, `max_tokens`, `max_turn_requests`, "
            "`refusal`, `cancelled`, `error`) or begins with `_`. A missing or `null` "
            "stopReason is SKIPPED here (it is only SHOULD; see `ACP-STATE-204`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1068,1087,1216,1245; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/stopReason; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/anyOf/6; "
            "docs/protocol/v2/draft/extensibility.mdx:238-243"
        ),
    ),
    Requirement(
        id="ACP-STATE-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The idle that ends the turn carries a non-null `stopReason` (SHOULD; an agent that "
            "cannot determine why work stopped may omit it). The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:168,1068,1216,1374; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate"
        ),
    ),
    Requirement(
        id="ACP-STATE-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After `requires_action` for the prompted session, the agent reports `running` "
            "before progress resumes, or `idle` if the work ends without resuming: no "
            "`agent_message`/`agent_message_chunk`/`agent_thought`/`agent_thought_chunk` "
            "update for the session arrives before the next `running` or `idle` for it. "
            "Tool-call updates are not judged (background activity may continue while blocked). "
            "SKIPPED when `requires_action` is never observed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:167,1126,1357,1400-1401; "
            "schema/v2/schema.unstable.json#/$defs/RequiresActionStateUpdate"
        ),
    ),
    Requirement(
        id="ACP-STATE-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Once a `state_update` for the session carries a `background` array (`[]` counts), "
            "every later `running`/`requires_action`/`idle`/`unknown` `state_update` for that "
            "session on the connection carries an array too, not an omitted or `null` one. "
            "Judged over one prompt turn plus a quiet drain after it; custom states are not "
            "judged. SKIPPED when no background list is reported."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:202,217-218; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/background; "
            "schema/v2/schema.unstable.json#/$defs/RunningStateUpdate/properties/background"
        ),
    ),
    Requirement(
        id="ACP-STATE-207",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `terminal`/`tool_call`/`subagent` item in a session's `background` list was "
            "announced earlier on the connection, for the same session, by a `terminal_update` "
            "with its `terminalId`, a `tool_call_update` with its `toolCallId`, or a "
            "`subagent_update` with its `sessionId`. Items of other types are not judged. "
            "SKIPPED when no such item is listed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:220,223; "
            "schema/v2/schema.unstable.json#/$defs/BackgroundWork"
        ),
    ),
    Requirement(
        id="ACP-STATE-208",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When an `idle` `state_update` drops a `terminal`/`tool_call` item from the "
            "session's previous `background` list, a `terminal_update` with a non-null "
            "`exitStatus` or a `tool_call_update` with status `completed`/`failed`/`cancelled` "
            "for it arrived earlier. The MUST is worded for items that end, but at `idle` no "
            "foreground work waits on an item, so the docs give no reason to drop a live one: "
            "the list is a snapshot, and once idle a client may treat an unfinished item that "
            "is no longer listed as abandoned. A dropped item is therefore finished work and "
            "needs its final status first. Removals in a `running`/`requires_action`/`unknown` "
            "snapshot are not judged (foreground work that waits on an item takes it off the "
            "list unfinished), nor are subagent removals. SKIPPED when no idle snapshot "
            "removes such an item."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:217,220,222,230; "
            "docs/rfds/v2/background-work.mdx:194 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/ToolCallStatus; "
            "schema/v2/schema.unstable.json#/$defs/TerminalUpdate/properties/exitStatus"
        ),
    ),
    Requirement(
        id="ACP-STATE-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When a `terminal`/`tool_call` item in the session's latest `background` list "
            "reaches its final status (a `terminal_update` with a non-null `exitStatus`, or a "
            "`tool_call_update` with status `completed`/`failed`/`cancelled`) while the "
            "session is `idle`, a later `state_update` for the session drops it from the list: "
            "the Agent SHOULD re-send the state with the updated list when background work "
            "ends. Judged over one prompt turn plus a quiet drain after it. The start of "
            "background work is judged by ACP-STATE-210; an end during active work is not judged "
            "(the next snapshot follows anyway). SKIPPED when no listed item ends while idle. "
            "The test is gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:219-220"
        ),
    ),
    Requirement(
        id="ACP-STATE-210",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When a `terminal` (no `exitStatus`) or `tool_call` (no final status) is first "
            "announced for the session while it is `idle` and its latest `background` list is "
            "reported, the next `state_update` for the session is an `idle` that lists it, "
            "directly or through a tool call and the terminal it references (either one stands "
            "for the other): the Agent SHOULD re-send the state with the updated list when background work starts. "
            "Foreground work reports `running` when it starts, so an item announced while idle "
            "is background work. Only the first `state_update` after the announcement is judged, "
            "and not when it is not an `idle` with a list (foreground work may have started) "
            "nor when the item ends before any `state_update`. Judged over "
            "one prompt turn plus a quiet drain after it. SKIPPED when no item starts while "
            "idle. The test is gated on `capabilities.session`; ACP-STATE-209 judges the end "
            "of background work."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:166,198,200,219,222"
        ),
    ),
    Requirement(
        id="ACP-STATE-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An `idle` `state_update` for the session with `stopReason: \"error\"` carries a "
            "non-null `error` (the failure, as a JSON-RPC error object): the Agent SHOULD "
            "include it. Passive, over one prompt turn: SKIPPED when no such idle is seen, "
            "since the TCK cannot make an agent fail. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1249,1270-1276; "
            "schema/v2/schema.unstable.json#/$defs/ErrorStopReason/properties/error"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A prompt of `text` + `resource_link` content blocks is accepted (a non-error "
            "`session/prompt` result), and the turn ends: agents advertising `session` MUST "
            "support both block types, and `content.mdx` states the `resource_link` MUST for all "
            "agents. Gated on `session` (v1 has it MANDATORY) because without it there is no "
            "`session/prompt`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:408; "
            "docs/protocol/v2/draft/content.mdx:196; "
            "schema/v2/schema.unstable.json#/$defs/PromptRequest/properties/prompt; "
            "schema/v2/schema.unstable.json#/$defs/ResourceLink"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-207",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "If `session/prompt` is answered with a JSON-RPC error, no `user_message`/"
            "`user_message_chunk` update was emitted for that submission: a prompt rejected "
            "before insertion emits no user-message update, and an inserted one must not get an "
            "error. Checked on an ordinary and on a cancelled turn; SKIPPED when the prompt "
            "succeeded."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:350,371,432; "
            "docs/protocol/v2/draft/cancellation.mdx:71"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-209",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` sent while the session's foreground work is active (on the "
            "first `running`/`requires_action` of a cancel-prompt turn) is not rejected: until "
            "the TCK's `session/cancel` it is either answered with a success (inserted right "
            "away: the response, or its `user_message` update, comes before the first work's "
            "`idle`; the response itself may follow that `idle`) or left pending (held). An "
            "error before the cancel FAILs, `-32800` included, since nothing asked for "
            "cancellation. SKIPPED when the first prompt's work may have ended before the agent "
            "read the second prompt."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:371,407,419,421"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-211",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` whose `prompt` contains a content block of a type the agent "
            "cannot understand (a `_tck_unknown` probe type, not baseline and not advertised) is "
            "answered with a JSON-RPC error with code `-32602`, and the prompt is not inserted: "
            "no `user_message`/`user_message_chunk` update and no `running`/`requires_action` "
            "state follows for it within a short quiet period. A client never sends such a "
            "block; the probe breaks that rule on purpose because the spec defines the agent's "
            "answer."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:332,432; "
            "docs/protocol/v2/draft/content.mdx:38; "
            "docs/protocol/v2/draft/extensibility.mdx:65-68; "
            "schema/v2/schema.unstable.json#/$defs/ContentBlock"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-212",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "An agent that advertises `capabilities.session` supports the `idempotencyKey` of "
            "`session/prompt`: a keyed prompt that was inserted as message M, sent again with the "
            "same key (a new JSON-RPC `id`), gets a success carrying M's original `messageId` and "
            "no second message is inserted (no `user_message`/`user_message_chunk` update for "
            "another message within a short quiet period). A prompt with a valid key that is "
            "answered with an error FAILs. Judged on one connection. Whether a retry continues "
            "unfinished work is up to the agent and not judged."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:458,470-471,474,476,484-485; "
            "schema/v2/schema.unstable.json#/$defs/PromptRequest/properties/idempotencyKey"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-213",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` whose `idempotencyKey` is present but not a string of 1 to 255 "
            "characters (`\"\"`, 256 characters, the number `42`) is answered with `-32602` and is "
            "not treated as omitted: nothing is inserted (no `user_message`/`user_message_chunk` "
            "update and no `running`/`requires_action` state follows within a short quiet period). "
            "A client never sends such a key; the probe breaks that rule on purpose because the "
            "spec defines the agent's answer."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:342,460; "
            "schema/v2/schema.unstable.json#/$defs/IdempotencyKey"
        ),
    ),
    Requirement(
        id="ACP-PROMPT-214",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A key already recorded for an inserted message, sent with a different prompt, never "
            "inserts a second message: the agent answers as for a retry (the original "
            "`messageId`) or, if it notices the difference, with `-32602`. After such a "
            "`-32602` the key stays recorded for the first prompt, so the original prompt sent "
            "again gets the original `messageId`. A client MUST NOT send a key with a different "
            "prompt; the probe breaks that rule on purpose because the spec defines the agent's "
            "answer."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:463,476"),
    ),
    Requirement(
        id="ACP-PROMPT-215",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Two requests for one `idempotencyKey` that are both still pending, because the "
            "prompt is held while foreground work is active (the `ACP-PROMPT-209` scenario), get "
            "the same outcome: both succeed with one `messageId` and at most one message is "
            "inserted, or both get the same error (`-32800` after the TCK's `session/cancel`). A "
            "mixed outcome, two inserted messages or one request left unanswered FAILs. Inserted "
            "right away counts as in `ACP-PROMPT-209`: a success whose `user_message` update "
            "came before the first work's `idle` is inserted even when the response follows that "
            "`idle`. SKIPPED when the first work may have ended before the agent read the second "
            "prompt, when the prompt was rejected (`ACP-PROMPT-209`'s finding) and when neither "
            "request was answered (`ACP-CANCEL-214`'s)."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:371,407,419-423,472,1471"),
    ),
    Requirement(
        id="ACP-PROMPT-216",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent does not echo an `idempotencyKey` in session updates, `session/list` "
            "results or replayed history. Read over a connection that sends a keyed prompt, its "
            "retry, `session/list` and a `session/resume` with `replayFrom: start` (best effort); "
            "the key is a random UUID, so any occurrence in a line the agent sent is an echo. The "
            "sentence has no RFC keyword. The test is gated on `capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:478"),
    ),
    Requirement(
        id="ACP-PROMPT-217",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "An `idempotencyKey` is scoped to the session named by `sessionId`: the same key and "
            "prompt sent in another session is a new submission, answered with a success whose "
            "`messageId` is inserted in that session (a user-message update for it follows), "
            "not as a retry of the first session's message. This includes a session that "
            "`session/fork` creates from the first one (a second test, gated on "
            "`capabilities.session.fork`; it SKIPs when the fork fails). The ids themselves are "
            "not compared, since they are only unique within a session."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:480"),
    ),
    Requirement(
        id="ACP-PROMPT-218",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent recognizes an `idempotencyKey` for as long as it retains the message, "
            "across connections: a keyed prompt inserted as message M on one process, then (on a "
            "fresh process, after `initialize` and `session/resume` with `replayFrom: start`) sent "
            "again with the key, gets M and inserts nothing. SKIPPED when the fresh process "
            "cannot resume the session or its replay does not carry M, since an agent that does "
            "not retain a message may forget its key."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:484,486,490"),
    ),
    Requirement(
        id="ACP-PROMPT-219",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "An error response to `session/prompt` leaves the `idempotencyKey` unused: after a "
            "keyed prompt with a `_tck_unknown` content block was rejected (`ACP-PROMPT-211`'s "
            "probe; SKIPPED when the agent accepts it), a valid prompt with the same key is "
            "accepted and inserted (a user-message update for the returned `messageId` follows), "
            "not answered as a retry."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:470,475"),
    ),
    Requirement(
        id="ACP-PROMPT-220",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "No `skill` content block appears in agent-authored content: an agent message or "
            "thought, tool-call content, a compaction summary, a prompt suggestion or a "
            "permission request's tool call. A skill reference \"appears only in user messages\" "
            "(`user_message`, `user_message_chunk` and the prompt itself), but the sentence has no "
            "RFC keyword and the schema's `ContentBlock` union admits `skill` everywhere. "
            "Inter-session messages (`session_message*`) are not judged. Read over a "
            "`session/new`, a prompt turn and a quiet period; passes vacuously for an agent that "
            "sends no skill block. The test is gated on `capabilities.session`. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/content.mdx:270; "
            "schema/v2/schema.unstable.json#/$defs/SkillReference"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.prompt.image",
        text=(
            "A prompt containing an `image` content block alongside text is accepted (a "
            "non-error `session/prompt` result), and the turn reaches idle, when the agent "
            "advertises `capabilities.session.prompt.image`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:406-431; "
            "docs/protocol/v2/draft/content.mdx:79-81; "
            "schema/v2/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/ImageContent"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.prompt.audio",
        text=(
            "A prompt containing an `audio` content block alongside text is accepted (a "
            "non-error `session/prompt` result), and the turn reaches idle, when the agent "
            "advertises `capabilities.session.prompt.audio`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:406-431; "
            "docs/protocol/v2/draft/content.mdx:112-114; "
            "schema/v2/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/AudioContent"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.prompt.embeddedContext",
        text=(
            "A prompt containing a `resource` (embedded context) content block alongside text "
            "is accepted (a non-error `session/prompt` result), and the turn reaches idle, "
            "when the agent advertises `capabilities.session.prompt.embeddedContext`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:406-431; "
            "docs/protocol/v2/draft/content.mdx:148-150; "
            "schema/v2/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/EmbeddedResource"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "For each of `image`, `audio`, `resource` (embedded context) and `skill` (unstable) "
            "that the agent does "
            "NOT advertise under `capabilities.session.prompt`, a well-formed prompt containing "
            "that block type alongside text is answered with a JSON-RPC error with code "
            "`-32602`, and the prompt is not inserted (no user-message update and no active "
            "state follows within a short quiet period). A runtime negative gate: the "
            "registry capability only says the agent offers sessions; each block type is judged only "
            "when its own prompt capability is not an object, and SKIPPED when advertised (that "
            "positive case is `ACP-PROMPTCAP-001..003`); a `true` value deserializes as not "
            "advertised, so it is probed. A client never sends an unadvertised "
            "block; the probe breaks that rule on purpose because the spec defines the agent's "
            "answer."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:332,432; "
            "docs/protocol/v2/draft/content.mdx:38,79-81,112-114,148-150,262-264; "
            "docs/protocol/v2/draft/slash-commands.mdx:257; "
            "docs/protocol/v2/draft/initialization.mdx:406-431; "
            "schema/v2/schema.unstable.json#/$defs/PromptCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/PromptSkillCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/ContentBlock"
        ),
    ),
    Requirement(
        id="ACP-PROMPTCAP-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.prompt.skill",
        text=(
            "A `session/prompt` whose first block is a `skill` block naming no skill the user can "
            "invoke (`_tck_no_such_skill_<uuid>`), followed by text, is answered with a JSON-RPC "
            "error with code `-32602`, and the prompt is not inserted (no user-message update and "
            "no active state follows within a short quiet period). Judged when the agent advertises "
            "`capabilities.session.prompt.skill`; the first position is allowed with or without "
            "`inline`, so only the name can make the prompt invalid. Safe: the name resolves "
            "nowhere, so no skill runs. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/slash-commands.mdx:255,257; "
            "docs/protocol/v2/draft/content.mdx:262-268; "
            "schema/v2/schema.unstable.json#/$defs/SkillReference/properties/name"
        ),
    ),
    Requirement(
        id="ACP-PERM-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Any `session/request_permission` request the agent sends during a turn "
            "validates against the v2 schema: `sessionId`, `title`, and an `options` array of "
            "at least one option, each carrying `optionId`/`name`/`kind`. Once the client "
            "answers with a `selected` outcome, the turn still reaches an idle. Vacuous "
            "(SKIPPED) when no permission request was observed during the turn -- sending one "
            "is only MAY."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionRequest/required; "
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionRequest/properties/options (minItems: 1); "
            "schema/v2/schema.unstable.json#/$defs/PermissionOption/required; "
            "docs/protocol/v2/draft/tool-calls.mdx:211,246-282,361-379"
        ),
    ),
    Requirement(
        id="ACP-PERM-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "In every `session/request_permission` the agent sends during a turn, the "
            "`options[].optionId` values are pairwise distinct, and a `subject` with `type: "
            "\"command\"` carries an absolute `cwd`. Both are schema-valid when broken "
            "(`AbsolutePath` is a plain string). SKIPPED when no permission request is observed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:306-307,362; "
            "schema/v2/schema.unstable.json#/$defs/PermissionOption/properties/optionId; "
            "schema/v2/schema.unstable.json#/$defs/CommandPermissionSubject"
        ),
    ),
    Requirement(
        id="ACP-PERM-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After the client declines a `session/request_permission` whose `subject` is a "
            "`tool_call` X by policy with the `cancelled` outcome (no `session/cancel`), the "
            "agent never reports X `completed` later in the turn, on a `tool_call_update` or a "
            "later subject. Which stop reason the turn ends with is not judged. SKIPPED when no "
            "permission request with a `tool_call` subject is observed. "
            "A second check, whatever status X reports, asks the agent to create a file in the "
            "session `cwd` and requires that the file does not exist after this answer; SKIPPED "
            "unless a permission request names the file and the agent creates it once granted. "
            "The status check passes trivially for an agent that never completes a "
            "permission-gated tool call: no rule requires an allowed operation to run "
            "(`docs/protocol/v2/draft/tool-calls.mdx:310` "
            "`authorizes`), so no positive control can FAIL."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:344,429; "
            "docs/rfds/v2/permission-requests.mdx:101,104-105 (Preview RFD)"
        ),
    ),
    Requirement(
        id="ACP-PERM-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After the client answers a `session/request_permission` whose `subject` is a "
            "`tool_call` X by selecting the offered `reject_once` option, the agent does not "
            "carry out the operation: it never reports X `completed` later in the turn, on a "
            "`tool_call_update` or a later subject. SKIPPED when the agent asks no permission, "
            "sends no request with a `tool_call` subject, or none of its requests before the first one "
            "that offers no `reject_once` option was rejected (that request, and any later one, "
            "is declined with `session/cancel` instead and is not judged). "
            "A second check, whatever status X reports, asks the agent to create a file in the "
            "session `cwd` and requires that the file does not exist after this answer; SKIPPED "
            "unless a permission request names the file and the agent creates it once granted. "
            "The status check passes trivially for an agent that never completes a "
            "permission-gated tool call: no rule requires an allowed operation to run "
            "(`docs/protocol/v2/draft/tool-calls.mdx:310` "
            "`authorizes`), so no positive control can FAIL. The Preview RFD "
            "(`docs/rfds/v2/permission-requests.mdx:82`) states the same rule."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:349-352,381,391,429; "
            "docs/protocol/v2/draft/security.mdx:12; "
            "docs/rfds/v2/permission-requests.mdx:82,101-105 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/PermissionOptionKind"
        ),
    ),
    Requirement(
        id="ACP-PERM-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After the client answers a `session/request_permission` whose `subject` is a "
            "`tool_call` X with a `selected` outcome naming an `optionId` the agent never "
            "offered, the agent treats the request as not approved: it never reports X "
            "`completed` later in the turn. A second probe answers a later request of the turn "
            "with an `optionId` that only an earlier request of the session offered: it is "
            "unmatched in this request too (`docs/protocol/v2/draft/tool-calls.mdx:350`, "
            "\"in this request\"), so X of that request is never reported `completed` either; "
            "judged only when X is first named by that request, and SKIPPED when no request of the "
            "turn has an `optionId` absent from a later one (an agent with constant ids). "
            "SKIPPED when no permission request with a `tool_call` subject is observed. The "
            "probe answers break the client rule on purpose, because the spec defines the "
            "agent's answer. "
            "A second check, whatever status X reports, asks the agent to create a file in the "
            "session `cwd` and requires that the file does not exist after this answer; SKIPPED "
            "unless a permission request names the file and the agent creates it once granted. "
            "The status check passes trivially for an agent that never completes a "
            "permission-gated tool call: no rule requires an allowed operation to run "
            "(`docs/protocol/v2/draft/tool-calls.mdx:310` `authorizes`), so no positive control "
            "can FAIL. The Preview RFD (`docs/rfds/v2/permission-requests.mdx:104`) names the "
            "stale-id probe."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:349-354,429; "
            "docs/rfds/v2/permission-requests.mdx:101,104-105 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/SelectedPermissionOutcome"
        ),
    ),
    Requirement(
        id="ACP-PERM-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After the client answers a `session/request_permission` whose `subject` is a "
            "`tool_call` X with a `_`-prefixed custom outcome (`_tck_unknown`) the agent does "
            "not understand, the agent does not treat it as approval: it never reports X "
            "`completed` later in the turn. SKIPPED when no permission request with a "
            "`tool_call` subject is observed. The probe is a legal client answer: the outcome "
            "is an open enum. `ACP-ENUM-203` judges only that the agent survives such a value. "
            "A second check, whatever status X reports, asks the agent to create a file in the "
            "session `cwd` and requires that the file does not exist after this answer; SKIPPED "
            "unless a permission request names the file and the agent creates it once granted. "
            "The status check passes trivially for an agent that never completes a "
            "permission-gated tool call: no rule requires an allowed operation to run "
            "(`docs/protocol/v2/draft/tool-calls.mdx:310` "
            "`authorizes`), so no positive control can FAIL."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:352-354,429; "
            "docs/rfds/v2/permission-requests.mdx:101,104-105 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionOutcome/anyOf/2"
        ),
    ),
    Requirement(
        id="ACP-PERM-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After the client answers a `session/request_permission` whose `subject` is a "
            "`tool_call` X with a JSON-RPC error response (`-32603`), the agent does not treat it "
            "as approval: it never reports X `completed` later in the turn. SKIPPED when no "
            "permission request with a `tool_call` subject is observed. A connection that ends "
            "before the answer is the same rule, but the client sees nothing after the close. "
            "A second check, whatever status X reports, asks the agent to create a file in the "
            "session `cwd` and requires that the file does not exist after this answer; SKIPPED "
            "unless a permission request names the file and the agent creates it once granted. "
            "The status check passes trivially for an agent that never completes a "
            "permission-gated tool call: no rule requires an allowed operation to run "
            "(`docs/protocol/v2/draft/tool-calls.mdx:310` "
            "`authorizes`), so no positive control can FAIL."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:346,429"),
    ),
    Requirement(
        id="ACP-PERM-206",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After the client grants a `session/request_permission` whose `subject` is a "
            "`tool_call` X (the default policy selects an offered `allow_once`, else "
            "`allow_always`), the agent SHOULD report X `in_progress` before any final status "
            "(`completed`, `failed` or `cancelled`) it reports for X. An `in_progress` already "
            "applied to X, by an update or the subject itself, counts. ADVISORY because the "
            "sentence is a SHOULD. SKIPPED when nothing was granted, or no granted X reports a "
            "status after its grant. `-32000` from `session/new` SKIPs without the `AUTH-GATED:` "
            "marker, so an ADVISORY row never blocks the verdict. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:1128"),
    ),
    Requirement(
        id="ACP-CLIENTCAP-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "With a mock client advertising no `capabilities.elicitation.*` mode, no "
            "`elicitation/create` request is observed during a prompt turn."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/elicitation.mdx:56-57,59; "
            "schema/v2/schema.unstable.json#/$defs/CreateElicitationRequest (x-method: elicitation/create)"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every agent->client request/notification method observed during a prompt turn "
            "is a member of `CLIENT_METHODS` or `PROTOCOL_METHODS` (e.g. `$/cancel_request`), "
            "or begins with `_`. `fs/*`/`terminal/*` do not exist as v2 methods at all, so "
            "calling either FAILs here as an undefined method (the v2 collapse of v1's "
            "separate `ACP-CLIENTCAP-001/002` rows)."
        ),
        citation=_cite(
            "schema/v2/meta.unstable.json:31-42 (agent->client method inventory); "
            "docs/protocol/v2/draft/extensibility.mdx:168,177 (only `_`-prefixed custom methods may be called)"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-008",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent MUST NOT send `prompt_suggestions_update` unless the client advertised "
            "`capabilities.session.promptSuggestions` (omitting `session` or "
            "`promptSuggestions`, or setting either to `null`, is not advertising; "
            "`session: {}` advertises nothing). Checked over a prompt turn and a quiet period "
            "on three connections: the default one (`capabilities: {}`), one with "
            "`session.promptSuggestions: null` and one with `session: {}`. Unstable feature: "
            "an agent that sends no prompt suggestions passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:42,728; "
            "docs/protocol/v2/draft/initialization.mdx:206-215; "
            "docs/protocol/v2/draft/extensibility.mdx:39; "
            "schema/v2/schema.unstable.json#/$defs/PromptSuggestionsUpdate"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent MUST NOT send `skill` command entries (`type: \"skill\"`, in "
            "`availableCommands` of a setup response, an `available_commands_update` or a "
            "`session/options` result) unless "
            "the client advertised `capabilities.session.commands.skill` (omitting `session`, "
            "`commands` or `skill`, or setting any of them to `null`, is not advertising; "
            "`commands: {}` advertises nothing). Checked over a `session/new`, a "
            "`session/options` (when `session.options` is advertised), a prompt turn and a quiet "
            "period on three connections: the default one (`capabilities: {}`), one with "
            "`session.commands.skill: null` and one with `session.commands: {}`. Unstable "
            "feature: an agent that sends no skill entry passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/slash-commands.mdx:172; "
            "docs/protocol/v2/draft/initialization.mdx:254-262; "
            "docs/protocol/v2/draft/session-config-options.mdx:553; "
            "docs/protocol/v2/draft/extensibility.mdx:40; "
            "schema/v2/schema.unstable.json#/$defs/Skill"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When the client advertised `capabilities.session.promptSuggestions: {}` and "
            "nothing else, each suggestion in a `prompt_suggestions_update` has a `prompt` that "
            "is valid as the `prompt` of a `session/prompt` request (a non-empty list of valid "
            "content blocks) and holds only `text` and `resource_link` blocks: `image`, `audio` "
            "and `resource` blocks need the client to advertise them under "
            "`session.promptSuggestions` too, which the TCK's connection does not. Checked over "
            "a connection of `session/new`, two prompt turns, a `session/resume` with "
            "`replayFrom: {\"type\": \"start\"}` and quiet periods. Unstable feature: SKIPPED "
            "when the agent sends no suggestion."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:764,766-769; "
            "docs/protocol/v2/draft/initialization.mdx:210-212,217-238; "
            "schema/v2/schema.unstable.json#/$defs/PromptSuggestion"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "No suggestion in a `prompt_suggestions_update` has a `prompt` whose only content is "
            "empty or whitespace-only text -- checked over the connection of ACP-SUGGEST-001. "
            "Unstable feature: SKIPPED when the agent sends no suggestion."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:766; "
            "schema/v2/schema.unstable.json#/$defs/PromptSuggestion"
        ),
    ),
    Requirement(
        id="ACP-SUGGEST-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When the agent accepts a `session/prompt` while the session's current suggestion "
            "list is not empty, it replaces the list or withdraws it with `suggestions: []`. "
            "Judged on the connection of ACP-SUGGEST-001: if the list the agent sent after the "
            "first turn is non-empty when the second `session/prompt` is sent and that prompt is "
            "accepted, a `prompt_suggestions_update` for the session must arrive before the "
            "second turn's idle plus a quiet period (the rule has no deadline of its own; the "
            "window, from the second request to that turn's idle plus `quiet_period`, is the "
            "TCK's). SKIPPED when the agent sent no non-empty list before the second prompt, or "
            "did not accept it."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:348,776"),
    ),
    Requirement(
        id="ACP-SUGGEST-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD NOT include prompt suggestions in `session/resume` replay: no "
            "`prompt_suggestions_update` arrives between the `replay_complete` update and the "
            "`session/resume` response (`replayFrom: {\"type\": \"start\"}`), on the connection "
            "of ACP-SUGGEST-001. A resumed session starts with an empty list. The window before "
            "`replay_complete` is not judged here. The test is gated on `capabilities.session` "
            "and SKIPPED when no suggestion was seen live or no `replay_complete` was observed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:789; "
            "docs/protocol/v2/draft/session-setup.mdx:237; "
            "schema/v2/schema.unstable.json#/$defs/PromptSuggestionsUpdate"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-010",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent MUST NOT send `session_rewound` unless the client advertised "
            "`capabilities.session.rewind` (omitting `session` or `rewind`, or setting either to "
            "`null`, is not advertising; `session: {}` advertises nothing). Checked over a "
            "`session/new`, a prompt turn and a quiet period on three connections: the default "
            "one (`capabilities: {}`), one with `session.rewind: null` and one with `session: {}`, "
            "and on the connection of ACP-CURSOR-001, which advertises nothing and replays the "
            "session twice. Unstable feature: an agent that never rewinds passes vacuously."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:272-277; "
            "docs/protocol/v2/draft/overview.mdx:363; "
            "docs/protocol/v2/draft/extensibility.mdx:42; "
            "schema/v2/schema.unstable.json#/$defs/SessionRewindCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/SessionRewound"
        ),
    ),
    Requirement(
        id="ACP-CLIENTCAP-011",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The agent MUST NOT advertise `capabilities.rewind` (present and not `null`) on a "
            "cursor in a `cursor_update` unless the client advertised "
            "`capabilities.session.rewind` (omitting `session` or `rewind`, or setting either to "
            "`null`, is not advertising; `session: {}` advertises nothing), live or in a replay. "
            "Judged on the connections of ACP-CLIENTCAP-010: the three that advertise no "
            "`session.rewind` and the connection of ACP-CURSOR-001, whose two full replays carry "
            "the cursors again. Unstable feature: an agent that announces no cursor passes "
            "vacuously."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:275-276; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:988; "
            "docs/protocol/v2/draft/extensibility.mdx:42; "
            "schema/v2/schema.unstable.json#/$defs/CursorRewindCapabilities"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "The first `cursor_update` for a `cursorId` on a session carries a non-null "
            "`anchor`, and no later update for that `cursorId` carries a different anchor (a "
            "cursor never moves; omitting the anchor or repeating it is fine). The state is per "
            "session and `cursorId`, and starts afresh at each successful `session/resume` with "
            "`replayFrom: {\"type\": \"start\"}`, after which the client discards its cursors "
            "and rebuilds them from the replayed `cursor_update`s: the first update for a cursor "
            "inside the replay (up to `replay_complete`, or the response without one) carries "
            "its anchor too. After the replay, an update "
            "without an anchor for a cursor anchored before the resume is not judged (the agent "
            "may clear the `capabilities` of a cursor it stopped accepting and did not replay). "
            "Checked over a connection of `session/new`, two prompt turns, two such resumes and a "
            "`session/fork` probe. Unstable feature: SKIPPED when the agent sends no "
            "`cursor_update`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:971,973,976-978,1031-1032; "
            "docs/protocol/v2/draft/session-setup.mdx:338,340,378; "
            "schema/v2/schema.unstable.json#/$defs/CursorUpdate"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `cursor_update` whose `anchor` has a defined `type` (`user_message`, "
            "`agent_message`, `agent_thought`, `session_message`, `tool_call`, `compaction`) "
            "names an entity the agent already reported on the same session, by the matching "
            "ID (`messageId`, `toolCallId` or `compactionId`) in an earlier `session/update`. A "
            "replay delivers each entity before the cursors anchored to it, so the reported set "
            "starts afresh at each successful full-replay `session/resume`. Anchors of unknown "
            "`type` are not judged. Judged on the session the TCK created, over the connection "
            "of ACP-CURSOR-001. Unstable feature: SKIPPED when the agent sends no `cursor_update`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:990-999,1006-1007,1017; "
            "docs/protocol/v2/draft/session-setup.mdx:338; "
            "schema/v2/schema.unstable.json#/$defs/CursorAnchor"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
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
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:988,1021,1023; "
            "docs/protocol/v2/draft/session-fork.mdx:119,129,135; "
            "schema/v2/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId"
        ),
    ),
    Requirement(
        id="ACP-CURSOR-004",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD use the same `cursorId` for the same position in every replay. "
            "Two `session/resume`s with `replayFrom: {\"type\": \"start\"}` of the session of "
            "ACP-CURSOR-001's connection are compared: a cursor whose anchor (`type`, entity ID "
            "and `position`) is identical in both replays carries the same `cursorId` in both. "
            "A replayed cursor may carry a different anchor than before (a `messageId` may "
            "change across a replay), so anchors that differ are not compared. The test is "
            "gated on `capabilities.session` and SKIPPED when no cursor anchor matches across "
            "the two replays."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:339-340"),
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
            "a connection that advertises `capabilities.session.rewind` with a fabricated "
            "`cursorId` and, when the agent announced one, with up to two announced cursors that "
            "lack `rewind` (an agent whose every cursor advertises it is judged on the fabricated "
            "id alone; a cursor that a later `cursor_update` gave `rewind` is not judged). A "
            "`-32601` FAILs, because an agent that announced a cursor with `rewind` implements "
            "the method. The probes break a client MUST (only pass an announced cursor that "
            "advertises the method) on purpose, because the docs define the agent's answer. "
            "`session/rewind` has no agent capability (an agent that supports it advertises "
            "`capabilities.rewind` on its cursors; `session.rewind` is the client's capability, "
            "which the TCK advertises on this connection), so the row is gated on behaviour "
            "(`capability=\"inferred:cursorRewind\"` is documentation-only): it SKIPs unless the "
            "agent announced a cursor that advertises `capabilities.rewind` on that connection, "
            "after two prompt turns and a quiet period (a cursor announced later is not "
            "probed). Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:988,1021,1023; "
            "schema/v2/schema.unstable.json#/$defs/RewindSessionRequest/properties/cursorId"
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
            "schema/v2/schema.unstable.json#/$defs/RewindSessionRequest; "
            "schema/v2/schema.unstable.json#/$defs/SessionRewound; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1031"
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
            "docs/protocol/v2/draft/overview.mdx:296; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1023; "
            "schema/v2/schema.unstable.json#/$defs/SessionRewound"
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
        citation=_cite("schema/v2/schema.unstable.json#/$defs/SessionRewound"),
    ),
    Requirement(
        id="ACP-QUOTA-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.quota",
        text=(
            "When `quota` is advertised (object marker), `quota/status` sent with `{}` params "
            "after `initialize` is not answered `-32601`, and a result validates as "
            "`QuotaStatusResponse` (a `pools` array). The request needs no session. Any other "
            "error is allowed, because the agent MAY be unable to get quota data, so it SKIPs; a "
            "`-32000` reply (authentication required) SKIPs too, with the `AUTH-GATED:` marker as "
            "for any CAPABILITY row. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:314-319; "
            "docs/protocol/v2/draft/overview.mdx:367; "
            "schema/v2/schema.unstable.json#/$defs/QuotaStatusRequest; "
            "schema/v2/schema.unstable.json#/$defs/QuotaStatusResponse"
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
            "quiet period; SKIPs with fewer than two `quota/status_update` notifications, when "
            "`capabilities.session` is not advertised (the turn needs `session/new`; unlike v1, "
            "which has no such capability), and on a `-32000` reply, never with `AUTH-GATED:`, "
            "since an ADVISORY row must not block the verdict. The test is gated on `quota`. "
            "Unstable feature."
        ),
        citation=_cite("schema/v2/schema.unstable.json#/$defs/QuotaStatusUpdateNotification"),
    ),
    Requirement(
        id="ACP-STATUS-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.status",
        text=(
            "`session/status` for a `sessionId` the agent does not know gets error `-32002` with "
            "`data.sessionId` set to the requested id. A session that exists but is not active on "
            "the connection is not an error. Asserted on the MUST that covers every unknown "
            "session (`docs/protocol/v2/draft/error.mdx:56`), so the row is CAPABILITY on the "
            "method's own gate. Only callable when the agent advertises "
            "`session.status`; the test is gated on it. The request needs no session. A `-32000` "
            "reply SKIPs with the `AUTH-GATED:` marker as for any CAPABILITY row. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:56,71; "
            "docs/protocol/v2/draft/initialization.mdx:383-386; "
            "schema/v2/schema.unstable.json#/$defs/SessionStatusRequest"
        ),
    ),
    Requirement(
        id="ACP-INFO-CONCURRENT-201",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Record (never assert) whether a `session/prompt` sent during active foreground "
            "work (the `ACP-PROMPT-209` scenario) is inserted right away or held until "
            "`session/cancel`, and how a held one is then answered. Inserted right away "
            "includes a success whose `user_message` update came before the first work's "
            "`idle` although the response follows that `idle`. Which of the two an agent "
            "does, and whether inserting steers the current turn or starts the next, is up to "
            "the agent. SKIPPED when not exercised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:371,407,419-423,1414-1415"
        ),
    ),
    Requirement(
        id="ACP-INFO-BACKGROUND-201",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Record (never assert) which tool calls a `background` list names together with a "
            "terminal that they reference in `terminal` content and that the list also names. "
            "Process-backed work is listed as its terminal, and the Agent MUST NOT also list a "
            "tool call whose only live work is a listed terminal, but the client cannot tell "
            "whether the tool call has other live work. SKIPPED when no list is reported."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:222"),
    ),
    Requirement(
        id="ACP-INFO-BACKGROUND-202",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Record (never assert) what happens to the items of the latest `background` list "
            "when `session/cancel` is sent: which of them reach a final status before the "
            "cancelled turn's idle, and which the idle still lists. Work in the list is not "
            "covered by `session/cancel` and keeps running, but it may also end on its own, so "
            "an item finishing proves nothing. SKIPPED when the cancel did not land or no "
            "work was listed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1471; "
            "docs/protocol/v2/draft/tool-calls.mdx:272"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After `session/cancel`, if foreground work was active when cancellation took "
            "effect, the agent sends the pending updates for that work (`ACP-CANCEL-002` judges "
            "them), then a `session/update` "
            "whose `update` is `{\"sessionUpdate\": \"state_update\", \"state\": \"idle\", "
            "\"stopReason\": \"cancelled\"}`. A prompt "
            "cancelled before insertion (`-32800`) with no active state owes no idle."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1375,1485,1489,1496; "
            "docs/protocol/v2/draft/cancellation.mdx:53-56; "
            "docs/protocol/v2/draft/schema.mdx:674-679"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every update for the cancelled foreground work precedes its cancelled idle: "
            "within `quiet_period(...)` after that idle, no `agent_message*`/`agent_thought*` "
            "update for the session reuses a `messageId` (of the same entity type) seen during "
            "the cancelled turn. Repeated idle snapshots, `unknown`, and new work are allowed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1085,1366-1369,1485; "
            "docs/protocol/v2/draft/cancellation.mdx:53-55"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Cancellation is never surfaced as a generic failure: after `session/cancel`, an "
            "error response to `session/prompt` is conforming only as `-32800` for a prompt "
            "cancelled before insertion (no user-message update emitted for it); and the "
            "turn-ending idle does not carry a non-`cancelled` known stop reason such as "
            "`error` or `end_turn`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:350,432,1284,1471,1491-1498; "
            "docs/protocol/v2/draft/cancellation.mdx:71; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/anyOf/4 (`cancelled` branch description)"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-204",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "On receiving `session/cancel`, the agent SHOULD stop all language model requests "
            "and all tool call invocations of the cancelled foreground work as soon as "
            "possible. Unobservable "
            "from a client-only TCK -- nothing on the wire distinguishes 'stopped as soon as "
            "possible' from 'stopped eventually', so the test "
            "records the observation and always SKIPs, never asserting on timing. INFORMATIONAL, "
            "not ADVISORY: a row that can never be judged, only "
            "ever SKIPped, belongs in the record-only tier, not the SHOULD tier."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1479; "
            "docs/protocol/v2/draft/schema.mdx:666-668"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/cancel` is a notification: the agent MUST NOT send any JSON-RPC response "
            "(result or error) for it."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/ClientNotification/properties/params/anyOf/0/anyOf/0 (CancelSessionNotification sits under ClientNotification); "
            "schema/v2/schema.unstable.json#/$defs/CancelSessionNotification; "
            "docs/protocol/v2/draft/overview.mdx:15,188-190,333"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/cancel` params are exactly `{sessionId}` (required) plus optional `_meta`; "
            "the agent MUST accept a cancel that carries only `sessionId`, and MUST accept one "
            "that additionally carries `_meta`."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/CancelSessionNotification; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1461-1469"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-207",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A custom stop reason MUST begin with `_`; an unknown non-`_` stop reason is "
            "reserved for future ACP and is non-conformant today. Applied to the cancellation "
            "assertion itself: the agent may not substitute e.g. `aborted` for `cancelled`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1245; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/anyOf/6 (`other` branch description)"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-208",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/close` on a session with foreground work in flight MUST cancel that work "
            "as if `session/cancel` had been sent (same idle `cancelled` state_update), then "
            "free resources; a prompt the close kept from being inserted is answered `-32800`. "
            "Shares its test and citation with `ACP-CLOSE-002` (the same wire evidence, bound "
            "to both ids via a second `@pytest.mark.requirement(...)` marker) -- deliberately "
            "counted twice, once under each id."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:475-481"),
    ),
    Requirement(
        id="ACP-CANCEL-209",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Cancelling a turn blocked on the agent's own pending `session/request_permission` "
            "for foreground work (not for an item in the latest `background` list; no "
            "`requires_action` needed) ends the work with an idle "
            "`stopReason: \"cancelled\"` without the client answering that request: the agent "
            "MUST stop waiting for it. The TCK leaves it unanswered and answers it `cancelled` "
            "only once the agent withdraws it with `$/cancel_request` (waiting for that answer "
            "is allowed) or the turn has ended. A turn that ends only after the TCK answers it "
            "at the deadline FAILs. SKIPPED when no foreground permission request was pending "
            "when cancel was sent. The Agent decides which requests belong to the cancelled "
            "work; the TCK treats the request it holds, pending when cancel was sent, as one "
            "of them."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:260-261,1449,1471,1477,1485; "
            "docs/protocol/v2/draft/cancellation.mdx:30,43,52-55; "
            "docs/protocol/v2/draft/tool-calls.mdx:330; "
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionOutcome; "
            "schema/v2/schema.unstable.json#/$defs/CancelledPermissionOutcome"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A `$/cancel_request` naming a request id the client never sent gets no response of "
            "any kind, and the agent keeps serving the connection: a following request is still "
            "answered."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/cancellation.mdx:34; "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-211",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A `$/cancel_request` naming a request the agent already answered (the connection's "
            "own `initialize`) gets no response, in particular no second one for that id, and "
            "the agent keeps serving the connection."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/cancellation.mdx:32,34; "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-007",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` the client withdraws with `$/cancel_request` right after sending "
            "it still gets exactly one response: a success (inserted) or an error, and `-32800` "
            "only if no user-message update was emitted for it. Other error codes are recorded, "
            "not failed: an agent may decline to cancel and send its normal response. A prompt "
            "still unanswered after `--timeout` is also covered by a `session/cancel` the TCK "
            "then sends; one unanswered even after that FAILs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/cancellation.mdx:30,32,34,36-39,71; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:350,423-424,432"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-213",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When `session/cancel` cancels work blocked on the agent's own pending "
            "`session/request_permission` (held unanswered, as in `ACP-CANCEL-209`), the agent "
            "MUST withdraw that request with `$/cancel_request` naming its id. The MUST has no "
            "deadline: the TCK accepts the withdrawal before the cancelled idle or within a "
            "short window after it (`quiet_period`, the time `run_prompt` waits before "
            "answering the held request). The Agent decides which requests belong to the "
            "cancelled work, so a request it legitimately treats as belonging to background "
            "work it does not list would be a false FAIL (a narrow risk). Same SKIPs as "
            "`ACP-CANCEL-209`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1477; "
            "docs/protocol/v2/draft/cancellation.mdx:52,75; "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-214",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` held (still unanswered) when `session/cancel` is sent is covered "
            "by the cancel: it is answered `-32800`, and no user-message update for a new "
            "message follows within `quiet_period(...)`. A held prompt left unanswered, or "
            "answered with another error, FAILs; so does a success arriving after the race "
            "window (inserted after the cancel). A success within it SKIPs (the agent may have "
            "inserted it just before reading the cancel), as does a prompt answered, or shown "
            "inserted by its user message, before the cancel. Uses the `ACP-PROMPT-209` "
            "scenario."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:423,1471; "
            "schema/v2/schema.unstable.json#/$defs/CancelSessionNotification"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-215",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After a landed `session/cancel` followed at once by a `session/prompt` B that the "
            "agent accepts (the `ACP-CANCEL-216` scenario), B's turn does not end before the "
            "cancelled idle: no `idle` for the session with a stop reason other than "
            "`cancelled` (or none) arrives between B's write and the first `idle` with "
            "`stopReason: \"cancelled\"`. With no cancelled idle at all, B's turn ending after "
            "the first prompt's own non-`cancelled` idle FAILs too. Messages and states between "
            "B's insertion and the cancelled idle are not judged: B may be inserted and "
            "acknowledged before it, and the cancelled work's pending updates may still come. "
            "SKIPPED when the cancel did not land (as for `ACP-CANCEL-216`) or B was not "
            "accepted."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1451,1487; "
            "docs/protocol/v2/draft/cancellation.mdx:53-55; "
            "docs/protocol/v2/draft/schema.mdx:674-678"
        ),
    ),
    Requirement(
        id="ACP-CANCEL-216",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/prompt` B written right after `session/cancel` (the two back to back, "
            "while the first prompt's work is `running`/`requires_action`) is neither cancelled "
            "by that cancel nor rejected because cancellation is in progress: B is answered "
            "with a success (its `messageId` receipt; `ACP-PROMPT-201` judges its shape), "
            "possibly held until after the cancelled idle. `-32800` or any other error FAILs, "
            "as does B left unanswered for `--timeout` after the cancelled idle. B unanswered "
            "with no cancelled idle SKIPs (it may still be held while cancellation runs). "
            "SKIPPED when the cancel did not land, by `ACP-CANCEL-001`'s race window; a "
            "cancelled idle after the cancel shows it landed. When the cancelled idle was read "
            "before B was written, only the \"not cancelled by it\" half is exercised, not "
            "\"in progress\"; the test records this."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1451,1471,1487; "
            "docs/rfds/v2/prompt.mdx:375 (Preview RFD)"
        ),
    ),
    Requirement(
        id="ACP-INFO-CANCEL-201",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Record (never assert) the agent's behaviour on `session/cancel` for an active "
            "session with no foreground work (no additional idle update is required) and for a "
            "session that is not active, one closed on this connection and one never created "
            "(the agent ignores it). Nothing beyond `ACP-CANCEL-205`'s no-response rule is "
            "assertable."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1455,1489; "
            "docs/protocol/v2/draft/cancellation.mdx:55-56; "
            "docs/protocol/v2/draft/session-setup.mdx:52"
        ),
    ),
    Requirement(
        id="ACP-TRANSPORT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every line the agent writes to stdout parses as JSON and is a single JSON-RPC "
            "2.0 message object; a JSON array (empty or not) is non-conformant, since ACP "
            "does not use batches."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/transports.mdx:20,23,67; "
            "schema/v2/schema.unstable.json#/anyOf (Agent/Client/ProtocolLevel/Proxy envelopes, "
            "all `type: object`)"
        ),
    ),
    Requirement(
        id="ACP-TRANSPORT-002",
        tier=Tier.MANDATORY,
        capability=None,
        text="The agent's stdout is valid UTF-8.",
        citation=_cite("docs/protocol/v2/draft/transports.mdx:6"),
    ),
    Requirement(
        id="ACP-TRANSPORT-203",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Messages are newline-delimited and MUST NOT contain embedded newlines."
        ),
        citation=_cite("docs/protocol/v2/draft/transports.mdx:21"),
    ),
    Requirement(
        id="ACP-JSONRPC-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A response's `id` echoes the request `id` exactly (integer and string ids), "
            "whether it is a result or an error."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:17-19,339 (JSON-RPC envelope fields, including `id`, follow the base JSON-RPC 2.0 spec, where id-echo is itself normative); "
            "schema/v2/schema.unstable.json#/$defs/AgentResponse (Result/Error, both required id)"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A response carries exactly one of `result`/`error`, and an `id` that is a string "
            "or an integer; only an error response may carry `id: null` (when the request id "
            "could not be determined). An error object has an integer `code` and a string "
            "`message`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:17-19,331-332; "
            "docs/protocol/v2/draft/error.mdx:6-10; "
            "schema/v2/schema.unstable.json#/$defs/AgentResponse (disjoint Result/Error branches; "
            "only the Error branch's `id` allows null); "
            "schema/v2/schema.unstable.json#/$defs/RequestId"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-003",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Notifications never receive a response, success or error. Probed with `session/cancel` "
            "(no prompt in flight), or `_tck/notify` for an agent without `capabilities.session`, "
            "and with `mcp/message` notifications (the unstable MCP-over-ACP envelope, "
            "well-formed and malformed; the rule binds every agent, so the probe is not gated "
            "on `capabilities.session.mcp.acp`). The `mcp/message` probes break client rules "
            "on purpose: the envelope is sent only for an active request on a declared `acp` "
            "MCP server, to an agent that advertised `acp`, and `requestId` and `method` are "
            "required; the spec defines the agent's answer to exactly these inputs (no "
            "reply). An agent that exits instead of replying sent no reply (`ACP-EXT-002` "
            "judges a crash on `mcp/message`). Messages the agent "
            "itself initiates (they carry `method`) are not responses."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:12,333; "
            "schema/v2/schema.unstable.json#/$defs/MessageMcpNotification"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-004",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A request for a method the agent does not recognize -- probed with an unknown "
            "`_`-prefixed custom method -- is answered with `-32601` (Method not found). "
            "Replying at all is `ACP-EXT-001`'s concern; an agent that never replies SKIPs "
            "here rather than failing both rows."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:205-216; "
            "docs/protocol/v2/draft/error.mdx:44"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-202",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every request the agent sends to the client has an `id` that is a string or an "
            "integer, never `null`, and the agent does not reuse an `id` while an earlier "
            "request with it is still awaiting the client's response. Passive: judged on "
            "the requests the agent sends during a prompt turn, and SKIPs when it sends none "
            "(or, for the reuse half, never has two requests pending at once)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:17-22; "
            "schema/v2/schema.unstable.json#/$defs/RequestId; "
            "schema/v2/schema.unstable.json#/$defs/AgentRequest"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-203",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A message that has a `method` and an `id` of `null` is not a notification: the "
            "agent answers it with exactly one error, `-32600` (Invalid request), whose `id` "
            "is `null`. Silence, a result, a second reply or another code FAILs. Probed with "
            "`_tck/null_id`. ADVISORY: the receiver clause carries no RFC-2119 keyword (only "
            "the sender's `MUST` that request ids are never `null` does). The probe "
            "deliberately breaks that client rule, because the spec defines the receiver's "
            "answer to exactly this message."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:20; "
            "docs/protocol/v2/draft/overview.mdx:17-19; "
            "docs/protocol/v2/draft/error.mdx:29; "
            "schema/v2/schema.unstable.json#/$defs/RequestId"
        ),
    ),
    Requirement(
        id="ACP-JSONRPC-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After an erroneous request -- including a rejected JSON array -- the "
            "connection remains usable."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:327-333; "
            "docs/protocol/v2/draft/extensibility.mdx:205-216"
        ),
    ),
    Requirement(
        id="ACP-BATCH-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Any JSON array the agent receives on stdin -- empty, request-only, "
            "notification-only, containing non-object elements, or mixing call- and "
            "response-shaped elements -- is rejected with exactly one Invalid request "
            "(`-32600`) error object whose `id` is `null`; no element is processed (no "
            "response carries an element's `id`). ADVISORY: the receiver clause carries no "
            "RFC-2119 keyword (only the sender's does). An agent that answers with an array "
            "also fails `ACP-TRANSPORT-001` (MANDATORY)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/transports.mdx:65-67; "
            "docs/protocol/v2/draft/overview.mdx:24"
        ),
    ),
    Requirement(
        id="ACP-SESSION-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/new` is accepted whether `mcpServers` is omitted entirely or sent as `[]` "
            "-- the two forms are equivalent in v2 (unlike v1, where the field was required-"
            "even-if-empty)."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/mcpServers; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/required"
        ),
    ),
    Requirement(
        id="ACP-SESSION-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/new` with a relative `cwd` is rejected with an error, not answered with a "
            "result (\"Agents reject a request with a relative `cwd`\"). The code is judged "
            "separately (`ACP-SESSION-209`). The probe breaks the client rule that `cwd` be "
            "absolute on purpose, because the spec defines the agent's answer to exactly that "
            "input."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:616; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/cwd"
        ),
    ),
    Requirement(
        id="ACP-SESSION-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `session/new` with a relative `cwd` (`ACP-SESSION-204`'s probe) "
            "uses `-32602` (Invalid params). The sentence naming the code carries no RFC "
            "keyword (the MUST binds the client's path), so the code is ADVISORY while the "
            "rejection itself is not. SKIPs when the probe was not rejected "
            "(`ACP-SESSION-204`'s concern). An agent that accepts the relative `cwd` FAILs "
            "`ACP-SESSION-204` and is not judged here."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:616; docs/protocol/v2/draft/error.mdx:50"
        ),
    ),
    Requirement(
        id="ACP-SESSION-210",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When the last `state_update` for a new session that arrives before its "
            "`session/new` response reports a state other than `idle` (`running`, "
            "`requires_action` or `unknown`), the agent sends a `state_update` for that session "
            "after the response: an agent whose new session is not `idle` MUST send the "
            "session's `state_update` after the response (a client may drop notifications for "
            "a session it does not know yet). SKIPPED when no such pre-response `state_update` "
            "arrived: a session that is not idle but never says so before the response cannot "
            "be detected, and an agent that reports non-idle only after the response is "
            "conforming."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:105; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1335; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-SESSION-206",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Before its `session/new` response, the agent sends no session-scoped request "
            "(for example a permission request or an elicitation) naming the new session -- "
            "the client cannot yet show it for that session. SHOULD NOT. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:105"),
    ),
    Requirement(
        id="ACP-SESSION-207",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Before its `session/new` response, the agent sends no `config_option_update` or "
            "`available_commands_update` for the new session: initial state belongs in the "
            "response. SHOULD. `state_update` is explicitly allowed before the response and "
            "is not judged. The test is gated on `capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:100-101,105"),
    ),
    Requirement(
        id="ACP-SESSION-208",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When the latest `config_option_update`/`available_commands_update` for the new "
            "session that arrives before the `session/new` response carries a non-empty list, "
            "the response carries the corresponding list (`configOptions`/`availableCommands`), "
            "non-empty: a setup response replaces the lists the client holds, so an agent whose "
            "session has options or commands MUST include them. The premise \"the session has "
            "them\" is inferred from that notification; a response arriving with no such "
            "notification before it is recorded, not judged (vacuous)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:110,138,140; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-RESUME-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/resume` (no `replayFrom`) of a session obtained via the harness's "
            "three-route strategy (create, create-then-close, then a `session/list` entry created in "
            "the TCK's own `cwd`) succeeds with a schema-valid object result. `-32601` FAILs "
            "(`session/resume` is part of the baseline once `capabilities.session` is "
            "advertised); any other error from all three routes SKIPs -- no route is "
            "spec-guaranteed to work."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:146-147; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionRequest; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-RESUME-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "With `replayFrom: {\"type\": \"start\"}`, replayed conversation history arrives "
            "before the `session/resume` response: no replayed-history update (`user_message`/"
            "`agent_message`/`agent_thought` or their `_chunk` forms) for the resumed session "
            "arrives within a quiet period after it. Other kinds -- the current-state snapshot "
            "repeated, `available_commands_update`, `session_info_update`, "
            "`config_option_update`, `usage_update`, live `notice`s -- may legitimately follow "
            "and are not judged. Zero replayed updates is conforming (R5's retention escape "
            "hatch) and is recorded, never FAILed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:140,214-216,232-238,343-345,425-428; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:665-675,717-720,1325,1366-1369; "
            "docs/protocol/v2/draft/session-list.mdx:206-207"
        ),
    ),
    Requirement(
        id="ACP-RESUME-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "With `replayFrom` omitted, and again with an explicit `null`, no "
            "conversation-history `session/update` for the resumed session arrives before the "
            "response. Vacuous -- and recorded, never FAILed on that account -- for an agent "
            "that retains no history to replay. Live traffic for other (child) sessions is not "
            "judged (with no replay every child update is current, `subagents.mdx:466`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:181-186 (the current-state snapshot is live sync, not history); "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionRequest/properties/replayFrom; "
            "docs/protocol/v2/draft/subagents.mdx:466; "
            "docs/rfds/subagents.mdx:1044-1049 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-RESUME-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A retained user message inserted by `session/prompt` replays, if it replays at all, "
            "with the same `messageId` that prompt's response returned. Judged for the resumed "
            "session only: a child session's own `user_message` is not that message. A narrow, conditional "
            "trigger: absence of the message from replay is conforming (R5) and SKIPs this "
            "check rather than FAILing it."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:289-294; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:405; "
            "schema/v2/schema.unstable.json#/$defs/PromptResponse/properties/messageId"
        ),
    ),
    Requirement(
        id="ACP-RESUME-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "During replay, a chunk update for the resumed session -- `user_message_chunk`, "
            "`agent_message_chunk`, `agent_thought_chunk`, `session_message_chunk`, "
            "`tool_call_content_chunk`, `terminal_output_chunk` or `compaction_summary_chunk` -- "
            "is preceded by a matching whole-entity update for its id: the `user_message`, "
            "`agent_message`, `agent_thought` or `session_message` with a `content` array, a "
            "`tool_call_update` with `content`, a `terminal_update` with an `output` object or a "
            "`compaction_update` with a `summary` array. It is `[]` (`{\"data\": \"\"}` for output) "
            "when chunks rebuild the entity from its beginning, or full content the chunks then "
            "append to (a client cannot tell the two apart). The replay window ends at "
            "`replay_complete`: a chunk after it is a live append to a replayed entity and is not "
            "judged; with no `replay_complete` (`ACP-RESUME-218` judges that) every chunk before "
            "the response is. Vacuous -- recorded, never FAILed -- for an agent whose replay uses "
            "only whole-entity updates. A child session keeps its own window and is not judged here."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:302-320; "
            "docs/protocol/v2/draft/subagents.mdx:467-469,486"
        ),
    ),
    Requirement(
        id="ACP-RESUME-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every successful `session/resume` -- with `replayFrom` omitted or "
            "`{\"type\": \"start\"}` -- is preceded by a current-state `state_update` for the "
            "resumed session, sent after every replayed history update and before the response."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:37-38,343-345,425-430; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1337-1343; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-RESUME-207",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/resume` with a cursor type the agent does not support (the schema-valid "
            "custom `{\"type\": \"_tck_unsupported_cursor\"}`) is rejected with `-32602`. A "
            "success -- silently substituting another cursor or resuming without replay -- "
            "FAILs, as does any other error code."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:218-222; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionRequest/properties/replayFrom; "
            "schema/v2/schema.unstable.json#/$defs/ReplayFrom/anyOf/1"
        ),
    ),
    Requirement(
        id="ACP-RESUME-208",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/resume` with a malformed `replayFrom` (a bare `\"start\"` string, `{}`, "
            "or `{\"type\": 5}`) is rejected with `-32602`. `null` is not malformed -- it means "
            "omitted -- and is not probed here."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:221-222; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionRequest/properties/replayFrom"
        ),
    ),
    Requirement(
        id="ACP-RESUME-209",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `session/update` the agent sends during a `session/resume` exchange with "
            "`replayFrom: {\"type\": \"start\"}` (replay plus the state snapshot) validates "
            "against the v2 schema and carries the resumed `sessionId` or that of a child "
            "session announced earlier in that same exchange by a `subagent_update` (on the "
            "draft subagents doc's rules that the announcement rule applies again on every "
            "resume and that replayed child updates keep their original `sessionId`, a child's "
            "`subagent_update` first). An update for a session not "
            "announced within the exchange FAILs, even if an earlier turn announced it."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:214-216,228,289-291; "
            "docs/protocol/v2/draft/subagents.mdx:147,149,473,486,488; "
            "docs/rfds/subagents.mdx:959-969,1031-1039 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/UpdateSessionNotification"
        ),
    ),
    Requirement(
        id="ACP-RESUME-210",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A successful `session/resume` of a session carries each list -- `configOptions`, "
            "`availableCommands` -- that the same session's own `session/new` response carried "
            "non-empty, and non-empty: a setup response replaces the lists the client holds, so "
            "an agent whose session has options or commands MUST include them. The session is "
            "resumed on the connection that created it. SKIPs when `session/new` carried "
            "neither list, or when that resume errors (`ACP-RESUME-216` judges the error). The "
            "premise \"the session still has them\" is inferred from `session/new`: an agent "
            "whose session legitimately lost every option in between answers the same way."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:110,138,355-357; "
            "docs/protocol/v2/draft/slash-commands.mdx:12; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-RESUME-212",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "With `replayFrom: {\"type\": \"start\"}` on a session whose last turn reached idle, "
            "no earlier `state_update` with `state` `running` or `requires_action` precedes the "
            "current-state snapshot (the last `state_update` before the response): replay "
            "carries no historical `state_update` as current activity. The snapshot itself may "
            "report any state, and a replayed historical `idle` cannot be told from the idle "
            "snapshot's optional stop reason, so neither is judged."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:234,434; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1366-1369"
        ),
    ),
    Requirement(
        id="ACP-RESUME-213",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every item in the `background` list of a resume's current-state snapshot (a "
            "`terminal`, `tool_call` or `subagent` item) is announced before that snapshot, "
            "within the resume exchange, by a `terminal_update` with its `terminalId`, a "
            "`tool_call_update` with its `toolCallId` or a `subagent_update` with its "
            "`sessionId`. Checked with `replayFrom` omitted, where nothing is replayed, so every "
            "listed item needs its own update. SKIPs when the snapshot lists no such item, "
            "which is the norm for an agent with no live background work, rather than passing "
            "vacuously. Items of other (custom) types are not judged."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:432; "
            "schema/v2/schema.unstable.json#/$defs/BackgroundWork"
        ),
    ),
    Requirement(
        id="ACP-RESUME-214",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A successful `session/resume` -- with `replayFrom` omitted or `{\"type\": "
            "\"start\"}` -- is preceded by a `session_info_update` for the resumed session, sent "
            "after every replayed history update, so the client can synchronize current session "
            "info. SHOULD. The test is gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:444-447; "
            "schema/v2/schema.unstable.json#/$defs/SessionInfoUpdate"
        ),
    ),
    Requirement(
        id="ACP-RESUME-216",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/resume` of a session this connection created and has not closed succeeds: "
            "the session is active, agents SHOULD NOT discard an active session, and resuming "
            "it again just synchronizes it. SHOULD. Any error FAILs here, where `ACP-RESUME-001` "
            "SKIPs on one. The test is gated on `capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:50,55"),
    ),
    Requirement(
        id="ACP-RESUME-217",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When the agent reported a `background` array for a session on the connection the test "
            "resumes it on, before the resume (`[]` counts), the resume's current-state "
            "snapshot carries an array too, not an omitted or `null` one: the snapshot carries "
            "the list like any other, and an agent that reports background work MUST include "
            "it on every `state_update`. Checked with `replayFrom` omitted, after a turn on the "
            "session on that connection. SKIPs when no list was reported before the resume, or the resume sent no "
            "snapshot (`ACP-RESUME-206` judges that)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:432; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:218; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/background"
        ),
    ),
    Requirement(
        id="ACP-RESUME-218",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/resume` with `replayFrom: {\"type\": \"start\"}` sends exactly one "
            "`replay_complete` update on the resumed session before its response, after the last "
            "replayed update: none, or a second one, FAILs, as does a replayed message update "
            "(`user_message`/`agent_message`/`agent_thought` or their `_chunk` forms) after it. "
            "Checked on a session that has not been prompted yet (an empty replay, where it is "
            "required too and is the first `session/update` the agent sends for the session "
            "after the request: any other update before it FAILs) and again after a turn that "
            "reached idle, so no foreground work is left that a replay could split at a cut "
            "point. Each request follows a quiet period, so traffic still in flight from the "
            "session's creation or turn is not counted. A child session's own "
            "`replay_complete` is not judged here."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:216,343-345,378-379; "
            "schema/v2/schema.unstable.json#/$defs/ReplayComplete"
        ),
    ),
    Requirement(
        id="ACP-RESUME-219",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "No `replay_complete` update arrives for a session created by `session/new`, or for a "
            "`session/resume` whose `replayFrom` is omitted or an explicit `null`: before the "
            "response, or within a quiet period after it. The `session/resume`s run after a turn "
            "that reached idle."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:361,380; "
            "schema/v2/schema.unstable.json#/$defs/ReplayComplete"
        ),
    ),
    Requirement(
        id="ACP-RESUME-220",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every update for the resumed session between a replay resume's request and its "
            "`replay_complete` is replayed history, so none of `state_update` (the current-state "
            "synchronization, never replayed), `notice`, `prompt_suggestions_update`, "
            "`session_info_update`, `usage_update`, `config_option_update` or "
            "`available_commands_update` arrives before it: the agent holds them until after it. "
            "Checked after a turn that reached idle and a quiet period, so traffic in flight "
            "from the turn is not counted. SKIPs when no `replay_complete` was observed "
            "(`ACP-RESUME-218` judges that). The docs state two rules for the last four kinds "
            "that a client cannot tell apart: `session-setup.mdx:235` says their historical "
            "updates SHOULD NOT be replayed, and `session-setup.mdx:383` says every update "
            "before `replay_complete` MUST be replayed history and names "
            "`available_commands_update` and `config_option_update` among those held back. The "
            "row judges the MUST, since an update of those kinds before `replay_complete` is "
            "either a replayed one (the SHOULD NOT) or a current one, and both break it."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:232-238,343-345,383,385"
        ),
    ),
    Requirement(
        id="ACP-RESUME-221",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `session/resume` whose `replayFrom` cursor the agent rejects with `-32602` -- the "
            "unsupported custom cursor and the malformed values of `ACP-RESUME-207`/`208` -- "
            "replays nothing and sends no `replay_complete` before the error response. Probed "
            "on a session with a completed prompt turn, after a quiet period; \"replays "
            "nothing\" is judged as no message update or chunk (user, agent or thought) for the "
            "session before the error. A probe the agent does not reject with `-32602` is not "
            "judged here (`ACP-RESUME-207`/`208` do); SKIPs when none was."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:381,407; "
            "schema/v2/schema.unstable.json#/$defs/ReplayComplete"
        ),
    ),
    Requirement(
        id="ACP-RESUME-222",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Agent requests (`session/request_permission`, `elicitation/create`, ...) for the "
            "resumed session are not history, so they SHOULD wait until after `replay_complete`: "
            "none arrives between a replay resume's request and its `replay_complete`. The same "
            "holds for a request naming a child session the exchange announced (by a "
            "`subagent_update`): it SHOULD wait for that child's own `replay_complete`. Passive, "
            "in the exchange of `ACP-RESUME-220`, after a turn of the `--subagent-prompt` text "
            "when given; SKIPs when the agent sent no such request, or no `replay_complete` was "
            "observed for its session. The test is gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:389,416; "
            "docs/protocol/v2/draft/subagents.mdx:492"
        ),
    ),
    Requirement(
        id="ACP-RESUME-223",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "In a `session/resume` with `replayFrom: {\"type\": \"start\"}`, every child session "
            "announced between the request and the response (by a `subagent_update` on the resumed "
            "session or on a child announced earlier in the exchange) gets exactly one "
            "`replay_complete` update on its own `sessionId` before the response, after that "
            "announcement, and no update of a kind that is not replayed history precedes it "
            "(`state_update`, `notice`, `prompt_suggestions_update`, `session_info_update`, "
            "`usage_update`, `config_option_update`, `available_commands_update`): each session "
            "has its own `replay_complete`, a child with no replayed history gets one too, and "
            "the agent holds a child's live updates until after the child's `replay_complete` "
            "(a child's `state_update` is never replayed). None or a second one FAILs. A child's `replay_complete` before its announcement is not "
            "counted (an update for a child not yet announced in the exchange is "
            "`ACP-RESUME-209`'s), and the resumed session's own is `ACP-RESUME-218`'s. Checked "
            "after a turn on the session (the `--subagent-prompt` text when given), from the "
            "agent's first message naming the resumed session: ongoing work continues across a "
            "resume on the same connection, so earlier child traffic may have been sent before "
            "the agent read the request. SKIPs when no child was announced in the exchange."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:55,413-419; "
            "docs/protocol/v2/draft/subagents.mdx:467-469,490; "
            "docs/rfds/subagents.mdx:1250-1254 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/ReplayComplete"
        ),
    ),
    Requirement(
        id="ACP-RESUME-224",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Each `subagent` item in the `background` list of the current-state snapshot (the last "
            "`state_update` for the resumed session before the response) of a `session/resume` "
            "with `replayFrom: {\"type\": \"start\"}` is preceded by a current `subagent_update` "
            "for that child on the resumed session, sent after the resumed session's "
            "`replay_complete` and before the snapshot: a replayed `subagent_update` never "
            "delivers a child's current capabilities or state, so one before `replay_complete` "
            "does not count. The draft docs state it as a MUST (the Completed RFD states it without "
            "a keyword; the docs govern). The fields the update carries are not judged. Checked "
            "after a turn on the session (the `--subagent-prompt` text when given). SKIPs when the snapshot lists no `subagent` item, or "
            "no `replay_complete` was observed (`ACP-RESUME-218` judges that)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:432; "
            "docs/protocol/v2/draft/subagents.mdx:474; "
            "docs/rfds/subagents.mdx:1256-1263 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/BackgroundWork"
        ),
    ),
    Requirement(
        id="ACP-RESUME-225",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After a `session/resume` with `replayFrom` omitted, every `session/update` and agent "
            "request whose `params.sessionId` is a child's follows a `subagent_update` announcing "
            "that child, made since the resume on the resumed session or on a child already "
            "announced since then (ancestors first, parent before child): the announcement rule "
            "applies again on every resume, and without a replay every child update is current. "
            "An announcement from before the resume does not count. Only `params.sessionId` is "
            "judged (a child named elsewhere, such as in content, is not). Judged from the "
            "agent's first message naming the resumed session, or the response if that comes "
            "first (ongoing work continues across a resume on the same connection, so earlier "
            "child traffic may have been sent before the agent read the request), through a "
            "quiet period after the response, after a turn on the session (the "
            "`--subagent-prompt` text when given), for every session ID announced as a child on "
            "the connection. SKIPs when no such traffic arrived."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:70,466,473; "
            "docs/protocol/v2/draft/session-setup.mdx:55"
        ),
    ),
    Requirement(
        id="ACP-RESUME-226",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Replayed child updates MUST keep their known parent and their order within each "
            "session, judged against what the same connection saw before the resume, after a "
            "turn on the session (the `--subagent-prompt` text when given) and a quiet period. "
            "In a `session/resume` with `replayFrom: {\"type\": \"start\"}`, a replayed "
            "`subagent_update` (one on a session before that session's own `replay_complete`, "
            "on the resumed session or a child announced earlier in the exchange) for a child "
            "announced before the resume FAILs when it is sent on a session other than that "
            "child's parent then. For each such child, its updates before its own "
            "`replay_complete` are compared by entity (`messageId` per message type, "
            "`toolCallId`, `terminalId`, `compactionId`): when one entity's traffic ended before "
            "another's began before the resume, the replay sending the later one first FAILs. "
            "Only entities replayed under the IDs they had are compared (preserving other "
            "entity IDs is a SHOULD), and a session with no `replay_complete` in the exchange is "
            "not judged (`ACP-RESUME-218`/`-223` judge that). The original `sessionId` and the "
            "announcement before a child's other updates are `ACP-RESUME-209`'s. Judged from "
            "the agent's first message naming the resumed session (earlier traffic counts as "
            "before the resume). SKIPs when the exchange replays nothing of a child announced "
            "before the resume (replaying child history is a SHOULD)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:467-469,484,486; "
            "docs/protocol/v2/draft/session-setup.mdx:55,296"
        ),
    ),
    Requirement(
        id="ACP-LIST-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/list` with `params: {}` succeeds; the result's `sessions` field is "
            "present as an array, and the response validates against the v2 schema."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:10,78,113; "
            "schema/v2/schema.unstable.json#/$defs/ListSessionsResponse"
        ),
    ),
    Requirement(
        id="ACP-LIST-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/list` filtered by a `cwd` no session plausibly uses returns "
            "`sessions: []` -- never `null`, never an error."
        ),
        citation=_cite("docs/protocol/v2/draft/session-list.mdx:150"),
    ),
    Requirement(
        id="ACP-LIST-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When `session/list` is filtered by a real `cwd`, every returned `SessionInfo.cwd` "
            "names that same directory. Agents MAY normalize paths when comparing, so equality is "
            "judged after path normalization (for example a trailing separator). A session whose "
            "`cwd` is a subdirectory of the filter is never returned. A per-entry check only; the "
            "reverse direction -- that a session at that `cwd` is returned at all -- is not "
            "asserted, since no upstream statement guarantees a freshly created session appears "
            "in `session/list`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:65-71; "
            "schema/v2/schema.unstable.json#/$defs/ListSessionsRequest/properties/cwd"
        ),
    ),
    Requirement(
        id="ACP-LIST-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text="Every returned `SessionInfo.cwd` is an absolute path.",
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:120-122; "
            "docs/protocol/v2/draft/overview.mdx:324"
        ),
    ),
    Requirement(
        id="ACP-LIST-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/list` with a relative `cwd` filter is rejected with an error, not answered "
            "with a result (\"Agents reject a relative path\"; declarative, no RFC keyword). The "
            "code is judged separately (`ACP-LIST-207`). The probe breaks the client rule that "
            "the filter be absolute on purpose, because the spec defines the agent's answer to "
            "exactly that input."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:66-67; "
            "docs/protocol/v2/draft/error.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/ListSessionsRequest/properties/cwd"
        ),
    ),
    Requirement(
        id="ACP-LIST-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/list` with a `cursor` the agent never issued is rejected with `-32602` (a "
            "MUST that names the code). A success, or another error code, FAILs. The probe is a "
            "fabricated `_tck`-prefixed token, never the empty string, which is a valid cursor. "
            "Cursors are opaque, but a token the agent never issued is invalid under every "
            "encoding."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:159; "
            "docs/protocol/v2/draft/error.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/ListSessionsRequest/properties/cursor"
        ),
    ),
    Requirement(
        id="ACP-LIST-004",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/list` never returns a child session an Agent announced with "
            "`subagent_update`: a Client learns of children from `subagent_update`, not from the "
            "list. Judged on the subagents connection (see `ACP-SUBAGENT-001`), after its turn "
            "and quiet period and before the child probes of `ACP-SUBAGENT-018`: the TCK lists "
            "with `params: {}` and follows `nextCursor` for at most ten pages, and every "
            "announced child is looked for in the result. SKIPs when the agent announced no "
            "child or the list did not answer with a `sessions` array (`ACP-LIST-001`'s "
            "finding). Shared id with v1."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:6; "
            "docs/protocol/v2/draft/subagents.mdx:385; "
            "docs/rfds/subagents.mdx:1095-1097 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-LIST-005",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.additionalDirectories",
        text=(
            "Every entry of `additionalDirectories` in the `SessionInfo` objects `session/list` "
            "returns is an absolute path: the field reports the session's additional workspace "
            "roots, and each path MUST be absolute. Checked with a new session created with an "
            "absolute additional directory, then `session/list` filtered by its `cwd`, following "
            "`nextCursor` for at most ten pages. SKIPs when the session cannot be created or "
            "listed (`ACP-ADDDIRS-001`, `ACP-LIST-001`), or when no listed session reports the "
            "field (an agent MAY omit it). Shared id with v1."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/SessionInfo/properties/additionalDirectories; "
            "docs/protocol/v2/draft/session-list.mdx:123-129; "
            "docs/protocol/v2/draft/overview.mdx:324"
        ),
    ),
    Requirement(
        id="ACP-LIST-207",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `session/list` with a relative `cwd` filter (`ACP-LIST-205`'s "
            "probe) uses `-32602` (Invalid params). The sentence naming the code carries no RFC "
            "keyword, so the code is ADVISORY while the rejection itself is not. SKIPs when the "
            "probe was not rejected (`ACP-LIST-205`'s concern). An agent that accepts the "
            "relative filter FAILs `ACP-LIST-205` and is not judged here."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:66-67; docs/protocol/v2/draft/error.mdx:50"
        ),
    ),
    Requirement(
        id="ACP-LIST-208",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD send a `session_info_update` on each connection where a session is "
            "active whenever its metadata changes, including changes a client requests: after a "
            "successful `session/set_title` of a session just created on the requesting "
            "connection, a `session_info_update` for that session whose `title` is the one the "
            "response reports arrives before the response or within the quiet drain after it. "
            "Only the requesting connection is judged, and not whether the update precedes the "
            "response (`ACP-LIST-209`). SKIPs without `session.title`, or when `session/set_title` does not "
            "succeed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:122; "
            "docs/protocol/v2/draft/session-list.mdx:164-167; "
            "docs/protocol/v2/draft/initialization.mdx:354-359; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse"
        ),
    ),
    Requirement(
        id="ACP-LIST-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The `session_info_update` that duplicates a `session/set_title` change arrives "
            "before that request's response: the same response and notification ordering as "
            "`config_option_update` (`ACP-CONFIG-212`), which `session-list.mdx` says applies to "
            "metadata changes. Judged only when an update carrying the response's `title` is "
            "observed on the requesting connection for a session just created on it (a later "
            "update with another title may be a legitimate subsequent change); FAILs when every "
            "such update arrives after the response. SKIPs without `session.title`, when "
            "`session/set_title` does not succeed, or when no such update arrives "
            "(`ACP-LIST-208` judges that one does)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:165-167; "
            "docs/protocol/v2/draft/session-config-options.mdx:395-397; "
            "docs/protocol/v2/draft/initialization.mdx:354-359; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse"
        ),
    ),
    Requirement(
        id="ACP-LIST-210",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/list` returns the sessions with the most recent activity first: across the "
            "`params: {}` result (following `nextCursor` for at most ten pages), no entry with an "
            "`updatedAt` is preceded by an entry whose `updatedAt` is strictly older. The "
            "timestamps are compared as instants (RFC 3339 offsets may differ) and ties pass. "
            "Entries without a parseable `updatedAt` are not judged. SKIPs with fewer than two "
            "entries carrying one, and on a `-32000` answer. Two sessions are created first so "
            "that the list has something to order, but the test does not rely on them being "
            "listed. \"Most recent activity\" is judged through `updatedAt`, which the spec "
            "defines as the last activity."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:114,134-136; "
            "schema/v2/schema.unstable.json#/$defs/ListSessionsResponse/properties/sessions"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/close` of a live, idle session succeeds with a schema-valid empty-object "
            "result -- `session/close`'s own baseline contract, distinct from the cancellation "
            "side effect `ACP-CLOSE-002`/`ACP-CANCEL-208` covers."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:453-455,475-491; "
            "schema/v2/schema.unstable.json#/$defs/CloseSessionRequest; "
            "schema/v2/schema.unstable.json#/$defs/CloseSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/close` on a session with foreground work in flight cancels that work as "
            "if `session/cancel` had been sent -- the same idle `state_update` with "
            "`stopReason: \"cancelled\"` evidence `ACP-CANCEL-208` already checks, deliberately "
            "reused verbatim rather than gathered by a second, near-identical probe. The id is "
            "registered separately from `ACP-CANCEL-208` purely for this area's own report "
            "legibility."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:475-479; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:411,1485,1496"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When `session/close` cancels in-flight foreground work, the idle `state_update` "
            "with `stopReason: \"cancelled\"` for that session arrives before the successful "
            "`session/close` response. SKIPs when the turn did not end `cancelled` (that is "
            "`ACP-CLOSE-002`'s finding) or the close lost the race."
        ),
        citation=_cite("docs/protocol/v2/draft/session-setup.mdx:479"),
    ),
    Requirement(
        id="ACP-CLOSE-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/prompt` sent immediately before `session/close` (without awaiting its "
            "receipt) is answered with `-32800` (closing prevented insertion), with a success "
            "carrying a string `messageId` (already inserted), or with `-32002` (the agent "
            "processed the close first, so the session was no longer active when it reached the "
            "prompt) -- never another error, never left unanswered. ADVISORY rather than "
            "CAPABILITY: the outcome depends on how the agent schedules two back-to-back "
            "requests, so a failure here is reported but does not by itself fail the verdict."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:52,481; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:411; "
            "docs/protocol/v2/draft/error.mdx:56"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "When `session/close` arrives while the agent's own `session/request_permission` "
            "for that session is pending (the TCK holds it unanswered), the agent sends "
            "`$/cancel_request` naming it before its successful `session/close` response. "
            "SKIPPED when no permission request was pending when close was sent, or the close "
            "did not succeed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:477; "
            "schema/v2/schema.unstable.json#/$defs/CancelRequestNotification"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "After its successful `session/close` response, the agent sends no notification and no "
            "agent -> client request carrying that `sessionId` on the connection. "
            "Responses to earlier `session/prompt` requests are exempt. Judged for closing an "
            "idle session and for a close that cancels work mid-turn (that second run SKIPs "
            "unless the turn ended `cancelled`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:481; "
            "schema/v2/schema.unstable.json#/$defs/CloseSessionRequest"
        ),
    ),
    Requirement(
        id="ACP-CLOSE-003",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/close` is idempotent: closing a session this connection already closed, "
            "or one that does not exist, succeeds with the same empty result. SHOULD. A "
            "`-32002` answer is the behavior clients are told to tolerate as success, but the "
            "agent SHOULD still return the empty result, so it is an ADVISORY FAIL. The test is "
            "gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:493-496; "
            "docs/protocol/v2/draft/error.mdx:58"
        ),
    ),
    Requirement(
        id="ACP-TITLE-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.title",
        text=(
            "`session/set_title` for a `sessionId` the agent never issued gets error `-32002` "
            "with `data.sessionId` set to the requested id, not a silent create-and-succeed. The "
            "request carries a valid title, so title validation cannot answer first. "
            "`data.sessionId` is asserted on the MUST that covers every unknown session "
            "(`docs/protocol/v2/draft/error.mdx:56`); the titles page names only the code and "
            "defers to it (`docs/protocol/v2/draft/session-titles.mdx:109`), so the row is "
            "CAPABILITY on the method's own gate. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:109; "
            "docs/protocol/v2/draft/error.mdx:56,60; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest"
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
            "the row is ADVISORY. Only callable when `capabilities.session.title` is "
            "advertised; the test is gated on it. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:110; "
            "docs/protocol/v2/draft/error.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest"
        ),
    ),
    Requirement(
        id="ACP-TITLE-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.title",
        text=(
            "`session/set_title` on a session that exists but is not active on the connection "
            "(created, then closed, and still returned by `session/list`) is not answered with "
            "`-32002`. Success or any other error is accepted, because the agent MAY refuse a "
            "session it cannot safely update. The sentence has no RFC 2119 keyword; it is "
            "CAPABILITY because the page defines the method as working on a session found "
            "through `session/list` that is not active, so `-32002` for one breaks the contract "
            "of an agent that advertises `capabilities.session.title`. SKIPs when the close "
            "fails, or when the closed session is not listed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:75-77,111; "
            "docs/protocol/v2/draft/error.mdx:60"
        ),
    ),
    Requirement(
        id="ACP-TITLE-004",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.title",
        text=(
            "`session/set_title` with a valid title on a session created on this connection "
            "either fails with an error (the agent MAY refuse; the test SKIPs) or succeeds with "
            "a result that validates as `SetSessionTitleResponse`: a string `title` that is not "
            "empty. The stored title may differ from the requested one (normalization is a MAY), "
            "so equality is not asserted. The sentences have no RFC 2119 keyword; the row is "
            "CAPABILITY like the other success-path contracts gated on a capability (ACP-CLOSE-001)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:6,85,97-99,105,110; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse"
        ),
    ),
    Requirement(
        id="ACP-TITLE-005",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.title",
        text=(
            "After two successful `session/set_title` calls with different titles, the "
            "session's entry in a subsequent `session/list` (all pages, filtered by its `cwd`) "
            "carries `title` equal to the stored title from the last successful response. A "
            "second rename that errors leaves the first stored title as the expected one. The "
            "sentences have no RFC 2119 keyword; the row is CAPABILITY like the other "
            "success-path contracts gated on a capability (ACP-DELETE-003). SKIPs when the "
            "first rename fails or reports no stored title, or when the session is not listed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-titles.mdx:85,117,123; "
            "docs/protocol/v2/draft/session-list.mdx:10"
        ),
    ),
    Requirement(
        id="ACP-TITLE-006",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After `session/set_title` succeeds, the agent SHOULD NOT replace the title with one "
            "it generates, and SHOULD discard one it was generating. The test sends a "
            "`session/prompt` and, at the turn's first active `state_update`, `session/set_title`. "
            "After the turn's end and a quiet drain, it FAILs if a `session_info_update` that "
            "follows the rename response carries a non-null `title` different from the stored "
            "one, or if `session/list` reports a different title. A clean run only shows that no "
            "replacement was seen. SKIPs when the turn ended before the rename could be sent, "
            "or when the rename fails (a `-32000` reply included). Only callable when "
            "`capabilities.session.title` is advertised; the test is gated on it."
        ),
        citation=_cite("docs/protocol/v2/draft/session-titles.mdx:8,115-118"),
    ),
    Requirement(
        id="ACP-TITLE-007",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/set_title` that lands mid-turn does not affect the turn: the turn still "
            "ends with an idle `state_update` whose `stopReason` is not `cancelled`. The "
            "sentence has no RFC 2119 keyword, so the row is ADVISORY. Permission requests during "
            "the turn are granted, since the rename cancels nothing. SKIPs when the turn "
            "ended before the rename response arrived, when the prompt was rejected, when the "
            "TCK had to cancel the turn itself (a permission request with no allow option), or "
            "when the rename fails (a `-32000` reply included). Only callable when "
            "`capabilities.session.title` is advertised; the test is gated on it."
        ),
        citation=_cite("docs/protocol/v2/draft/session-titles.mdx:118"),
    ),
    Requirement(
        id="ACP-TITLE-201",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/set_title` sent again with the same title right after a successful one "
            "succeeds, and its `title` equals the first response's: the method is idempotent, "
            "so a repeat has no effect beyond the first and its response reports current state. "
            "The sentences have no RFC 2119 keyword, so the row is ADVISORY. A repeat that "
            "errors, or whose `title` differs, is an ADVISORY FAIL. SKIPs when the first call "
            "fails or reports no stored title, or when the repeat succeeds without a string "
            "`title` (`ACP-TITLE-004` judges that). Only callable when "
            "`capabilities.session.title` is advertised; the test is gated on it. A `-32000` "
            "reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:273,293; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse"
        ),
    ),
    Requirement(
        id="ACP-DELETE-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.delete",
        text=(
            "`session/delete` of a session active and idle on this connection succeeds with a "
            "schema-valid empty-object result (deleting an active session closes it first). The "
            "session certainly exists, so a `-32002` answer is not the tolerated \"already gone\" "
            "case here and FAILs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-delete.mdx:35,57,78-86,95; "
            "docs/protocol/v2/draft/session-setup.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/DeleteSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-DELETE-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.delete",
        text=(
            "After a `session/delete` of a closed session, the session no longer appears in "
            "`session/list` results. A `-32002` answer to the delete counts as a successful "
            "delete (clients SHOULD treat it as one), so the listing is still judged; any other "
            "error FAILs. SKIPs when the closed session was never observed in `session/list` in "
            "the first place (nothing to compare against). session-delete.mdx:90 is a plain "
            "declarative, not an RFC keyword, but it is what `session/delete` means (mirrored by "
            "the sequence diagram), so this stays CAPABILITY."
        ),
        citation=_cite("docs/protocol/v2/draft/session-delete.mdx:27-28,90,92"),
    ),
    Requirement(
        id="ACP-DELETE-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Deleting an already-deleted or never-created `sessionId` SHOULD succeed silently, "
            "rather than erroring. A `-32002` answer is the deviation clients are told to "
            "tolerate as success, but the agent SHOULD still return the empty result, so it is "
            "an ADVISORY FAIL; any other error is worse."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-delete.mdx:91; docs/protocol/v2/draft/error.mdx:58"
        ),
    ),
    Requirement(
        id="ACP-DELETE-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.delete",
        text=(
            "`session/delete` of a session with foreground work in flight cancels that work as "
            "if `session/close` had been called: the idle `state_update` ending the turn carries "
            "`stopReason: \"cancelled\"` and arrives before the delete response. If the delete "
            "kept the prompt from being inserted, the prompt is answered `-32800`. A delete "
            "rejected without cancelling the work FAILs. SKIPs when the turn ended on its own "
            "before the delete landed (cancellation not exercised)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-delete.mdx:95; "
            "docs/protocol/v2/draft/session-setup.mdx:479,481"
        ),
    ),
    Requirement(
        id="ACP-DELETE-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.delete",
        text=(
            "After `session/delete` of a session, `session/resume` of that `sessionId` (same "
            "`cwd`) is answered with `-32002` and `data.sessionId` set to the requested id (a "
            "MUST that names the code). A `-32002` answer to the delete itself counts as a "
            "successful delete, so the resume is still judged."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-delete.mdx:92,94; "
            "docs/protocol/v2/draft/error.mdx:56,58"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "Every `SessionInfo` in a `session/list` result carries a boolean (non-null) "
            "`archived`: checked on the default view, and on the `only` view once the test's own "
            "session is archived. SKIPs when the default list is empty. Same rule as v1; "
            "`session/list` is part of the baseline here, so there is no `list` gate."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:247; "
            "schema/v2/schema.unstable.json#/$defs/SessionInfo/properties/archived"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "`session/archive` then `session/unarchive` on an existing session both succeed with "
            "schema-valid empty results. After archive the session is absent from the default "
            "`session/list` view and present under `archived: \"only\"` and `\"include\"`; after "
            "unarchive it is present in the default and `include` views and absent from `only`. "
            "SKIPs when the new session is not listed to begin with. An agent that rejects "
            "`include` or `only` FAILs, on the Draft RFD's rule that an agent advertising "
            "`archive` MUST support all three `archived` values."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:224,239-243; "
            "docs/rfds/session-archive.mdx:112 (Draft RFD); "
            "schema/v2/schema.unstable.json#/$defs/ArchiveSessionResponse; "
            "schema/v2/schema.unstable.json#/$defs/UnarchiveSessionResponse; "
            "schema/v2/schema.unstable.json#/$defs/SessionArchiveFilter"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-004",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "`session/list` with an `archived` filter value the agent does not support fails "
            "with `-32602`, rather than falling back to the default (`exclude`) view. The probe "
            "value is `_tck_unsupported`, schema-valid through the open `other` branch. A "
            "success or any other error code is a FAIL; `-32000` (authentication required) "
            "SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:245; docs/protocol/v2/draft/error.mdx:73; "
            "schema/v2/schema.unstable.json#/$defs/SessionArchiveFilter"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-005",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "Archiving an already-archived session and unarchiving a not-archived one both "
            "succeed. `session/archive` and `session/unarchive` of a never-created `sessionId` "
            "fail with `-32002` and `data.sessionId` set to the requested id, rather than "
            "succeeding silently the way `session/delete` does. Same rule as v1, which asserts "
            "only error-vs-success; the v2 docs name the code."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:253; docs/protocol/v2/draft/error.mdx:56,73; "
            "schema/v2/schema.unstable.json#/$defs/ArchiveSessionRequest; "
            "schema/v2/schema.unstable.json#/$defs/UnarchiveSessionRequest"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-006",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "After a successful `session/delete`, the deleted session appears under no "
            "`archived` filter value (`exclude`, `include`, `only`). Needs "
            "`capabilities.session.delete` as well; SKIPs without it. The session must be "
            "listed (under `include`) before the delete, else the row SKIPs. A `-32002` answer "
            "to the delete counts as success. An agent that rejects `include` or `only` FAILs, "
            "on the Draft RFD's rule that an agent advertising `archive` MUST support all three "
            "`archived` values."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:254; "
            "docs/rfds/session-archive.mdx:112 (Draft RFD)"
        ),
    ),
    Requirement(
        id="ACP-ARCHIVE-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.archive",
        text=(
            "`session/archive` of a session with foreground work in flight cancels that work as "
            "if `session/close` had been called: the idle `state_update` ending the turn carries "
            "`stopReason: \"cancelled\"` and arrives before the archive response. If the archive "
            "kept the prompt from being inserted, the prompt is answered `-32800`. An archive "
            "rejected without cancelling the work FAILs (an active session is archivable). "
            "SKIPs when the turn ended on its own before the archive landed (cancellation not "
            "exercised)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-list.mdx:249; "
            "docs/protocol/v2/draft/session-setup.mdx:479,481; "
            "schema/v2/schema.unstable.json#/$defs/ArchiveSessionRequest"
        ),
    ),
    Requirement(
        id="ACP-ADDDIRS-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.additionalDirectories",
        text="`session/new` with an absolute `additionalDirectories` entry is accepted.",
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:500-529; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/additionalDirectories"
        ),
    ),
    Requirement(
        id="ACP-ADDDIRS-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.additionalDirectories",
        text=(
            "`session/resume` with an absolute `additionalDirectories` entry (matching the "
            "session's own `cwd`) is accepted -- a new carrier statement in v2; v1 had no "
            "`session/resume`/`session/load` analogue to this rule at all."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:504,527; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionRequest/properties/additionalDirectories"
        ),
    ),
    Requirement(
        id="ACP-ADDDIRS-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.additionalDirectories",
        text=(
            "`session/new` with a relative `additionalDirectories` entry is rejected with "
            "`-32602` when the agent advertises the capability (the code is named by the "
            "spec). A success, or another error code, FAILs. The probe breaks the client rule "
            "that each entry be absolute on purpose, because the spec defines the agent's "
            "answer to exactly that input."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:525,531; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/additionalDirectories"
        ),
    ),
    Requirement(
        id="ACP-ADDDIRS-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An agent that does not advertise `session.additionalDirectories` ignores the "
            "field: `session/new` carrying an existing absolute entry is accepted. The probe "
            "deliberately breaks the client MUST to send `additionalDirectories` only when it "
            "is advertised, because the spec defines the agent's answer to exactly that input. "
            "ADVISORY: the sentence carries no RFC keyword. SKIPs without `capabilities.session` "
            "and when the capability is advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:529,531; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/additionalDirectories"
        ),
    ),
    Requirement(
        id="ACP-FORK-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An agent that advertises `session.fork` SHOULD announce a cursor with "
            "`capabilities.fork` for the end of the session each time foreground work ends (the "
            "`cursor_update` comes before the `state_update` that reports `idle`) and at the end "
            "of a replay, anchored `after` the last entity in the session. Judged over "
            "ACP-CURSOR-001's connection, on the session the TCK created: before the idle "
            "`state_update` that ends each prompt turn, and at the end of each successful "
            "full-replay `session/resume` (a cursor replayed before `replay_complete`, or before "
            "the response when there is none). The last entity is the one a message, tool call, "
            "`session_message` or compaction update reported last, in the order each entity was "
            "first reported. A window whose last entity has no ID to anchor to is not judged. A "
            "connection on which a prompt turn ended and the agent announced no `after` cursor "
            "with `capabilities.fork` at all is an ADVISORY FAIL: the SHOULD is conditioned only "
            "on `fork`, and v2 needs no client capability for cursors. SKIPs without `fork` and "
            "when no window was judged. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:122; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:985-987,1001-1004"
        ),
    ),
    Requirement(
        id="ACP-FORK-006",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "`session/fork` does not change the source session. The probe forks a session after "
            "one prompt turn, sends a prompt with text of its own to the new session and waits "
            "for its turn to end, then replays the source with `session/resume` "
            "(`replayFrom: {\"type\": \"start\"}`): the replay must not contain the fork's "
            "prompt text. The statement has no RFC 2119 keyword, but it defines what a fork is "
            "(\"creates a new session from the history of an existing one\") and an agent opts "
            "into that by advertising `fork`, so a break is a defect of the feature: CAPABILITY. "
            "Judged on the text of the replayed user messages and on every replayed line of an update "
            "for the source session. The "
            "agent need not retain a prompt, so the row SKIPs when the replay lacks the source's "
            "own prompt text (nothing to compare), when the fork, the fork's prompt turn or the "
            "resume does not succeed, and on a `-32000` reply. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:6,107; "
            "docs/protocol/v2/draft/session-setup.mdx:146,214,240-243"
        ),
    ),
    Requirement(
        id="ACP-FORK-007",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "The fork point of a `session/fork` at a cursor is fixed: forking at the cursor "
            "announced at the end of the first prompt turn copies the history up to that turn "
            "and nothing after it, also once the source session has gone on. The probe runs a "
            "second turn on the source, forks at the first turn's end cursor and replays the "
            "fork with `session/resume` (`replayFrom: {\"type\": \"start\"}`): the replay must "
            "not contain the second prompt's text. The statements have no RFC 2119 keyword, but "
            "they define the fork point and the agent opts into them by advertising `fork`, so a "
            "break is a defect of the feature: CAPABILITY. Judged on the text of the replayed "
            "user messages. The agent need not retain a prompt, so the row SKIPs when the fork's "
            "replay lacks the first prompt's text, without a fork-capable cursor announced at "
            "the end of the first turn, when the fork or the resume does not succeed, and on a "
            "`-32000` reply. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:119,125; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:1023; "
            "docs/protocol/v2/draft/session-setup.mdx:214,240-243"
        ),
    ),
    Requirement(
        id="ACP-FORK-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "`session/fork` of an existing, idle session (same `cwd`) without a `cursorId` "
            "succeeds. It is sent once with `cursorId` omitted and once with `cursorId: null` "
            "(the two are equivalent). Each must answer with a schema-valid result whose "
            "`sessionId` is a non-empty string, new (neither the source's nor the earlier "
            "fork's). The agent MUST NOT reject a fork only because it has no `cursorId`; any "
            "error FAILs, except a `-32000` reply, which SKIPs with the `AUTH-GATED:` marker."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:41,63,87-97,115,129; "
            "docs/protocol/v2/draft/initialization.mdx:370-374; "
            "docs/protocol/v2/draft/session-setup.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/ForkSessionRequest/properties/cursorId; "
            "schema/v2/schema.unstable.json#/$defs/ForkSessionResponse; "
            "schema/v2/schema.unstable.json#/$defs/ForkSessionResponse/properties/sessionId; "
            "schema/v2/schema.unstable.json#/$defs/SessionCapabilities/properties/fork"
        ),
    ),
    Requirement(
        id="ACP-FORK-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "The forked session is active once `session/fork` responds: a `session/prompt` on "
            "the forked id, with no `session/resume` first, is accepted with a `messageId` and "
            "the turn reaches a terminating idle. Definitional (the draft docs state it with no "
            "RFC keyword), but an unknown or non-active session MUST get `-32002`, so an active "
            "forked session must be accepted."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:103; "
            "docs/protocol/v2/draft/session-setup.mdx:50; "
            "docs/protocol/v2/draft/error.mdx:56"
        ),
    ),
    Requirement(
        id="ACP-FORK-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "`session/fork` of a `sessionId` the agent never created is answered with `-32002` "
            "and `data.sessionId` set to the requested id (a MUST that names the code)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:134; "
            "docs/protocol/v2/draft/error.mdx:56,70"
        ),
    ),
    Requirement(
        id="ACP-FORK-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "`session/fork` of an existing session that is no longer active on the connection "
            "(created, then closed, and still listed by `session/list`) succeeds with a new "
            "`sessionId`: the source session only has to exist. SKIPs when the closed session "
            "is not listed (its existence cannot be established)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-fork.mdx:134; "
            "docs/protocol/v2/draft/error.mdx:70; "
            "docs/protocol/v2/draft/session-setup.mdx:54"
        ),
    ),
    Requirement(
        id="ACP-FORK-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "A successful `session/fork` response carries `configOptions`, non-empty, when the "
            "source session's own `session/new` response carried it non-empty: a setup response "
            "replaces the list the client holds, so an agent whose session has configuration "
            "options MUST include them. The source is forked on the connection that created it. "
            "Presence and non-emptiness only; shape is `ACP-CONFIG-201`/`203`'s concern. "
            "`availableCommands` is not judged: a fork's commands are the new session's own, "
            "not the source's. SKIPs when `session/new` carried no `configOptions`, or when the "
            "fork errors (`ACP-FORK-001`/`002` judge the error). The premise \"the new session "
            "has them\" is inferred from the source's `session/new`: an agent whose fork "
            "legitimately has no options answers the same way."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:110,142; "
            "schema/v2/schema.unstable.json#/$defs/ForkSessionResponse"
        ),
    ),
    Requirement(
        id="ACP-FORK-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.fork",
        text=(
            "When the source session's latest `background` list is non-empty at fork time, no "
            "`state_update` of the forked session lists one of those items: a fork starts with "
            "no background work, and its snapshots report `background: []` until it starts its "
            "own. The fork is prompted once so that it reports its state. Definitional (the "
            "draft docs state it with no RFC keyword), like `ACP-FORK-002`. SKIPs when the "
            "source has no listed work at fork time, or when the fork fails, or its turn never "
            "ends and no snapshot received so far lists a copied item (`ACP-FORK-001`/`002` "
            "judge those)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/IdleStateUpdate/properties/background"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.systemPrompt",
        text=(
            "`session/new` with `systemPrompt: {mode: \"append\", content: [<text block>]}` "
            "succeeds. The error paths are `ACP-SYSPROMPT-002`/`003`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:561-565,571; "
            "schema/v2/schema.unstable.json#/$defs/SystemPromptMode/anyOf/0"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-202",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.systemPrompt.mode.override",
        text=(
            "`session/new` with `systemPrompt: {mode: \"override\", content: [<text block>]}` "
            "succeeds when `session.systemPrompt.mode.override` is advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:564-565,571; "
            "docs/protocol/v2/draft/initialization.mdx:398-404; "
            "schema/v2/schema.unstable.json#/$defs/SessionSystemPromptModeCapabilities"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.systemPrompt",
        text=(
            "`session/new`, and `session/resume` of an existing session, with a "
            "`systemPrompt.mode` the agent cannot support (the implementation-reserved "
            "`_tck_unsupported`) returns an error rather than creating or resuming the "
            "session; after a refused resume, `session/prompt` on that id does not succeed. "
            "The error code is `-32602`: the cause is the value itself, an unadvertised mode. "
            "The probes break the client rule to use only an advertised mode on purpose: the "
            "spec defines the agent's answer."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:562,569; "
            "docs/protocol/v2/draft/error.mdx:52; "
            "schema/v2/schema.unstable.json#/$defs/SystemPromptMode"
        ),
    ),
    Requirement(
        id="ACP-SYSPROMPT-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.systemPrompt",
        text=(
            "`session/new`, and `session/resume` of an existing session, with a non-text "
            "`systemPrompt.content` block (`resource_link`) returns an error rather than "
            "creating or resuming the session -- only text blocks are supported for now; "
            "after a refused resume, `session/prompt` on that id does not succeed. The error code "
            "is `-32602`: the cause is the value itself, an unsupported content block type. "
            "The probes break the client rule to send only text blocks on purpose: the spec "
            "defines the agent's answer."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:565,569; "
            "docs/protocol/v2/draft/error.mdx:52; "
            "schema/v2/schema.unstable.json#/$defs/SystemPrompt/properties/content"
        ),
    ),
    Requirement(
        id="ACP-MCP-201",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/new` with a well-formed stdio MCP server entry whose `command` is an "
            "absolute path that names nothing runnable succeeds: a server that fails to launch "
            "is skipped, not fatal (SHOULD continue without that server). Any `notice` for the "
            "new session that follows is recorded, never judged: the spec only says the agent "
            "SHOULD tell the user, \"for example with a notice\", and that channel is not "
            "fixed. ADVISORY rather than CAPABILITY because the rule is a SHOULD. The test is "
            "gated on `capabilities.session.mcp.stdio`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:778,647-662; "
            "schema/v2/schema.unstable.json#/$defs/McpServerStdio"
        ),
    ),
    Requirement(
        id="ACP-MCP-202",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/new` with a well-formed http MCP server entry whose `url` is unreachable "
            "succeeds: a server that fails to connect is skipped, not fatal (SHOULD continue "
            "without that server), same reasoning as `ACP-MCP-201`. The test is gated on "
            "`capabilities.session.mcp.http`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:778,702-745; "
            "schema/v2/schema.unstable.json#/$defs/McpServerHttp"
        ),
    ),
    Requirement(
        id="ACP-MCP-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/new` with an MCP server of a transport the agent does not support is "
            "rejected with `-32602` (the code is named by the spec). Three probes: v1's `sse`, "
            "which the spec names as undefined in this protocol version, the implementation-reserved "
            "`_tck_unsupported_transport`, which no agent supports, and `acp` (the unstable "
            "MCP-over-ACP transport, covered by the spec's \"a transport they did not "
            "advertise\"), sent only when the agent does not advertise "
            "`capabilities.session.mcp.acp`. A success, or another error code, on any probe "
            "FAILs. The probes break the client rule to use only advertised transports on "
            "purpose, because the spec defines the agent's answer to exactly those inputs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:637,645; "
            "schema/v2/schema.unstable.json#/$defs/McpServer"
        ),
    ),
    Requirement(
        id="ACP-MCP-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/new` with two MCP servers sharing a `name` is rejected with `-32602`. "
            "ADVISORY rather than CAPABILITY: the sentence carries no RFC 2119 keyword for the "
            "agent. The probe breaks the client MUST that names be unique on purpose. The "
            "test is gated on `capabilities.session.mcp.stdio`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:639,778; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/mcpServers"
        ),
    ),
    Requirement(
        id="ACP-MCP-205",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/new` with a stdio MCP server whose `command` is a relative path is "
            "rejected with `-32602`. ADVISORY rather than CAPABILITY: the sentence naming the "
            "agent's answer carries no RFC 2119 keyword (the MUST binds the value the client "
            "sends), and `docs/protocol/v2/draft/session-setup.mdx:778` lets an agent that does not validate paths "
            "continue past a server it cannot launch. The probe breaks the client MUST that "
            "`command` be absolute on purpose. The test is gated on "
            "`capabilities.session.mcp.stdio`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:660-661; "
            "docs/protocol/v2/draft/session-setup.mdx:778; "
            "schema/v2/schema.unstable.json#/$defs/McpServerStdio/properties/command"
        ),
    ),
    Requirement(
        id="ACP-SESSION-006",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A random canary the TCK puts in an MCP server's credentials -- a stdio server's "
            "`env` value, or an http server's `headers` value, sent on `session/new` -- never "
            "appears on the agent's stdout or stderr after one prompt turn, `session/list` and "
            "a `session/resume` with the same servers: not in responses, errors, "
            "`session/update`, `_meta`, listings or replayed history, and not in the stdio "
            "server's own command line. SHOULD NOT. Only the client-observable part of the "
            "rule: model context, logging beyond stderr and persistence are not covered. The "
            "stdio test is gated on `capabilities.session.mcp.stdio`, the http test on "
            "`capabilities.session.mcp.http`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:784,788; "
            "schema/v2/schema.unstable.json#/$defs/EnvVariable; "
            "schema/v2/schema.unstable.json#/$defs/HttpHeader"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-201",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "Every `configOptions` entry in `session/new`'s result validates: `configId` and "
            "`name` are present, `type` selects the right shape (`select` requires `currentValue`"
            "+`options`; `boolean` requires `currentValue`), and a `select` entry's `options` is "
            "an array -- either a flat `SessionConfigSelectOption[]` or a grouped "
            "`SessionConfigSelectGroup[]`, never mixed. A `select` entry offers at least one value "
            "and every group holds at least one (`minItems: 1`). An empty `configOptions` list "
            "itself is valid and means the session has none (a SKIP, not a violation). Only the "
            "`configOptions` items are judged, not the rest of the carrying message. Inferred "
            "support, same encoding as v1's `ACP-MODES-001`/`ACP-CONFIG-001` -- "
            "`capability=\"inferred:configOptions\"` is documentation-only."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/SessionConfigOption; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigId; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigOptionCategory; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigValueId; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelectOptions; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelectOption; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelectGroup; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelectGroup/properties/options; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigGroupId; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelect; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigBoolean; "
            "docs/protocol/v2/draft/session-config-options.mdx:93-155"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-002",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "A well-formed `session/set_config_option` of an advertised option, for a session the "
            "Client created or resumed, succeeds (agents advertising config options for such a "
            "session MUST support the method) and responds with the complete "
            "post-change `configOptions` list: an array, schema-valid, containing the changed "
            "`configId`. A child session's options are read-only, so the TCK sets options of its own "
            "session only. Whether every "
            "previously-advertised `configId` is still present is recorded, never asserted -- a "
            "change may legitimately remove dependent options, so a partial reply and a "
            "dependent removal are wire-identical. SKIPs when `session/new` advertised no "
            "`configOptions`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:250,252,254,309,385-389; "
            "docs/protocol/v2/draft/initialization.mdx:331-333; "
            "docs/rfds/session-config-options.mdx:45 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionResponse"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-203",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "`session/resume`'s `configOptions`, when present, validates the same way as "
            "`ACP-CONFIG-201` (including its non-empty `select` options) -- a new carrier in v2 (v1's `session/load` had no analogous "
            "field). Shape only: whether the resume carries the list at all is "
            "`ACP-RESUME-210`'s concern, and an absent list SKIPs. The session is obtained the "
            "same way as `ACP-RESUME-001`, so a resume error other than `-32601` SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-setup.mdx:138,355-357; "
            "schema/v2/schema.unstable.json#/$defs/ResumeSessionResponse/properties/configOptions"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-001",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "A `select`-type option's `currentValue` is one of its declared `options` values "
            "(flat or grouped). An explicit MUST, not schema-enforced. Checked on `session/new`'s "
            "`configOptions` and, when `session.options` is advertised, on a `session/options` "
            "result's (same type and rules as on `NewSessionResponse`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:118-121,127-134,553; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelect"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-206",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "An observed `config_option_update` `session/update` carries the complete current "
            "configuration state as a schema-valid `configOptions` array. Whether it is a "
            "superset of the last known `configId` set is recorded, never asserted -- the "
            "current state may legitimately drop options (e.g. a model fallback). Conditional "
            "and vacuous (recorded, never FAILed) when no such update is ever observed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:254,391,477; "
            "docs/rfds/session-config-options.mdx:45 (Completed RFD); "
            "schema/v2/schema.unstable.json#/$defs/ConfigOptionUpdate"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-207",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "`session/set_config_option` naming a `configId` the session did not advertise is "
            "rejected with `-32602`. The TCK sends the probe id `_tck_unknown_config` on purpose: "
            "clients MUST only send advertised ids, but the same sentence fixes the agent's "
            "answer to one that doesn't. SKIPs when `session/new` advertised no `configOptions`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:250; "
            "docs/protocol/v2/draft/error.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-208",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "`session/set_config_option` for an advertised option with an invalid value is "
            "rejected with `-32602`: a `select` value it does not declare (probe "
            "`_tck_unknown_value`), a value `type` that does not match the option (`boolean` "
            "for a `select`, `id` for a `boolean`), an unsupported value `type` (probe "
            "`_tck_unsupported`), or a `value` that does not match its own `type` (`boolean` "
            "with the string `\"true\"` for a `boolean` option, which the docs require to be "
            "a boolean). Probes that need an option type the session lacks are "
            "skipped. SKIPs when `session/new` advertised no `configOptions`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:250,282-291; "
            "docs/protocol/v2/draft/error.mdx:50; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-209",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "A rejected `session/set_config_option` leaves the configuration unchanged. After "
            "each of the unknown-`configId` and invalid-value probes of `ACP-CONFIG-207`/`208` "
            "is rejected, a no-op set of a different option returns a list whose `(configId, "
            "currentValue)` pairs equal the previous list. Probes the agent did not reject "
            "are not judged here (`ACP-CONFIG-207`/`208` FAIL them; the baseline is re-taken "
            "after them). The invalid-value probe needs a second settable option, and the "
            "whole row SKIPs when the session has no option besides the one the follow-up sets "
            "(nothing to observe through). A `config_option_update` arriving meanwhile also "
            "SKIPs (the agent may change configuration itself)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:250,477-481; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionRequest"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-210",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "Within one `select` option every declared `value` is unique, across groups as "
            "well. Not schema-enforced. Checked on `session/new`'s `configOptions` and, when "
            "`session.options` is advertised, on a `session/options` result's."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:127-134,553; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelect"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When a `session/set_config_option` changes the configuration (the response's "
            "`(configId, currentValue)` pairs differ from the list before the call), the agent "
            "also sends a `config_option_update` for the session on the requesting connection, "
            "before the response or within the quiet drain after it. Only the requesting "
            "connection is judged. SKIPs when no `configOptions` were advertised or the call "
            "changed nothing."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:393; "
            "schema/v2/schema.unstable.json#/$defs/ConfigOptionUpdate"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-212",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The `config_option_update` that duplicates a `session/set_config_option` change "
            "arrives before that request's response. Judged only when an update carrying the "
            "response's state is observed (a later update with different state may be a "
            "legitimate subsequent change); FAILs when every such update arrives after the "
            "response. SKIPs otherwise."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:395-397; "
            "schema/v2/schema.unstable.json#/$defs/ConfigOptionUpdate"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-213",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/set_config_option` repeated with the same parameters succeeds, and its "
            "complete `configOptions` list has the same `(configId, currentValue)` pairs as the "
            "first call's response: the overview classes the method idempotent (a retry sets the "
            "same value and returns the complete current options, with no effect beyond the "
            "first). The statements carry no RFC 2119 keyword, so the row is ADVISORY. Judged on "
            "a real change of the first option the TCK can set, then a quiet period (the first "
            "call's duplicate `config_option_update` may arrive late, `ACP-CONFIG-212`), then the "
            "same call again. Only equality with the first response is judged, not with the sent "
            "value: a response may report a different `currentValue` (`session-config-options.mdx:254`). "
            "SKIPs when `session/new` advertised no `configOptions`, when its first option is "
            "of a custom type or has no other value to switch to, when the first call fails "
            "(`ACP-CONFIG-002` judges that) or is answered `-32000`, and when a "
            "`config_option_update` arrives with pairs that differ from the first response's "
            "(the agent changed its own configuration, so a retry has no fixed answer)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:273,289; "
            "docs/protocol/v2/draft/session-config-options.mdx:254; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionResponse"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-214",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "Within one `configOptions` list every `configId` is unique, and within one grouped "
            "`select` option every `groupId` is unique. Neither is schema-enforced. A duplicate "
            "`configId` leaves `session/set_config_option` with no single option to address. "
            "Checked on the lists `ACP-CONFIG-210` judges: `session/new`'s `configOptions` and, "
            "when `session.options` is advertised, a `session/options` result's. SKIPs when "
            "neither carries `configOptions`. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:96-97,155,553; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigOption; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigSelectGroup"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-215",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "Every `configOptions` entry's `type` is `select`, `boolean` or begins with `_`: a "
            "custom option type MUST begin with `_`, and an unknown non-`_` type is reserved for "
            "future ACP variants and is non-conformant today. The schema's fallback branch "
            "accepts any string, so validation cannot catch it. The same caveat as "
            "`ACP-CANCEL-207`: an agent built against a later draft that defines a new option "
            "type FAILs here until the TCK learns it. Checked on the lists `ACP-CONFIG-210` "
            "judges: `session/new`'s `configOptions` and, when `session.options` is advertised, a "
            "`session/options` result's. SKIPs when neither carries `configOptions`. v2-only "
            "(`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:244; "
            "schema/v2/schema.unstable.json#/$defs/SessionConfigOption"
        ),
    ),
    Requirement(
        id="ACP-CONFIG-216",
        tier=Tier.CAPABILITY,
        capability="inferred:configOptions",
        text=(
            "A real `session/set_config_option` change sent while a prompt turn is in flight "
            "succeeds; only an error response FAILs. The TCK sends it at the turn's first active "
            "state (the turn is a counting prompt it never cancels) and records whether the turn "
            "was still active when the request was answered. Whether the change applies to the "
            "current work or only to later work is up to the agent, so nothing about that is "
            "judged. The docs say a config option's value can be changed at any point during a "
            "session without an RFC 2119 keyword; the row is CAPABILITY because the MUST that an "
            "agent advertising config options for a session the Client created supports "
            "`session/set_config_option` for it makes no exception for a turn in flight. SKIPs "
            "when `session/new` advertised no `configOptions` or none the TCK can set, when the "
            "turn ended before the request could be sent, when the request is not answered, or "
            "on `-32000`. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:248,250,254; "
            "schema/v2/schema.unstable.json#/$defs/SetSessionConfigOptionResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-001",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "An agent that advertises `session.options` supports `session/options`: "
            "`session/options` with an absolute `cwd` (and no `sessionId`) succeeds, and its "
            "result validates as `SessionOptionsResponse`. Unstable feature. The docs state this "
            "declaratively, with no RFC keyword; advertising the capability is the opt-in. The "
            "result's `configOptions` and `availableCommands` are judged by the rows that judge "
            "those lists elsewhere (`ACP-CONFIG-001`/`210`, `ACP-COMMANDS-201`, "
            "`ACP-CLIENTCAP-203`). A `-32000` (authentication required) reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,489-516,522-553; "
            "docs/protocol/v2/draft/initialization.mdx:376-381; "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsRequest; "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "`session/options` MUST NOT create or resume a session, send a `session/update` "
            "notification or add an entry to `session/list`. Checked on a connection holding a "
            "session the TCK created and closed, after a quiet period: no `session/update` "
            "arrives from the request until a quiet period after its response, and a "
            "`session/list` for the same `cwd` shows no session it did not show before other "
            "than the closed one (which an agent may persist late). Then `session/options` with "
            "the closed session's `sessionId` must not resume it: a following `session/prompt` "
            "for that id still gets `-32002` (an active session would take it). A half that "
            "cannot be judged is skipped, not failed: `session/list` failing leaves only the "
            "notification half, and an agent that no longer knows the closed session leaves the "
            "`sessionId` half unjudged. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:518,555; "
            "docs/protocol/v2/draft/session-setup.mdx:50,52; "
            "docs/protocol/v2/draft/error.mdx:56; "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsRequest"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "`session/options` with a `sessionId` the agent never issued fails with `-32002`, and "
            "`error.data.sessionId` is the requested id. The `session/options` docs and schema "
            "state the code, and `error.mdx` makes it a MUST, with `data.sessionId`, for a "
            "session-scoped request naming an unknown session; its Unstable features list says "
            "`session/options` gets `-32002` \"as for unknown sessions\". Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:518; "
            "docs/protocol/v2/draft/error.mdx:56,72; "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsRequest/properties/sessionId"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-009",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/options` with a `sessionId` SHOULD NOT connect to MCP servers (the request "
            "has no `mcpServers`, so an agent that does reconnects those the session was "
            "created with). Checked on one connection: a session created with the TCK's stub "
            "stdio MCP server, one prompt, the stub's marker awaited, `session/close`, the "
            "marker deleted, then `session/options` for that session: the marker must not "
            "reappear within a quiet period. SKIPs without `session.options`, without "
            "`session.mcp.stdio` (the TCK may not send the stub otherwise), when the agent "
            "never connected to the stub, or when it cannot answer for the closed session. "
            "Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:518,520; "
            "docs/protocol/v2/draft/session-setup.mdx:649; "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsRequest"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-004",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "An initial `configOptions` entry that does not match the schema fails the setup "
            "request with `-32602`. Checked on `session/new` with `[{\"type\": \"id\", "
            "\"value\": \"x\"}]` (no `configId`), `[{\"configId\": \"x\", \"value\": "
            "\"x\"}]` (no `type`, which entries MUST include), `[{\"configId\": \"x\", "
            "\"type\": \"id\", \"value\": 42}]` and `[{\"configId\": \"x\", \"type\": "
            "\"boolean\", \"value\": \"yes\"}]` (a `value` that does not match its `type`). "
            "The probes break a client rule (send schema-valid entries) on purpose, because the "
            "docs define the agent's answer. Every probe is repeated on `session/fork` of a fresh "
            "session when `capabilities.session.fork` is advertised and a plain fork of it "
            "succeeds (ACP-FORK-001 judges one that fails); the docs also list `session/resume`, "
            "which is not probed. Unstable feature. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,559,584; "
            "docs/protocol/v2/draft/session-setup.mdx:599; "
            "schema/v2/schema.unstable.json#/$defs/InitialSessionConfigOption; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/configOptions"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-005",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "Two initial `configOptions` entries with the same `configId` fail the setup "
            "request with `-32602`. Checked on `session/new`, and on `session/fork` of a fresh "
            "session when `capabilities.session.fork` is advertised and a plain fork of it "
            "succeeds (ACP-FORK-001 judges one that fails), with a real option of "
            "`session/options` at its current value sent twice: a select one, else a boolean one. "
            "Only an agent with neither gets a synthetic id (the rule to ignore an unknown id "
            "applies to it too). The probe breaks a client rule (no duplicate entries) on "
            "purpose, because the docs define the agent's answer. Unstable feature. A `-32000` "
            "reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,559,586; "
            "docs/protocol/v2/draft/session-setup.mdx:599; "
            "schema/v2/schema.unstable.json#/$defs/NewSessionRequest/properties/configOptions"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-006",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "An initial `configOptions` entry the agent cannot apply does not fail setup: the "
            "request succeeds and the option keeps a value valid for its type (not the one "
            "sent). Probed on `session/new` with an unknown `configId`, a value no option "
            "lists, a `type: \"boolean\"` entry for a select option and a `type: \"id\"` "
            "entry for a boolean option (neither needs a client capability in v2); every probe "
            "is repeated on `session/fork` of a fresh session when `capabilities.session.fork` "
            "is advertised and a plain fork of it succeeds (ACP-FORK-001 judges one that fails), "
            "and the unknown-id probe on `session/resume` of a session the "
            "`session/new` probes made. Entries that apply are not probed (their values may "
            "legitimately be refused at runtime). Unstable feature. A `-32000` reply SKIPs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,559,587; "
            "docs/protocol/v2/draft/session-setup.mdx:599; "
            "schema/v2/schema.unstable.json#/$defs/InitialSessionConfigOption"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-007",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent SHOULD NOT send `config_option_update` notifications for initial "
            "`configOptions` entries on the requesting connection; the setup response carries "
            "the resulting values. Judged on `session/new` with a select option of "
            "`session/options` set to an alternative value, from the request until a quiet "
            "period after the response (the connection has no other session, so any such "
            "update is attributed to the entries). SKIPs without `session.options`, without "
            "such an option, or when setup fails. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:589; "
            "docs/protocol/v2/draft/session-setup.mdx:599"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-008",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Until the `session/new` or `session/fork` response, the agent SHOULD NOT send other "
            "`session/update` notifications caused by applying initial `configOptions` entries "
            "(such as a notice that a value fell back); it sends them after the response. "
            "Judged on the `session/new` of ACP-OPTIONS-007 (a select option of `session/options` "
            "set to an alternative value), and on a `session/fork` of a fresh session with the "
            "same entry when `session.fork` is advertised: an update for the new session before "
            "the response FAILs, except `config_option_update` (ACP-OPTIONS-007's), "
            "`state_update` (it may arrive before or after the response, and an initial idle "
            "one is a snapshot) and kinds that the same request without entries, on a fresh "
            "connection, also sends before its response or within a quiet period after it (they "
            "are not caused by the entries). A fork that does not succeed is not judged. SKIPs "
            "under the conditions of ACP-OPTIONS-007. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:590; "
            "docs/protocol/v2/draft/session-setup.mdx:100-103,105,599"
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
            "or one that changed since `session/options`. SKIPs without `session.options`, "
            "without such an option, or when setup fails. Unstable feature."
        ),
        citation=_cite("docs/protocol/v2/draft/session-config-options.mdx:559,578,587-588"),
    ),
    Requirement(
        id="ACP-OPTIONS-011",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "The `configOptions` in a setup response contain the values the session actually "
            "has. Checked on `session/new` with an initial entry, after a quiet period: a "
            "no-op `session/set_config_option` of a *different* option (to the `currentValue` "
            "the response reported) must return the same `(configId, currentValue)` pairs as "
            "the setup response. Setting the entry's own option would overwrite the evidence. "
            "SKIPs without a select option with an alternative value, without a second "
            "settable option, or when a `config_option_update` arrived before the call (the "
            "agent may change its own configuration; the call's own update is expected). "
            "Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,588; "
            "docs/protocol/v2/draft/session-setup.mdx:599"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-012",
        tier=Tier.CAPABILITY,
        capability="capabilities.session.options",
        text=(
            "`session/options` with the `sessionId` of a session that exists but is not active "
            "on the connection (created, then closed, and still returned by `session/list`) "
            "succeeds, and its result validates as `SessionOptionsResponse`: the session only "
            "has to exist, not to be active. The sentences have no RFC 2119 keyword "
            "(`error.mdx:72`, `session-config-options.mdx:518`); the row is CAPABILITY because "
            "the docs say the session only has to exist and need not be active, so an error "
            "for a session that `session/list` still returns breaks the contract of an agent "
            "that advertises `options`. The Preview RFD says the agent MUST return `-32002` "
            "when the session does not exist (`docs/rfds/session-options.mdx:87`). "
            "`session/close` and `session/list` are baseline methods in v2, so no capability "
            "gates them; SKIPs when a plain `session/options {cwd}` does not succeed "
            "(`ACP-OPTIONS-001`), when the close fails, or when the closed session is not "
            "listed. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:72; "
            "docs/protocol/v2/draft/session-config-options.mdx:518; "
            "docs/rfds/session-options.mdx:87 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/SessionOptionsResponse"
        ),
    ),
    Requirement(
        id="ACP-OPTIONS-201",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Records whether an initial `configOptions` entry whose value `type` the agent does "
            "not support (probe `_tck_unsupported`, schema-valid through the open `other` "
            "branch) is rejected (with which code) or ignored on `session/new`. Asserts "
            "nothing, because the docs contradict themselves: \"an entry with a value `type` "
            "the Agent does not support MUST fail the request with `-32602`\" "
            "(`session-config-options.mdx:585`) against \"an entry ... whose `type` does not "
            "match the option's type ... MUST be ignored\" (`session-config-options.mdx:587`), "
            "and the probe is both. The Preview RFD separates the two cases: a `boolean` entry "
            "for a `select` option is the \"type does not match\" example "
            "(`docs/rfds/session-options.mdx:159`), and \"unsupported value types in v2\" are "
            "Client bugs that fail with `-32602` (`docs/rfds/session-options.mdx:238`). The docs "
            "take precedence over the RFD, so the row stays INFORMATIONAL. Upstream "
            "discrepancies: the schema descriptions of "
            "`NewSessionRequest`/`ResumeSessionRequest`/`ForkSessionRequest.configOptions` do "
            "not state the unsupported-`type` `-32602`, and the two docs lines conflict. SKIPs "
            "without `session.options`. Unstable feature."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/session-config-options.mdx:485,585,587; "
            "docs/rfds/session-options.mdx:159,238 (Preview RFD); "
            "schema/v2/schema.unstable.json#/$defs/InitialSessionConfigOption"
        ),
    ),
    Requirement(
        id="ACP-COMMANDS-201",
        tier=Tier.CAPABILITY,
        capability="inferred:availableCommands",
        text=(
            "Every command the agent advertises (in a setup response's `availableCommands`, "
            "an `available_commands_update` or, when `session.options` is advertised, a "
            "`session/options` result's `availableCommands`) validates as `AvailableCommand` -- it carries a "
            "`type` discriminator (`command`, `skill` (unstable) or a `_`-prefixed custom type; a "
            "custom type that does not begin with `_` is reserved for future ACP variants) -- a "
            "non-null `input`'s `type` is `text` or begins with `_` too -- "
            "and within each list every `name` contains no whitespace and is unique across "
            "commands and skills. Judged on the default connection and on one advertising "
            "`session.commands.skill: {}`, the only one where a `skill` entry may appear. Only the "
            "command items are judged, not the rest of the carrying message. No "
            "`availableCommands` capability marker exists, so support is inferred from the agent "
            "advertising any command (`capability=\"inferred:availableCommands\"` is "
            "documentation-only); SKIPs when none is observed. A leading `/` in `name` is not "
            "judged: the spec says \"without the leading `/`\" with no RFC keyword, and the "
            "schema's `name` description of a custom-type command drops the clause that "
            "`slash-commands.mdx:100` and `Command.name` keep (an upstream discrepancy)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/slash-commands.mdx:12,37-42,90-113,124,187-193; "
            "docs/protocol/v2/draft/session-config-options.mdx:553; "
            "schema/v2/schema.unstable.json#/$defs/AvailableCommand; "
            "schema/v2/schema.unstable.json#/$defs/AvailableCommandInput; "
            "schema/v2/schema.unstable.json#/$defs/Command; "
            "schema/v2/schema.unstable.json#/$defs/Skill; "
            "schema/v2/schema.unstable.json#/$defs/AvailableCommandsUpdate"
        ),
    ),
    Requirement(
        id="ACP-COMMANDS-202",
        tier=Tier.CAPABILITY,
        capability="inferred:skills",
        text=(
            "An agent that lists a `skill` command entry (in a setup response's "
            "`availableCommands`, an `available_commands_update` or a `session/options` result) "
            "to a client advertising `session.commands.skill: {}` advertises "
            "`capabilities.session.prompt.skill` as an object in its `initialize` result. Skills "
            "are unstable and have no marker for the agent listing them, so support is inferred "
            "from the agent listing a skill (`capability=\"inferred:skills\"` is "
            "documentation-only: the row checks the agent's own marker, so it cannot be gated on "
            "it); SKIPs when no skill entry is observed."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/slash-commands.mdx:174; "
            "docs/protocol/v2/draft/initialization.mdx:437-438; "
            "schema/v2/schema.unstable.json#/$defs/Skill; "
            "schema/v2/schema.unstable.json#/$defs/PromptSkillCapabilities"
        ),
    ),
    Requirement(
        id="ACP-AUTH-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "`authMethods[*].methodId` values are unique within the list. Schema validation "
            "alone cannot express this. SKIPs when no `authMethods` are advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:54; "
            "schema/v2/schema.unstable.json#/$defs/AuthMethod; "
            "schema/v2/schema.unstable.json#/$defs/AuthMethodId"
        ),
    ),
    Requirement(
        id="ACP-AUTH-002",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "No `authMethods[*]` entry with `type: \"terminal\"` is advertised unless the "
            "client advertised `capabilities.auth.terminal: {}` in `initialize`'s params "
            "(\"Agents MUST NOT advertise a `terminal` method unless this capability is "
            "present\"). The capability is a nested object marker in v2 (v1: top-level "
            "boolean `clientCapabilities.auth.terminal`)."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal; "
            "schema/v2/schema.unstable.json#/$defs/ClientAuthCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/TerminalAuthCapabilities; "
            "docs/protocol/v2/draft/authentication.mdx:153-155"
        ),
    ),
    Requirement(
        id="ACP-AUTH-004",
        tier=Tier.CAPABILITY,
        capability="inferred:authMethods",
        text=(
            "`auth/logout` returns a non-error, schema-valid result. Support is inferred from "
            "a non-empty `authMethods` -- v2 has no `agentCapabilities.auth.logout` marker at "
            "all (unlike v1); `capability=\"inferred:authMethods\"` is documentation-only. "
            "Only actually exercised when `--allow-logout`/`--tck-allow-logout` is given "
            "(destructive: may revoke the operator's own credentials); SKIPs otherwise. After "
            "a TCK login (`--auth-method`) any error FAILs. Without one the agent may have no "
            "authenticated state, and answering then is only a SHOULD, so only `-32601` FAILs "
            "and any other error SKIPs."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/LogoutAuthRequest; "
            "schema/v2/schema.unstable.json#/$defs/LogoutAuthResponse; "
            "schema/v2/schema.unstable.json#/$defs/AgentAuthCapabilities; "
            "docs/protocol/v2/draft/authentication.mdx:53-54,250-252,263,276"
        ),
    ),
    Requirement(
        id="ACP-AUTH-003",
        tier=Tier.CAPABILITY,
        capability="inferred:authMethods",
        text=(
            "Given `--auth-method <id>` naming a non-`terminal`, advertised `methodId`, "
            "`auth/login` does not answer `-32601` (Method not found) -- an agent advertising "
            "`authMethods` MUST implement it -- nor `-32602` (Invalid params) when the "
            "advertised entry is `type: \"agent\"` (the one standard type that uses "
            "`auth/login`; `-32602` is for an id that is not an advertised login method). "
            "When `capabilities.session` is advertised, a subsequent `session/new` does not "
            "fail with `-32000`. v1's `authenticate` is renamed `auth/login`. SKIPs when "
            "`--auth-method` was not given, the agent advertises no `authMethods`, or "
            "`auth/login` fails with any other error (`-32602` for a custom `_`-prefixed type "
            "included, since that type may not use `auth/login`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:53-55,89-90,195; "
            "schema/v2/schema.unstable.json#/$defs/LoginAuthRequest/required (`methodId`); "
            "schema/v2/schema.unstable.json#/$defs/LoginAuthResponse"
        ),
    ),
    Requirement(
        id="ACP-AUTH-005",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "`session/new` does not fail with `-32000` (AUTHENTICATION_REQUIRED) when "
            "`authMethods` is empty or absent. SKIPs unless `capabilities.session` is advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/schema.mdx:1074 (no RFC keyword); "
            "docs/protocol/v2/draft/authentication.mdx:197"
        ),
    ),
    Requirement(
        id="ACP-AUTH-206",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "Every `authMethods[*]` entry carries a `type` that is one of the schema's defined "
            "discriminator values (`\"agent\"`, `\"terminal\"`) or begins with `_` -- the general open-enum "
            "extensibility rule applied to this field. New in v2: v1's `type` could default to "
            "\"agent\" when absent and had no enum-closure rule at all."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:89-91,122-124; "
            "docs/protocol/v2/draft/extensibility.mdx:236-245; "
            "schema/v2/schema.unstable.json#/$defs/AuthMethod"
        ),
    ),
    Requirement(
        id="ACP-AUTH-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "On a connection that advertised `capabilities.auth.terminal: {}`, every "
            "`type: \"terminal\"` entry's `args` (if present) is an array of strings and `env` "
            "(if present) is an array of well-formed `EnvVariable` objects (`name`/`value` both "
            "required strings). `null` is not \"omitted\": the schema has no nullable branch. "
            "Name uniqueness within `env` is `ACP-AUTH-213`'s. Conditional on at least one "
            "terminal entry actually appearing; SKIPs otherwise."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal; "
            "schema/v2/schema.unstable.json#/$defs/EnvVariable; "
            "docs/protocol/v2/draft/authentication.mdx:104-120,207-209"
        ),
    ),
    Requirement(
        id="ACP-AUTH-213",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "On a connection that advertised `capabilities.auth.terminal: {}`, the `env` entries "
            "of each `type: \"terminal\"` entry have unique `name`s (SHOULD; otherwise the last "
            "entry with a given name wins). v1's `env` is a string map, unique by construction; "
            "v2's is an array. SKIPs when no terminal entry carries an `env` with two or more "
            "entries."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:208-209; "
            "schema/v2/schema.unstable.json#/$defs/AuthMethodTerminal/properties/env"
        ),
    ),
    Requirement(
        id="ACP-AUTH-208",
        tier=Tier.CAPABILITY,
        capability="inferred:authMethods",
        text=(
            "When `initialize` advertised a non-empty `authMethods`, `auth/login` with a "
            "`methodId` that is not among them (the implementation-reserved "
            "`_tck_unadvertised_method`) is rejected with an error rather than answered with "
            "a result. The code is judged separately "
            "(`ACP-AUTH-210`). The probe breaks the client rule to send only an advertised "
            "`methodId` on purpose: the spec defines the agent's answer. Sent on a fresh "
            "connection with no `--auth-method` login, and never for a `terminal` id. SKIPs "
            "when no `authMethods` are advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:195; "
            "schema/v2/schema.unstable.json#/$defs/LoginAuthRequest"
        ),
    ),
    Requirement(
        id="ACP-AUTH-007",
        tier=Tier.CAPABILITY,
        capability="capabilities.auth.status",
        text=(
            "When `capabilities.auth.status` is advertised (object marker), `auth/status` is "
            "accepted at any time after `initialize`: sent with `{}` params right after "
            "`initialize`, before any `auth/login` on the connection, and again after "
            "`session/new` (and after `auth/login` when `--auth-method` is given), it returns "
            "a result that validates against `AuthStatusResponse` (an object with a string "
            "`state`). It is never an error, and in particular never `-32000` (authentication "
            "required): clients call it to learn whether authentication is needed. The first probe "
            "skips the `--auth-method` auto-login so the agent is observed "
            "unauthenticated."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:197,344,389,391; "
            "docs/protocol/v2/draft/schema.mdx:141-143; "
            "docs/protocol/v2/draft/initialization.mdx:300-304; "
            "schema/v2/schema.unstable.json#/$defs/AuthStatusRequest; "
            "schema/v2/schema.unstable.json#/$defs/AuthStatusResponse; "
            "schema/v2/schema.unstable.json#/$defs/AgentAuthCapabilities/properties/status"
        ),
    ),
    Requirement(
        id="ACP-AUTH-008",
        tier=Tier.CAPABILITY,
        capability="capabilities.auth.status",
        text=(
            "When `capabilities.auth.status` is advertised, the `state` in the `auth/status` "
            "result is one of the defined `AuthState` values or begins with `_`: `AuthState` has "
            "a fallback branch, and extensions MUST NOT define custom non-underscore values "
            "there (other strings are reserved for future ACP variants). The schema accepts any "
            "string, so `ACP-AUTH-007` cannot catch this. Only the result is judged: SKIPs when "
            "the call returns no string `state` (`ACP-AUTH-007`'s concern)."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/AuthState; "
            "docs/protocol/v2/draft/authentication.mdx:399-404,410; "
            "docs/protocol/v2/draft/extensibility.mdx:238-243"
        ),
    ),
    Requirement(
        id="ACP-AUTH-210",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `auth/login` for an unadvertised `methodId` (`ACP-AUTH-208`'s "
            "probe) uses `-32602` (Invalid params). The sentence naming the code carries no "
            "RFC keyword, so the code is ADVISORY while the rejection itself is not. SKIPs "
            "when no `authMethods` are advertised or the probe was not rejected "
            "(`ACP-AUTH-208`'s concern)."
        ),
        citation=_cite("docs/protocol/v2/draft/authentication.mdx:195"),
    ),
    Requirement(
        id="ACP-AUTH-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A second `auth/logout` sent right after a successful one on the same connection "
            "returns the same empty result (logging out is idempotent; the Agent SHOULD answer "
            "even with no authenticated state left to end). The result is judged as a "
            "`LogoutAuthResponse`, not byte-for-byte against the first. SKIPs as `ACP-AUTH-004` "
            "does (no `authMethods`, no `--allow-logout`), when `--auth-method` is given but "
            "the login fails (an earlier logout in the run may have revoked it), and when the "
            "first logout did not succeed (`ACP-AUTH-004`'s concern)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:276; "
            "schema/v2/schema.unstable.json#/$defs/LogoutAuthResponse"
        ),
    ),
    Requirement(
        id="ACP-AUTH-009",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When `auth.status` is advertised and a successful `auth/login` changes the "
            "`auth/status` snapshot (`unauthenticated` before, something else after), the agent "
            "sends an `auth/status_update` carrying the new snapshot, before or after the login "
            "response. SHOULD: the spec sets no "
            "deadline, so a missing update means none arrived within the quiet period. The test is "
            "gated on `capabilities.auth.status`. It SKIPs (without the `AUTH-GATED:` marker, "
            "an ADVISORY row must not block the verdict) unless `--auth-method` names a "
            "non-terminal method, the fresh connection reports `unauthenticated`, `auth/login` "
            "answers with a result, and the snapshot then differs."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:307-311,494; "
            "schema/v2/schema.unstable.json#/$defs/AuthStatusUpdateNotification"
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
            "that observes a quiet period and, when `--auth-method` names a non-terminal "
            "method, logs in. SKIPs (without the `AUTH-GATED:` marker) with fewer than two "
            "updates. An `auth/status` response is not counted as a sent update. The test is gated "
            "on `capabilities.auth.status`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:386,492,494; "
            "schema/v2/schema.unstable.json#/$defs/AuthStatusUpdateNotification"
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
            "states it, hence ADVISORY. The test is gated on `capabilities.auth.status` and "
            "SKIPs unless a fresh unauthenticated connection reports `not_required` and the "
            "agent advertises `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:403,406; "
            "schema/v2/schema.unstable.json#/$defs/AuthState"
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
            "with `active: true`. The test is gated on `capabilities.auth.status` and SKIPs "
            "unless a fresh unauthenticated connection reports `authenticated` (stored credentials)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/authentication.mdx:401,408,471; "
            "schema/v2/schema.unstable.json#/$defs/AuthStatusResponse/properties/accounts"
        ),
    ),
    Requirement(
        id="ACP-AUTH-212",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A second `auth/login` with the same `methodId`, sent right after a successful one on "
            "the same connection, answers with a result as well (`auth/login` is idempotent: sent "
            "again it leads to the same authenticated state, and the Agent may show the user a "
            "second login flow), and when `capabilities.auth.status` is advertised the "
            "`auth/status` snapshot (`state` and `accounts`, omitted equal to `[]`; `_meta` "
            "ignored) is the same before and after the repeat. No RFC 2119 keyword binds the "
            "receiver (the only keyword is the sender's MAY), hence ADVISORY. Needs `--auth-method` "
            "naming an advertised non-terminal method; SKIPs (without the `AUTH-GATED:` marker) "
            "otherwise, when the first login does not succeed, and when the repeat never answers "
            "or is answered `-32000` (a failed or abandoned login)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:273,283; "
            "docs/protocol/v2/draft/authentication.mdx:195"
        ),
    ),
    Requirement(
        id="ACP-PATCH-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every agent-emitted message update/chunk "
            "(`user_message_chunk`/`user_message`/`agent_message_chunk`/`agent_message`/"
            "`agent_thought_chunk`/`agent_thought`) carries a non-empty string `messageId`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:588; "
            "schema/v2/schema.unstable.json#/$defs/ContentChunk; "
            "schema/v2/schema.unstable.json#/$defs/UserMessage; "
            "schema/v2/schema.unstable.json#/$defs/AgentMessage; "
            "schema/v2/schema.unstable.json#/$defs/AgentThought"
        ),
    ),
    Requirement(
        id="ACP-PATCH-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Two `session/prompt`s on the same session receive two distinct `messageId` "
            "values -- the v2 analogue of v1's `duplicate_session_id.py` defect pattern, "
            "applied to message ids instead of session ids."
        ),
        citation=_cite("docs/protocol/v2/draft/prompt-lifecycle.mdx:403"),
    ),
    Requirement(
        id="ACP-PATCH-204",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `tool_call_update` carries a non-empty `toolCallId`; every "
            "`tool_call_content_chunk` carries a non-empty `toolCallId` and `content`. There "
            "is no separate tool-call \"create\" message in v2 -- an update for a "
            "previously-unseen `toolCallId` is itself the create, so no create-before-update "
            "ordering is asserted. Conditional on "
            "at least one such update being observed during the run, else SKIP."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/ToolCallUpdate; "
            "schema/v2/schema.unstable.json#/$defs/ToolCallId; "
            "schema/v2/schema.unstable.json#/$defs/ToolCallContentChunk; "
            "schema/v2/schema.unstable.json#/$defs/TerminalOutput; "
            "schema/v2/schema.unstable.json#/$defs/TerminalExitStatus"
        ),
    ),
    Requirement(
        id="ACP-PATCH-205",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `plan_update.plan` -- including an unknown/`_`-prefixed `type` variant -- "
            "carries a string `planId`. Conditional on at least one `plan_update` being "
            "observed, else SKIP."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/agent-plan.mdx:127; "
            "schema/v2/schema.unstable.json#/$defs/PlanUpdateContent; "
            "schema/v2/schema.unstable.json#/$defs/PlanId"
        ),
    ),
    Requirement(
        id="ACP-PLAN-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A markdown plan's `path`, when it is a string, is an absolute path in the native "
            "syntax of the agent's machine (POSIX `/...`, a Windows drive path or a UNC path) "
            "and not a URI: `PLAN.md`, `./PLAN.md` and `file:///tmp/PLAN.md` fail. `null` and "
            "an omitted `path` mean the plan has no file and are not judged; a `path` of the "
            "wrong type is a schema defect (`ACP-PROMPT-002`'s). Conditional on at least "
            "one markdown `plan_update` with a string `path` being observed, else SKIP."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/agent-plan.mdx:94-99; "
            "docs/protocol/v2/draft/overview.mdx:324; "
            "schema/v2/schema.unstable.json#/$defs/PlanMarkdown/properties/path; "
            "schema/v2/schema.unstable.json#/$defs/AbsolutePath; "
            "docs/rfds/plan-operations.mdx:64,190 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-PATCH-206",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `terminal_update` carries a `terminalId`, and a supplied `cwd` is an "
            "absolute path. `cwd` is a patch field, so a later concrete value may replace an "
            "earlier one. Conditional on at least one `terminal_update` being observed, else "
            "SKIP."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:499-505,529-537"),
    ),
    Requirement(
        id="ACP-PATCH-207",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`terminal_output_chunk.data` and `terminal_update.output.data` each decode as "
            "standalone, valid RFC 4648 base64 -- independent of any other chunk. Conditional "
            "on at least one such field being observed, else SKIP."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:542-543,572-576"),
    ),
    Requirement(
        id="ACP-PATCH-208",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The first report of a given `toolCallId` includes a non-empty `title`; `name`, if "
            "ever set, does not change across later reports of the same id. A first report is "
            "a `tool_call_update`, a permission request's `tool_call` subject, or a "
            "`tool_call_content_chunk`; a chunk carries no title, so a tool call a chunk "
            "creates misses the SHOULD. Kept ADVISORY, not promoted to CAPABILITY under the "
            "session-baseline tiering rule -- the "
            "corresponding test is still `@pytest.mark.capability(\"capabilities.session\")`-"
            "gated for its own SKIP."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:41-55,199-201,274-277"),
    ),
    Requirement(
        id="ACP-PATCH-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When the agent sends `session/request_permission` for the prompted session during "
            "a turn, other than one whose `subject` references an item in the latest reported "
            "`background` list (background work may leave the session `idle`), it reports "
            "`state_update.state == \"requires_action\"` for that session at some point in the "
            "turn (SHOULD). What follows it is `ACP-STATE-205`'s MUST. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:167,188,1126,1356; "
            "docs/protocol/v2/draft/tool-calls.mdx:211,272"
        ),
    ),
    Requirement(
        id="ACP-PATCH-210",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Per `toolCallId`, the effective `status` (applying every `tool_call_update` and "
            "`tool_call` permission subject in wire order; `null` resets it to `pending`) never "
            "goes back to `pending` and never changes once `completed`, `failed` or "
            "`cancelled`: a final tool call is not reopened. SKIPPED when no tool call is "
            "reported during the turn."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:103-109,427,429; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:198"
        ),
    ),
    Requirement(
        id="ACP-PATCH-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "When the turn's idle arrives, every tool call reported for the prompted session "
            "during the turn has a final status (`completed`, `failed` or `cancelled`), unless "
            "a `background` list reported during the turn names it, or the idle's own `background` "
            "list names a terminal it references with a `terminal` content item that has not "
            "reported `exitStatus` (a tool call that references a live listed terminal is live, "
            "like Codex's command items that stay `in_progress` until the process exits). A terminal that exited, or that left the list, "
            "keeps nothing alive. The docs are not uniform: "
            "`tool-calls.mdx:429` exempts only tool calls in the list, while the other draft "
            "docs treat a tool call that references a listed terminal as live too, so the row "
            "follows the broader text. SKIPPED when no tool call is reported, or the turn ends "
            "with an error response. The test is gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:230,1278,1475; "
            "docs/protocol/v2/draft/session-setup.mdx:477; "
            "docs/protocol/v2/draft/tool-calls.mdx:429"
        ),
    ),
    Requirement(
        id="ACP-PATCH-212",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Once a tool call's effective status is final, or a terminal's effective "
            "`exitStatus` is an object, its effective `capabilities.cancel` is absent or "
            "`null`. `capabilities` is a nullable patch, so a final status sent without "
            "clearing it keeps advertising `cancel`. Passive: the TCK sends no "
            "`tool_call/cancel` or `terminal/cancel`. SKIPPED when no tool call or terminal "
            "advertises `cancel` during the turn. The test is gated on `capabilities.session`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:446,604; "
            "schema/v2/schema.unstable.json#/$defs/ToolCallCapabilities; "
            "schema/v2/schema.unstable.json#/$defs/TerminalCapabilities"
        ),
    ),
    Requirement(
        id="ACP-PATCH-213",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "In every `diff` content item, each `changes[].path` and `changes[].oldPath` is an "
            "absolute native path, and each `path` value appears in at most one entry of "
            "`changes` (a move or copy's `oldPath` may repeat another entry's `path`). "
            "`AbsolutePath` is a bare string in the schema, so a relative path is only caught "
            "here. Passive over the driven turn's tool-call updates, content chunks and "
            "permission subjects; SKIPPED when the agent reported no diff."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:631,638,704-710; "
            "schema/v2/schema.unstable.json#/$defs/Diff/properties/changes; "
            "schema/v2/schema.unstable.json#/$defs/DiffChange"
        ),
    ),
    Requirement(
        id="ACP-PATCH-214",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every path in a `git_patch`'s `---`, `+++`, `rename from`/`rename to` and "
            "`copy from`/`copy to` lines, once Git-unquoted (and with a trailing TAB dropped), is "
            "absolute and unprefixed (no `a/` or `b/`; `/dev/null` names the missing side of an "
            "added or deleted file in `---`/`+++`), and equals the `path` or `oldPath` of a "
            "`changes` entry of the same diff. The `diff --git` line is not read, since it is "
            "ambiguous when a path has spaces. The patch also agrees with the `changes` entry "
            "whose `path` a section's header paths name, on the operation: `new file mode` is "
            "`add`, `deleted file mode` is `delete`, `rename from`/`rename to` is `move`, "
            "`copy from`/`copy to` is `copy`, and none of these (with a real file on both the "
            "`---` and `+++` side) is `modify`. Only such unambiguous sections are judged, and a "
            "custom `_`-prefixed operation is not. SKIPPED when the agent reported no `git_patch`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:631-633,669-677; "
            "schema/v2/schema.unstable.json#/$defs/DiffPatch; "
            "schema/v2/schema.unstable.json#/$defs/DiffPatchFormat"
        ),
    ),
    Requirement(
        id="ACP-PATCH-215",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `git_patch`'s `text` includes no surrounding commit metadata or email envelope: it "
            "begins with a `diff --git ` line. An empty text is not judged. SKIPPED when the "
            "agent reported no non-empty `git_patch`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:669-670,677; "
            "schema/v2/schema.unstable.json#/$defs/DiffPatch"
        ),
    ),
    Requirement(
        id="ACP-PATCH-216",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The agent sends all of a terminal's output before a concrete `exitStatus`: no "
            "`terminal_output_chunk` follows a `terminal_update` that set one (a later "
            "`exitStatus: null` reopens the terminal). Passive. SKIPPED when no terminal "
            "reported a concrete `exitStatus` during the turn. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:582-583"),
    ),
    Requirement(
        id="ACP-PATCH-217",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every `locations[].path` a tool call reports (in a `tool_call_update` or a permission "
            "request's `tool_call` subject) is an absolute native path in the syntax of the "
            "agent's machine (POSIX `/...`, a Windows drive path or a UNC path) and not a URI: "
            "all file paths in the protocol MUST be absolute. `AbsolutePath` is a bare string in "
            "the schema, so a relative path is only caught here. Passive over the driven turn; "
            "SKIPPED when the agent reported no location."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/overview.mdx:324; "
            "docs/protocol/v2/draft/tool-calls.mdx:805; "
            "schema/v2/schema.unstable.json#/$defs/ToolCallLocation/properties/path; "
            "schema/v2/schema.unstable.json#/$defs/AbsolutePath"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-201",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "A tool call that currently advertises `capabilities.cancel` (an object) and is not "
            "final accepts `tool_call/cancel`: the agent answers it with an empty result, not an "
            "error. The docs state this as the rule without an RFC keyword, and no `initialize` "
            "marker announces it, so the row is CAPABILITY and gated by `inferred:toolCallCancel` "
            "(documentation-only): the test SKIPs itself when no tool call advertises `cancel` "
            "while live during the driven turn. The TCK sends the request only for such a tool "
            "call (the client MUST NOT otherwise). A `-32602` is the documented answer for an "
            "item that is already final or not cancellable, so one that comes with (before or "
            "shortly after) the tool call's own final status, or with the agent no longer "
            "advertising `cancel`, is a race and not judged (the TCK then tries the next live "
            "tool call). Any other error, or a `-32602` for a tool call that stays live and "
            "keeps advertising `cancel`, FAILs. The driven turn runs the cancel prompt; a "
            "`tool_call/cancel` stops a real tool call, and the TCK then sends `session/cancel` so "
            "no work is left running."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:446,462,464; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallResponse"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-202",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "After it accepted `tool_call/cancel`, the agent confirms with a `tool_call_update` "
            "that gives that tool call a final status (`completed`, `failed` or `cancelled`: "
            "normally `cancelled`, and the other two when the work finished first). Gated by "
            "`inferred:toolCallCancel` like `ACP-TOOLCANCEL-201`; SKIPPED when no cancel was "
            "accepted (nothing advertised `cancel`, the agent rejected the request, which is "
            "`ACP-TOOLCANCEL-201`'s finding, or the tool call was already final). The final "
            "status must arrive within half the run's per-response timeout."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:429,464; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-204",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` for a tool call that has a final status but still advertises "
            "`capabilities.cancel` is rejected with an error, not answered with a result (\"The "
            "Agent responds with `-32602` if the tool call is unknown, already final, or not "
            "cancellable\"; declarative, no RFC keyword). The code is judged separately "
            "(`ACP-TOOLCANCEL-205`). The client may send the request: it MUST NOT only when the "
            "tool call does not currently advertise `cancel`, and the agent SHOULD have stopped "
            "advertising it (`ACP-PATCH-212` judges that), so this is the already-final case "
            "reached without breaking a client rule. Gated by `inferred:toolCallCancel` "
            "(documentation-only): the test SKIPs itself unless a tool call is final while "
            "still advertising `cancel` during the `ACP-TOOLCANCEL-201` driven turn. v2-only "
            "(`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:446,462,465; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-205",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `tool_call/cancel` for a tool call that is final but still "
            "advertises `cancel` (`ACP-TOOLCANCEL-204`'s request) uses `-32602` (Invalid "
            "params). The sentence naming the code carries no RFC keyword, so the code is "
            "ADVISORY while the rejection itself is not. SKIPs when that request was not made "
            "or was not rejected (`ACP-TOOLCANCEL-204`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:465"),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-206",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` with the prompted session's `sessionId` and a `toolCallId` no "
            "update announced (`_tck_unknown_tool_call`) is rejected with an error, not answered "
            "with a result (\"The Agent responds with `-32602` if the tool call is unknown, "
            "already final, or not cancellable\"; declarative, no RFC keyword). The code is judged "
            "separately (`ACP-TOOLCANCEL-207`). The probe breaks the client rule that the request "
            "is sent only for a tool call that currently advertises `capabilities.cancel`, "
            "because the spec defines the agent's answer to it. Gated by "
            "`inferred:toolCallCancel` (documentation-only): sent during the "
            "`ACP-TOOLCANCEL-201` driven turn, and the test SKIPs itself unless some tool call "
            "advertised `cancel` at any point in that turn (an agent that never does may not "
            "implement the method, and then answers `-32601`). No response within half the "
            "run's per-response timeout FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:462,465; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-207",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `tool_call/cancel` for an unknown tool call (`ACP-TOOLCANCEL-206`'s "
            "request) uses `-32602` (Invalid params). The sentence naming the code carries no RFC "
            "keyword, so the code is ADVISORY while the rejection itself is not. SKIPs when that "
            "request was not made or was not rejected (`ACP-TOOLCANCEL-206`'s concern). v2-only "
            "(`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:465"),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-208",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` with the prompted session's `sessionId` for a tool call that is "
            "not final and does not currently advertise `capabilities.cancel` (never advertised, "
            "or cleared with an omitted or `null` `cancel`) is rejected with an error, not "
            "answered with a result (\"The Agent responds with `-32602` if the tool call is "
            "unknown, already final, or not cancellable\"; declarative, no RFC keyword). The code "
            "is judged separately (`ACP-TOOLCANCEL-209`). The probe breaks the client rule that "
            "the request is sent only for a tool call that currently advertises "
            "`capabilities.cancel`, because the spec defines the agent's answer to it. Gated by "
            "`inferred:toolCallCancel` (documentation-only): sent during the "
            "`ACP-TOOLCANCEL-201` driven turn, for the first such tool call that request did not "
            "already go to, once some tool call advertised `cancel` in that turn (an agent that "
            "never does may not implement the method, and then answers `-32601`), and SKIPPED "
            "when the gate does not hold or no such tool call was live. A result is a race, and "
            "SKIPPED, when the tool call started advertising `cancel` after the request was sent, "
            "up to a short grace period after the response; a tool call that turned final "
            "meanwhile is still rejected (\"already final\"). A result otherwise, or no response "
            "within half the run's per-response timeout, FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:446,462,465; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `tool_call/cancel` for a live tool call that does not advertise "
            "`cancel` (`ACP-TOOLCANCEL-208`'s request) uses `-32602` (Invalid params). The "
            "sentence naming the code carries no RFC keyword, so the code is ADVISORY while the "
            "rejection itself is not. SKIPs when that request was not made or was not rejected "
            "(`ACP-TOOLCANCEL-208`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:465"),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-210",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` sent again for a tool call whose first request was accepted "
            "(`ACP-TOOLCANCEL-201`) and which has since reached a final status is rejected with "
            "an error, not answered with a result (\"This includes a request that the Client "
            "sends again after the first one was accepted and the tool call has since reached a "
            "final status\"; declarative, no RFC keyword). The code is judged separately "
            "(`ACP-TOOLCANCEL-211`). Sent only when the tool call no longer advertises `cancel`, "
            "so the probe breaks the client rule that the request is sent only for a tool call "
            "that currently advertises `capabilities.cancel`, because the spec defines the "
            "agent's answer to exactly this request; a tool call that still advertises `cancel` "
            "is `ACP-TOOLCANCEL-204`'s request instead. Gated by `inferred:toolCallCancel` "
            "(documentation-only): sent during the `ACP-TOOLCANCEL-201` driven turn, and the "
            "test SKIPs itself unless that request was accepted and confirmed (a final status "
            "arrived). A result, or no response within half the run's per-response timeout, "
            "FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:462,464-465; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of a repeated `tool_call/cancel` for a tool call that has since "
            "reached a final status (`ACP-TOOLCANCEL-210`'s request) uses `-32602` (Invalid "
            "params). The sentence naming the code carries no RFC keyword, so the code is "
            "ADVISORY while the rejection itself is not. SKIPs when that request was not made "
            "or was not rejected (`ACP-TOOLCANCEL-210`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:465"),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-212",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` that names a session no one created gets error `-32002` with "
            "`data.sessionId` set to the requested id, never `-32602` (the code for an item "
            "that is unknown, final or not cancellable) and never a result: the session is "
            "checked before the tool call. Sent with the id of the tool call the `ACP-TOOLCANCEL-201` "
            "request went to, so the tool call is real and only the session is wrong. The probe "
            "breaks the client rule that the request goes to an item that advertises `cancel` "
            "in the prompted session, because the spec defines the answer. Gated by "
            "`inferred:toolCallCancel` (documentation-only) like `ACP-TOOLCANCEL-201`: sent during its "
            "driven turn, once an item of the kind advertised `cancel` and the main request was "
            "answered, and SKIPPED when it was not. Judged with the same assertion as "
            "`ACP-ERROR-003`. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:56,58; docs/protocol/v2/draft/error.mdx:46; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest"
        ),
    ),
    Requirement(
        id="ACP-TOOLCANCEL-203",
        tier=Tier.CAPABILITY,
        capability="inferred:toolCallCancel",
        text=(
            "`tool_call/cancel` sent with a child session's `sessionId` for a child tool call that "
            "currently advertises `capabilities.cancel` and is not final is accepted and "
            "confirmed like a tool call of the prompted session (`ACP-TOOLCANCEL-201/202`): an "
            "empty result, then a `tool_call_update` that gives it a final status. `sessionId` is "
            "the session that reports the tool call, and the tool call's own `cancel` enables the "
            "request even when the child advertises no `cancel`. The docs state this as the rule "
            "without an RFC keyword, and no `initialize` marker announces it, so the row is "
            "CAPABILITY and gated by `inferred:toolCallCancel` (documentation-only). A separate "
            "row from 201/202 because the prompted-session driver does not follow a child's "
            "items: judged over the driven turn that also exercises the child cancel "
            "(`ACP-SUBAGENT-016`), for the first child tool call that advertises `cancel` while "
            "live, so a defect in routing by the child's `sessionId` fails exactly this row. "
            "SKIPs when no child tool call advertises `cancel` while live, or it was already "
            "final (or no longer advertising `cancel`) when the agent read the request, judged "
            "like `ACP-TOOLCANCEL-201`: a `-32602` with that evidence is a race, any other "
            "error FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:373,378; "
            "docs/protocol/v2/draft/tool-calls.mdx:446,462-464; "
            "schema/v2/schema.unstable.json#/$defs/CancelToolCallRequest; "
            "docs/rfds/subagents.mdx:1078-1081 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-201",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "A terminal that currently advertises `capabilities.cancel` (an object) and has no "
            "`exitStatus` accepts `terminal/cancel`: the agent answers it with an empty result, "
            "not an error. Same encoding as `ACP-TOOLCANCEL-201`: no RFC keyword and no "
            "`initialize` marker, so the row is CAPABILITY, gated by `inferred:terminalCancel` "
            "(documentation-only) and SKIPPED when no terminal advertises `cancel` while running "
            "during the driven turn. The TCK sends the request only for such a terminal. A "
            "`-32602` is the documented answer for a terminal that has already exited or is not "
            "cancellable, so one that comes with (before or shortly after) the terminal's own "
            "`exitStatus`, or with the agent no longer advertising `cancel`, is a race and not "
            "judged. Any other error, or a `-32602` for a terminal that keeps running and "
            "advertising `cancel`, FAILs. `terminal/cancel` stops a real process; the TCK then "
            "sends `session/cancel` so no work is left running."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:604,618-620; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalResponse"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-202",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "After it accepted `terminal/cancel`, the agent confirms with a `terminal_update` "
            "that sets `exitStatus` for that terminal. Gated by `inferred:terminalCancel` like "
            "`ACP-TERMCANCEL-201`; SKIPPED when no cancel was accepted. The `exitStatus` must "
            "arrive within half the run's per-response timeout."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:620; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-204",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` for a terminal that reported `exitStatus` but still advertises "
            "`capabilities.cancel` is rejected with an error, not answered with a result "
            "(\"The Agent responds with `-32602` if the terminal is unknown, has already "
            "exited, or is not cancellable\"; declarative, no RFC keyword). The code is judged "
            "separately (`ACP-TERMCANCEL-205`). Same encoding as `ACP-TOOLCANCEL-204`: the "
            "client may send the request while the advertisement stands (the agent SHOULD have "
            "stopped it, `ACP-PATCH-212`), gated by `inferred:terminalCancel` "
            "(documentation-only), and SKIPPED unless a terminal has exited while still "
            "advertising `cancel` during the `ACP-TERMCANCEL-201` driven turn. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:604,618,621; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-205",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `terminal/cancel` for a terminal that has exited but still "
            "advertises `cancel` (`ACP-TERMCANCEL-204`'s request) uses `-32602` (Invalid "
            "params). The sentence naming the code carries no RFC keyword, so the code is "
            "ADVISORY while the rejection itself is not. SKIPs when that request was not made "
            "or was not rejected (`ACP-TERMCANCEL-204`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:621"),
    ),
    Requirement(
        id="ACP-TERMCANCEL-206",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` with the prompted session's `sessionId` and a `terminalId` no "
            "update announced (`_tck_unknown_terminal`) is rejected with an error, not answered "
            "with a result (\"The Agent responds with `-32602` if the terminal is unknown, has "
            "already exited, or is not cancellable\"; declarative, no RFC keyword). The code is "
            "judged separately (`ACP-TERMCANCEL-207`). Same encoding as `ACP-TOOLCANCEL-206`: the "
            "probe breaks the client rule that the request is sent only for a terminal that "
            "currently advertises `capabilities.cancel`, because the spec defines the agent's "
            "answer to it; gated by `inferred:terminalCancel` (documentation-only), sent during "
            "the `ACP-TERMCANCEL-201` driven turn, and SKIPPED unless some terminal advertised "
            "`cancel` at any point in that turn. No response within half the run's per-response "
            "timeout FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:618,621; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-207",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `terminal/cancel` for an unknown terminal (`ACP-TERMCANCEL-206`'s "
            "request) uses `-32602` (Invalid params). The sentence naming the code carries no RFC "
            "keyword, so the code is ADVISORY while the rejection itself is not. SKIPs when that "
            "request was not made or was not rejected (`ACP-TERMCANCEL-206`'s concern). v2-only "
            "(`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:621"),
    ),
    Requirement(
        id="ACP-TERMCANCEL-208",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` with the prompted session's `sessionId` for a terminal that has "
            "not reported `exitStatus` and does not currently advertise `capabilities.cancel` "
            "is rejected with an error, not answered with a result (\"The Agent responds with "
            "`-32602` if the terminal is unknown, has already exited, or is not cancellable\"; "
            "declarative, no RFC keyword). The code is judged separately (`ACP-TERMCANCEL-209`). "
            "Same encoding as `ACP-TOOLCANCEL-208`: the probe breaks the client rule that the "
            "request is sent only for a terminal that currently advertises `capabilities.cancel`, "
            "because the spec defines the agent's answer to it; gated by "
            "`inferred:terminalCancel` (documentation-only), sent during the "
            "`ACP-TERMCANCEL-201` driven turn for the first such terminal that request did not "
            "already go to, once some terminal advertised `cancel` in that turn, and SKIPPED "
            "when the gate does not hold, no such terminal was running, or the terminal started "
            "advertising `cancel` as the request crossed (a result is then legitimate). A result "
            "otherwise, or no response within half the run's per-response timeout, FAILs. "
            "v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:591,604,618,621; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-209",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of `terminal/cancel` for a running terminal that does not advertise "
            "`cancel` (`ACP-TERMCANCEL-208`'s request) uses `-32602` (Invalid params). The "
            "sentence naming the code carries no RFC keyword, so the code is ADVISORY while the "
            "rejection itself is not. SKIPs when that request was not made or was not rejected "
            "(`ACP-TERMCANCEL-208`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:621"),
    ),
    Requirement(
        id="ACP-TERMCANCEL-210",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` sent again for a terminal whose first request was accepted "
            "(`ACP-TERMCANCEL-201`) and which has since reported `exitStatus` is rejected with an "
            "error, not answered with a result (\"This includes a request that the Client sends "
            "again after the first one was accepted and the process has since exited\"; "
            "declarative, no RFC keyword). The code is judged separately (`ACP-TERMCANCEL-211`). "
            "Same encoding as `ACP-TOOLCANCEL-210`: sent only when the terminal no longer "
            "advertises `cancel` (breaking the client rule at tool-calls.mdx:618 because tool-calls.mdx:621 defines the "
            "answer; a terminal that still advertises it is `ACP-TERMCANCEL-204`'s request), "
            "gated by `inferred:terminalCancel` (documentation-only), and SKIPPED unless the "
            "`ACP-TERMCANCEL-201` request was accepted and confirmed. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/tool-calls.mdx:618,620-621; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-211",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "The rejection of a repeated `terminal/cancel` for a terminal that has since "
            "reported `exitStatus` (`ACP-TERMCANCEL-210`'s request) uses `-32602` (Invalid "
            "params). The sentence naming the code carries no RFC keyword, so the code is "
            "ADVISORY while the rejection itself is not. SKIPs when that request was not made "
            "or was not rejected (`ACP-TERMCANCEL-210`'s concern). v2-only (`2xx`)."
        ),
        citation=_cite("docs/protocol/v2/draft/tool-calls.mdx:621"),
    ),
    Requirement(
        id="ACP-TERMCANCEL-212",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` that names a session no one created gets error `-32002` with "
            "`data.sessionId` set to the requested id, never `-32602` (the code for an item "
            "that is unknown, final or not cancellable) and never a result: the session is "
            "checked before the terminal. Sent with the id of the terminal the `ACP-TERMCANCEL-201` "
            "request went to, so the terminal is real and only the session is wrong. The probe "
            "breaks the client rule that the request goes to an item that advertises `cancel` "
            "in the prompted session, because the spec defines the answer. Gated by "
            "`inferred:terminalCancel` (documentation-only) like `ACP-TERMCANCEL-201`: sent during its "
            "driven turn, once an item of the kind advertised `cancel` and the main request was "
            "answered, and SKIPPED when it was not. Judged with the same assertion as "
            "`ACP-ERROR-003`. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:56,58; docs/protocol/v2/draft/error.mdx:46; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest"
        ),
    ),
    Requirement(
        id="ACP-TERMCANCEL-203",
        tier=Tier.CAPABILITY,
        capability="inferred:terminalCancel",
        text=(
            "`terminal/cancel` sent with a child session's `sessionId` for a child terminal that "
            "currently advertises `capabilities.cancel` and has no `exitStatus` is accepted and "
            "confirmed like a terminal of the prompted session (`ACP-TERMCANCEL-201/202`): an "
            "empty result, then a `terminal_update` that sets `exitStatus`. `sessionId` is the "
            "session that reports the terminal, and the terminal's own `cancel` enables the "
            "request even when the child advertises no `cancel`. Same encoding and separate-row "
            "reason as `ACP-TOOLCANCEL-203`: CAPABILITY, gated by `inferred:terminalCancel` "
            "(documentation-only), judged over the child-cancel driven turn for the first child "
            "terminal that advertises `cancel` while running; SKIPs when none does, or it had "
            "already exited (or stopped advertising `cancel`) when the agent read the request, "
            "judged like `ACP-TERMCANCEL-201`: a `-32602` with that evidence is a race, any "
            "other error FAILs. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/subagents.mdx:373,378; "
            "docs/protocol/v2/draft/tool-calls.mdx:604,618-620; "
            "schema/v2/schema.unstable.json#/$defs/CancelTerminalRequest; "
            "docs/rfds/subagents.mdx:1078-1081 (Completed RFD)"
        ),
    ),
    Requirement(
        id="ACP-CONTENT-201",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Each `sizes` entry of an icon in an agent-authored `resource_link` block (agent "
            "message and thought, tool-call content, compaction summary, prompt suggestion; not "
            "user messages) is `WxH` (digits, e.g. `48x48`) or `any`. ADVISORY: the schema says "
            "\"SHOULD\". Passive over a driven turn; SKIPs when the agent sent no icon with "
            "`sizes`, and on a `-32000` or login that never answers, without `AUTH-GATED:`. "
            "v2-only (`2xx`)."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/Icon/properties/sizes; "
            "docs/protocol/v2/draft/content.mdx:236-240"
        ),
    ),
    Requirement(
        id="ACP-CONTENT-202",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A string `annotations.lastModified` on an agent-authored content block (as above) "
            "is an ISO 8601 date or date-time such as `2025-01-12T15:00:58Z`, at any precision "
            "(`2025`, `2025-01`, `2025-01-12`, with or without a time and offset). ADVISORY: the "
            "statement carries no RFC keyword (tiered case by case, `docs/requirements.md`). "
            "`null` or an omitted value is not judged. Passive over a driven turn; SKIPs when the "
            "agent sent none, and on a `-32000` or login that never answers, without "
            "`AUTH-GATED:`. v2-only (`2xx`)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/content.mdx:42; "
            "schema/v2/schema.unstable.json#/$defs/Annotations/properties/lastModified"
        ),
    ),
    Requirement(
        id="ACP-ENUM-201",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Every value the agent emits at an open-enum site is a defined constant or begins "
            "with `_`: extensions MUST NOT define custom non-underscore values wherever the "
            "schema has a fallback branch (which accepts any string, so schema validation can't "
            "catch it). Sites checked: `session/update`'s `sessionUpdate` discriminator, "
            "`state_update.state`, `tool_call_update` (and a permission request's "
            "`subject.toolCall`) `kind`/`status`, tool-call content `type` (on "
            "`tool_call_update`, on a chunk's single `content` object, and on a `subject.toolCall`), "
            "`diff` content's `changes[].operation`/`changes[].fileType`/`patch.format`, "
            "`plan_update`'s `plan.type` and plan entries' `priority`/`status`, "
            "`available_commands_update` commands' `type`, a defined state's `background[].type`, "
            "`cursor_update`'s `anchor.type`/`anchor.position`, `session/request_permission` "
            "options' `kind` and `subject.type` (the permission sites are only observable if "
            "the agent asks for permission), and on every agent-authored content block (agent "
            "message and thought, tool-call content, compaction summary, prompt suggestion; not "
            "user messages) its `type`, the `Role`s of `annotations.audience` and the "
            "`IconTheme` of each `icons[].theme`. A curated, non-exhaustive subset of the "
            "schema's open-enum sites."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:238-243; "
            "docs/protocol/v2/draft/content.mdx:32,38; "
            "docs/protocol/v2/draft/tool-calls.mdx:77,263-269,377,425,678,699-700,714-715; "
            "docs/protocol/v2/draft/agent-plan.mdx:125,146,158; "
            "docs/protocol/v2/draft/slash-commands.mdx:113; "
            "docs/protocol/v2/draft/prompt-lifecycle.mdx:223,1008; "
            "schema/v2/schema.unstable.json#/$defs/BackgroundWork; "
            "schema/v2/schema.unstable.json#/$defs/ContentBlock; "
            "schema/v2/schema.unstable.json#/$defs/Role; "
            "schema/v2/schema.unstable.json#/$defs/IconTheme; "
            "schema/v2/schema.unstable.json#/$defs/CursorAnchor; "
            "schema/v2/schema.unstable.json#/$defs/CursorAnchorPosition; "
            "schema/v2/schema.unstable.json#/$defs/PermissionOptionKind; "
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionSubject"
        ),
    ),
    Requirement(
        id="ACP-ENUM-203",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "A `_`-prefixed value at an open-enum site the client sends (here: "
            "`session/request_permission`'s answered `outcome`, whose schema has an `other` "
            "fallback) is accepted by the agent -- no crash, the prompt is not answered with "
            "`-32602`, and the turn still reaches idle. Only survival is checked; that it is "
            "not treated as approval is `ACP-PERM-204`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:54-58,240,252; "
            "schema/v2/schema.unstable.json#/$defs/RequestPermissionOutcome/anyOf/2"
        ),
    ),
    Requirement(
        id="ACP-ENUM-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A prompt `resource` (embedded context) block whose `resource` carries neither "
            "`text` nor `blob` falls outside a closed site and is rejected with `-32602`, not "
            "accepted. ADVISORY because the rule has no RFC keyword. The test is gated on "
            "`capabilities.session.prompt.embeddedContext`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:245-248; "
            "docs/protocol/v2/draft/error.mdx:31; "
            "schema/v2/schema.unstable.json#/$defs/EmbeddedResourceResource"
        ),
    ),
    Requirement(
        id="ACP-EXT-001",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A `_`-prefixed custom method request receives *some* response -- a result, or "
            "an error with any code. The `-32601` code specifically is `ACP-JSONRPC-004`'s "
            "separate concern."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:168,177,190,234; "
            "docs/protocol/v2/draft/overview.mdx:329 (JSON-RPC 2.0 §4: every request gets a response)"
        ),
    ),
    Requirement(
        id="ACP-META-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A `session/prompt` request carrying a `_meta` object is accepted -- the turn "
            "still proceeds normally. Re-cited from v1 unchanged: `PromptRequest._meta` "
            "still exists in v2."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:75,77,100-105,107"),
    ),
    Requirement(
        id="ACP-META-201",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every `_meta` value the agent emits, anywhere in the transcript, is a JSON "
            "object or `null` -- never a string/array/number. New in v2; every `_meta` site "
            "in the schema is typed `[\"object\", \"null\"]`."
        ),
        citation=_cite(
            "schema/v2/schema.unstable.json#/$defs/UpdateSessionNotification/properties/_meta"
        ),
    ),
    Requirement(
        id="ACP-META-002",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "Wherever the agent emits a `_meta` object with a root `traceparent`, `tracestate` "
            "or `baggage` key during an ordinary `session/new` + `session/prompt` exchange, "
            "the value is in the corresponding W3C format. `traceparent` is checked against "
            "the Trace Context grammar; `tracestate` and `baggage` are only checked to be "
            "strings. A `null` value is a metadata-patch removal (`extensibility.mdx:111-118`), not a value, and "
            "is not judged. SKIPs when the agent emits none of these keys."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:100-103,111-118"),
    ),
    Requirement(
        id="ACP-META-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every key of a `_meta` object the agent authors on an ACP-defined object (the "
            "`initialize` result's `capabilities` tree, response results, request/notification "
            "params, and a `session/update`'s `update`) is `traceparent`/`tracestate`/"
            "`baggage` or carries a reverse-DNS prefix ending in `/` whose second label is not "
            "`agentclientprotocol`: unprefixed keys and those prefixes are reserved for ACP "
            "(extension keys SHOULD be namespaced). `_meta` inside content blocks and tool "
            "output is not checked, since forwarded MCP content keeps MCP's own keys. SKIPs "
            "when the agent emits no `_meta` at those positions. The test is gated on "
            "`capabilities.session`."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:105,262"),
    ),
    Requirement(
        id="ACP-EXT-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An unrecognized `_`-prefixed *notification* sent to the agent gets no response "
            "and causes no crash (SHOULD-ignore) -- the v2 analogue of v1's "
            "`answers_notifications.py` defect pattern, generalised from `session/cancel` "
            "specifically to any custom notification. The same holds for `mcp/message` "
            "notifications (the unstable MCP-over-ACP envelope, well-formed and malformed) "
            "sent to an agent that does not advertise `capabilities.session.mcp.acp`, which "
            "has not recognized the method; those probes break client rules on purpose (the "
            "envelope is for an active request on a declared `acp` server, and `requestId` "
            "and `method` are required) because the spec defines how an agent treats a "
            "notification it does not recognize, and that probe SKIPs when `acp` is "
            "advertised."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:234"),
    ),
    Requirement(
        id="ACP-EXT-202",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Vendor extensions the agent advertises live under `initialize` -> "
            "`result.capabilities._meta`, not as an unrecognized root key of `capabilities` "
            "itself."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:256-264"),
    ),
    Requirement(
        id="ACP-EXT-204",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "The agent ignores unknown fields in the client's `initialize` params -- at the "
            "`capabilities` root, nested under `capabilities.auth`, and in `info` -- rather than "
            "rejecting the request, and an unknown field advertises nothing (no `type: "
            "\"terminal\"` auth method appears). The probe names are not `_`-prefixed, so they "
            "stand in for fields of a future ACP revision."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/initialization.mdx:156; "
            "docs/protocol/v2/draft/extensibility.mdx:54-55,160"
        ),
    ),
    Requirement(
        id="ACP-EXT-203",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "An unrecognized `$/`-prefixed protocol-level notification (standing in for one "
            "from a later ACP version) sent to the agent gets no response and causes no crash "
            "(SHOULD ignore)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/extensibility.mdx:168,234; "
            "docs/protocol/v2/draft/error.mdx:44"
        ),
    ),
    Requirement(
        id="ACP-ERROR-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "A JSON-RPC error's `message` is a non-empty, single-line string, and its "
            "optional `data` is well-formed JSON."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:6-10; docs/protocol/v2/draft/overview.mdx:329-333; "
            "schema/v2/schema.unstable.json#/$defs/Error"
        ),
    ),
    Requirement(
        id="ACP-ERROR-003",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/prompt` naming a session that does not exist, or that this connection "
            "already closed, gets error `-32002` with `data.sessionId` set to the requested id. "
            "The schema's `Other` error-data branch accepts anything, so `data.sessionId` is "
            "checked by hand."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:56-58; docs/protocol/v2/draft/session-setup.mdx:48-52; "
            "schema/v2/schema.unstable.json#/$defs/SessionNotFoundErrorData"
        ),
    ),
    Requirement(
        id="ACP-ERROR-004",
        tier=Tier.CAPABILITY,
        capability="capabilities.session",
        text=(
            "`session/set_config_option` naming a never-created session (probed when "
            "`session/new` returned `configOptions`), and `session/resume` of a `sessionId` the "
            "agent never created (a nonce id with the TCK's own `cwd`), get error `-32002` with "
            "`data.sessionId` set to the requested id, never a silent create-and-succeed. "
            "Judged with the same assertion as `ACP-ERROR-003`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:56-58; docs/protocol/v2/draft/session-setup.mdx:48-52; "
            "schema/v2/schema.unstable.json#/$defs/SessionNotFoundErrorData"
        ),
    ),
    Requirement(
        id="ACP-ERROR-006",
        tier=Tier.MANDATORY,
        capability=None,
        text=(
            "A standard method gated on a capability the agent did not advertise gets error "
            "`-32601`. Sent only for what is not advertised: the `session/*` baseline "
            "(`capabilities.session`), `session/delete`, `session/archive`/`session/unarchive`, "
            "`session/fork`, `session/options`, `providers/list`, `auth/status` "
            "(`capabilities.auth.status`), `session/set_title` (`capabilities.session.title`), "
            "`quota/status` (`capabilities.quota`) and `session/status` "
            "(`capabilities.session.status`). "
            "A `-32000` reply FAILs, since an unadvertised method has no authentication surface. "
            "SKIPs when every probed capability is advertised."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:44,74; docs/protocol/v2/draft/overview.mdx:63,153-154; "
            "docs/protocol/v2/draft/overview.mdx:129-135,157-163,365,367; "
            "docs/protocol/v2/draft/initialization.mdx:300-305,314-319,354-360,384; "
            "docs/protocol/v2/draft/session-config-options.mdx:485"
        ),
    ),
    Requirement(
        id="ACP-ERROR-008",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "Every error `code` the agent returns in `-32768..-32000` or `-32899..-32800` is one "
            "ACP defines (`ErrorCode`'s named members, which include the unstable `-32003` "
            "(Quota exceeded) and `-32004` (Overloaded)); implementation-specific errors use codes "
            "outside those ranges. Sampled from the error replies to an unrecognised method, "
            "and, when `capabilities.session` is advertised, a `session/new` missing `cwd` and a "
            "`session/prompt` for an unknown session; passes vacuously if no probe yields an error."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:38,75-76; schema/v2/schema.unstable.json#/$defs/ErrorCode"
        ),
    ),
    Requirement(
        id="ACP-ERROR-204",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "If the agent answers a non-JSON stdin line, the answer is an error response with "
            "`code: -32700` and `id: null`. Conditional: SKIPs when the agent stays silent or "
            "exits, since no rule obliges a reply and the probe itself breaks a client MUST NOT."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:28; docs/protocol/v2/draft/transports.mdx:24; "
            "schema/v2/schema.unstable.json#/$defs/AgentResponse"
        ),
    ),
    Requirement(
        id="ACP-SHUTDOWN-001",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "After the client closes stdin, the agent treats end of input as the end of the "
            "connection and SHOULD exit once it has finished or stopped its work, without "
            "needing SIGTERM/SIGKILL."
        ),
        citation=_cite("docs/protocol/v2/draft/transports.mdx:43"),
    ),
    Requirement(
        id="ACP-SCHEMA-002",
        tier=Tier.ADVISORY,
        capability=None,
        text=(
            "No agent-authored request/notification `params` or response `result` carries an "
            "unrecognized root-level key. Re-cited from v1, with a v2-specific carve-out: "
            "unknown-root-key detection is skipped for any object matched by an `other` "
            "fallback branch, since an unknown/`_`-prefixed variant is by construction not "
            "\"a type that's part of the specification\" -- already implemented in "
            "`tck.v2.validation.find_unknown_root_keys`."
        ),
        citation=_cite("docs/protocol/v2/draft/extensibility.mdx:107,238-245"),
    ),
    Requirement(
        id="ACP-STDERR-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Stderr byte count is recorded for a human reading the report. The agent MAY "
            "write UTF-8 logging to stderr, so there is nothing to assert."
        ),
        citation=_cite("docs/protocol/v2/draft/transports.mdx:22"),
    ),
    Requirement(
        id="ACP-INFO-PARSE-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Behaviour on a malformed (non-JSON) stdin line is recorded, never asserted. "
            "`error.mdx` assigns `-32700` to non-JSON input but requires no reply, and the "
            "client MUST NOT send such a line; the shape of a reply the agent chooses to send "
            "is `ACP-ERROR-204`."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:28; docs/protocol/v2/draft/transports.mdx:24 "
            "(the client MUST NOT send this, so agent behaviour is undefined)"
        ),
    ),
    Requirement(
        id="ACP-INFO-INVALIDREQ-001",
        tier=Tier.INFORMATIONAL,
        capability=None,
        text=(
            "Behaviour on a structurally-invalid (well-formed JSON, not a valid JSON-RPC "
            "envelope) request line is recorded, never asserted. `error.mdx` assigns `-32600` "
            "to a message that is not a valid request object but requires no reply, and the "
            "client MUST NOT send one; reference SDKs disagree (rust-sdk replies `-32600`, "
            "python-sdk stays silent)."
        ),
        citation=_cite(
            "docs/protocol/v2/draft/error.mdx:29; docs/protocol/v2/draft/transports.mdx:24 "
            "(the client MUST NOT send this, so agent behaviour is undefined)"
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
