# Build plan

Status: EXECUTED
Last updated: 2026-08-19

## Inputs and output

- Template: `../clean-inputs/style-eseps/template.docx` SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
- Template profile: `template-profile.md` (in progress; OfficeCLI 1.0.144)
- Template policy/approval: `template-policy.md`, APPROVED
- Authority mode: managed-manuscript
- Content plan: `content-plan.md`
- Output copy: `output/document.docx`

## Preconditions

Anchors are unique on copies: start `/body/p[@paraId=6C31C263]`; end `/body/p[@paraId=7C080CD1]`. Section carrier is body `sectPr`, outside the removable content child range. Policy permits the full inclusive manuscript replacement and owned deletion of stale fields/bookmarks/media.

## Preserved invariants

One section; page geometry 21×29.7cm, margins 2/2/3/2cm; header refs `/header[3]`, `/header[2]`, `/header[1]`; footer refs `/footer[2]`, `/footer[1]`, `/footer[3]`; styles/theme/numbering untouched. No global shared-style edits.

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| whole-manuscript | replace | 137 body paragraphs, 2 tables | source-only manuscript blocks | outline/paragraph/table query |
| body TOC/PAGEREF | remove | 26 fields | 0 stale body fields; preserved header PAGE field remains | field query |
| heading bookmarks | remove | body heading bookmark spans | 0 old body bookmarks | bookmark query |
| content images/captions | remove | 6 pictures | 0 body pictures | picture query |

## Fidelity repair authority

- Scoped role formatting repair allowed by policy: yes
- Maximum distinct repair iterations per role/issue class: 3
- Visual-review environment and handoff path: `render/`; unavailable renderer yields `BLOCKED — VISUAL BACKEND`.

| Role/issue class | Template exemplar | Authorized output target scope | Expected typed/visual result |
|---|---|---|---|
| title/front matter | template title/author/affiliation exemplars | imported initial paragraphs only | centered title; centered author; italic affiliation |
| H1/H2/H3 | `0840C8F2`, `7B6CAC6A`, `2CC055AB` | imported heading IDs only | measured bold/italic, 13pt, spacing |
| body/list/reference | Normal body/list exemplars | imported body/list/reference IDs only | 13pt Times New Roman, justified, 1.3 atLeast |
| tables | template tables 1/2 | imported table paths only | shape/header/cell readback |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| whole-manuscript start | `/body/p[@paraId=6C31C263]` | exact single get | structural removal begins |
| whole-manuscript end | `/body/p[@paraId=7C080CD1]` | exact single get | structural removal begins |

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | rehearse full deletion | tables back-to-front, paragraphs by stable IDs in one atomic batch | yes | only section carrier remains |
| 2 | establish import host | `/body` typed paragraph | yes | stable host `paraId` exists |
| 3 | import source to output | `/body` markdown | yes | native headings/list/tables exist |
| 4 | remove host | its returned `paraId` only | yes | source is sole body content |
| 5 | scoped measured role repair | imported role IDs | yes | typed deltas reduced |
| 6 | save and QA | output | yes | validation/invariants |

## OfficeCLI batches

Each structural deletion/import is isolated; tables are removed back-to-front and body paragraphs are removed by stable IDs in one atomic batch. An empty body accepts a no-op Markdown import in OfficeCLI 1.0.144, so a typed neutral host is inserted before Markdown import and removed afterward by its returned stable `paraId`. Formatting repairs are individually scoped and logged in `fidelity-delta.md`.

## Rollback/retry rule

On failed rehearsal or protected-invariant regression, discard that copy and restore it from the immutable template copy. Amend this plan before retrying.

## Repair iterations

To be updated from `fidelity-delta.md`.
