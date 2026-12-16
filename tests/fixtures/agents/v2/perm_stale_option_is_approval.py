#!/usr/bin/env python3
"""Non-conforming fixture: asks permission for two tool calls in one turn, one request after the
other, with per-request option ids, but treats an `optionId` offered on any earlier request as
approval. The `optionId` MUST be matched against the options offered in this request
(tool-calls.mdx:350), so the stale id the TCK selects on the second request is not approval:
FAILs exactly `ACP-PERM-002`.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _permission_sequence import AsksPermissionSequenceAgent  # noqa: E402


class PermStaleOptionIsApprovalAgent(AsksPermissionSequenceAgent):
    def _approves(self, outcome: dict[str, Any]) -> bool:
        return outcome.get("outcome") == "selected" and any(
            option.get("optionId") == outcome.get("optionId")
            and str(option.get("kind")).startswith("allow")
            for options in self._offered_options.values()
            for option in options
        )


def main() -> None:
    PermStaleOptionIsApprovalAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
