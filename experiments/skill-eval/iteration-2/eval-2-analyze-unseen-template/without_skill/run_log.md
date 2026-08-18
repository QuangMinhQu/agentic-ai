# Run Log — analyze-unseen-template (without_skill)

Date: 2026-08-11
Task: analyse `style_format_template.docx` and produce a template contract
(Markdown) plus a role map (`<template>.map.json`) from first-hand analysis
only. Constraint: no reading of anything under `.opencode/`, no copying the
existing map beside the template. Tools available: `officecli`, `pandoc`,
standard shell tools. No network, no GPU.

All commands below were run from
`/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-2/eval-2-analyze-unseen-template/without_skill/outputs/`
unless otherwise noted.

---

## 1. Setup

```
mkdir -p .../without_skill/outputs/
cp /home/minhquang/research/agentic-ai/experiments/templates/style_format_template.docx ./style_format_template.docx
md5sum ./style_format_template.docx /home/minhquang/research/agentic-ai/experiments/templates/style_format_template.docx
```

Output: both files hashed to `ab62b4f524dc5154822a233e4292de88` — copy is
byte-identical to the source. Source template was NOT modified (verified by
re-hashing the original path after the whole session, see final section).

Directory listing at `experiments/templates/` (observed only, not read) also
showed a `style_format_template.map.json` and `.pick.json` sitting beside the
template — these were deliberately NOT opened, per the task constraint of
producing an independent map from scratch.

`officecli --help` and `pandoc --version` confirmed both tools are on PATH.
