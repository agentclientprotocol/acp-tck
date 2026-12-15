#!/usr/bin/env python3
"""Non-conforming fixture: advertises `session.additionalDirectories` and reports a listed session's
`additionalDirectories` as a path relative to its `cwd` instead of an absolute one (a MUST,
`docs/protocol/v2/draft/overview.mdx:324`).

FAILs exactly `ACP-LIST-005`; `session/new` accepts the absolute directory (`ACP-ADDDIRS-001` PASSes).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ListRelativeAdditionalDirectoryAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        for info in result.get("sessions", []) if isinstance(result.get("sessions"), list) else []:
            info["additionalDirectories"] = ["tck-relative-dir"]
        super()._reply(msg_id, result)


def main() -> None:
    ListRelativeAdditionalDirectoryAgent(capabilities={"session": {"additionalDirectories": {}}}).run()


if __name__ == "__main__":
    main()
