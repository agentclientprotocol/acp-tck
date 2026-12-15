#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `sessionCapabilities.systemPrompt` and one
`authMethods` entry, lets a plain `session/new` through, but answers a `session/new` that carries a
`systemPrompt` with `-32000` (authentication required). The CAPABILITY rows ACP-SYSPROMPT-001..003
SKIP with the `AUTH-GATED:` marker, which blocks the verdict; the ADVISORY ACP-SYSPROMPT-004 SKIPs
without it.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"systemPrompt": {}}}
AUTH_METHODS = [{"id": "tck", "name": "TCK", "description": None}]


class SystemPromptRequiresAuthAgent(ConformingAgent):
    def _handle_new_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        if params.get("systemPrompt") is not None:
            self._error(msg_id, -32000, "Authentication required")
            return
        super()._handle_new_session(msg_id, params)


def main() -> None:
    SystemPromptRequiresAuthAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-sysprompt-requires-auth", auth_methods=AUTH_METHODS
    ).run()


if __name__ == "__main__":
    main()
