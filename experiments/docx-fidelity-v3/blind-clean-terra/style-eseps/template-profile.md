# Template profile

Status: UNSUPPORTED
Template: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/style-eseps/template.docx`
Template identity: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 1 | `officecli query template.docx section --json` | A4 portrait; one main section. |
| Paragraphs | 137 | `officecli view template.docx stats --json` | Includes title/front matter, TOC, populated manuscript, references, and appendix. |
| Tables | 2 | `officecli query template.docx table --json` | 7x5 results table and 2x44 appendix table. |
| Fields/TOC | 26 fields | `officecli query template.docx field --json` | 25 PAGEREF TOC fields plus one PAGE field. |
| Bookmarks | 0 top-level query results; heading-local spans observed | `officecli query template.docx bookmark --json`; `officecli get …p[@paraId=0840C8F2]` | Heading bookmarks are nested in paragraphs and drive the TOC. |
| Media/relationships | 6 images | `officecli query template.docx picture --json` | Six inline images with `rId16`–`rId21`. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | final body section | 21x29.7cm portrait; margins 2/2/3/2cm | first/default/even headers `/header[1..3]`; default/even/first footers `/footer[1..3]` | single academic-paper section | `officecli query … section --json` |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| P1 | TOC heading `paraId=745BA740`, TOC paragraphs, 25 PAGEREF fields | Fields and cached TOC are infrastructure | field count/instructions and TOC paragraph inventory unchanged |
| P2 | heading bookmark spans, e.g. `0840C8F2` `_Toc233410798`, `5A6EFD78` `_Toc233410799` | Required targets of PAGEREF fields | heading-local `get` shows bookmark start/end spans |
| P3 | `/section[1]`, headers, footers | layout, page numbering, and running-header infrastructure | typed section/header/footer queries |
| P4 | six inline images (`rId16`–`rId21`) | media relationships must be preserved unless an explicit editable media slot exists | picture inventory and relationship IDs |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| None qualified | 1 | The populated manuscript starts among heading-local bookmarks and interleaves body, two tables, and six images; no bounded replace range excludes required fields/bookmark spans/media | — | — | P1–P4 | Not run: the required preservation boundary cannot be proven before destructive mutation. |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Recipe | Readback evidence | Reason |
|---|---|---|---|---|---|
| Heading 1 | `p[@paraId=0840C8F2]` | No | None qualified | `get` shows a `_Toc…` bookmark span | Cloning/removing risks duplicate/broken TOC targets. |
| Heading 2/3, body, list, table | populated manuscript | No qualified recipe | None | compact paragraph/table inventory | No separately bounded editable slot or rehearsal path. |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| Title/authors/affiliations | UNSUPPORTED | Existing populated front matter has no explicit slots | No tested replacement path | Need explicit slot boundaries and title/author exemplars. |
| Headings/body/references | UNSUPPORTED | Heading exemplars carry TOC bookmarks | Removing/recreating would alter field targets | Need a safe bookmark/TOC policy and rehearsal. |
| Bullet list | UNSUPPORTED | Existing two list paragraphs | No qualified main slot | Need a safe content region plus numbering rehearsal. |
| 7-column results table | UNSUPPORTED | Existing `/body/tbl[1]` differs only partly in values but lies in populated manuscript | No qualified replacement/typed insertion recipe | Need a table slot and full replacement rehearsal. |
| 2-column appendix table | UNSUPPORTED | Existing `/body/tbl[2]` is 2x44; source is a different 2-column table | No qualified replacement recipe | Need a safe appendix-table slot/rehearsal. |
| Existing images | PRESERVE ONLY | six inline media relationships | inventory path exists | Source supplies no image asset or authorization to remove stale template images. |

## Raw fallbacks

None.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| None | Not started | Gate 1 fails before destructive mutation: a single document-wide replacement would delete TOC/bookmark/media infrastructure, while preserving it retains contradictory prior-manuscript content. | No: OfficeCLI screenshot failed because no headless browser is installed. | UNSUPPORTED |

## Known limitations

OfficeCLI 1.0.144 reports the semantic structures, but the template supplies no named content placeholder or stable non-bookmarked boundary separating prior manuscript data from the field/bookmark/media infrastructure. An unchanged cached TOC would also remain semantically stale after heading replacement; no refresh capability/policy was proven.

## Qualification verdict

UNSUPPORTED. No delivery slot is qualified. The only possible document-wide replacement would violate P1–P4, and retaining P1/P2/P4 necessarily retains source-inconsistent prior content. Under V3 this is a stop condition, not permission to rebuild the template or flatten the supplied Markdown into an arbitrary body region.
