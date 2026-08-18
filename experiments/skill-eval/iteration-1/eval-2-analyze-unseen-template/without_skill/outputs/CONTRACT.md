# Typographic Contract: `style_format_template.docx`

**Scope of this document.** This is the human-readable companion to
`typographic_structure.json` in this same folder. It explains what the template
actually contains, which claims are solidly evidenced, and which are guesses or
simply out of reach in this environment. Every factual claim below was produced
by direct inspection of the OOXML package (no vendor "how to read a docx" guide
was consulted) and, where noted, cross-checked with a second independent tool
(`officecli 1.0.143` and/or `pandoc 3.8`). See `run_log.md` for the exact
commands.

No rendering engine (LibreOffice/`soffice`, or a Windows+Word backend) was
available in this environment, so nothing here was visually confirmed against a
rendered page — everything is inferred from property values in the XML, backed
by cross-tool agreement where possible. That gap is called out explicitly
wherever it matters.

---

## 1. What this file actually is

This is **not** a blank fill-in-the-blanks template. It is a **complete,
finished Vietnamese-language student research report** — 15 pages, cover
title + 4 student authors + 1 PhD advisor (all `@(st.)neu.edu.vn`, National
Economics University, Faculty of Data Science & AI, Hanoi) — about an
explainable-AI model ("AXKI") for predicting acute kidney injury risk. It is
being reused *as a formatting exemplar*, not edited as itself.

Consequences for anyone pouring new content into it:

- There are **zero content controls / structured document tags** (`w:sdt`) —
  no placeholder fields to target programmatically. A pipeline has to key off
  paragraph styles and structure, not fill-in anchors.
- There are **zero tracked changes and zero comments** — the visible text is
  final copy, not a draft under review.
- The document was **not built from a distinct organizational template file**
  (`docProps/app.xml` records the base template as `Normal.dotm`, Word's
  generic default) — whatever house style it has was applied ad hoc by the
  authors, not inherited from a `.dotx`.
- It was at some point stored in a **SharePoint document library**
  (`customXml/item1.xml` and `item4.xml` carry a SharePoint content-type
  GUID) and opened through an **Office task-pane add-in** that stamped a
  custom property literally named `claude.fileId` onto the file
  (`word/webextensions/webextension1.xml`). This is provenance noise, not a
  typographic fact — flagged here so it isn't mistaken for template content.
- Document metadata is internally inconsistent: `lastPrinted` is dated 2014
  while `created`/`modified` are dated 2026 (a ~12-year gap — don't trust
  "created" as a real origin date), and the cached word/character counts in
  `docProps/app.xml` (4699 words) disagree with a fresh recount by `officecli`
  (5654 words) — **cached document statistics are stale, not current state.**

---

## 2. The single most important finding

**Named paragraph styles are a weak predictor of what this document actually
looks like.** 96.5% of body paragraphs (251/260) carry direct formatting on
top of their style reference, and every heading style in real use is
overridden away from its own declaration in specific, consistent,
independently-corroborated ways. Concretely:

| Style (as declared in `styles.xml`) | Declared font / size / weight / color | What actually renders (measured from every real usage in the body) | Instances | Confidence |
|---|---|---|---|---|
| **Heading1** | Times New Roman, **18pt**, not bold, black | Times New Roman, **13pt, bold**, black | 10 of 11 (the 11th — the ToC's own "Mục lục" heading — is the *only* paragraph in the whole document left at the true style default: 18pt, not bold) | High |
| **Heading2** | Aptos Display (theme font), 13pt, not bold, **dark blue** (`#0F4761`, accent1) | **Times New Roman**, 13pt, **bold**, **black** (italic present on ~60% of runs, inconsistently) | 14 of 14 | High |
| **Heading3** | **Cambria**, 13pt, bold, black | **Times New Roman**, 13pt, bold, black | 2 of 2 (small sample) | Medium |
| **Normal** (body text) | Times New Roman, **12pt** | Times New Roman, **13pt** | 528 of 529 runs | High |
| **Title** | Aptos Display, 28pt, condensed tracking | *Never used at all* — the real cover title is plain **Normal** style, centered, direct bold, direct 13pt | 0 uses of the "Title" style | High (for "unused"); Medium (for "this is the real convention") |

Practical upshot: **if a pipeline reproduces this template by reading
`styles.xml` and applying named styles alone, the result will not match what
the document actually looks like.** The visually-real heading/body convention
in this document is closer to "everything is Times New Roman, 13pt, headings
bold, body justified" than to anything the style sheet declares on its own.
`typographic_structure.json` encodes both the declared style and the observed
override for every role that matters, specifically so a pipeline doesn't have
to rediscover this gap.

This finding was **independently corroborated by `officecli`'s own parser**,
which is not related to the script used for the primary extraction: its
`fontSizeUsage` report across the whole document is `13pt: 592, 12pt: 205,
18pt: 1` — the same 13pt-dominant, single-18pt-outlier pattern found by
direct XML inspection.

A related, smaller but concrete example: the **visible heading numbers**
("1. Giới thiệu", "2.1. Nghiên cứu...") are not Word auto-numbering. The
package defines 9 numbering schemes in `numbering.xml`, including a full
academic `1. / 1.1. / 1.1.1.` decimal-outline scheme — but **none of them are
linked to any paragraph style, and none are referenced anywhere in the actual
body**. Dumping the raw runs of a numbered heading shows the "2.1." is three
literal text runs ("2", ".1", ". ") typed immediately before the heading text,
carrying the same direct formatting as the rest of the heading. A reproduction
pipeline should type literal numbers into headings, not wire up
Word's numbering machinery — that machinery exists in the package but is
demonstrably not how this document produces its numbers.

---

## 3. Page layout — high confidence

- **A4 portrait** (21.0 × 29.7cm), **single section** for the entire 15-page
  document (only one `w:sectPr` exists) — a pipeline never has to handle a
  mid-document page-setup change for this template.
- Margins: top/right/bottom **2.0cm**, left **3.0cm** (wider left margin =
  binding edge, a standard convention in Vietnamese university report/thesis
  rules). Text column width is therefore 16.0cm — which is exactly the width
  4 of the document's 6 images are scaled to (a "figures span the full text
  column" convention, evidenced by measurement not by a style rule).
- Single column, header/footer distance 1.25cm.

## 4. Headers and footers — a real trap for anyone editing this template

The `sectPr` declares **three variants each** for header and footer
(`default`, `even`, `first` — hence the 6 header/footer parts in the
package). But:

- `evenAndOddHeaders` is **absent** from `settings.xml` (measured `False`).
- `titlePg` is **absent** from the section properties.

Per OOXML semantics, both switches must be *present* for Word to honor the
`even` and `first` variants. **Neither is present, so `header1.xml`/`header3.xml`
and `footer1.xml`/`footer3.xml` are dead XML that Word will never display**,
even though the relationships and parts exist. Only `header2.xml` (default) is
live, and it contains nothing but a `PAGE` field (page numbers appear at the
**top** of the page, not the bottom — every footer variant is empty). This is
inferred from the OOXML specification, not visually confirmed — flagged as
high-confidence but not rendered.

## 5. Fonts — a real portability risk

13 fonts are referenced across the package (`fontTable.xml`); **none are
embedded** (no `.fntdata` parts, no `<w:embedRegular>` etc.). The fonts that
actually matter for reproducing this document's real appearance are just
**Times New Roman** (body text and all three heading levels as actually used)
and **Calibri** (the 2 bullet-list items). The other 11 (Cambria, Aptos,
Aptos Display, Cordia New, Angsana New, MS Mincho, DengXian, DengXian Light,
Wingdings, Symbol, Courier New) are declared somewhere in the style/numbering
sheet but are not what's rendered in the body content that exists today —
they are residue from styles/numbering levels that are unused, or get
overridden away as described in §2. Because nothing is embedded, rendering on
a machine that lacks Times New Roman will silently reflow the whole document —
this would not show up as an XML validation error (`officecli validate`
reports the package as schema-valid regardless of font availability).

## 6. Language tags — do not trust them blindly

9 runs are tagged `w:lang="de-DE"` (German). Their actual text is plain
Vietnamese institutional-name fragments ("Khoa", "Trí tuệ nhân tạo", "Trường
Công nghệ, Đại học Kinh tế Quốc dân") — Word's automatic language detection
mis-tagged them. **Language attributes in this document are not a reliable
signal of actual content language** and should not be trusted for
locale-sensitive processing (hyphenation, spell-check routing) without
independent verification. Real content languages are Vietnamese (dominant)
and English (the "Abstract" section, some inline ML acronyms).

## 7. Fields — what's live, what's cached

Only three field types exist anywhere in the document, confirmed by a raw
scan of every `<w:instrText>` element (see §"a bug worth knowing about"
below for why a raw scan was necessary):

- One **TOC** field: `TOC \o "1-3" \h \z \u` (auto-built from outline levels
  1–3, i.e. Heading1/2/3 — matches the observed heading usage exactly).
- 25 **PAGEREF** fields (the ToC's cached page-number lookups).
- One **PAGE** field (in the default header only).

No `SEQ` fields (figures/tables are not auto-numbered captions — a
caption-looking line like "Hình 2. Quy trình tiền xử lý dữ liệu" is just a
plain paragraph, not a linked caption), no `HYPERLINK` fields (the 30
in-document links use `<w:hyperlink>` wrapper elements instead), no
cross-reference or mail-merge fields.

**Field values are cached**, not guaranteed current. Refreshing them needs a
real Word engine; `officecli`'s own `refresh` command explicitly requires a
Windows+Word backend, and no LibreOffice/`soffice` binary exists in this
environment, so field currency could not be checked either way.

## 8. Tables

Two tables, formatted two different ways — another instance of the
direct-formatting pattern:

- A 7×5 model-metrics table: **no named table style at all**; every cell
  carries direct 1pt black borders (`tcBorders`) instead.
- A 2×44 feature/data-dictionary table (appendix): uses the built-in
  **`TableGridLight`** style, unmodified.

## 9. What can be trusted (summary)

- The **page geometry, section count, theme color/font declarations, style
  definitions, numbering definitions, and field inventory** are read directly
  from valid, schema-passing OOXML (`officecli validate`: *"Validation
  passed: no errors found"*) — these are hard facts about the package, high
  confidence regardless of rendering.
- The **13pt-dominant heading/body-text finding** and the **heading-numbers-
  are-literal-text finding** are each independently corroborated by a second
  parser (`officecli`) and/or a third (`pandoc`'s native AST, which needed no
  custom-style fallback because only built-in style names are actually used
  in the body) — treat these as the highest-confidence, most load-bearing
  findings in this analysis.
- Structural counts (27 headings, 2 tables, 6 images, 0 equations, 10 empty
  paragraphs, 1 double-space) match exactly between the independent
  extraction script and `officecli`.

## 10. What is unverified or out of reach in this environment

- **No visual rendering was performed at all.** No LibreOffice/`soffice`
  binary is installed, and `officecli`'s screenshot/page-count/refresh
  features need a Windows+Word backend that also isn't available here. Every
  claim about "what this looks like" is a deduction from property values plus
  cross-tool agreement — never a pixel-level check. If a downstream pipeline
  can render (e.g., on a Windows box with Word, or with LibreOffice
  installed), that would be the natural next verification step.
- Whether the referenced fonts are actually installed wherever this template
  gets reused — unknowable from the file itself, since nothing is embedded.
- Whether the cached TOC page numbers/field values are still accurate.
- The real authorship/edit timeline (metadata is self-contradictory: see §1).
- Downstream effects of the mistagged `de-DE` language runs — only the
  mistagging itself was confirmed, not whether it causes any visible problem.
- Deeper levels (1–8) of the one bullet-list numbering scheme that *is* used
  (`abstractNumId=1`) — only level 0 has an actual observed instance (2
  paragraphs); levels 1–8 (o / Wingdings glyph / Symbol glyph) are defined
  but untested.
- `Heading4` (defined, theme font, italic, accent-color) and `Heading5/6`
  (not even defined) — zero occurrences anywhere in the body, so there is no
  observed-rendering evidence to check the style definition against, unlike
  Heading1–3.

## 11. A bug worth knowing about (methodology note)

A first attempt to enumerate field codes by walking `fldChar`
begin/separate/end triples with a simple "capturing" flag under-counted and
mis-attributed the `TOC` field, because the TOC field's cached *result*
region contains its *own* nested `PAGEREF` fields (begin/end pairs nested
inside begin/end pairs). The flag-based state machine collapsed on the first
nested `end`. This was caught by cross-checking against a plain regex scan of
every `<w:instrText>`, which is simpler and correct for this structure. The
regex-based numbers are what's reported in §7 and in
`typographic_structure.json`'s `fields` section. Flagging this so a future
pipeline that copies this analysis's method doesn't repeat the same bug.

## 12. Recommendation for a "pour Markdown into this template" pipeline

Use `typographic_structure.json`'s `styles.roles` section as the operative
spec, not `styles.raw_style_definitions_all_32` alone:

1. Map Markdown `#`/`##`/`###` to `Heading1`/`Heading2`/`Heading3`, then
   **directly** force Times New Roman + 13pt + bold on top of the style
   (matching what every real instance in this document does) rather than
   trusting the style's own font/size/color declarations.
2. Map body paragraphs to `Normal` + direct 13pt (not the unused custom
   `Body` style, despite its inviting name), justified alignment, no
   first-line indent, ~6pt paragraph spacing before/after.
3. Type list/heading numbers as literal text if this template's own
   convention is being matched; do not rely on the numbering definitions in
   the package, since the source document itself doesn't use them for
   headings.
4. For tables, apply `TableGridLight` for a "give me a data table" case, or
   direct 1pt black per-cell borders for a "give me the unstyled convention
   this document actually used" case — there is no single named style that
   covers both tables in this file.
5. Treat font substitution as a real risk (nothing is embedded) and don't
   trust `w:lang` tags for anything locale-sensitive.
6. Get this analysis's biggest blind spot — no rendering — closed by running
   the output through an actual Word/LibreOffice engine before shipping a
   pipeline built on it.

---

*Companion files: `typographic_structure.json` (machine-readable spec),
`measurements/` (raw + derived intermediate JSON from the primary extraction,
plus raw `officecli` and `pandoc` cross-check outputs), `run_log.md` (commands
run, methodology decisions, full unverified-items list).*
