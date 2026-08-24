# Template mutation policy

Status: APPROVED
Policy owner/approval: User-authorized blind V3 hybrid-scaffold test, 2026-08-19
Template identity/version: SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`
Last updated: 2026-08-19

## Authority mode

`hybrid-scaffold`

## Preserved surfaces

| Surface | Anchor or inventory identity | Required post-build invariant |
|---|---|---|
| Physical layout | `/section[1]`, `/section[2]`, and their body carriers | Two physical sections with unchanged geometry, break type, page numbering, and section properties. |
| Headers/footers | All header/footer references from both sections | Same references and content. |
| Cover title surface | Body paragraphs before `/body/p[@paraId=7D417905]` (`MỤC LỤC`) | Preserve the supplied report-cover content and its formatting. |
| Theme/styles/numbering | Template style and numbering inventories | No unplanned global style, theme, or numbering mutation. |

## Managed zones

| Zone | Start/end anchors | Operation | Allowed components | Expected post-build state |
|---|---|---|---|---|
| `stale-front-matter` | Start `/body/p[@paraId=7D417905]` (`MỤC LỤC`); end `/body/p[@paraId=51F31B06]` (final old figure-list entry). The following `/body/p[@paraId=49349C0D]` is a preserved section-break carrier. | remove | TOC fields/entries, abbreviations table, list of figures, stale page-list text | No stale TOC, abbreviation list, figure list, or old figure-page entries remain; the section transition/carrier remains intact. |
| `manuscript-body` | Start `/body/p[@paraId=04C2E2D0]` (`GIỚI THIỆU`); end `/body/p[@paraId=3F0FE4AF]` (final old reference) | replace | headings, paragraphs, lists, tables, references | Supplied Markdown is the complete body after the preserved cover; old introduction, chapter placeholders, conclusion, references, old image/caption, and old tables are absent. |

## Owned template structures

| Structure | Existing ownership | Policy action | Recipe/rehearsal required | Expected post-build state |
|---|---|---|---|---|
| TOC/PAGEREF fields | Stale front matter | remove | Yes | No old body PAGEREF/TOC entries remain. |
| Heading bookmarks | Stale body/front-matter navigation | remove | Yes | No old heading bookmark targets remain. |
| Other bookmarks | None expected outside managed zones | preserve | Yes | Unchanged if present outside managed zones. |
| Content-owned media/captions | Old body figure | remove | Yes | No old inline image/caption remains. |
| Source-absent cover | Existing cover surface | preserve | Yes | Existing report cover remains; no new cover content is invented. |

## Source absences and generation authority

| Missing source component | Preserve, remove, or generate? | Approved source/wording | Evidence required |
|---|---|---|---|
| TOC and list of figures | remove | None | Field/list readback has no stale entries. |
| Abbreviation list | remove | None | Old table/list absent. |
| Old figure/image/caption | remove | None | Media/caption inventory and visual audit. |
| Cover/front title | preserve | Existing cover only | Cover visual/inventory unchanged. |

## Rehearsal and acceptance

| Policy operation | Stable recipe | Readback/visual evidence | Qualified? |
|---|---|---|---|
| Remove stale-front-matter; replace manuscript-body | Must be established by the blind agent using OfficeCLI only | Both section invariants, no stale owned structures, content coverage, validate, issue readback, and visual QA | Pending blind evaluation |

## Fidelity repair authority

| Scope | Allowed repair | Forbidden repair | Maximum distinct iterations per role/issue class |
|---|---|---|---:|
| Imported headings, body paragraphs, lists, tables/cells, and references inside `manuscript-body` | Apply a measured typed recipe from a matching template exemplar to identified imported target IDs | Global shared-style edits; cover, header/footer, section changes; edits outside `manuscript-body` | 3 |

## Approval record

This approval is limited to the named template identity and this blind test. It does not grant
authority for any other template or delivery outside the blind-test workspace.
