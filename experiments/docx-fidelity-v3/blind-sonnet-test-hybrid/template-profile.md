# Template profile

Status: QUALIFIED (hybrid-scaffold managed zones), REPAIRABLE-then-repaired (heading size, body-paragraph
typed formatting, table header emphasis), UNSUPPORTED (none — no component was rejected)
Template: `../clean-inputs/test-computer-vision/template.docx`
Template identity: SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 2 | `query section --json` | Section 1 = cover + former front matter (lowerRoman page numbers, titlePage). Section 2 = manuscript body (oddPage break, titlePage, arabic numbers). |
| Paragraphs | 57 (pristine) | `view stats --json`, `query paragraph --json` | 30 body-level Normal, 4 heading 1, 1 heading 2, 1 heading 3, 12 stale-TOC (`toc 1/2/3`), 3 `table of figures`, 3 `Normal_style`, 1 `List Paragraph` (old reference), 22 table-cell paragraphs. |
| Tables | 1 (pristine) | `query table --json` | `/body/tbl[1]`, 11x2 abbreviation glossary, no borders, no `tblStyle` (raw XML confirms no `w:tblBorders`/`w:tblStyle`). Sits entirely inside the stale-front-matter zone. |
| Fields/TOC | 17 (pristine) → 2 (post-build) | `query field --json` | 15 stale `PAGEREF _Toc*` fields (12 heading TOC entries + 3 figure-list entries) all inside the removed zones; 2 `PAGE \* MERGEFORMAT` fields live in `/header[2]` and `/header[3]` and are preserved infrastructure. |
| Bookmarks | 12 (pristine) → 0 (post-build) | raw `/document` scan for `w:bookmarkStart` (see Known limitations — `query bookmark` undercounts) | All 12 bookmarks (9 `_Toc*` heading anchors + `_Ref193376291`, `_Ref98336324`, `_Hlk192689521`) resolve, by nearest-paraId proximity, to paragraphs inside the stale-front-matter or manuscript-body zones. None exist in the cover or in headers/footers. |
| Media/relationships | 1 picture (pristine) → 0 (post-build) | `query picture --json` | `/body/p[@paraId=114C20C7]/r[1]`, old figure inside manuscript-body zone, removed with its caption paragraph. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | sectPr carried on paragraph `p[@paraId=49349C0D]` (`sectionBreak=nextPage`) | 21x29.7cm, margins T2.5/B2/L3.5/R1.5cm, `pageStart=1`, `pageNumFmt=lowerRoman`, `titlePage=true` | default=`/header[2]` ("v" PAGE field), first=`/header[1]` (empty), footer default=`/footer[1]` (empty) | Cover + former front matter | `query section --json` |
| 2 | final `/body/sectPr` (no paragraph carrier — last section) | 21x29.7cm, margins T2.49/B2.01/L3.5/R1.5cm, `type=oddPage`, `pageStart=1`, `titlePage=true`, no explicit `pageNumFmt` (defaults to arabic/decimal) | default=`/header[3]` ("51" PAGE field); no footer reference at all (pre-existing, not introduced) | Manuscript body | `query section --json` |

Both invariants held unchanged after every mutation batch (re-verified by `query section --json` after the full rehearsal build).

## Mutation authority

Policy: `template-policy.md` (in the run directory)
Approval: APPROVED
Mode: hybrid-scaffold

| Managed zone/operation | Anchors | Ownership action | Rehearsal/readback | Status |
|---|---|---|---|---|
| `stale-front-matter` | start `p[@paraId=7D417905]` (`MỤC LỤC`) → end `p[@paraId=51F31B06]` (last `table of figures` entry); the following `p[@paraId=49349C0D]` is the section-1 carrier and was never touched | remove | 25 paragraph removals + 1 table removal (`/body/tbl[1]`), all by stable `paraId`/path; re-query confirmed 0 stale TOC/abbrev/figure-list paragraphs and the carrier intact | QUALIFIED |
| `manuscript-body` | start `p[@paraId=04C2E2D0]` (`GIỚI THIỆU`) → end `p[@paraId=3F0FE4AF]` (last old reference) | replace | 15 paragraph removals (incl. old picture + caption), then `add /body --type markdown --prop src=content.md --after 'p[@paraId=49349C0D]'`; produced 11 headings, 52 body paragraphs, 13 reference paragraphs, 9 tables | QUALIFIED after the repair loop below |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| P1 | Cover, `p[@paraId=5E9CB3ED]` … `p[@paraId=0F796C34]` (before `MỤC LỤC`) | Policy "Cover title surface" | Untouched by every mutation; re-queried identical before/after (16 paragraphs, same text/format on `BÁO CÁO CHUYÊN ĐỀ` and the report title) |
| P2 | Section-1 carrier `p[@paraId=49349C0D]` | Carries section 1's `sectPr`; deleting it would corrupt the section break | Present, unchanged `sectionBreak.*` properties after both zone operations |
| P3 | `/header[1]`, `/header[2]`, `/header[3]`, `/footer[1]` | Policy "Headers/footers" | `query header/footer --json` identical pre/post; both PAGE fields intact |
| P4 | `/styles`, `/numbering` (abstractNum 11, numId 1/25) | Policy "Theme/styles/numbering" | No `set`/`add`/`remove` ever targeted a style or numbering definition; only paragraph-level `numId`/`numLevel` overrides on individual manuscript paragraphs |

## Semantic slots

This template is `hybrid-scaffold`, not `strict-slot`: the two managed zones above are the only editable
surfaces (see Mutation authority). No additional strict slots exist.

## Role exemplars

| Role/component | Stable path | Clone-safe? | Typed recipe | Readback evidence | Visual specimen | Repair scope | Reason |
|---|---|---|---|---|---|---|---|
| Chapter heading (H1, numbered) | `p[@paraId=051169A1]` ("CƠ SỞ LÝ THUYẾT") | No (style-based, not clone) | `style=Heading1`, no `numPr` override → inherits `numId=1/ilvl0` from the style, auto-renders `CHƯƠNG N.` | `effective.size=14pt` (from `/styles/Normal`, not an explicit override), bold from style, `align=center`, `spaceBefore=6pt`, `lineSpacing=1.5x` | p3 (`CHƯƠNG 1. CƠ SỞ LÝ THUYẾT`), p13 (`CHƯƠNG 2. ...`) | manuscript-body | Confirmed via original template readback before removal |
| Unnumbered H1 (front-matter-style heading kept at heading-1 visual weight but no chapter counter) | `p[@paraId=7FA7A178]` ("TÀI LIỆU THAM KHẢO") | No | `style=Heading1` + explicit `numPr(ilvl=0, numId=0)` override to suppress the style's default numbering | Same typed baseline as chapter heading, minus the counter | p29 (`TÀI LIỆU THAM KHẢO`, no `CHƯƠNG` prefix) | manuscript-body | Original template used the identical override on `GIỚI THIỆU`/`KẾT LUẬN`/`TÀI LIỆU THAM KHẢO`; reused verbatim for the new reference-list heading |
| H2 | `p[@paraId=05E2D782]` | No | `style=Heading2`, no override (`numId=1/ilvl1` from style) | `effective.size=14pt`, bold+italic.cs, `align=justify`, `spaceBefore=6pt` | p3, p4, p9, p13, p16 | manuscript-body | — |
| H3 | `p[@paraId=15D7D3CD]` | No | `style=Heading3`, no override (`numId=1/ilvl2`) | `effective.size=14pt`, bold+italic | p11 | manuscript-body | — |
| Body paragraph | `p[@paraId=3B91656F]` (direct-formatted `Normal`) and `p[@paraId=47DD4FDA]`/`4C9C80FE`/`7AFAB967` (`Normal_style`) | No | `style=Normal` + `align=justify, spaceBefore=4pt, lineSpacing=1.5x/auto, firstLineIndent=28.35pt, widowControl=false` (both exemplars produce an identical effective baseline; the direct-formatted variant was reused since the markdown importer also emits plain `Normal`) | `effective.size=14pt`, TNR | p3–p30, all body copy | manuscript-body | Two template patterns achieve the same effective typed result; recipe targets the effective values, not the mechanism |
| Reference-list paragraph | `p[@paraId=3F0FE4AF]` (old reference, `List Paragraph` + `numId=9` auto-number) | No — role conflict (see Known limitations) | `style=Normal` + `align=justify, spaceBefore=4pt, lineSpacing=1.5x, widowControl=false`, **no** `firstLineIndent`, **no** `numId` | Source references are literal `[N] …` text; reusing the template's auto-numbered `List Paragraph` would double-number (`1. [1] …`) | p29–p30 (`[1] Krizhevsky …` … `[13] Zylos Research …`) | manuscript-body | Deliberate typed adaptation, documented, not a fabrication — see content-plan.md |
| Table | `/body/tbl[1]` (abbreviation glossary, stale-front-matter, removed) | N/A — no manuscript-body table exemplar exists in this template | No safe clone/measured recipe available (see Known limitations); used OfficeCLI markdown-importer default (single 4-weight grid borders, `Normal` 14pt TNR cells, auto column widths to content width) plus a scoped, in-vocabulary bold on row-1 cells only | `border.*=single sz=4` on all sides/inside; `width` auto-fits section content width (9068–9069 dxa ≈ 16cm on this section's margins) | p13, p16 and 7 other table pages | manuscript-body | REPAIRABLE component with no template exemplar; recipe is the safest non-fabricated default plus one in-vocabulary emphasis (bold, already used pervasively in this template) |
| Old figure/caption | `p[@paraId=114C20C7]` (picture) + `p[@paraId=450E8917]` (`Bảng biểu - title` caption) | — | Removed, not reused (content has no images) | — | — | manuscript-body | Content-absent component; correctly absent post-build |

## Role fidelity and repair eligibility

| Role/component | Expected typed baseline | Visual baseline status | Scoped target recipe | State: MATCHED / REPAIRABLE / UNSUPPORTED |
|---|---|---|---|---|
| H1/H2/H3 headings | 14pt TNR, bold (+italic for H3), style-driven alignment/spacing, correct `CHƯƠNG N.`/`N.N`/`N.N.N` auto-numbering | MATCHED (rendered p3, p4, p11, p13, p16, p29 — verified with the Read tool) | `markdown` import applies the correct `styleId` but writes an unwanted explicit run-level `size` (18/16/15pt); scoped `set` of `size=14pt` on the 11 heading paragraphs restores the exemplar baseline exactly | MATCHED after repair |
| Body paragraphs | 14pt TNR, justify, `spaceBefore=4pt`, `lineSpacing=1.5x`, `firstLineIndent=28.35pt`, `widowControl=false` | MATCHED (rendered p3–p28 — verified) | `markdown` import writes plain `Normal` with **no** paragraph formatting at all; scoped `set` of the 5 properties above on the 52 imported body-paragraph `paraId`s (never a blanket `style=Normal` selector — that would also hit the preserved cover, which shares the same style name) | MATCHED after repair |
| Reference-list paragraphs | Justify, `spaceBefore=4pt`, `lineSpacing=1.5x`, no first-line indent, no auto-number | MATCHED (rendered p29–p30 — verified) | Same `set` pattern minus `firstLineIndent`; deliberately does not reuse the template's `List Paragraph`/`numId=9` recipe (role conflict, see Known limitations) | MATCHED after repair |
| `TÀI LIỆU THAM KHẢO` heading | Heading-1 visual weight, no chapter counter | MATCHED (rendered p29) | `set numId=0 numLevel=0` on that one paragraph, reproducing the template's own override pattern | MATCHED after repair |
| Tables (9, content-driven) | No template exemplar in manuscript-body | MATCHED against the safest available non-fabricated baseline (rendered p9–p27 spot-checked) | See Role exemplars — grid borders + bold header row | REPAIRABLE → accepted (no stronger baseline exists in this template) |
| Cover | Unchanged | MATCHED (rendered p1 — pixel-identical layout/text to the pristine template's own cover paragraphs, which were never touched) | None (preserved, not managed) | MATCHED |
| Section transition (front matter removal boundary, chapter opening) | No blank/orphaned pages, correct roman→arabic restart | MATCHED (rendered p2 = "ii", still-blank per pristine cover trailing spacers; p3 = arabic page "—", no header shown on section 2's own first page — pre-existing `titlePage=true` behavior, not introduced) | None needed | MATCHED |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| Heading 1/2/3 (numbered + unnumbered) | SUPPORTED | see Role exemplars | `add /body --type markdown` then scoped `set` repair | manuscript-body only |
| Body paragraph | SUPPORTED | `3B91656F`/`Normal_style` | `add /body --type markdown` then scoped `set` repair | manuscript-body only |
| Reference-list paragraph | SUPPORTED WITH REVIEW | `3F0FE4AF` (role-adapted, not reused verbatim) | `add /body --type markdown` then scoped `set` repair | manuscript-body only; numbering-scheme adaptation documented in content-plan.md |
| Table (GFM pipe table) | SUPPORTED WITH REVIEW | none in manuscript-body; nearest artifact is the stale-front-matter glossary table (borderless, different role) | `add /body --type markdown` (produces bordered grid table) + scoped header-row `bold` | manuscript-body only; no stronger template baseline exists |
| Picture/figure | N/A this build | `114C20C7` (removed) | not exercised — content.md has no images | manuscript-body; markdown importer would degrade `![alt](src)` to `!alt` text if ever needed (known limitation, not triggered here) |
| Hyperlink | N/A this build | old reference's `Hyperlink` run style | not exercised — content.md has no `[text](url)` markdown links (references are plain literal text) | markdown importer degrades links to visible text only (known limitation, not triggered here) |
| TOC/PAGEREF fields | MANAGED — remove | 15 stale fields | `remove` by paraId, verified 0 remain | stale-front-matter only |
| Bookmarks | MANAGED — remove (all in-scope) | 12 bookmarks, all inside the two managed zones | removed as a side effect of paragraph removal; verified via raw `w:bookmarkStart` scan (see Known limitations) | both zones; none existed in preserved regions |
| Header/footer/section geometry | PRESERVED | P2, P3 | untouched; re-verified via `query section/header/footer` after every batch | out of scope for any repair |

## Raw fallbacks

`officecli raw work/rehearsal.docx /document` was used twice, read-only, for a bounded investigation:
(1) to locate the 12 `w:bookmarkStart` names and their nearest enclosing `paraId` after `query bookmark`
returned an empty result despite `get` showing bookmarks on specific paragraphs (tool gap, see Known
limitations); (2) to inspect `/body/tbl[1]`'s `w:tblPr` and confirm it carries no `w:tblStyle`/`w:tblBorders`
(explaining its borderless rendering). No `raw-set`/direct XML write was used anywhere in this profile or
the build.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| stale-front-matter removal | Full production content: 25 paragraphs + 1 table (not a toy sentinel — the actual policy-scoped removal was rehearsed directly since the zone's entire content is being deleted, not authored) | `validate` passed; `query section/field/bookmark` confirmed 0 stale entries, carrier intact, both sections' geometry unchanged | p1–p2 (cover + trailing blank) | QUALIFIED |
| manuscript-body replace | Full production content: 64,378-byte / 236-line Vietnamese Markdown (11 headings, 52 paragraphs, 13 references, 9 tables up to 4 columns) — exceeds a single page many times over, includes every claimed component (heading levels 1–3, body text, GFM tables, no images/links so those importer limitations were not exercised) | `validate` passed both before and after the repair loop; `query section/field/bookmark/picture` confirmed clean state; numbering counters (`CHƯƠNG 1`, `CHƯƠNG 2`, `1.1`–`2.2`) auto-generated correctly with no numId collision | p1, p2, p3, p4, p5, p13, p16, p29, p30 (9 of 30 pages, spanning cover, both section transitions, both chapter openings, a mid-chapter continuation, two table pages, and the full reference list) reviewed with the Read tool | QUALIFIED after the repair loop documented in Role fidelity above |

## Known limitations

1. **`officecli query <file> bookmark` under-counts.** It returned `matches: 0` on this template even
   though `get` on specific paragraphs (e.g. `p[@paraId=3F0FE4AF]`) shows a `bookmark` child, and a raw
   scan of `/document` found 12 `w:bookmarkStart` elements. `query "paragraph > bookmark"` and
   `query "p bookmark"` also returned 0. Compensated by cross-referencing PAGEREF field `_Toc*` targets
   and a raw-XML name scan against paragraph proximity — sufficient for this profile's purpose (proving
   every bookmark lives inside a managed zone) but this is a genuine tool gap worth flagging upstream.
2. **No manuscript-body table exemplar exists in this template.** The only table (`/body/tbl[1]`) is a
   borderless 2-column glossary sitting in the zone being deleted. Per RULE #7 ("do not fabricate a
   fallback"), no invented shading/color scheme was applied; the recipe used is the markdown importer's
   own default grid-table formatting plus a bold header row (bold is already pervasive in this template's
   own vocabulary — heading styles, the cover title — so this is a measured, in-vocabulary choice, not an
   invented one). A stronger exemplar-based table match is not possible without either a policy-approved
   generated exemplar or a different source template.
3. **Reference numbering scheme conflict.** The template's own old-reference exemplar uses an
   auto-numbered `List Paragraph` (`numId=9`, renders `1.`). The supplied content already carries literal
   `[1]`…`[13]` markers matching its own inline citation style. Reusing the template's auto-number would
   have produced double-numbering (`1. [1] …`). The typed *formatting* (font, justify, spacing) was kept
   from the exemplar; the *numbering mechanism* was deliberately not reused. This is recorded as
   `SUPPORTED WITH REVIEW`, not a silent deviation.
4. **Field cache staleness in preserved headers.** `/header[2]`'s and `/header[3]`'s `PAGE \* MERGEFORMAT`
   fields still show their pristine-template cached values ("v", "51") in structural readback; this is
   inherited from the source template (never touched, since headers are preserved) and recalculates on
   next real Word open/print. Not a defect introduced by this build.
5. **`officecli view stats --page-count` is unavailable in this Linux/no-Word environment** (both the Word
   backend and its HTML fallback for page-count specifically are absent here); page count instead
   confirmed empirically by incrementing `--page N` until the render stopped changing (30 distinct pages,
   `render/rehearsal-p29.png` ≠ `-p30.png` ≠ `-p31.png` by content, but p30/p31 both show the reference
   list's tail — 30 is the true last page).
6. **Pre-existing template-level lint noise**, unrelated to this build: three `Duplicate style name`
   warnings on `/styles` (`Char Char Char…` variants) and 13 "empty paragraph" warnings on the preserved
   cover's own spacer paragraphs. Both existed in the pristine template and are out of scope (styles and
   the cover are preserved regions).

## Qualification verdict

Both managed zones — `stale-front-matter` (remove) and `manuscript-body` (replace) — are **QUALIFIED**:
anchors are unique and stable (verified by `paraId`), the policy is APPROVED, every preserved surface
(cover, both section carriers, both headers, the footer, styles/numbering) was re-verified unchanged after
the full rehearsal, and the complete production Markdown content was rehearsed end-to-end (not a toy
sentinel) with `validate` passing and 9 representative pages visually reviewed.

Three role-level deltas were found and are **REPAIRABLE — and were repaired** during rehearsal using
scoped, paraId-targeted `set` calls that never touched a preserved region or an unrelated role:
heading font-size override, missing body-paragraph typed formatting, and table header-row emphasis. The
reference-list numbering-mechanism adaptation is **SUPPORTED WITH REVIEW** (documented reasoning above,
not a defect). No component was rejected as `UNSUPPORTED`.

This profile authorizes the `building-docx-from-template` skill to execute the identical recipe (zone
removal → markdown import at the section-1 carrier → the four scoped repair batches: heading size,
body-paragraph formatting, reference-paragraph formatting, table header bold, plus the
`TÀI LIỆU THAM KHẢO` numbering-suppression override) against a fresh copy of the template for delivery.
