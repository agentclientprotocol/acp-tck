#!/usr/bin/env python3
"""Non-conforming fixture: announces cursors that advertise `capabilities.rewind` to every client,
although only a client that advertised `capabilities.session.rewind` may get them
(initialization.mdx:275-276). It otherwise behaves like a conforming cursor-announcing agent
(`_cursors.py`), and a client that did advertise `session.rewind` gets the usual cursors and a working
`session/rewind`. Violates ACP-CLIENTCAP-011 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402
from _cursors import CursorsMixin  # noqa: E402


class RewindCursorWithoutCapabilityAgent(CursorsMixin, ConformingAgent):
    def _fork_capabilities(self) -> dict[str, Any]:
        return {"fork": {}, "rewind": {}}


def main() -> None:
    RewindCursorWithoutCapabilityAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-rewind-cursor-without-capability"
    ).run()


if __name__ == "__main__":
    main()
