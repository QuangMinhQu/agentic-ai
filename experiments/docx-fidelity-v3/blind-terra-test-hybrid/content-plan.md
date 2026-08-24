# Content plan

Content: `../clean-inputs/test-computer-vision/content.md`  
Last updated: 2026-08-19

## Content outline

Two H1 chapters (`CƠ SỞ LÝ THUYẾT`; `ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI`), eight H2 sections, two H3 subsections, eight rectangular GFM tables, and an H1 references section with thirteen reference paragraphs.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| theory | first H1 through before second H1 | H1/H2/H3, justified body, GFM tables | four H2; two H3 | Markdown headings/tables |
| ai-applications | second H1 through before references | H1/H2, justified body, GFM tables | two H2 | Markdown headings/tables |
| references | `TÀI LIỆU THAM KHẢO` through final `[13]` | H1 then individual reference paragraphs | none | supplied numbered source text |

## Group-to-placement mapping

| Group | Primary target slot/managed zone | Physical section | Policy action | Rationale |
|---|---|---:|---|---|
| all three groups | `manuscript-body`, after preserved carrier `49349C0D` | 2 | replace | complete supplied Markdown body; policy permits headings, paragraphs, tables, references |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| eight GFM tables | rectangular tables | old table and imported table targets | must retain table semantics; typed/readback and visual review required |
| thirteen references | references | old reference exemplar `3F0FE4AF` / imported targets | imported Markdown lacks a dedicated reference construct; scoped recipe required |

## Unsupported components

None identified in the supplied Markdown.

## Source absences covered by policy

| Template component absent from source | Policy decision | Approved source if generated | Placement/check |
|---|---|---|---|
| TOC/list of figures/abbreviations | remove | none | no stale entries/table/fields after build |
| old image/caption | remove | none | no media/caption after build |
| cover | preserve | existing only | unchanged pre-carrier paragraph inventory |

## Approved transformations

None. Markdown is imported unchanged.

## Coverage check

All visible source blocks are within theory, ai-applications, or references. All have the single policy-authorized primary target `manuscript-body`; tables and references have explicit exception checks.
