# Pinned upstream SDK revisions the cross-check baseline is defined for. Sourced by `run.sh`
# (and read by the pin-consistency test in `tests/`); the single source of truth for both SDKs.
#
# Bump procedure: edit this file, run `uv add --project cross-check agent-client-protocol==<tag>`,
# re-run `run.sh`, then update the `--expect` lines (run.sh and .github/workflows/ci.yml).
#
# Each SHA must be the commit its release tag points at: `git ls-remote --tags <url> <tag>^{}`.

# Rust SDK `v5.9.0`, the latest stable release. Has the `unstable_protocol_v2` cargo feature (the v2
# leg).
RUST_SDK_URL=https://github.com/agentclientprotocol/rust-sdk
RUST_SDK_TAG=v5.9.0
RUST_SDK_SHA=ba6ead7e57b622fa7bc8ceb07c9c7a93dec3ddd0

# Python SDK `1.1.0`, the latest stable release. Its tag must equal the `agent-client-protocol==`
# pin in `pyproject.toml` (the version the agents actually run on); `echo_agent.py` is taken from
# this checkout.
PYTHON_SDK_URL=https://github.com/agentclientprotocol/python-sdk
PYTHON_SDK_TAG=1.1.0
PYTHON_SDK_SHA=9aedba35a3d991cfebcc1e3b2d8c9cf9a335edf2
