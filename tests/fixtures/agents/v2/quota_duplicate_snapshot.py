#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.quota` and, before answering each prompt, sends a
`quota/status_update` twice with the same snapshot (`{pools: []}`). Agents SHOULD NOT send a snapshot
equal to the previous update. WARNs exactly `ACP-QUOTA-003` (ADVISORY); `ACP-QUOTA-001` PASSes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"session": {}, "quota": {}}


class QuotaDuplicateSnapshotAgent(ConformingAgent):
    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._notify("quota/status_update", {"pools": []})
        self._notify("quota/status_update", {"pools": []})
        super()._handle_prompt(msg_id, params)


def main() -> None:
    QuotaDuplicateSnapshotAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-quota-duplicate-snapshot").run()


if __name__ == "__main__":
    main()
