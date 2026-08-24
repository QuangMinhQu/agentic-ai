# Content plan

Content: `../clean-inputs/style-eseps/content.md`
Last updated: 2026-08-19

## Content outline

Title/front matter; Tóm tắt; English title and Abstract; H1 sections 1–5; nested H2 and H3 sections; references; Appendix 1. Source includes one bullet list and two rectangular pipe tables (7×5 and 2×18).

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| title/front matter | pre-abstract | centered title, centered author, italic affiliation | none | template title block exemplar |
| abstract bilingual | Tóm tắt through Keywords | H1 label + body | none | heading/body exemplar |
| manuscript | H1 1 through H1 5 | H1/H2/H3 + justified body; bullet list | H2/H3 | template outline exemplars |
| results table | 4.2 table | rectangular table with header | none | template table 1 |
| references | Tài liệu tham khảo | H1 label + body references | none | reference/body exemplar |
| appendix | Phụ lục 1 table | H1 label + rectangular table | none | template table 2 |

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| all groups above | `whole-manuscript` | 1 | replace | approved inclusive body zone; no source-generated cover/TOC/figures |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| managed manuscript | measured title/H1/H2/H3 recipe | measured justified body recipe | measured bullet recipe | measured table recipe | measured body recipe |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| first H1 | title | `/body/p[@paraId=6C31C263]` | centered, bold, caps, 13pt |
| author lines | author | `/body/p[@paraId=4D9B0C48]` | centered 13pt |
| affiliation lines | affiliation | `/body/p[@paraId=5032FF8C]` | centered italic 13pt |
| results/appendix tables | table/header/cells | `/body/tbl[1]`, `/body/tbl[2]` | source table shapes retained |

## Unsupported components

None: the supplied Markdown contains only headings, paragraphs, an unordered list, inline emphasis/code, and rectangular tables supported by Markdown import and typed repair recipes.

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| TOC | remove | none | fields/readback |
| figures/images/captions | remove | none | picture/caption inventory |
| separate cover | remove | none | visual handoff |

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| none | n/a | n/a | no semantic transforms |

## Coverage check

All visible source blocks are assigned to title/front matter, bilingual abstract, manuscript, results table, references, or appendix. No content is omitted or flattened by policy.
