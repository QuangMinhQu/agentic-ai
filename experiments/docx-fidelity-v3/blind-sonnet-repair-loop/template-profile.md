Status: QUALIFIED
Template: `../clean-inputs/style-eseps/template.docx`
Template identity: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

Policy: `template-policy.md` (this run directory) — Status APPROVED, Mode `managed-manuscript`,
policy template identity matches (same SHA-256).

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 1 | `officecli query template.docx section --json` | Single continuous section, A4. |
| Body paragraphs | 137 | `officecli view template.docx stats --json` | `/body/p[1]`..`/body/p[137]`. |
| Tables | 2 | `officecli query template.docx table --json` | `/body/tbl[1]` 7×5 results table, `/body/tbl[2]` 2×44 appendix table. |
| Fields | 26 | `officecli query template.docx field --json` | 25 `PAGEREF …\h` (stale TOC page refs, body-owned) + 1 `PAGE \* MERGEFORMAT` (header page number, preserved). |
| Bookmarks | 71 | `officecli raw template.docx /document` grepped for `bookmarkStart` | All named `_Toc…` (heading bookmarks). **`officecli query template.docx bookmark --json` reports 0 matches — see Known limitations.** |
| Images/relationships | 6 | `officecli query template.docx picture --json` | All inline inside body paragraphs, all inside the managed zone. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | Single-section document; carrier is a body-level `sectPr`, distinct from `/body/p[137]` (verified: removing `p[137]` left `/section[1]` readback byte-identical) | 21cm×29.7cm (A4), margins T2/B2/L3/R2cm, header/footer margin 1.25cm, gutter 0, 1 column | first=`/header[1]` (empty), default=`/header[2]` (right-aligned `PAGE` field), even=`/header[3]` (empty); footer default/even/first = `/footer[1..3]` (all empty) | `main` — whole manuscript in one section | `officecli query template.docx section --json`; re-verified post-rehearsal |

## Mutation authority

Policy: `template-policy.md`
Approval: APPROVED
Mode: `managed-manuscript`

| Managed zone/operation | Anchors | Ownership action | Rehearsal/readback | Status |
|---|---|---|---|---|
| `whole-manuscript` | Start `/body/p[@paraId=6C31C263]` ("AXKI: Hệ thống chấm điểm AI…", confirmed = `/body/p[1]`, the body's literal first paragraph); End `/body/p[@paraId=7C080CD1]` (empty, confirmed = `/body/p[137]`, the body's literal last paragraph) | replace | Full-zone removal + full-role sentinel repopulation rehearsed on a disposable copy (see Slot rehearsal evidence) | QUALIFIED |

Both anchors were resolved directly on the rehearsal copy before mutation and are unique (single `paraId` match each). The zone covers 100% of body paragraphs and both tables; no body content exists outside it.

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| P1 | `/section[1]` (geometry, columns, header/footer refs) | Policy: physical layout preserved | Identical readback before vs. after full zone removal+repopulation |
| P2 | `/header[1]`, `/header[2]`, `/header[3]` | Policy: headers/footers preserved; header[2] carries the live page-number field, outside the managed zone | Content/refs unchanged; `PAGE` field (`/field[1]` post-mutation) still evaluates ("2", "3", …) |
| P3 | `/footer[1]`, `/footer[2]`, `/footer[3]` | Policy: headers/footers preserved (all empty) | Unchanged |
| P4 | `/styles/*` (Normal, Heading1/2/3, ListParagraph, TableGridLight, …) | Policy: no unplanned global style mutation | No style was added/edited during rehearsal; only paragraph/run/table direct-formatting props were set |
| P5 | `/numbering` (abstractNumCount 8, numCount 9, incl. `numId=7` bullet list) | Policy: no unplanned numbering mutation | Bullet-list recipe **reuses** existing `numId=7`; no new numbering definition created |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| `whole-manuscript` | 1 | `/body/p[@paraId=6C31C263]` → `/body/p[@paraId=7C080CD1]` | replace | heading(1/2/3), paragraph (body/title/author/affiliation/abstract/keywords), list, table, reference, appendix | `/section[1]`, all headers/footers, styles, numbering definitions | PASSED — see Slot rehearsal evidence |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Typed recipe | Readback evidence | Visual specimen | Repair scope | Reason |
|---|---|---|---|---|---|---|---|
| Manuscript title (1st Markdown H1) | `/body/p[@paraId=6C31C263]` (+ wrap `0B211C28`) | No — new text only | style=Normal, align=center, bold=true, caps=true, size=13pt, font.cs=Times New Roman | Direct readback | `render/template-contact.png` p.1 | whole-manuscript | Front-matter title exception per request.md |
| Author line ("Name: email") | `/body/p[@paraId=4D9B0C48]` (pattern also at `23EC6F21`, `26111712`, `13B4C95A`, `67499005`) | No | style=Normal, align=center, size=13pt, no bold/italic | Direct readback | p.1 | whole-manuscript | Title-block exception |
| Affiliation line | `/body/p[@paraId=5032FF8C]` (pattern also at `40700F8B`, `78AEE3A1`, `34992680`, `24A187A8`) | No | style=Normal, align=center, italic=true, size=13pt | Direct readback | p.1 | whole-manuscript | Title-block exception |
| H1 — front-matter (unnumbered, e.g. "Tóm tắt"/"Abstract") | `/body/p[@paraId=0840C8F2]` ("Tóm tắt") | No | style=Heading1, align=justify, bold=true, size=13pt; spaceAfter=6pt (style default) | Direct readback; see Known limitations for spaceBefore variance | p.2–3 | whole-manuscript | Front-matter heading role |
| H1 — numbered section / appendix (majority pattern, 6 of 8 H1 instances) | `/body/p[@paraId=6F4F6C3E]` ("1. Giới thiệu") | No | style=Heading1, align=justify, bold=true, size=13pt, spaceBefore=10pt, spaceAfter=10pt | Direct readback across 6 instances | p.3–14 | whole-manuscript | Section/appendix heading role |
| H2 | `/body/p[@paraId=7B6CAC6A]` ("2.1. Nghiên cứu…") | No | style=Heading2, bold=true, color=#000000 (overrides style's accent-blue), font.cs=Times New Roman; size 13pt/spaceBefore 2pt inherited from style | Direct + effective readback | p.4 | whole-manuscript | Subsection heading role |
| H3 | `/body/p[@paraId=2CC055AB]` ("4.3.1. Tham số…") | No | style=Heading3, italic=true, font.latin=Times New Roman (overrides style's Cambria), align=justify, spaceBefore=2pt, spaceAfter=2pt; bold/size 13pt inherited from style | Direct + effective readback | p.10 | whole-manuscript | Sub-subsection heading role |
| Body paragraph | `/body/p[@paraId=58B30174]` | No | style=Normal, align=justify, size=13pt, font.cs=Times New Roman, spaceBefore=6pt, spaceAfter=6pt, lineSpacing=1.3pt/atLeast | Direct readback | throughout | whole-manuscript | Default running-text role |
| Abstract body paragraph (italic) | `/body/p[@paraId=38699AF8]` | No | Same as body paragraph + italic=true | Direct readback | p.2–3 | whole-manuscript | Used directly under Tóm tắt/Abstract only |
| Keywords/Từ khoá line (mixed-run) | `/body/p[@paraId=40092BD6]` (English "Keywords:" only — no Vietnamese exemplar exists) | No | Paragraph: style=Normal, align=justify, size=13pt, spaceBefore=12pt. Run 1: text=label, bold=true. Run 2 (separate `add …/r --type run`): remaining text, bold=false | Direct readback + run-level rehearsal | p.2/3 | whole-manuscript | Bilingual role extrapolated from the one available (EN) exemplar |
| Bullet list item | `/body/p[@paraId=0C59BD6B]`, `/body/p[@paraId=69C45ED4]` | No (reuse numbering, not clone) | style=ListParagraph, align=justify, size=13pt, font.cs=Times New Roman, spaceBefore=6pt, spaceAfter=6pt, lineSpacing=1.3pt/atLeast, numId=7, numLevel=0 (**reuse existing instance**), color=#000000 | Direct readback | p.5 | whole-manuscript | 2-item list role (matches content.md's 2-item bullet list exactly) |
| Reference entry | `/body/p[@paraId=3EC0A233]` | No | style=Normal, align=justify, size=13pt, font.cs=Times New Roman, font.ea=Calibri, spaceBefore=6pt, spaceAfter=6pt, lineSpacing=1.3x/**auto** (not atLeast), hangingIndent=28.1pt, indent=28.1pt | Direct readback across multiple `[N] …` entries | p.13 | whole-manuscript | `[N] Author…` reference-list role |
| Table caption (italic, centered, above table) | `/body/p[@paraId=48ACB218]` ("Bảng 1. Kết quả đánh giá…") | No | style=Normal, align=center, italic=true, size=13pt | Direct readback; position confirmed: heading → caption → table → blank → body | p.9 | whole-manuscript | content.md's `[Bảng 1. …]` bracket line maps to this role |
| Results-style table (bold header, first-column emphasis) | `/body/tbl[1]` | No (typed recipe; new data) | cols=7, width=9170dxa, layout=fixed, colWidths as recorded, border.all="single;1pt;000000", padding=15(all sides, small — authentic to source), tblLook=04A0; header row (`tr[1]`) cells bold=true size=13pt; body first column also bold=true (row-label emphasis, observed) | Direct readback + rehearsed `add --type table --prop data=...` + header-row `set bold=true` | p.9 | whole-manuscript | content.md's 7-column, 5-row results table matches this exemplar's shape exactly |
| Appendix definition table (2-col) | `/body/tbl[2]` | No | cols=2, style=TableGridLight, width=100%, colWidths≈25%/75% (2276/6785dxa), borders single sz4 black; header row bold=true color=#1F1F1F align=both; body column-1 color=#444746 (muted grey), not bold, align=both | Direct readback + rehearsed `add --type table --prop data=...` | p.15 | whole-manuscript | content.md's "Tên đặc trưng / Ý nghĩa" appendix table matches this exemplar's shape and even its column-1 header text exactly |
| Appendix H1 heading | `/body/p[@paraId=19D4DBD9]` ("Phụ lục 1") | No | Same as H1 numbered-section recipe (10pt/10pt) — **excludes** this instance's own `hangingIndent`/`indent`=38.85pt, judged a one-off legacy artifact, not a role convention | Direct readback | p.14 | whole-manuscript | Editorial judgement call — see Known limitations |

## Role fidelity and repair eligibility

| Role/component | Expected typed baseline | Visual baseline status | Scoped target recipe | State |
|---|---|---|---|---|
| Title / author / affiliation | See exemplars above | MATCHED (rendered p.1, contact sheet) | Direct paragraph-prop recipe | MATCHED |
| H1 front-matter | bold, justify, 13pt; spaceBefore varies 0–24pt in the source itself | MATCHED (rendered p.2–3) | Direct paragraph-prop recipe | REPAIRABLE (spaceBefore has no single correct value — see Known limitations; not a build defect) |
| H1 numbered/appendix | bold, justify, 13pt, 10pt/10pt spacing | MATCHED (rendered p.3–14) | Direct paragraph-prop recipe | MATCHED |
| H2 | bold, black, TNR-cs, 13pt/2pt-before (style-inherited) | MATCHED (rendered p.4) | Direct paragraph-prop recipe | MATCHED |
| H3 | italic, TNR, justify, 2pt/2pt | MATCHED (rendered p.10) | Direct paragraph-prop recipe | MATCHED |
| Body / abstract-italic paragraph | justify, 13pt, 6pt/6pt | MATCHED (rendered throughout) | Direct paragraph-prop recipe | MATCHED |
| Keywords/Từ khoá line | bold label run + normal run | MATCHED (rendered p.2/3, mixed-run rehearsed) | paragraph add + run add | MATCHED |
| Bullet list | ListParagraph + reused numId=7 | MATCHED (rendered p.5 — hyphen-glyph bullet is authentic to numId=7, confirmed against the template's own bullets) | Direct paragraph-prop recipe (reuse numId) | MATCHED |
| Reference entry | hanging indent 28.1pt, auto line spacing | MATCHED (rendered p.13) | Direct paragraph-prop recipe | MATCHED |
| Table caption | centered italic | MATCHED (rendered p.9) | Direct paragraph-prop recipe | MATCHED |
| Results table | bold header + bold col.1, 7 cols | MATCHED (rendered p.9, rehearsed with real 3-col/2-row sentinel data) | `add --type table --prop data=` + header `set bold=true` | MATCHED |
| Appendix table | bold header, muted col.1 body | MATCHED (rendered p.15, rehearsed) | `add --type table --prop data=` + header `set bold=true` | MATCHED |
| Content-owned TOC/PAGEREF/bookmarks/images/captions | N/A — removed | N/A | Automatic: whole-zone `replace` deletes them by construction | MATCHED (26→1 fields, 71→0 bookmarks, 137→0 paragraphs confirmed by re-query) |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| Heading 1 (front-matter) | SUPPORTED | `whole-manuscript` / `0840C8F2` | `add --type paragraph` | spaceBefore not exactly reproducible — see Known limitations |
| Heading 1 (numbered/appendix) | SUPPORTED | `whole-manuscript` / `6F4F6C3E` | `add --type paragraph` | none |
| Heading 2 / Heading 3 | SUPPORTED | `whole-manuscript` / `7B6CAC6A`, `2CC055AB` | `add --type paragraph` | none |
| Body / abstract / keywords paragraph | SUPPORTED | `whole-manuscript` / `58B30174`, `38699AF8`, `40092BD6` | `add --type paragraph` (+ `add --type run` for keywords) | none |
| Bullet list | SUPPORTED | `whole-manuscript` / `0C59BD6B` | `add --type paragraph --prop numId=7` | must reuse `numId=7`, never create a new numbering definition |
| Table (both patterns) | SUPPORTED | `whole-manuscript` / `tbl[1]`, `tbl[2]` | `add --type table --prop data=...` + per-cell `set` for header emphasis | insert tables in strict document order (append-only parent path) or target with `--after`/`--before`/`--index` |
| Reference list | SUPPORTED | `whole-manuscript` / `3EC0A233` | `add --type paragraph` | none |
| TOC/PAGEREF fields | SUPPORTED (remove) | policy-owned removal | Automatic via zone replace | Re-verify field count drops to 1 (header PAGE field only) |
| Heading bookmarks | SUPPORTED (remove) | policy-owned removal | Automatic via zone replace | Verify via `raw` XML grep, **not** `query bookmark` (undercounts — see Known limitations) |
| Content images/captions | SUPPORTED (remove) | policy-owned removal | Automatic via zone replace | content.md carries no figures; nothing to regenerate |
| Cover page | N/A | none exists in template | — | — |
| Header/footer/section carrier | PRESERVED | out of managed zone | Read-only in this build | Any diff here is a hard reject |

## Raw fallbacks

None. All rehearsed operations used `query`/`get`/`add`/`set`/`remove`/`batch`/`validate`/`view`. `raw` was used only as a bounded, documented read-only check (grep for `bookmarkStart` occurrence count) to cross-verify a query-selector gap; no `raw-set` was used.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| `whole-manuscript` | title, author, affiliation, H1-frontmatter, italic abstract body, mixed-run keywords line, H1-numbered + ~2,000-word overflow body paragraph (forced multi-page), H2 + body, H3 + body, 2 bullet items (numId=7 reuse), table caption, results-pattern table (3×2, bold header via seeded `data` + `set`), 2 reference entries, appendix H1, appendix-pattern table (2×3) | Body paragraphs 137→0→22 (+2 tables). `/section[1]` geometry/header-footer refs byte-identical pre/post. Fields 26→1 (only header `PAGE` field survives). `bookmarkStart` count 71→0 (raw-XML verified — `query bookmark` reported 0 both before *and* after, confirming it is a tool blind spot, not evidence of removal by itself). `validate` passed both mid-transition (empty body) and post-repopulation. | Yes — `render/template-contact.png` (template, 15-page grid contact sheet), `render/rehearsal-sentinel-contact.png` (rehearsal, full-doc grid), `render/rehearsal-page3.png` (rehearsal, full-resolution single page: H2/H3/bullets/caption/both tables/header page-number field all visually correct) | QUALIFIED |

## Known limitations

1. **`officecli query <file> bookmark --json` under-reports.** It returns 0 matches on this template even though 71 `_Toc`-prefixed `bookmarkStart`/`bookmarkEnd` pairs exist (confirmed via `officecli raw <file> /document` + grep). The tool appears to treat underscore-prefixed/hidden bookmarks as out of scope for that selector. Any bookmark-removal claim on this template family must be cross-checked with a `raw` XML grep, not the `bookmark` query selector alone.
2. **`officecli view <file> issues` produces a template-inauthentic false positive.** It flags every body-style paragraph with "Body paragraph missing first-line indent." The template's real, verified convention has *no* first-line indent anywhere (paragraphs are separated by spaceBefore/spaceAfter, not indent) — confirmed on the original, unmutated template's own body-paragraph exemplars. A builder or QA pass must not "fix" this; doing so would actively diverge from the template.
3. **H1 front-matter spaceBefore is inconsistent in the source template itself**: 24pt ("Tóm tắt"), unset/≈0pt ("Abstract", "Tài liệu tham khảo"), vs. a firm 10pt/10pt convention on all six numbered/appendix H1 instances. No single value reproduces the template exactly at every front-matter position; this is recorded as pre-existing template noise, not a target for exact reproduction.
4. **"Phụ lục 1"'s `hangingIndent`/`indent`=38.85pt** is judged a one-off legacy artifact rather than a role convention, and is deliberately excluded from the qualified appendix-heading recipe.
5. **No Vietnamese "Từ khóa:" exemplar exists** in the template (only the English "Keywords:" line does); the Vietnamese keyword-line recipe is extrapolated from the one available exemplar, not independently observed.
6. **The template contains an unused-by-decision exemplar.** Paragraph `/body/p[@paraId=54458C98]` and its siblings show that the template's own convention for a *second* manuscript title (the English title, positioned directly before "Abstract") is a bold/caps/centered **Normal**-style paragraph — the same family as the primary title, not a `Heading1`. content.md encodes this second title as a plain Markdown H1, and request.md explicitly resolves this: "subsequent H1/H2/H3 nodes retain outline roles." Per that instruction this build role instead uses the generic H1-front-matter recipe, not the observed secondary-title exemplar. Flagged here for visibility; not a defect, a documented decision the build should follow rather than re-litigate.
7. **`--range` (crop) screenshots are unavailable in this environment** — they require a Chrome-family native browser (`clip mode requires a Chrome-family browser`); only `--page N` and `--grid` screenshots work (via the `html` render path). Use those for visual QA instead.
8. **A relative `-o` screenshot path can resolve against a stale resident's original working directory**, not the invoking shell's cwd, if an officecli resident for that file was first opened from a different directory. Always pass an absolute `-o` path.
9. **`add --type table` and `add --type paragraph` with parent `/body` always append at the end of body.** To land content in the correct document position, either issue all `add` commands (paragraphs and tables interleaved) in one strict top-to-bottom batch, or use `--after`/`--before`/`--index`. This is not a capability gap, but a sequencing requirement the build plan must respect (discovered when a rehearsal batch that added all paragraphs first and both tables afterward landed the tables out of position in the render).

## Qualification verdict

**QUALIFIED** for the `whole-manuscript` managed zone (mode `managed-manuscript`), covering every role content.md requires: manuscript title, author line, affiliation line, H1 (front-matter and numbered/appendix variants), H2, H3, body paragraph, italic abstract paragraph, bilingual keywords/Từ khoá line (mixed-run), 2-item bullet list, reference entries, table caption, the 7-column results table (bold header + bold row-label column), and the 2-column appendix definition table. Removal of stale TOC/PAGEREF fields, heading bookmarks, and content-owned images/captions is QUALIFIED as a verified automatic consequence of the whole-zone `replace` (26→1 fields, 71→0 bookmarks, all 6 images gone with their zone). Preservation of `/section[1]`, all headers/footers, styles, and numbering definitions is QUALIFIED (byte-identical readback before vs. after the full rehearsal). No slot is `UNSUPPORTED`. The only `REPAIRABLE`-flagged item is the H1 front-matter `spaceBefore`, which has no single correct value even inside the template itself (see Known limitations #3) — this is not expected to block delivery and should not be treated as a defect if the builder's chosen value differs from any one instance.

The rehearsal copy (`work/rehearsal.docx`) has been discarded per RULE.md. The actual build must start from a fresh copy of the immutable template.
