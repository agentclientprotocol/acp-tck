#!/usr/bin/env python3
"""Non-conforming fixture: sends an agent message chunk whose content block has an unrecognized `type`
that does not begin with `_` (`"hologram"`), which the schema's `ContentBlock` `other` branch accepts
(content.mdx:38: custom content block types MUST begin with `_`).

FAILs `ACP-ENUM-201` only: no `ACP-SCHEMA-001`/`ACP-PROMPT-002` cascade, since the fallback branch accepts
any string `type`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _content import ContentBlockAgent  # noqa: E402

_BLOCKS = [{"type": "hologram", "text": "tck"}]


def main() -> None:
    ContentBlockAgent(capabilities={"session": {}}, content_blocks=_BLOCKS).run()


if __name__ == "__main__":
    main()
