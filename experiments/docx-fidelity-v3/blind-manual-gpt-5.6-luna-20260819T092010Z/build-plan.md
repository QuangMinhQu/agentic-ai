# Build plan

Status: EXECUTED
Last updated: 2026-08-19

## Inputs and output

- Template: `inputs/template.docx` (immutable)
- Template profile: `template-profile.md` (QUALIFIED, exact SHA-256 and OfficeCLI 1.0.144)
- Template policy/approval: `inputs/template-policy.md` (APPROVED)
- Authority mode: `hybrid-scaffold`
- Content plan: `content-plan.md`
- Output copy: `output/document.docx`

## Preconditions

- Inputs are immutable copies in `inputs/`; originals and skills are not modified.
- Policy anchors resolve uniquely on the output copy before mutation.
- Rehearsal qualified end-to-start removal, carrier preservation, Markdown insertion, validation, readback, and render.
- Content contains only qualified headings, paragraphs, lists/references, and GFM tables.
- No raw fallback, global style edit, cover/header/footer/section mutation, or semantic rewrite is permitted.

## Preserved invariants

Preserve cover content/formatting before `7D417905`; two sections, geometry, break type, page numbering, carriers, header/footer references/content; theme/styles/numbering inventories; non-owned bookmarks; and policy-preserved fields/media outside managed zones.

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| stale-front-matter | remove | para range `7D417905`–`51F31B06`, stale fields/table/media/bookmarks | no stale TOC, abbreviation list, figure list, or old figure entries; carrier `49349C0D` remains | post-remove query/readback |
| manuscript-body | replace | para range `04C2E2D0`–`3F0FE4AF`, old body/table/media/bookmarks | exact supplied Markdown content/order; old body structures absent | post-import outline/text/table query |
| fields/bookmarks/media | policy-owned remove/preserve | 17 fields, heading bookmarks, 1 image | only header/footer PAGE fields and non-owned preserved items remain | field/bookmark/media query |

## Fidelity repair authority

- Scoped role formatting repair allowed by policy: yes
- Maximum distinct repair iterations per role/issue class: 3
- Visual-review environment and handoff path: local OfficeCLI screenshot; if unavailable, preserve output and report exact `BLOCKED — VISUAL HOST PERMISSION` error.

| Role/issue class | Template exemplar | Authorized output target scope | Expected typed/visual result |
|---|---|---|---|
| H1/H2/H3 | profile exemplars | imported heading IDs inside manuscript-body | matching font, size, emphasis, alignment, spacing, numbering |
| body | `/body/p[@paraId=3B91656F]` | imported prose IDs inside manuscript-body | 14pt TNR, justified, 4pt before, 1.5x, first-line indent |
| list/reference | `/body/p[@paraId=3F0FE4AF]` | imported reference/list IDs inside manuscript-body | ordered/list geometry and typed font/spacing |
| table | `/body/tbl[1]` | imported table IDs inside manuscript-body | table text/order and bounded geometry repair only |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| stale-front-matter | `7D417905` to `51F31B06` | unique paraId queries on output copy | before structural batch |
| section carrier | `49349C0D` | unique paragraph query with sectionBreak | throughout |
| manuscript-body | `04C2E2D0` to `3F0FE4AF` | unique paraId queries on output copy | before structural batch |

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | copy/open output and snapshot | file copy; paraId/section queries | yes | exact baseline inventory |
| 2 | remove stale front matter/body | qualified paraId paths, end backwards | yes | carrier/sections preserved, owned stale items gone |
| 3 | import complete Markdown after carrier | `/body` plus `--after` carrier | yes | all source groups and tables present |
| 4 | save/close and independent QA | output path | n/a | validate, issues, fields, sections, text, typed roles |
| 5 | bounded repairs if deltas exist | target IDs only | yes | delta reduced without protected regression |

## OfficeCLI batches

1. Batch A: the qualified 41-element end-to-start removal from rehearsal, repeated on output after resolving anchors. The exact command/result is recorded in `run-log.md`; no numeric indexes are used.
2. Batch B: `officecli add output/document.docx /body --type markdown --prop src=inputs/content.md --after '/body/p[@paraId=49349C0D]' --json`.
3. Batch C: only amended, typed, target-ID repairs written below in this plan before execution.

## Rollback/retry rule

If an anchor is ambiguous, a batch fails, a preserved invariant changes, or content coverage fails, discard `output/document.docx`, amend this plan, and restart from the immutable template copy. Never repair by global style mutation.

## Repair iterations

### Iteration 1 — body first-line indent

- State: PLANNED before mutation.
- Evidence: output `issues --json` reports `Body paragraph missing first-line indent` for imported paragraph IDs `7A7499D4` through `7A749B76` (the complete issue-listed target set); the qualified body exemplar `/body/p[@paraId=3B91656F]` reads `firstLineIndent=28.35pt`.
- Hypothesis: Markdown import created native body paragraphs with the correct font/spacing but omitted the body role's direct first-line indent.
- Bounded mutation: set `firstLineIndent=28.35pt` only on the issue-listed imported paragraph IDs inside `manuscript-body`; no headings, tables, cover, headers/footers, sections, or shared styles. OfficeCLI batch syntax is `props:{"firstLineIndent":"28.35pt"}` (the first attempted `prop` key was rejected before any mutation and is not counted as an iteration).
- Expected post-readback: issue-listed body paragraphs read `firstLineIndent=28.35pt`; section/cover/header/footer/field/bookmark/media invariants unchanged; validation remains error-free; affected screenshots improve indentation without unrelated changes.
- Limit: one distinct iteration for this issue class; rollback if readback or protected invariant regresses.
- Result: 65 exact issue-listed targets were updated successfully by the corrected OfficeCLI batch; representative first readback and final issues query confirmed the missing-indent defects disappeared, with no protected regression.

## Execution result

Structural build and one bounded role repair completed. Output was saved/closed, independently re-queried, validated, rendered, and visually inspected. Final delivery claim is recorded in `qa-report.md`.
