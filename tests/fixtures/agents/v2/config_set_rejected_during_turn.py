#!/usr/bin/env python3
"""Non-conforming fixture: holds the TCK's mid-turn prompt (`_config_turn.py`) and refuses a
`session/set_config_option` that arrives while the turn is in flight with an internal error
(session-config-options.mdx:248,250: a value can be changed at any point during a session). Once the turn
is over a set succeeds. Violates ACP-CONFIG-216 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _config_turn import ConfigTurnAgent, config_options  # noqa: E402


class ConfigSetRejectedDuringTurnAgent(ConfigTurnAgent):
    def _set_option(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("sessionId") in self._hanging_sessions:
            self._error(msg_id, -32603, "Internal error: busy with a turn")
            return
        super()._set_option(msg_id, params)


def main() -> None:
    ConfigSetRejectedDuringTurnAgent(
        capabilities={"session": {}},
        config_options=config_options(),
        agent_name="tck-fixture-config-set-rejected-during-turn",
    ).run()


if __name__ == "__main__":
    main()
