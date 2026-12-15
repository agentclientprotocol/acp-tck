#!/usr/bin/env python3
"""Positive control: advertises `session.additionalDirectories` and reports an absolute
`additionalDirectories` entry on every listed session (`docs/protocol/v2/draft/session-list.mdx:123-129`),
so `ACP-LIST-005` PASSes on a real entry instead of SKIPping for lack of one. Every other row behaves as
for `conforming.py`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ListReportsAdditionalDirectoriesAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        for info in result.get("sessions", []) if isinstance(result.get("sessions"), list) else []:
            info["additionalDirectories"] = [str(Path(info["cwd"]) / "extra")]
        super()._reply(msg_id, result)


def main() -> None:
    ListReportsAdditionalDirectoriesAgent(capabilities={"session": {"additionalDirectories": {}}}).run()


if __name__ == "__main__":
    main()
