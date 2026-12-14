# Impact: v2 `docs/protocol/v2/draft/content.mdx` (core), full audit

**Sources checked:** agent-client-protocol @ base `3ea94133bb4e7cfdb1105df75660ff83e66acf62` -> target
`6cfd016aa671d049c7ae35a0354f09b68168050c` (checkout HEAD, not pulled). Doc read in full at target; hunks from
`git diff 3ea94133..6cfd016a -- docs/protocol/v2/draft/content.mdx`; content `$defs` (`ContentBlock`,
`TextContent`, `ImageContent`, `AudioContent`, `EmbeddedResource`, `EmbeddedResourceResource`,
`TextResourceContents`, `BlobResourceContents`, `ResourceLink`, `SkillReference`, `Annotations`, `Icon`,
`IconTheme`, `Role`) structurally diffed in `schema/v2/schema.unstable.json`. TCK: `src/tck/v2/requirements.py`,
`spec-tracker/maps/v2.toml`, `src/tck/v2/open_enums.py`, `src/tck/v2/protocol.py`. Reference SDKs not
consulted (nothing here depends on runtime behaviour the spec leaves implicit).
**Confidence:** high for the classification and remaps; the three "new" items are user decisions.

## Answer

All target line numbers below are `docs/protocol/v2/draft/content.mdx` at `6cfd016a` unless stated.

| Category | Count | Items |
| --- | --- | --- |
| unchanged | 0 rows / 0 ledger | (every citing row/entry moves lines) |
| citation-only change | 8 rows, 3 ledger entries | ACP-PROMPT-003, -211, -220, ACP-PROMPTCAP-001, -002, -003, -201, -202; ledger `content.mdx:18,22`, `:26`, `:252 + slash-commands` |
| changed text, tier or gate | 0 | (`:38` gains an explicit **MUST**, but the rows were already CAPABILITY from `prompt-lifecycle.mdx`) |
| removed | 1 ledger entry | `schema/...#/$defs/Icon/properties/src` ("an icon `src` an agent emits MUST be `https:`/`data:`"): the emitter MUST is gone from the schema |
| new (proposals, user decision) | 3 | N1 extend ACP-ENUM-201 to content-block `type` (+ optional `audience`, icon `theme`); N2 icon `sizes` SHOULD (new from the keyword sweep); N3 `lastModified` ISO 8601 |
| new deliberate non-requirement | 0 required | (N2/N3 may go to the ledger instead of a row) |

The schema's content `$defs` changed only in descriptions (no structural change), so validation is unaffected.
The new "Plain text and Markdown" section and the "join adjacent text blocks" rule bind **clients** only. The
ledger leaves out client rules (`docs/requirements.md`, ledger section), so they get no row and no entry.

**Decisions for the user:**
1. N1: add `ContentBlock.type` on agent-authored content to ACP-ENUM-201's scanned sites (the coverage gap was
   already there before this update). Optionally also add `annotations.audience[]` (`Role`) and
   `icons[].theme` (`IconTheme`).
2. N2: icon `sizes` "SHOULD be in `WxH` format or `"any"`" (schema only, now uppercase). Options: an ADVISORY
   passive row that SKIPs when no icon is seen, or a ledger entry.
3. N3: `annotations.lastModified` "is ... an ISO 8601 string" (doc, no keyword) / "Should be" (schema,
   lowercase). Options: an ADVISORY passive row, a ledger entry, or no record at all (no RFC keyword).
4. Confirm that the Icon `src` ledger entry is deleted rather than re-pointed. The remaining `src` rules are
   client MUSTs (`security.mdx:36`), and the ledger does not record client rules.

## Citation-only changes

Base -> target line map for the cited lines (verified against both revisions):

| Base | Target | Text |
| --- | --- | --- |
| 18, 22 | 32, 36 | MCP superset / forward unchanged; later-MCP types converted or omitted |
| 24 | 38 | custom types MUST begin with `_`; baseline + advertised types only; Agents **MUST** reject others with `-32602` |
| 26 | 40 | client display SHOULDs; "Agents that need content to reach the user in a particular form **SHOULD** also include it as text" |
| 41 | 55 | "All Agents **MUST** support text content blocks when included in prompts." |
| 64-66 | 79-81 | `image` prompt capability |
| 97-99 | 112-114 | `audio` prompt capability |
| 133-135 | 148-150 | `embeddedContext` prompt capability |
| 180 | 196 | "All Agents **MUST** support resource links when included in prompts." |
| 244-246 | 262-264 | `skill` prompt capability |
| 244-250 | 262-268 | the above + `name` = "The `name` of a `skill` entry in the session's current command list" |
| 252 | 270 | "A skill reference appears only in user messages: ..." |

### Registry rows

| Id | Tier / gate (unchanged) | Old content.mdx citation -> new | Notes |
| --- | --- | --- | --- |
| ACP-PROMPT-003 | CAPABILITY `capabilities.session` | `:180` -> `:196` (optionally add `:55`, the text-block MUST, which the row asserts but never cited) | Row text ("`content.mdx` states the `resource_link` MUST for all agents") still true. `$defs/ResourceLink`: description-only change (name/title/description now "plain text"). |
| ACP-PROMPT-211 | CAPABILITY `capabilities.session` | `:24` -> `:38` | `:38` now says "Agents **MUST** reject others with `-32602`" (base: "Agents reject others"). The same MUST was already in `prompt-lifecycle.mdx` (now `:332`), so tier and gate stay. Remapping the `prompt-lifecycle.mdx:323,413` citation is the prompt-lifecycle unit's job. `$defs/ContentBlock`: description-only change. |
| ACP-PROMPT-220 | ADVISORY | `:252` -> `:270` | Sentence unchanged and still has no RFC keyword; `skill` still "(unstable)" (`:251`), so "Unstable feature" stays. `$defs/SkillReference`: only the `_meta` description changed. |
| ACP-PROMPTCAP-001 | CAPABILITY `...prompt.image` | `:64-66` -> `:79-81` | `$defs/ImageContent`: description-only change. |
| ACP-PROMPTCAP-002 | CAPABILITY `...prompt.audio` | `:97-99` -> `:112-114` | `$defs/AudioContent`: description-only change. |
| ACP-PROMPTCAP-003 | CAPABILITY `...prompt.embeddedContext` | `:133-135` -> `:148-150` | `$defs/EmbeddedResource`: description-only change. |
| ACP-PROMPTCAP-201 | CAPABILITY `capabilities.session` | `:24,64-66,97-99,133-135,244-246` -> `:38,79-81,112-114,148-150,262-264` | Same explicit-MUST note as PROMPT-211; tier unchanged. |
| ACP-PROMPTCAP-202 | CAPABILITY `...prompt.skill` | `:244-250` -> `:262-268` | Unchanged text. |

### Ledger entries (`spec-tracker/maps/v2.toml`)

| Line | Old citation -> new | Notes |
| --- | --- | --- |
| 664 | `content.mdx:18,22` -> `content.mdx:32,36` | Text unchanged; reason ("Deferred: ... MCP stub exposes no tools") still holds. |
| 669 | `content.mdx:26` -> `content.mdx:40` | Text unchanged. |
| 612 | `content.mdx:252; slash-commands.mdx:254,256` -> `content.mdx:270; slash-commands.mdx:<slash-commands unit>` | The content half only. |

Core-doc entry (`v2.toml:134-141`): the path and the code list are unchanged. The reason ("... and the display
rules that prompt, tool-call and session-update areas assume") still fits, because the plain-text/Markdown rules
are display rules. `ContentBlock` stays in `core_defs`.

## Removed

**Ledger `v2.toml:673-676`**, citation `schema/v2/schema.unstable.json#/$defs/Icon/properties/src`, statement
"An icon `src` an agent emits MUST be an `https:` or `data:` URI."

- Base `$defs/Icon/properties/src.description`: "A standard URI pointing to an icon resource. MUST be an `https:`
  or `data:` URI. Clients reject other schemes, ..."
- Target: "A standard URI pointing to an icon resource. May be an HTTP/HTTPS URL or a `data:` URI with
  Base64-encoded image data. Clients MUST accept only `https:` and `data:` URIs, MUST fetch without credentials,
  and MUST NOT follow redirects that change the scheme or origin."
- The doc never stated an emitter rule. `content.mdx:236-240` only says each icon "requires a `src` URI".
  `security.mdx:36` (unchanged apart from "may" -> **MAY**) binds Clients only.
- The rule the entry records no longer exists. Delete the entry, and add no client-side replacement. The pointer
  still resolves, so `test_registry`/spec-tracker will not flag the stale entry automatically.

## New (proposals)

### N1: extend ACP-ENUM-201 to agent-authored content-block `type` (decision; recommended)

The coverage gap was already there before this update: the rule is unchanged from base `:24`.
- Rule: "Custom content block types **MUST** begin with `_`. Unknown non-underscore content block types are
  reserved for future ACP variants." (`:38`). `$defs/ContentBlock/anyOf/6` is the open fallback, so schema
  validation accepts any string. `:32` also names "extensible `Role` and `IconTheme` values" (open enums: see
  `$defs/Role`, `$defs/IconTheme`, both with an `other` branch).
- Today ACP-ENUM-201 (`requirements.py:4913`), whose own docstring promises "every explicit-MUST open-enum site
  observable in one turn" (`test_enums.py:19-22`), scans tool-call content `type` but not the `type` of a
  `ContentBlock`. No ledger entry covers that.
- Proposal: keep the id (rule B: same rule) and add the sites `ContentBlock.type` for each block that
  `tck.v2.protocol.agent_content_blocks` returns (agent message and thought, tool-call `content` items,
  compaction summary, prompt-suggestion prompts, permission `subject.toolCall`). Defined set: `text`, `image`,
  `audio`, `resource`, `resource_link`, `skill`. A `skill` block found in agent content is still a defined constant
  here; whether it may appear there is ACP-PROMPT-220's concern. Optional extra sites: `annotations.audience[]`
  (`user`, `assistant`) and `icons[].theme` (`light`, `dark`) on those blocks. Add `content.mdx:32,38` and
  `$defs/ContentBlock` to the citation. Tier and gate stay (CAPABILITY `capabilities.session`).
- Observation: passive, over the turn ENUM-201 already reads. A non-`_` unknown `type` is a FAIL.

### N2: icon `sizes` format (decision)

- Base `$defs/Icon/properties/sizes`: "Each string should be in `WxH` format ... or `"any"`". Target: "Each string
  **SHOULD** be in `WxH` format (e.g., `"48x48"`, `"96x96"`) or `"any"` for scalable formats like SVG." It is now an
  RFC keyword (upstream sweep) and binds the emitter. It is stated only in the schema, not in the docs (`:238`
  only says the icon "may include `mimeType`, `sizes`, and `theme`").
- Option A: new row `ACP-CONTENT-2xx` (or another area prefix the user prefers; no CONTENT area exists today),
  ADVISORY, no gate (the test gated on `capabilities.session`): every `sizes[]` string on an agent-emitted
  `ResourceLink.icons[]` matches `^\d+x\d+$` or equals `any`. SKIP when no icon with `sizes` is seen. Citation
  `schema/v2/schema.unstable.json#/$defs/Icon/properties/sizes`.
- Option B: a ledger entry. It must not rest on "agents rarely emit icons" alone. The honest reason would be
  "Not tested: passive and almost always vacuous", which `docs/requirements.md` does not list as a reason
  category, so option A fits the rules better.

### N3: `annotations.lastModified` is ISO 8601 (decision)

- New doc text `:42`: "`lastModified` is the time the underlying resource was last modified, as an ISO 8601 string
  such as `2025-01-12T15:00:58Z`." It has no RFC keyword. Schema `$defs/Annotations/properties/lastModified`
  (unchanged): "Should be an ISO 8601 formatted string ..., as in MCP" (lowercase, which the sweep left
  alone), type `string|null`, no `format`.
- If recorded: ADVISORY, as for other keywordless agent-side sentences (compare ACP-PROMPT-216). A passive check
  on every agent-emitted `annotations.lastModified` (on any of the five block types, `$defs/Annotations` refs)
  parses it as ISO 8601. SKIP when none is seen. Alternatively, no record, because the sentence is
  definitional and carries no keyword.

## Doc rules that are unchanged or not agent-side (no registry or ledger change)

| Target line(s) | Rule | Why no row or entry |
| --- | --- | --- |
| 14-26 (new) | Plain text vs Markdown: Clients **SHOULD NOT** render plain-text fields as Markdown; Clients **SHOULD** render the listed fields as CommonMark, **MAY** support GFM; listed `description`s are plain text; payloads have their own formats | Client rendering rules. Every string is valid plain text, so "plain text unless the field specifies Markdown" admits no non-conforming agent value; it only fixes how the client reads the field. |
| 46 (new) | "Adjacent text blocks form one continuous text. Clients **SHOULD** join them without a separator" (also in the `$defs/ContentBlock` text-variant description) | Client rule. It replaces base `:32` (CommonMark SHOULD), which moved into `:18`. |
| 30 | Agent content untrusted | Points to `security.mdx`. |
| 34 | `skill` is an ACP addition | Descriptive. |
| 38 (client half) | Clients send only baseline and advertised types | Client rule. The agent half is PROMPT-211/PROMPTCAP-201. |
| 40 (client halves) | Clients **SHOULD** show text and placeholders, **SHOULD NOT** drop silently | Client rule. The agent half is ledger `:40`. |
| 42 | Annotation semantics; Clients **MAY** collapse | Client MAY. `priority` 0..1 is enforced by the schema (`minimum`/`maximum`). `lastModified` is N3. |
| 55 | Text MUST in prompts | Covered by ACP-PROMPT-003 (cite it, see above). |
| 57-60, 152-185, 215-249 | Field descriptions ("can be plain text or Markdown", resource `text` format per `mimeType`, resource-link name/title/description "in plain text", icon `theme` = `light` or `dark`) | Descriptive, no keyword. The plain-text fields admit any string. `theme` is N1 (optional). The closed embedded-resource contents site is ACP-ENUM-204 (cites `extensibility.mdx`; unaffected). |
| 144-146 | Embedded resource is the preferred way; "might not" (base "may not") | Descriptive. The wording change is not an RFC keyword. |
| 194 | "receiver may be able to read" | Descriptive, lowercase. |

`$defs/ContentBlock/anyOf/6`: "Receivers ... should preserve the raw payload" -> "**SHOULD** preserve". The
docs already state this in `extensibility.mdx:252`, and ledger entry `v2.toml:323-325` (the extensibility unit's)
already covers it as not observable at agent-received `ContentBlock` sites. Its reason still holds. That unit may
add `#/$defs/ContentBlock` as a secondary citation.

## Test impact

- `src/tck/v2/requirements.py`: citation remaps on the 8 rows above. No text, tier or gate change unless N1/N2/N3
  are accepted.
- `spec-tracker/maps/v2.toml`: remap 3 entries; delete the Icon `src` entry (673-676).
- Prose line references in code that go stale (no `@commit`, so `test_registry` will not catch them):
  `src/tck/v2/conformance/test_prompt.py:324` (`content.mdx:24` -> `:38`), `test_prompt.py:348` (`:252` ->
  `:270`), `src/tck/v2/conformance/test_prompt_capabilities.py:174` (`:24` -> `:38`), `src/tck/v2/protocol.py:157`
  (`:252` -> `:270`), `tests/fixtures/agents/v2/sends_skill_in_agent_message.py:3` (`:252` -> `:270`). The
  `prompt-lifecycle.mdx:323` mentions next to them belong to the prompt-lifecycle unit.
- No fixture or CLI expectation changes unless N1/N2/N3 are accepted. N1 needs a `CONTENT_BLOCK_TYPE` (and
  optionally `ROLE`, `ICON_THEME`) set in `tck.v2.protocol`, kept honest by
  `tests/v2/test_validation.py::test_enum_sets_match_the_schema`, plus a non-conforming fixture that emits
  e.g. `{"type": "video"}` in an `agent_message_chunk`. N2/N3 add new ids to the CLI id sets.
- The schema re-vendor brings description-only changes for content `$defs`, so no validation behaviour changes.

## Discrepancies

- **Icon `src`**: the target schema says `src` "May be an HTTP/HTTPS URL", but `security.mdx:36` and the same
  schema description say Clients **MUST** accept only `https:` (and `data:`). An agent may emit an `http:` icon
  that every conforming client rejects. Upstream inconsistency; no TCK action now that the emitter rule is gone.
- **`lastModified`**: the doc's `:42` is definitional ("is ... an ISO 8601 string"), while the schema keeps
  lowercase "Should be" (not swept to **SHOULD**). Both are keywordless, so ADVISORY at most.
- **Text MUST scope**: `content.mdx:55,196` ("All Agents **MUST** support ...") vs `initialization.mdx:408`
  ("Agents that advertise `session` **MUST** support `text` and `resource_link`"). This is the same as at base and
  ACP-PROMPT-003 already explains it in its text. No change.

## Open questions

- N1-N3 as above.
- `security.mdx:39` "Apart from icons, which never use `file:`" reads as a fact about icons, not as an agent
  rule. If the security unit treats it as an agent-side rule, it would bring back part of the removed Icon `src`
  entry. Route to the security unit.
- The `agent_content_blocks` sites (compaction, suggestions) may change with prompt-lifecycle at target. N1
  inherits whatever that unit decides.
