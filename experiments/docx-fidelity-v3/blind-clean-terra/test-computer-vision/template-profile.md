# Template profile

Status: UNSUPPORTED
Template: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/template.docx`
Template identity: SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 2 | `officecli query template.docx section --json` | Roman-numbered front section, then odd-page main section restarting at 1. |
| Paragraphs | 57 | `officecli view template.docx stats --json` | Includes cover, cached lists, placeholder-based body, conclusion, and a stale reference. |
| Tables | 1 | `officecli query template.docx table --json` | 2x11 abbreviation table. |
| Fields/TOC | 17 fields | `officecli query template.docx field --json` | 15 PAGEREF fields and two PAGE fields. |
| Bookmarks | 0 top-level query results; heading-local spans observed | `query … bookmark --json`; representative `get` | TOC heading targets are paragraph-local `_Toc229985…` spans. |
| Media/relationships | 1 image | `officecli query template.docx picture --json` | Inline `rId12`, a pre-existing machine-learning image. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | first section | A4 portrait, 2.5/2/3.5/1.5cm margins; lower-Roman page start 1 | first/default headers, default footer | cover/front matter/TOC | `query section --json` |
| 2 | `oddPage` break | A4 portrait, 2.49/2.01/3.5/1.5cm margins; page start 1 | default header | main report | `query section --json` |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| P1 | cover and front-matter paragraphs; `/section[1]` | Layout and distinct page-numbering regime | section geometry/page numbering/refs unchanged |
| P2 | TOC and 15 PAGEREF fields | fields/infrastructure | field count and instruction inventory unchanged |
| P3 | heading bookmarks, e.g. `051169A1` `_Toc229985278`, `05E2D782` `_Toc229985279` | PAGEREF targets | paragraph `get` identifies start/end spans |
| P4 | abbreviation table and list of figures | unrequested structured front matter | table/list inventory unchanged |
| P5 | old image `rId12` and caption `450E8917` | media relationship; source has no replacement asset | picture inventory unchanged |
| P6 | headers/footers with SDTs and both section carriers | header/footer/page infrastructure | typed header/footer and section readback |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| None qualified | 2 | A few literal placeholders (`Nội dung…`) are non-contiguous and do not enclose all source content; intervening heading bookmarks, old image/caption, conclusion, and references prevent a complete safe range | — | — | P1–P6 | Not run: no single safe production slot/preservation boundary can be proven before destructive mutation. |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Recipe | Readback evidence | Reason |
|---|---|---|---|---|---|
| Heading 1 | `p[@paraId=051169A1]` | No | None qualified | heading carries `_Toc229985278` | Replacing/cloning can break or duplicate TOC targets. |
| Heading 2 | `p[@paraId=05E2D782]` | No | None qualified | heading carries `_Toc229985279` and numbering | Cannot create the many new source headings safely while preserving/refeshing TOC. |
| Heading 3 | `p[@paraId=15D7D3CD]` | Not qualified | None | populated scaffold, no range | Insufficient path for multiple new subheadings. |
| Table | `/body/tbl[1]` | Not qualified | None | 2x11 abbreviation table | Source needs nine 3/4-column data tables, not an abbreviation table. |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| All source groups | UNSUPPORTED | no qualified complete body slot | no safe planned mutation | see verdict |
| H1/H2/H3 hierarchy | UNSUPPORTED | bookmarks/numbering bound to existing scaffold only | no TOC-refresh path qualified | source adds unmatched top-level chapter |
| Source tables (nine) | UNSUPPORTED | no compatible table exemplar or slot | existing 2-column abbreviation table is semantically unsuitable | needs a 3/4-column table recipe/rehearsal |
| Existing image + caption | PRESERVE ONLY | `rId12`; `450E8917` | inventory path exists | no source image asset or authorization to remove stale image/list entry |
| References | UNSUPPORTED | existing one stale list paragraph is not a safe references slot | no bounded replacement path | source has 13 items |

## Raw fallbacks

None.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| None | Not started | Gate 1 fails: source/template mismatch cannot be resolved without an unapproved decision that violates P1–P6 or retains source-inconsistent material. | No: OfficeCLI screenshot failed because no headless browser is installed. | UNSUPPORTED |

## Known limitations

The template exposes formatting exemplars but not a complete, slot-bounded manuscript region. Its cached TOC refers to an old chapter hierarchy and page numbers. The supplied Markdown contains three H1s, multiple H2/H3 groups, and nine rectangular 3/4-column tables, whereas the template has only an old 2-column abbreviations table and no qualified table destination.

## Qualification verdict

UNSUPPORTED. No requested delivery slot/component is qualified. Replacing the theory region cannot accommodate the added second top-level chapter/references without deleting or leaving unrelated structure; TOC/list-of-figures/bookmark/media handling is unproven and unauthorized. V3 therefore rejects prior to destructive rehearsal.
