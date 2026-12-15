#!/usr/bin/env python3
"""Conforming fixture: `session/list` reports `updatedAt` in mixed RFC 3339 offsets, most recent first,
with ties. The first entry is `10:30Z`; every other is `10:00Z` written as `12:00+02:00` or `09:00-01:00`.
Read as strings the list would be ascending, so a test that compared strings instead of instants would
flag it; `ACP-LIST-210` PASSes.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

_STAMPS = ("2026-01-01T10:30:00Z", "2026-01-01T12:00:00+02:00", "2026-01-01T09:00:00-01:00")


class ListMixedOffsetTimestampsAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        sessions = result.get("sessions")
        for position, info in enumerate(sessions if isinstance(sessions, list) else []):
            info["updatedAt"] = _STAMPS[0] if position == 0 else _STAMPS[1 + position % 2]
        super()._reply(msg_id, result)


def main() -> None:
    ListMixedOffsetTimestampsAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
