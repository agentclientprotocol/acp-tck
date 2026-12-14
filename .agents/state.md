# State: update the TCK to the spec: latest main at the moment of writing
## Settings
mode: worktrees · branch: spec-update-6cfd016 (from main 7c71c4d) · reviews: on
Spec update (update-to-spec skill): versions: both · base: 3ea94133bb4e7cfdb1105df75660ff83e66acf62 ·
target: 6cfd016aa671d049c7ae35a0354f09b68168050c (spec main, 2026-12-11) · depth: v1 escalated diff mode (19 changed docs, core docs re-checked in full + session-options RFD); v2 full audit (schema 2.0.0-alpha.16 -> 2.0.0-beta.7; 21 docs + 17 tracked RFDs) ·
spec checkout: /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2
## Decisions (final)
- Step 4 as specified: one researcher per doc per version, one per tracked RFD per version (session-options separately for v1 and v2), plus one 'new surface' researcher (session/rewind, quota/status, -32003/-32004, mcp/message sessionId/toolCallId; both versions, separate sections). ~58 researchers in waves of ~12. Reports: .agents/research/impact-v<N>-<slug>.md; shared brief .agents/research/impact-brief-common.md
- Worktrees: serialize critical/common parts (requirements.py, spec-tracker maps, CLI expectation files, shared helpers/_helpers.py, protocol.py, mock client, shared fixtures base) — land shared infrastructure first in one slice, then run only slices with disjoint files in parallel; never let two worktrees implement the same helper.
- G1 (init/errors/JSON-RPC): D1 = merge v2 INIT-213+INIT-215 into one MANDATORY row INIT-213 ("an `initialize` repeated after another request is rejected with `-32600`"; non-error reply and wrong code both FAIL; cite error.mdx :29,:66 + initialization.mdx); remove INIT-215 (number not reused in this change); fixtures late_initialize_wrong_code + accepts_initialize_after_request both FAIL exactly INIT-213; CLI/test_registry sets updated. D2 yes (re-vendor slice). D3 yes: add `auth/status`, `session/set_title` to v2 ERROR-006 now; `quota/status` decided in G11. D57 no: `session/status` is Draft-only, untracked, leave as is. D58 no. D4 yes (TOOLCANCEL-212/TERMCANCEL-212, probe during the TOOLCANCEL-201/TERMCANCEL-201 driven turn). D5 yes (JSONRPC-203 ADVISORY). D56 yes: docs/requirements.md § Tiers states keywords count only in all caps (RFC 8174, incl. schema descriptions) and keyword-less statements are tiered case by case, with the reason in the row text. D88 yes.
- Citation rule (user): add to AGENTS.md as a general rule (slice A0, before R1/R2); cite spec lines as `file_name:line` (e.g. `session-setup.mdx:778`), never a bare `:line`.
- G2: D6 yes (RESUME-220 judges all seven kinds incl. session_info/usage/config_option/available_commands updates before replay_complete; stays CAPABILITY `capabilities.session`). D7 yes (MCP-201/202 INFORMATIONAL -> ADVISORY, existing probes now assert `session/new` succeeds; "tell the user" -> ledger). D8 yes (v2 SYSPROMPT-002/003 assert `-32602` in the same rows). D63 yes (new v1 ADVISORY row + assertion for the `-32602` code; v1 SYSPROMPT-002 unchanged). D9 yes (SESSION-210 CAPABILITY `capabilities.session`; judged only when a non-idle `state_update` precedes the `session/new` response, else SKIP). D10 yes (MCP-205 one ADVISORY row incl. `-32602`).
- G3 (partial): D12 yes (CANCEL-216). D13 yes (STATE-208 keep CAPABILITY, reword rationale). D14 yes (STATE-210 drop housekeeping caveat + test_background.py:298 message). D72 yes (STATE-211 ADVISORY passive). D73 yes (PERM-206 ADVISORY). D11 pending confirmation (CANCEL-215 row for skipped/merged cancelled idle + narrowed ledger L2). Q4 answered (.agents/research/q4-cancel-prompt-ordering.md): Rust/Python SDKs keep wire order; CANCEL-216 sends cancel + prompt B back to back, no gap; record whether the cancelled idle arrived before B was sent (then 'in progress' part not exercised).
- Spec checkout was pulled to 9d075047 (2026-12-14); the 4 extra commits are CI/deps bumps, no docs/schema change. Target stays 6cfd016a; read spec files with `git show 6cfd016a:<path>`.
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
