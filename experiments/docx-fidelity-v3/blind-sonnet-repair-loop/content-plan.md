# Content plan

Content: `../clean-inputs/style-eseps/content.md`
Last updated: 2026-08-19

## Content outline

Preamble (before any heading): none — the file opens directly on H1.

```
H1  ESEP: Hệ thống AI có thể giải thích được để dự đoán sớm nguy cơ nhiễm khuẩn huyết   (title, VN)
    p  Trần Hoàng Long: ...            (author 1)
    p  Khoa Khoa học dữ liệu ...       (affiliation 1)
    p  Phạm Minh Anh: ...              (author 2)
    p  Khoa Khoa học dữ liệu ...       (affiliation 2)
    p  Vũ Khánh Linh: ...              (author 3)
    p  Khoa Khoa học dữ liệu ...       (affiliation 3)
    p  TS. Lê Thị Thu Hà: ...          (author 4)
    p  Khoa Khoa học dữ liệu ...       (affiliation 4)
H1  Tóm tắt
    p  (VN abstract body, 1 paragraph)
    p  Từ khoá: ...                    (keyword line)
H1  ESEP: An explainable AI system for early sepsis risk prediction   (title, EN — 2nd H1)
H1  Abstract
    p  (EN abstract body, 1 paragraph)
    p  Keywords: ...                   (keyword line)
H1  1. Giới thiệu
    p × 3
H1  2. Cơ sở lý thuyết
    H2 2.1. Các hướng tiếp cận trong dự đoán nhiễm khuẩn huyết
        p × 2
    H2 2.2. Hệ thống AI có thể giải thích được (Explainable AI – XAI)
        p × 1
    H2 2.3. Đề xuất mô hình ESEP
        p × 1
        list × 2 (bullet, unordered)
H1  3. Phương pháp nghiên cứu
    H2 3.1. Thiết kế nghiên cứu / 3.2 / 3.3 (contains one inline-code span) / 3.4 (1 intro p + 4 more body p) /
       3.5 (3 body p) / 3.6 (1 body p)         [each H2 → its body paragraphs, no lists/tables]
H1  4. Kết quả nghiên cứu
    H2 4.1. Môi trường thực nghiệm
        p × 1
    H2 4.2. Kết quả đánh giá mô hình
        p(caption, bracketed)  table (7×5)  p × 3
    H2 4.3. Phân tích tính giải thích được
        H3 4.3.1. Tham số quan trọng từ SHAP
            p × 1
        H3 4.3.2. Ví dụ dự đoán cá nhân
            (no body — heading only, confirmed empty in source; not an omission)
    H2 4.4. Kết quả và bàn luận
        p × 2
H1  5. Kết luận và khuyến nghị
    p × 2
H1  Tài liệu tham khảo
    p × 5   ("[N] Author...", reference-entry pattern)
H1  Phụ lục 1
    table (2×19 incl. header)
```

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| G1 front-matter | 1st H1 through the 4th affiliation paragraph | Title-block exception (title/author/affiliation exemplars) | — | template-profile.md role exemplars: title, author line, affiliation line |
| G2 abstract-VN | "Tóm tắt" H1 through the Từ khoá line | Front-matter H1 + abstract-italic body + keywords mixed-run | — | profile: H1 front-matter, abstract body (italic), keywords line |
| G3 abstract-EN | 2nd H1 (EN title) + "Abstract" H1 through the Keywords line | 2nd H1 = generic H1 outline role (request.md decision); "Abstract" H1 = front-matter H1; body/keywords same as G2 | — | profile: H1 front-matter/numbered rule; request.md decision on 2nd H1 |
| G4 main-manuscript | "1. Giới thiệu" through the end of "5. Kết luận và khuyến nghị" | H1/H2/H3 numbered headings + body paragraphs + 1 bullet list (2 items) + 1 inline-code run (3.3) + 1 caption+table (4.2) + 1 empty H3 (4.3.2) | 2.1–2.3, 3.1–3.6, 4.1–4.4 | profile: H1/H2/H3 numbered recipes, body paragraph, bullet list (numId=7 reuse), table caption, results table |
| G5 references | "Tài liệu tham khảo" H1 through the 5th reference entry | Front-matter H1 + reference-entry paragraphs | — | profile: H1 front-matter, reference-entry hanging-indent recipe |
| G6 appendix | "Phụ lục 1" H1 + its table | Numbered/appendix H1 + appendix table | — | profile: H1 numbered/appendix recipe (anomalous hangingIndent excluded), appendix table |

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| G1–G6 | `whole-manuscript` (`/body/p[@paraId=6C31C263]` → `/body/p[@paraId=7C080CD1]`) | 1 | replace | All body content is inside the single approved managed zone; policy explicitly transfers ownership of the entire body to this build |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| G1 | n/a (title/author/affiliation exemplars, not Heading1) | n/a | n/a | n/a | n/a |
| G2 | H1 front-matter recipe, **spaceBefore=24pt** (position-matched: directly follows title block, same position as the template's own "Tóm tắt") | abstract-italic exemplar | n/a | n/a | n/a |
| G3 | 2nd H1 = generic H1 recipe, no spaceBefore override (unnumbered, not position-matched to "Tóm tắt"); "Abstract" H1 = front-matter recipe, no spaceBefore override (position-matched to template's own "Abstract") | abstract-italic exemplar | n/a | n/a | n/a |
| G4 | H1/H2/H3 numbered recipes (H1: spaceBefore/After=10pt/10pt) | body-paragraph exemplar | bullet, numId=7 reuse | results-table exemplar (`tbl[1]` pattern) + caption | n/a |
| G5 | H1 front-matter recipe, no spaceBefore override (position-matched to template's own "Tài liệu tham khảo") | n/a | n/a | n/a | reference-entry exemplar |
| G6 | H1 numbered/appendix recipe (10pt/10pt), **without** the source's anomalous hangingIndent | n/a | n/a | appendix-table exemplar (`tbl[2]` pattern) | n/a |

H1 sub-role assignment rule (derived from template-profile.md's 8 observed H1 instances, all evidence-grounded, none invented): a heading whose text matches `^\d+\.\s` or `^Phụ lục\s` gets the **numbered** recipe (bold, justify, 13pt, spaceBefore=10pt, spaceAfter=10pt). Every other H1 gets the **front-matter** recipe (bold, justify, 13pt, spaceAfter=6pt from style default); it additionally gets spaceBefore=24pt only when it is positionally the first heading directly after the title block (i.e., "Tóm tắt"), matching the one template instance where that occurs.

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| G1 1st H1 | Manuscript title | `paraId 6C31C263` (Normal/center/bold/caps) | request.md: "Markdown's first H1 is treated as the centered manuscript title" |
| G1 author/affiliation pairs | Title-block exception | `paraId 4D9B0C48` (author), `5032FF8C` (affiliation) | request.md: "Author and affiliation lines are a title-block exception" |
| G3 2nd H1 (EN title) | Generic outline H1, **not** the template's own secondary-title convention | Generic H1 front-matter recipe | request.md: "subsequent H1/H2/H3 nodes retain outline roles" — explicit, so the template's unused secondary-title exemplar (`paraId 54458C98`, bold/caps/centered Normal) is deliberately not applied; recorded in template-profile.md Known Limitations #6 |
| G2 + G3 keyword lines ("Từ khoá:" / "Keywords:") | Mixed-run label+body line | `paraId 40092BD6` (Keywords: EN exemplar; VN line extrapolated — no VN exemplar exists) | profile role exemplar; VN extrapolation documented as a limitation, not a fabrication (same typed pattern, different label text) |
| G4 §2.3 two `- ` bullets | Bullet list | `numId=7` reuse, `paraId 0C59BD6B`/`69C45ED4` | profile: ListParagraph + reused numbering instance |
| G4 §3.3 inline code span `` `class_weight = "balanced"` `` | Inline code run | No template exemplar exists (template has no inline code anywhere) | Approved compatibility transform — see Approved transformations |
| G4 §4.2 bracketed caption line `[Bảng 1. ...]` | Table caption | `paraId 48ACB218` (italic, centered) | Structural/positional match to the template's own caption role — see Approved transformations |
| G4 §4.2 table | Results table (7 cols × 5 rows incl. header) | `/body/tbl[1]` | Exact column-count (7) and row-count (5) match to the exemplar's shape |
| G4 §4.3.2 heading with no body | Empty H3 subsection | `paraId 2CC055AB` (H3 recipe only, no body paragraph) | Source genuinely has no body text under this heading; inserting the heading with nothing after it is not an omission — omitting the **heading itself** would be |
| G6 table | Appendix table (2 cols × 19 rows incl. header) | `/body/tbl[2]` | Exact column-count (2) and header text ("Tên đặc trưng") match to the exemplar |

## Unsupported components

None. Every visible top-level block in content.md maps to a supported group/exception per template-profile.md's QUALIFIED component support matrix.

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| Table of contents | remove | None | template-policy.md: automatic — the whole-zone replace removes the old TOC/PAGEREF fields; no new TOC is generated |
| Figures/images/captions (6 template images + 5 "Hình" captions) | remove | None | template-policy.md: automatic — inside the replaced zone; content.md carries no figures, so none are regenerated |
| Separate cover page | remove | None | template-policy.md: confirmed by visual audit that the Markdown title/author content begins the manuscript directly, no separate cover |

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| §3.3 inline code | `` `class_weight = "balanced"` `` (Markdown backtick span, inline, within a body paragraph) | Same literal text `class_weight = "balanced"` (backtick delimiters dropped) rendered as a monospace-font run (Consolas, fallback Courier New) inside the body paragraph; no words added or removed | No template exemplar exists for inline code; this is the minimal content-preserving DOCX equivalent of Markdown inline code — text content is unchanged, only the typographic delimiter (backticks, which are Markdown syntax, not manuscript prose) is replaced by a font distinction. Recorded here per RULE.md #7 (component transform requires an explicit before/after record). |
| §4.2 caption line | `[Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình.]` (bracket-wrapped sentence on its own line, Markdown paragraph) | `Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình.` rendered as a centered italic caption paragraph (enclosing `[`/`]` dropped; the trailing period is source content and is kept) | The manuscript information is fully preserved verbatim; only the wrapping brackets (an evident authoring convention marking "format this as a caption", not literal manuscript punctuation) are dropped, and the paragraph is given the template's own caption typography instead of plain body-paragraph typography. This matches the template's real "Bảng 1. ..." caption paragraph (`paraId 48ACB218`), which carries no brackets. |

## Coverage check

All 18 top-level H1/H2/H3 headings, all title/author/affiliation lines, both abstract bodies, both keyword lines, every body paragraph, the one bullet list, the one inline-code span, the one bracketed caption, both Markdown tables, and all 5 reference entries are assigned to G1–G6 above with a named target exemplar. No block is left as an implicit body default, and no block is UNSUPPORTED. `Rewrite allowed: no` / `Omission allowed: no` / `Research allowed: no` per request.md are respected — the two Approved transformations above change typography/delimiters only, never wording, facts, or omit content.
