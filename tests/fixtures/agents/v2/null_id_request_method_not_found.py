#!/usr/bin/env python3
"""Non-conforming fixture: a message with a `method` and `"id": null` is answered `-32601` (Method
not found) with `id: null`, as if it were an unknown request, instead of `-32600` (Invalid
request) (overview.mdx:20). FAILs exactly `ACP-JSONRPC-203`, which is ADVISORY, so the verdict
stays CONFORMANT.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class NullIdRequestMethodNotFoundAgent(ConformingAgent):
    def _handle_null_id_request(self) -> None:
        self._write(
            {"jsonrpc": "2.0", "id": None, "error": {"code": -32601, "message": "Method not found"}}
        )


def main() -> None:
    NullIdRequestMethodNotFoundAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
