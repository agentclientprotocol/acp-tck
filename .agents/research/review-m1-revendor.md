# Review: M1 re-vendor (c3bfb37..2cabdd3; 535d371 v1, 2cabdd3 v2)

Scope: re-vendor v1 and v2 from spec `3ea94133` to `6cfd016a` without changing any test verdict.
Ignored: d36e0bb and `.agents/`.

## How this was checked

- **Citations.** A script loaded every `Requirement` at c3bfb37 and at HEAD, plus every ledger entry
  in `spec-tracker/maps/v{1,2}.toml`. For each `*.mdx:lines` citation it compared the cited text at
  `3ea94133` (old lines) with the text at `6cfd016a` (new lines). Every pair whose text differed in
  substance was read by hand. All the hand-fixed rows in the brief were covered this way.
- **Prose references.** The same comparison ran over every `*.mdx:N` in `src/`, `tests/`, `docs/`
  and `README.md`, paired in order between the c3bfb37 and HEAD copy of each file. Bare `:N`
  references were matched to the nearest `*.mdx` named before them. It also ran over the inline
  references in row texts and ledger reasons.
- **Rust citations.** Each `.rs:line` citation was compared by hand between the two commits.
- **Vendored schema.** All four vendored files are byte-identical to
  `git show 6cfd016a:schema/v{1,2}/{schema,meta}.unstable.json`. `SCHEMA_REVISION` (both versions)
  matches `VENDORED.md`. The `1.38.0` and `2.0.0-beta.7` labels match `schema/v{1,2}/Cargo.toml` at
  `6cfd016a`. `SESSION_UPDATE_KIND` matches the schema's `SessionUpdate` consts.
- **RFD stages.** Read from `docs/docs.json` at `6cfd016a`:
  - Completed: subagents, get-auth-state, session-set-title, plan-operations, session-config-options.
  - Draft: session-fork, session-archive, session-status, proxy-chains, mcp-over-acp.
  - `rfds/v2/*` sit under "Preview > v2".

  Every `(<Stage> RFD)` label in `requirements.py` and the maps matches. No "Preview RFD" is left,
  and no stale "Unstable" label remains on subagents, plan, auth/status or set_title rows or prose.
  "Unstable" was kept where the feature is still unstable (OPTIONS, CURSOR, SUGGEST, CLIENTCAP-008/009/203).
- **Wording and references.** No "(Draft)" v2 wording remains in the shared files. `CLAUDE.md` is a
  symlink to `AGENTS.md`, so it is covered. No `.agents/` reference appears in product code.
- **Test runs.**
  - `uv run pytest`: 1241 passed.
  - `uv run --package spec-tracker pytest spec-tracker/tests --spec-repo ...`: 121 passed.
  - v1/v2 `test_registry.py` + `test_validation.py`: 128 passed.

## Findings

### 1. v2 terminal client-rule references only half remapped (`:602`, `:605`)

- **Severity:** should-fix
- **Confidence:** confirmed by reading
- **Where:**
  - `src/tck/v2/conformance/test_item_controls.py:32` ("client rule at :462/:602 ... because :465/:605 define")
  - `src/tck/v2/conformance/test_item_controls.py:46` (":462/:602")
  - `src/tck/v2/conformance/_helpers.py:3387`, `:3408`, `:3472` (":462/:602")
- **Defect:** the tool-call half moved from `:456`/`:459` to `:462`/`:465`. The terminal half stayed
  at `:602`/`:605`.
- **Evidence:** at `6cfd016a`, `tool-calls.mdx:602` is a closing code fence and `tool-calls.mdx:605`
  is a blank line. The terminal client MUST NOT is at `tool-calls.mdx:618` and the `-32602` answer is
  at `tool-calls.mdx:621`. The same docstrings already cite `tool-calls.mdx:465,621` a line earlier,
  and the per-row docstrings say ":618 because :621".
- **Fix:** `:462/:618` and `:465/:621`.
- **Failure scenario:** a reader checking why a probe is allowed to break a client rule finds no rule
  at the cited lines.

### 2. v2 MCP-over-ACP RFD reference not remapped

- **Severity:** should-fix
- **Confidence:** confirmed by reading
- **Where:** `src/tck/v2/conformance/test_jsonrpc.py:142`, which still cites `mcp-over-acp.mdx:225,257`.
- **Evidence:** at `6cfd016a`, `docs/rfds/mcp-over-acp.mdx:225` and `docs/rfds/mcp-over-acp.mdx:257`
  are blank lines. The quoted text ("receives no response", the EOF/cancellation rule) is now at
  `mcp-over-acp.mdx:318,350`. The v1 sibling, `src/tck/v1/conformance/test_jsonrpc.py:183`, was
  updated to `:318,350`; v2 was missed.
- **Failure scenario:** the citation points at blank lines.

### 3. v1 Rust-source citations not remapped

- **Severity:** should-fix
- **Confidence:** confirmed by reading
- **Where:**
  - `src/tck/v1/requirements.py:2201`, ACP-ERROR-001: `agent-client-protocol-schema/src/v1/error.rs:40-42`
  - `src/tck/v1/requirements.py:60`, ACP-JSONRPC-002: `agent-client-protocol-schema/src/v1/error.rs:25-49`
- **Defect:** `error.rs` changed upstream (+195/-2). For ACP-ERROR-001:
  - `error.rs:40-42` at `6cfd016a` is the `code` field doc ("A number indicating the error type").
  - The row's subject, the message "SHOULD be limited to a concise single sentence", is now at `error.rs:43-45`.
  - The row text also still quotes it in lowercase ("should"), while the source now says "SHOULD".

  For ACP-JSONRPC-002:
  - `error.rs:25-49` now starts at the `Result` type alias and ends before `pub data` and the struct close.
  - The `Error` struct is at `error.rs:28-52`.
- **Root cause:** `spec-impact --fix` only rewrites `.mdx` lines, and `docs/spec-updates.md:77-82`
  does not say that other line citations need a manual check.
- **Follow-up:** add that to `docs/spec-updates.md`.
- **Not affected:** `serde_util.rs:30-38` and `rpc.rs:11-13` are unchanged and still correct.

### 4. v1 ledger entry remapped to the wrong `subagents.mdx` line

- **Severity:** should-fix (low)
- **Confidence:** confirmed by reading
- **Where:** `spec-tracker/maps/v1.toml:452` cites `subagents.mdx:152-153,478`.
- **Defect:** the entry says an already-issued interaction is not moved to another session. Its old
  third line, `subagents.mdx:462` ("It stays attributed to that child and MUST NOT move to the
  parent..."), is at `subagents.mdx:470` at `6cfd016a` (+8). Line 478 is the late-response rule,
  which `v1.toml:482` cites for its own entry.
- **Fix:** `subagents.mdx:152-153,470`.

### 5. PATCH-203 docstring off by two lines

- **Severity:** nit
- **Confidence:** confirmed by reading
- **Where:** `src/tck/v2/conformance/test_patches.py:113` cites `prompt-lifecycle.mdx:401`.
- **Defect:** upstream inserted a paragraph at `prompt-lifecycle.mdx:401` ("The Agent owns the
  inserted message..."). The distinct-`messageId` MUST is at `prompt-lifecycle.mdx:403`, which is what
  the row's own citation (`src/tck/v2/requirements.py:4252`) says.

### 6. v2 ledger reason describes the old line

- **Severity:** nit
- **Confidence:** plausible
- **Where:** `spec-tracker/maps/v2.toml:721`, ledger entry for `tool-calls.mdx:391`.
- **Defect:** the reason says "ACP-PERM-002 covers the other half of the line (acting on a selected
  option)". At `6cfd016a` the other half of `tool-calls.mdx:391` reads "Neither the display name nor
  the spelling of `optionId` overrides a rejection". The old line's "SHOULD act on the selected
  option according to its known kind" is gone.
- **Fix:** either reword the reason, or confirm that PERM-002 covers the new half.

### 7. Bare `:NNN` references violate the citing rule

- **Severity:** nit
- **Confidence:** confirmed by reading
- **Where:** about 80 bare references that M1 renumbered, mostly in v2 docstrings. Examples:
  - `src/tck/v2/conformance/_helpers.py:2368` ("(:218)")
  - `src/tck/v2/conformance/test_session_capabilities.py:874` (":383")
  - `src/tck/v2/conformance/test_idempotency.py:274` ("(:486)")
  - `spec-tracker/maps/v1.toml` ("Completed RFD :979")
- **Defect:** `AGENTS.md:73-75` says to always name the file, never a bare `:778`.
- **Context:** the bare refs existed before M1, so this is not a regression. It matters here because
  bare references cannot be checked mechanically, which is how finding 1 slipped through. Optional
  follow-up.

## Checked and scheduled elsewhere (not findings)

- **v2 ACP-OPTIONS-003** (`src/tck/v2/requirements.py:3769-3776`) now cites `error.mdx:72`, which
  lists `session/options`, but the row text still says that list "omits `session/options`". This is
  owned by V2-k (D34 in `.agents/research/plan-final.md:1334`).
- Items from the brief's deferred list were not flagged:
  - v1 CURSOR-003 wording, AUTH-005 parenthetical, RESUME-220 logic, the late-response split;
  - ledger changes: session-set-title deletion (`v1.toml:604-607`, `v2.toml:950`), auth L2/L3/L7, E6, v2 ledger[30].
