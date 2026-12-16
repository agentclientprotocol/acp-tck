#!/usr/bin/env python3
"""Non-conforming fixture: advertises `session.mcp.stdio` and `session.mcp.http`, but fails
`session/new` when a stdio server's command does not exist or an http server's host refuses the
connection, instead of continuing without that server (session-setup.mdx:778). The TCK's real
stub server and its `-32602` probes are unaffected.

WARNs (ADVISORY FAIL) exactly `ACP-MCP-201` and `ACP-MCP-202`.
"""

import os
import socket
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class FailsSessionOnDeadMcpAgent(ConformingAgent):
    def _setup_rejection(self, params: dict[str, Any]) -> str | None:
        return super()._setup_rejection(params) or self._dead_mcp_server(params.get("mcpServers"))

    @staticmethod
    def _dead_mcp_server(servers: Any) -> str | None:
        for server in servers if isinstance(servers, list) else []:
            if not isinstance(server, dict):
                continue
            if server.get("type") == "stdio" and not os.path.exists(str(server.get("command"))):
                return f"MCP server {server.get('name')!r} failed to launch"
            if server.get("type") == "http":
                url = urlparse(str(server.get("url")))
                try:
                    socket.create_connection((url.hostname, url.port or 80), timeout=1).close()
                except OSError:
                    return f"MCP server {server.get('name')!r} is unreachable"
        return None


def main() -> None:
    FailsSessionOnDeadMcpAgent(capabilities={"session": {"mcp": {"stdio": {}, "http": {}}}}).run()


if __name__ == "__main__":
    main()
