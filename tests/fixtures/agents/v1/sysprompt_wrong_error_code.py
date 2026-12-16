#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.systemPrompt`, `loadSession` and
`resume`, and refuses a `systemPrompt` it cannot apply (an unadvertised mode, a non-text content
block) on `session/new`, `session/load` and `session/resume`, but with `-32603` instead of the
RECOMMENDED `-32602` (session-setup.mdx:431). It persists sessions so the load/resume probes' control
step succeeds on a fresh process.

FAILs only the ADVISORY `ACP-SYSPROMPT-004`; `ACP-SYSPROMPT-001`..`003` PASS (each refusal is an
error and the session is not loaded).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"systemPrompt": {}, "resume": {}}}


class SystemPromptWrongErrorCodeAgent(ConformingAgent):
    _persist_sessions = True

    def _error(self, msg_id: Any, code: int, message: str, data: Any = None) -> None:
        if code == -32602 and "systemPrompt" in message:
            code = -32603
        super()._error(msg_id, code, message, data)


def main() -> None:
    SystemPromptWrongErrorCodeAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-sysprompt-wrong-error-code").run()


if __name__ == "__main__":
    main()
