#!/usr/bin/env python3
"""Non-conforming fixture: advertises only the `capabilities.session` baseline but still serves
`quota/status` instead of answering `-32601`, since `capabilities.quota` was not advertised
(error.mdx:44).

FAILs exactly `ACP-ERROR-006` (MANDATORY).
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class AnswersUnadvertisedQuotaStatusAgent(ConformingAgent):
    def _handle_request(self, method: str, msg_id: Any, params: dict[str, Any]) -> None:
        if method == "quota/status":
            self._reply(msg_id, self._quota_snapshot())
            return
        super()._handle_request(method, msg_id, params)


def main() -> None:
    AnswersUnadvertisedQuotaStatusAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
