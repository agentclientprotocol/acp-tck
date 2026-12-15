#!/usr/bin/env python3
"""Non-conforming fixture: asks permission with a `tool_call` subject
(`permission_tool_call=True`), but treats a JSON-RPC error answer as approval and reports the tool
call `completed`. The Agent MUST NOT treat an error response as approval (tool-calls.mdx:346):
FAILs exactly `ACP-PERM-205`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class PermErrorIsApprovalAgent(AsksPermissionAgent):
    def _approves(self, outcome: dict[str, Any]) -> bool:
        # An error response carries no result, so `_handle_response` passes an empty outcome.
        return not outcome or super()._approves(outcome)


def main() -> None:
    PermErrorIsApprovalAgent(capabilities={"session": {}}, permission_tool_call=True).run()


if __name__ == "__main__":
    main()
