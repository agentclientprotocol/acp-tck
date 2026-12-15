#!/usr/bin/env python3
"""Conforming fixture, not a defect fixture: advertises `capabilities.quota` and, before answering each
prompt, sends two `quota/status_update`s, the second with one more pool than the first (the
`quota/status` result is one pool, which equals nothing here and is not counted). `ACP-QUOTA-003` PASSes
instead of SKIPping for want of two updates to compare.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"session": {}, "quota": {}}


class QuotaUpdatesDistinctAgent(ConformingAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._quota_pools: list[dict[str, Any]] = []

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        for _ in range(2):
            self._quota_pools.append({"poolId": f"pool-{len(self._quota_pools) + 1}", "state": "available", "meters": []})
            self._notify("quota/status_update", {"pools": list(self._quota_pools)})
        super()._handle_prompt(msg_id, params)


def main() -> None:
    QuotaUpdatesDistinctAgent(capabilities=CAPABILITIES, agent_name="tck-fixture-quota-updates-distinct").run()


if __name__ == "__main__":
    main()
