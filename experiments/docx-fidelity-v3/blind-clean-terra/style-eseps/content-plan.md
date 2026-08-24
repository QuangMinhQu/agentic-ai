# Content plan

Content: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/style-eseps/content.md`
Last updated: 2026-08-19

## Content outline

Vietnamese title, five author/affiliation pairs and supervisor affiliation; Vietnamese abstract/keywords; English title/abstract/keywords; sections 1–5 with heading levels 1–3; one bullet list; one 7-column results table; five references; Appendix 1 with a 2-column feature table.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| Front matter | title through supervisor affiliation | title, author, affiliation | Vietnamese abstract | source order |
| Bilingual abstracts | Vietnamese title/abstract/keywords then English title/abstract/keywords | heading/body/keywords | none | source order |
| Main manuscript | sections 1–5 | actual heading levels and body | list, results table, 4.3.1/4.3.2 | heading tree |
| References | `Tài liệu tham khảo` through item [5] | heading/reference | none | source order |
| Appendix | `Phụ lục 1` through 2-column table | heading/table | none | source order |

## Group-to-slot mapping

| Group | Primary target slot | Physical section | Rationale |
|---|---|---:|---|
| All groups | No qualified slot | 1 | Replacing the populated equivalent region crosses TOC-target bookmarks and media; retaining it leaves unrelated prior manuscript content. |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| All groups | unsupported pending qualified slot | unsupported pending qualified slot | explicit unsupported | explicit unsupported | explicit unsupported |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| `3.4` and `3.5` formula prose | Equation-like displayed prose | None | Source must not be silently converted, dropped, or flattened; no equation path was qualified. |
| `4.2` | 7-column rectangular table | None | Existing table cannot be assumed to be a safe replace slot. |
| `Phụ lục 1` | 2-column rectangular table | None | Existing table has different source content/row count. |

## Unsupported components

| Content boundary | Component | Reason | User decision required |
|---|---|---|---|
| Entire document | placement into template | no qualified replacement boundary that preserves TOC/bookmarks/media | supply a blank/slot-based template or explicit approved conversion/preservation policy |
| Source omission of images | relationship/media decision | template has six prior-manuscript images; source provides no assets or instruction | authorize removal/retention/replacement and provide assets if applicable |

## Approved transformations

None.

## Coverage check

Every visible source block is assigned to the five groups above. No group has a qualified destination, so no production build is authorized.
