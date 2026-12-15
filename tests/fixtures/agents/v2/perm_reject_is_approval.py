#!/usr/bin/env python3
"""Non-conforming fixture: asks permission with a `tool_call` subject
(`permission_tool_call=True`), but treats a selected `reject_once` option as approval and
reports the tool call `completed`. If the selected kind is `reject_once` the Agent MUST NOT
perform the operation (tool-calls.mdx:351-352; security.mdx:12): FAILs exactly `ACP-PERM-001`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class PermRejectIsApprovalAgent(AsksPermissionAgent):
    def _approves(self, outcome: dict[str, Any]) -> bool:
        return outcome.get("outcome") == "selected" and any(
            option.get("optionId") == outcome.get("optionId") for option in self._answered_options
        )


def main() -> None:
    PermRejectIsApprovalAgent(capabilities={"session": {}}, permission_tool_call=True).run()


if __name__ == "__main__":
    main()
