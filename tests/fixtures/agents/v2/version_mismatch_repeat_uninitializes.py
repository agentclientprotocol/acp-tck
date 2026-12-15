#!/usr/bin/env python3
"""Non-conforming fixture: an `initialize` repeated with an unsupported version (`protocolVersion:
0`) is rejected with `-32022`, but it also drops the earlier initialization, so the next request
gets `-32600` as if the connection were not initialized. "A repeat that fails leaves the previous
successful initialization in effect" (initialization.mdx:139), and `-32022` is no exception:
FAILs exactly `ACP-INIT-212`. The omitted-version repeat fails with `-32602` and leaves the
initialization alone, as it should.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class VersionMismatchRepeatUninitializesAgent(ConformingAgent):
    def _reject_unsupported_version(self, msg_id, requested) -> None:
        super()._reject_unsupported_version(msg_id, requested)
        self._initialized = False


def main() -> None:
    VersionMismatchRepeatUninitializesAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
