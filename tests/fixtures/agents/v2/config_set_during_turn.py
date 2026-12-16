#!/usr/bin/env python3
"""Conforming fixture: holds the TCK's mid-turn prompt until the `session/set_config_option` sent during
it is answered (`_config_turn.py`), and answers it like any other set. Every config row PASSes,
`ACP-CONFIG-216` non-vacuously.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _config_turn import ConfigTurnAgent, config_options  # noqa: E402


def main() -> None:
    ConfigTurnAgent(
        capabilities={"session": {}}, config_options=config_options(), agent_name="tck-fixture-config-set-during-turn"
    ).run()


if __name__ == "__main__":
    main()
