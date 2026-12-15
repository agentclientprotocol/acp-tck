#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.fork`, but `session/fork` rejects
`"cursorId": null` with `-32602`; omitting `cursorId` works. The two are equivalent
(session-fork.mdx:115), and the agent MUST NOT reject a fork only because it has no `cursorId`
(session-fork.mdx:129).

FAILs `ACP-FORK-201` only (the `null` probe), apart from the ADVISORY `ACP-FORK-005` WARN (it announces no
cursor, session-fork.mdx:122). A fork without the field, and the other fork rows, PASS.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ForkRejectsNullCursorAgent(ConformingAgent):
    def _handle_fork_session(self, msg_id: Any, params: dict[str, Any]) -> None:
        if "cursorId" in params and params["cursorId"] is None:
            self._error(msg_id, -32602, "Invalid params: cursorId must not be null")
            return
        super()._handle_fork_session(msg_id, params)


def main() -> None:
    ForkRejectsNullCursorAgent(
        capabilities={"session": {"fork": {}}}, agent_name="tck-fixture-fork-rejects-null-cursor"
    ).run()


if __name__ == "__main__":
    main()
