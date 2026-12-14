# State: update the TCK to the spec: latest main at the moment of writing
## Settings
mode: worktrees · branch: spec-update-6cfd016 (from main 7c71c4d) · reviews: on
Spec update (update-to-spec skill): versions: both · base: 3ea94133bb4e7cfdb1105df75660ff83e66acf62 ·
target: 6cfd016aa671d049c7ae35a0354f09b68168050c (spec main, 2026-12-11) · depth: v1 escalated diff mode (19 changed docs, core docs re-checked in full + session-options RFD); v2 full audit (schema 2.0.0-alpha.16 -> 2.0.0-beta.7; 21 docs + 17 tracked RFDs) ·
spec checkout: /Users/eugene/Documents/JetBrains/projects/agent-client-protocol-2
## Decisions (final)
- Step 4 as specified: one researcher per doc per version, one per tracked RFD per version (session-options separately for v1 and v2), plus one 'new surface' researcher (session/rewind, quota/status, -32003/-32004, mcp/message sessionId/toolCallId; both versions, separate sections). ~58 researchers in waves of ~12. Reports: .agents/research/impact-v<N>-<slug>.md; shared brief .agents/research/impact-brief-common.md
## Done
- Step 2 inventories — .agents/research/spec-diff-v{1,2}.md
## Next
- Step 4 impact research, waves: (1) core docs v1+v2, (2) remaining v1 docs + v1 session-options + new-surface, (3) remaining v2 docs, (4) v2 tracked RFDs. Then step 5 plan to user.
## Open questions (waiting on the user)
