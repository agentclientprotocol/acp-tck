# The mock-client prompt driver

Each version's conformance suite drives `session/prompt` through its own `run_prompt` in
`src/tck/v{1,2}/conformance/_helpers.py`. `run_prompt` acts as a minimal ACP client for the length of one turn:

- answers `session/request_permission` per a [policy](#permission-policies). A request carrying another
  session's ID (a subagent's) is answered the same way. What the trigger does to it differs by version. **v2**
  does not cancel it: only the prompted session's foreground requests are answered `cancelled` once the trigger
  has fired, and it is held only in the [child hold mode](#holding-child-requests-v2-only). **v1** answers every
  request `cancelled` once the trigger has fired, whatever its `sessionId`;
- answers every other agent -> client request (`fs/*`, `terminal/*`, `elicitation/create`, ...) with `-32601`,
  because the mock client advertises no `fs`, `terminal` or elicitation capability, and records it in
  `PromptTurn.client_requests_seen`. Five v1 connections advertise one unrelated feature and nothing else, so
  those requests are still answered `-32601` there: the plan rows (`test_plan.py`, `plan`), the prompt-suggestion
  rows (`test_prompt_suggestions.py`, `session.promptSuggestions`), the cursor rows (`test_cursors.py`,
  `session.cursors`), the rewind rows (`rewind_connection`, `session: {cursors: {}, rewind: {}}`: a rewind client
  also advertises `session.cursors`, `docs/protocol/v1/draft/initialization.mdx:326-327`) and the subagent rows
  (`_subagents_connection.py`, `subagents`, one turn of `--subagent-prompt`). Two v2 connections advertise
  one unrelated feature and nothing else, and likewise answer them `-32601`: the prompt-suggestion rows'
  (`test_prompt_suggestions.py`, `session.promptSuggestions`) and the rewind rows' (`rewind_connection`,
  `session.rewind`, `docs/protocol/v2/draft/initialization.mdx:272-277`);
- records `session/update` notifications in wire order;
- optionally fires a trigger mid-turn (`on_cancel` sends `session/cancel`, `on_action` sends another request,
  for example `session/close`). `on_action` is assumed to cancel the foreground work, so once it fired the prompted
  session's permission requests are answered `cancelled`. An action that leaves the turn running passes
  `action_cancels=False` (`request_during_turn`, for `session/set_title`), and its permission requests are then
  answered per the policy until a `session/cancel` is sent;
- raises `AgentTimeout` if the turn does not end within `timeout`.

The two versions are separate, non-shared implementations because their turn-end contracts differ. The code is the
exact contract; read `_helpers.py` before writing a new prompt test. This page records what the code guarantees.

## Turn end

**v1.** The `session/prompt` response *is* the turn's result and carries `stopReason`. `run_prompt` returns when
that response arrives. Every `session/update` it recorded was read before it, off the same stdout stream.

**v2.** The response is only an acceptance receipt (`{messageId}`), and the turn's outcome is learned from
`state_update` notifications for the prompted session (a child session's states never count). `run_prompt`
tracks whether the session is active (`running` or `requires_action`; it starts active if that was the last known
state). Once the response has been read:

- the first `idle` after an active state ends the turn, whatever its `stopReason` (that field is only SHOULD).
  An idle read *before* the response is a candidate that becomes final after `quiet_period(timeout)` with no
  active state; an active state voids it;
- an error response with no active state ends the turn after a short peek finds none. If work is active, the
  driver keeps waiting for the idle the agent still owes;
- fallback for agents that never report an active state: an `idle` carrying a `stopReason` ends the turn after
  `quiet_period(timeout)` with no active state after it and after the response.

`PromptTurn.terminated_by` records which path ended the turn (`idle`, `idle_without_active`, `error`).
A second prompt during a turn is sent raw, as `on_action`; callers serialize prompts per session.

## Permission policies

`session/request_permission` is answered per the `permission` argument. Options are picked by `kind`, never by
position or "first option".

| Policy | Answer |
| --- | --- |
| `allow` (default) | `allow_once`; else `allow_always` (recorded); else `reject_once` (recorded); else the unsatisfiable case below. |
| `reject_once` | `reject_once`; else the unsatisfiable case. |
| `unknown_option` | `selected` with an `optionId` the agent never offered (`_tck_unoffered_option`). |
| `unknown_outcome` (v2 only) | a custom `_`-prefixed outcome (`_tck_unknown`), legal because the outcome is an open enum. |
| `cancelled` | the `cancelled` outcome, without sending `session/cancel`. |
| `error` (v2 only) | a JSON-RPC error `-32603`, not a result: an Agent MUST NOT treat an error response as approval (`docs/protocol/v2/draft/tool-calls.mdx:346`). Never a fallback, and the request is still answered `cancelled` once the TCK has cancelled its session. |
| `stale_option` (v2 only) | for the second or later request of a turn: `selected` with an `optionId` an earlier request of the same session offered and this one does not, which the Agent MUST NOT accept (it matches `optionId` against the options of this request, `docs/protocol/v2/draft/tool-calls.mdx:350`). The first request, and one with no such id, are answered like `allow`; the latter records `STALE_OPTION_UNAVAILABLE` as a fallback, so the test SKIPs. `PromptTurn.stale_option_probes` lists each probe made. |

No policy ever selects a `reject_always`, and only `allow` ever falls back to `allow_always`, because an `*_always`
persists an approval or a standing deny in the operator's own agent. A fallback is recorded as the
`acp_tck_permission_fallback` test property and in `PromptTurn.permission_fallbacks`.

`stale_option` can only probe an agent whose option ids differ between requests. Most agents keep constant ids
(`allow`, `reject`), so against them it SKIPs: no agent MUST do otherwise. The v2 `AsksPermissionAgent` fixture
(`per_request_option_ids=True`, off by default) numbers its ids per request for the self-test.

**Unsatisfiable policy.** When none of the policy's option kinds is offered, the mock client never picks another
option. As a conforming client does before answering a pending request `cancelled`, it sends `session/cancel` for
the prompted session first, then answers `cancelled`. It records a note in `PromptTurn.permission_cancels`, and the
turn drains like any cancelled turn. A test that depends on a specific option kind should SKIP when
`permission_cancels` is set (v1's `test_permissions.py` does); a missing `reject_once` is not a FAIL, since no rule
requires offering one.

A request of another session (a subagent's) never triggers that `session/cancel`: in v1 it would end the prompted
turn, and in v2 a client MUST NOT cancel a subagent that does not advertise `capabilities.cancel` (the driver does not
track which do). Such a request is answered `cancelled` without any `session/cancel` and recorded in
`PromptTurn.permission_fallbacks`, not `permission_cancels`.

**After a cancel.** Once the TCK has sent `session/cancel` for a request's session since the turn began, that
request is answered `cancelled`: a real client resolves a pending prompt that way rather than choosing for the user
(v1 prompt-turn.mdx:832; v2 prompt-lifecycle.mdx:1477; Subagents RFD, "Pending permission and elicitation requests").
This covers the driver's own trigger, and also a `session/cancel` that a driver such as `drive_child_cancel` sent for the
prompted session or for a child on the same connection, whichever session it names. A request of a session nobody
cancelled, such as a sibling's, is still answered per the policy, since cancelling one session does not resolve
another's requests. A cancel from an earlier turn does not count.

**Holding (v2 only).** `hold_permission=True` is a mode, not a policy, and needs a trigger. The trigger fires when the
first foreground `session/request_permission` arrives, and that request is left unanswered, because after
`session/cancel` the agent must stop waiting for it. It is answered `cancelled` only when the agent withdraws it
with `$/cancel_request`, when the turn ends (after a `quiet_period` wait for a late `$/cancel_request`), or when the
deadline passes with the turn still open. `PromptTurn.held_answered_on` records which, so a test can tell "ended once
answered" from "never ended". With `answer_held=False` only the deadline answers it: the caller sends its own late
answer after the turn (`ACP-CANCEL-217`).

### Holding child requests (v2 only)

`hold_children=ChildPermissionHold()` holds every `session/request_permission` that carries another session's ID
(a subagent's), whatever the trigger, and records each as a `HeldRequest` on the object the caller keeps. With a
trigger and no `hold_permission`, the trigger fires when the first one arrives. A held request is answered:

- `cancelled` when the agent withdraws it with `$/cancel_request` (`withdrawn_at` records the index);
- per the policy when the caller calls `release(agent, sessions)`, as a user who answers the prompt would (a late
  answer still resolves its request, v2 subagents.mdx:424);
- at the turn end, after a `quiet_period` wait for a late withdrawal: `cancelled` if the TCK cancelled its session and
  that session then reported its own `idle` with `stopReason: "cancelled"`, else per the policy. Before that idle
  a Client leaves a child's request open (subagents.mdx:423), which the hold follows although
  prompt-lifecycle.mdx:1477 and the Subagents RFD let a Client answer earlier;
- at the deadline, the same way and once. Requests read after the turn end or the deadline are answered as without
  the hold.

`ACP-SUBAGENT-203` (`session/close` once the first child request is held) and the child-cancel driver
(`ACP-SUBAGENT-204`, below) use it.

## Requests outside a turn

Background work, including a subagent's, may ask for permission after a turn's idle, and the agent may wait for the
answer before it answers anything else. Both versions therefore answer like `run_prompt` does, outside a turn too:
`session/request_permission` per the `allow` policy (`cancelled` for a session the TCK sent `session/cancel` for),
anything else `-32601`. Plain reads (`drain_quiet`, `wait_for_response`, `wait_for_message`) stay passive, for the rows
that judge exactly what the agent sends.

- v2: the subagent connection (`test_subagents.py`: one turn, a quiet drain, then `session/list`, `session/new`, and
  `session/resume`, `session/fork` (when advertised), `session/delete` and `session/close` of the children) reads with
  `drain_quiet(..., answer_requests=True)` and `wait_for_response_answering`, which answer like `drive_item_cancel`
  does after a turn.
- v1: `read_answering(agent, seconds, since=, until=)` reads and answers each request through
  `answer_post_turn_requests`. The subagent connection uses it for its drains and the `session/load` wait, and the
  `quiet=` option of `set_title`, `send_rewind` and `request_during_turn` drains with it. The lines it answers stay in
  `agent.pending()`, so the next `run_prompt` skips a pending request whose answer is already in the transcript
  (`request_answered`): the agent gets one response per id, and the request is not counted in that turn's
  `client_requests_seen`. v2's `run_prompt` never reads `pending()`.

## Background-work permission requests (v2 only)

A request whose `subject` names an item in the session's latest `state_update.background` list (a terminal, tool
call or subagent) is background work. `session/cancel` does not cover it, so `run_prompt` never holds it and never
resolves it as cancelled by the trigger: it is always answered per the policy. If the policy cannot be satisfied,
it is answered `cancelled` **without** `session/cancel`, so foreground work is not cancelled by a request that
does not belong to it. A `state_update` that omits `background` leaves no background items known. v1 has no
background list.

## Cancel races

Whether `session/cancel` lands while the turn is still in flight depends on how fast the agent finishes, which the
TCK cannot control. The driver and the tests keep that race from producing a false PASS or FAIL.

**Trigger timing.** The trigger fires on the first `session/update` (v1) or on the first transition to an active
state (v2), or once `cancel_wait` (default 0.5 s) elapses, whichever comes first. Right before firing, the driver
takes a short peek (`cancel_race_peek(timeout)`, between 50 ms and 500 ms) for a turn end already sitting in the
pipe. If one is there, it returns with `cancelled_at_index=None` as if cancel was never sent, so an agent that
finished first is not misreported as having ignored the cancel.

**Which outcomes SKIP** ("cancellation not exercised"; the tests decide, not the driver):

- v1: `cancelled_at_index is None`, or the response is a valid, non-`cancelled` `stopReason` that arrived within
  `quiet_period(timeout)` of the cancel.
- v2 (`skip_if_turn_end_race_not_exercised`): the trigger was never sent; or the prompt was answered with an error
  before the trigger was sent; or the turn-ending idle arrived within `quiet_period(timeout)` of the trigger with a
  stop reason the agent could plausibly have reached on its own (`end_turn`, `max_tokens`, `max_turn_requests`,
  `refusal`, a `_`-prefixed value, or none). `error` is never excused: reporting an abort as `error` is the defect
  the spec singles out.

Anything else is judged normally: `cancelled` passes; an error or a late non-`cancelled` stop reason fails.
`quiet_period(timeout)` is `timeout / 10` clamped to 0.5-2.0 s.
`--cancel-prompt TEXT` gives a real agent enough work to still be in flight when the trigger lands.

## A prompt right after `session/cancel` (v2 only)

`prompt_after_cancel` drives a prompt B that is received after `session/cancel`, which that cancel does not cover
(`docs/protocol/v2/draft/prompt-lifecycle.mdx:1471`); the Agent MUST NOT reject it only because cancellation is in
progress, and may hold it with its response pending (`docs/protocol/v2/draft/prompt-lifecycle.mdx:1487`). The first
prompt (the cancel prompt) goes through `run_prompt` with B as its `on_action`. On the first active state the driver
writes `session/cancel` and B back to back, with no await and no gap between the writes: on stdio the agent reads them
in wire order, which is what "received after" means, and neither official SDK reorders them. A gap would only hide
an agent that mishandles the race, and could let the cancel finish first. Afterwards the driver reads for up to
`timeout` for B's response and, if B was accepted, B's turn-ending `idle`, answering agent requests as it does after a
turn (`allow`, and not `cancelled`: the cancel no longer applies to B).

`PromptAfterCancel` returns B's id and response and the transcript indices of the cancel, B's write, the first
`cancelled` idle and B's turn-ending idle (`None` for one that never came), plus:

- `cancel_exercised`: the session was `running`/`requires_action` when `session/cancel` was written. A turn the agent
  finished on its own just before it read the cancel looks the same, so a test applies the race window
  (`skip_if_turn_end_race_not_exercised`) to `turn`;
- `idle_before_b_sent`: the cancelled idle was read before B was written. Then B was not sent while cancellation was in
  progress, and only "a prompt received after the cancel is not cancelled by it" is exercised, not the "in progress"
  part, which a test reports as not exercised. With the writes back to back the TCK reads nothing in between, so this is
  true only if a line was recorded between them. An agent that finishes cancelling before it reads B cannot be told
  from one that holds B, so a client never sees "in progress" directly.

## Cancelling a single item (v2 only)

`ACP-TOOLCANCEL-*` and `ACP-TERMCANCEL-*` use `drive_item_cancel` instead of `run_prompt`'s trigger. It sends
`--cancel-prompt` (so those rows SKIP against an agent whose turn offers nothing cancellable; the default essay
prompt essentially never does) and reads the turn in wire order, tracking each tool call's and terminal's
`capabilities.cancel` with the patch rules. Then:

- for the first tool call and the first terminal that advertise `cancel` while not final, it sends `tool_call/cancel` /
  `terminal/cancel` (this main request never goes to an item that does not currently advertise it) and waits `timeout / 2` for the response
  and the confirming final update. A `-32602` is not a rejection when the item's final update, or the agent's
  withdrawal of `cancel`, arrives before it or within `quiet_period(timeout)` after it; any other error is. The next
  live item is tried after such a race;
- for the first item that is final yet still advertises `cancel`, it sends one further request, which must be rejected
  (`-204`/`-205` rows);
- once an item of a kind has advertised `cancel` at any point in the turn, it sends one request of that kind for an id
  no update announced (`_tck_unknown_tool_call` / `_tck_unknown_terminal`), which must be rejected (`-206`/`-207`
  rows). This breaks the client rule, which the [probe rules](writing-tests.md#probes) allow because the spec defines
  the answer (`-32602`). An agent that never advertises `cancel` gets no such request;
- under the same condition, for the first item of that kind that is live (not final, no `exitStatus`) but does not
  currently advertise `cancel`, it sends one request, which must be rejected (`-208`/`-209` rows), on the same
  grounds. A result is not judged when that item's advertisement of `cancel` arrives after the request was sent, up to
  `quiet_period(timeout)` after the response: the agent may rightly accept once the item became cancellable;
- once an item of a kind has advertised `cancel` and its main request was answered, it sends the main item's request
  again with `sessionId: "_tck_unknown_session"` (`ItemCancelRun.tool_call_unknown_session` /
  `terminal_unknown_session`), which must get `-32002` with `data.sessionId`: the session is checked before the item
  (`docs/protocol/v2/draft/error.mdx:56-58`). The response is `FollowUpCancel.response`, judged with
  `assert_unknown_session_error`. It does not count as a further request for that item, so the repeat probe still runs;
- once nothing more is live (nothing new for `max(quiet_period(timeout), timeout / 4)`, `quiet_period(timeout)` after
  the turn's idle, or `timeout` since the prompt), it sends its own `session/cancel` for the turn.

Every wait is bounded per step, never by one overall deadline, so a turn that streams for a long time is judged on what
it advertised and not failed because the TCK ran out of time. The turn's own end is not judged (the `ACP-CANCEL-*` rows
own that): the driver gives the turn `timeout * 3` and ignores a timeout. Agent -> client requests that arrive after the
turn's idle (background work may ask for permission) are answered like `run_prompt` does: `session/request_permission`
per the `allow` policy (`cancelled` for a session the TCK cancelled), anything else `-32601`.

## Cancelling a subagent (`drive_child_cancel`)

`ACP-SUBAGENT-016`/`017` (v1 and v2), `ACP-SUBAGENT-202`/`204` and the child-item rows `ACP-TOOLCANCEL-203` /
`ACP-TERMCANCEL-203` (v2 only) share one driven turn of `--subagent-cancel-prompt`, or `--cancel-prompt` when unset (`_child_cancel.py`), so a real agent needs
a prompt that makes it delegate to a child that can still be cancelled: one that advertises `capabilities.cancel`, or
whose tool call or terminal does. Otherwise the rows SKIP ("no child advertised `capabilities.cancel` while reported
running"). In v1 the connection advertises `subagents` and nothing else, and a child's state is only the parent's
`subagent_update.state`; v2 also reads each child's own `state_update`. The driver reads the turn in wire order,
tracking each announced child and its `cancel` capability, state, tool calls and terminals, then, each step bounded
(`timeout` to find something to cancel, `timeout / 2` for each response):

1. (v2) `tool_call/cancel` / `terminal/cancel` with the child's `sessionId` for the first child item that advertises
   `cancel` and is live, judged like `drive_item_cancel`. A request still awaiting its verdict when the rest of the run
   ends is waited for, not turned into a race.
2. `session/cancel` with the child's `sessionId`, only for a child that advertises `cancel` and was last reported
   running (a client MUST NOT cancel one that does not). The child's idle report settles it: `idle` with
   `stopReason: "cancelled"` confirms (016). Another idle within `quiet_period(timeout)` of the request, with a stop reason
   the child could have reached on its own, is the same race as for `ACP-CANCEL-*` (the child had ended first) and
   SKIPs 016/017; a later one FAILs 016 (the child finished instead of stopping). No idle within `timeout / 2` FAILs
   016 (in v2 the wait is extended after a release, below). An `unknown` state after the request (the Agent lost
   sight of the child) SKIPs 016 when no idle follows, or when the next idle is not a cancellation (the work ended
   out of sight); a later `running` or `requires_action` replaces `unknown`, and the child is judged as usual. For
   `quiet_period(timeout)` after the child settles the driver watches the parent: an `idle`/`cancelled` (v2) or a
   `cancelled` prompt response (v1) FAILs 017. A sibling that reports `idle`/`cancelled` is only recorded
   (`acp_tck_cancelled_siblings`), since the Agent may cancel its own delegated work.
3. `session/cancel` for the parent, so nothing is left behind. In v2, once its turn ends `cancelled`, every descendant
   that was running and that the parent's work waits on must reach `idle` with `stopReason: "cancelled"` within
   `timeout / 2` (202; an omitted, `null` or other reason FAILs, except a non-cancelled idle within the race window
   `quiet_period(timeout)` of the cancel, or a child that reported `unknown` and no cancelled idle, which are not
   judged). A descendant counts
   as waited on only if its parent reported a `background` list after announcing it that does not name it; a child
   announced after the parent's latest list, or a parent that reports no list, leaves it unjudged, because the agent may
   re-send the state when the list changes only as a SHOULD.

The turn holds every child permission request ([child hold mode](#holding-child-requests-v2-only)), and records
each child that reports its own `idle`/`cancelled` after a TCK cancellation covering it (step 2 for the target and
its descendants, step 3 for every child). `ACP-SUBAGENT-204` requires each request such a child sent before that idle,
and still held then, to be withdrawn with `$/cancel_request` before the idle or within `quiet_period(timeout)` after
it. If the target has not settled within `timeout / 2` of its cancel while its own or its descendants' requests are
still held, the driver releases them (answered per the `allow` policy) and waits `timeout / 2` more: a child that
confirms within `quiet_period(timeout)` of the release waited for its requests, which FAILs 204 while 016 judges the
confirmation. A later confirmation is a slow stop and only 016's. A request whose `subject` names an item in the
child's latest reported `background` list is not judged by 204: that work is not cancelled
(prompt-lifecycle.mdx:1477).

The turn's own end is not judged (`ACP-CANCEL-*` own that), and agent requests read after the parent's turn ends are
answered like `run_prompt` does.
