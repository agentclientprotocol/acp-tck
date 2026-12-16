#!/usr/bin/env python3
"""Fixture: `session/list` reports no `updatedAt` on any entry (the field is optional,
`docs/protocol/v2/draft/session-list.mdx:134-136`), so there is no order to judge: `ACP-LIST-210`
SKIPs. Nothing else is affected.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ListOmitsUpdatedAtAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        for info in result.get("sessions", []) if isinstance(result.get("sessions"), list) else []:
            info.pop("updatedAt", None)
        super()._reply(msg_id, result)


def main() -> None:
    ListOmitsUpdatedAtAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
