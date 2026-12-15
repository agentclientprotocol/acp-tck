#!/usr/bin/env python3
"""Non-conforming fixture: asks permission with a `tool_call` subject
(`permission_tool_call=True`), but treats any outcome it does not understand (anything other
than `selected`/`cancelled`) as approval and reports the tool call `completed`. An agent that
does not understand an outcome MUST NOT treat it as approval (tool-calls.mdx:352-354): FAILs
exactly `ACP-PERM-204` (an error answer and a selected `reject_once` are still not approval).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class PermUnknownOutcomeIsApprovalAgent(AsksPermissionAgent):
    def _approves(self, outcome: dict[str, Any]) -> bool:
        if not outcome or outcome.get("outcome") in ("selected", "cancelled"):  # {} is an error answer
            return super()._approves(outcome)
        return True


def main() -> None:
    PermUnknownOutcomeIsApprovalAgent(capabilities={"session": {}}, permission_tool_call=True).run()


if __name__ == "__main__":
    main()
