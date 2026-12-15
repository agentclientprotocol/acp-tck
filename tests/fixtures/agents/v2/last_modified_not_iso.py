#!/usr/bin/env python3
"""Non-conforming fixture: sends a text block whose `annotations.lastModified` is not ISO 8601 (`"yesterday"`;
content.mdx:42: `lastModified` is an ISO 8601 string).

FAILs the ADVISORY `ACP-CONTENT-202` only; the block is schema-valid (the field is a plain string).
`ACP-CONTENT-201` SKIPs (no icon).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _content import ContentBlockAgent  # noqa: E402

_BLOCKS = [{"type": "text", "text": "tck", "annotations": {"lastModified": "yesterday"}}]


def main() -> None:
    ContentBlockAgent(capabilities={"session": {}}, content_blocks=_BLOCKS).run()


if __name__ == "__main__":
    main()
