# Template profile

Status: REPAIRABLE
Template: `../clean-inputs/style-eseps/template.docx`
Template identity: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 1 | `query section --json` | A4; one body carrier |
| Body paragraphs | 137 | `view stats --json` / `query paragraph` | managed inclusive range |
| Tables | 2 | `query table --json` | 7×5 and 2×44 legacy tables |
| Fields/TOC | 26 | `query field --json` | 25 body PAGEREF + preserved header PAGE |
| Bookmarks | heading spans | `get` heading exemplars | body-owned old TOC targets |
| Media/relationships | 6 pictures | `query picture --json` | body-owned legacy figures |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | body `sectPr` | 21×29.7cm; 2/2/3/2cm margins; one column | headers 3/2/1; footers 2/1/3 | manuscript | `query section --json` |

## Mutation authority

Policy: `template-policy.md`
Approval: APPROVED
Mode: managed-manuscript

| Managed zone/operation | Anchors | Ownership action | Rehearsal/readback | Status |
|---|---|---|---|---|
| whole-manuscript replace | start `6C31C263`, end `7C080CD1` | remove all body manuscript children, import source | atomic stable-ID deletion preserves section/headers; host→Markdown→host removal works | QUALIFIED structurally; role rendering REPAIRABLE |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| section | `/section[1]` | geometry/carrier | exact geometry/ref invariant |
| headers-footers | `/header[*]`, `/footer[*]` | running infrastructure and PAGE field | same refs; one header PAGE field remains |
| styles-numbering-theme | document inventories | policy invariant | no `set style`, theme, or numbering operation |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| whole-manuscript | 1 | `6C31C263` → `7C080CD1` | replace | headings, paragraphs, lists, rectangular tables, references, appendix | body `sectPr`; headers/footers | passed structural replacement/import test |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Typed recipe | Readback evidence | Visual specimen | Repair scope | Reason |
|---|---|---|---|---|---|---|---|
| title | `6C31C263` | no (text-specific runs) | center, bold/caps, 13pt Times New Roman, 1.3 atLeast | direct `get` | pending render | imported title only | semantic title |
| author | `4D9B0C48` | no | center, 13pt Times New Roman | direct `get` | pending render | imported author lines only | author metadata |
| affiliation | `5032FF8C` | no | center, italic, 13pt Times New Roman | direct `get` | pending render | imported affiliation lines only | affiliation metadata |
| H1 | `0840C8F2` / `6F4F6C3E` | no (bookmarks) | bold, 13pt, justified; 10pt before/after for numbered H1 | direct `get` | pending render | imported H1 only | outline level 1 |
| H2 | `7B6CAC6A` | no (bookmarks) | bold, 13pt Times New Roman, 2pt before | direct `get` | pending render | imported H2 only | outline level 2 |
| H3 | `2CC055AB` | no (bookmarks) | bold+italic, 13pt Times New Roman, 2pt before/after | direct `get` | pending render | imported H3 only | outline level 3 |
| body/reference/list | Normal body exemplar | no | justify, 13pt Times New Roman, 1.3pt atLeast | body/table-cell readback | pending render | imported normal/list/ref IDs only | manuscript text |
| tables | `tbl[1]`, `tbl[2]` | no | template-specific geometry/header/cell typing | direct table/cell get | pending render | imported table paths only | matching rectangular tables |

## Role fidelity and repair eligibility

| Role/component | Expected typed baseline | Visual baseline status | Scoped target recipe | State: MATCHED / REPAIRABLE / UNSUPPORTED |
|---|---|---|---|---|
| title/front matter | listed title-block recipes | renderer pending | target initial imported paragraphs | REPAIRABLE |
| H1/H2/H3 | 13pt role recipes | renderer pending | target imported heading IDs | REPAIRABLE |
| body/list/reference | 13pt justified 1.3 atLeast | renderer pending | target imported normal/list/ref IDs | REPAIRABLE |
| rectangular tables | table 1/2 geometry/readback | renderer pending | target imported table IDs | REPAIRABLE |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| headings/paragraphs | SUPPORTED WITH REVIEW | role exemplars above | Markdown import + typed set + get | visual role audit |
| unordered list | SUPPORTED WITH REVIEW | body/list role | Markdown import + paragraph get | visual list geometry |
| rectangular tables | SUPPORTED WITH REVIEW | tables 1/2 | Markdown import + table/cell get | geometry/header audit |
| images/TOC/cover | policy removes | n/a | stable-ID deletion | field/media audit |

## Raw fallbacks

None.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| whole-manuscript | full source import, headings/list/two tables | section/header refs intact; stale body tables/media/bookmarks gone; header PAGE preserved | pending renderer | REPAIRABLE |

## Known limitations

OfficeCLI 1.0.144 Markdown import into a completely empty body is a no-op despite an `Added markdown` response. The rehearsed workaround is a neutral typed host paragraph followed by import, then removal by that host’s returned `paraId`.

## Qualification verdict

The approved managed replacement is structurally QUALIFIED with the rehearsed host workaround. Imported roles are REPAIRABLE because importer defaults differ from template exemplars and visual evidence remains pending.
