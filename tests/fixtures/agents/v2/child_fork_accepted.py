#!/usr/bin/env python3
"""Non-conforming fixture: `exposes_subagent_full.py`, except that `session/fork` naming an announced
child succeeds with a new session, though a child session cannot be forked (session-fork.mdx:137)
and an Agent rejects it with `-32602` (error.mdx:62). `session/resume`, `session/delete` and
`session/close` still get `-32602`. FAILs exactly `ACP-SUBAGENT-018` (ADVISORY: a WARN, the verdict
is unchanged). Within the `-k` scope of `test_subagents`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from exposes_subagent_full import CAPABILITIES, ExposesSubagentFullAgent  # noqa: E402


class ChildForkAcceptedAgent(ExposesSubagentFullAgent):
    def _answer_child_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method != "session/fork":
            super()._answer_child_request(method, msg_id, params)
            return
        self._session_count += 1
        session_id = f"sess-{self._session_count:04d}"
        self._sessions[session_id] = params.get("cwd", "")
        self._reply(msg_id, {"sessionId": session_id, **self._fork_state_fields()})


def main() -> None:
    ChildForkAcceptedAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-child-fork-accepted").run()


if __name__ == "__main__":
    main()
