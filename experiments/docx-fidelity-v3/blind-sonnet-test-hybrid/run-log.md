# Run log

Output: `../output/test-computer-vision-hybrid.docx`
Last updated: 2026-08-19

| Sequence/time | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---|---|---|---|
| 1 | `cp template.docx output/test-computer-vision-hybrid.docx` | SHA-256 identical to template (`3f758c8d…`) pre-mutation | none |
| 2 | `officecli remove` x25 on stale-front-matter paragraph `paraId`s (`7D417905` … `51F31B06`) | All 25 `success:true` | none |
| 3 | `officecli remove /body/tbl[1]` (abbreviation glossary table) | `success:true`, "Removed /body/tbl[1]" | none |
| 4 | `officecli remove` x15 on manuscript-body old-content paragraph `paraId`s (`04C2E2D0` … `3F0FE4AF`, incl. old picture `114C20C7` and caption `450E8917`) | All 15 `success:true` | none |
| 5 | Checkpoint: `query "*" --compact`, `query section --json`, `validate` | 17 elements (16 cover + carrier), 2 sections geometry unchanged, `Validation passed: no errors found.` | none — confirms Phase 2/3 removal left exactly the expected residue before insertion |
| 6 | `officecli add /body --type markdown --prop src=content.md --after 'p[@paraId=49349C0D]'` | `success:true`, "Added markdown at /body/p[@paraId=7A7499D0]" | none |
| 7 | `view outline` / `view stats --json` | 93 paragraphs, 9 tables, 0 images; 11 headings (3 h1/6 h2/2 h3) confirmed by name/order against content-plan.md's outline | Headings correctly picked up template `styleId=Heading1/2/3` by name match — but with an unwanted explicit run-level `size` override (18/16/15pt instead of inherited 14pt) — flagged for Phase 5 repair, see `fidelity-delta.md` |
| 8 | `query paragraph --json`, categorized programmatically by style/text pattern relative to the carrier | 11 headings, 52 body paragraphs, 13 reference paragraphs (`^\[\d+\]`), 0 uncategorized/orphan new paragraphs | Body/reference paragraphs confirmed plain `Normal` with **no** paragraph formatting at all (no justify/spacing/indent) — flagged for Phase 6/7 repair |
| 9 | `set size=14pt` on the 11 heading `paraId`s | All `success:true` | Repair — see `fidelity-delta.md` iteration R1 |
| 10 | `set align=justify spaceBefore=4pt lineSpacing=1.5x lineRule=auto firstLineIndent=28.35pt widowControl=false` on the 52 body `paraId`s | All `success:true` | Repair — see `fidelity-delta.md` iteration R2 |
| 11 | `set align=justify spaceBefore=4pt lineSpacing=1.5x lineRule=auto widowControl=false` (no `firstLineIndent`) on the 13 reference `paraId`s | All `success:true` | Repair — see `fidelity-delta.md` iteration R3 |
| 12 | `set numId=0 numLevel=0` on `TÀI LIỆU THAM KHẢO` heading (`paraId=7A749B5C`) | `success:true`, "Updated …: numId=0, numLevel=0" | Repair — see `fidelity-delta.md` iteration R4 |
| 13 | `query table --json`; `set bold=true` on row-1 cells of all 9 tables (3+3+4+3+4+3+3+3+3 = 29 cells) | All `success:true` | Repair — see `fidelity-delta.md` iteration R5 |
| 14 | `validate` | `Validation passed: no errors found.` | none |
| 15 | `query section --json`, `query header/footer --json`, `query field/picture/table --json`, raw bookmark scan | Sections/headers/footers unchanged; fields=2 (both preserved header PAGE fields); pictures=0; tables=9; bookmarks=0 | Matches build-plan.md expected post-state exactly |
| 16 | `view issues --json` | 29 issues: 3 pre-existing style-name duplicates (template-inherited), 13 preserved-cover empty-paragraph notices, 13 reference-paragraph first-line-indent heuristic flags | All three classes pre-identified/accepted in template-profile.md and content-plan.md; no new/unexpected issue |
| 17 | Readback spot-check: `get` on heading, body, reference, and table-cell exemplar `paraId`s | All match the recipe exactly (size=14pt, justify/4pt/1.5x/28.35pt on body, justify/4pt/1.5x/no-indent on refs, bold=true on header cells, numId=0 on the reference heading) | none |
| 18 | `screenshot --grid 4 -o render/output-contact.png` | 1600x4468 contact sheet, 30 pages | Visually reviewed with the Read tool — matches rehearsal appearance |
| 19 | `screenshot --page {1,2,3,13,16,29,30}` | 7 full-size pages rendered | Visually reviewed — cover (p1), blank roman-numeral trailer (p2), Chapter 1 opening (p3), Chapter 2 opening (p13), table page (p16), full reference list (p29–p30) all correct |

## Deviations from build plan

None. All 11 planned phases executed exactly as specified in `build-plan.md`; every repair batch
succeeded on the first attempt using the recipe already proven in `template-profile.md`'s
rehearsal (re-resolved against this output copy's own freshly-queried `paraId`s per the plan's
"never assumed from rehearsal" rule — see build-plan.md §Anchors note).

## Policy-owned actions

| Structure | Policy action | Before/after evidence | Result |
|---|---|---|---|
| Stale TOC (12 `toc 1/2/3` paragraphs, 12 `_Toc*` bookmarks, 12 `PAGEREF` fields) | remove | Before: `query field` = 17 matches, 12 with `_Toc*` targets in the TOC range. After: `query field` = 2 (only header PAGE fields) | Conformed |
| Abbreviation glossary table | remove | Before: `query table` = 1 (`/body/tbl[1]`, 11x2). After (pre-insertion checkpoint, step 5): `query table` = 0 | Conformed |
| List of figures (3 `table of figures` paragraphs, 3 `PAGEREF` fields) | remove | Same field-count evidence as TOC row above (part of the same 15-field removal) | Conformed |
| Old GIỚI THIỆU/CƠ SỞ LÝ THUYẾT/KẾT LUẬN/TÀI LIỆU THAM KHẢO body + old figure/caption + old reference | replace | Before: `query picture` = 1, `view outline` showed the old 4-heading skeleton. After: `query picture` = 0, `view outline` shows the new 11-heading skeleton (2 numbered chapters + unnumbered references) | Conformed |
| Heading bookmarks (`_Toc229985277/278/279/283/285/286` on manuscript-body headings) + `_Ref`/`_Hlk` bookmarks | remove (side effect of paragraph replace) | Before (pristine template, recorded in template-profile.md): 12 `w:bookmarkStart` total. After: raw scan = 0 | Conformed |
| Cover, section carriers, headers/footers, styles/numbering | preserve | `query section/header/footer --json` before (step in template-profile.md rehearsal) and after (step 15 above) are identical on every geometry/reference field | Conformed |

## Fidelity repair iterations

| Iteration | Role/issue | Hypothesis and scoped targets | Before/after readback | Visual result | Kept or rolled back |
|---:|---|---|---|---|---|
| R1 | Heading font size (18/16/15pt explicit override vs. 14pt exemplar) | Markdown importer writes a direct run-level `size`; scoped `set size=14pt` on the 11 heading `paraId`s only | Before: `size=18pt`(h1)/`16pt`(h2)/`15pt`(h3) on runs. After: `size=14pt` on all 11, `effective.size` now matches the `051169A1`/`05E2D782`/`15D7D3CD` exemplars | p3, p13, p29 show correctly-sized headings matching the cover/body proportions | Kept |
| R2 | Body paragraphs missing all typed formatting (plain `Normal`, no justify/spacing/indent) | Scoped `set` of the 5 exemplar properties on the 52 identified body `paraId`s (never a blanket `style=Normal` selector, which would also hit the 2 preserved cover text paragraphs sharing that style name) | Before: no `align`/`spaceBefore`/`lineSpacing`/`firstLineIndent`/`widowControl` keys present. After: all 5 present, matching `3B91656F` | p3–p28 show justified, first-line-indented body text matching the exemplar | Kept |
| R3 | Reference paragraphs — same missing-formatting issue, plus a numbering-mechanism decision | Same scoped `set` minus `firstLineIndent`, and deliberately not reusing the exemplar's `List Paragraph`/`numId=9` auto-number (would double-number the literal `[N]` text) | Before: plain `Normal`, no formatting. After: justify/4pt/1.5x/no-indent, `numId` never touched (was never set by the importer, confirmed absent both before and after) | p29–p30 show 13 references, each starting with its own literal `[N]`, no duplicate numbering | Kept |
| R4 | `TÀI LIỆU THAM KHẢO` would inherit `CHƯƠNG 3.` numbering from the `Heading1` style default | `set numId=0 numLevel=0` on that single `paraId`, reproducing the template's own override recipe | Before: `numId=1 numLevel=0 numInherited=true` (style default). After: `numId=0 numLevel=0` | p29 shows "TÀI LIỆU THAM KHẢO" with no chapter prefix | Kept |
| R5 | Table header rows visually indistinguishable from data rows (no exemplar in manuscript-body to match against) | Scoped `set bold=true` on row-1 cells of all 9 tables only (29 cells total) | Before: no `bold` key on row-1 cells. After: `bold=true` on all row-1 cells, row 2+ untouched | p9, p13, p16, and 6 other table pages show a visually distinct bold header row | Kept |

All 5 iterations were single-pass successes (iteration count 1 of the allowed 3 per role/issue
class); no rollback was needed.
