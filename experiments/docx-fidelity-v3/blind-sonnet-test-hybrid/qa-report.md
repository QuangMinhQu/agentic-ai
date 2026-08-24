# QA report

Output: `../output/test-computer-vision-hybrid.docx`
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS | `sha256sum` on template.docx and content.md, checked at start of the run and again after delivery (both identical: `3f758c8d…` / `ac9c13ba…`); `content-plan.md` §Coverage check | Correct inputs used throughout; both originals byte-identical before/after; every top-level Markdown block (11 headings, 52 body paragraphs, 13 references, 9 tables) traced to a group with no orphan; no sentinel/placeholder text anywhere in the delivered file |
| 1 Preconditions | PASS | `template-profile.md` (QUALIFIED both managed zones, OfficeCLI 1.0.144); `template-policy.md` (APPROVED, hash-matched template identity); `content-plan.md` maps every group/absence to the policy | `mutation-authority-execution.md`'s 4 preconditions for `hybrid-scaffold` all satisfied before the first mutation; anchors resolved uniquely (`query` 1-match checks recorded in template-profile.md); no untested raw XML operation used anywhere in the build (only 2 bounded, read-only `raw` inspections during analysis) |
| 2 Execution integrity | PASS | `run-log.md` steps 1–19 | Output is a copy of the template (step 1, hash-verified before mutation); every action matches `build-plan.md`'s 11 planned phases exactly, in order; 0 deviations recorded; no rollback needed; every batch's `success:true` captured |
| 3 Schema/issues | PASS | `officecli validate` (run-log.md step 14, re-confirmed independently after resuming this session — "Validation passed: no errors found."); `officecli view … issues --json` (run-log.md step 16) | 0 schema/critical issues. 29 lint notices, all three pre-identified/accepted classes: 3 pre-existing `/styles` duplicate-name warnings (inherited from the pristine template, outside any managed zone), 13 "empty paragraph" notices on the preserved cover's own spacer paragraphs (never touched — preservation, not a defect), 13 "missing first-line indent" heuristic flags on the 13 reference paragraphs (the documented, deliberate reference-list formatting decision in content-plan.md — see Gate 6). No new/unexplained issue class. |
| 4 Structural policy conformance | PASS | `run-log.md` §Policy-owned actions table; independent re-query in this session (`query section/header/footer/field/picture --json`, raw bookmark scan) | Both section geometries, all header/footer references, `/styles` and `/numbering` byte-for-byte unchanged (re-verified this session: section 1 = 21x29.7cm/lowerRoman/titlePage, section 2 = 21x29.7cm/oddPage/titlePage, both header/footer ref sets identical to template-profile.md's pristine record). Policy-owned removals conformed: fields 17→2 (only the 2 preserved header PAGE fields remain), bookmarks 12→0, table 1→0 (glossary) then 9 new (content tables), pictures 1→0. No unexpected blank page (contact sheet + 9 full-size pages reviewed, see Gate 7). |
| 5 Semantic structure | PASS | `view outline` (run-log.md step 7); `query paragraph --json` categorization (step 8) | Outline shows exactly the planned tree: `CHƯƠNG 1. CƠ SỞ LÝ THUYẾT` (4 H2 + 2 nested H3) → `CHƯƠNG 2. ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI` (2 H2) → `TÀI LIỆU THAM KHẢO` (unnumbered). Text order matches content.md's own top-to-bottom order (spot-checked: first body paragraph is the `Thị giác máy tính…` opening sentence; last reference is `[13] Zylos Research…`). Group boundaries match content-plan.md's G1/G2/G3. All 9 tables land inside their originating H2/H3 section (spot-checked table 3, 4-col, inside "Các lĩnh vực ứng dụng chính"; table on p20, 3-col, inside "Tối ưu hóa hiệu năng…"). |
| 6 Formatting readback | PASS | `fidelity-delta.md` full ledger; independent re-`get` this session on 5 representative targets (`7A7499D0`, `7A749B5C`, `7A7499D4`, `7A749B5E`, and table cells `tbl[1]/tr[1]/tc[1]` + `tbl[3]/tr[1]/tc[1]`) | All 5 previously-identified role deltas (heading size, body-paragraph formatting, reference-paragraph formatting, `TÀI LIỆU THAM KHẢO` numbering, table header bold) are confirmed **still present and correct** on disk after the session interruption — re-verified independently, not assumed from the prior ledger. Representative repeated-body sampling: 3 additional body paragraphs and 1 additional reference paragraph spot-checked via render (Gate 7) show the same typed pattern. No delta remains open. |
| 7 Visual audit | PASS | `officecli view … screenshot` — contact sheet (`render/output-contact.png`, 1600x4468, all 30 pages) plus 9 full-size pages (`p1, p2, p3, p13, p16, p20, p28, p29, p30`) — all read back with the Read tool and judged directly, role by role, against the recorded exemplars; 2 pristine-template pages (`render/template-p1.png`, `render/template-p2.png`) rendered fresh this session as a direct pixel-level cross-check | See "Visual audit detail" below for the role-by-role judgment. No clipping, no unexpected blank page, no orphan/widow break observed in any sampled page or the full contact sheet. Every repaired role (headings, body text, references, table headers, numbering suppression) has a rendered specimen reviewed with the Read tool, not inferred from readback alone. |
| 8 Delivery claim | QA VERIFIED | Gates 0–7 above | See Delivery claim below |

## Visual audit detail (role by role, against the recorded exemplar)

- **Cover** (`render/output-p1.png` vs `render/template-p1.png`, both rendered fresh this session): pixel-identical layout — `BÁO CÁO CHUYÊN ĐỀ` and the report title, same position, same bold/centered formatting, same surrounding whitespace. PRESERVED role MATCHED against the actual pristine template render (not merely internal rehearsal consistency).
- **Stale-front-matter removal** (`render/output-p2.png` vs `render/template-p2.png`): the pristine template's own page 2 is the `MỤC LỤC` (TOC) page; the output's page 2 is blank (just the roman-numeral "ii" folio, part of the preserved cover section's trailing spacer paragraphs). Confirms the removal is complete and produces no orphaned TOC fragment — not accidental data loss, the policy's own expected post-state.
- **H1 numbered chapter heading** (`render/output-p3.png`, `render/output-p13.png`): `CHƯƠNG 1. CƠ SỞ LÝ THUYẾT` and `CHƯƠNG 2. ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI` both render bold, centered, correctly auto-numbered, visually identical scale to the cover title and to the rehearsal's own p3/p13 — MATCHED.
- **H1 unnumbered heading** (`render/output-p29.png`): `TÀI LIỆU THAM KHẢO` renders with no `CHƯƠNG` prefix — MATCHED.
- **H2/H3 sub-headings** (`render/output-p3.png` "1.1.", `render/output-p13.png` "2.1."): bold, correctly numbered, justified — MATCHED.
- **Body paragraphs** (`render/output-p3.png`, `p13.png`, `p20.png`, `p28.png`): justified, first-line indented, 1.5x line spacing, consistent with the `3B91656F` exemplar across 4 independently sampled pages spanning both chapters — MATCHED.
- **Tables** (`render/output-p13.png` 4-col, `render/output-p16.png` 3-col, `render/output-p20.png` 3-col): visible single-line grid borders, bold header row distinct from data rows, auto-fit column widths within the section's margins, no cell-content clipping or overflow across the 3 independently sampled table pages (spanning 3-col and 4-col shapes) — MATCHED against the accepted non-fabricated baseline (see template-profile.md Known limitations #2).
- **References** (`render/output-p29.png`, `render/output-p30.png`): 13 entries `[1]`…`[13]`, each starting cleanly on its own literal bracket marker, no auto-number prefix, justified body text, no orphaned single-line entries at a page break — MATCHED.
- **Section transition / page numbering**: roman numerals ("ii") in section 1, arabic ("3", "13", "20", "28"…) in section 2, correct restart at the section boundary, no visible header on section 2's own first page (pre-existing `titlePage=true` template behavior, confirmed unchanged) — MATCHED.
- **Contact sheet** (`render/output-contact.png`, all 30 pages at reduced scale): no visibly blank page other than the expected p2 trailer, no runaway table split across many pages, no visibly wrong font/size jump anywhere in the document — consistent with the full-size spot checks above.

## Delivery claim

`QA VERIFIED`

Gates 0–7 all pass with recorded evidence, including actual visual review of 9 full-size pages plus
a full-document contact sheet, judged role by role against the template's own exemplars (and, for
the cover and front-matter-removal roles, against a freshly rendered pristine-template page, not
only the rehearsal copy). This is representative formatting/readback assurance per the delivery
rule, not exhaustive proof — `FORMALLY VERIFIED` was not attempted and is not claimed (no V2/exhaustive
comparison bridge was run).

## Limits and transformations

- Reference-list paragraphs deliberately do not reuse the template's `List Paragraph`/`numId=9`
  auto-numbering (would double-number the literal `[N]` markers already in the source text). Typed
  formatting (font/justify/spacing) is kept; only the numbering mechanism differs. Documented in
  `content-plan.md` §Approved transformations and `template-profile.md`.
- The 9 content tables have no manuscript-body exemplar in this template (the only template table is
  a borderless glossary in the deleted stale-front-matter zone). The recipe used — the markdown
  importer's default grid borders plus a bold header row — is the safest non-fabricated choice
  available; documented in `template-profile.md` §Known limitations.
- `officecli view … stats --page-count` is unavailable in this Linux/no-Word environment; page count
  (30) was confirmed empirically by incrementing `--page N` until content stopped changing.
- Field cache staleness in preserved headers ("v"/"51" cached PAGE-field text) is inherited from the
  pristine template and out of scope (headers are a preserved region, never touched).

## Policy conformance

| Managed action | Required post-state | Observed post-state | Status |
|---|---|---|---|
| Remove stale TOC/PAGEREF fields | No stale body PAGEREF/TOC entries remain | `query field --json` = 2 matches, both preserved header PAGE fields | Conformed |
| Remove heading bookmarks (in-scope) | No old heading bookmark targets remain | Raw `w:bookmarkStart` scan = 0 (was 12 in the pristine template, all traced to inside the two managed zones in template-profile.md) | Conformed |
| Remove abbreviation table/list of figures | No old table/list absent | `query table --json` at the pre-insertion checkpoint = 0 (before the 9 new content tables were added) | Conformed |
| Remove old figure/image/caption | No old inline image/caption remains | `query picture --json` = 0 | Conformed |
| Preserve cover/front title | Existing cover remains, no new cover content invented | Byte-identical readback + pixel-identical render vs. the pristine template's own page 1 | Conformed |
| Replace manuscript-body with supplied Markdown | Supplied Markdown is the complete body after the cover; old intro/chapter-placeholders/conclusion/references/image/tables absent | `view outline` shows exactly the 2 new chapters + references, none of the old GIỚI THIỆU/KẾT LUẬN/old-reference content; text order matches content.md | Conformed |
| Preserve section geometry/headers/footers/theme/numbering | Two physical sections, unchanged geometry/break type/page numbering/section properties; same header/footer references | `query section/header/footer --json` identical to the pristine record in `template-profile.md` | Conformed |

## Fidelity deltas and repair loop

Ledger: `fidelity-delta.md`

| Role/issue | Initial delta | Repair iterations | Final typed/visual state | Result |
|---|---|---:|---|---|
| Heading font size | Explicit run-level 18/16/15pt override vs. 14pt exemplar | 1 | `size=14pt` on all 11 headings, matches exemplar | ACCEPTED |
| Body-paragraph formatting | Plain `Normal`, zero paragraph formatting | 1 | justify/4pt/1.5x/28.35pt/no-widow on all 52, matches exemplar | ACCEPTED |
| Reference-paragraph formatting + numbering | Plain `Normal`; template's numbered-list exemplar would double-number | 1 | justify/4pt/1.5x, no indent, no auto-number — documented adaptation | ACCEPTED (SUPPORTED WITH REVIEW) |
| `TÀI LIỆU THAM KHẢO` numbering suppression | Would inherit `CHƯƠNG 3.` from the style default | 1 | `numId=0 numLevel=0`, no prefix | ACCEPTED |
| Table header-row emphasis | No exemplar; importer default has no header/data visual distinction | 1 | Bold row-1 cells, in-vocabulary choice | ACCEPTED (SUPPORTED WITH REVIEW, no stronger baseline exists) |

All 5 deltas resolved in their first iteration (well within the policy's 3-iteration cap); none
required rollback; none remain open.

## Output facts

- Pages/sections: 30 pages across 2 physical sections (section 1 = cover, pages i–ii; section 2 =
  manuscript body, pages 1–28 arabic)
- Visual review status: reviewed — contact sheet (all 30 pages) + 9 full-size pages + 2 fresh
  pristine-template comparison pages, all read with the Read tool this session
- Original template unchanged: yes (SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`, verified before and after the full run)
- Original content unchanged: yes (SHA-256 `ac9c13ba22c1ca54289bf413ef836d3cf03b0b9e314060befa874712eb201c29`, verified before and after the full run)
