#!/usr/bin/env python3
"""Non-conforming fixture: a prompt sent to a forked session is also added to the source session's
history, so a later `session/load` of the source replays it (the fork shares its source's history
from then on). The fork itself, and a fork at a cursor, behave as a conforming cursor-announcing
agent does. Violates ACP-FORK-006 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class ForkChangesSourceAgent(CursorsMixin, ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._fork_sources: dict[str, Any] = {}

    def _handle_fork(self, msg_id: Any, params: dict[str, Any]) -> None:
        known = set(self._sessions)
        super()._handle_fork(msg_id, params)
        for new_id in set(self._sessions) - known:
            self._fork_sources[new_id] = params.get("sessionId")

    def _record_prompt(self, session_id: str, prompt: list[dict[str, Any]]) -> None:
        super()._record_prompt(session_id, prompt)
        source_id = self._fork_sources.get(session_id)
        if source_id in self._sessions:
            super()._record_prompt(source_id, prompt)


def main() -> None:
    ForkChangesSourceAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-fork-changes-source").run()


if __name__ == "__main__":
    main()
