#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `session.mcp.stdio` and one `authMethods` entry, and
answers `-32000` (authentication required) only to a `session/new` that carries two MCP servers sharing a
`name`. That is the one request ACP-MCP-204 (ADVISORY) sends and nothing else does, so the row SKIPs, without
the `AUTH-GATED:` marker, and the run is not blocked by authentication.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

AUTH_METHODS = [{"methodId": "tck", "type": "agent", "name": "TCK"}]


class McpDuplicateNamesRequiresAuthAgent(ConformingAgent):
    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._mcp_duplicate_name_rejection(params.get("mcpServers")) is not None:
            self._error(msg_id, -32000, "Authentication required")
            return
        super()._handle_new_session(msg_id, params)


def main() -> None:
    McpDuplicateNamesRequiresAuthAgent(
        agent_name="tck-fixture-mcp-duplicate-names-requires-auth",
        capabilities={"session": {"mcp": {"stdio": {}}}},
        auth_methods=AUTH_METHODS,
    ).run()


if __name__ == "__main__":
    main()
