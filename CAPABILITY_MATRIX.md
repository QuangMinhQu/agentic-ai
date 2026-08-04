# Capability Matrix — Measured, not assumed

*Measured 2026-07-30 on this machine: `pandoc 3.8`, `officecli` (`~/.local/bin`),
WSL2 Linux, **no Word** (so `officecli refresh` is unavailable). Two templates:
`style_format_template.docx` (Vietnamese AKI/AXKI student paper, 137 paras, 2 tables,
6 images, TOC, page-number header) and `no_style_format_template.docx` (Springer
Nature Word Template instructions, 179 paras, 1 table, 12 images).*

*Every row below is an observed number from a command that was actually run. Nothing
here is inferred from documentation.*

---

## 0. Headline result — the filenames are backwards

| | `style_format_template` | `no_style_format_template` (Springer) |
|---|---|---|
| Styles defined | 33 | 9 |
| `Normal` definition | Times New Roman **12pt** | Times New Roman **10pt**, justified, indents, line spacing |
| `Heading1` definition | **18pt**, no bold | Times New Roman, **bold**, `numId=7` (auto-numbered) |
| Heading as **actually rendered** | Times New Roman **13pt bold** | Times New Roman **12pt bold** |
| Body as **actually rendered** | **13pt** | **10pt** |
| Verdict | **style definitions are fiction** — direct run formatting overrides them everywhere | **style definitions are the truth** — authors applied styles, formatting lives in styles.xml |

The file named "style_format" is the one whose styles cannot be trusted; the file
named "no_style_format" is a professionally styled template. Consequence for the
design: **"the template has styles" is not the same as "the styles carry the
formatting."** A contract built only from `styles.xml` would emit 18pt headings for a
document whose headings are 13pt.

Both files nonetheless *do* have `heading 1/2/3` assignments — so the useful split is
not styled/unstyled but **style-truthful / direct-formatted**, and it must be detected
by comparing style definitions against `officecli view <f> annotated` (effective
formatting), never by reading styles.xml alone.

## 1. What `pandoc --reference-doc` actually carries

Measured by full round-trip: `pandoc -f docx+styles -t markdown --extract-media` →
`pandoc -f markdown -t docx --reference-doc=<template>`.

| Property | Raw round-trip | After officecli prep | Note |
|---|---|---|---|
| Style **assignment** (heading 1/2/3, toc 1/2/3, List Paragraph) | ✅ exact | ✅ exact | 11/14/2 headings and 9/14/2 TOC paras reproduced exactly on both files |
| Paragraph/character **style definitions** | ⚠️ only for styles pandoc names | ✅ | see §2 — this is the whole story |
| **Fonts** | ❌ **Times New Roman 749→108, Calibri 49→832** | ✅ **TNR 932, Calibri 8** | worst failure; fully fixable |
| **Font sizes** | ❌ 13pt 592→16 | ✅ 13pt 932 | needs style normalization (§3) |
| **Header / footer + page-number field** | ✅ | ✅ | 3 header parts + `"2"` survived on both |
| **Images** | ✅ 6/6 and 12/12 | ✅ | requires `--extract-media` on the read side |
| **Table count** | ✅ 2/2 and 1/1 | ✅ | — |
| **Table style** | ❌ `TableGridLight` → `Table` | ❌ still broken | **officecli must post-process** |
| **Auto heading numbering** | ✅ `numId=7` → "1 Introduction" reproduced | ✅ | survives *because it lives in the style definition*, not in direct `numPr` |
| Empty paragraphs | ❌ 10 → 0 | ❌ | pandoc drops them; usually desirable |
| `Normal` body paragraphs | ⚠️ 83 `Normal` → 50 `Body Text` + 22 `First Paragraph` | ⚠️ same | unavoidable renaming; see §2 |
| OpenXML validity | ✅ | ✅ `validate` passes on both outputs | — |
| Math / OMML | n/a — both files contain **0 equations** (`query equation` → 0); `Cambria Math` was a text font only | | untested here; use pandoc, never `officecli equation` |
| TOC page numbers | ❌ requires `refresh` → **Word+Windows, unavailable** | ❌ | record as "Word updates on open"; `view issues` reported 0 content issues regardless |

## 2. The root cause of the font failure — and the fix

`--reference-doc` does **not** transplant the template's look. It hands pandoc a
`styles.xml` to *look names up in*. pandoc only ever emits its own fixed style
vocabulary — `Body Text`, `First Paragraph`, `Compact`, `Block Text`,
`Image Caption`, `Table Caption`, `Source Code`, `Heading 1..9`, … — and **when the
reference doc does not define one of those names, pandoc silently injects its own
default definition (Calibri).**

`style_format_template` defines `Body` — not `Body Text`. That one-word mismatch is
what turned 749 Times New Roman runs into 832 Calibri runs.

**Fix, measured:** create the missing shim styles with officecli *before* pandoc runs.

```bash
officecli add ref.docx /styles --type style \
  --prop id=BodyText --prop name="Body Text" --prop type=paragraph --prop basedOn=Normal
# same for FirstParagraph, Compact, BlockText, ImageCaption, TableCaption, SourceCode
officecli save ref.docx && officecli close ref.docx
```

Six such commands moved Calibri from **832 → 8** and Times New Roman from
**108 → 932**. This inverts the design note's original assumption: **officecli's most
valuable role is preparing the reference-doc *before* the build, not patching the
output after it.**

## 3. Second fix — flatten measured formatting into the style definitions

Shimming alone leaves sizes wrong wherever the template's styles are fiction (§0).
For `style_format_template`, three commands closed the gap:

```bash
officecli set ref.docx /styles/Normal   --prop size=13pt
officecli set ref.docx /styles/Heading1 --prop size=13pt --prop bold=true
officecli set ref.docx /styles/Heading2 --prop size=13pt --prop bold=true
```

Result: font sizes went from `13pt:16 / 12pt:81 / 18pt:11` to a uniform
`13pt:932`, Times New Roman, `Calibri:8`.

The same mechanism generalizes to direct-format *clusters*: the Springer file renders
its affiliation block at 8.5pt (66 runs) via direct formatting; pandoc reads that
block as `BlockQuote` → `Block Text`, so `set /styles/BlockText --prop size=8.5pt`
restored it (8.5pt: 0 → 130). **Pattern: measure a direct-format cluster, identify
which pandoc construct it maps to, set that construct's style.**

For Springer, shimming alone was already enough for fonts (TNR 1412, **Calibri 0** —
cleaner than the original, which had 1 stray Calibri run).

## 4. Consequence for the verification gate

The rebuilt documents are **not** byte-equal to the originals, and cannot be, because
the originals are internally inconsistent (`style_format_template` mixes 13/12/18pt
and 49 Calibri runs; the rebuild is uniformly 13pt Times New Roman — *more*
consistent than its source).

So a gate that diffs the effective font/size histogram against the original will be
permanently red and will be ignored. The gate must instead assert:

1. **Style-assignment diff = 0** — heading/toc/list distribution matches exactly. ✅ achieved on both files.
2. **Each style's effective formatting matches the contract** — not the original document.
3. **No style outside the contract whitelist appears** — this is what catches the Calibri leak (8 residual runs on the AKI file remain unattributed and should fail this check).
4. `officecli validate` passes. ✅ both.
5. Structural counts preserved: tables, images, header parts. ✅ both.
6. Known accepted exceptions recorded explicitly: dropped empty paragraphs, `Normal`→`Body Text`/`First Paragraph` renaming, TOC page numbers pending Word.

## 5. Confirmed pipeline

```
template.docx
  ├─ officecli:  view stats | view outline | view annotated | query style | get /styles/<id>
  │              → effective formatting + styleId/w:name inventory  (GROUND TRUTH)
  └─ pandoc  -f docx+styles -t native
                 → what pandoc can see/reproduce                    (REPRODUCIBLE SET)
      delta = officecli's worklist

build:
  1. officecli: copy template → for each pandoc style name: PROBE, then add-if-missing
                or audit-and-normalize-if-present (§5b) → flatten measured effective
                formatting into definitions               [PREP — the decisive step]
  2. pandoc -f markdown -t docx --reference-doc=<prepared>  [BUILD — carries styles,
                header/footer, images, style-level numbering, math]
  3. officecli: fix what pandoc cannot express — table styles, per-instance numPr,
                dynamic header text, content controls      [POST]
  4. officecli validate + re-probe + diff vs contract       [GATE, §4]
```

## 5b. Third template — `test_format_template.docx` (added 2026-07-30)

Vietnamese thesis template: 57 paras, 1 table, 1 image, **two sections** (roman header
`"v"` + arabic header `"51"`), custom Vietnamese styles, hard-rendered TOC.

**Raw round-trip was already good, with no preparation at all:**

| Property | Result |
|---|---|
| Custom Vietnamese style `Bảng biểu - title` | ✅ survived **both** directions (read → md → write) |
| `Normal_style`, `table of figures` | ✅ 3→3 each |
| `toc 1/2/3` | ✅ 6/4/2 → 6/4/2 exact |
| `heading 1/2/3` | ✅ 4/1/1 → 4/1/1 exact |
| **Two sections, two different headers** | ✅ both `"v"` and `"51"` preserved |
| Auto heading numbering (`numId=1`, "CHƯƠNG 1.", "1.1.") | ✅ definitions carried |
| Table, image | ✅ 1/1 each |
| Font | ❌ 9 Calibri runs → fixed to **0** (see below) |
| Font size | ✅ uniform 14pt (85 runs) |
| `officecli validate` | ✅ passes |

**Style-truthfulness: a third variant.** `Normal` declares `size: 14pt` (matches the
rendered 14pt — truthful) but declares **no font at all**. `Heading1` declares
bold+center+`numId=1` and renders exactly so. So this template is *size-truthful,
numbering-truthful, font-silent*. Three templates, three different truthfulness
profiles — this cannot be assumed, only measured.

### The blind-shim recipe FAILED here — and this is the most useful finding

Running §2's shim (`officecli add /styles ...`) changed **nothing**: Calibri stayed at
9, TNR at 71. Reason found by reading raw XML: `BodyText` and `BlockText` **already
existed** in this template, so `add` silently no-opped. And the pre-existing `BodyText`
carries junk inherited from a legacy `.doc`:

```xml
<w:style w:styleId="BodyText"><w:name w:val="Body Text"/>
  <w:aliases w:val="Body Text Char Char Char Char Char,…"/>   <!-- 5 alias names -->
  <w:basedOn w:val="Normal"/>
  <w:rPr><w:rFonts w:eastAsia="Calibri"/><w:szCs w:val="22"/></w:rPr>
</w:style>
```

That single `w:eastAsia="Calibri"` produced every Calibri run — and it defeats
`docDefaults`, which already specified Times New Roman on all four font slots. Fix:

```bash
officecli set ref.docx /styles/BodyText \
  --prop font.ea="Times New Roman" --prop font.ascii="Times New Roman" --prop font.hAnsi="Times New Roman"
```

→ **Calibri 9 → 0**, TNR 71 → 80, sizes uniform 14pt.

**Which pandoc style names pre-exist, per template:**

| Template | Pre-existing pandoc-vocabulary styles |
|---|---|
| `test_format_template` | `BodyText`, `BlockText` |
| `style_format_template` | none |
| `no_style_format_template` | none |

**Corrected recipe — the prep step must be probe-then-act, never blind add:**

1. For each style name pandoc emits, check existence: `officecli raw <f> /styles | grep w:styleId="<id>"`.
2. **Missing** → `add … --prop basedOn=Normal`.
3. **Present** → **audit it** (`font.ea`, `aliases`, any `rPr` inherited from `.doc`) and `set` the offending properties. *This is the only step that did anything on this file, and `add` gives no warning when it no-ops.*

### Two other observations

- `Bảng biểu - title` went 2 → 1 because one of the two was an **empty** paragraph, which pandoc drops. Not a bug.
- **`styleId` mangling is worse than §6.1 of the design note claimed.** Word derives styleId by stripping every non-ASCII character and space from `w:name`: `w:name="Bảng biểu - title"` → `styleId="Bngbiu-title"`; `"table of figures"` → `TableofFigures`. pandoc emits the **`w:name`** for paragraph/character styles. A contract holding only one of the two identifiers is unusable.
- The image caption's style was **not** preserved: original caption is `Bảng biểu - title`, output is pandoc's `Image Caption` + `Captioned Figure`. Add to officecli's post-processing worklist alongside table styles.

## 5c. The real product feature, measured (2026-07-30) — new content into each template

Three new markdown documents were supplied, one per template, each with content the
template had never seen: `style_noidung.md` (Vietnamese sepsis/ESEP paper, 8 display
equations + inline math, 2 tables), `no_style_noidung.md` (English Springer-style
chapter, 2 display equations, 1 table, code block, blockquotes, superscripts), and
`test_noidung.md` (Vietnamese thesis chapter, 10 display equations, 9 tables).

Pipeline run exactly as specified in §5, using the reference-docs prepared earlier.

| | style_noidung → AKI template | no_style_noidung → Springer | test_noidung → thesis |
|---|---|---|---|
| Paragraphs | 86 | 109 | 96 |
| Tables built from markdown | ✅ 2 | ✅ 1 | ✅ **9** |
| **Equations → native OMML** | ✅ **8** | ✅ **2** | ✅ **10** |
| Font | **TNR 134 (100%)** | TNR 173 | **TNR 242 (100%)** |
| Font size | **13pt 134 (100%)** | 10pt 146 / 12pt 24 / 8.5pt 3 | **14pt 242 (100%)** |
| `officecli validate` | ✅ after 2 patch commands | ✅ after 1 patch + heading shim | ✅ after 1 patch command |

**Math is settled: pandoc emits native OMML and it works.** This closes the §6 gap and
confirms §3 — the office-auto `FormulaParser` bottleneck genuinely dissolves when pandoc
writes the math. `\begin{cases}`, `\frac`, `\sum`, `\sqrt`, `\phi_j`, subscripts and
inline `$...$` all round-tripped into real Word equations, not images or text.

### Two genuine pandoc 3.8 OOXML bugs, caught by the gate

The gate earned its place immediately: **all three outputs were schema-invalid on first
build** while looking perfectly fine in every other probe — exactly the silent-failure
class this design is built to catch.

**Bug 1 — `m:nor` + `m:sty` in the same `m:rPr`** (22 / 3 / 11 occurrences). In
`CT_MRPr` the schema offers a *choice* between `m:nor` and the `(m:scr, m:sty)`
sequence; pandoc writes both:

```xml
<m:rPr><m:nor /><m:sty m:val="p" /></m:rPr>   <!-- invalid -->
```

Fix — one command, equations preserved:

```bash
officecli raw-set out.docx /document --xpath '//m:rPr[m:nor]/m:sty' --action remove
```

**Bug 2 — `m:mcPr` child order** (2 occurrences, only from `\begin{cases}`). Schema
sequence is `count` then `mcJc`; pandoc emits the reverse:

```xml
<m:mcPr><m:mcJc m:val="left" /><m:count m:val="1" /></m:mcPr>   <!-- wrong order -->
```

Fix — `raw-set --xpath '//m:mcPr' --action replace --xml '<m:mcPr …><m:count …/><m:mcJc …/></m:mcPr>'`.

After both patches: **all three outputs validate clean with every equation intact.**
This is the clearest vindication of the §5 architecture — pandoc builds, `validate`
gates, `raw-set` repairs. Neither tool alone gets a valid file.

### Third finding — the shim must cover heading depth, not just body styles

`no_style_noidung.md` uses `###`, but the Springer template defines only
`Heading1`/`Heading2`. pandoc invented a `Heading3` style with its own defaults, which
surfaced as a raw `Heading3` styleId (12pt, no inherited formatting) instead of a proper
`heading 3`. Adding `Heading3`–`Heading6` (`basedOn=Heading2`) to the reference-doc fixed
it — style name became `heading 3`, formatting inherited correctly.

**Generalized prep rule:** the shim must cover *every* construct the incoming markdown
can produce — heading levels 1–6, `Body Text`, `First Paragraph`, `Compact`,
`Block Text`, `Source Code`, `Image Caption`, `Table Caption`, `Captioned Figure` — not
just the ones the template happens to use today. A missing name is never an error; it is
a silent default substitution.

## 6. Still unmeasured

- ~~Math/OMML~~ — **CLOSED, §5c**: 20 equations across three documents, all native OMML, all valid after patching.
- ~~Cross-template fill~~ — **CLOSED, §5c**: three new documents built into their templates.
- ~~The 8 residual Calibri runs in `rebuilt_norm.docx`~~ — **root cause found, §5b**: pre-existing style carrying `eastAsia="Calibri"`. Same class of defect.
- ~~Table style restoration~~ — **CLOSED 2026-07-30**, see `SKILL_RESEARCH_FINDINGS.md` §3.1: pandoc hard-codes the table style *name* `"Table"` (jgm/pandoc#3546, #7549); defining a `Table` style in the reference-doc with the template's borders fixes it. Verified via `view html` (`border-bottom:0.5pt solid #BFBFBF`).
- **Image caption style** — original `Bảng biểu - title` becomes pandoc's `Image Caption`; needs post-mapping.
- **Placeholder-to-figure**: all three markdown files mark figures as literal text (`[Hình 1.1. …]`), so outputs contain **0 images**. Whether those placeholders should become real captioned figure slots is a product decision, not a measured limit.
- **`Normal: 8` in the Springer output** — not yet attributed (likely table cells).
- **Footnotes, cross-references, landscape sections** — absent from all three samples.
- **Empty-paragraph spacing**: templates use empty paragraphs for vertical rhythm (10–18 of them); pandoc drops all. Visual spacing therefore relies entirely on the styles' `spaceBefore`/`spaceAfter`, which the prep step must set.
