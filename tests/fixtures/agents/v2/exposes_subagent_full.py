#!/usr/bin/env python3
"""Conforming fixture within the `-k test_subagents` scope (a run that includes `test_cursors.py` also WARNs the
ADVISORY `ACP-FORK-005`: it announces no cursor, session-fork.mdx:122): `exposes_subagent.py`, except that it also advertises
`capabilities.session.delete` and `capabilities.session.fork`, so the child-session probes of the
subagents connection have two more methods to ask: `session/resume`, `session/fork`,
`session/delete` and `session/close` naming an announced child get `-32602`, `session/list` never returns a child and a later `session/new` never reuses a
child's ID. Must PASS every `ACP-SUBAGENT-*` row, `ACP-SUBAGENT-018`, `-019` and `-205` and
`ACP-LIST-004` included (non-vacuously, the fork and delete probes among them), within the `-k` scope of
`test_subagents`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from exposes_subagent import ExposesSubagentAgent  # noqa: E402

CAPABILITIES = {"session": {"delete": {}, "fork": {}}}


class ExposesSubagentFullAgent(ExposesSubagentAgent):
    pass


def main() -> None:
    ExposesSubagentFullAgent(
        capabilities=CAPABILITIES, agent_name="tck-fixture-exposes-subagent-full"
    ).run()


if __name__ == "__main__":
    main()
