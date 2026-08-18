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
| `title` | `Tpl Title` | 1 (Header×1) | 1 (Header×1) | the paper title: centred bold 13pt on Normal, NOT on a heading style, so it stays out of the numbered outline (cluster #12). In real content it arrives as the document's first level-1 heading, which is what the selector keys on |
| `author` | `Tpl Author` | 5 (Para×5) | 4 (Para×4) | author lines are `Name: email`, centred 13pt (cluster #9). Anchored on the email shape rather than on any name, so it survives a change of authors |
| `affiliation` | `Tpl Affiliation` | 5 (Para×5) | 4 (Para×4) | the centred italic department line under each author (cluster #6). `Khoa` is the Vietnamese for a university faculty and opens every affiliation in this document family; it is a landmark of the family, not a string copied from this template's cover |
| `keywords-vi` | `Tpl Keywords` | 1 (Para×1) | 1 (Para×1) | the Vietnamese keyword line, justified bold with 12pt before (cluster #34). A fixed label of the genre, like `Abstract` |
| `keywords-en` | `Tpl Keywords` | 1 (Para×1) | 1 (Para×1) | the English keyword line, same role and same style as keywords-vi, which measures cluster #25. It carries no `cluster` of its own because two measurements of one style is exactly the ambiguity the map removes -- the two lines differ in language, not in typography |
| `figure-caption` | `Tpl Figure Caption` | 5 (Para×5) | 4 (Para×4) | figure captions, centred italic with 18pt before (cluster #13). `%[?` because the template writes them bare (`Hình 1. ...`) while content files of this family write them as bracketed placeholders (`[Hình 1. ...]`); one selector answers both corpora |
| `table-caption` | `Tpl Table Caption` | 1 (Para×1) | 1 (Para×1) | table captions, centred italic (cluster #23). Its own style rather than the figure caption's, because the measurement says they differ: figure captions carry spaceBefore=18pt and table captions carry none. Two looks, two styles |
| `reference` | `Tpl Reference` | 13 (Para×13) | 5 (Para×5) | bibliography entries: a bracketed number opens each one, with a 28.1pt hanging indent (cluster #5). `%[%d` cannot collide with the caption roles, which require a letter after the bracket |
| `body-text` | `Tpl Body` | 66 (Para×66) | 38 (Para×38) | the paper's prose: justified 13pt with 6pt before and after (cluster #3, the largest body cluster at 20 paragraphs). The fallback role, last in file order, so it takes every paragraph the roles above it left *(fallback)* |

**The `in the template` column does not judge `title`.** Its selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of it.

### Coverage

The template carries **21** clusters of direct formatting that hold real text. This map measures **12** of them into a role style; the remaining **9** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/templates/style_format_template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
restyle 'heading 1' -> align=justify bold=True size=13pt (its declaration is contradicted by 8/11 align, 9/11 bold, 9/11 size)
restyle 'heading 2' -> align=justify bold=True italic=True (its declaration is contradicted by 11/14 align, 14/14 bold, 11/14 italic)
restyle 'heading 3' -> align=justify italic=True (its declaration is contradicted by 2/2 align, 2/2 italic)
restyle 'List Paragraph' -> align=justify size=13pt (its declaration is contradicted by 2/2 align, 2/2 size)
cluster #14 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#3) -- italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #15 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- rightIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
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
- mathematical formulas: the build writes real OMML, but officecli's TeX parser is not LaTeX -- it names each construct it drops in the build log, and nothing here has checked those lines for you.
