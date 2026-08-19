# Self-reconstruction qualification: `style_format_template.docx`

Measured 2026-08-19 with OfficeCLI 1.0.144. Artifacts: `runs/style_self/` (gitignored; rebuild
with the command in `docx_fidelity_v2/README.md`), `experiments/templates/style_format_template.qualification.json`,
`experiments/templates/style_format_template.self-review.json`.

## Result

`qualified=true`. Nineteen gates, all `PASS`.

| Gate | Original | Rebuilt |
|---|---|---|
| paragraph count and delivery-critical formatting | 271 | 271 |
| table count and delivery-critical formatting | 2 | 2 |
| cell count and delivery-critical formatting | 123 | 123 |
| equation count | 0 | 0 |
| picture count and delivery-critical formatting | 6 | 6 |
| field count, instructions and cached results | 26 | 26 |
| table of contents | 1 | 1 |
| bookmark names | 71 | 71 |
| section placement and geometry | 1 section | 1 section |
| visual comparison | both rendered, reviewed side by side, accepted | |

The reconstruction fidelity report itself is `PASS`: 4,067 machine gates, 0 reject, 0 limited,
1,191 atomic operations.

## What the rebuild had to reproduce

`style_format_template.docx` has 140 body-level elements: 137 paragraphs, 2 tables and one
section. Inside them: a 26-paragraph table-of-contents field region with 25 cached `PAGEREF`
results, 71 bookmarks, 30 hyperlinks, 6 pictures and 123 table cells.

- The TOC region is replayed verbatim as one recorded raw OOXML operation. It has no typed
  writer: `officecli refresh` needs Word on Windows, so a regenerated TOC would have no page
  numbers. The plan records the source ordinal range (16–41) and the digest of the XML.
- The `_Toc*` bookmarks that the preserved `PAGEREF` fields point at are re-declared on the
  headings that carry them, and the verifier gates that every target resolves.
- Empty and break-only paragraphs are rebuilt as structural elements, with the break's real
  kind: `/body/p[43]` carries a page break, not a line break, and reproducing it as a line
  break would have shifted the pagination.
- Pictures use the display size measured from the source drawing, not the 14 cm the compiler
  used to guess.

## Three defects the new gates caught

Each was invisible to the gates that existed before, and each is now covered by a gate.

**1. The title lost its capitals.** 2,690 machine gates passed on a document whose title read
`AXKI: Hệ thống…` where the template reads `AXKI: HỆ THỐNG…`. Two causes: OfficeCLI's
paragraph-level rollup does not surface `caps` even when every run carries it, and nothing
compared run formatting on readback at all. The measurement now also reads the run children,
and run formatting is compared per character.

**2. Table cells fell back to the theme's complex-script font.** The cells lost `font.cs`, so
the HTML renderer resolved Angsana New instead of Times New Roman; every column wrapped
differently and the results table pushed a figure onto the wrong page. The cell element carries
geometry and a coarse font summary but not the complex-script font or the line spacing — those
live on the paragraph inside the cell. Cells are now measured and written with their own
paragraph, which also restored the single red highlighted row that a column-majority recipe
cannot express.

**3. A keywords paragraph came out bold throughout.** OfficeCLI's paragraph-level rollup is a
majority, not a unanimous summary, so applying it to every run bolded text the template sets in
italic. For a self-reconstruction the inline content is now rebuilt from the measured run
sequence; Markdown only has to agree about the text, which the binder asserts block by block.

The first of the three was found by looking at the two renders side by side, not by a gate.
That is the argument for keeping visual review a separate, claimed state.

## Recorded raw fallbacks

Three, each with its own readback test:

| Fallback | Why the typed API is not enough | Readback test |
|---|---|---|
| TOC field region | a multi-paragraph field has no typed writer and its cached results cannot be recomputed | field instructions, cached results and bookmark targets read back independently |
| table `tblPr` / `tblGrid` | `add table` always writes its own `tblBorders` grid | table property comparison against the measurement |
| hyperlink run properties | OfficeCLI writes a direct colour and underline where the template inherits them from the Hyperlink character style | prefix-independent XML digest of the written `rPr` |

## What is outside the comparison scope

Declared inside the qualification artifact. Nine keys still differ and are counted with a
sample:

| Key | Count | Original → rebuilt | Why it is not delivery-critical |
|---|---|---|---|
| `name` | 125 | `_Toc215764380` → absent | bookmark-end names and Word object names |
| `bdr` | 88 | `none;0;auto;0;false;true` → absent | a run border explicitly set to `none` draws nothing |
| `relId` | 12 | `rId16` → `Rc48d…` | image relationship ids are assigned by the writer |
| `noproof` | 6 | true → absent | spell-check suppression |
| `history` | 5 | true → absent | Word revision metadata |
| `endPara` | 4 | 29 → absent | Word revision metadata |
| `firstRow`, `firstCol`, `bandedRows` | 2 each | true → absent | `tblLook` flags; see below |

The `tblLook` flags are a real OfficeCLI limitation: a typed write records only `w:val`, and
OfficeCLI re-serializes the attributes out of a raw replacement too. They change appearance
only for a table style with conditional formatting. Both tables here render identically, and
the second one does carry `TableGridLight`, so this is worth revisiting if a template ever
depends on banded rows.

## Timing

Cold run, one laptop CPU, 19.40 s total: profile 3.56, self-content extraction 1.59, Pandoc
parse 0.26, binding 0.07, compile 0.17, execute 3.65, verify 10.11. The verifier is now the
bottleneck at 52%, because it reads paragraphs, tables, cells, equations, fields, the TOC and
the raw package back independently.
