# OfficeCLI recipes

Run `officecli help docx` and element-specific help before using a recipe. Prefer MCP responses;
the CLI equivalents below are fallback examples.

## Resident session and batch

```bash
officecli open output.docx
officecli batch output.docx --commands '[{"command":"query","selector":"paragraph"}]'
officecli save output.docx
officecli close output.docx
```

Keep an atomic batch to one purpose, such as replacing a main slot or formatting references. Record
batch commit/rollback and warnings in `run-log.md`. Re-query after it alters structure.

## Markdown group

```bash
officecli add output.docx /body --type markdown --prop src=work/main-manuscript.md
```

The import creates native blocks and returns only the first block path. Use it for a pre-probed,
supported group; then query inserted blocks before formatting. Before relying on `--before` or
`--after` for a multi-block import, rehearse that exact behavior on the template copy. Otherwise
use typed insertion/move through stable IDs.

## Typed, clone, and raw

Use typed paragraph/table/equation/etc. insertion for special roles. Clone (`--from`) only after
a template-specific rehearsal proves it does not duplicate prohibited child objects. Use `raw-set`
only after DOM inadequacy, a bounded inspected target, recorded XPath/action, rehearsal, and
post-change validate/readback/render. Raw is never a shortcut around an unknown semantic choice.

## Visual audit

```bash
officecli view output.docx screenshot --grid auto --out render/contact-sheet.png --json
```

Use this operation for the template baseline, each repair iteration, and final output. Request
page-specific screenshots only after checking the current OfficeCLI help. Do not test an invented
`render` subcommand. If `screenshot` itself reports an unavailable browser/backend, preserve the
output and delta ledger and use `BLOCKED — VISUAL BACKEND` with the exact error.
