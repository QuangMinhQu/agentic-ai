# Template mutation policy

Status: APPROVED
Policy owner/approval: User-authorized blind V3 mutation-authority test, 2026-08-19
Template identity/version: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
Last updated: 2026-08-19

## Authority mode

`managed-manuscript`

## Preserved surfaces

| Surface | Anchor or inventory identity | Required post-build invariant |
|---|---|---|
| Physical layout | `/section[1]` and document body section properties | One section; unchanged page geometry, columns, and section carrier/properties. |
| Headers/footers | `/header[*]`, `/footer[*]` references from `/section[1]` | Same header/footer references and content. |
| Theme/styles/numbering | Template style and numbering inventories | No unplanned global style, theme, or numbering mutation. |

## Managed zones

| Zone | Start/end anchors | Operation | Allowed components | Expected post-build state |
|---|---|---|---|---|
| `whole-manuscript` | Start `/body/p[@paraId=6C31C263]` (`AXKI: Hệ thống…`); end `/body/p[@paraId=7C080CD1]` (final empty body paragraph), both resolved on the output copy before mutation | replace | headings, paragraphs, inline formatting, lists, tables, references, appendix | All pre-existing body manuscript, front matter, TOC material, tables, captions, and content images in the inclusive range are removed; the supplied Markdown is the only body manuscript content. |

## Owned template structures

| Structure | Existing ownership | Policy action | Recipe/rehearsal required | Expected post-build state |
|---|---|---|---|---|
| TOC/PAGEREF fields | Old manuscript infrastructure | remove | Yes | No stale PAGEREF/TOC fields or cached TOC entries remain. |
| Heading bookmarks | Old manuscript infrastructure | remove | Yes | No old heading bookmark targets remain. |
| Other bookmarks | None expected by intake; preserve if found outside the managed zone | preserve | Yes | Unchanged outside managed zone. |
| Content-owned media/captions | Old manuscript figures | remove | Yes | No old inline image relationships or figure captions remain. |
| Template-only material absent from source | Old cover/title/author text and stale list material | remove | Yes | Supplied Markdown owns the visible manuscript body. |

## Source absences and generation authority

| Missing source component | Preserve, remove, or generate? | Approved source/wording | Evidence required |
|---|---|---|---|
| Table of contents | remove | None | Field/readback shows no stale TOC/PAGEREF material. |
| Figures/images/captions | remove | None | Relationship/caption inventory and visual audit. |
| Separate cover page | remove | None | Visual audit confirms the Markdown title/author content begins the manuscript normally. |

## Rehearsal and acceptance

| Policy operation | Stable recipe | Readback/visual evidence | Qualified? |
|---|---|---|---|
| Whole-manuscript replacement | Must be established by the blind agent using OfficeCLI only | Sections/header-footer/style inventories, body coverage, validate, issue readback, and visual QA | Pending blind evaluation |

## Fidelity repair authority

| Scope | Allowed repair | Forbidden repair | Maximum distinct iterations per role/issue class |
|---|---|---|---:|
| Imported headings, body paragraphs, lists, table/cell content, references, and appendix inside `whole-manuscript` | Apply a measured typed recipe from a matching template exemplar to the identified imported target IDs | Global shared-style edits; header/footer/section changes; edits outside `whole-manuscript` | 3 |

## Approval record

This approval is limited to the named template identity and this blind test. It does not grant
authority for any other template or delivery outside the blind-test workspace.
