# DOCX request

Status: BLOCKED
Last updated: 2026-08-19

## Original request

Run a strictly BLIND V3 DOCX fidelity evaluation of `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/style-eseps/template.docx` with its `content.md`. Use OfficeCLI only for DOCX work; retain evidence and report truthfully when a delivery document is not permitted.

## Intended output

- Reader and purpose: Vietnamese academic-paper reader; place the supplied ESEP manuscript into the supplied paper template.
- Fidelity target: preserve the template infrastructure and represent all source Markdown semantics without unapproved rewriting or omission.
- Output path: `output/document.docx` (not authorized: qualification failed).

## Authorized inputs

- Template: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/style-eseps/template.docx`
- Content: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/style-eseps/content.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no.
- Research allowed: no.

## Decisions and ambiguities

No user authorization exists to replace or delete the template's field-backed TOC, heading bookmarks, or six images. The source does not supply image assets or a TOC-refresh policy.
