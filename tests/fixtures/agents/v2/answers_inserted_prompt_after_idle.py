#!/usr/bin/env python3
"""Conforming fixture, for `--cancel-prompt __hang__`: a prompt arriving while a `__hang__` prompt
is still running is inserted into that work right away instead of being held. The agent writes
its user message, a reply chunk and the idle that ends the merged work, and only then the
prompt's response. The response has no fixed order relative to those updates, the idle included
(prompt-lifecycle.mdx:407), so a response after the idle is no evidence the prompt was read after
the work ended: its user message came first. The key of a keyed prompt is recorded, so the retry
gets the same `messageId`. `ACP-PROMPT-209` and `ACP-PROMPT-215` PASS, `ACP-CANCEL-214` SKIPs
(nothing was held), and nothing FAILs within the `-k` scope of those rows.
"""

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from _base import ConformingAgent  # noqa: E402


class AnswersInsertedPromptAfterIdleAgent(ConformingAgent):
    def _prompt_while_busy(self, msg_id: Any, params: dict[str, Any]) -> None:
        session_id = params.get("sessionId")
        self._hanging_sessions.pop(session_id, None)
        self._touch(session_id)
        self._message_count += 1
        message_id = f"msg-{self._message_count:04d}"
        self._record_key(session_id, params.get("idempotencyKey"), message_id)
        self._send_user_message_update(session_id, message_id, params.get("prompt") or [])
        self._finish_turn(session_id)
        self._reply_to_prompt(msg_id, message_id)


def main() -> None:
    AnswersInsertedPromptAfterIdleAgent(capabilities={"session": {}}).run()


if __name__ == "__main__":
    main()
