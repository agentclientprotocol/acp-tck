#!/usr/bin/env python3
"""Non-conforming fixture: its tool call advertises `capabilities.cancel` and is still running,
but `tool_call/cancel` for it is answered with an error instead of an empty result once
accepted (tool-calls.mdx:464): FAILs exactly `ACP-TOOLCANCEL-201`. `ACP-TOOLCANCEL-202`
judges only an accepted cancel, so it SKIPs. An unknown id still gets `-32602`
(`ACP-TOOLCANCEL-206/207` PASS). Within the `-k` scope of the `test_item_controls.py`
module, with `--cancel-prompt __hang__`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ToolCallCancelErrorsAgent(ConformingAgent):
    def _handle_tool_call_cancel(self, msg_id: Any, params: dict[str, Any]) -> None:
        if not self._item_session_active(params.get("sessionId")):
            self._unknown_session(msg_id, params.get("sessionId"))  # error.mdx:56-58, before the item
            return
        if str(params.get("toolCallId", "")).startswith("tool-live-"):
            self._error(msg_id, -32603, "Internal error")
            return
        super()._handle_tool_call_cancel(msg_id, params)  # `-32602` for an unknown id


def main() -> None:
    ToolCallCancelErrorsAgent(capabilities={"session": {}}, cancellable_work=True).run()


if __name__ == "__main__":
    main()
