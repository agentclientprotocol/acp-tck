#!/usr/bin/env python3
"""Non-conforming fixture: asks permission twice in one turn (`_permission_sequence.py`), each for
its own tool call. The first request offers `allow_once` and `reject_once`, and the agent treats a
selected `reject_once` as approval and reports the tool call `completed`. The second offers only
`allow_once`, so the `reject_once` policy cannot be satisfied there and the mock client cancels the
turn. Violates `ACP-PERM-001` only: the first request is still judged (tool-calls.mdx:351-352).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _permission_sequence import AsksPermissionSequenceAgent  # noqa: E402


class PermRejectIsApprovalThenUnrejectableAgent(AsksPermissionSequenceAgent):
    def _approves(self, outcome: dict[str, Any]) -> bool:
        return outcome.get("outcome") == "selected" and any(
            option.get("optionId") == outcome.get("optionId") for option in self._answered_options
        )

    def _permission_options(self) -> list[dict[str, Any]]:
        options = super()._permission_options()
        return options if self._perm_counter == 1 else [o for o in options if o["kind"] == "allow_once"]


def main() -> None:
    PermRejectIsApprovalThenUnrejectableAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
