#!/usr/bin/env python3
"""Fixture: asks permission with a `tool_call` subject (`permission_tool_call=True`) and honors
the answer, but reports an approved tool call `completed` without ever reporting it
`in_progress`. Once permission is granted the Agent SHOULD report `in_progress`
(prompt-lifecycle.mdx:1128): FAILs exactly the ADVISORY `ACP-PERM-206` within its `-k` scope, so
the verdict stays CONFORMANT.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class PermNoInProgressAgent(AsksPermissionAgent):
    def _settle_permission_tool_call(self, session_id: Any, outcome: Any) -> None:
        tool_call_id, self._permission_tool_call_id = self._permission_tool_call_id, None
        if tool_call_id is not None:
            self._send_update(
                session_id,
                {
                    "sessionUpdate": "tool_call_update",
                    "toolCallId": tool_call_id,
                    "status": self._permission_tool_call_status(outcome),
                },
            )


def main() -> None:
    PermNoInProgressAgent(capabilities={"session": {}}, permission_tool_call=True).run()


if __name__ == "__main__":
    main()
