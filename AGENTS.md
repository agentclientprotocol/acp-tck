# acp-tck

A Test Compatibility Kit for the [Agent Client Protocol](https://agentclientprotocol.com) (ACP).
It launches an agent implementation as a stdio subprocess and drives it through the protocol to
check conformance, reporting which requirements pass, fail, are not applicable, or were never
exercised.

- `src/tck/common/` is the version-agnostic core; `src/tck/v1/` and `src/tck/v2/` are
  self-contained per-version packages that never import each other. v2 is in Preview upstream (schema
  `2.0.0-beta.N`); the TCK checks the v2 *draft* pages and the unstable schema, which may still change.
- `src/tck/v{1,2}/requirements.py` is the source of truth for what each version checks.
- `spec-tracker/` and `cross-check/` are separate uv projects for maintenance tooling; read their
  READMEs before working on them.

## Docs

Read before changing code:

- [`docs/development.md`](docs/development.md): layout, setup, commands, CI, the vendored schema,
  and the plugin-shim footgun. Follow its [conventions](docs/development.md#conventions) (concise
  comments, `uv`-only exact pins).
- [`docs/testing.md`](docs/testing.md): running the repo's tests and how they work. Read before running or
  changing tests.
- [`docs/README.md`](docs/README.md): index of the contributor contracts (requirements, writing
  tests, the mock client, the harness, spec updates). Read the page covering what you change.
- [`README.md`](README.md): running the TCK, its options, and the report.

## Keeping docs current

`README.md`, `docs/` and the `spec-tracker/` and `cross-check/` READMEs must match the code. Update
them in the same change that makes them stale, not later:

- `README.md`: a new or changed CLI option, report field, tier or verdict rule, or a requirement
  that changes what ["What is covered"](README.md#what-is-covered) says for either version.
- `docs/`: a change to the contract a page describes (requirements and citations, test layout,
  the mock client, the harness, spec updates, CI, commands).

Before finishing, search the docs for the names, paths, ids and options you renamed, moved or
removed, and fix every hit.

## Citing sources

When you cite a line of a spec document or any other file (in prose, reports, review comments,
messages or docstrings), always name the file: `session-setup.mdx:778` or
`session-setup.mdx:660-661`, never a bare `:778` or "line 778".

When you refer to a rule, convention or doc in general, cite its source as `file:line` (e.g.
`docs/requirements.md:13`), never only an abstract label such as "Rule B" or "the ledger rule".

## Commands

```
uv sync --all-packages                                  # dev setup (plain `uv sync` drops spec-tracker)
uv run pytest -n 8                                      # all repo tests; fixed local workers, see docs/testing.md
uv run acp-tck -- python tests/fixtures/agents/v1/conforming.py
uv run acp-tck --protocol-version 2 -- python tests/fixtures/agents/v2/conforming.py
```

## Working files in `.agents/`

Never reference anything under `.agents/` in the final code: not in comments, docstrings,
`Requirement` citations, tests, or scripts. Those files are deleted before the PR merges, so such
a reference would dangle. A temporary reference is fine while the work that needs it is in
progress, but it must be removed or replaced with a permanent upstream citation or plain
explanation by the time that work is done.
