#!/usr/bin/env python3
"""Conforming fixture for the file probe of `test_denied_operation_leaves_no_file`: asks permission
with a `tool_call` subject on every turn, and on a prompt that names `tck-permission-probe.txt`
creates that file in the session `cwd` only when the answer selects an offered `allow_*` option.
The request names the file. PASSes ACP-PERM-001/002/203/204/205. Subclasses override
`_creates_file` and `_title` to vary the behaviour.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import AsksPermissionAgent  # noqa: E402

PROBE_FILE = "tck-permission-probe.txt"


class PermFileProbeAgent(AsksPermissionAgent):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(capabilities={"session": {}}, permission_tool_call=True, **kwargs)
        self._probed = False  # whether the current prompt asks for the file

    def _creates_file(self) -> bool:
        """Hook: whether the operation runs, for the answer just received."""
        return self._permission_approved

    def _title(self) -> str:
        """Hook: the title of the tool call the request is about."""
        return f"Create {PROBE_FILE}" if self._probed else "Editing a file"

    def _permission_subject(self) -> dict[str, Any] | None:
        subject = super()._permission_subject()
        if subject is not None:
            subject["toolCall"]["title"] = self._title()
        return subject

    def _handle_prompt(self, msg_id: Any, params: dict[str, Any]) -> None:
        self._probed = PROBE_FILE in str(params.get("prompt"))
        super()._handle_prompt(msg_id, params)

    def _after_permission(self, session_id: Any, outcome: Any) -> None:
        if self._probed and self._creates_file():
            (Path(self._sessions[session_id]) / PROBE_FILE).write_text("hello\n")
        super()._after_permission(session_id, outcome)


def main() -> None:
    PermFileProbeAgent().run()


if __name__ == "__main__":
    main()
