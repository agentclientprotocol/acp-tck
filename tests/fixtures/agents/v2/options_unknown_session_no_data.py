#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.options` and answers `session/options` for a
`sessionId` it never issued with `-32002` but without `data.sessionId` (error.mdx:56,72). Violates
ACP-OPTIONS-003 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _options_config import CAPABILITIES  # noqa: E402


class OptionsUnknownSessionNoDataAgent(ConformingAgent):
    def _handle_options(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        if session_id is not None and not self._session_known(session_id, params.get("cwd")):
            self._error(msg_id, -32002, "Resource not found")
            return
        super()._handle_options(msg_id, params)


def main() -> None:
    OptionsUnknownSessionNoDataAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-options-unknown-session-no-data"
    ).run()


if __name__ == "__main__":
    main()
