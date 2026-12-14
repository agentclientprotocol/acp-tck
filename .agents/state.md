# State: update the TCK to the spec: latest main at the moment of writing
## Settings
mode: worktrees · branch: spec-update-6cfd016 (from main 7c71c4d) · reviews: on
Spec update (update-to-spec skill): versions: both · base: 3ea94133bb4e7cfdb1105df75660ff83e66acf62 ·
target: 6cfd016aa671d049c7ae35a0354f09b68168050c (spec main, 2026-12-11) · depth: v1 escalated diff mode (19 changed docs, core docs re-checked in full + session-options RFD); v2 full audit (schema 2.0.0-alpha.16 -> 2.0.0-beta.7; 21 docs + 17 tracked RFDs) ·
spec checkout: /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2
## Decisions (final)
- Step 4 as specified: one researcher per doc per version, one per tracked RFD per version (session-options separately for v1 and v2), plus one 'new surface' researcher (session/rewind, quota/status, -32003/-32004, mcp/message sessionId/toolCallId; both versions, separate sections). ~58 researchers in waves of ~12. Reports: .agents/research/impact-v<N>-<slug>.md; shared brief .agents/research/impact-brief-common.md
- Worktrees: serialize critical/common parts (requirements.py, spec-tracker maps, CLI expectation files, shared helpers/_helpers.py, protocol.py, mock client, shared fixtures base) — land shared infrastructure first in one slice, then run only slices with disjoint files in parallel; never let two worktrees implement the same helper.
## Done
- Step 2 inventories — .agents/research/spec-diff-v{1,2}.md
## Next
- Step 4: 57/58 impact reports done (.agents/research/impact-*.md); waiting on impact-new-surface.md.
- Then: one researcher consolidates all reports into .agents/research/plan-draft.md (dedupe ids/overlaps, decision list, slice plan); orchestrator presents step-5 plan to user.
- Known re-vendor items: map heading 'Communication model' (v2.toml:145); SESSION_UPDATE_KIND += session_rewound; test_validation.py ERROR_CODES pin; hand-remap of docstring/fixture line refs; RFD stage relabels; rfd_audit -> 6cfd016a in both maps; 'Draft > v2' examples in docs/requirements.md:135, docs/spec-updates.md:43; v2 'Draft' wording (VENDORED, development.md, CLAUDE.md, CLI help, docstrings).
## Step 5 discussion (plan: .agents/research/plan-draft.md), group by group
G1 init/errors/JSON-RPC (D1-D5,D56,D57,D58,D88) · G2 v2 session setup (D6-D10,D63) · G3 prompt/cancel (D11-D14,D72,D73,Q4) ·
G4 tool calls/permissions (D15-D18,D85,D86,Q11) · G5 auth (D19-D26,D59-D61,Q1) · G6 titles (D27,D28,D67, plain-text ledger) ·
G7 list (D29,D30) · G8 config options (D31-D37,D62,D68-D71,Q5,Q10) · G9 fork/cursors (D38-D42,D64-D66,D89) ·
G10 subagents (D43-D46,D82,Q3,Q12) · G11 rewind/quota (D47-D51,Q9) · G12 content/ext/plans/commands (D52-D55,D74-D80, planId) ·
G13 replay/idempotency follow-ups (D83,D84,D87,Q2) · G14 mechanical wording (v2 Preview wording, cosmetics) · G15 process (README timing, option A/B, Q7,Q8)
Answers recorded under Decisions as each group closes.
## Open questions (waiting on the user)
