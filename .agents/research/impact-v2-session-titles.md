# Impact: v2 `docs/protocol/v2/draft/session-titles.mdx` (new page), spec 3ea94133 -> 6cfd016a

**Sources checked:** agent-client-protocol @ `6cfd016aa671d049c7ae35a0354f09b68168050c` (checkout HEAD; base
`3ea94133`), docs + `schema/v2/schema{,.unstable}.json` + `schema/v2/meta.json` + Rust model
`agent-client-protocol-schema/src/v2/error.rs`; acp-tck working tree (`src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`, v2 tests/fixtures); sibling reports `impact-v2-error.md`, `impact-v2-overview.md`,
`impact-v2-initialization.md`, `impact-v1-session-titles.md` (read for id alignment only; every v2 tier/gate/reason
below is re-derived).
**Confidence:** high for the inventory, citations and line maps; medium for three tier calls on keyword-less
sentences (flagged as decisions).

## Answer

The page is new and stable: `docs/docs.json:140,166` list `protocol/v2/session-titles` and
`protocol/v2/draft/session-titles`; `schema/v2/meta.json:12` has `session_set_title`; `schema/v2/CHANGELOG.md:26`
"stabilize session titles"; `rfds/session-set-title` sits in the `Completed` group (`docs/docs.json:253,282`). The
gate is a real `initialize` marker, `capabilities.session.title` (session-titles.mdx:32-54), so the RFD tier cap does
not apply anywhere; the Completed RFD is secondary context only.

| Category | Count | Items |
|---|---|---|
| unchanged | 0 | |
| citation-only change | 1 | ledger `v2.toml:564-567` (session-list SHOULD) |
| changed text / tier / gate | 3 rows + 1 ledger | ACP-LIST-208, ACP-LIST-209 (drop "Unstable feature."; LIST-208 also drops its resolved RFD discrepancy note; new primary citation session-titles.mdx:122); ACP-ERROR-006 (add the `session/set_title` probe, endorsing overview D2); ledger `v2.toml:944-947` (stale "Deferred unstable method": delete, or narrow) |
| removed | 0 | |
| new rows | 7 recommended + 2 optional | ACP-TITLE-001, 002, 003, 004, 005, 006 (shared ids with v1), ACP-TITLE-201 (v2 retry), ACP-TITLE-202 (v2 split of empty-title rejection, optional, D3); ACP-TITLE-007 (optional) |
| new deliberate non-requirements | 2 (+1 fallback) | L1 "error message explains why"; L2 response `title` is plain text; L3 fallback for TITLE-007 |

**Decisions for the user**

- **D1. TITLE-001 tier and `data.sessionId` (v2 differs from v1).** Recommended: CAPABILITY, asserting
  `data.sessionId`. In v2, error.mdx:56 is a **MUST** that names the code and `data.sessionId`, and session-titles.mdx:109
  says "as for unknown sessions", exactly the wording ACP-FORK-203 (CAPABILITY, asserts `data.sessionId`) already relies
  on. v1's ADVISORY rests on v1's error.mdx SHOULD, which does not carry over. Alternative reading: error.mdx:60's "is an
  exception" exempts set_title from the whole MUST, leaving only keyword-less "gets `-32002`" (then ADVISORY, code only).
- **D2. TITLE-003 tier (v2 differs from v1).** Recommended: CAPABILITY, following ACP-FORK-204 (keyword-less "only has to
  exist", CAPABILITY). FAILs only on `-32002`. Alternative: ADVISORY as in v1.
- **D3. Empty-title rejection split.** Recommended: follow the v2 SESSION-204/209 and LIST-205/207 precedent: rejecting
  `""` at all is CAPABILITY (v2-only `ACP-TITLE-202`), the `-32602` code is ADVISORY (shared `ACP-TITLE-002`).
  Alternative: one ADVISORY row exactly as v1's TITLE-002.
- **D4. TITLE-006 (generated title must not replace a set title) as a FAIL-only ADVISORY row**, deleting the ledger
  entry. Recommended (a replacement is client-visible; the ledger's "clean window proves nothing" is true only of a PASS).
- **D5. TITLE-201 (retry)** from overview.mdx:293: recommended, ADVISORY, cheap (folds into TITLE-005's test).
- **D6. ERROR-006 gains `session/set_title`.** Recommended for v2 (the v1 researcher declined the analogous probe for v1;
  v2's ERROR-006 already probes other unadvertised methods whose docs also forbid the client to call them).
- **D7. TITLE-007** optional; else ledger L3.

## Rule-by-rule classification of session-titles.mdx (target)

| Line | Rule (quote) | Classification |
|---|---|---|
| 6 | "The Agent stores the new title with the session and returns the title it stored." | new: TITLE-004 (returns), TITLE-005 (stores) |
| 8 | Agents title sessions themselves and report via `session/list`/`session_info_update`; a Client title "takes priority" | descriptive; the priority rule is 115-116 (TITLE-006) |
| 32, 54 | `session.title` advertises support; "If `session.title` is omitted or `null`, the Agent does not support the method, and Clients **MUST NOT** call it. `{}` means the Agent supports it." | client rule + gate definition. Agent side: an unadvertised call gets `-32601` via error.mdx:44 MUST -> ERROR-006 extension (D6) |
| 56 | titles reported through list/update "whether or not they advertise it" | descriptive, no action |
| 74-78 | `sessionId` required; "It doesn't have to be active on this connection" | new: TITLE-003 |
| 80-83 | `title` required, non-null; "this method can't clear a title or switch back to one the Agent generates" | request shape (client). Supports TITLE-202's "`""` cannot be accepted" |
| 85 | "The Agent responds once it has stored the title. If it can't store the title, it returns an error instead." | new: TITLE-005 (stored before the response) and TITLE-004 (error is the only other outcome -> SKIP) |
| 97-101 | response `title` required string; "Clients **SHOULD** display this value" | new: TITLE-004 (shape); SHOULD is a client rule; "in plain text" -> ledger L2 |
| 105 | "Agents **MAY** normalize a title ... The response carries the normalized title." | pure MAY; shapes TITLE-004/005/201 (no requested == stored assertion) |
| 109 | "A session that does not exist gets `-32002` (Resource not found), as for unknown sessions." | new: TITLE-001 |
| 110 | "A title the Agent doesn't accept gets `-32602` ... with a message that explains why. ... A title that is empty after normalization always gets this error." | new: TITLE-002 (+ TITLE-202 per D3); "explains why" -> ledger L1 |
| 111 | "Agents **MAY** refuse to rename a session they can't safely update ... The error message says why." | pure MAY (drives SKIPs in TITLE-002/004/005/201); "says why" -> ledger L1 |
| 115 | "After `session/set_title` succeeds, the Agent **SHOULD NOT** replace the title with one it generates." | new: TITLE-006 (D4); replaces the ledger half |
| 116 | "If the Agent is generating a title when `session/set_title` succeeds, it **SHOULD** discard the generated title." | new: TITLE-006 (same symptom; probe sends set_title mid-work) |
| 117 | later `session/set_title` or `/rename` "replaces the title as usual" | folded into TITLE-005 (second rename replaces) |
| 118 | "Clients **MAY** call `session/set_title` while the session has foreground work. Setting the title doesn't affect that work." | client MAY; agent half -> TITLE-007 (optional) or ledger L3 |
| 122 | "Agents **SHOULD** send a `session_info_update` with the stored title on each connection where the session is active ... The Client that sent `session/set_title` **SHOULD NOT** rely on this notification" | existing ACP-LIST-208 (new primary citation); client SHOULD NOT: no action |
| 123 | "Later `session/list` results include the stored title." | new: TITLE-005 |

Related rules in linked docs: error.mdx:50 ("So does a title the Agent rejects in `session/set_title`", under "Malformed
parameters and unsupported values get `-32602`"), error.mdx:56 (MUST `-32002` + `data.sessionId`), error.mdx:60
("`session/set_title` is an exception. The session has to exist, but it doesn't have to be active on the connection. A
session that does not exist gets `-32002`."), overview.mdx:157-163 (optional method, requires `session.title`),
overview.mdx:273,293 (Idempotent: "Sets the same value again."), session-list.mdx:164-167 (SHOULD + ordering),
session-config-options.mdx:395-397 (duplicate before the response), initialization.mdx:354-359 (capability).
Schema: `SetSessionTitleRequest` required `[sessionId, title]`, `title` description "A title the Agent doesn't accept,
including one that is empty after normalization, gets `-32602`"; `SetSessionTitleResponse` required `[title]`, string.

## Changed rows

### ACP-LIST-208 (ADVISORY, capability None): text + citation

- Drop "Upstream discrepancy: the Draft RFD `session-set-title` says the agent MAY send it; the docs govern." Resolved
  upstream: the RFD is Completed and now says "In v2, the rule on the Session List page also covers the notification:
  Agents **SHOULD** send `session_info_update` ..." (`docs/rfds/session-set-title.mdx:186`), and the docs state the SHOULD
  for set_title directly (session-titles.mdx:122, "with the stored title", which is what the row already judges).
- Drop "Unstable feature."
- Citation old -> new: `session-list.mdx:162-165; initialization.mdx:361-366; docs/rfds/session-set-title.mdx:156 (Draft
  RFD); schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse` -> `docs/protocol/v2/draft/session-titles.mdx:122;
  docs/protocol/v2/draft/session-list.mdx:164-167; docs/protocol/v2/draft/initialization.mdx:354-359;
  schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse` (RFD dropped; if kept, `docs/rfds/session-set-title.mdx:155,186
  (Completed RFD)`). Tier and gate unchanged. Test logic unchanged.

### ACP-LIST-209 (ADVISORY): text + citation

- Drop "Unstable feature." Rule unchanged (session-list.mdx:165-167 "The same response and notification ordering guidance
  as `config_option_update` ... applies here"; session-config-options.mdx:396-397 "Agents **SHOULD** send that duplicate
  before the response").
- Citation: `session-list.mdx:163-165` -> `:165-167`; `session-config-options.mdx:392-394` -> `:395-397`;
  `initialization.mdx:361-366` -> `:354-359`; optionally add `session-titles.mdx:122`. Schema pointer unchanged.

### ACP-ERROR-006 (MANDATORY): add the `session/set_title` probe (D6; overview unit's D2)

- error.mdx:44 "A receiver that ... receives a capability-gated method it did not advertise, **MUST** respond with
  `-32601`." session-titles.mdx:54 makes `session.title` the gate. The client MUST NOT (session-titles.mdx:54) is broken
  on purpose, as for the other probes already in `_OTHER_GATED`.
- Add `("session/set_title", "capabilities.session.title")` to `_OTHER_GATED` (`src/tck/v2/conformance/test_errors.py:153-160`),
  and a `_gated_params` branch `{"sessionId": session_id, "title": "TCK title <nonce>"}` (the current fallback sends only
  `sessionId`, which would invite a `-32602` that is not the probe's subject). Row text adds `session/set_title`; citation
  adds `docs/protocol/v2/draft/session-titles.mdx:54`. The error.mdx citation line map is the error unit's.

## Changed ledger

### `spec-tracker/maps/v2.toml:944-947` (set_title, under "deferred unstable methods")

- Stale: the method is stable; error.mdx:69 is gone (content now at error.mdx:50,60 and session-titles.mdx:109-110); the
  RFD is Completed; the reason's premise ("Deferred unstable method") no longer holds.
- Action: if TITLE-001, 002 and 006 are accepted, delete the entry in the same change that adds them. If D4 is declined,
  replace with (moved out of the "deferred unstable" block):

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/session-titles.mdx:115-116 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "After `session/set_title` succeeds the agent SHOULD NOT replace the title with one it generates, and SHOULD discard a title it was generating at that moment."
reason = "Deferred: a replacement is visible as a later `session_info_update` or `session/list` title after a turn on an agent that generates titles; a run with no replacement proves nothing, so the check is FAIL-only and not yet written."
```

### `spec-tracker/maps/v2.toml:564-567` (session-list SHOULD notify): citation-only

`session-list.mdx:162` -> `:164`. Reason still holds (ACP-LIST-208 still judges a set_title on the requesting connection;
`session-setup.mdx:56` is unchanged at target).

## New rows (proposed)

Common to every TITLE test: `@pytest.mark.capability("capabilities.session.title")` (also for ADVISORY rows, as LIST-208
does today); a `-32000` reply SKIPs (`AUTH-GATED:`); titles are nonce strings already in normal form (`TCK title <8 hex>`).
`capabilities.session.title` is nested under `capabilities.session`, so `session/new`, `session/close` and `session/list`
are available whenever it is advertised (session-list.mdx:10 MUST); unlike v1, no extra list/close SKIP is needed.
Schema pointers: `schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest` / `...Response` (exist in the vendored
schema today).

### ACP-TITLE-001 (shared id) — unknown session gets `-32002` + `data.sessionId`. CAPABILITY `capabilities.session.title` (D1)

- Text: "`session/set_title` with a valid title for a `sessionId` the agent never issued gets error `-32002` with
  `data.sessionId` set to the requested id, not a success."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:109; docs/protocol/v2/draft/error.mdx:56,60;
  schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest`.
- Observation: reuse `assert_unknown_session_error` (`src/tck/v2/conformance/_helpers.py:444`) and `_UNKNOWN_SESSION_ID`.
  Success or another code FAILs.
- Support for `data.sessionId`: Rust model v2 `Error::session_not_found` sets it (`agent-client-protocol-schema/src/v2/error.rs:321-326`,
  "The session named by a session-scoped request does not exist or is not active").

### ACP-TITLE-002 (shared id) — empty title gets `-32602`. ADVISORY

- Text (if D3 split accepted): "`session/set_title` with `title: \"\"`, on a session the agent has just renamed
  successfully on this connection, is rejected with code `-32602`. SKIPs when the preliminary rename fails, or when the
  `\"\"` call succeeds (`ACP-TITLE-202`'s concern)." Without the split: success also FAILs here (v1 wording).
- Citation: `docs/protocol/v2/draft/session-titles.mdx:110; docs/protocol/v2/draft/error.mdx:50;
  schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest`.
- Why ADVISORY: "always gets this error" and error.mdx:50 carry no RFC keyword (precedent ACP-SESSION-209, ACP-LIST-207).
- Why the preliminary rename: :111 lets the agent refuse a session it can't safely update ("a session that isn't saved")
  with an unspecified code; a fresh session may be unsaved. `""` is empty under any normalization (:105 examples only
  shrink); a whitespace-only title is not probed (trimming is a MAY).

### ACP-TITLE-202 (v2 only, optional per D3) — `""` is rejected. CAPABILITY `capabilities.session.title`

- Text: "`session/set_title` with `title: \"\"`, on a session the agent has just renamed successfully, is answered with an
  error, not a result. The code is `ACP-TITLE-002`'s."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:81-82,110; schema/v2/schema.unstable.json#/$defs/SetSessionTitleRequest`.
- Precedent: ACP-SESSION-204 (keyword-less "Agents reject ..." is CAPABILITY, code split to ADVISORY SESSION-209).

### ACP-TITLE-003 (shared id) — existing inactive session is not `-32002`. CAPABILITY `capabilities.session.title` (D2)

- Text: "`session/set_title` on a session that exists but is not active on the connection (created, closed, and still
  returned by `session/list`) is not answered with `-32002`. Success or any other error passes (the agent MAY refuse a
  session it can't safely update). SKIPs when the close fails or the closed session is not listed."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:75-77,111; docs/protocol/v2/draft/error.mdx:60`.
- Observation: same setup as ACP-FORK-204 (reuse its create/close/list helpers: `close_session`, `list_sessions` in
  `_helpers.py:387,410`).

### ACP-TITLE-004 (shared id) — success result shape. CAPABILITY `capabilities.session.title`

- Text: "`session/set_title` with a valid title on a session created on this connection either errors (SKIP: refusal is
  allowed) or returns a result that validates against `SetSessionTitleResponse` with a non-empty string `title`. Equality
  with the requested title is not asserted (normalization is a MAY)."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:6,85,97-99,105,110; schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse`.
- Precedent: ACP-CLOSE-001 (keyword-less success contract, CAPABILITY). `title: ""` in a success FAILs because :110 says
  an empty-after-normalization title always errors.
- Note: today `_set_title` SKIPs LIST-208/209 on a non-string `title` and says "no row judges that"; this row closes that gap
  and that docstring must change.

### ACP-TITLE-005 (shared id) — `session/list` reports the stored title; a second rename replaces it. CAPABILITY `capabilities.session.title`

- Text: "After a successful `session/set_title`, and a second successful one with a different title, the session's entry in
  a following `session/list` (all pages, filtered by its `cwd`) carries `title` equal to the last response's `title`. If
  the second rename errors, the first stored title is expected. SKIPs when the first rename fails or the session is not
  listed."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:85,117,123; docs/protocol/v2/draft/session-list.mdx:10`.
- No generated-title race: no prompt is sent. Precedent: ACP-DELETE-003 (keyword-less list consequence, CAPABILITY).
- Alternative tier (if the user prefers keyword-less = ADVISORY): ADVISORY.

### ACP-TITLE-201 (v2 only) — repeat with the same title. ADVISORY

- Text: "`session/set_title` sent again with the same title right after a successful one succeeds, and its `title` equals
  the first response's. SKIPs when the first call fails."
- Citation: `docs/protocol/v2/draft/overview.mdx:273,293; schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse`.
- Why ADVISORY: overview.mdx:273 ("no effect beyond the first ... The response reports current state") and :293 ("Sets the
  same value again.") carry no agent keyword; consistent with the overview unit's other D3 retry candidates. Supersedes
  the overview report's "Title retry (e.g. ACP-LIST-210)". Can share TITLE-005's connection (rename T1, rename T1 again,
  rename T2, list).

### ACP-TITLE-006 (shared id; D4) — no generated title replaces a set one. ADVISORY

- Text: "After `session/set_title` succeeds, the agent SHOULD NOT replace the title with one it generates, and SHOULD
  discard one it was generating. The test sends `session/prompt` and, once the prompt response (insertion) arrives and
  while the session is still running, `session/set_title`; after the session reports idle and a quiet drain, FAILs if a
  `session_info_update` for the session that arrives after the set_title response carries a non-null `title` different
  from the stored one, or if `session/list` reports a different title. A clean run only shows that no replacement was
  seen. SKIPs when `session/set_title` fails."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:8,115-118`.
- FAIL soundness: the TCK sends nothing else that renames (:117 names only another set_title or an agent command such as
  `/rename`); `title: null` is a clear, not a generated title, and is not counted; updates repeating the stored title are
  LIST-208's subject and fine here. If the set_title response arrives after idle, the case degrades to :115 only (still
  valid).
- v2 specifics: the prompt response is the insertion acknowledgement (prompt-lifecycle.mdx:350), the turn end is the idle
  `state_update`; v2 already needs both for other rows.

### ACP-TITLE-007 (shared id, optional; D7) — rename during foreground work does not disturb it. ADVISORY

- Text: "When `session/set_title` succeeds while the session is running (TITLE-006's transcript), the work still ends with an
  idle `state_update` whose `stopReason` is not `cancelled`. SKIPs when the session was idle before the set_title response
  or the rename failed."
- Citation: `docs/protocol/v2/draft/session-titles.mdx:118`. Narrow by nature ("affect" has no other client-visible
  definition).

## New deliberate non-requirements (proposed, `spec-tracker/maps/v2.toml`, a new `# --- session-titles.mdx ---` block)

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/session-titles.mdx:110,111 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "A rejected title gets `-32602` with a message that explains why, and an agent that refuses to rename a session it can't safely update says why in the error message."
reason = "Not decidable: whether free-text `message` explains the reason is a judgement on prose; the codes are judged by ACP-TITLE-002 (and ACP-TITLE-202)."

[[not_requirement]]
citation = "docs/protocol/v2/draft/session-titles.mdx:98; schema/v2/schema.unstable.json#/$defs/SetSessionTitleResponse @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "The title the agent stores and returns from `session/set_title` is plain text."
reason = "Not decidable: any string is valid plain text, and characters such as `*` or `#` can be literal, so markup cannot be told from text."
```

(L2 should match whatever wording the initialization unit uses for its analogous `Implementation.title` entry; the
session-list unit owns `session-list.mdx:190` for `session_info_update.title`.)

L3 (only if TITLE-007 is declined):

```toml
[[not_requirement]]
citation = "docs/protocol/v2/draft/session-titles.mdx:118 @ 6cfd016aa671d049c7ae35a0354f09b68168050c"
statement = "Setting a title while the session has foreground work doesn't affect that work."
reason = "Not judgeable beyond the work ending normally: 'affect' has no other client-visible definition, and whether the rename lands mid-work is a race the client cannot force on a real agent."
```

No ledger entry for: pure MAYs (:105, :111 refusal), client rules (:54, :99-100, :118 first sentence, :122 second
sentence), descriptive :8/:56.

## Test impact

- `src/tck/v2/requirements.py`: LIST-208/209 text and citations (no "Unstable", no Draft RFD); ERROR-006 text/citation;
  new TITLE rows. Pin bump applies to all.
- `src/tck/v2/conformance/test_session_capabilities.py`: module docstring (:3) and section comment (:1305, "unstable
  `session/set_title`"); `_set_title` docstring ("no row judges that"). New TITLE tests (here or a new
  `test_session_titles.py`); TITLE-001/002/202/003 fit `test_errors.py` next to `assert_unknown_session_error` users.
- `src/tck/v2/conformance/test_errors.py:153-171`: `_OTHER_GATED`, `_gated_params`, ERROR-006 docstring.
- Fixtures `tests/fixtures/agents/v2/_base.py`:
  - docstring :90-94 cites `error.mdx:69` and `session-list.mdx:162-165` -> `session-titles.mdx:109-110`, `error.mdx:60`,
    `session-titles.mdx:122`; `_notify_title_change` docstring (:919-920) likewise.
  - `_handle_set_title` (:904-916) already gives `-32002` for unknown ids, `-32602` for empty-after-trim, accepts closed
    sessions, and `-32601` when unadvertised (:431); `_unknown_session` (:1796-1797) sets `data.sessionId`.
  - **Gap:** the stored title is not kept, so `session/list` does not report it: TITLE-005 would FAIL on
    `conforming_full.py`. Store per-session titles and return them in `SessionInfo.title`.
  - TITLE-003 can PASS: `session/list` includes `_closed_sessions` (:862).
- New defect fixtures, one per row: unknown session -> success or wrong code / no `data.sessionId`; accepts `""` (202) /
  wrong code for `""` (002); `-32002` for a closed listed session; result `{}` or `title: ""`; list keeps the first or no
  title; retry returns a different title or errors; emits a generated-title `session_info_update` after the rename;
  answers set_title while unadvertised (ERROR-006).
- `tests/v2/test_registry.py` id lists (:205-216, :395-402) and `tests/v2/cli/_expectations.py` tier/skip sets (:262, :450,
  :553 style, "fixture advertises no `session.title`") gain the new ids; existing set_title CLI tests
  (`tests/v2/cli/session_lifecycle/test_session_capabilities.py:336-351`) must keep their exact FAIL sets once new TITLE rows
  run against `set_title_no_info_update.py` / `set_title_info_update_after_response.py` (those fixtures must not trip the
  new rows, e.g. must keep list titles).
- README v2 "What is covered" (README.md:337) already names `session/set_title`; extend the description if it enumerates
  what is judged.

## Discrepancies

1. **RFD vs docs, refusable sessions.** RFD `docs/rfds/session-set-title.mdx:151` (Completed) lists "an archived session"
   among sessions an agent MAY refuse; session-titles.mdx:111 omits it. No TCK impact (MAY; TITLE rows never use archived
   sessions). Docs govern.
2. **`data.sessionId` for set_title's `-32002`.** error.mdx:56 requires it for unknown sessions; error.mdx:60 calls set_title
   "an exception" and names only the code; session-titles.mdx:109 says "as for unknown sessions"; the schema description
   names only the code. The Rust model helper sets it. Same ambiguity the TCK resolved for fork (FORK-203). D1.
3. **LIST-208's old discrepancy (RFD MAY vs docs SHOULD) is resolved upstream** (RFD :186). Remove the note.
4. **v1 vs v2 tiers for shared TITLE ids differ by design**: TITLE-001 (v2 MUST at error.mdx:56 vs v1 SHOULD) and TITLE-003
   (v2 FORK-204 precedent). Allowed by docs/requirements.md:15-17; the orchestrator should confirm both units' row texts
   describe the same rule.
5. **ERROR-006 probe**: v1 researcher recommends never probing an unadvertised set_title in v1; v2's ERROR-006 already
   probes unadvertised gated methods, so v2 adds it (D6). Different TCK policy per version, not a spec conflict.

## Open questions

- Ownership: the v2 error unit's N3 (a)-(c) and the overview unit's "title retry" and D2 are superseded by this report
  (TITLE-001/003/002+202, TITLE-201, ERROR-006 probe). Only one unit's edits should land.
- The vendored v2 schema files still say "**UNSTABLE**" in set_title descriptions; the re-vendor step refreshes them (no row
  impact; pointers stay in `schema.unstable.json` per docs/requirements.md).
- Not checked: Python/Rust SDK agent-side set_title runtime behaviour (no ambiguity needed it beyond `data.sessionId`).
