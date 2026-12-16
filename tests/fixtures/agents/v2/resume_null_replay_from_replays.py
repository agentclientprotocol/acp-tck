#!/usr/bin/env python3
"""Non-conforming fixture: replays the session's retained history on a `session/resume` whose
`replayFrom` is an explicit `null`, with no `replay_complete`, instead of resuming without replay
(session-setup.mdx:181-182: omitted and `null` are equivalent). An omitted `replayFrom` is handled
correctly. Violates `ACP-RESUME-002` only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ResumeNullReplayFromReplaysAgent(ConformingAgent):
    def _handle_resume_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if (
            "replayFrom" in params
            and params["replayFrom"] is None
            and (session_id in self._sessions or session_id in self._closed_sessions)
        ):
            self._replay_history(session_id)
        super()._handle_resume_session(msg_id, params)


def main() -> None:
    ResumeNullReplayFromReplaysAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
