#!/usr/bin/env python3
"""Non-conforming fixture: `exposes_subagent_full.py`, except that `session/fork` naming an announced
child succeeds with a new session, though a child session cannot be forked (session-fork.mdx:130)
and an Agent rejects it with `-32602` (subagents.mdx:436). `session/load`, `session/close` and
`session/delete` still get `-32602`. FAILs exactly `ACP-SUBAGENT-018` (ADVISORY: a WARN, the verdict
is unchanged). Within the `-k` scope of `test_subagents` and `test_client_capabilities`.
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
        new_id = f"sess-{self._session_count:04d}"
        self._sessions[new_id] = {"cwd": params.get("cwd"), "history": []}
        self._persist(new_id)
        self._reply(msg_id, {"sessionId": new_id})


def main() -> None:
    ChildForkAcceptedAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-child-fork-accepted").run()


if __name__ == "__main__":
    main()
