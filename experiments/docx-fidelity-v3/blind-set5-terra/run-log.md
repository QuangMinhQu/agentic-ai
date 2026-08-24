# Run log

Output: `output/document.docx` (not created)
Last updated: 2026-08-19

| Sequence/time | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---|---|---|---|
| 1 | Copy immutable template to `work/rehearsal.docx`; SHA-256; `officecli --version` | Template `a8cfc…b781`; OfficeCLI 1.0.144 | Originals not mutated. |
| 2 | `view outline/stats`, `query section/paragraph/table/field/bookmark` | 2 sections, 30 body paragraphs, 1 table, 2 fields, 0 bookmarks | Candidate main-manuscript boundary identified. |
| 3 | First resident open under restricted sandbox | SocketException permission denied | Retried with approved elevated OfficeCLI local session. |
| 4 | Standalone import tests | In-memory success did not persist across invocation | Rehearsal method amended to explicit `open → mutation → close`. |
| 5 | `open`/Markdown add/`close` on `rehearsal-close.docx` | Committed imported paragraphs `7D07BB9E` through `7D07BC58` | Import warned that Heading1/2/3 styles do not exist. |
| 6 | One OfficeCLI batch removing old slot from end backwards; close; validate/readback | 19/19 removes succeeded; validation passed; sections=2, fields=2, tables=0 | Carrier `43FAD936` retained. |
| 7 | Scoped-format capability rehearsal: `set … /body/p[style=Normal] --prop size=14pt` | Also changed preserved cover title `068AF194` from 15pt to 14pt | Unsafe selector; no delivery use. |
| 8 | OfficeCLI screenshot render and human review | Contact sheet + page 1 PNG created | Main body is visibly default/smaller than template exemplar; headings oversized; blank trailing preserved section page visible. PDF export unavailable. |
| 9 | Final rehearsal issue check | 31 non-critical issues; 27 are imported-body first-indent warnings | Also reports preserved blank carriers and unevaluated PAGE field. |
| 10 | Delivery gate | REJECT | `output/document.docx` intentionally not created. |

## Deviations from build plan

None. The build plan was rejected before a delivery copy was made.
