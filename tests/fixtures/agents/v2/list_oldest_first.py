#!/usr/bin/env python3
"""Non-conforming fixture: `session/list` returns the sessions oldest first, though `updatedAt` is
correct on every entry (a SHOULD, `docs/protocol/v2/draft/session-list.mdx:114`).

WARNs exactly `ACP-LIST-210` (ADVISORY): the two sessions it creates are listed with the older one
first. The run stays CONFORMANT.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ListOldestFirstAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        if isinstance(result.get("sessions"), list):
            result["sessions"].reverse()
        super()._reply(msg_id, result)


def main() -> None:
    ListOldestFirstAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
