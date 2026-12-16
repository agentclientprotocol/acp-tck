#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.title` and stores the title, but answers
`session/set_title` with `{}` instead of a result carrying the stored `title`. Trips only
ACP-TITLE-004; ACP-TITLE-005 SKIPs (the response reports no stored title) and the rejections still
PASS.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "close": {}, "title": {}}}


class SetTitleEmptyResultAgent(ConformingAgent):
    _in_set_title = False

    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._in_set_title = True
        try:
            super()._handle_set_title(msg_id, params)
        finally:
            self._in_set_title = False

    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        super()._reply(msg_id, {} if self._in_set_title else result)


def main() -> None:
    SetTitleEmptyResultAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-set-title-empty-result").run()


if __name__ == "__main__":
    main()
