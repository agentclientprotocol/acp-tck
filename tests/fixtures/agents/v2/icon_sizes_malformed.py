#!/usr/bin/env python3
"""Non-conforming fixture: sends a `resource_link` block whose icon lists a `sizes` entry that is neither
`WxH` nor `any` (`"large"`; the `Icon.sizes` description says each string SHOULD be one of them).

FAILs the ADVISORY `ACP-CONTENT-201` only; the block is schema-valid. `ACP-CONTENT-202` SKIPs (no
`lastModified`).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _content import ContentBlockAgent  # noqa: E402

_BLOCKS = [{
    "type": "resource_link",
    "name": "doc",
    "uri": "https://example.com/doc",
    "icons": [{"src": "https://example.com/icon.png", "sizes": ["48x48", "large"]}],
}]


def main() -> None:
    ContentBlockAgent(capabilities={"session": {}}, content_blocks=_BLOCKS).run()


if __name__ == "__main__":
    main()
