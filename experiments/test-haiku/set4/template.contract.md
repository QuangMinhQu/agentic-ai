# Template contract — template.docx

Generated from `template.evidence`. Every value below is a slice of a command's output; no field on this page was typed by hand.

## Verdict — computed, not chosen

| question | answer | from |
|---|---|---|
| definitions truthful? | **False** | 2 of 2 used styles contradicted by their own paragraphs |
| map required? | **True** | 2863 paragraph(s) on `Normal` carrying real body text |
| font-silent? | **False** | declared by: Normal (Web) |

→ `DIRECT-FORMATTED`

## Styles the body uses

The third column is step 2's per-style verdict, beside the declaration rather than only in the summary above. Measured 2026-08-16: this table showed `heading 1` as `size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and the run that read it built a document whose headings are 38% larger than the template's. A declaration a reader cannot tell is fiction is worse than no declaration.

| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |
|---|---|---|
| `Normal` | (declares none of size/bold/italic/align/font) | not in the step-2 report |
| `Normal (Web)` | basedOn=Normal font.ascii=Times font.ea=Times font.hAnsi=Times font.cs=Times size=12pt | **size=12pt but 9/9 paragraphs say otherwise** |

## Roles, and what they claimed

Counts and block types are the claim record step 6 measured; this page does not re-judge them. A role reached this table only because the compiler accepted it — what it flagged is quoted verbatim below.

| role | style | in the template | in real content | why |
|---|---|---|---|---|
| `title` | `Tpl Title` | 0 (nothing) | 1 (Header×1) | cluster #15, 60 paragraphs, centred bold 10pt -- the decree's own cover title ('NGHỊ ĐỊNH', 'Quy định chi tiết một số điều...') sits on this exact record; the document's single H1 is the decree title line. |
| `subtitle` | `Tpl Title` | 1 (Para×1) | 1 (Para×1) | the paragraph immediately after the H1 title is the decree's descriptive subtitle, printed in the same centred-bold cluster #15 look -- 'Quy định chi tiết một số điều...' is itself one of cluster #15's own sample lines. Optional: a content file may state only the title. |
| `authority` | `Tpl Title` | 0 (nothing) | 1 (Para×1) | the issuing-body masthead line ('CHÍNH PHỦ') measures align=center bold=True size=10pt in the template's own letterhead table (/body/tbl[1]/tr[1]/tc[1]/p[1]), the identical record cluster #15 carries. Optional: front-matter masthead may be omitted. |
| `socialistHeader` | `Tpl Title` | 5 (Para×5) | 1 (Para×1) | the 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM' / 'Độc lập - Tự do - Hạnh phúc' masthead pair measures align=center bold=True size=10pt in the template's letterhead table (/body/tbl[1]/tr[1]/tc[2]/p[1]), matching cluster #15's centred-bold record. Optional: front-matter masthead may be omitted. |
| `dateline` | `Tpl Dateline` | 0 (nothing) | 1 (Para×1) | cluster #19, 42 paragraphs, centred italic 10pt. The template's own dateline paragraph (/body/tbl[1]/tr[1]/tc[2]/p[2], 'Hà Nội, ngày 30 tháng 12 năm 2024') measures align=center italic=True size=10pt, the identical shape cluster #19 carries (its shading fields are export noise, not a different look). Optional: front-matter masthead may be omitted. |
| `chapterHeading` | `Tpl Heading` | 0 (nothing) | 6 (Header×6) | cluster #6, 128 paragraphs, centred bold 10pt -- chapter openers 'Chương I' / 'NHỮNG QUY ĐỊNH CHUNG'. Matched by prefix rather than level because CHƯƠNG is always the content's top-level H2, one per chapter. |
| `sectionHeading` | `Tpl Heading` | 0 (nothing) | 7 (Header×7) | template paragraphs literally reading 'Mục 1', 'Mục 2', 'Mục 3' (e.g. /body/p[132], /body/p[347]) measure align=center bold=True size=10pt -- the same record as cluster #6 -- so Mục sub-section openers share the chapter-heading look. Optional: not every chapter has Mục subdivisions. |
| `referencesHeading` | `Tpl Heading` | 0 (nothing) | 1 (Header×1) | cluster #6's centred-bold shape is the template's only top-level section-title record; 'TÀI LIỆU THAM KHẢO' is a level-2 section title with no dedicated template equivalent, so it takes the same look. Optional: a content file may carry no bibliography. |
| `appendixTopHeading` | `Tpl Heading` | 0 (nothing) | 1 (Header×1) | cluster #6's centred-bold shape, reused for the level-2 'PHỤ LỤC' section title (all-caps), the same shape the template gives every other section opener. Optional: a content file may carry no appendix. |
| `appendixSubHeading` | `Tpl AppendixTitle` | 0 (nothing) | 1 (Header×1) | cluster #60, 2 paragraphs, centred bold with a bottom border ('Phụ lục I', 'Phụ lục II') -- matches the mixed-case appendix sub-heading shape 'Phụ lục A.' Optional: a content file may carry no appendix. |
| `articleHeading` | `Tpl Article` | 0 (nothing) | 26 (Header×26) | cluster #7, 105 paragraphs, justified bold 10pt with a 36pt first-line indent -- article openers 'Điều 1. Phạm vi điều chỉnh', 'Điều 2. Đối tượng áp dụng'. Matched by the 'Điều <digit>' shape at any header level, since the content nests Điều under Chương directly in some chapters and under Mục in others. |
| `clauseNumbered` | `Tpl Body` | 0 (nothing) | 25 (Header×25) | cluster #1, 1234 paragraphs, justified 10pt with a 36pt first-line indent -- the template's own numbered clauses ('1. Nghị định này quy định...', '5. Việc sử dụng vật liệu...') sit on this exact look, never on a bold heading style; the content's numbered khoản items get the same treatment. |
| `clauseLettered` | `Tpl Body` | 0 (nothing) | 31 (Header×31) | same cluster #1 body look; the template's lettered điểm items ('a) Phân loại dự án...', 'đ) Thẩm định công nghệ...') are body text with a leading letter marker, not a heading. Matched with a wildcard-plus-close-paren shape (`.%)`, not the ASCII-only %a class) precisely so the accented lead letters this content also uses ('đ)') are covered too. Optional: not every article has lettered sub-items. |
| `body` | `Tpl Body` | 2917 (Para×2917) | 71 (Para×71) | the fallback: cluster #1's justified, 36pt-first-line-indent body look, for every remaining paragraph -- ordinary article/clause body text, appendix list items, table-of-content lead-ins and the reference-list entries. Goes last; claims whatever no role above it took. *(fallback)* |

**The `in the template` column does not judge `title`, `dateline`, `chapterHeading`, `appendixSubHeading`, `articleHeading`, `clauseNumbered`.** Their selector does not reach the cluster its own geometry was measured from, so whatever it claimed in the round-trip is a coincidence of the template's own structure. The `in real content` column is the only judge of them.

### Coverage

The template carries **45** clusters of direct formatting that hold real text. This map measures **6** of them into a role style; the remaining **39** were deferred, and every paragraph they cover will be built in whatever role claims it instead — for a fallback role, that is the body look. The reasons are in `/home/minhquang/research/agentic-ai/experiments/test-haiku/set4/template.evidence/pick.json`; they are one person's judgement and nothing downstream re-checks them, so read them before trusting the map. A thin map is not a failed build: it is a document whose deferred parts arrive flattened.

### What step 6 flagged but did not reject

```
cluster #2 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#1) -- adjustRightInd, shading.color, shading.fill, shading.val, snapToGrid. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #10 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#1) -- adjustRightInd, rightIndent, shading.color, shading.fill, shading.val. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #14 is skipped but differs from every role you wrote: 5 propert(ies) from the nearest (#7) -- adjustRightInd, shading.color, shading.fill, shading.val, snapToGrid. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #24 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#6) -- align, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #30 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#7) -- align. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #34 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#1) -- adjustRightInd, shading.color, shading.fill, shading.val, snapToGrid. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #41 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#1) -- italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #48 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#1) -- italic, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #49 is skipped but differs from every role you wrote: 6 propert(ies) from the nearest (#7) -- adjustRightInd, rightIndent, shading.color, shading.fill, shading.val. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #67 is skipped but differs from every role you wrote: 3 propert(ies) from the nearest (#6) -- align, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #78 is skipped but differs from every role you wrote: 2 propert(ies) from the nearest (#6) -- bold, spaceAfter. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #81 is skipped but differs from every role you wrote: 7 propert(ies) from the nearest (#1) -- adjustRightInd, rightIndent, shading.color, shading.fill, shading.val. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
cluster #83 is skipped but differs from every role you wrote: 4 propert(ies) from the nearest (#1) -- italic, shading.color, shading.fill, shading.val. Colour-only and export-noise differences are already ignored here, so this is a look the map styles nowhere. Confirm the skip reason still holds.
```

## Font audit (step 1b)

```
legal font vocabulary, measured from the template: Arial, Times New Roman
style                    present?  declared fonts                           verdict
Default Paragraph Font   yes       -                                        clean
Heading 2 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
Heading 3 Char           yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
Hyperlink                yes       -                                        clean
Normal                   yes       -                                        clean
heading 2                yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
heading 3                yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times
List Paragraph           yes       -                                        clean
Table Grid               yes       -                                        clean
Normal (Web)             yes       ascii=Times ea=Times hAnsi=Times cs=Time POISONED ascii=Times ea=Times hAnsi=Times cs=Times

POISONED: 5 style(s)
  Heading 2 Char [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Heading 3 Char [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 2 [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  heading 3 [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
  Normal (Web) [ascii=Times ea=Times hAnsi=Times cs=Times] -- any content the build puts on this style picks the font up, and the delivery gate will reject it as a font outside the template's vocabulary
```

## Round-trip census (step 3)

```
2c2,4
<   Normal: 3293
---
>   BodyText: 2879
>   Normal: 37
>   FirstParagraph: 35
3a6,7
>   CaptionedFigure: 4
>   ImageCaption: 4
```

## Not verified by anything above

- layout: the delivery gates are structural. Nothing here has seen a rendered page.
- anything quoted under *What step 6 flagged*, and every role at all if there was no content corpus.
- TOC page numbers: require Word on Windows; out of scope for this pipeline.
- mathematical formulas: the build cannot write OMML at all. A template whose documents carry equations needs a different tool for those.
