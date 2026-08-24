# Build plan

Status: EXECUTED (visual handoff blocked)  
Last updated: 2026-08-19

## Inputs and output

- Template: `../clean-inputs/test-computer-vision/template.docx`
- Template profile: `template-profile.md` (in progress; must qualify the policy operation)
- Template policy/approval: `template-policy.md`, APPROVED
- Authority mode: hybrid-scaffold
- Content plan: `content-plan.md`
- Output copy: `output/test-computer-vision-hybrid.docx`

## Preconditions

Template SHA-256 must be `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`; OfficeCLI must be 1.0.144. Both policy boundaries resolve uniquely. The section-break carrier `49349C0D` and cover are read-only.

## Preserved invariants

Two sections, their geometry/break/page numbering and header/footer references; paragraphs preceding `7D417905` (cover); carrier `49349C0D`; global theme/styles/numbering. No shared-style mutation.

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| stale-front-matter | remove `7D417905` through `51F31B06`, including table | 17 PAGEREF + stale text/table | no stale items; carrier retained | outline, fields, table/paragraph query |
| manuscript-body | replace `04C2E2D0` through `3F0FE4AF` | old headings/body/image/reference bookmarks | all source blocks in order; old content absent | outline/text/query |
| stale fields/bookmarks/media | remove only while deleting owned zones | 17 fields; old navigation/bookmark spans; 1 image | stale PAGEREF/heading bookmarks and old image gone; header/footer page fields preserved | query field/bookmark/media |

## Fidelity repair authority

- Scoped role formatting repair allowed by policy: yes, imported targets inside `manuscript-body` only.
- Maximum distinct repair iterations per role/issue class: 3.
- Visual-review environment and handoff path: `render/`; currently uses required OfficeCLI screenshot operation.

| Role/issue class | Template exemplar | Authorized output target scope | Expected typed/visual result |
|---|---|---|---|
| headings/body/tables/references | profile-recorded old body exemplars | imported paths after carrier | measured role-equivalent properties only |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| stale-front-matter | `7D417905` to `51F31B06`; protected next `49349C0D` | unique paragraph `get` plus outline | removal batch completes |
| manuscript-body | `04C2E2D0` to `3F0FE4AF`; protected predecessor `49349C0D` | unique `get` plus outline | removal batch completes |

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | rehearsal copy: remove only two policy zones | fixed paraIds/table path; never carrier | yes | cover/carrier/sections unchanged |
| 2 | rehearsal copy: import original Markdown | `/body`, `markdown src=...content.md` | yes | source outline/tables/references present |
| 3 | production repeat of rehearsed operations | same recipe on output copy | yes | same structural result |
| 4 | scoped repair loop if imported roles differ | imported target IDs only | yes | no protected invariant regression |

## Rollback/retry rule

On an unrecoverable batch or protected-invariant regression, discard that copy; amend this plan before retry. No global-style repair.

## Repair iterations

Iteration 1 applied the measured Normal-body direct properties to all 65 imported target IDs only. A residual-target query returned 0 format findings; sampled readback matches the body exemplar. Visual acceptance remains blocked by the required screenshot backend.

## Execution result

The rehearsal operation was completed on a template copy and the delivery output was independently validated/read back. Cover, section carrier, sections, and headers/footers were not edited. All safe typed repairs are complete; the output is held only for visual QA. Delivery claim is `BLOCKED — VISUAL BACKEND`.
