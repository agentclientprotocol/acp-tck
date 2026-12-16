#!/usr/bin/env python3
"""Non-conforming fixture: advertises `capabilities.session.title` and answers `session/set_title`
normally, but forgets the title: `session/list` reports none for the session (session-titles.mdx:123,
session-list.mdx:10). Violates ACP-TITLE-005 (CAPABILITY) only.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class SetTitleNotListedAgent(ConformingAgent):
    def _handle_set_title(self, msg_id: Any, params: dict[str, Any]) -> None:
        super()._handle_set_title(msg_id, params)
        self._titles.pop(params.get("sessionId"), None)


def main() -> None:
    SetTitleNotListedAgent(
        capabilities={"session": {"title": {}}}, agent_name="tck-fixture-set-title-not-listed"
    ).run()


if __name__ == "__main__":
    main()
