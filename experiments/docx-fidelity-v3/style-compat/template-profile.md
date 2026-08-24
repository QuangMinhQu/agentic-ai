# Template profile

Status: PROFILED
Template: `../../templates/style_format_template.docx`
Template identity: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 1 | `officecli query ../../templates/style_format_template.docx section --json` | A4 portrait main section. |
| Paragraphs | 137 | `officecli view ../../templates/style_format_template.docx stats --json` | OfficeCLI paragraph query also returns paragraphs in headers. |
| Tables | 2 | `officecli query ../../templates/style_format_template.docx table --json` | 7-column results table and 2-column appendix table. |
| Fields/TOC | 26 | `officecli query ../../templates/style_format_template.docx field --json` | PAGEREF fields; TOC cached content must be preserved. |
| Bookmarks | 0 | `officecli query ../../templates/style_format_template.docx bookmark --json` | No existing stable bookmarks. |
| Images | 6 | `officecli view ../../templates/style_format_template.docx stats --json` | Preserve relationships unless a qualified image slot is used. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | Final body section | A4 portrait; top/bottom 2cm; left 3cm; right 2cm | default/first/even headers and footers present | Front matter, TOC, manuscript, references, appendix | `query section --json` |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| toc-fields | `/field[1]`–`/field[26]`, cached TOC paragraphs | Field results and navigation infrastructure | Field count/instruction inventory and outline after build |
| headers-footers | `/header[1..3]`, `/footer[1..3]` | Section-owned layout | Section `headerRef.*` / `footerRef.*` values |
| section-carrier | `/section[1]` | A4 geometry and page layout | Section count and geometry |
| template-media | package image inventory | Existing visual assets are outside requested replacement evidence | Media/relationship count |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| title-area | 1 | `6C31C263` to `36603F13` | replace | title, author, affiliation | TOC begins at `745BA740` | NOT RUN |
| manuscript | 1 | `0840C8F2` to `2DB25FA8` | replace | abstract, headings, body, list, captions, tables, references, appendix | TOC before; terminal section carrier after | NOT RUN |

The `paraId` values are candidates, not qualified anchors: each must be resolved uniquely on an
output copy before a mutation. Numeric paragraph positions are prohibited after structural change.

## Role exemplars

| Role/component | Stable path | Clone-safe? | Recipe | Readback evidence | Reason |
|---|---|---|---|---|---|
| Title | `/body/p[@paraId=6C31C263]` | Unknown | measured typed candidate | centered, bold/caps, 13pt direct run formatting | Cover-title semantic role |
| Author | `/body/p[@paraId=4D9B0C48]` | No until hyperlink behavior rehearsed | measured typed candidate | centered 13pt; hyperlink child | Author line |
| Affiliation | `/body/p[@paraId=5032FF8C]` | Candidate | measured typed candidate | centered italic 13pt | Affiliation line |
| Main heading | `/body/p[@paraId=6F4F6C3E]` | Candidate | measured typed candidate | heading outline in `view outline` | Manuscript hierarchy |
| Table caption | `/body/p[@paraId=48ACB218]` | Candidate | measured typed candidate | immediately before first table | Table-specific caption |
| Results table | `/body/tbl[1]` | Unknown | clone only after cleanup rehearsal | 5×7, fixed layout | Matching compatibility table shape |
| Reference | `/body/p[@paraId=3EC0A233]` | Candidate | measured typed candidate | reference pattern after heading | Bibliography role |
| Appendix table | `/body/tbl[2]` | Unknown | clone only after cleanup rehearsal | 44×2 table | Appendix pattern |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| Title/author/affiliation | SUPPORTED WITH REVIEW | title-area candidates | typed paragraph + independent readback | anchor and hyperlink behavior rehearsal |
| Abstract/body/headings | SUPPORTED WITH REVIEW | manuscript candidates | typed/Markdown importer + outline/readback | multi-block placement rehearsal |
| Ordered/unordered lists | SUPPORTED WITH REVIEW | manuscript | OfficeCLI paragraph list support | exemplar/import rehearsal |
| 7-column rectangular table | SUPPORTED WITH REVIEW | `/body/tbl[1]` | typed/clone + cell readback | clone safety and render |
| 2-column appendix table | SUPPORTED WITH REVIEW | `/body/tbl[2]` | typed/clone + cell readback | clone safety and render |
| Captions/references | SUPPORTED WITH REVIEW | named paragraph candidates | typed paragraph + format readback | semantic and visual review |
| Images/equations/bookmark spans | UNSUPPORTED | none qualified | no rehearsal | no silent substitute |

## Raw fallbacks

None. No raw operation has been rehearsed.

## Slot rehearsal evidence

No slot is qualified. The environment has no screenshot backend, so visual review cannot be
performed; no destructive slot rehearsal or output build was started.

## Known limitations

- `officecli view … screenshot` failed with `no_screenshot_backend` (no headless browser).
- `--from` clone behavior, Markdown `--before/--after` expansion, and bookmark spans are not yet
  runtime-rehearsed for this template.
- Input figure placeholders lack image assets and need an explicit semantic decision.

## Qualification verdict

`PROFILED`, not `QUALIFIED`. This profile is sufficient to plan targeted rehearsal once rendering
is available, but it does not authorize a delivery build.
