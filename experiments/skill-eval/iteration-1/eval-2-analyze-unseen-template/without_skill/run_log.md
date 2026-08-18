# Run log — analyzing `style_format_template.docx` without a skill

Condition: **without_skill**. No project skill (e.g. the `.opencode/skills/`
docx-analysis skills present elsewhere in this repo's git status) was read,
opened, or consulted for method. I did not look at the sibling `with_skill/`
directory's contents either, to keep this run an independent read rather than
converging on whatever that run produced. Method below is my own judgement,
using only: `python3.13` (stdlib `zipfile`, plus `lxml` — both already present
in the environment), `officecli 1.0.143`, `pandoc 3.8`, and general knowledge
of the OOXML/WordprocessingML format.

Target: `/home/minhquang/research/agentic-ai/experiments/templates/style_format_template.docx`
(read-only; never opened for writing — I worked off a copy for every operation
that touches disk state).

Deliverables produced:
- `outputs/typographic_structure.json` — machine-readable spec
- `outputs/CONTRACT.md` — human-readable contract
- `outputs/measurements/` — intermediate measurement JSON + raw cross-check
  tool output
- this file

---

## 1. Setup and environment check

```
ls -la experiments/templates/style_format_template.docx && file <same>
# -> 824882 bytes, "Microsoft Word 2007+"
pandoc --version        # 3.8
officecli --help        # 1.0.143, subcommand list
python3 -c "import docx; import lxml"   # both available (python-docx present but
                                          # ultimately NOT used as the primary
                                          # method — see §2 rationale)
which soffice libreoffice                # neither found -> no local rendering
                                          # engine anywhere in this environment
```

Created the output directory and a scratchpad working copy of the template
(scratchpad path omitted here; ephemeral):

```
mkdir -p .../without_skill/outputs
cp style_format_template.docx <scratchpad>/tpl_copy.docx
```

All `unzip`, `officecli`, and exploratory `python3` work below ran against
`tpl_copy.docx`, never the original.

## 2. Method decision: raw OOXML over python-docx

`python-docx` was available but I chose **raw `zipfile` + `lxml` parsing of
the OOXML parts** as the primary method instead, because:

- `python-docx`'s object model resolves some things conveniently but hides
  exactly the things this task needed to see: the *difference* between a
  style's declared properties and a paragraph/run's direct overrides, theme
  color/font resolution, raw numbering level definitions, and header/footer
  activation semantics (`titlePg`/`evenAndOddHeaders`). Those all live at the
  XML level.
- The task explicitly asked for a description "good enough that an automated
  pipeline could later reproduce that formatting" — that requires knowing
  which formatting comes from a style vs. from direct per-run overrides, since
  those need different reproduction strategies. A pure object-model read
  would have hidden this distinction.

I still used `officecli` and `pandoc` as **independent cross-checks** against
the raw-XML findings (their parsers share no code with mine), specifically to
catch mistakes in my own extraction before writing conclusions.

## 3. Package inventory

```
unzip -l tpl_copy.docx                 # 42 parts, listed sizes
mkdir extracted && unzip -o -q tpl_copy.docx -d extracted
find extracted -type f | sort
```

**Finding, and a fix needed:** every extracted file came out with Unix mode
`0000` (unreadable, even to the owner) — `stat` confirmed
`Access: (0000/----------)`. This is because the docx's internal zip stores
members without conventional Unix permission bits (typical of a
Word-on-Windows/Mac zip writer). Fixed with `chmod -R u+rwX extracted` before
reading anything from the extracted tree. Noted in the contract as a minor
provenance observation, not a content finding. For all *subsequent*
structured parsing I read parts directly out of the zip via Python's
`zipfile` module (which doesn't care about the stored Unix bits), so this
issue only affected the initial manual `Read`-tool exploration pass.

Read small parts directly (`docProps/core.xml`, `app.xml`, `custom.xml`,
`word/webextensions/*`, `customXml/item1-4.xml`, `[Content_Types].xml`,
`word/_rels/document.xml.rels`) to establish provenance and confirm this is a
plain `.docx` (content type
`...wordprocessingml.document.main+xml`, not a `.dotx` template variant).

This is where the SharePoint content-type GUID, the `claude.fileId`
webextension property, the NEU author emails, the APA bibliography source
list (empty), and the `lastPrinted=2014` vs `created=2026` metadata
inconsistency were found — all reported in `CONTRACT.md` §1.

## 4. Structured extraction — phase 1 (styles / numbering / theme / fonts / settings)

Wrote and ran a Python script (`analyze.py`, ~280 lines) that parses, with a
hand-rolled WordprocessingML-namespace-aware XML walker:

- `word/styles.xml` → every `<w:style>` (32 total: 15 paragraph, 14
  character, 3 table, 1 numbering-default), `docDefaults`, and a `resolve()`
  function that walks each style's `basedOn` chain to compute **effective**
  (inherited + overridden) `pPr`/`rPr` per style — needed because several
  styles' visual identity only makes sense once inheritance is resolved
  (e.g. `Heading1` has no font of its own; it inherits Times New Roman from
  `Normal`).
- `word/numbering.xml` → all 8 `abstractNum` definitions (levels, formats,
  indents, per-level fonts) and all 9 `num` instances (with their
  `abstractNumId` mapping and any level overrides).
- `word/theme/theme1.xml` → 12-color scheme + major/minor font scheme.
- `word/fontTable.xml` → all 13 referenced fonts, family/pitch/charset, and
  whether any embedding child elements are present (none were).
- `word/settings.xml` → compat settings/flags, default tab stop, theme font
  language, `evenAndOddHeaders`/`titlePg`-adjacent flags, hyphenation,
  document protection, track-changes mode flag, rsid count.

Ran it: `python3 analyze.py`, output written to `<scratchpad>/measurements/00`
through `05_*.json`. Immediately cross-checked one non-obvious finding by hand
(no named style has a `numPr` linking it to any numbering definition — verified
by grepping the parsed JSON for a `numbering` key under any style's `pPr`;
none found).

## 5. Structured extraction — phase 2 (sections / headers-footers / body stats)

Wrote and ran a second script (`analyze2.py`, ~230 lines):

- Section/page-setup: walked every `w:sectPr` in `document.xml` (found
  exactly one — the whole document is a single section), extracted page
  size/margins/columns, and resolved `headerReference`/`footerReference`
  `r:id`s against `word/_rels/document.xml.rels` to real filenames.
- Header/footer content: extracted plain text + field-instruction text from
  all 6 header/footer parts.
- Footnotes/endnotes: parsed both parts, found only the mandatory
  separator/continuationSeparator boilerplate, no real notes.
- Body statistics: walked every `w:p` in the body, tallying paragraph style
  usage, direct `pPr`-beyond-`pStyle` overrides, run style usage, direct
  `rPr` overrides, direct font/lang usage at run level, `numId` usage,
  fields (see §6 for a bug here), SDT/content-control count, bookmarks,
  `w:ins`/`w:del` (tracked changes), hyperlink elements, inline vs. anchored
  images, and table inventory (columns/rows/`tblStyle` per table).

Ran it: `python3 analyze2.py`, output to `measurements/06` through
`10_*.json`, plus console output used for a first read of the results
(27-entry heading outline, table shapes, etc.).

**Known limitation I found and did not go back to fully re-run:** the first
pass's run/hyperlink counts used `paragraph.findall(w:r)` (direct children
only), which misses runs nested inside `<w:hyperlink>` wrapper elements. A
follow-up spot check using `.iter(w:r)` found the true run count is 922, not
716, and that the `Hyperlink` character style *is* actually referenced (31
times) — contradicting the first pass's `run_style_usage: {}`. The corrected
numbers are what's reported in `CONTRACT.md`/`typographic_structure.json`;
`measurements/09_body_stats.json` still contains the original (undercounted)
figures from the first pass, since regenerating that file end-to-end wasn't
necessary once the specific numbers that mattered for the deliverables were
re-verified by hand. This is flagged so the raw measurement file isn't
mistaken for a fully corrected source of truth on run/hyperlink counts.

## 6. Targeted deep-dive verification (the parts that needed a second look)

Several findings from phase 1/2 looked surprising enough that I went back
with small, targeted scripts to confirm them against the raw XML rather than
trust an aggregate count:

1. **Heading numbers ("2.1.") — auto-numbered or literal text?** Dumped the
   full run sequence of a `Heading2` paragraph whose text starts with "2.1".
   Found 3 separate runs containing literal text `"2"`, `".1"`, `". "`
   immediately before the heading text, all carrying the same direct
   Times-New-Roman/bold/black formatting as the rest of the heading. Combined
   with "no style has `numPr`" (step 4) and "only `numId=7` is used in the
   body, on 2 unrelated bullet-list paragraphs" (step 5), this closes the
   case: heading numbers are typed text, not Word auto-numbering.
2. **Heading1/2/3 style-vs-actual font/size/bold/color** — tallied
   `rFonts`/`b`/`sz`/`color`/`i` across every run of every Heading1/2/3
   paragraph individually (not just aggregated), and specifically identified
   *which* Heading1 paragraph is the one exception that keeps the style's
   true 18pt/non-bold default (`"Mục lục"`, the ToC's own heading — the only
   one of 11 with zero direct size/bold override). This became the central
   table in `CONTRACT.md` §2.
3. **A field-detection bug.** My phase-2 field-type tally (a `fldChar`
   begin/separate/end state machine driven by one `capturing` boolean) found
   `{"PAGEREF": 25}` with **no** `TOC` field at all — surprising, since a
   27-entry, 3-level, page-numbered ToC almost certainly comes from a real
   `{ TOC }` field. Cross-checked with a plain regex over every
   `<w:instrText>...</w:instrText>` in `document.xml`, which found
   `{"TOC": 1, "PAGEREF": 25}` and the exact instruction string
   `TOC \o "1-3" \h \z \u`. Root cause: a Word-generated ToC's cached
   *result* region contains its own nested `PAGEREF` fields, i.e. nested
   `fldChar` begin/end pairs — the flat boolean state machine loses track on
   the first nested `end`. The regex-based numbers are authoritative and are
   what's reported everywhere in the deliverables; documented as a
   methodology note in `CONTRACT.md` §11 so the same bug isn't silently
   repeated by whoever reuses this method next. Also used the same regex
   pass to positively confirm the *absence* of `SEQ` and `HYPERLINK` field
   codes anywhere in the document.
4. **Body-text font-size/alignment/spacing/indentation distribution** —
   tallied these specifically for non-empty, non-table, `Normal`-styled
   paragraphs (67 of them) rather than trusting a whole-document aggregate,
   since table-cell paragraphs and the centered title-block paragraphs would
   have diluted the "ordinary prose" signal. Also grepped the raw
   `<w:spacing .../>` elements directly (regex, not the parsed structure) to
   double check an odd `line="26" lineRule="atLeast"` value that looked like
   a possible parsing error on my part — it wasn't; the value really is 26
   twips (~1.3pt), which is smaller than the 13pt font itself and therefore a
   non-binding minimum. I could not determine *why* the document consistently
   carries this specific tiny value from the XML alone, so it's reported as a
   measured-but-unexplained fact, not over-interpreted.
5. **Language-tag sanity check** — since 9 runs were tagged `de-DE` (German)
   in a Vietnamese/English document, printed their actual text rather than
   trusting the tag. Confirmed they are Vietnamese institutional-name
   fragments — a genuine Word auto-language-detection mistake, reported as a
   "don't trust `w:lang`" caveat.
6. **Table border/style check** — the 7×5 metrics table has no `tblStyle`
   and no `tblBorders` at the table level; checked one cell's `tcPr`
   directly and found direct per-cell `tcBorders` (1pt black, all sides)
   instead — confirming the "direct formatting over named style" pattern
   extends to tables, not just paragraphs/runs.
7. **Image sizing** — computed each inline image's EMU extent → cm, to check
   whether the "images are sized to the text column width" pattern (16.0cm =
   21.0 − 3.0 − 2.0cm margins) was real or coincidental. 4 of 6 images match
   exactly; reported as a measured convention with the 2 exceptions named.
8. **Image alt-text** — checked `docPr/@descr` for every inline image; found
   only 1 of 6 has any alt text, and it is literally Word's own
   auto-generated-alt-text disclaimer string ("...AI-generated content may be
   incorrect."), i.e. machine-generated, not authored — reported as a
   low-trust accessibility note rather than real image descriptions.
9. **Checksum** — `sha256sum` of the original (untouched) file, recorded in
   `typographic_structure.json._meta.source_sha256` for provenance.

## 7. Cross-checks with independent tools

**`officecli`** (against the same scratchpad copy, read-only subcommands
only — `validate`, `view ... stats`, `view ... outline`, `view ... issues`;
never `set`/`add`/`remove`/`raw-set`):

```
officecli validate tpl_copy.docx --json
officecli view tpl_copy.docx stats --json --page-count   # page-count failed:
   # "Word backend and HTML fallback both unavailable" -- confirms no
   # rendering path exists in this environment, from officecli's own mouth
officecli view tpl_copy.docx stats --json                # succeeded without --page-count
officecli view tpl_copy.docx outline --json
officecli view tpl_copy.docx issues --json
```

Results agreed with the raw-XML extraction on every figure that was directly
comparable once methodology (table-cell paragraph inclusion) was normalized:
style-usage counts, the 27-heading outline (same text, same order, same
levels), image/table/equation counts, empty-paragraph and
consecutive-double-space counts, and — most importantly — the 13pt-dominant
font-size distribution (`13pt: 592, 12pt: 205, 18pt: 1`), which independently
confirmed the single biggest finding of this analysis. `validate` reported
the package as schema-valid with no errors. Full JSON output saved under
`outputs/measurements/officecli_*.json`.

One disagreement is a judgment call, not a factual conflict: `officecli`'s
heuristic issue-checker flags ~26 body paragraphs for "missing first-line
indent" as if it were a defect; this analysis treats the same measurement as
the template's actual (if unconventional) house style. Recorded as a
disagreement in both `CONTRACT.md` and the JSON spec rather than silently
picking one interpretation.

**`pandoc 3.8`**:

```
pandoc tpl_copy.docx -f docx -t markdown -o pandoc_check/out.md --wrap=preserve
pandoc tpl_copy.docx -f docx -t native   -o pandoc_check/out.native
grep -o 'custom-style[^)]*)' pandoc_check/out.native | sort | uniq -c
```

Used the Markdown output to sanity-check overall document shape (ToC,
authors, section order) by eye. Used the `native` AST specifically to check
for `custom-style` `Div`/`Span` fallbacks, which pandoc emits whenever a
paragraph/run style has no built-in semantic equivalent — **none were
found**, meaning every style actually exercised in this document's body
(`Normal`, `Heading1-3`, `TOC1-3`, `ListParagraph`) is one pandoc already
understands natively. This is independent, third-tool evidence that the
document's *unused* custom styles (`Body`, `font81`) really are vestigial —
if they were in use, pandoc would have had to fall back to a custom-style
wrapper to preserve them.

One thing pandoc's Markdown rendering got me to double check and then
partially discount: it rendered every `TOC2`-level entry as **bold+italic**
uniformly, which suggested "Heading2 is italic." Going back to the raw XML,
italic is present on only ~60% of Heading2's actual runs (18 of 30) — pandoc
appears to apply its own stylistic default for nested ToC entries rather than
transcribing each run's italic flag exactly. Recorded in `CONTRACT.md` as "do
not treat pandoc's Markdown as a faithful run-level transcription," and the
60% figure (not "always italic") is what's reported as the measured fact.

Both tools' raw output is preserved under `outputs/measurements/` and
`outputs/measurements/pandoc_check/` for anyone who wants to re-verify a
specific number independently of my scripts.

## 8. How I decided what to measure

I started from the task's own framing — "good enough that an automated
pipeline could later reproduce that formatting" — and worked backward to: what
would such a pipeline need to know that isn't obvious from a style name alone?
That produced the priority order actually followed:

1. Page geometry and section count (cheap, unambiguous, needed first).
2. The full style sheet with resolved inheritance (the nominal spec).
3. **Whether the nominal spec is what's actually used** — this is what led to
   tallying direct-formatting incidence and, once that came back at 96.5% for
   paragraphs, made the heading-by-heading divergence check (§6.2) the
   highest-priority follow-up rather than a nice-to-have.
4. Anything that changes *how* a pipeline should reproduce structure rather
   than just *what values* to use: whether numbering is style-linked or must
   be typed, whether headers/footers are actually live given the
   `evenAndOddHeaders`/`titlePg` switches, whether fields are live or cached,
   whether fonts are embedded (portability), whether language tags are
   trustworthy.
5. Provenance/metadata, last — useful context for the human contract, not
   load-bearing for the machine-readable reproduction spec.

Every number that ended up in a "confidence: high" bucket in
`typographic_structure.json` is either (a) a direct, unambiguous OOXML
property read, (b) corroborated by a second independent parser, or (c)
consistent across a double-digit number of body instances. Anything resting
on a single instance, an aggregate I couldn't independently corroborate, or a
property I could reason about but not see rendered is marked `medium` or
`low_or_untested` and explained inline rather than silently rounded up to
"high."

## 9. What I consider unverified (summary — full list in `CONTRACT.md` §10)

The one gap that undercuts everything else and could not be worked around
with the tools available: **no visual rendering was ever performed.** No
`soffice`/LibreOffice binary exists in this environment, and `officecli`'s
own `--page-count`/`refresh`/native-screenshot paths all require a
Windows+Word backend that is also unavailable here (confirmed by
`officecli`'s own error message in §7, not assumed). Every claim in both
deliverables about what this document *looks like* is inferred from OOXML
property values, corroborated across up to three independent parsers where
possible — never confirmed against a rendered pixel. If this analysis is
reused to build a reproduction pipeline, running its output through an actual
Word or LibreOffice engine and comparing to this template visually is the
natural next step and would very likely surface things static analysis
cannot: real line-wrap behavior given the non-binding `atLeast 26twips` line
spacing, real font-substitution fallout given no fonts are embedded, and
whether the cached ToC page numbers still match real pagination.

Secondary unverified items: font availability on any future rendering
machine; TOC/PAGEREF field currency; the true authorship/edit timeline behind
the self-contradictory metadata (`lastPrinted` 2014 vs. `created` 2026, 355
rsids vs. revision counter 3); any real downstream effect of the mistagged
`de-DE` runs; numbering levels 1–8 of the one list scheme that does get used
(only level 0 has an observed instance); and the `Heading4`/`Heading5`/
`Heading6` style definitions, which have zero body occurrences to check them
against.
