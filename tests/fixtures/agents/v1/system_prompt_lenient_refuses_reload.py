#!/usr/bin/env python3
"""Non-conforming fixture: like `system_prompt_lenient.py` (creates, loads and resumes a session for
any `systemPrompt`, violating ACP-SYSPROMPT-002 and -003), and it also refuses to load or resume a
session this process already restored, with `-32603`. That refusal is about a repeated restore, not
about `systemPrompt`, so ACP-SYSPROMPT-004 must not judge it: it SKIPs because no probe is refused.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"loadSession": True, "sessionCapabilities": {"systemPrompt": {}, "resume": {}}}


class SystemPromptLenientRefusesReloadAgent(ConformingAgent):
    _persist_sessions = True

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._restored: set[Any] = set()

    def _system_prompt_error(self, system_prompt: Any) -> str | None:
        return None

    def _handle_load(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._refuses_reload(msg_id, params):
            return
        super()._handle_load(msg_id, params)

    def _handle_resume(self, msg_id: Any, params: dict[str, Any]) -> None:
        if self._refuses_reload(msg_id, params):
            return
        super()._handle_resume(msg_id, params)

    def _refuses_reload(self, msg_id: Any, params: dict[str, Any]) -> bool:
        session_id = params.get("sessionId")
        if session_id in self._restored:
            self._error(msg_id, -32603, "Internal error: session already loaded")
            return True
        self._restored.add(session_id)
        return False


def main() -> None:
    SystemPromptLenientRefusesReloadAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-system-prompt-lenient-refuses-reload"
    ).run()


if __name__ == "__main__":
    main()
