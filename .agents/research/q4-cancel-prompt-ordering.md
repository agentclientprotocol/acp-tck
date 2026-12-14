# Can the official SDKs reorder or overlap `session/cancel` and a following `session/prompt`?

**Sources checked:**
- spec: agent-client-protocol @ `6cfd016a` (read via `git show 6cfd016a:…`; the working tree is at `9d075047`, which has `6cfd016a` as an ancestor)
- Rust SDK: acp-rust-sdk @ `dd927ca4` (2026-12-14), crate `agent-client-protocol` 5.9.0. v2 is behind the `unstable_protocol_v2` feature and runs through the same connection core as v1.
- Python SDK: acp-python-sdk @ `9770e8bf` (2026-12-14), `agent-client-protocol` 0.12.1. v2 is `acp.experimental.v2`, which uses the same `acp.connection.Connection` as v1.

**Confidence:** high. The answer comes from reading the dispatch code directly, and the Rust SDK documents the guarantee itself.

## Answer

- **Rust SDK: no reordering and no overlap.** One loop handles incoming messages in wire order. It awaits each `on_receive_request` / `on_receive_notification` callback before it reads the next message. So the agent's `session/cancel` callback has fully returned before the `session/prompt` callback starts. The only exception is work the agent itself moves out of the callback with `cx.spawn`.
- **Python SDK: no reordering, but the handlers do overlap.** The receive loop reads frames in wire order. It starts one asyncio task per notification and two per request (a handler task and a response task). Tasks start in the order they were created, and nothing in the SDK's v2 dispatch path suspends before the user method is called. So `Agent.cancel_session` runs first, up to its first real `await`. After that, `Agent.prompt` for B can start and interleave with it. The SDK never reorders the two messages. But if an agent awaits something inside `cancel_session` before it records the cancel, and B's handler later reads that "cancelling" state, B can be rejected. That is an agent bug under the spec, not SDK reordering.
- **Recommended test design: send `session/cancel` and prompt B back to back, with no gap.** On stdio both arrive on one byte stream, so the spec's "received after" (`prompt-lifecycle.mdx:1471`) is exactly wire order. Neither SDK can turn a conforming agent into a false FAIL. A time gap would only hide real non-conformance, such as the Python pattern above. If you still want slack, 0–50 ms covers all SDK-internal scheduling: Python tasks start within one event-loop iteration, microseconds. Larger gaps do not help. They also risk cancellation finishing (an `idle` update with `cancelled`) before B is sent, and then the test no longer checks "while cancellation is in progress" (`prompt-lifecycle.mdx:1487`). See the testability notes.

## Requirements

| # | Requirement | Tier | Citation |
|---|-------------|------|----------|
| 1 | A `session/prompt` received after `session/cancel` is not cancelled by it. | MUST (it is stated as a fact; the MUST for answering covered prompts with `-32800` sits in the same paragraph) | spec `docs/protocol/v2/draft/prompt-lifecycle.mdx:1471` @6cfd016a |
| 2 | The agent MUST NOT reject the later prompt solely because cancellation is in progress. It may hold the prompt with its response pending. | MUST | spec `docs/protocol/v2/draft/prompt-lifecycle.mdx:1487` @6cfd016a |
| 3 | Held prompts are inserted in the order they were received. | MUST (stated as a fact) | spec `docs/protocol/v2/draft/prompt-lifecycle.mdx:419` @6cfd016a |

The spec does not define what "received" means beyond this. On stdio (one ordered byte stream) the only sensible reading is wire order. This is an interpretation, but nothing in the draft contradicts it.

## Details

### Rust SDK (`acp-rust-sdk`, `src/agent-client-protocol/`)

- **Reading stdin.** `src/jsonrpc/transport_actor.rs:269-279`: `transport_incoming_lines_actor` reads lines one at a time (`while let Some(line_result) = incoming_lines.next().await`). It pushes each parsed frame into a single `mpsc::unbounded_send`, which keeps FIFO order.
- **The dispatch loop.** `src/jsonrpc/incoming_actor.rs:107-319`: `incoming_protocol_actor` is a single `loop`.
  - Requests are handled at `src/jsonrpc/incoming_actor.rs:159-186` and notifications at `src/jsonrpc/incoming_actor.rs:202-226`.
  - Both call `dispatch_dispatch(...).await?` inline, with no spawn, before the next `my_rx.next().await` (`src/jsonrpc/incoming_actor.rs:111`).
- **Handlers are awaited inline.** `src/jsonrpc/incoming_actor.rs:471-621`: `dispatch_dispatch` awaits the user handler chain (`src/jsonrpc/incoming_actor.rs:512-515`), then dynamic handlers (`src/jsonrpc/incoming_actor.rs:534-538`), then the role default (`src/jsonrpc/incoming_actor.rs:561-563`).
  - The typed request handler awaits the user closure at `src/jsonrpc/handlers.rs:122-128`.
  - The typed notification handler does the same at `src/jsonrpc/handlers.rs:250-255`.
- **The documented guarantee.** `src/concepts/ordering.rs:9-15`: "the dispatch loop waits for each handler to complete before processing the next message". `src/concepts/ordering.rs:19-21` and `src/concepts/ordering.rs:43-46` say that `on_receive_*` callbacks hold the loop and that "Messages are processed in the order they arrive". `src/concepts/ordering.rs:139-155` covers `cx.spawn`, which is how work leaves the loop.
- **Parked messages keep FIFO order.** A message that no handler claims can be parked (`src/jsonrpc/incoming_actor.rs:600-617`). It is retried in queue order when a dynamic handler is added (`src/jsonrpc/incoming_actor.rs:333-363`). So even this rare path does not reorder cancel and prompt.
- **No built-in agent-side `session/cancel` handling.** `session/cancel` appears only as a type mapping (`src/schema/v2_impls.rs:188`) and as client-side helpers (`src/session/v2.rs:944-990`, `cancel_active_work`). Agent-side cancel semantics are entirely up to the agent author.
- **`$/cancel_request` cannot reach prompt B.** It is handled per request id (`src/jsonrpc/incoming_actor.rs:494-508`), and B has a new id.

### Python SDK (`acp-python-sdk`, `src/acp/`)

- **v2 wiring.**
  - `experimental/v2/agent.py:240-264`: `run_agent` → `AgentSideConnection`.
  - `experimental/v2/agent.py:61-72` and `experimental/v2/_connection.py:22,31`: `open_connection` builds `acp.connection.Connection` with `_AgentRouter` as the handler.
- **The receive loop.** `connection.py:171-176`: one `while True` loop awaits `self._transport.receive()` (line-by-line `readuntil`, `_transport.py:96`) and calls `_process_message` synchronously.
- **One task per message.** `connection.py:186-203` (`_process_message`):
  - A notification gets `self._tasks.create(self._run_notification(message))` (`connection.py:196`).
  - A request gets a handler task plus a response task (`connection.py:200-202`).
  - `TaskSupervisor.create` is a plain `asyncio.create_task` (`task/supervisor.py:47`). The SDK installs no eager task factory (none found under `src/`).
  - asyncio runs newly created tasks in FIFO order, so the cancel task takes its first step before the prompt task does.
- **The dispatch path does not suspend before the user method.**
  - `experimental/v2/agent.py:38-46`: `_AgentRouter.__call__` calls `await self._state.require(method, lock=not is_notification)`.
  - `require` (`experimental/v2/_initialization.py:113-119`) does `async with self._lock`. An uncontended `asyncio.Lock` is acquired without yielding (a CPython fact, not SDK code), and once the session is initialized it returns at once.
  - `MethodRouter.handle_notification` / `handle_request` (`experimental/v2/_router.py:70-75`, `experimental/v2/_router.py:53-58`) validate synchronously with pydantic and then `await handler(...)`.
  - So the agent's `cancel_session` (`experimental/v2/interfaces.py:143`) starts before `prompt` (`experimental/v2/interfaces.py:138`) and runs alone until its first real suspension point.
- **Where overlap comes from.** Each handler is its own task, so after `cancel_session` first yields, prompt B's handler runs concurrently. The SDK does not serialize per session or per connection.
- **`$/cancel_request`** is handled inline in the receive loop and only by request id (`connection.py:189-191`, `connection.py:241-251`). It cannot affect B.

## Testability notes

- **Back-to-back sends are safe against both SDKs.**
  - With the Rust SDK, a `-32800` on B means the agent's own logic treated B as covered.
  - With the Python SDK, it means the agent's cancel handling leaked into B, either through state or through a race the agent itself created.
  - Both cases are genuine CANCEL-216 failures, because B was received after the cancel.
- **What conforming looks like.** B is answered successfully (or held and answered later) with its `messageId`. If prompt A was still uninserted, A is answered with `-32800`.
- **What non-conforming looks like.** B is answered with `-32800`, or with any error that cites cancellation in progress.
- **Why a gap is a bad idea.**
  - A gap cannot fix agent-internal races. A Python agent that awaits an LLM abort call inside `cancel_session` can take any amount of time.
  - A gap that is too long can let cancellation finish first. To keep the test meaningful, record whether the `idle` / `cancelled` update had arrived before B was written. If it had, the "while cancellation is in progress" part (`prompt-lifecycle.mdx:1487`) was not exercised: report it as not exercised or inconclusive rather than PASS for that aspect. Requirement 1 is still checked either way.
- **What the client cannot see.** Whether the agent held B or inserted it right away is only partly observable, through the timing of B's response compared with the `idle` update.

## Discrepancies

None between spec and SDKs. The two SDKs differ in concurrency model: Rust runs handlers sequentially, Python runs one task per message. Neither one reorders. The spec says nothing about concurrent handler execution inside an agent.

## Open questions

- **Older Rust SDK (hypothesis, not checked).** The legacy pre-5.x `agent-client-protocol` crate, with `AgentSideConnection` and `rpc.rs`, is believed to spawn each incoming message on a local executor, much like Python. I did not check it here because the current crate replaced it. If the TCK has to account for agents pinned to old crate versions, route a separate check.
