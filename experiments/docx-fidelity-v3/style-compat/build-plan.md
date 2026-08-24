# Build plan

Status: REJECTED
Last updated: 2026-08-19

## Inputs and output

- Template: `../../templates/style_format_template.docx`
- Template profile: `template-profile.md`
- Content plan: `content-plan.md`
- Proposed output copy: `output/style-compat-v3.docx`

## Preconditions

Rejected before mutation. `title-area` and `manuscript` are only `PROFILED`; neither has slot
rehearsal or accepted visual evidence. Four figure placeholders also lack source assets.

## Preserved invariants

The TOC/PAGEREF fields, header/footer references, sole physical section and geometry, existing
media/relationships, numbering/styles/theme, and all content outside approved replacement slots
would be preserved.

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| title-area | candidate `paraId` `6C31C263` / `36603F13` | query output copy for exact unique IDs | next structural batch |
| manuscript | candidate `paraId` `0840C8F2` / `2DB25FA8` | query output copy for exact unique IDs | next structural batch |

## Ordered mutation phases

No mutation may execute until preconditions pass. The intended order is copy/open, resolve and
rehearse anchors, remove ranges from end backwards, insert groups, re-query structure, format
exceptions, validate/readback, render/audit, save/close.

## OfficeCLI batches

None executed. A batch would be added only after the rejected compatibility gate is resolved.

## Rollback/retry rule

Discard the output copy after a failed rehearsal/batch. Amend this build plan and rerun the
affected profile/content gate before retrying.

## Execution result

No output DOCX was created. This is the correct no-silent-loss result.
