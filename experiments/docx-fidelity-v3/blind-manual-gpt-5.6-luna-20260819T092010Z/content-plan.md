# Content plan

Content: `inputs/content.md`
Last updated: 2026-08-19

## Content outline

- H1 `CƠ SỞ LÝ THUYẾT`
  - H2 data importance; data challenges; application domains; traditional image-data generation
    - H3 manual collection; data augmentation
- H1 `ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI`
  - H2 edge AI/SLM; RAG, knowledge management, and responsible AI
- H1 `TÀI LIỆU THAM KHẢO`
  - 13 reference paragraphs

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| theory | source H1 through before second H1 | H1/H2/H3 and body | data tables, manual/augmentation subsections | heading tree and source order |
| applications | second H1 through before references | H1/H2 and body | SLM/RAG tables | heading tree and source order |
| references | references H1 through EOF | H1 plus reference/list paragraphs | none | 13 source entries, no omission |

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| theory | `manuscript-body` | 2 | replace | complete body source begins with theory |
| applications | `manuscript-body` | 2 | replace | continuous manuscript body |
| references | `manuscript-body` | 2 | replace | source references are complete body tail |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| theory | Markdown heading level | body exemplar | native Markdown list if present | GFM table, typed readback | n/a |
| applications | Markdown heading level | body exemplar | native Markdown list if present | GFM table, typed readback | n/a |
| references | H1 exemplar | n/a | ordered/reference recipe | n/a | List Paragraph measured exemplar |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| table blocks at source lines 34–38, 60–65, 86–90, 109–114, 131–137, 149–153, 159–163, 181–186, 192–197 | GFM tables | `manuscript-body`; `/body/tbl[1]` baseline | table count/order and cell text readback |
| lines 212–236 | references | `manuscript-body`; List Paragraph exemplar | 13 entries, source text exact |

## Unsupported components

None detected in source. No source images, equations, fenced code, or Markdown hyperlinks are present.

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| stale TOC/list of figures | remove | none | field/list inventory empty in managed range |
| abbreviation list | remove | none | stale table/list absent |
| old figure/image/caption | remove | none | media/caption inventory absent |
| cover/front title | preserve | existing cover | cover before `7D417905` invariant |

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| Markdown content | Markdown syntax | native OfficeCLI paragraphs/headings/lists/tables | qualified OfficeCLI Markdown import; no semantic rewrite |

## Coverage check

All 11 headings, every prose paragraph, all 9 GFM tables, all list-like/reference paragraphs, and the 13 reference entries are covered by `theory`, `applications`, or `references` groups and the table/reference exceptions. No orphan, omission, research, or rewrite is authorized.
