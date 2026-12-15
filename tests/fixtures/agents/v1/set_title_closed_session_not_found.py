#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.title`, `list` and `close`, and keeps a
closed session listed, but answers `session/set_title` for it with `-32002` as if it did not exist.
Trips only ACP-TITLE-003: an unknown session still gets `-32002` (ACP-TITLE-001) and an active one
is renamed.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleClosedSessionNotFoundAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id not in self._sessions:
            self._unknown_session(msg_id, session_id)
            return
        super()._handle_set_title(msg_id, params)


def main() -> None:
    SetTitleClosedSessionNotFoundAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-closed-session-not-found"
    ).run()


if __name__ == "__main__":
    main()
