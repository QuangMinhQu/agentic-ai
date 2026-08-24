# Run log

Last updated: 2026-08-19

| Step | Command/action | Result |
|---:|---|---|
| 1 | Copied immutable template to `work/rehearsal.docx`; recorded SHA-256 and `officecli --version` | Copy matches template hash; OfficeCLI 1.0.144. |
| 2 | `officecli help docx`, plus paragraph/section/bookmark/table/query/view help | Capability checks recorded; no untested operation used. |
| 3 | `view outline`, `view stats --json`, `query section/paragraph/table/field/bookmark/picture/header/footer --json` | Found populated paper, single section, 26 fields, bookmark-bearing headings, 2 tables, 6 images, and header/footer refs. |
| 4 | `get` on representative headings and `view issues --json` | Confirmed heading-local bookmark spans and pre-existing template warnings. |
| 5 | Attempted `view rehearsal.docx screenshot --grid auto` | Not available: OfficeCLI reports no headless browser/Playwright Chromium. No render was produced. |
| 6 | `officecli validate work/rehearsal.docx` | Passed, no errors; rehearsal remains an unmodified copy (same SHA-256 as template). |
| 7 | Reached qualification gate | Stopped before destructive rehearsal because no preservation-safe manuscript slot was provable. |

No DOCX mutation was executed after copying the rehearsal. No output document exists.
