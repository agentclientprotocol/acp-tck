#!/usr/bin/env python3
"""Non-conforming fixture: sends a `plan_update` on every prompt turn of a connection whose client
sent `clientCapabilities.plan: null`, which `initialization.mdx:174-178` treats as not advertised.
A client that omits `plan` (or advertises `{}`) is left alone, so only the `plan: null` connection
of `ACP-CLIENTCAP-006` trips it. Violates ACP-CLIENTCAP-006 only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class EmitsPlanUpdateNullPlanAgent(ConformingAgent):
    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        caps = self._client_capabilities
        if session_id in self._sessions and "plan" in caps and caps["plan"] is None:
            self._notify(
                "session/update",
                {
                    "sessionId": session_id,
                    "update": {
                        "sessionUpdate": "plan_update",
                        "plan": {"type": "markdown", "planId": "plan-1", "content": "1. Read the code"},
                    },
                },
            )
        super()._handle_prompt(msg_id, params)


def main() -> None:
    EmitsPlanUpdateNullPlanAgent(agent_name="tck-fixture-emits-plan-update-null-plan").run()


if __name__ == "__main__":
    main()
