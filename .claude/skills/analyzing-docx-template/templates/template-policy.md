# Template mutation policy

Status: PROPOSED | APPROVED | SUPERSEDED
Policy owner/approval: `…`
Template identity/version: `…`
Last updated: YYYY-MM-DD

## Authority mode

`strict-slot` | `hybrid-scaffold` | `managed-manuscript`

## Preserved surfaces

| Surface | Anchor or inventory identity | Required post-build invariant |
|---|---|---|
| Section geometry/carriers | | |
| Headers/footers | | |
| Cover/front matter | | |
| Theme/styles/numbering | | |
| Other | | |

## Managed zones

| Zone | Start/end anchors | Operation: replace/remove/append/fill | Allowed components | Expected post-build state |
|---|---|---|---|---|

## Owned template structures

| Structure | Existing ownership | Policy action | Recipe/rehearsal required | Expected post-build state |
|---|---|---|---|---|
| TOC fields | | preserve / regenerate / remove | | |
| Heading bookmarks | | preserve / regenerate / remove | | |
| Other bookmarks | | preserve / regenerate / remove | | |
| Content-owned media/captions | | preserve / replace / remove | | |
| Template-only sections/components absent from source | | preserve / remove / generate | | |

## Source absences and generation authority

| Missing source component | Preserve, remove, or generate? | Approved source/wording | Evidence required |
|---|---|---|---|

## Rehearsal and acceptance

| Policy operation | Stable recipe | Readback/visual evidence | Qualified? |
|---|---|---|---|

## Fidelity repair authority

| Scope | Allowed repair | Forbidden repair | Maximum distinct iterations per role/issue class |
|---|---|---|---:|
| | Measured typed formatting on imported targets inside the named slot/managed zone | Global shared-style changes or preserved surfaces | 3 |

## Approval record

<!-- An analyzer may propose this document. Only an explicit user/reviewer approval makes it build authority. -->
