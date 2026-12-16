"""Minimal, conforming ACP v2 agent used to cross-check the TCK's v2 suite against the
upstream Python reference SDK's `acp.experimental.v2` runtime (there is no upstream v2 example
agent to reuse in the SDK's `examples/`, unlike v1's `examples/echo_agent.py`).

Implements the full 7-method v2 session baseline (`session/new`, `session/list`,
`session/resume`, `session/close`, `session/prompt`, `session/cancel`, plus the
`session/update` notifications a prompt turn sends) rather than just the `new`/`prompt`/`cancel`
subset a literal reading of the task might suggest: advertising `capabilities.session` (even
`{}`) commits an agent to that whole baseline, so a stub that only implemented
new/prompt/cancel would self-inflict FAILs on the
CAPABILITY-tier ACP-LIST-2xx/ACP-RESUME-2xx/ACP-CLOSE-2xx families instead of leaving them a
clean, honest FAIL/PASS signal about the *reference SDK*.

Deliberately does NOT advertise `capabilities.session.delete` or
`capabilities.session.additionalDirectories` -- those are separately-gated sub-capabilities this
fixture does not implement, so the corresponding tests SKIP (not advertised) rather than FAIL.

Cancellation: a prompt whose sole text block is exactly "wait_for_cancel" withholds its
`idle` state update until `session/cancel` arrives (or a generous internal fallback elapses),
mirroring the v1 fixture catalogue's `__hang__` convention and the `--cancel-prompt
wait_for_cancel` value `run.sh` already uses for the Rust v2 leg.

A prompt sent while another turn of the session is still working starts its own turn beside it
(it is inserted right away); the session reports `idle` only when the last of its turns ends, so
the session never looks idle while earlier work still waits.
"""

import asyncio
from typing import Any
from uuid import uuid4

from acp.exceptions import RequestError
from acp.experimental.v2 import run_agent
from acp.experimental.v2.interfaces import Client
from acp.experimental.v2.schema import (
    AgentCapabilities,
    AgentMessageChunk,
    AudioContentBlock,
    CloseSessionResponse,
    EmbeddedResourceContentBlock,
    HttpMcpServer,
    Implementation,
    InitializeResponse,
    ImageContentBlock,
    ListSessionsResponse,
    NewSessionResponse,
    OtherContentBlock,
    OtherSessionUpdate,
    AcpMcpServer,
    PromptResponse,
    ResourceContentBlock,
    ResumeSessionResponse,
    RunningSessionStateUpdate,
    SessionCapabilities,
    SessionInfo,
    StdioMcpServer,
    IdleSessionStateUpdate,
    TextContentBlock,
    UserMessageUpdate,
)

# Internal fallback so a `wait_for_cancel` turn can't hang the process forever if
# `session/cancel` never arrives (e.g. the TCK's own watchdog fires first and just kills the
# process anyway) -- well above any --timeout/--test-timeout a real cross-check run would use.
_CANCEL_FALLBACK_SECONDS = 60.0


class V2CrossCheckAgent:
    def __init__(self) -> None:
        self._conn: Client | None = None
        # session_id -> {"cwd": str, "additional_directories": list[str] | None}
        self._sessions: dict[str, dict[str, Any]] = {}
        # session_id -> one asyncio.Event per turn in flight (a prompt sent mid-turn starts a
        # second one); cancel_session() sets them all, close_session() too
        self._cancel_events: dict[str, set[asyncio.Event]] = {}
        # session_id -> the tasks running that session's turns
        self._turns: dict[str, set[asyncio.Task[None]]] = {}
        # session_id -> how many of its turns have not yet ended; only the one that brings it to
        # zero reports the session `idle`
        self._unfinished: dict[str, int] = {}

    def on_connect(self, conn: Client) -> None:
        self._conn = conn

    async def initialize(
        self,
        protocol_version: int,
        info: Implementation,
        capabilities: Any = None,
        **kwargs: Any,
    ) -> InitializeResponse:
        return InitializeResponse(
            protocol_version=protocol_version,
            info=Implementation(name="python-v2-cross-check-agent", version="0.1.0"),
            capabilities=AgentCapabilities(session=SessionCapabilities()),
        )

    async def new_session(
        self,
        cwd: str,
        additional_directories: list[str] | None = None,
        mcp_servers: list[HttpMcpServer | AcpMcpServer | StdioMcpServer] | None = None,
        **kwargs: Any,
    ) -> NewSessionResponse:
        session_id = uuid4().hex
        self._sessions[session_id] = {"cwd": cwd, "additional_directories": additional_directories}
        return NewSessionResponse(session_id=session_id)

    async def list_sessions(self, cwd: str | None = None, cursor: str | None = None, **kwargs: Any) -> ListSessionsResponse:
        infos = [
            SessionInfo(session_id=sid, cwd=data["cwd"], additional_directories=data.get("additional_directories"))
            for sid, data in self._sessions.items()
            if cwd is None or data["cwd"] == cwd
        ]
        return ListSessionsResponse(sessions=infos)

    async def resume_session(
        self,
        session_id: str,
        cwd: str,
        additional_directories: list[str] | None = None,
        mcp_servers: list[HttpMcpServer | AcpMcpServer | StdioMcpServer] | None = None,
        replay_from: Any = None,
        **kwargs: Any,
    ) -> ResumeSessionResponse:
        # Only `start` is a supported cursor; any other well-formed type MUST be rejected with
        # -32602 rather than resumed without replay. A malformed value cannot be rejected here:
        # the rc2 SDK already turned it into `None` (a known ACP-RESUME-208 FAIL, see
        # `run.sh`).
        if replay_from is not None and getattr(replay_from, "type", None) != "start":
            raise RequestError.invalid_params({"details": "unsupported replayFrom cursor type"})
        # No history is retained (no config options either); a resumed session is simply
        # re-registered so later session/prompt or session/close calls against it still work.
        self._sessions[session_id] = {"cwd": cwd, "additional_directories": additional_directories}
        assert self._conn is not None
        if replay_from is not None:
            # An empty history (nothing is retained) still ends its replay with `replay_complete`,
            # before the state snapshot. The SDK's schema predates that update, so it goes out
            # through the open `OtherSessionUpdate` variant.
            await self._conn.session_update(
                session_id=session_id, update=OtherSessionUpdate(session_update="replay_complete")
            )
        # Every successful resume sends a current-state snapshot before responding.
        busy = bool(self._cancel_events.get(session_id))
        await self._conn.session_update(
            session_id=session_id,
            update=RunningSessionStateUpdate() if busy else IdleSessionStateUpdate(),
        )
        return ResumeSessionResponse()

    async def close_session(self, session_id: str, **kwargs: Any) -> CloseSessionResponse:
        self._sessions.pop(session_id, None)
        for event in self._cancel_events.get(session_id, ()):
            event.set()
        # The cancelled turns' final updates and idles must precede the close response.
        for turn in list(self._turns.get(session_id, ())):
            if not turn.done():
                await turn
        return CloseSessionResponse()

    async def prompt(
        self,
        session_id: str,
        prompt: list[
            TextContentBlock
            | ImageContentBlock
            | AudioContentBlock
            | ResourceContentBlock
            | EmbeddedResourceContentBlock
            | OtherContentBlock
        ],
        **kwargs: Any,
    ) -> PromptResponse:
        message_id = uuid4().hex
        # Registered here, not in the task, so the turn is covered by any `session/cancel` read
        # after this prompt and by none read before it (prompt-lifecycle.mdx:1471).
        event = asyncio.Event()
        self._cancel_events.setdefault(session_id, set()).add(event)
        self._unfinished[session_id] = self._unfinished.get(session_id, 0) + 1
        turns = self._turns.setdefault(session_id, set())
        turn = asyncio.create_task(self._run_turn(session_id, message_id, prompt, event))
        turns.add(turn)
        turn.add_done_callback(turns.discard)
        return PromptResponse(message_id=message_id)

    async def cancel_session(self, session_id: str, **kwargs: Any) -> None:
        for event in self._cancel_events.get(session_id, ()):
            event.set()

    async def _run_turn(
        self, session_id: str, message_id: str, prompt: list[Any], event: asyncio.Event
    ) -> None:
        assert self._conn is not None
        conn = self._conn

        texts = [block.text for block in prompt if isinstance(block, TextContentBlock)]
        cancel_requested = texts == ["wait_for_cancel"]

        finished = False
        try:
            # ContentChunk's docstring (and ACP-PROMPT-203) require the agent to echo the
            # inserted user message, identified by the same messageId session/prompt's own
            # response carries, at some point during the turn -- a full-message update (not
            # chunked) is sufficient since the whole prompt is already available up front.
            await conn.session_update(
                session_id=session_id,
                update=UserMessageUpdate(message_id=message_id, content=prompt),
            )
            await conn.session_update(session_id=session_id, update=RunningSessionStateUpdate())

            cancelled = False
            if cancel_requested:
                try:
                    await asyncio.wait_for(event.wait(), timeout=_CANCEL_FALLBACK_SECONDS)
                    cancelled = True
                except asyncio.TimeoutError:
                    cancelled = False
            else:
                for text in texts:
                    if event.is_set():
                        cancelled = True
                        break
                    await conn.session_update(
                        session_id=session_id,
                        update=AgentMessageChunk(message_id=message_id, content=TextContentBlock(text=text)),
                    )
                cancelled = cancelled or event.is_set()

            # A prompt sent mid-turn runs beside the turn still working: the session is idle only
            # once the last of them ends, so an earlier one stays silent.
            finished = True
            if self._finish_turn(session_id) == 0:
                await conn.session_update(
                    session_id=session_id,
                    update=IdleSessionStateUpdate(stop_reason="cancelled" if cancelled else "end_turn"),
                )
        finally:
            self._cancel_events.get(session_id, set()).discard(event)
            if not finished:
                self._finish_turn(session_id)

    def _finish_turn(self, session_id: str) -> int:
        """Count one of `session_id`'s turns as ended; returns how many are still unfinished."""
        remaining = self._unfinished[session_id] - 1
        if remaining:
            self._unfinished[session_id] = remaining
        else:
            del self._unfinished[session_id]
        return remaining


async def main() -> None:
    await run_agent(V2CrossCheckAgent())


if __name__ == "__main__":
    asyncio.run(main())
