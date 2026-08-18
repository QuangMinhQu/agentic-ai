# Template contract — no_style_format_template.docx

Generated from `no_style_format_template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **True** | 0 of 3 used styles contradicted by their own paragraphs |
| map required? | **True** | 169 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: heading 1, heading 2 |

→ `TRUTHFUL+ROLES`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Normal` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times size=10pt align=both | not in the step-2 report |
| `heading 1` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times bold=true | truthful |
| `heading 2` | font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times bold=true italic=true | truthful |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Title` | 1 (Header×1) | 1 (Header×1) | the chapter title: 16pt bold with 18.6pt after, on Normal rather than on a heading style (cluster #43). Real content supplies it as the document's first level-1 heading, which is what the selector keys on; the template carries it as a paragraph, so this role is verified against content rather than against the template |
| `authors` | `Tpl Authors` | 1 (Para×1) | 1 (Para×1) | the author line -- `Author Name1, Author Name2, ...` in the template, `Nguyen Thi Lan1, Tran Minh Duc2, ...` in content (cluster #41). Keyed on the superscript affiliation marker followed by a comma, which is the shape of an author list in this genre, and bounded to the first such paragraph so a `Table 1, ...` sentence later in the body cannot take it |
| `affiliation` | `Tpl Affiliation` | 6 (Para×6) | 4 (Para×4) | the numbered affiliation lines under the author list (cluster #13). `after: authors` scopes them to the front matter and `^%d` to the superscript index that opens each one -- ASCII-safe, unlike the letter classes, and independent of which institution is named |
| `chapter-note` | `Tpl Chapter Note` | 1 (Para×1) | 1 (Para×1) | Springer's optional chapter note -- a dedication or an equal-authorship statement -- the first paragraph after the affiliation block (cluster #54). Optional because the element is optional in the template's own words |
| `motto` | `Tpl Motto` | 1 (Para×1) | 1 (Para×1) | Springer's optional motto, the paragraph after the chapter note (cluster #50). Also `index: 1` after the affiliations, because `index` counts the Nth block this role would claim that no EARLIER role already took -- chapter-note runs first and takes the one above it |
| `abstract` | `Tpl Abstract` | 2 (Para×2) | 1 (Para×1) | the abstract paragraph, which opens with its own run-in label in this genre (cluster #77). A label of the genre, not a string unique to this template |
| `keywords` | `Tpl Keywords` | 2 (Para×2) | 1 (Para×1) | the keyword line, same run-in-label shape as the abstract (cluster #73) |
| `figure-caption` | `Tpl Figure Caption` | 9 (Para×9) | 0 (nothing) | figure captions, bold 8.5pt (cluster #6). `Fig. N` is Springer's own caption convention. Optional because a chapter with no figures legitimately has none -- and the content corpus used here is one of those |
| `reference` | `Tpl Reference` | 29 (Para×29) | 13 (Para×13) | bibliography entries: 8.5pt with a 17.65pt hanging indent (cluster #1). Scoped by `section:` rather than by a pattern, because a reference entry has no reliable opening shape in author-year style -- the heading above it is the landmark |
| `body-text` | `Tpl Body` | 78 (Para×78) | 37 (Para×37) | chapter prose (cluster #7, the template's largest body cluster at 6 paragraphs). The fallback role, last in file order, so it takes every paragraph the roles above it left *(fallback)* |

**The `in the template` column does not judge `title`, `chapter-note`, `motto`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **70** clusters of direct formatting that hold real text. This map measures **10** of them into a role style; the remaining **60** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `experiments/templates/no_style_format_template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
cluster #41 declares indent=-0.25pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #54 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #77 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #73 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #6 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #7 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
role 'figure-caption' selector '^Fig%.? %d' answers the TEMPLATE (9 block(s)) and real content never (0). The map bridges FUTURE content to the template; a selector copied out of the template matches nothing else. This role is `required: false`, so it is not a REJECT -- but confirm the content really lacks the section rather than the selector missing it, and say which in the report.
    -> if the selector is wrong: key on structural shape, or use `section:`.
cluster #4 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #8 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, italic. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #14 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, italic. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #15 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, italic, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #16 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- bold, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #17 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- bold, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #18 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #21 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #22 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #23 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #24 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #25 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- bold, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #26 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, size. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #27 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- firstLineIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #28 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #29 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- firstLineIndent, indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #35 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#41) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #42 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#43) -- bold, rightIndent, size, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #51 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #52 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #53 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #55 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#41) -- align, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #56 is skipped but differs from every role you wrote: 10 propert(ies) from the nearest (#7) -- bold, firstLineIndent, indent, rightIndent, shading.color. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #57 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #58 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #59 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#13) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #60 is skipped but differs from every role you wrote: 9 propert(ies) from the nearest (#41) -- align, pbdr.bottom, pbdr.left, pbdr.right, pbdr.top. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #61 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #62 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #63 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#41) -- align, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #64 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- firstLineIndent, indent, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #65 is skipped but differs from every role you wrote: 10 propert(ies) from the nearest (#7) -- bold, indent, pbdr.bottom, pbdr.left, pbdr.right. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #66 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- indent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #67 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- rightIndent. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #68 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #69 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #70 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #71 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #72 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #74 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #75 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- firstLineIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #76 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- bold, rightIndent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #79 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #80 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- bold, hangingIndent, indent, italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #81 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #82 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #83 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#7) -- bold, italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #84 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #85 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #87 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #88 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #89 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #90 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #92 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#7) -- hangingIndent, indent, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #93 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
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
