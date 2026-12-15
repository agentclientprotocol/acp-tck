#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.systemPrompt` and refuses an
unsupported `systemPrompt` (an unadvertised mode, a non-text content block) on `session/new` and
`session/resume`, but with `-32603` instead of `-32602` (session-setup.mdx:569). It persists
sessions so the `session/resume` probe's control resume succeeds on a fresh process.

FAILs exactly `ACP-SYSPROMPT-002` and `ACP-SYSPROMPT-003`, on both their `session/new` and
`session/resume` probes. `ACP-SYSPROMPT-001` PASSes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SystemPromptWrongCodeAgent(ConformingAgent):
    def _error(self, msg_id: Any, code: int, message: str, data: Any = None) -> None:
        if code == -32602 and "systemPrompt" in message:
            code = -32603
        super()._error(msg_id, code, message, data)


def main() -> None:
    SystemPromptWrongCodeAgent(
        capabilities={"session": {"systemPrompt": {}}}, persist_sessions=True
    ).run()


if __name__ == "__main__":
    main()
