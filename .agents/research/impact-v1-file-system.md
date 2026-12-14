# Impact: v1 `docs/protocol/v1/draft/file-system.mdx` (3ea94133 -> 6cfd016a)

Depth: diff mode. Spec checkout `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2` at `6cfd016a`.

## Answer

The doc has 3 hunks. All are link-target fixes (`/protocol/v1/...` -> `/protocol/v1/draft/...`). No normative sentence, no tier and no wording changed. Counts:

- unchanged: 5 (all rules)
- citation-only change: 0
- changed text, tier or gate: 0
- removed: 0
- new: 0
- new deliberate non-requirement: 0

`ACP-CLIENTCAP-001`'s `file-system.mdx:10,29` citation stays correct, because the target doc has the same line count and the same text at those lines.

Decisions for the user: none required. One optional item is under Open questions (the doc's Client-side `## Security` rules have no ledger entry, and did not at the base either).

## Hunks (`git diff 3ea94133..6cfd016a -- docs/protocol/v1/draft/file-system.mdx`)

| Target line | Change |
|---|---|
| `file-system.mdx:10` | Link `#client-capabilities`: `/protocol/v1/initialization` -> `/protocol/v1/draft/initialization`. The sentence "Agents **MUST** verify that the Client supports these capabilities..." is unchanged. |
| `file-system.mdx:50-52` | `sessionId` description (read): link `/protocol/v1/session-setup#session-id` -> `/protocol/v1/draft/session-setup#session-id`. Re-wrapped only. |
| `file-system.mdx:97-99` | Same for `fs/write_text_file`. |

Anchors resolve at the target: `### Client capabilities` is in `initialization.mdx` (`## ... ### Client capabilities` at line 117), and `session-setup.mdx` has `## Session ID` (line 458) and `### Workspace root security` (line 481).

## Rule classification

| Rule (target line) | Where tracked | Classification |
|---|---|---|
| Agents **MUST** verify client `fs` support before using fs methods (`file-system.mdx:10`) | `ACP-CLIENTCAP-001` (MANDATORY, no gate) | unchanged |
| If `readTextFile`/`writeTextFile` is false or absent, Agent **MUST NOT** call the matching method (`file-system.mdx:29`) | `ACP-CLIENTCAP-001` | unchanged. Citation lines 10,29 still valid. |
| Client **MUST** create the file if it doesn't exist (`file-system.mdx:105`) | none | unchanged. Client-side; the TCK is the client, so the agent under test is not bound by it. |
| Clients **SHOULD** check paths against the session root set, and deny or ask outside it (`file-system.mdx:127`) | none | unchanged. Client-side. |
| Clients **SHOULD** ask the user before `fs/write_text_file` touches execution/approval-controlling files (`file-system.mdx:128`) | none | unchanged. Client-side. |

The `## Security` section (lines 123-128) is in the base too (the diff does not touch it).

## Dependencies on changed core docs

- `initialization.mdx` changed (127 lines) and `session-setup.mdx` changed (16 lines), but neither changed anything this doc relies on. The `fs` capability definition (`FileSystemCapabilities`, `readTextFile`, `writeTextFile`) only has its schema doc link anchor changed: `.../initialization#filesystem` -> `.../initialization#file-system` (`schema/v1/schema.unstable.json`, description text only). The `fs` shape and defaults are unchanged.
- `ACP-CLIENTCAP-001` also cites `subagents.mdx:95,157` and the schema def. Those belong to the subagents and schema units, not this one.

## Registry and ledger entries citing this doc

- `src/tck/v1/requirements.py:1265-1285`, `ACP-CLIENTCAP-001`: citation `docs/protocol/v1/draft/file-system.mdx:10,29; docs/protocol/v1/draft/subagents.mdx:95,157; schema/v1/schema.unstable.json#/$defs/FileSystemCapabilities (Req 29)`. No change needed for the file-system part.
- `spec-tracker/maps/v1.toml`: no entry cites `file-system.mdx` (grep found none). Lines 83, 134 and 519 mention the root set or `fs/*` but cite `session-setup.mdx` and `subagents.mdx`.
- No other row cites this doc.

## Test impact

None. No fixture, mock-client or CLI expectation changes. `ACP-CLIENTCAP-001` keeps its text, tier and judge; only the spec-tracker baseline pin (`@ <commit>` in the citations) moves in the normal spec-update bump.

## Discrepancies

None found.

## Open questions

- Optional, pre-existing (not caused by this update): the two `## Security` SHOULDs (`file-system.mdx:127-128`) and the `MUST create the file` rule (`:105`) are directed at the Client, which is the TCK's role, so an agent cannot be judged on them. They have no `[[not_requirement]]` entry in `spec-tracker/maps/v1.toml`. If the ledger is meant to cover every normative sentence in a tracked doc, add one entry for them, with a reason along the lines of "client-directed: the TCK is the client, so the agent under test is not bound by it". Whether `file-system.mdx` is a tracked/core doc under `docs/spec-updates.md` was not checked here, so the orchestrator should confirm before routing this.
