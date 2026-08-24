# Run log

Output: `output/style-compat-v3.docx`
Last updated: 2026-08-19

| Sequence | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---:|---|---|---|
| 1 | `officecli --version` | `1.0.144` | Capability baseline recorded. |
| 2 | `officecli help docx`, `help docx paragraph/section/markdown/bookmark` | Typed inventory, section, Markdown, and bookmark capabilities inspected | Clone and span behavior remain unproven. |
| 3 | `view stats`, `query section/field/bookmark/table`, `view outline/text` | One section, 137 body paragraphs, 2 tables, 26 fields, 0 bookmarks, 6 images | Candidate slots and preserved regions profiled. |
| 4 | `view … screenshot --grid auto` | Failed: `no_screenshot_backend` | No headless browser available; visual gate cannot run. |
| 5 | Compatibility gate | Rejected before output mutation | Slots unqualified and four figure assets absent. |

## Deviations from build plan

No mutation-phase deviation: execution stopped before mutation because the documented
preconditions failed.
