# Template contract — test_format_template.docx

Generated from `test_format_template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **True** | 0 of 11 used styles contradicted by their own paragraphs |
| map required? | **True** | 8 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph |

→ `TRUTHFUL+ROLES`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Bảng biểu - title` | basedOn=Normal italic=true align=center | truthful |
| `List Paragraph` | basedOn=Normal font.ea=Arial align=both | truthful |
| `Normal` | size=14pt | not in the step-2 report |
| `Normal_style` | basedOn=Normal align=both | truthful |
| `heading 1` | basedOn=Normal bold=true align=center | truthful |
| `heading 2` | basedOn=Normal bold=true align=both | truthful |
| `heading 3` | basedOn=Normal bold=true italic=true align=both | not in the step-2 report |
| `table of figures` | basedOn=Normal | truthful |
| `toc 1` | basedOn=Normal bold=true | truthful |
| `toc 2` | basedOn=Normal | truthful |
| `toc 3` | basedOn=Normal | truthful |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `cover-title` | `Tpl Cover Title` | 1 (Para×1) | 0 (nothing) | the report's cover title: centred bold on Normal, not a heading (cluster #5). Optional because a chapter body carries no cover page; the selector is a landmark of this report FAMILY, which is what `required: false` exists to express |
| `cover-subtitle` | `Tpl Cover Subtitle` | 1 (Para×1) | 0 (nothing) | the cover subtitle, 15pt centred bold at 1.5 line spacing (cluster #14). Same optionality as cover-title |
| `frontmatter-header` | `Tpl Frontmatter Header` | 5 (Para×5) | 0 (nothing) | the unnumbered front-matter headings -- MỤC LỤC, DANH MỤC CÁC HÌNH VẼ, DANH MỤC CÁC KÝ HIỆU -- centred bold on Normal rather than on a heading style, so they stay out of the numbered outline (cluster #4) |
| `caption` | `Bảng biểu - title` | 0 (nothing) | 14 (Para×14) | figure and table captions arrive as bracketed placeholders -- `[Hình 1.1. ...]`, `[Bảng 2. ...]`. Keyed on the bracket, which is shape, not on the word, which is language. Reuses the template's own caption style so no geometry is copied |
| `body-text` | `Tpl Body` | 21 (Para×21) | 71 (Para×71) | the template's real typographic identity for prose: justified, 28.35pt first-line indent, 1.5 line spacing, 4pt before (cluster #7). The fallback role, last in file order, so it takes every paragraph the roles above it left. Without it every body paragraph in the delivered document loses the indent and the leading, which is the flattening this map exists to prevent *(fallback)* |

### Coverage

The template carries **7** clusters of direct formatting that hold real text. This map measures **4** of them into a role style; the remaining **3** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/templates/test_format_template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
role 'cover-title' selector '^BÁO CÁO' answers the TEMPLATE (1 block(s)) and real content never (0). The map bridges FUTURE content to the template; a selector copied out of the template matches nothing else. This role is `required: false`, so it is not a REJECT -- but confirm the content really lacks the section rather than the selector missing it, and say which in the report.
    -> if the selector is wrong: key on structural shape, or use `section:`.
role 'cover-subtitle' selector '^NGHIÊN CỨU' answers the TEMPLATE (1 block(s)) and real content never (0). The map bridges FUTURE content to the template; a selector copied out of the template matches nothing else. This role is `required: false`, so it is not a REJECT -- but confirm the content really lacks the section rather than the selector missing it, and say which in the report.
    -> if the selector is wrong: key on structural shape, or use `section:`.
role 'frontmatter-header' selector '^[MDT][ỤAA]' answers the TEMPLATE (5 block(s)) and real content never (0). The map bridges FUTURE content to the template; a selector copied out of the template matches nothing else. This role is `required: false`, so it is not a REJECT -- but confirm the content really lacks the section rather than the selector missing it, and say which in the report.
    -> if the selector is wrong: key on structural shape, or use `section:`.
cluster #12 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#4) -- align, bold, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #13 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#4) -- align, bold. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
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
