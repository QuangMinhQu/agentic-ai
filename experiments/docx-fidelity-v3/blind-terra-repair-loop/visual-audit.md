# Visual audit — host pass

Performed by: host session (not the build agent), 2026-08-19
Renderer: `officecli view <file> screenshot`, html render path (WSL2, Playwright Chromium 1228). No Word, so this is
HTML-approximate pagination, not native Word layout.
Compared: `output/document.docx` against `../clean-inputs/style-eseps/template.docx`

Supersedes the `BLOCKED — VISUAL BACKEND` state in `final-report.md` and `fidelity-delta.md`: the renderer works.
The earlier run failed because it probed `officecli help render`; the mode is `screenshot` under `view`, not a
top-level `render` verb.

## Evidence

| Artifact | Content |
|---|---|
| `render/template-p1.png`, `render/output-p1.png` | first page, template vs output |
| `render/template-contact.png` (15 pages), `render/output-contact.png` (5 pages) | whole-document contact sheets |
| `render/cmp-title.png` | title block, stacked template over output |
| `render/cmp-table.png` | Bảng 1 region, stacked template over output |
| `render/template-p9.png`, `render/output-p4.png` | the pages those crops came from |

## Verdict

**REJECT** on role fidelity. Structure, coverage, and policy conformance are sound — one section, headers/footers
intact, TOC/PAGEREF/bookmarks/figures removed, all supplied Markdown present, `validate` clean. But four visible
role deltas survived the repair loop, and two of them were recorded as `typed MATCHED`.

## Findings

### 1. Whole body renders in Angsana New, not Times New Roman

The repair recipe stamped `w:rFonts w:ascii/w:hAnsi/w:eastAsia="Times New Roman"` on every imported run but omitted
`w:cs`. `/styles/Normal` carries `w:cs="Angsana New"`, so the run's effective complex-script font stays Angsana New.
The HTML renderer resolves the run to `font-family:'Angsana New',sans-serif` — 146 spans in the output carry it, and
not one carries the Times stack the template render emits 49 times.

The template's own direct-formatted runs always pair the two: `<w:rFonts w:cs="Times New Roman"/>`. Probe on a scratch
copy: setting `font.cs="Times New Roman"` on the title run removes the Angsana override entirely and the span falls
back to the page default, matching the template exactly.

Scope note: Vietnamese is Latin script, so Word itself would likely honour the `ascii` font and show Times New Roman.
This is renderer-visible rather than provably wrong in Word. It still matters, because (a) the exemplar pairs `cs` and
the recipe does not, so the roles are not actually equal, and (b) the only visual backend available to this pipeline
renders it wrong, which will mislead every future visual QA pass.

Fix: add `font.cs` to the measured font recipe wherever `font.latin` is set.

### 2. Heading 2 renders teal, template is black

| | Template exemplar | Output |
|---|---|---|
| colour | `#000000` direct, or `auto` | inherited `#0F4761` from `/styles/Heading2` |

Every H2 in the output (`2.1.`, `3.1.`, `4.1.`, `4.2.`) shows the built-in Word accent colour. The template's H2
paragraphs all carry an explicit black or `auto` colour that suppresses it. The repair loop set size and bold on H2
and never read colour.

The output also loses the template's H2 italic. A later full enumeration shows the template is not
inconsistent here, as this audit first assumed: §2.1–2.3 are bold upright and §3.1–3.7 plus §4.1–4.4 are bold
italic — 11 of 13. The template treats H2 as two sub-roles; the output has zero italic H2.

### 3. Table caption downgraded to body text

| | Template exemplar | Output |
|---|---|---|
| align | `center` | `justify` |
| italic | `true` | absent |

The source line is `[Bảng 1. Kết quả đánh giá hiệu năng dự đoán của các mô hình.]` (content.md:116). Reproducing the
brackets verbatim is correct — rewrite is not allowed. Rendering it as an ordinary justified body paragraph is not:
the template's caption role is centred italic 13pt. This is the "do not silently downgrade content to body text"
failure.

### 4. Table column geometry never repaired

`tblW` was repaired; `tblGrid` was not.

| Table | Template grid | Output grid |
|---|---|---|
| Bảng 1 (metrics) | `1520, 1260×5, 1350` (sum 9170) | `1295×7` (sum 9065) |
| Phụ lục 1 (feature list) | `2276, 6785` (sum 9061) | `4535, 4535` (sum 9070) |

Equal columns make the first column too narrow for the model names and force mid-word breaks in the header row —
`Precisio/n` and `Accurac/y` are visibly split in `render/cmp-table.png`. The appendix table gives half the page to a
short label column and squeezes the description column.

`fidelity-delta.md` records "width/header typed MATCHED" for this row. The gate compared `tblW` only, so a table with
the right total width and the wrong column proportions passes.

### 5. Title lacks `w:caps` (already logged)

Template title carries `w:caps`; the renderer emits `text-transform:uppercase`. The output title has neither and
renders in sentence case. The run recorded this as a typed limitation (OfficeCLI exposes `caps` on `add` but not on
`set`) and correctly refused an unsafe workaround. Confirmed visually; still open.

## What the gates should learn

1. A font recipe that sets `font.latin` without `font.cs` is not exemplar-equal. Check both.
2. Compare heading **colour**, not just size and weight — an inherited theme colour is the default failure mode when
   Markdown headings land on built-in `Heading*` styles.
3. Table checks must compare `tblGrid` column widths, not just `tblW`.
4. Any source paragraph the template styles as a caption needs a caption recipe; body-text fallback is a downgrade.
