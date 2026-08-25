# Template contract — format_template.docx

Generated from `format_template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **True** | 0 of 1 used styles contradicted by their own paragraphs |
| map required? | **True** | 23 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **True** | no used style declares a font; it falls through to docDefaults |

→ `TRUTHFUL+ROLES`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Normal` | (declares none of size/bold/italic/align/font) | not in the step-2 report |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `heading1` | `Tpl Heading1` | 0 (nothing) | 3 (Header×3) | cluster #1, 8 paragraphs, bold + justify + 14pt + 36pt first-line indent + exact 17pt line spacing: this is the exact geometry of the template's own three numbered openers ('1. Khai quat...', '2. Thuc trang...', '3. Kien nghi...'). Keyed on the numbering DEPTH (one digit-group then a space, e.g. '1. ') rather than on `level`, because a bare `level` selector carries no pattern/section/index and the compiler counts more than one such role in a map as an ambiguous multi-fallback (`MAP REJECT: ... at most one role may be the fallback`); the digit-group pattern is a genuine structural narrowing relative to `block:"Header"` alone (3 of this content's 22 headers) and reaches exactly the same 3 level-1 blocks `level:1` would have |
| `heading2` | `Tpl Heading2` | 0 (nothing) | 13 (Header×13) | cluster #14, 1 paragraph, bold + justify + 14pt + 36pt indent but AUTO 1.2x line spacing (not cluster #1's exact 17pt) -- 'Yeu cau chung:' is the template's only other bold, left-aligned label, and the nearest measured weight below the section-opener geometry. Keyed on a two-digit-group numbering prefix (e.g. '1.1. ') for the same fallback-ambiguity reason given for heading1 |
| `heading3` | `Tpl Heading2` | 0 (nothing) | 6 (Header×6) | the template measures no third distinct bold heading geometry; reuses the style role heading2 already created from cluster #14 rather than inventing an unmeasured one for this content's ### sub-subsections. Keyed on a three-digit-group numbering prefix (e.g. '2.2.1. ') |
| `body` | `Tpl Body` | 24 (Para×24) | 27 (Para×27) | cluster #2, 7 paragraphs, justify + 14pt + 36pt first-line indent + exact 17pt line spacing, NOT bold -- the template's own body/instruction paragraphs and its own typed dash-bullet lines share this exact record; the one true fallback (no pattern/section/index), last in the list, fills every ordinary paragraph no heading role claims *(fallback)* |

**The `in the template` column does not judge `heading1`, `heading2`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **8** clusters of direct formatting that hold real text. This map measures **3** of them into a role style; the remaining **5** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `format_template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
cluster #10 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#1) -- align, contextualSpacing. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #12 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#1) -- align, contextualSpacing, firstLineIndent, size. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #16 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#2) -- contextualSpacing, firstLineIndent, spaceAfter, spaceBefore. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
```

## Font audit (step 1b)

```
legal font vocabulary, measured from the template: Times New Roman
style                    present?  declared fonts                           verdict
Default Paragraph Font   yes       -                                        clean
Hyperlink                yes       -                                        clean
Normal                   yes       -                                        clean
List Paragraph           yes       -                                        clean
Table Grid               yes       -                                        clean

POISONED: 0 style(s)
```

## Round-trip census (step 3)

```
2c2,3
<   Normal: 30
---
>   BodyText: 23
>   FirstParagraph: 1
```

## Not verified by anything above

- layout: the delivery gates are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
- mathematical formulas: the build cannot write OMML at all. A template whose documents carry equations needs a different tool for those.
