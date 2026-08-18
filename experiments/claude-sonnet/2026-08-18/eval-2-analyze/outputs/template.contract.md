# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 4 of 8 used styles contradicted by their own paragraphs |
| map required? | **True** | 67 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: List Paragraph, heading 2, heading 3 |

→ `DIRECT-FORMATTED`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `List Paragraph` | basedOn=Normal font.ascii=Calibri font.ea=Calibri font.hAnsi=Calibri font.cs=Times size=11pt | **lineRule=auto but 2/2 paragraphs say otherwise; spaceAfter=10pt but 2/2 paragraphs say otherwise; lineSpacing=1.15x but 2/2 paragraphs say otherwise; size=11pt but 2/2 paragraphs say otherwise; size.cs=11pt but 2/2 paragraphs say otherwise; font.latin=Calibri but 2/2 paragraphs say otherwise** |
| `Normal` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Angsana size=12pt | not in the step-2 report |
| `heading 1` | basedOn=Normal size=18pt | not in the step-2 report |
| `heading 2` | basedOn=Normal font.asciiTheme=majorHAnsi font.hAnsiTheme=majorHAnsi font.eaTheme=majorEastAsia font.csTheme=majorBidi size=13pt | **color=#0F4761;themeColor=accent1;themeShade=BF but 14/14 paragraphs say otherwise** |
| `heading 3` | basedOn=Normal font.ascii=Cambria font.hAnsi=Cambria font.cs=Times size=13pt bold=true | not in the step-2 report |
| `toc 1` | basedOn=Normal | truthful |
| `toc 2` | basedOn=Normal | truthful |
| `toc 3` | basedOn=Normal | truthful |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Title` | 1 (Header×1) | n/a | clusters #12 (3 paragraphs) and #27 (1 paragraph, spaceBefore=18pt marking the block-opening line, otherwise identical): the front-matter title -- bold, caps=True (rendered ALL CAPS), centered, 13pt Times New Roman, e.g. 'AXKI: Hệ thống chấm điểm AI có thể giải thích được'. This template stores its own title as a Normal-styled Para (outline.txt's first real Header is paragraph 15, 'Mục lục' -- the ToC), but role-map.md's front-matter guidance says to key on Header level 1 index 1 with as:para anyway, because real content represents a document title as Markdown '# ...', not as the template's own Para-position front matter. UNVERIFIED: no content.md exists for this task, so this claim was never tested against real content -- it ships as a labelled hypothesis, not a confirmed selector. |
| `author` | `Tpl Author` | 5 (Para×5) | n/a | clusters #9 (4 paragraphs) and #25 (1 paragraph -- identical geometry, split into its own cluster only because it carries an explicit color=#000000 where #9's black is inherited): centered, non-bold, non-italic, 13pt Times New Roman lines of the shape 'Name: email@domain', e.g. 'Nguyễn Hồ Nhật Minh: 11247321@st.neu.edu.vn'. The selector keys on the email shape itself (colon, a run of non-space characters, '@', another run of non-space characters) -- role-map.md's own worked example for exactly this pattern -- never on an author's name. |
| `reference` | `Tpl Reference` | 13 (Para×13) | n/a | clusters #5 (8 paragraphs), #11 (4 paragraphs) and #38 (1 paragraph, same section, thinner property record): every paragraph under the 'Tài liệu tham khảo' (References) heading, e.g. '[1] Kidney Disease: Improving Global Outcomes (KDIGO) Acute...'. hangingIndent=28.1pt / indent=28.1pt with lineRule=auto and lineSpacing=1.3x is a hanging-indent reference list. `section:` is exempt from the copied-template-text ban (role-map.md: 'if what you mean is a section name, that is what section: is for') -- 'Tài liệu tham khảo' is this document's own References heading, a genre landmark rather than sample text. |

No content corpus was supplied, so the `in real content` column is `n/a` and every selector here is **UNVERIFIED**: a dead selector and a legitimate shape selector are indistinguishable from the template alone.

**The `in the template` column does not judge `title`.** Its selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. With no content corpus, nothing here judges it at all — the build will print what it claimed on the first real content it meets.

### Coverage

The template carries **21** clusters of direct formatting that hold real text. This map measures **7** of them into a role style; the remaining **14** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/claude-sonnet/2026-08-18/eval-2-analyze/outputs/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
restyle 'heading 1' -> align=justify bold=True bold.cs=True font.cs=Times New Roman lineRule=atLeast lineSpacing=1.3pt size=13pt size.cs=13pt spaceAfter=10pt spaceBefore=10pt (its declaration is contradicted by 8/11 align, 9/11 bold, 6/11 bold.cs, 9/11 font.cs, 8/11 lineRule, 8/11 lineSpacing, 9/11 size, 7/11 size.cs, 6/11 spaceAfter, 6/11 spaceBefore)
restyle 'heading 2' -> align=justify bold=True color=#000000 font.cs=Times New Roman font.latin=Times New Roman italic=True italic.cs=True lineRule=atLeast lineSpacing=1.3pt spaceAfter=2pt (its declaration is contradicted by 11/14 align, 14/14 bold, 10/14 color, 14/14 font.cs, 14/14 font.latin, 11/14 italic, 11/14 italic.cs, 11/14 lineRule, 11/14 lineSpacing, 11/14 spaceAfter)
restyle 'heading 3' -> align=justify font.latin=Times New Roman italic=True lineRule=atLeast lineSpacing=1.3pt spaceAfter=2pt spaceBefore=2pt (its declaration is contradicted by 2/2 align, 2/2 font.latin, 2/2 italic, 2/2 lineRule, 2/2 lineSpacing, 2/2 spaceAfter, 2/2 spaceBefore)
restyle 'List Paragraph' -> align=justify color=#000000 font.latin=Times New Roman lineRule=atLeast lineSpacing=1.3pt numLevel=0 size=13pt size.cs=13pt spaceAfter=6pt spaceBefore=6pt (its declaration is contradicted by 2/2 align, 2/2 color, 2/2 font.latin, 2/2 lineRule, 2/2 lineSpacing, 2/2 numId, 2/2 numLevel, 2/2 size, 2/2 size.cs, 2/2 spaceAfter, 2/2 spaceBefore)
cluster #3 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#5) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #10 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#5) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #13 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#9) -- italic, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #14 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#9) -- align, italic, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #15 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#9) -- italic, rightIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #20 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#5) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #24 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#9) -- italic, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #28 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#9) -- italic, rightIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #29 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#9) -- italic, rightIndent, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #33 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#9) -- align, bold, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #34 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#9) -- align, bold, spaceAfter, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #36 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#5) -- hangingIndent, indent, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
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
