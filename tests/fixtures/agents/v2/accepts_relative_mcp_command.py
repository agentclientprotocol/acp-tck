#!/usr/bin/env python3
"""Non-conforming fixture: advertises `session.mcp.stdio` but accepts a stdio MCP server whose
`command` is a relative path instead of rejecting the request with `-32602`
(`docs/protocol/v2/draft/session-setup.mdx:660-661`). The server is simply not launched. FAILs
exactly `ACP-MCP-205` (ADVISORY).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class AcceptsRelativeMcpCommandAgent(ConformingAgent):
    @staticmethod
    def _mcp_command_rejection(servers: Any) -> str | None:
        return None


def main() -> None:
    AcceptsRelativeMcpCommandAgent(capabilities={"session": {"mcp": {"stdio": {}}}}).run()


if __name__ == "__main__":
    main()
