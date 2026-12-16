#!/usr/bin/env python3
"""Non-conforming fixture: announces cursors that advertise `capabilities.rewind` to every client
that advertised `session.cursors`, although only a client that also advertised `session.rewind` may
get them. It otherwise behaves like a conforming cursor-announcing agent (`_cursors.py`), and a client
that did advertise `session.rewind` gets the usual cursors and a working `session/rewind`. Violates
ACP-CLIENTCAP-011 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"fork": {}}}


class CursorRewindUnadvertisedAgent(CursorsMixin, ConformingAgent):
    def _cursor_capabilities(self, anchor: dict[str, Any]) -> dict[str, Any]:
        return {"rewind": {}} if anchor.get("position") == "before" else {"fork": {}, "rewind": {}}


def main() -> None:
    CursorRewindUnadvertisedAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-cursor-rewind-unadvertised").run()


if __name__ == "__main__":
    main()
