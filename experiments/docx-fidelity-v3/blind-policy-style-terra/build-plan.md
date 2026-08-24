# Build plan

Status: REJECTED
Last updated: 2026-08-19

## Inputs and output

- Template: `../clean-inputs/style-eseps/template.docx`, SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`.
- Template profile: `template-profile.md` (pending qualification).
- Template policy/approval: `template-policy.md`, APPROVED.
- Authority mode: `managed-manuscript`.
- Content plan: `content-plan.md`.
- Rehearsal copy: `work/rehearsal.docx`; delivery copy is forbidden until qualification passes.

## Preconditions

Re-resolve paragraph anchors `6C31C263` and `7C080CD1` on the rehearsal copy; verify `p[1]..p[137]` and `tbl[1]..tbl[2]`; snapshot policy inventories; use one OfficeCLI batch to remove body tables and body paragraphs from end to start, then import the original Markdown at `/`; save/close and independently read back. This ordered mixed-child replacement is the candidate recipe, not yet qualified.

## Preserved invariants

One physical section with 21×29.7cm A4 geometry, margins/columns/grid unchanged; header references `/header[1]`, `/header[2]`, `/header[3]`; footer references `/footer[1]`, `/footer[2]`, `/footer[3]`; unchanged header/footer content; no global styles, numbering, or theme mutation.

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| `whole-manuscript` | replace | 137 direct body paragraphs, 2 body tables | Original Markdown only | Body/outline query |
| TOC/PAGEREF | remove | 26 fields: 25 PAGEREF + 1 header PAGE | Only header PAGE remains | Field query |
| Heading bookmarks | remove | No bookmark query matches; 25 PAGEREF instructions target old `_Toc…` names | No old target or TOC material | Bookmark/field query |
| Content media/captions | remove | 6 inline body pictures, 2 tables | No inline body pictures or old captions | Picture/query/render |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| `whole-manuscript` start | `/body/p[@paraId=6C31C263]` | Unique direct body paragraph, confirmed by `get` | Structural replacement batch starts |
| `whole-manuscript` end | `/body/p[@paraId=7C080CD1]` | Unique final direct body paragraph, confirmed by `get` | Structural replacement batch starts |

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | Rehearsal preflight | anchors, sections, fields, bookmarks, pictures, tables | Yes | Matches recorded preflight inventory |
| 2 | Exact managed replacement | `/body/tbl[2]`, `/body/tbl[1]`, `/body/p[137]`…`/body/p[1]`, then `/` markdown add | Yes | Source content, no owned stale structures |
| 3 | Save/close and independent QA | `validate`, `issues`, inventory, outline, render | Yes | All qualification gates pass |

## OfficeCLI batches

The precise batch is constructed only from the proven direct body counts: remove tables from index 2 to 1, remove direct paragraphs from index 137 to 1, then `add` Markdown with parent `/`, type `markdown`, and `src=../clean-inputs/style-eseps/content.md`. No raw mutation, cloning, or non-OfficeCLI DOCX writer is permitted.

## Rollback/retry rule

If any mutation, inventory comparison, validation, or visual gate fails, retain `work/rehearsal.docx` only as evidence; do not create a delivery DOCX. No retry may change this plan without an amended plan and new preflight.

## Execution result

The rehearsal batch completed 140/140 OfficeCLI actions and structurally conformed to the approved
policy. Delivery was rejected because OfficeCLI screenshot rendering failed (`No headless browser
available`), so the required visual inspection and qualification could not occur.
