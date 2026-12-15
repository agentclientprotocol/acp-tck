#!/usr/bin/env python3
"""Non-conforming fixture: advertises `quota` but answers `quota/status` with `-32601` (method not
found). Violates ACP-QUOTA-001 only; it sends no `quota/status_update`, so ACP-QUOTA-003 SKIPs.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"quota": {}}


class QuotaStatusNotImplementedAgent(ConformingAgent):
    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "quota/status":
            self._error(msg_id, -32601, "Method not found")
            return
        super()._handle_request(method, msg_id, params)


def main() -> None:
    QuotaStatusNotImplementedAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-quota-status-not-implemented"
    ).run()


if __name__ == "__main__":
    main()
