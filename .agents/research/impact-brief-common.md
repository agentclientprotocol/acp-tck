# Impact research: common brief (spec update 3ea94133 -> 6cfd016a)

Shared instructions for every step-4 impact researcher. Your own brief names your unit (one doc or one
tracked RFD, one version), your report path, and any unit-specific notes.

## Inputs

- Spec checkout: `/Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2`. Base
  `3ea94133bb4e7cfdb1105df75660ff83e66acf62`, target `6cfd016aa671d049c7ae35a0354f09b68168050c`
  (= checkout `main` HEAD; do not pull or modify the checkout). Read target files with
  `git -C <checkout> show 6cfd016a:<path>` or directly from the working tree.
- Change inventories: `.agents/research/spec-diff-v1.md`, `.agents/research/spec-diff-v2.md`. Their
  Appendix A (verbatim `spec-impact` output) gives, per doc: the hunks -> sections (section 2), the
  link fan-out (section 5: docs it links to and docs linking to it), and the affected registry rows
  and ledger entries (section 6). Use the section for your doc. Get the actual hunks with
  `git -C <checkout> diff 3ea94133..6cfd016a -- <path>`.
- Registry: `src/tck/v<N>/requirements.py` (source of truth for what the version checks). Ledger of
  deliberate non-requirements and core-doc list: `spec-tracker/maps/v<N>.toml`. Find every row and
  ledger entry that cites your doc (grep the doc path/anchor), not only those inside a hunk.
- Contracts to read first: `docs/requirements.md` (ids, tiers, citations, ledger rules) and
  `docs/spec-updates.md`. Skim `docs/writing-tests.md` and `docs/mock-client.md` for what the TCK
  can observe (the TCK is the client; the agent under test is a subprocess).
- `v1` and `v2` are separate packages and gate features differently. Never copy a reason, tier or
  "not observable" claim from the other version without re-deriving it for your version.

## What to do

Read the **whole** doc at the target, not just the hunks, and check the rules it depends on in the
docs it links to (and the core docs it assumes). Then classify every requirement the doc states or
the registry/ledger attributes to it as exactly one of:

- **unchanged**;
- **citation-only change** (give the new citation: path + section anchor/line at the target);
- **changed text, tier, or capability gate** (old vs new, with the spec sentence);
- **removed** (the rule is gone from the spec at the target);
- **new** (proposed id prefix, text, tier, gate, citation, and how a test would observe it);
- **new deliberate non-requirement** (proposed ledger entry with its reason).

## Rules

- **Docs take precedence** over RFDs for the same behaviour: cite the docs/schema as primary, take
  row text and tier from them, cite the RFD only as secondary context; on a conflict follow the
  docs and record the discrepancy.
- **Tier cap for rules stated only in an RFD:** never `MANDATORY`. A MUST is `CAPABILITY` behind a
  real gate or an `inferred:<feature>` gate (feature has no `initialize` marker); else `ADVISORY`.
  A SHOULD is `ADVISORY`.
- **Draft RFDs are not tracked**: cite one only where nothing else states the rule. Completed RFDs
  are not tracked either; prefer the docs that absorbed them.
- Label every RFD citation with its stage at the target, e.g. `(Preview RFD)`, `(Completed RFD)`.
  Stage moves in range: get-auth-state, session-set-title, speed-config-category: Draft->Completed;
  plan-operations, subagents: Preview->Completed; session-options and all 16 `rfds/v2/*`:
  Draft->Preview (`rfds/v2/*` are tracked for v2 only); new Draft: quotas-and-limits,
  session-rewind, token-usage; end-turn-token-usage removed.
- A new deliberate non-requirement must not rest on a TCK choice ("the TCK never advertises X"). If
  the rule becomes observable when the TCK changes its own behaviour, propose a row that can SKIP,
  or a ledger entry marked "Deferred" with the real blocker.
- Watch for retiering from the upstream RFC 2119 keyword sweep (lowercase may/should -> MAY/SHOULD,
  new MUSTs), stabilization (unstable -> stable features; "Unstable" prose in row descriptions),
  removed "malformed value" text, and rules that were RFD-only but are now in the docs (the tier
  cap no longer applies; flag the retier as a decision).
- Consult the reference SDKs (skills `check-rust-sdk`, `check-python-sdk`) only where a requirement
  relies on runtime behaviour the spec leaves implicit or the text is silent/ambiguous.

## Report

Write only your report file. Structure: a short **Answer** (counts per category, the decisions the
user must make), then a table or list per category with ids, old -> new, exact target citations
(path:line and anchor), and quotes of the deciding spec sentences. Then **Test impact** (which
tests/fixtures/CLI expectations would change), **Discrepancies**, **Open questions**. Final message
to the orchestrator: <= 15 lines: counts, proposed new rows/ledger entries, retier/removal decisions.
