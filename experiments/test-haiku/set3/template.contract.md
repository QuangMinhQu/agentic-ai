# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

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
| `title` | `Tpl Title` | 1 (Header×1) | 1 (Header×1) | cluster #43, 1 paragraph, 16pt bold left-aligned on Normal ("Instructions for Using the Springer Nature Word Template"): the template keeps its own title off the heading-1 style entirely, so the role demotes the document's first level-1 heading to a plain paragraph carrying this look, leaving every later `#` heading on the real `heading 1` style. |
| `authors` | `Tpl Authors` | 1 (Para×1) | 1 (Para×1) | cluster #41, 1 paragraph, bold left-aligned spaceAfter=11.4pt ("Author Name1, Author Name2, Author Name3, Author Name4"): the template's own worked example of the author-name line. Selector takes the first paragraph after the title, wherever the title lands. |
| `affiliation` | `Tpl Affiliation` | 6 (Para×6) | 4 (Para×4) | cluster #13, 3 paragraphs, 8.5pt indent=12.4pt ("1Department, Institution, City, Country"): affiliation lines are the only paragraphs in this document family that open with a digit -- `%u` was tried first but is an ASCII-only Lua class and this corpus carries non-ASCII text elsewhere (en dashes, alpha/beta symbols), so the selector keys on the leading digit alone. |
| `abstract` | `Tpl Abstract` | 2 (Para×2) | 1 (Para×1) | cluster #77, 1 paragraph, bold spaceAfter=24.1pt ("Abstract This user manual provides instructions..."): the template's own run-in Abstract callout is entirely bold, not just the label; `Abstract` is a fixed structural label of the genre, like the worked example's own "Keywords". |
| `keywords` | `Tpl Keywords` | 2 (Para×2) | 1 (Para×1) | cluster #73, 1 paragraph, bold spaceAfter=20.15pt ("Keywords Manual, Instructions, User Guide, Word Template, Springer..."): the template's own run-in Keywords callout, same bold-whole-paragraph convention as Abstract. |
| `reference` | `Tpl Reference` | 29 (Para×29) | 13 (Para×13) | cluster #1, 17 paragraphs, 8.5pt hangingIndent=17.65pt indent=16.95pt lineSpacing=1.0458x ("Aaron M (1999) The future of genomics..."): the template's own References section is set with a hanging indent; every paragraph under the content's own References heading gets it. |
| `table-caption` | `Tpl Caption` | 1 (Para×1) | 1 (Para×1) | cluster #6, 6 paragraphs, bold 8.5pt rightIndent=1.65pt ("Fig. 3 Screenshot showing..."): the template's caption convention for numbered figures, reused here for a numbered table caption ("Table 1 ...") -- the template itself never writes a "Table N" caption line (grep confirms 0 in its round-trip), so this selector is answered only by real content, which the compiler's own table treats as a legitimate structural quadrant. |

**The `in the template` column does not judge `title`, `authors`, `affiliation`, `abstract`, `keywords`, `table-caption`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **70** clusters of direct formatting that hold real text. This map measures **7** of them into a role style; the remaining **63** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `/home/minhquang/research/agentic-ai/experiments/test-haiku/set3/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
cluster #41 declares indent=-0.25pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #77 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #73 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
cluster #6 declares indent=-0.2pt; officecli cannot write a negative length and rejects the whole batch, so it is clamped to 0. The measurement is kept verbatim in `measured`.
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
- mathematical formulas: the build cannot write OMML at all. A template whose documents carry equations needs a different tool for those.
