#!/usr/bin/env python3
"""Positive control: sends a `resource_link` block with an icon that lists `48x48` and `any` `sizes`
and a `light` theme, and a text block with an ISO 8601 `annotations.lastModified` and a `user`
audience, so `ACP-CONTENT-201` and `ACP-CONTENT-202` PASS rather than SKIP (and `ACP-ENUM-201`
still PASSes for the content blocks, the icon theme and the audience).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _content import ContentBlockAgent  # noqa: E402

_BLOCKS = [
    {
        "type": "resource_link",
        "name": "doc",
        "uri": "https://example.com/doc",
        "icons": [{"src": "https://example.com/icon.png", "sizes": ["48x48", "any"], "theme": "light"}],
    },
    {
        "type": "text",
        "text": "tck",
        "annotations": {"lastModified": "2025-01-12T15:00:58Z", "audience": ["user"]},
    },
]


def main() -> None:
    ContentBlockAgent(capabilities={"session": {}}, content_blocks=_BLOCKS).run()


if __name__ == "__main__":
    main()
