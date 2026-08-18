# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **True** | 0 of 11 used styles contradicted by their own paragraphs |
| map required? | **True** | 8 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph |

→ `TRUTHFUL+ROLES`

## Styles the body uses

| style | declared (verbatim `officecli get`) |
|---|---|
| `Bảng biểu - title` | basedOn=Normal italic=true align=center |
| `List Paragraph` | basedOn=Normal font.ea=Arial align=both |
| `Normal` | size=14pt |
| `Normal_style` | basedOn=Normal align=both |
| `heading 1` | basedOn=Normal bold=true align=center |
| `heading 2` | basedOn=Normal bold=true align=both |
| `heading 3` | basedOn=Normal bold=true italic=true align=both |
| `table of figures` | basedOn=Normal |
| `toc 1` | basedOn=Normal bold=true |
| `toc 2` | basedOn=Normal |
| `toc 3` | basedOn=Normal |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `main_title` | `MainTitle` | 1 (Para×1) | n/a | cluster #9: first body paragraph, 15pt bold centered - document title |
| `body` | `Body` | 27 (Para×27) | n/a | cluster #8: body paragraphs with indent and 1.5x spacing (fallback for all remaining) *(fallback)* |

No content corpus was supplied, so the `in real content` column is `n/a` and every selector here is **UNVERIFIED**: a dead selector and a legitimate shape selector are indistinguishable from the template alone.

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
- mathematical formulas: the build cannot write OMML at all. A template whose documents carry equations needs a different tool for those.
