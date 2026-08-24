# Measured gotchas — pandoc 3.8 + officecli

Load this only when a gate fails or a repair needs extending. Every entry was
reproduced on this machine against three real templates; none is from documentation.

## 1. pandoc's fixed style vocabulary

`--reference-doc` does **not** transplant the template's look. It gives pandoc a
`styles.xml` to *look names up in*. pandoc emits only these names:

```
Body Text · First Paragraph · Compact · Block Text · Source Code
Image Caption · Table Caption · Captioned Figure · Figure
heading 1 … heading 9 · Title · Subtitle · Author · Date · Abstract
Bibliography · TOC Heading · Hyperlink · Verbatim Char · Footnote Reference · Table
```

A name the reference-doc lacks is **silently** replaced by pandoc's own definition
(Calibri). Measured on `style_format_template.docx`, which defines `Body` but not
`Body Text`:

| | Times New Roman | Calibri |
|---|---|---|
| original | 749 | 49 |
| raw round-trip | 108 | **832** |
| after shimming 6 style names | **932** | 8 |

Related: jgm/pandoc#10646 (`Source Code` style missing from `--reference-doc` output).

## 2. Two schema-invalid OMML shapes pandoc 3.8 writes

Both make `officecli validate` fail while every other probe looks clean.

**(a) `m:rPr` carrying both `m:nor` and `m:sty`.** `CT_MRPr` offers a *choice* between
`m:nor` and the `(m:scr, m:sty)` sequence; pandoc writes both:

```xml
<m:rPr><m:nor /><m:sty m:val="p" /></m:rPr>   <!-- invalid -->
```

Occurrences observed: 22 / 3 / 11 across three documents. Repair:

```bash
officecli raw-set out.docx /document --xpath '//m:rPr[m:nor]/m:sty' --action remove
```

**(b) `m:mcPr` child order.** Schema sequence is `count` then `mcJc`; pandoc reverses
it. Only produced by `\begin{cases}`. Repair:

```bash
officecli raw-set out.docx /document --xpath '//m:mcPr' --action replace \
  --xml '<m:mcPr xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:count m:val="1"/><m:mcJc m:val="left"/></m:mcPr>'
```

Always `officecli save` + `close` after a `raw-set`, then re-`validate`.

## 3. The table-style name is hard-coded

pandoc sets `<w:tblStyle w:val="Table"/>` on every table it writes. Word has no
built-in style named `Table`, so an undefined name means a bare style and no borders.
Long-standing and documented: jgm/pandoc#3546, #7549, #7746, #5460, #6496, #3275.

`officecli style` exposes no `tblBorders` property, so this is an L3 operation:

```bash
officecli raw-set ref.docx /styles --xpath '//w:styles' --action append \
  --xml '<w:style xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
          w:type="table" w:styleId="Table"><w:name w:val="Table"/>
          <w:basedOn w:val="TableNormal"/><w:tblPr>«the template’s <w:tblBorders>…»</w:tblPr></w:style>'
```

Verified through `officecli view out.docx html`: the fixed build carries
`border-bottom:0.5pt solid #BFBFBF`; the unfixed one carries no such declaration.

Lua filters cannot do this — the pandoc community's own conclusion is that table
styling requires post-processing the docx, which is exactly what `raw-set` is.

## 4. officecli's LaTeX parser is not a substitute for pandoc

`officecli-docx`'s own SKILL.md claims `\frac`, `\sum`, Greek, `\mathit`, `\mathcal`
"all render". Measured false on six formulas taken from real content:

| formula feature | officecli | pandoc |
|---|---|---|
| `\mathcal{L}` + `\left[ … y_i … \right]` | parse error, **equation written empty** | renders |
| `\big( … \big)` (×2) | **literal `\big` leaked into body text** | clean |
| `\phi_j`, `\setminus`, `\mathbf{w}^\top`, `\Omega`, `\|w\|^2` | renders | renders |

Literal-LaTeX leak count: officecli **6**, pandoc **0**. Both files passed `validate` —
which is why the LaTeX-leak gate exists separately from the schema gate.

The sibling `officecli-academic-paper` skill is more honest, documenting the
`\left(…\right)`-with-inner-script failure as "non-negotiable", but neither skill
warns about `\big`.

## 5. styleId vs w:name

Word derives `styleId` by stripping every non-ASCII character and space from `w:name`:

| `w:name` | `styleId` |
|---|---|
| `Bảng biểu - title` | `Bngbiu-title` |
| `Grid Table Light` | `TableGridLight` |
| `table of figures` | `TableofFigures` |
| `heading 1` | `Heading1` |

pandoc matches **paragraph/character** styles by `w:name`, **table** styles by
`styleId`. A contract holding only one identifier cannot drive a build.

## 6. What does not work on this machine

- `officecli view … screenshot` — **WORKS** since Chromium was installed via
  `pip install playwright && python3 -m playwright install chromium`
  (playwright 1.61.0, chromium-1228, in `~/.cache/ms-playwright/`). The contact sheet
  (`--grid auto`) is the only check that sees layout; the gate block produces it automatically.
- `officecli refresh` — requires Word + Windows. TOC/PAGE fields therefore stay unresolved until the user opens the file in Word. `view issues --type field_not_evaluated` will always report them; this is expected, not a defect.
- Consequence: report `visual_verification: screenshot` **only if you read the PNG**; otherwise `html` or `none`. `validate` catches schema errors, never design errors.

Things only the contact sheet catches, measured on a real build: table columns so
narrow the text breaks mid-word (`Precisi`/`on`, `Accura`/`cy` — pandoc writes
`table-layout:fixed` with even column widths regardless of content), and bracketed
placeholders like `[Bảng 1. …]` printing as body text. Both pass every structural
gate. PNG colour/border may differ from Word — verify against `view … html` before
calling it a defect (`[RENDERER-BUG]`).

## 7. Behaviours that look like losses but are correct

- **Empty paragraphs dropped.** officecli's `view issues` flags rows of empty paragraphs as a defect; spacing belongs in `spaceBefore`/`spaceAfter`.
- **`Normal` → `Body Text` / `First Paragraph`.** pandoc always renames body text; unavoidable, harmless once the shim gives those names the template's formatting.
- **Output more uniform than the template.** Real templates mix sizes and stray fonts; a correct build normalizes them. Never gate on a histogram diff against the original.
- **No `Table` style created when the template's table style has no borders** (e.g. Springer's `TableGrid` defines only `tblCellMar`). Borderless is the template's intent.
- **A length you wrote in `cm` reads back in `pt`.** OOXML stores lengths as twips, so `--prop leftIndent=0.5cm` reads back as `leftIndent=14.15pt` (0.5 cm = 14.173 pt, rounded to 283 twips). The value landed correctly; only its spelling changed. **Never compare a length by string equality** — gate 10 originally did, and REJECTed a perfectly good build of `test_format_template` on `declared=0.5cm actual=14.15pt`. Convert both sides to points and allow 0.1pt (two twips).
- **Prop names are fuzzy-matched, and it is loud.** `siez` → `size`, `nam` → `name`, `bolld` → `bold`, each announced as `Auto-corrected: siez→size`. A name too far from any real property is a hard `ERROR: UNSUPPORTED props`. Case is ignored: `Size` and `SIZE` both land correctly. So a mistyped *key* is not a silent-loss risk — a wrong *value* is.
- **The alignment enum is canonicalised to its OOXML spelling.** Write `align=justify`, read back `both`; `start` → `left`, `end` → `right`. `left` / `right` / `center` / `distribute` survive unchanged. Measured, and it cost gate 10 a false REJECT on a correct build before the alias table went in. Same trap as the twips one in a different type — **never compare a stored value to the word you wrote without normalising first.**
- **`indent` has three spellings across one round trip.** `map.json` calls it `indent`, officecli accepts `ind.left` or `leftIndent` on write, and always reads back `leftIndent`. Write `leftIndent`; it is the only one that is symmetric.

## 8. Reading `officecli raw` output — two traps that cost real time

Both were hit while converting this pipeline to skills, both silently produced a
plausible-looking wrong answer.

- **`officecli raw <file> <part>` prints the part as ONE line.** So `grep -c` counts lines,
  not matches, and always answers `1`. Use `grep -o … | wc -l`, or `grep -oP 'pat\K…'`.
- **`.*` is greedy, and on one line that means the whole file.**
  `grep -o '<w:tblBorders>.*</w:tblBorders>'` matched from the first opening tag to the
  *last* closing tag anywhere in `styles.xml` — 7,353 characters that included 17 complete
  `<w:style>` elements. Appending that into a new `Table` style duplicated all 17 styleIds
  and produced 17 schema errors. Always `grep -oP` with a lazy `.*?`.

  `raw-set` caught it: it printed `VALIDATION: 17 new error(s) introduced` and named the
  first duplicate. **Read that line when it appears** — it is the cheapest gate in the
  toolchain and it fires before the damage reaches pandoc.
