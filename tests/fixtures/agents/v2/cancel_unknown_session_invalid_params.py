#!/usr/bin/env python3
"""Non-conforming fixture: its tool call and terminal advertise `capabilities.cancel` and are
cancelled like `conforming_full.py`'s, but `tool_call/cancel` and `terminal/cancel` naming a
session no one created are answered `-32602` (the code for an unknown item) instead of `-32002`
with `data.sessionId` (error.mdx:56,58). FAILs exactly `ACP-TOOLCANCEL-212` and
`ACP-TERMCANCEL-212`. Within the `-k` scope of the `test_item_controls.py` module, with
`--cancel-prompt __hang__`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class CancelUnknownSessionInvalidParamsAgent(ConformingAgent):
    def _handle_tool_call_cancel(self, msg_id: Any, params: dict[str, Any]) -> None:
        if not self._item_session_active(params.get("sessionId")):
            self._error(msg_id, -32602, "Unknown tool call")
            return
        super()._handle_tool_call_cancel(msg_id, params)

    def _handle_terminal_cancel(self, msg_id: Any, params: dict[str, Any]) -> None:
        if not self._item_session_active(params.get("sessionId")):
            self._error(msg_id, -32602, "Unknown terminal")
            return
        super()._handle_terminal_cancel(msg_id, params)


def main() -> None:
    CancelUnknownSessionInvalidParamsAgent(capabilities={"session": {}}, cancellable_work=True).run()


if __name__ == "__main__":
    main()
