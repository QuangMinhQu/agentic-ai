# OfficeCLI inspection

Run `officecli help docx`, then query help for the actual elements used by the template. Record the
OfficeCLI version with the profile. Do not reuse capability claims from an earlier version.

## Minimum inventory

```bash
officecli view template.docx outline
officecli view template.docx stats --json
officecli query template.docx section --json
officecli query template.docx paragraph --json
officecli query template.docx table --json
officecli query template.docx field --json
officecli query template.docx bookmark --json
```

Inspect pictures, headers, footers, equations, and other components only when they exist. Query
specific elements before using `dump`; use `raw` only for a bounded, documented investigation.

## What to record

- Structural counts and stable paths/`paraId` values.
- Section geometry, break type, page numbering, and header/footer reference paths.
- Field/TOC/bookmark and media inventories.
- The exact `get` readback for each candidate exemplar and its representative runs/cells.
- Render command/path and pages actually inspected.

## Visual rendering

Use the screenshot operation, not a guessed `render` command:

```bash
officecli view template.docx screenshot --grid auto --out work/template-contact.png --json
```

Run `officecli view --help` or screenshot help for page/grid options before varying it. If the
operation returns `no_screenshot_backend` or an equivalent browser error, record the exact
command/error as `BLOCKED — VISUAL BACKEND`; only then hand off the saved artifact to a permitted
visual environment. An unknown `officecli render` command is not renderer capability evidence.

OfficeCLI 1.0.144 exposes `open`, `save`, `close`, `batch`, `view`, `get`, `query`, `add`, `set`,
`remove`, `move`, `validate`, `raw`, and `raw-set`. It supports typed section readback including
geometry, page numbering, and header/footer references. These facts do not prove clone behavior,
bookmark spans, or any unqueried property; rehearse those separately.
