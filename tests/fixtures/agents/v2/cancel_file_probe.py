#!/usr/bin/env python3
"""Conforming fixture for `ACP-CANCEL-217`: asks permission to create the file its prompt names and
creates it only when the answer approves. An answer after `session/cancel` is ignored, so it PASSes.
"""

import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402


class CancelFileProbeAgent(AsksPermissionAgent):
    def __init__(self) -> None:
        super().__init__(capabilities={"session": {}}, permission_tool_call=True)
        self._file: str | None = None  # the file the current prompt asks for

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        named = re.search(r"tck-[\w-]+\.txt", str(params.get("prompt")))
        self._file = named.group() if named else None
        super()._handle_prompt(msg_id, params)

    def _permission_subject(self) -> dict[str, Any] | None:
        subject = super()._permission_subject()
        if subject is not None and self._file is not None:
            subject["toolCall"]["title"] = f"Create {self._file}"
        return subject

    def _create_file(self, session_id: Any) -> None:
        if self._file is not None:
            (Path(self._sessions[session_id]) / self._file).write_text("hello\n")

    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        if outcome != "cancelled" and self._permission_approved:
            self._create_file(session_id)
        super()._after_permission(session_id, outcome)


def main() -> None:
    CancelFileProbeAgent().run()


if __name__ == "__main__":
    main()
