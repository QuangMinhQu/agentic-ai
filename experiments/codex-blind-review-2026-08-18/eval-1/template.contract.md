# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 2 of 3 used styles contradicted by their own paragraphs |
| map required? | **True** | 169 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: heading 1, heading 2 |

→ `DIRECT-FORMATTED`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Normal` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times size=10pt align=both | not in the step-2 report |
| `heading 1` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times bold=true | not in the step-2 report |
| `heading 2` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times bold=true italic=true | not in the step-2 report |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Chapter Title` | 1 (Header×1) | 1 (Header×1) | cluster #43, 1 tiêu đề chương 16pt đậm với khoảng cách sau 18.6pt |
| `authors` | `Tpl Authors` | 1 (Para×1) | 1 (Para×1) | cluster #41, 1 dòng tên tác giả đậm với khoảng cách sau 11.4pt |
| `affiliation` | `Tpl Affiliation` | 6 (Para×6) | 4 (Para×4) | cluster #13, 3 dòng cơ quan 8.5pt với lề trái 12.4pt; content có bốn dòng bắt đầu bằng chỉ số |
| `chapter-note` | `Tpl Chapter Note` | 1 (Para×1) | 1 (Para×1) | cluster #54, 1 chapter note 8.5pt với khoảng cách sau 11.7pt; content có đoạn đề tặng ngay sau các affiliation |
| `motto` | `Tpl Motto` | 1 (Para×1) | 1 (Para×1) | cluster #50, 1 motto 8.5pt căn phải, lề trái 13.4pt và cách sau 25.6pt |
| `abstract` | `Tpl Abstract` | 2 (Para×2) | 1 (Para×1) | cluster #77, 1 đoạn Abstract có nhãn đậm và khoảng cách sau 24.1pt |
| `keywords` | `Tpl Keywords` | 2 (Para×2) | 1 (Para×1) | cluster #73, 1 đoạn Keywords đậm với khoảng cách sau 20.15pt |
| `reference` | `Tpl Reference` | 29 (Para×29) | 13 (Para×13) | cluster #1, 17 tài liệu tham khảo 8.5pt với hanging indent 17.65pt |
| `table-caption` | `Tpl Caption` | 1 (Para×1) | 1 (Para×1) | cluster #6, 6 caption 8.5pt đậm; content có caption Table 1 |
| `computer-code` | `Tpl Computer Code` | 0 (nothing) | 1 (CodeBlock×1) | cluster #42, 1 đoạn source code với hình học khối code riêng; font được compiler miễn theo invariant không đưa font vào role |
| `important` | `Tpl Important` | 1 (Para×1) | 1 (Para×1) | cluster #56, 1 đoạn Important đậm, nền xám và thụt lề 24pt |
| `definition` | `Tpl Definition` | 1 (Para×1) | 1 (Para×1) | cluster #82, 1 đoạn Definition đậm với khoảng cách sau 5.65pt |
| `example` | `Tpl Example` | 1 (Para×1) | 1 (Para×1) | cluster #87, 1 đoạn Example đậm với khoảng cách sau 6.2pt |
| `question` | `Tpl Warning` | 1 (Para×1) | 0 (nothing) | cluster #90, 1 đoạn Question đậm với khoảng cách sau 7.05pt; dùng chung style với cluster #93 Warning (7pt) vì chênh lệch 0.05pt dưới một twip và trường này vắng trong content |
| `warning` | `Tpl Warning` | 1 (Para×1) | 1 (Para×1) | cluster #93, 1 đoạn Warning đậm với khoảng cách sau 7pt |
| `appendix-subheading-1` | `Tpl Appendix Subheading` | 0 (nothing) | 1 (Header×1) | cluster #2, 13 đoạn nhãn đậm; dùng hình học đậm tối thiểu cho heading cấp 3 thứ nhất vì template không định nghĩa Heading3 |
| `appendix-subheading-2` | `Tpl Appendix Subheading` | 0 (nothing) | 1 (Header×1) | cluster #2, 13 đoạn nhãn đậm; dùng cùng hình học cho heading cấp 3 thứ hai nếu có |
| `body-text` | `Tpl Body Text` | 81 (Para×81) | 32 (Para×32) | cluster #7, 6 đoạn thân bài với hình học lề phải 2.1pt; vai trò fallback cho Para chưa được vai trò cụ thể nhận *(fallback)* |

**The `in the template` column does not judge `title`, `authors`, `chapter-note`, `motto`, `computer-code`, `appendix-subheading-1`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **70** clusters of direct formatting that hold real text. This map measures **18** of them into a role style; the remaining **52** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/codex-blind-review-2026-08-18/eval-1/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
cluster #41 declares indent=-0.25pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #54 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #77 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #73 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #6 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #82 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #87 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #90 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #2 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #7 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
restyle 'heading 1' -> hangingIndent=9.35pt indent=8.65pt numLevel=0 (its declaration is contradicted by 3/4 hangingIndent, 3/4 indent, 4/4 numLevel)
restyle 'heading 2' -> hangingIndent=18.35pt indent=17.65pt (its declaration is contradicted by 5/5 hangingIndent, 5/5 indent)
role 'question' selector '^Question%s' answers the TEMPLATE (1 block(s)) and real content never (0). The map bridges FUTURE content to the template; a selector copied out of the template matches nothing else. This role is `required: false`, so it is not a REJECT -- but confirm the content really lacks the section rather than the selector missing it, and say which in the report.
    -> if the selector is wrong: key on structural shape, or use `section:`.
cluster #4 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #8 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#2) -- hangingIndent, indent, italic. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #14 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#2) -- hangingIndent, indent, italic. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #15 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#2) -- hangingIndent, indent, italic, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #16 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#2) -- rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #17 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#2) -- rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #18 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #24 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#2) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #25 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#2) -- rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #27 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- firstLineIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #28 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #29 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- firstLineIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #35 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#41) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #51 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #52 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #53 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#2) -- hangingIndent, indent, italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #55 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#2) -- indent, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #57 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #58 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #59 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #60 is skipped but differs from every role you wrote: 9 propert(ies) from the nearest (#2) -- indent, pbdr.bottom, pbdr.left, pbdr.right, pbdr.top. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #61 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #62 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #63 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#2) -- indent, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #64 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #65 is skipped but differs from every role you wrote: 9 propert(ies) from the nearest (#2) -- indent, pbdr.bottom, pbdr.left, pbdr.right, pbdr.top. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #66 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #67 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #69 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#2) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #71 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #72 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #74 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #75 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #76 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#2) -- rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #79 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #80 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#2) -- hangingIndent, indent, italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #81 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #83 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#2) -- italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #88 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #92 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
```

## Font audit (step 1b)

```
legal font vocabulary, measured from the template: Arial, Calibri, Cambria Math, Courier New, Segoe UI Symbol, Times New Roman
style                    present?  declared fonts                           verdict
Default Paragraph Font   yes       -                                        clean
Heading 1 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
Heading 2 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
Normal                   yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
heading 1                yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
heading 2                yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
TableGrid                yes       -                                        clean

POISONED: 5 style(s)
  Heading 1 Char [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Heading 2 Char [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Normal [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 1 [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 2 [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
```

## Round-trip census (step 3)

```
2c2,5
<   Normal: 170
---
>   BodyText: 88
>   FirstParagraph: 27
>   Normal: 21
>   BlockText: 14
4a8
>   Compact: 2
```

## Not verified by anything above

- layout: the delivery gates are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
- mathematical formulas: the build writes real OMML, but officecli's TeX parser is not LaTeX -- it names each construct it drops in the build log, and nothing here has checked those lines for you.
