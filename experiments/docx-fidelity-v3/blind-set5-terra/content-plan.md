# Content plan

Content: `../../test-haiku/set5/noidung.md`
Last updated: 2026-08-19

## Content outline

Three level-1 groups: (1) problem overview with three level-2 children; (2) conditions, difficulties, and causes with level-2 and level-3 children; (3) recommendations with seven level-2 children. The source contains ordinary paragraphs, unordered lists, and one ordered four-item list; no tables, images, equations, code, quotes, or links.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| Overview | Source H1 `1.` through before H1 `2.` | H1, H2, body, native bullets | 1.1–1.3 | Exact source order/text |
| Assessment | Source H1 `2.` through before H1 `3.` | H1, H2, H3, body, native bullets | 2.1–2.3 | Exact source order/text |
| Recommendations | Source H1 `3.` to EOF | H1, H2, body, native bullets and ordered list | 3.1–3.7 | Exact source order/text |

## Group-to-slot mapping

| Group | Primary target slot | Physical section | Rationale |
|---|---|---:|---|
| Overview | main-manuscript | 1 | Part of one contiguous supplied manuscript. |
| Assessment | main-manuscript | 1 | Same stable replacement boundary. |
| Recommendations | main-manuscript | 1 | Same stable replacement boundary. |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| All groups | Preserve source H1/H2/H3 semantics | Template body recipe required | Native list recipe required | N/A | Inline bracketed source text retained as literal text |

## Exceptions

None beyond the source's H3 headings and final ordered list, which require their respective normal semantic components.

## Unsupported components

| Content boundary | Component | Reason | User decision required |
|---|---|---|---|
| Whole manuscript | H1/H2/H3, body and lists as a delivery set | Profile is UNSUPPORTED: no safe scoped template-formatting recipe passed rehearsal | A new qualified template/format recipe is required; no content transform can authorize build. |

## Approved transformations

| Source | Before | After | Authorization |
|---|---|---|---|
| None | — | — | No rewrites or omissions authorized. |

## Coverage check

All visible source blocks belong to one of the three groups and have a semantic target. Delivery coverage is blocked only by the profile support gate; no source block was omitted or flattened.
