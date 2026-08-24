# QA report

Output: `output/document.docx` (not created)
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS (pre-build) | SHA-256 of both originals; `content-plan.md` coverage | Correct authorized inputs; no transforms/omissions. |
| 1 Capability/preconditions | FAIL | `template-profile.md` support matrix; selector rehearsal | Requested delivery components are UNSUPPORTED. |
| 2 Execution integrity | NOT RUN | `build-plan.md` | No output copy was authorized. |
| 3 Schema/issues | NOT RUN (delivery) | Rehearsal: `officecli validate` passed; `view issues --json` returned 31 non-critical issues | No delivery document exists to validate. Rehearsal issues include 27 imported body first-indent warnings, preserved blank-carrier warnings, and the pre-existing unevaluated PAGE field. |
| 4 Structural preservation | NOT RUN (delivery) | Rehearsal: sections=2, fields=2 after removal | Structural rehearsal passed but cannot substitute for delivery QA. |
| 5 Semantic structure | NOT RUN (delivery) | Rehearsal `view text` | Import preserved source headings/lists structurally; delivery gate failed first. |
| 6 Formatting readback | FAIL | Imported body readback = 11pt; template body = 14pt; selector altered 15pt cover title | No safe scoped format path. |
| 7 Visual audit | FAIL | `render/rehearsal/contact-sheet.png`, `page-1.png`; human review | Large default headings, 11pt body versus template, and trailing blank section page were not accepted. |
| 8 Delivery claim | REJECT | Gates 1, 6, 7 | No delivery DOCX. |

## Delivery claim

`REJECT`

## Limits and transformations

No source transformation. Markdown's imported headings referenced missing styles; no raw fallback, external writer, or format substitution was used. PDF export was not available, but OfficeCLI HTML PNG rendering supplied the visual audit.

## Output facts

- Pages/sections: no output; rehearsal renders six pages including a blank trailing section page.
- Visual review status: rehearsal reviewed; not accepted for delivery.
- Original template unchanged: yes.
- Original content unchanged: yes.
