# Content plan

Content: `../../content/style_noidung.compat.md`
Content identity: SHA-256 `9a0eb282ba0f43477c8538d6dc7683f381e7181996abbba23cadb5f687a16456`
Last updated: 2026-08-19

## Content outline

The preamble contains a Vietnamese title, four author/affiliation pairs, and an English title.
The document then has Vietnamese and English abstracts, five top-level manuscript sections,
subsections through level 3, a reference list, and a two-column appendix. The outline was read
directly from Markdown; no Pandoc inspection was necessary.

## Semantic groups

| Group | Boundary/order | Default role policy | Child groups | Review basis |
|---|---|---|---|---|
| front-matter | lines 1–27 | title/author/affiliation/title | none | Preamble shape and template cover exemplars |
| abstract | `Tóm tắt` through English keywords | abstract body and keyword paragraph | Vietnamese and English | Explicit labels/content |
| main-manuscript | `1. Giới thiệu` through `5. Kết luận` | headings preserve hierarchy; paragraphs body | sections 1–5 | Heading tree |
| references | `Tài liệu tham khảo` through entry [5] | reference role | none | Explicit heading/bracketed entries |
| appendix | `Phụ lục 1` through final table | appendix heading and table | none | Explicit heading/table |

## Group-to-slot mapping

| Group | Primary target slot | Physical section | Rationale |
|---|---|---:|---|
| front-matter | title-area | 1 | Matches title/author/affiliation region before preserved TOC. |
| abstract | manuscript | 1 | Template places both abstracts after TOC. |
| main-manuscript | manuscript | 1 | Same physical manuscript region. |
| references | manuscript | 1 | Template reference exemplar is in its terminal manuscript region. |
| appendix | manuscript | 1 | Template appendix table is terminal content in the same section. |

## Default role policy

| Group | Heading | Body | List | Table | Reference |
|---|---|---|---|---|---|
| front-matter | title exception | n/a | n/a | n/a | n/a |
| abstract | abstract-label exception | abstract body | n/a | n/a | n/a |
| main-manuscript | preserve Markdown level | body exemplar | list recipe | table exception | n/a |
| references | reference-heading exception | n/a | n/a | n/a | reference exemplar |
| appendix | appendix-heading exception | n/a | n/a | appendix-table exception | n/a |

## Exceptions

| Content boundary | Role/component | Slot/exemplar | Placement/review basis |
|---|---|---|---|
| Preamble | author and affiliation pairs | title-area exemplars | Hyperlink/caps/italic direct formatting cannot be assumed from body. |
| `Tóm tắt` / `Abstract` / keyword lines | abstract and keywords | manuscript paragraph exemplars | Explicit semantic labels. |
| lines 61–62 | unordered list | manuscript list path | Must preserve list semantics. |
| `[Hình 1]`, `[Hình 2]`, `[Hình 4]`, `[Hình 5]` | figure/caption placeholder | none | Image assets absent; see unsupported list. |
| `[Bảng 1]` plus 5×7 table | caption/table | table caption and `/body/tbl[1]` | Shape matches 7-column template table. |
| References [1]–[5] | bibliography entries | reference exemplar | Must retain reference rather than caption/body formatting. |
| Appendix table | 2-column table | `/body/tbl[2]` | Requires table recipe/rehearsal. |

## Unsupported components

| Content boundary | Component | Reason | User decision required |
|---|---|---|---|
| Four figure placeholders | Actual image + caption pair | No image asset or qualified image recipe is provided. | Confirm textual placeholders or supply assets. |
| All delivery components | Slot mutation | Required slots are PROFILED, not QUALIFIED; visual backend unavailable. | Enable render backend and approve rehearsal. |

## Approved transformations

None. `style_noidung.compat.md` is itself an existing compatibility fixture; this V3 run makes no
further transformation.

## Coverage check

All content is covered by the five groups or by an explicit exception. The only unresolved visible
components are the four image placeholders, so the compatibility gate rejects delivery before
mutation rather than losing or inventing image content.
