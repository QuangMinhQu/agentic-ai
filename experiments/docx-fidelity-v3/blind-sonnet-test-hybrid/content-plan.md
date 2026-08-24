# Content plan

Content: `../clean-inputs/test-computer-vision/content.md`
Last updated: 2026-08-19

## Content outline

Preamble: none (file opens directly on an ATX heading).

```
H1  CƠ SỞ LÝ THUYẾT
  H2  Tầm quan trọng dữ liệu ảnh huấn luyện trong thị giác máy tính
  H2  Các thách thức phổ biến liên quan đến dữ liệu
      (1 GFM table: Thách thức / Biểu hiện điển hình / Phương pháp xử lý)
  H2  Các lĩnh vực ứng dụng chính
      (1 GFM table: Lĩnh vực / Bộ dữ liệu / Thách thức dữ liệu)
  H2  Các phương pháp sinh dữ liệu ảnh truyền thống
    H3  Thu thập dữ liệu ảnh thủ công
        (1 GFM table: Bộ dữ liệu / Quy mô ảnh / Số lớp / Loại chú thích)
    H3  Tăng cường dữ liệu ảnh
        (1 GFM table: Nhóm kỹ thuật / Ví dụ / Tiên nghiệm bất biến)
H1  ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI
  H2  Tối ưu hóa hiệu năng và trí tuệ nhân tạo trên thiết bị biên
      (3 GFM tables: quantization/distillation comparison, edge deployment tools, model benchmark)
  H2  Retrieval-Augmented Generation, quản lý tri thức và trách nhiệm AI
      (3 GFM tables: RAG variant comparison, AI risk levels, [one more comparison])
H1  TÀI LIỆU THAM KHẢO
      (13 literal "[N] Author…" reference paragraphs, not a Markdown list)
```

Verified counts (`grep -c '^|---'` on content.md): 9 GFM tables total, at lines 35, 61, 87, 110,
132, 150, 160, 182, 193. No fenced code, no blockquotes, no thematic breaks, no `![image]` or
`[text](url)` markdown links anywhere in the file (`grep` confirmed zero matches) — none of the
markdown-importer's known link/image degradations are triggered by this content.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| G1 Chapter 1 body | `# CƠ SỞ LÝ THUYẾT` … up to (not incl.) `# ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI` | H1→heading 1 (numbered), H2→heading 2, H3→heading 3, body→body-paragraph role, table→table role | 4 H2 subgroups, 2 nested H3 | Matches template's own `CƠ SỞ LÝ THUYẾT` H1 text verbatim — this heading is a **carry-over match**, not new content |
| G2 Chapter 2 body | `# ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI` … up to (not incl.) `# TÀI LIỆU THAM KHẢO` | Same as G1 | 2 H2 subgroups | New chapter title, not present in the pristine template; becomes the auto-numbered `CHƯƠNG 2.` |
| G3 References | `# TÀI LIỆU THAM KHẢO` heading + its 13 following paragraphs | Heading→unnumbered-H1 role (numbering-suppressed); paragraphs→reference-list role (see Exceptions) | none | Matches template's own `TÀI LIỆU THAM KHẢO` H1 text verbatim |

No front-matter/abstract group exists in the source: the content has no title/author block and no
`GIỚI THIỆU`/`KẾT LUẬN` text at all (see Source absences below).

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| G1 + G2 + G3 (single contiguous insertion) | `manuscript-body` managed zone | Section 2 | replace | Policy: "Supplied Markdown is the complete body after the preserved cover"; all three groups are inserted as one Markdown import immediately after the section-1 carrier `p[@paraId=49349C0D]`, replacing the removed old GIỚI THIỆU…TÀI LIỆU THAM KHẢO range |
| (cover) | preserved, not a group | Section 1 | none | Policy "Cover title surface" — no source content maps here; left byte-for-byte unchanged |
| (old stale front matter: TOC, abbreviation table, figure list) | `stale-front-matter` managed zone | Section 1 | remove | No source group maps here; policy requires wholesale removal, not replacement |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| G1, G2 | `style=Heading1/2/3` per level, no numPr override (inherits chapter/section auto-numbering from the style) | `style=Normal` + `align=justify, spaceBefore=4pt, lineSpacing=1.5x/auto, firstLineIndent=28.35pt, widowControl=false` (matches exemplar `p[@paraId=3B91656F]`) | none present in source | GFM pipe table → OfficeCLI markdown-importer grid table (single 4-weight borders, auto column width) + bold row-1 cells (scoped, in-vocabulary emphasis; no stronger exemplar exists — see template-profile.md §Known limitations #2) | n/a |
| G3 | `TÀI LIỆU THAM KHẢO`: `style=Heading1` + explicit `numPr(ilvl=0, numId=0)` override, reproducing the template's own `GIỚI THIỆU`/`KẾT LUẬN` pattern | n/a | n/a | n/a | `style=Normal` + `align=justify, spaceBefore=4pt, lineSpacing=1.5x/auto, widowControl=false`, **no** `firstLineIndent`, **no** auto-number `numId` (see Exceptions — deliberate non-reuse of the template's `List Paragraph`/`numId=9` reference exemplar) |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| `TÀI LIỆU THAM KHẢO` heading | Unnumbered H1 | `p[@paraId=7FA7A178]` (old exemplar, same text) | Template's own recipe for this exact heading is `Heading1` + `numPr(numId=0)`; reused verbatim, rehearsed in template-profile.md |
| 13 reference paragraphs (`[1] …` … `[13] …`) | Reference-list body text, no auto-number | `p[@paraId=3F0FE4AF]` (typed baseline only, NOT its `List Paragraph`/`numId=9` numbering mechanism) | Source references already carry literal `[N]` markers matching the body's own inline citation style (`[1]`…`[13]` appear throughout G1/G2 prose). Reapplying the template's auto-numbered list would render `1. [1] Krizhevsky…` — a visible double-numbering defect. Typed formatting (font/justify/spacing) is kept; the numbering mechanism is intentionally not reused. Recorded `SUPPORTED WITH REVIEW` in template-profile.md. |
| 9 GFM tables | Content table, header row bold | none in manuscript-body (see template-profile.md §Known limitations #2) | Markdown importer's default grid-table formatting (already 14pt TNR, matches body font) plus row-1 `bold=true` — a measured, in-vocabulary choice (bold is already used pervasively: headings, cover title), not an invented shading scheme |

## Unsupported components

None. Every top-level block in content.md (11 headings, ~52 body paragraphs, 13 references, 9
tables) is covered by G1/G2/G3 above; no images, links, lists, code, blockquotes, or equations
appear in the source, so no importer limitation is triggered and no component is rejected.

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| `GIỚI THIỆU` (introduction) heading/body | remove (implicit — `manuscript-body` zone operation is `replace`, and policy's expected post-build state explicitly lists "old introduction … absent") | none — not generated | Verified absent post-build by outline readback |
| `KẾT LUẬN` (conclusion) heading/body | remove (same zone/policy basis) | none — not generated | Verified absent post-build by outline readback |
| Old figure/caption (`Hình 1.1. Các bước xây dựng mô hình học máy`) | remove | none — content.md has no images | Verified absent: `query picture --json` = 0 matches post-build |
| Old 3 stale TOC/abbreviation/figure-list structures | remove (`stale-front-matter` zone) | none | Verified via field/bookmark/table re-query post-build |

No content is invented to fill these absences; "replace"/"remove" with no generated substitute is
the policy's own expected state, not a build decision made unilaterally here.

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| Reference paragraphs | Would-be default: template's `List Paragraph` + `numId=9` auto-number (`1.`, `2.`, …) | Plain justified body-style paragraph, no auto-number, literal `[N]` text kept exactly as supplied | Not a content rewrite — no character of the supplied reference text changes. Only the *paragraph-level numbering mechanism* choice differs from the closest template exemplar, to avoid a visible double-numbering defect. Recorded here and in template-profile.md; falls within the policy's "Apply a measured typed recipe from a matching template exemplar to identified imported target IDs" repair authority (formatting, not content). |
| GFM table header rows | Markdown importer default: no bold/emphasis distinction on row 1 | Row-1 cells set `bold=true` | Formatting-only, in-vocabulary (bold already used by every heading and the cover title in this template); no table exemplar exists to contradict it. Falls within the same scoped-formatting repair authority. |

## Coverage check

- G1 (Chapter 1, 4 H2 + 2 nested H3 + body + 4 tables) → manuscript-body, `replace`. Covered.
- G2 (Chapter 2, 2 H2 + body + 5 tables) → manuscript-body, `replace`. Covered.
- G3 (References heading + 13 paragraphs) → manuscript-body, `replace`, with the documented
  numbering exception. Covered.
- Cover (16 pristine paragraphs) → preserved, no source maps here, untouched. Covered (as
  preservation, not omission).
- Stale front matter (TOC/abbreviation table/figure list, 25 paragraphs + 1 table) → removed per
  policy, no source maps here. Covered (as policy-authorized removal, not omission).
- Every visible top-level Markdown block (11 headings, 52 body paragraphs, 13 references, 9
  tables — counts re-verified against the rehearsal build's `query paragraph`/`query table`
  results in template-profile.md) resolves to G1, G2, or G3. No orphan.
