"""`acp-tck` console-script entry point: parses TCK options and runs the packaged conformance
suite for the selected protocol version (`tck.v1.conformance` by default, or
`tck.v2.conformance` with `--protocol-version 2`) via pytest, loading that version's plugin
module explicitly (see `tck/common/plugin.py`'s module docstring for why it is not a `pytest11`
auto-registered plugin).
"""

from __future__ import annotations

import argparse
import shlex
import shutil
import sys
import tempfile
from importlib.metadata import PackageNotFoundError, version as _pkg_version
from pathlib import Path

import pytest


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="acp-tck",
        description="Run the ACP Test Compatibility Kit against an agent launched as a stdio subprocess.",
    )
    parser.add_argument(
        "--protocol-version",
        type=int,
        choices=(1, 2),
        default=1,
        metavar="{1,2}",
        help="ACP protocol version to run the conformance suite for (default: 1). 2 is in Preview "
        "upstream (schema 2.0.0-beta.N); the TCK checks the v2 draft pages and the unstable schema, "
        "which may still change.",
    )
    parser.add_argument("--agent-cwd", default=None, metavar="DIR", help="Working directory for the agent.")
    parser.add_argument(
        "--agent-env",
        action="append",
        default=[],
        metavar="KEY=VAL",
        help="Environment variable to overlay on the agent's process; repeatable.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        metavar="S",
        help="Deadline in seconds: a whole prompt turn, or a single response to any other request.",
    )
    parser.add_argument(
        "--startup-timeout", type=float, default=30.0, metavar="S", help="Startup timeout in seconds."
    )
    parser.add_argument(
        "--test-timeout",
        type=float,
        default=120.0,
        metavar="S",
        help="Per-test wall-clock watchdog in seconds (default: 120), passed through as "
        "--tck-test-timeout. Fails a hung test cleanly (closing the agent process) instead of "
        "hanging the whole run.",
    )
    parser.add_argument(
        "--cancel-prompt",
        default=None,
        metavar="TEXT",
        help="Prompt text for the cancellation tests (ACP-CANCEL-001/002), passed through as "
        "--tck-cancel-prompt. Pick something that keeps the agent under test busy long enough "
        "for session/cancel to land while the turn is still in flight -- otherwise those tests "
        "SKIP with reason 'cancellation not exercised', which means what it says, not that the "
        "agent failed conformance. Default: a long free-form writing prompt.",
    )
    parser.add_argument(
        "--subagent-prompt",
        default=None,
        metavar="TEXT",
        help="Prompt text for the turn on the connection that advertises "
        "`clientCapabilities.subagents`, which the ACP-SUBAGENT-* rows (and v1's "
        "ACP-CLIENTCAP-001..003) judge, passed through as --tck-subagent-prompt. Pick something "
        "that makes the agent delegate to a subagent -- otherwise those rows SKIP. The turn gets "
        "one --timeout as a whole, so raise it for a delegating turn. Default: a short built-in "
        "text.",
    )
    parser.add_argument(
        "--subagent-cancel-prompt",
        default=None,
        metavar="TEXT",
        help="Prompt text for the child-cancel turn (ACP-SUBAGENT-016/017 and, in v2, "
        "ACP-SUBAGENT-202 and the child ACP-TOOLCANCEL-203/ACP-TERMCANCEL-203), passed through "
        "as --tck-subagent-cancel-prompt. Pick something that makes the agent delegate to a "
        "long-running subagent. Default: --cancel-prompt.",
    )
    parser.add_argument(
        "--auth-method",
        default=None,
        metavar="ID",
        help="An `authMethods[*].id` advertised by the agent under test, passed through as "
        "--tck-auth-method. Required to test session-dependent requirements against an agent "
        "that gates session/new behind authentication -- without it, those tests SKIP with a "
        "hint and the verdict cannot be CONFORMANT.",
    )
    parser.add_argument(
        "--allow-logout",
        action="store_true",
        help="Opt in to actually calling logout against the agent under test (ACP-AUTH-004: "
        "`logout` in v1, `auth/logout` in v2), passed through as --tck-allow-logout. Off by "
        "default because it may revoke the operator's own credentials for whatever account the "
        "agent is authenticated as -- without it, the requirement SKIPs instead of exercising "
        "the method. The logout "
        "test (marked `revokes`) runs last, after every other test.",
    )
    parser.add_argument(
        "--close-grace",
        type=float,
        default=None,
        metavar="S",
        help="Grace period in seconds budgeted at each stage of the agent-process shutdown "
        "ladder on teardown, passed through as --tck-close-grace (default: 2.0). A real agent "
        "under test should not normally need this changed.",
    )
    parser.add_argument(
        "--report-json",
        default=None,
        metavar="PATH",
        help="Write the full JSON report (per-requirement status, verdict, failure diagnostics) "
        "to this path, passed through as --tck-report-json.",
    )
    parser.add_argument("-k", dest="expression", default=None, metavar="EXPR", help="pytest -k expression.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose pytest output.")
    parser.add_argument("--version", action="store_true", help="Print the acp-tck version and exit.")
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        metavar="-- <command> [args...]",
        help="The agent command to run, after a `--` separator, e.g. `-- python agent.py`.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.version:
        try:
            print(f"acp-tck {_pkg_version('acp-tck')}")
        except PackageNotFoundError:
            print("acp-tck (version unknown; package not installed)")
        return 0

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("no agent command given; pass it after `--`, e.g. `acp-tck -- python agent.py`")

    version_dir = "v2" if args.protocol_version == 2 else "v1"
    plugin_module = f"tck.{version_dir}.plugin"
    conformance_dir = Path(__file__).parent / version_dir / "conformance"

    pytest_args: list[str] = [
        str(conformance_dir),
        "-p",
        plugin_module,
        "-p",
        "no:cacheprovider",
        # The TCK's report only works in a single process; this makes a stray `-n` fail loudly.
        "-p",
        "no:xdist",
        # Explicit config: discovery would treat option values that are existing paths (agent
        # command, `--agent-cwd`, ...) as path args, since the plugin options are not registered
        # yet when pytest resolves its config, and could walk up to an outer project's config.
        "-c",
        str(conformance_dir / "pytest.ini"),
        "--rootdir",
        str(conformance_dir),
        "--tck-agent-cmd",
        shlex.join(command),
        "--tck-timeout",
        str(args.timeout),
        "--tck-startup-timeout",
        str(args.startup_timeout),
        "--tck-test-timeout",
        str(args.test_timeout),
        # Show skip reasons -- e.g. a SKIPPED cancel test is a meaningful outcome, not noise.
        "-rs",
    ]
    if args.agent_cwd is not None:
        pytest_args += ["--tck-agent-cwd", args.agent_cwd]
    for env in args.agent_env:
        pytest_args += ["--tck-agent-env", env]
    if args.cancel_prompt is not None:
        pytest_args += ["--tck-cancel-prompt", args.cancel_prompt]
    if args.subagent_prompt is not None:
        pytest_args += ["--tck-subagent-prompt", args.subagent_prompt]
    if args.subagent_cancel_prompt is not None:
        pytest_args += ["--tck-subagent-cancel-prompt", args.subagent_cancel_prompt]
    if args.auth_method is not None:
        pytest_args += ["--tck-auth-method", args.auth_method]
    if args.allow_logout:
        pytest_args.append("--tck-allow-logout")
    if args.report_json is not None:
        pytest_args += ["--tck-report-json", args.report_json]
    if args.close_grace is not None:
        pytest_args += ["--tck-close-grace", str(args.close_grace)]
    if args.expression is not None:
        pytest_args += ["-k", args.expression]
    if args.verbose:
        pytest_args.append("-v")

    # Private per-run basetemp: pytest's default root (`pytest-of-<user>/`) is shared, so concurrent
    # `acp-tck` runs race in its numbered-dir/`pytest-current` symlink cleanup and crash at session
    # finish. `--report-json` is a user-supplied path, so it is not affected by removing this dir.
    basetemp = tempfile.mkdtemp(prefix="acp-tck-")
    try:
        return pytest.main([*pytest_args, "--basetemp", basetemp])
    finally:
        shutil.rmtree(basetemp, ignore_errors=True)
