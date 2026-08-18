# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 2 of 8 used styles contradicted by their own paragraphs |
| map required? | **True** | 67 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph, heading 2, heading 3 |

→ `DIRECT-FORMATTED`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `List Paragraph` | basedOn=Normal font.ascii=Calibri font.ea=Calibri font.hAnsi=Calibri font.cs=Times size=11pt | **size=11pt but 2/2 paragraphs say otherwise** |
| `Normal` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Angsana size=12pt | not in the step-2 report |
| `heading 1` | basedOn=Normal size=18pt | **size=18pt but 9/11 paragraphs say otherwise** |
| `heading 2` | basedOn=Normal font.asciiTheme=majorHAnsi font.hAnsiTheme=majorHAnsi font.eaTheme=majorEastAsia font.csTheme=majorBidi size=13pt | truthful |
| `heading 3` | basedOn=Normal font.ascii=Cambria font.hAnsi=Cambria font.cs=Times size=13pt bold=true | truthful |
| `toc 1` | basedOn=Normal | truthful |
| `toc 2` | basedOn=Normal | truthful |
| `toc 3` | basedOn=Normal | truthful |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Title` | 1 (Header×1) | 1 (Header×1) | cluster #12, 3 paragraphs, bold+caps+centered 13pt -- 'AXKI: Hệ thống chấm điểm AI...'. The template's title is NOT a heading (absent from its own outline), so the first level-1 header is demoted to a paragraph to keep it out of the TOC and the section numbering, matching the template. |
| `titleEn` | `Tpl Title En` | 1 (Header×1) | 1 (Header×1) | cluster #27, 1 paragraph, bold+caps+centered 13pt with spaceBefore 18pt -- 'AXKI: An explainable AI scoring system'. Once role 'title' has claimed the first level-1 header, index 2 in the remaining Header/level-1 pool is the next one in document order, which content.md places right before its 'Abstract' heading, mirroring the template's second direct-formatted title line. |
| `author` | `Tpl Author` | 5 (Para×5) | 4 (Para×4) | clusters #9 (4 paragraphs) and #25 (1 paragraph), centered 13pt -- 'Nguyễn Hồ Nhật Minh: 11247321@st.neu.edu.vn'. Matched structurally on the shape 'label: email@domain', not on any name. |
| `affiliation1` | `Tpl Affiliation` | 1 (Para×1) | 1 (Para×1) | cluster #6, 6 paragraphs, italic centered 13pt -- 'Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công nghệ, ...'. Affiliation lines carry no colon (author lines do, 'Name: email'), so the shape selector is 'no colon anywhere in the paragraph'. Split into affiliation1..4, each index=1 against its own progressively-reduced pool, to stay bounded to the front matter -- an unbounded single role would eventually re-claim a colon-less body paragraph deep in the document. |
| `affiliation2` | `Tpl Affiliation` | 1 (Para×1) | 1 (Para×1) | cluster #6, same shape as affiliation1 -- 'index' is Nth among blocks this role would claim and no earlier role has taken, so index 1 here means the next colon-less paragraph after affiliation1 has already claimed the first one. |
| `affiliation3` | `Tpl Affiliation` | 1 (Para×1) | 1 (Para×1) | cluster #6, same shape as affiliation1 -- index 1 against the pool already reduced by affiliation1 and affiliation2's claims picks the third occurrence in document order. |
| `affiliation4` | `Tpl Affiliation` | 1 (Para×1) | 1 (Para×1) | cluster #6, same shape as affiliation1 -- index 1 against the pool already reduced by affiliation1-3's claims picks the fourth occurrence in document order. |
| `keywordsVi` | `Tpl Keywords` | 1 (Para×1) | 1 (Para×1) | cluster #34, 1 paragraph, bold spaceBefore 12pt -- 'Từ khoá: AI có khả năng diễn giải (XAI), ...'. Both the template and content.md open this line with the same label convention, so it is a structural landmark, not a copied sentence. |
| `keywordsEn` | `Tpl Keywords En` | 1 (Para×1) | 1 (Para×1) | cluster #33, 1 paragraph, bold spaceBefore 12pt -- 'Keywords: Acute Kidney Injury, ...'. Same label-convention reasoning as keywordsVi. |
| `figureCaption` | `Tpl Figure Caption` | 0 (nothing) | 4 (Para×4) | cluster #13 (plus #15/#28/#29, continuation lines), italic centered 13pt spaceBefore 18pt -- 'Hình 1. Sơ đồ khái quát phương pháp AXKI...'. content.md has no real Word figures, only bracketed caption lines like '[Hình 1. ...]', so the selector keys on that bracket+digit shape. |
| `tableCaption` | `Tpl Table Caption` | 0 (nothing) | 1 (Para×1) | cluster #23 (plus #24, a continuation line), italic centered 13pt -- 'Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình'. content.md wraps its table caption the same bracketed way as the figure captions. |
| `reference` | `Tpl Reference` | 13 (Para×13) | 5 (Para×5) | cluster #5 (8 paragraphs) and #11 (4 paragraphs, same shape), hangingIndent 28.1pt, indent 28.1pt, size 13pt -- '[1] Kidney Disease: Improving Global Outcomes...'. 'section' is exempt from the sample-text rule; both the template and content.md use the same section heading text 'Tài liệu tham khảo'. |
| `body` | `Tpl Body` | 73 (Para×73) | 38 (Para×38) | cluster #3, 20 paragraphs (the largest non-table body cluster) -- justified, spaceBefore/spaceAfter 6pt, size 13pt. Fallback role, listed last with no pattern/section/index, catching every remaining paragraph (abstract text, section bodies, list items) that no earlier, more specific role claimed. *(fallback)* |

**The `in the template` column does not judge `title`, `titleEn`, `affiliation1`, `affiliation2`, `affiliation3`, `affiliation4`, `keywordsVi`, `keywordsEn`, `figureCaption`, `tableCaption`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **21** clusters of direct formatting that hold real text. This map measures **14** of them into a role style; the remaining **7** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/test-haiku/e2e/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
restyle 'heading 1' -> align=justify bold=True size=13pt (its declaration is contradicted by 8/11 align, 9/11 bold, 9/11 size)
restyle 'heading 2' -> align=justify bold=True italic=True (its declaration is contradicted by 11/14 align, 14/14 bold, 11/14 italic)
restyle 'heading 3' -> align=justify italic=True (its declaration is contradicted by 2/2 align, 2/2 italic)
restyle 'List Paragraph' -> align=justify size=13pt (its declaration is contradicted by 2/2 align, 2/2 size)
```

## Font audit (step 1b)

```
legal font vocabulary, measured from the template: Calibri, Times New Roman
style                    present?  declared fonts                           verdict
Default Paragraph Font   yes       -                                        clean
Heading 1 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Angs POISONED ascii=Times ea=Times hAnsi=Times cs=Angsana
Heading 2 Char           yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Heading 3 Char           yes       ascii=Cambria ea=Times hAnsi=Cambria cs= POISONED ascii=Cambria ea=Times hAnsi=Cambria cs=Times
Heading 4 Char           yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Hyperlink                yes       -                                        clean
Normal                   yes       ascii=Times ea=Times hAnsi=Times cs=Angs POISONED ascii=Times ea=Times hAnsi=Times cs=Angsana
Title                    yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
Title Char               yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
heading 1                yes       -                                        clean
heading 2                yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
heading 3                yes       ascii=Cambria hAnsi=Cambria cs=Times     POISONED ascii=Cambria hAnsi=Cambria cs=Times
heading 4                yes       asciiTheme->Aptos Display hAnsiTheme->Ap POISONED asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display
List Paragraph           yes       ascii=Calibri ea=Calibri hAnsi=Calibri c POISONED cs=Times
Table Grid               yes       -                                        clean
toc 1                    yes       -                                        clean
toc 2                    yes       -                                        clean
toc 3                    yes       -                                        clean

POISONED: 11 style(s)
  Heading 1 Char [ascii=Times ea=Times hAnsi=Times cs=Angsana] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Heading 2 Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Heading 3 Char [ascii=Cambria ea=Times hAnsi=Cambria cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Heading 4 Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Normal [ascii=Times ea=Times hAnsi=Times cs=Angsana] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Title [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Title Char [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 2 [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 3 [ascii=Cambria hAnsi=Cambria cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 4 [asciiTheme->Aptos Display=Aptos Display hAnsiTheme->Aptos Display=Aptos Display] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  List Paragraph [cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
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

- layout: the delivery gates are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
- mathematical formulas: the build cannot write OMML at all. A template whose documents carry equations needs a different tool for those.
