#!/usr/bin/env python3
"""Non-conforming fixture: advertises `sessionCapabilities.list` and `additionalDirectories`, and
reports a session's `additionalDirectories` in `session/list` as paths relative to its `cwd` instead
of absolute ones. Violates ACP-LIST-005 only; `session/new` accepts the absolute directory
(ACP-ADDDIRS-001 PASSes).
"""

import sys
from pathlib import Path, PurePath
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402

CAPABILITIES = {"sessionCapabilities": {"list": {}, "additionalDirectories": {}}}


class ListRelativeAdditionalDirsAgent(ConformingAgent):
    def _reply(self, msg_id: Any, result: dict[str, Any]) -> None:
        for info in result.get("sessions", []):
            if info.get("additionalDirectories"):
                info["additionalDirectories"] = [PurePath(d).name for d in info["additionalDirectories"]]
        super()._reply(msg_id, result)


def main() -> None:
    ListRelativeAdditionalDirsAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-list-relative-additional-dirs"
    ).run()


if __name__ == "__main__":
    main()
