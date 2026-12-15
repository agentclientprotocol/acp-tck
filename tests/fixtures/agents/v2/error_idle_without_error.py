#!/usr/bin/env python3
"""Fixture: every ordinary turn ends with an idle carrying `stopReason: "error"` and no `error`
field (cancelled turns still report `cancelled`). The Agent SHOULD include the failure
(prompt-lifecycle.mdx:1249): FAILs exactly the ADVISORY `ACP-STATE-211` within its `-k` scope,
so the verdict stays CONFORMANT.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class ErrorIdleWithoutErrorAgent(ConformingAgent):
    def _stop_reason(self) -> str:
        return "error"


def main() -> None:
    ErrorIdleWithoutErrorAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
