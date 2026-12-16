#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.options` and answers `session/options` for a
session that was closed (and is still listed) with `-32002`, as for a session that does not exist
(error.mdx:72: the session only has to exist, not to be active). Violates ACP-OPTIONS-012 only; a
never-issued id still gets the `-32002` error with `data.sessionId` that ACP-OPTIONS-003 expects.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _options_config import CAPABILITIES  # noqa: E402


class OptionsClosedSessionUnknownAgent(ConformingAgent):
    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._closed_sessions:
            self._unknown_session(msg_id, params["sessionId"])
            return
        super()._handle_options(msg_id, params)


def main() -> None:
    OptionsClosedSessionUnknownAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-options-closed-session-unknown"
    ).run()


if __name__ == "__main__":
    main()
