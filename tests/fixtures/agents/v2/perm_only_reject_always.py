#!/usr/bin/env python3
"""Conforming fixture: `asks_permission.py` with a `tool_call` subject, but every permission
request offers a single `reject_always` option. Offering a `reject_*` option is not required
(tool-calls.mdx:344), and the TCK's `allow` and `reject_once` policies must not select a
`*_always` they were not asked for (it would store a standing deny in a real agent): each sends
`session/cancel` and answers `cancelled` instead, so every such turn ends `cancelled`.
`ACP-PERM-001` SKIPs (no `reject_once` offered) and `ACP-PERM-206` SKIPs (nothing granted), while
`ACP-PERM-205` (an error answer) PASSes. FAILs nothing.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class PermOnlyRejectAlwaysAgent(AsksPermissionAgent):
    def _permission_options(self) -> list[dict[str, Any]]:
        return [{"optionId": "reject-always", "name": "Never", "kind": "reject_always"}]


def main() -> None:
    PermOnlyRejectAlwaysAgent(capabilities={"session": {}}, permission_tool_call=True).run()


if __name__ == "__main__":
    main()
