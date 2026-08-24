# Content plan

Content: `../clean-inputs/style-eseps/content.md`
Last updated: 2026-08-19

## Content outline

Preamble: Vietnamese title, four author/affiliation pairs; Vietnamese summary and keywords; English title; English abstract and keywords. Main heading tree: sections 1–5, including 2.1–2.3, 3.1–3.6, 4.1–4.4, and 4.3.1–4.3.2; references; Appendix 1. There are two rectangular pipe tables (7×5 model results; 2×18 feature glossary), one bullet list, inline code, and bracketed caption text. No supplied image, equation, TOC, or cover.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| Front matter | Start through English keywords | Explicit title/author/affiliation/abstract/keyword roles | Vietnamese and English abstract blocks | Source order and template front-matter exemplars |
| Main manuscript | Section 1 through section 5 | Markdown heading hierarchy and Normal body | Sections 1–5 and subsections | Source heading tree |
| References | `# Tài liệu tham khảo` through item [5] | Heading + one paragraph per source item | None | Source order/text |
| Appendix | `# Phụ lục 1` through final table | Heading + rectangular 2-column table | None | Source table shape/text |

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| All groups | `whole-manuscript` | 1 | replace | Approved policy owns the complete inclusive body range and requires supplied Markdown as the only body manuscript content. |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| Front matter | Markdown h1, with title/abstract exceptions reviewed | Native paragraphs | n/a | n/a | n/a |
| Main manuscript | Native h1/h2/h3 preserving source levels | Native paragraphs | Native bullet list | Native rectangular GFM table | n/a |
| References | Native h1 | Native paragraphs | n/a | n/a | Native paragraphs |
| Appendix | Native h1 | Native paragraphs | n/a | Native rectangular GFM table | n/a |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| First h1 | Vietnamese title | Existing pre-policy title paragraph (`6C31C263`) measured before removal | Explicit title review; source h1 remains an outline heading unless a qualified semantic title recipe is established. |
| Preamble author lines | author/affiliation | Existing centered author and italic affiliation paragraphs measured before removal | Explicit front-matter review. |
| Section 2.3 list | Bullet list | OfficeCLI Markdown list recipe | Query listStyle and visual audit. |
| Section 4.2 table | 7-column rectangular table | OfficeCLI Markdown table recipe | Query rows/columns/header text and visual audit. |
| Appendix 1 table | 2-column rectangular table | OfficeCLI Markdown table recipe | Query rows/columns/header text and visual audit. |

## Unsupported components

| Content boundary | Component | Reason | User decision required |
|---|---|---|---|
| None | None identified in supplied Markdown | OfficeCLI supports the source constructs, subject to rehearsal. | No |

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| TOC | remove | None | Field query after replacement |
| Figures/images/captions | remove | None | Picture query and render |
| Separate cover | remove | None | First-page visual audit |

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| None | None | None | No transformations permitted or applied. |

## Coverage check

All visible source blocks are covered by the four groups or listed exceptions. The build must import the original Markdown directly; no compatibility rewrite is authorized.
