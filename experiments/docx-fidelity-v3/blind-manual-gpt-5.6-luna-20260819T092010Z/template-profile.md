# Template profile

Status: QUALIFIED
Template: `inputs/template.docx`
Template identity: SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 2 | `officecli query work/rehearsal.docx section --json` | Both A4 portrait; section 2 odd-page carrier |
| Paragraphs | 57 | `officecli view work/rehearsal.docx stats --json` | Includes preserved cover and stale manuscript |
| Tables | 1 | `officecli query ... table --json` | 11 rows x 2 columns, fixed, centered, banded |
| Fields/TOC | 17 | `officecli query ... field --json` | PAGEREF, PAGE; stale front matter fields policy-owned for removal |
| Bookmarks | embedded in paragraph children | `officecli query ... paragraph --json` | Heading `_Toc...` and `_Ref...` targets; remove only policy-owned stale body targets |
| Media/relationships | 1 image | `officecli view ... stats --json`; paragraph readback | Old body figure; policy-owned removal |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | final/body section | A4; 2.5/2/3.5/1.5 cm margins; lowerRoman; titlePage | default `/header[2]`, first `/header[1]`, footer `/footer[1]` | cover/front matter and transition | `query section --json` |
| 2 | oddPage carrier | A4; 2.49/2.01/3.5/1.5 cm margins; titlePage | default `/header[3]` | manuscript section | `query section --json` |

## Mutation authority

Policy: `inputs/template-policy.md`
Approval: APPROVED
Mode: hybrid-scaffold

| Managed zone/operation | Anchors | Ownership action | Rehearsal/readback | Status |
|---|---|---|---|---|
| stale-front-matter/remove | `7D417905` → `51F31B06`; preserve `49349C0D` carrier | remove stale TOC, abbreviations, figure list | 41 end-to-start removals; carrier remained; stale fields/bookmarks/media absent | QUALIFIED |
| manuscript-body/replace | `04C2E2D0` → `3F0FE4AF` | replace old body, tables, references, old media/caption | old range removed; sentinel Markdown headings/body/list/table inserted; validation/render passed | QUALIFIED |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| cover | body before `7D417905` | policy-preserved cover | text, count, formatting, image invariant |
| sections | `/section[1]`, `/section[2]`, carriers | physical layout infrastructure | exact typed section fields and count |
| headers-footers | section header/footer refs | page layout infrastructure | exact refs and contents |
| theme-numbering | inventories | no global mutation | styles/numbering unchanged except policy-owned body effects |
| non-owned bookmarks | outside managed zones | explicit preserve | bookmark inventory invariant |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| stale-front-matter | 1 | `7D417905` / `51F31B06` | remove | stale fields, lists, tables, text | section carrier `49349C0D` | qualified rehearsal |
| manuscript-body | 2 | `04C2E2D0` / `3F0FE4AF` | replace | heading, paragraph, list, table, reference | section infrastructure and headers/footers | qualified rehearsal |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Typed recipe | Readback evidence | Visual specimen | Repair scope | Reason |
|---|---|---|---|---|---|---|---|
| Heading 1 | `/body/p[@paraId=051169A1]` | no | set imported target paragraph properties measured from exemplar | 14pt TNR, bold, centered, 6pt, 1.5x | template contact sheet | imported H1 only in body zone | matching top-level role |
| Heading 2 | `/body/p[@paraId=05E2D782]` | no | measured typed paragraph recipe | 14pt TNR, bold, justified, 6pt, 1.5x | template contact sheet | imported H2 only in body zone | matching subsection role |
| Heading 3 | `/body/p[@paraId=15D7D3CD]` | no | measured typed paragraph recipe | 14pt TNR, bold italic, justified, 6pt, 1.5x | template contact sheet | imported H3 only in body zone | matching subsection role |
| Body | `/body/p[@paraId=3B91656F]` | no | measured typed paragraph recipe | 14pt TNR, justified, 4pt, 1.5x, 28.35pt first line | template contact sheet | imported body only in body zone | matching prose role |
| Reference/list | `/body/p[@paraId=3F0FE4AF]` | no | measured list paragraph recipe | ordered, 14pt TNR, justified, hanging 36pt | template contact sheet | imported references only in body zone | matching reference role |
| Table | `/body/tbl[1]` | not used | typed table readback; Markdown table import then inspect | fixed centered 2-column banded baseline | template contact sheet | imported tables only in body zone | matching table role |

## Role fidelity and repair eligibility

| Role/component | Expected typed baseline | Visual baseline status | Scoped target recipe | State |
|---|---|---|---|---|
| headings/body/lists/tables/references | measured above | reviewed baseline render available | apply only to imported IDs inside `manuscript-body`, max 3 iterations | REPAIRABLE |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| headings | SUPPORTED WITH REVIEW | manuscript-body; H1/H2/H3 exemplars | Markdown add, paragraph query/set | body zone only |
| paragraphs | SUPPORTED WITH REVIEW | manuscript-body; body exemplar | Markdown add, paragraph query/set | body zone only |
| ordered/unordered lists | SUPPORTED WITH REVIEW | manuscript-body; List Paragraph | Markdown add, paragraph query/set | body zone only |
| GFM tables | SUPPORTED WITH REVIEW | manuscript-body; `/body/tbl[1]` | Markdown add, table query | body zone only |
| references | SUPPORTED WITH REVIEW | manuscript-body; List Paragraph | Markdown add, paragraph query/set | body zone only |
| images | UNSUPPORTED for source; stale template image REMOVE by policy | policy-owned old image | remove old managed paragraph | no source image generation |
| equations/code/Markdown links | UNSUPPORTED if present | none | none | none present in source |

## Raw fallbacks

None.

## Slot rehearsal evidence

Rehearsal evidence: `work/rehearsal-paragraph-query.json`, the OfficeCLI batch recorded in `run-log.md`, `render/template-contact.png`, and `render/rehearsal-contact.png`. Structural and typed checks passed; non-critical baseline style/empty-paragraph warnings were preserved and not repaired globally.

## Known limitations

OfficeCLI reports non-critical pre-existing duplicate style names and empty-paragraph/first-line-indent issues in the populated template. They are baseline observations, not permission for global repair. Screenshot rendering is available in this environment.

## Qualification verdict

`QUALIFIED` for `stale-front-matter/remove` and `manuscript-body/replace` with headings, paragraphs, lists, GFM tables, and references on OfficeCLI 1.0.144. Visual and typed role review remains required for the real content build; repair authority is limited to imported targets inside `manuscript-body`.
