#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.quota` but answers `quota/status` with `-32601`
(method not found). FAILs exactly `ACP-QUOTA-001` (CAPABILITY); it sends no `quota/status_update`, so
`ACP-QUOTA-003` SKIPs.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"session": {}, "quota": {}}


class QuotaAdvertisedUnimplementedAgent(ConformingAgent):
    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "quota/status":
            self._error(msg_id, -32601, "Method not found")
            return
        super()._handle_request(method, msg_id, params)


def main() -> None:
    QuotaAdvertisedUnimplementedAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-quota-advertised-unimplemented"
    ).run()


if __name__ == "__main__":
    main()
