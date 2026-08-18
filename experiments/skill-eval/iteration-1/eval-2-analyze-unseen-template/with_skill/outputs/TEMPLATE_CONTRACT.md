# Template contract — style_format_template.docx

Generated from `style_format_template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 2 of 8 used styles contradicted by their own paragraphs |
| map required? | **True** | 67 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph, heading 2, heading 3 |

→ `DIRECT-FORMATTED`

## Styles the body uses

| style | declared (verbatim `officecli get`) |
|---|---|
| `List Paragraph` | basedOn=Normal font.ascii=Calibri font.ea=Calibri font.hAnsi=Calibri font.cs=Times size=11pt |
| `Normal` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Angsana size=12pt |
| `heading 1` | basedOn=Normal size=18pt |
| `heading 2` | basedOn=Normal font.asciiTheme=majorHAnsi font.hAnsiTheme=majorHAnsi font.eaTheme=majorEastAsia font.csTheme=majorBidi size=13pt |
| `heading 3` | basedOn=Normal font.ascii=Cambria font.hAnsi=Cambria font.cs=Times size=13pt bold=true |
| `toc 1` | basedOn=Normal |
| `toc 2` | basedOn=Normal |
| `toc 3` | basedOn=Normal |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Title` | 1 (Para×1) | n/a | cluster #12, 3 paragraphs (bold, centred, 13pt, no spaceBefore -- template keeps the title on Normal, not a Heading style): the first paragraph of the document is the paper's opening title line, e.g. 'AXKI: Hệ thống chấm điểm AI có thể giải thích được '. |
| `subtitle` | `Tpl Subtitle` | 1 (Para×1) | n/a | cluster #12 again (same bold/centred/13pt/no-spaceBefore record as the title line): the title's second paragraph -- this template wraps a long title across two Normal paragraphs instead of letting it soft-wrap inside one; a shorter future title may not need this second line, hence required=false. index=1, NOT 2: the filter's `index` counts the Nth match among blocks not already claimed by an earlier role, and title (listed above this role) already took the document's actual first Para block, so subtitle's own scan starts fresh at the next unclaimed Para; asking for index=2 here claimed the THIRD Para block in the document instead (an author-email line) and left the true second title line to fall through to body-text -- caught via the dry-run CLAIM log, not documented in role-map.md, see run_log.md. |
| `author-emails` | `Tpl Author` | 5 (Para×5) | n/a | cluster #9, 4 paragraphs (centred, 13pt, not bold/italic) + cluster #24, 1 paragraph with the same record apart from an explicit color=#000000 (not in compiled.geom/bool, so it does not change the style): 'Name: email' lines, e.g. 'Nguyễn Hồ Nhật Minh: 11247321@st.neu.edu.vn'. Pattern keys on '@' (with an optional leading run of digits so a %-class is present, required by the compiler for any pattern without a content corpus); verified unique in the round-trip corpus (5/5 hits, all on author lines). |
| `affiliation` | `Tpl Affiliation` | 5 (Para×5) | n/a | cluster #6, 5 real paragraphs + 1 empty (italic, centred, 13pt): department/affiliation lines, e.g. 'Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ,…'. Pattern keys on the literal institutional marker 'Đại học' (a Vietnamese-academic-convention word, not this paper's own invented content); verified unique in the round-trip corpus (5/5 hits, all affiliation lines). Disclosed limitation: this will not fire on a non-Vietnamese future content file, and no digit/footnote-style structural anchor (unlike role-map.md's own worked example, '^%d+%u') was measurable on this template's affiliation lines. |
| `abstract-vi` | `Tpl Abstract Vi` | 1 (Para×1) | n/a | cluster #13, 2 of 3 real paragraphs (justify, italic, spaceBefore=6pt): the first paragraph under the 'Tóm tắt' heading is the Vietnamese abstract body, e.g. 'Suy thận cấp là biến chứng nặng và phổ biến sau phẫu thuật, …'. index=1 within the section, not a bare section match, because 'Tóm tắt' also covers the keywords line and the repeated English title paragraph that follow it in this template -- see keywords-vi and the cluster #26 skip entry. |
| `abstract-en` | `Tpl Abstract En` | 1 (Para×1) | n/a | cluster #13 again (same justify/italic/spaceBefore=6pt record as abstract-vi): the first paragraph under the 'Abstract' heading, e.g. 'Acute Kidney Injury is a serious and popular postoperation complication...'. index=1 for the same reason as abstract-vi -- the section also contains the English keywords line. |
| `keywords-vi` | `Tpl Keywords Vi` | 1 (Para×1) | n/a | cluster #25, 1 paragraph (bold, justify, spaceBefore=12pt, spaceAfter=6pt): 'Từ khoá: AI có khả năng diễn giải (XAI), Dấu hiệu sinh tồn…'. Verified unique in the round-trip corpus (1/1 hit). |
| `keywords-en` | `Tpl Keywords En` | 1 (Para×1) | n/a | cluster #27, 1 paragraph (bold, justify, spaceBefore=12pt, no spaceAfter -- the one geometry difference from keywords-vi): 'Keywords: Acute Kidney Ijnjury, ...' (sic, template's own text). Verified unique in the round-trip corpus (1/1 hit). |
| `figure-caption` | `Tpl Figure Caption` | 5 (Para×5) | n/a | cluster #15, 3 paragraphs (italic, centred, spaceBefore=18pt) -- figure captions numbered 'Hình N.', e.g. 'Hình 1. Sơ đồ khái quát phương pháp AXKI: (0) Nhập vital sig…'. Confirmed these are typed digits, not Word SEQ fields (the round-trip keeps the literal '1'..'6', not '..'). Clusters #21/#33/#34/#35 (5 more paragraphs, same italic-centred treatment but carrying an extra rightIndent of 26pt/25.9pt that #15 lacks -- almost certainly drag-handle noise, not verified visually per invariants 8) are the same conceptual role; see skipped. Dry-run against the template's own round-trip claims only 5 of the document's 6 'Hình N.' captions: 'Hình 2. Quy trình tiền xử lý dữ liệu' (paraId=030B2F7B, also in cluster #15) is confirmed fused into the SAME paragraph as its image in this template -- the round-trip block's text starts with the image's alt text ('A diagram of a diagram AI-generated content may be incorrect...'), not 'Hình', so no start-anchored pattern can reach it. Verified via the CLAIM log, not assumed; it falls through to body-text at build time. |
| `table-caption` | `Tpl Table Caption` | 1 (Para×1) | n/a | cluster #29, 1 paragraph (italic, centred, size=13pt, NO spaceBefore -- distinct from figure-caption's spaceBefore=18pt, consistent with the convention of a table caption sitting directly above its table rather than below like a figure): 'Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình'. |
| `references` | `Tpl Reference` | 13 (Para×13) | n/a | cluster #5, 8 paragraphs + cluster #11, 4 paragraphs (identical once font.ea/colour, which are outside compiled.geom/bool, are dropped -- both hangingIndent=28.1pt, indent=28.1pt, spaceBefore/After=6pt, size=13pt): every paragraph under the 'Tài liệu tham khảo' heading is a numbered bracket citation, e.g. '[1] Kidney Disease: Improving Global Outcomes (KDIGO) Acute …'. Deliberately no index restriction -- unlike abstract-vi/en, every paragraph in this section should get the role. |
| `body-text` | `Tpl Body Text` | 37 (Para×37) | n/a | cluster #3, 20 paragraphs (justify, 13pt, spaceBefore/After=6pt, color=#000000) + clusters #10 (4 paragraphs) and #16 (2 paragraphs), identical once colour/bold.cs -- neither in compiled.geom/bool -- are dropped: the running prose of every section, e.g. 'Dựa trên tổng hợp lý thuyết và các nghiên cứu trước, nhóm đề…'. This is the fallback role (no pattern/section/index) and goes last. *(fallback)* |

No content corpus was supplied, so the `in real content` column is `n/a` and every selector here is **UNVERIFIED**: a dead selector and a legitimate shape selector are indistinguishable from the template alone.

## pandoc-emitted styles (step 1b)

```
legal font vocabulary, measured from the template:  Times New Roman, Calibri
pandoc emits             present?  declared fonts                           verdict
Default Paragraph Font   yes       -                                        clean
Heading 1 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Angs POISONED ascii=Times ea=Times hAnsi=Times cs=Angsana
Heading 2 Char           yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Heading 3 Char           yes       ascii=Cambria ea=Times hAnsi=Cambria cs= POISONED ascii=Cambria ea=Times hAnsi=Cambria cs=Times
Heading 4 Char           yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Hyperlink                yes       -                                        clean
Normal                   yes       ascii=Times ea=Times hAnsi=Times cs=Angs POISONED ascii=Times ea=Times hAnsi=Times cs=Angsana
Title                    yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Title Char               yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
heading 1                yes       -                                        clean
heading 2                yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
heading 3                yes       ascii=Cambria hAnsi=Cambria cs=Times     POISONED ascii=Cambria hAnsi=Cambria cs=Times
heading 4                yes       asciiTheme->Aptos Display=Aptos Display  POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display

POISONED: 10 style(s)
  Heading 1 Char [ascii=Times ea=Times hAnsi=Times cs=Angsana] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Heading 2 Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Heading 3 Char [ascii=Cambria ea=Times hAnsi=Cambria cs=Times] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Heading 4 Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Normal [ascii=Times ea=Times hAnsi=Times cs=Angsana] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Title [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  Title Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  heading 2 [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  heading 3 [ascii=Cambria hAnsi=Cambria cs=Times] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
  heading 4 [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- PREP must normalise these slots, or the font reaches every block pandoc puts on that style
THEME-UNRESOLVED: Heading 2 Char eaTheme->?, Heading 2 Char csTheme->?, Heading 4 Char eaTheme->?, Heading 4 Char csTheme->?, Title eaTheme->?, Title csTheme->?, Title Char eaTheme->?, Title Char csTheme->?, heading 2 eaTheme->?, heading 2 csTheme->?, heading 4 eaTheme->?, heading 4 csTheme->?
  the theme part declares no typeface for these slots; Word falls back at render time and this audit cannot see where.
```

## Round-trip census (step 3)

```
2c2,3
<   Normal: 83
---
>   BodyText: 50
>   FirstParagraph: 22
```

## Not verified by anything above

- layout: gates 1-10 are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
