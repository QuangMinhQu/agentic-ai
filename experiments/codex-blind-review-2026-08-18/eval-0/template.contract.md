# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 2 of 11 used styles contradicted by their own paragraphs |
| map required? | **True** | 8 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph |

→ `DIRECT-FORMATTED`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Bảng biểu - title` | basedOn=Normal italic=true align=center | not in the step-2 report |
| `List Paragraph` | basedOn=Normal font.ea=Arial align=both | not in the step-2 report |
| `Normal` | size=14pt | not in the step-2 report |
| `Normal_style` | basedOn=Normal align=both | not in the step-2 report |
| `heading 1` | basedOn=Normal bold=true align=center | not in the step-2 report |
| `heading 2` | basedOn=Normal bold=true align=both | not in the step-2 report |
| `heading 3` | basedOn=Normal bold=true italic=true align=both | not in the step-2 report |
| `table of figures` | basedOn=Normal | not in the step-2 report |
| `toc 1` | basedOn=Normal bold=true | truthful |
| `toc 2` | basedOn=Normal | truthful |
| `toc 3` | basedOn=Normal | not in the step-2 report |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `body-text` | `Tpl Body Text` | 28 (Para×28) | 85 (Para×85) | cluster #7, 2 đoạn 13pt-equivalent, căn đều, thụt đầu dòng 28.35pt và giãn dòng 1.5x; dùng làm hình học thân bài cho các Para chưa được vai trò cụ thể nhận *(fallback)* |

### Coverage

The template carries **7** clusters of direct formatting that hold real text. This map measures **2** of them into a role style; the remaining **5** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/codex-blind-review-2026-08-18/eval-0/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
restyle 'heading 1' -> numId=0 numLevel=0 (its declaration is contradicted by 3/4 numId, 4/4 numLevel)
cluster #4 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- align, bold, firstLineIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #5 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- align, bold, firstLineIndent, spaceBefore, widowControl. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #10 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- align, bold, firstLineIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #12 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- align, firstLineIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #13 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- align, firstLineIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #14 is skipped but differs from every role you wrote: 7 propert(ies) from the nearest (#7) -- align, bold, firstLineIndent, size, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
```

## Font audit (step 1b)

```
legal font vocabulary, measured from the template: Arial, Times New Roman
style                    present?  declared fonts                           verdict
Abstract                 yes       -                                        clean
Author                   yes       -                                        clean
Bibliography             yes       -                                        clean
Block Text               yes       -                                        clean
Body Text                yes       ea=Calibri                               POISONED ea=Calibri
Body Text Char           yes       ea=Calibri                               POISONED ea=Calibri
Default Paragraph Font   yes       -                                        clean
Heading 1 Char           yes       -                                        clean
Heading 2 Char           yes       -                                        clean
Heading 3 Char           yes       -                                        clean
Heading 4 Char           yes       -                                        clean
Heading 5 Char           yes       -                                        clean
Heading 6 Char           yes       -                                        clean
Heading 7 Char           yes       -                                        clean
Heading 8 Char           yes       -                                        clean
Heading 9 Char           yes       ascii=Arial hAnsi=Arial cs=Arial         clean
Hyperlink                yes       -                                        clean
Normal                   yes       -                                        clean
Subtitle                 yes       ascii=Arial hAnsi=Arial cs=Arial         clean
Subtitle Char            yes       ascii=Arial hAnsi=Arial cs=Arial         clean
TOC Heading              yes       asciiTheme->Cambria hAnsiTheme->Cambria  POISONED asciiTheme->Cambria=Cambria hAnsiTheme->Cambria=Cambria
Title                    yes       ascii=Arial hAnsi=Arial cs=Arial         clean
Title Char               yes       ascii=Arial hAnsi=Arial cs=Arial         clean
heading 1                yes       -                                        clean
heading 2                yes       -                                        clean
heading 3                yes       -                                        clean
heading 4                yes       -                                        clean
heading 5                yes       -                                        clean
heading 6                yes       -                                        clean
heading 7                yes       -                                        clean
heading 8                yes       -                                        clean
heading 9                yes       ascii=Arial hAnsi=Arial cs=Arial         clean
List Paragraph           yes       ea=Arial                                 clean
TableGrid                yes       asciiTheme->Calibri hAnsiTheme->Calibri  POISONED asciiTheme->Calibri=Calibri hAnsiTheme->Calibri=Calibri
Table Grid               yes       -                                        clean
Bảng biểu - title        yes       -                                        clean
Normal_style             yes       -                                        clean
table of figures         yes       -                                        clean
toc 1                    yes       -                                        clean
toc 2                    yes       -                                        clean
toc 3                    yes       -                                        clean

POISONED: 4 style(s)
  Body Text [ea=Calibri] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Body Text Char [ea=Calibri] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  TOC Heading [asciiTheme->Cambria=Cambria hAnsiTheme->Cambria=Cambria] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  TableGrid [asciiTheme->Calibri=Calibri hAnsiTheme->Calibri=Calibri] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
THEME-UNRESOLVED: TOC Heading eaTheme->?, TOC Heading csTheme->?, TableGrid eaTheme->?, TableGrid csTheme->?
  the theme part declares no typeface for these slots; Word falls back at render time and this audit cannot see where.
```

## Round-trip census (step 3)

```
2c2
<   Normal: 30
---
>   Body Text: 7
7a8
>   FirstParagraph: 2
9d9
<   Bảng biểu - title: 2
10a11,13
>   CaptionedFigure: 1
>   ImageCaption: 1
>   Bảng biểu - title: 1
```

## Not verified by anything above

- layout: the delivery gates are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
- mathematical formulas: the build writes real OMML, but officecli's TeX parser is not LaTeX -- it names each construct it drops in the build log, and nothing here has checked those lines for you.
