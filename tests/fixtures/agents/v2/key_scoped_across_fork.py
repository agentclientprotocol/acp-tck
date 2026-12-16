#!/usr/bin/env python3
"""Non-conforming fixture: a session that `session/fork` creates shares the source session's
`idempotencyKey` records, so the same key in the fork is answered as a retry of the source's message
instead of being a new submission (prompt-lifecycle.mdx:480). Keys of unrelated sessions stay
separate. FAILs `ACP-PROMPT-217` only (its fork variant) within the idempotency scope; a run that includes
`test_cursors.py` also WARNs the ADVISORY `ACP-FORK-005` (it announces no cursor, session-fork.mdx:122).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class KeyScopedAcrossForkAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._scope_of: dict[Any, Any] = {}  # a fork's sessionId -> its source's key scope

    def _key_scope(self, session_id: Any) -> Any:
        return self._scope_of.get(session_id, session_id)

    def _handle_fork_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        known = set(self._sessions)
        super()._handle_fork_session(msg_id, params)
        for new_id in set(self._sessions) - known:
            self._scope_of[new_id] = self._key_scope(params.get("sessionId"))


def main() -> None:
    KeyScopedAcrossForkAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-key-scoped-across-fork"
    ).run()


if __name__ == "__main__":
    main()
