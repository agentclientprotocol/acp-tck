#!/usr/bin/env python3
"""Non-conforming fixture: its tool call reports a `locations` entry whose `path` is relative
(overview.mdx:324: all file paths in the protocol MUST be absolute; tool-calls.mdx:805).

FAILs `ACP-PATCH-217` only. The entry is schema-valid -- `AbsolutePath` is a bare string in the
schema.

`_send_rich_turn_updates` is overridden outright, so the other patch rows SKIP "no <variant>
observed" and nothing else FAILs.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class LocationRelativePathAgent(ConformingAgent):
    def _send_rich_turn_updates(self, session_id: Any) -> None:
        self._tool_call_count += 1
        self._send_update(
            session_id,
            {
                "sessionUpdate": "tool_call_update",
                "toolCallId": f"tool-{self._tool_call_count:04d}",
                "title": "Reading a file",
                "kind": "read",
                "status": "completed",
                "locations": [{"path": "src/a.txt", "line": 1}],
            },
        )


def main() -> None:
    LocationRelativePathAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
