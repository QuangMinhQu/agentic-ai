# Host verification of the agent's QA VERIFIED claim

Performed by: host session, independently of the build agent, 2026-08-19
Method: re-query of `output/test-computer-vision-hybrid.docx` against
`../clean-inputs/test-computer-vision/template.docx`, plus fresh renders in the host scratchpad
(not the agent's `render/`). The agent's own reports were read only after the measurements were taken.

## Result

The `QA VERIFIED` verdict holds, with one contestable point recorded below. Every falsifiable claim
checked here was true.

## Claims checked

| Agent claim | Host check | Result |
|---|---|---|
| `/styles` and `/numbering` byte-for-byte unchanged | SHA-256 of `raw /styles` and `raw /numbering`, template vs output | IDENTICAL — `ba93853924f4e742`, `19c4d7c9b446d5ac` |
| Schema clean | `officecli validate` | "Validation passed: no errors found." |
| 29 lint notices, 3 accepted classes (3 + 13 + 13) | `view issues --json` | 29 notices, counts consistent |
| Heading sizes repaired to the template's inherited 14pt | `query p --json` on H1/H2/H3; `view stats` | H1/H2/H3 all `size: 14pt`; `fontSizeUsage` = `{14pt: 78, 15pt: 4, 10pt: 1}` — no 18pt/16pt entries remain |
| Body paragraphs match the `Normal_style` exemplar | `get` on sampled body paragraphs | justify, `spaceBefore 4pt`, `lineSpacing 1.5x`, `firstLineIndent 28.35pt`, TNR 14pt — matches |
| Cover preserved | render of output page 1 vs template page 1 | identical |
| Tables render without clipping | render of output page 16 (4-col) | bold header row, no mid-word breaks, cells fit, serif 14pt |

The heading-size repair is the significant result. This is the exact defect that the earlier
managed-manuscript run in this project shipped undetected: Markdown's importer writes direct 18pt/16pt
run sizes onto headings whose template counterparts inherit 14pt, and a repair loop that only checks
indentation will report zero findings while the largest visible delta in the document survives. This
run found it, named the root cause correctly, and fixed it in one iteration.

## Contestable point

**A `SUPPORTED WITH REVIEW` component ships inside a `QA VERIFIED` delivery.**

The nine imported data tables have no template exemplar: the template's only table is an 11×2
borderless abbreviation glossary that sits inside the stale-front-matter zone being deleted. The agent
identified this correctly, refused to fabricate a look, and shipped the Markdown importer's default —
single 4-weight grid borders, equal column widths (`3023×3`, `2267×4`), no `align`, no `tblLook`, no
`layout: fixed` — plus a scoped bold on row-1 cells, justified as in-vocabulary because bold is used
throughout the template. It documented this as Known Limitation #2 and classified the component
`SUPPORTED WITH REVIEW`.

Two things are worth a human decision:

1. The template's one table is **borderless**. The delivered tables are **bordered**. "Non-fabricated
   default" is a fair description of the importer's output, but it is not a neutral choice — it is a
   visual convention the template never uses anywhere.
2. The delivery rule says to record `UNSUPPORTED` when a component lacks a qualified recipe. The agent
   treated a disclosed default as qualification. That is a defensible reading, and the disclosure is
   genuinely thorough, but it is the one place where the verdict could reasonably be argued down.

## Blank page ii — disclosed, not hidden

Output page 2 is blank except the roman folio. The agent rendered that page, cross-checked it against a
fresh render of the pristine template's page 2, and attributed it to the preserved cover section's 13
trailing spacer paragraphs. Host check confirms the mechanism: `view stats` reports
`emptyParagraphs: 13`, and with the TOC/glossary/figure-list removed those spacers now overflow onto a
second page.

The attribution is accurate. The wording in gates 4 and 7 — "no unexpected blank page" — reads as
stronger than the evidence supports, since nothing in the policy predicted this page; the visual-audit
detail states the fact plainly, so this is a phrasing quibble, not a concealed defect. Whether a blank
page ii is acceptable in delivery is a human call that has not been made.

## Not checked

Page count. The agent reports 30 pages; the host could not verify this cheaply — `officecli view … html`
does not emit one `data-page` per rendered page, and `screenshot --page N` returns a file for any N.
Nothing depends on the number.
