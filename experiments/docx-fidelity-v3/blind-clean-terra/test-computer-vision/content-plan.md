# Content plan

Content: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/content.md`
Last updated: 2026-08-19

## Content outline

Three top-level groups: `CƠ SỞ LÝ THUYẾT` (four H2 groups, two H3 groups, five tables), `ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI` (two H2 groups, four tables), and `TÀI LIỆU THAM KHẢO` (13 references). All nine tables are rectangular with three or four columns.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| Theory chapter | first H1 through before `ỨNG DỤNG…` | actual H1/H2/H3 + body | data importance, challenges, applications, traditional generation | heading tree/source order |
| AI applications chapter | `ỨNG DỤNG…` through before references | actual H1/H2 + body | edge AI; RAG/governance | heading tree/source order |
| References | `TÀI LIỆU THAM KHẢO` through [13] | heading/reference | none | source order |

## Group-to-slot mapping

| Group | Primary target slot | Physical section | Rationale |
|---|---|---:|---|
| Theory chapter | No qualified slot | 2 | Existing selective placeholders cannot contain the full chapter and cross protected bookmarks/media. |
| AI applications chapter | No qualified slot | 2 | Template has no corresponding chapter/TOC structure. |
| References | No qualified slot | 2 | Existing single stale reference paragraph has no proven bounded replacement region. |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| All groups | unsupported pending qualified slot/TOC policy | unsupported pending qualified slot | none in source | explicit unsupported | explicit unsupported |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| Nine source tables | rectangular 3/4-column data tables | None | Template's only table is an unrelated 2x11 abbreviations table; no table recipe was rehearsed. |
| Existing source-template media mismatch | old template image/list entry versus none in source | None | Must not silently retain stale semantic content or remove media unapproved. |

## Unsupported components

| Content boundary | Component | Reason | User decision required |
|---|---|---|---|
| Whole source | document placement | no complete qualified slot; mismatch with front matter/TOC/list figures/conclusion | provide a blank/slot-based template or define retention/replacement policy |
| All source headings | TOC/bookmark update | existing caches/targets do not correspond to source hierarchy; refresh path unproven | authorize/define TOC/bookmark strategy |
| Nine source tables | table placement/formatting | no compatible exemplar or proven writer/readback path | provide/add a table scaffold and authorize a targeted rehearsal |

## Approved transformations

None.

## Coverage check

Every visible source block belongs to Theory, AI applications, or References. Each group lacks a qualified target, hence no production build is authorized.
