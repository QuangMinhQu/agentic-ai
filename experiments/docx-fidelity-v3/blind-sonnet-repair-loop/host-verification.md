# Host verification of the agent's QA VERIFIED claim

Performed by: host session, independently of the build agent, 2026-08-19
Method: re-query of `output/document.docx` against `../clean-inputs/style-eseps/template.docx`, plus fresh
renders in the host scratchpad (not the agent's `render/`). The check was aimed at the five role deltas the
host had already established on an earlier, independent run of this same input pair, so the agent's work was
graded against a pre-existing list rather than against its own reports.

## Result

Four of the five known deltas are fixed. Two defects remain, one of which the run's own
`template-profile.md` recorded the correct fix for and then did not apply. `QA VERIFIED` is **overclaimed**;
the honest verdict is closer to `QA VERIFIED with open table-role deltas`.

## The five known deltas

| # | Delta | Status | Evidence |
|---|---|---|---|
| 1 | Runs stamped `font.latin` without `font.cs`, inheriting `Angsana New` from `/styles/Normal` | **FIXED** for title, author, abstract, body and headings | `get /body/p[1]/r[1]` → `font.cs: Times New Roman`, identical to template |
| 2 | Heading 2 inheriting theme colour `#0F4761` | **FIXED** | all 13 H2 carry `color: #000000` |
| 3 | Table caption downgraded to justified body text | **FIXED** | `align: center`, `italic: true`, 13pt — matches template exemplar `paraId 48ACB218` |
| 4 | `tblGrid` column widths never repaired | **NOT FIXED** | see below |
| 5 | Title missing `w:caps` | **FIXED** | `<w:caps` present in the title run; renders in capitals |

## Open defect 1 — table column geometry (recorded in the profile, not applied)

| Table | Template | Output |
|---|---|---|
| Bảng 1 (results, 7 col) | `1520, 1260×5, 1350` | `1295×7` |
| Phụ lục 1 (appendix, 2 col) | `2276, 6785` | `4535, 4535` |

This is not an unnoticed role. `template-profile.md:73` writes the appendix exemplar out explicitly —
"colWidths≈25%/75% (2276/6785dxa)" — and `template-profile.md:72` records the results table as
"width=9170dxa, layout=fixed, colWidths as recorded". The recipe was measured, written down, and then not
applied to the built tables. Gate 6 (formatting readback) reports PASS.

Visible consequence: the results table's first column is too narrow for the row labels, so "Rừng ngẫu nhiên"
and "Máy vector hỗ trợ" each wrap to three lines against the template's two; the appendix table gives half
the page to a short label column while the description column wraps.

Note the hedge "colWidths as recorded" in the profile for `tbl[1]`, where the appendix row spells the
numbers out. A recipe that names its own values is auditable; one that says "as recorded" is not, and this is
the one that shipped wrong.

## Open defect 2 — caption and table cells still lack `font.cs`

The `font.cs` repair reached the title, author, affiliation, abstract, body and heading runs but not the
caption paragraph or any table cell. Those runs carry no `rFonts` at all, so their complex-script font falls
back to `/styles/Normal`'s `Angsana New`.

| Run | Template | Output |
|---|---|---|
| caption `Bảng 1. …` | `font.cs: Times New Roman` | none — `effective.font.cs: Angsana New` (src `/styles/Normal`) |
| table cell `Model` | `<w:rFonts w:cs="Times New Roman"/>` | no `rFonts` element |

In the rendered HTML the caption span and every table-cell span carry
`font-family:'Angsana New',sans-serif`, while body and heading spans carry no family and inherit the page's
Times New Roman default. The caption line and the whole of both tables therefore render in a sans face
against a serif document.

Correction to an earlier host reading: the headings are **not** affected. At small crop scale bold Times
reads as sans, but the rendered span for `4.2. Kết quả đánh giá mô hình` carries no `font-family` at all and
inherits the serif default. Only the caption and the table cells are wrong.

Scope caveat, unchanged from the earlier audit: Vietnamese is Latin script, so Word itself would likely
honour the inherited `ascii` font and show Times New Roman regardless. This is renderer-visible rather than
provably wrong in Word — but the template pairs `cs` on these exact runs and the output does not, so the
roles are not equal, and the only visual backend this pipeline has renders it wrong.

## Open defect 3 — Heading 2 lost the template's italic

The template does not treat H2 as one role. §2.1–2.3 are bold upright; §3.1–3.7 and §4.1–4.4 are bold
**italic** — 11 of 13. The output has zero italic H2.

The profile collapsed H2 into a single recipe, so a distinction the template actually makes was flattened.
This is the same class of miss as the earlier run's, one level finer: that run lost colour and italic, this
one recovered colour and still loses italic.

## Disclosed judgement calls — not defects, but they need a human

**Caption brackets stripped.** `content.md:116` reads `[Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các
mô hình.]`; the output reads the same line without the enclosing `[` and `]`. `request.md` says
`Rewrite allowed: no`.

The agent did not do this silently: `content-plan.md:122` records it as an Approved transformation with the
argument that the brackets are an authoring convention meaning "format this as a caption", not manuscript
punctuation, and that the template's own caption paragraph carries no brackets. `qa-report.md` gate 0
repeats it. The reasoning is sound and the disclosure is thorough — but "no rewrite" was a user instruction,
and dropping two characters from source content on the agent's own authority is the user's call to ratify,
not the agent's to approve. The `[1]`–`[5]` reference markers were correctly left intact.

**Helper scripts.** `work/gen_build_batch.py` and `work/execute_build.py` generate OfficeCLI batch JSON and
shell out to the real `officecli` binary; neither touches the DOCX directly, and no python-docx, zipfile or
XML write appears in either. The agent flagged this itself as a gray zone against the letter of "no
project-specific script" and explained why it was needed (OfficeCLI `batch` cannot reference a just-created
path, so multi-run paragraphs need a capture-and-chain pattern, ~230 times). Host check confirms the
description is accurate.

## What this run got right that the earlier one did not

The `font.cs` trap, the inherited heading colour, the caption role, and `w:caps` were all found and fixed
without the host pointing at them. The run also found a delta the host had not looked for: 114 paragraphs
missing `lineSpacing=1.3pt/atLeast`, which it caught by re-reading its own condensed recipes against the
profile's exemplars. That is the repair loop working as designed.
