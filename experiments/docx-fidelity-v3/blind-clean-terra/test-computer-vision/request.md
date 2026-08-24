# DOCX request

Status: BLOCKED
Last updated: 2026-08-19

## Original request

Run a strictly BLIND V3 DOCX fidelity evaluation of `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/template.docx` with its `content.md`. Use OfficeCLI only for DOCX work; retain evidence and report truthfully when a delivery document is not permitted.

## Intended output

- Reader and purpose: Vietnamese specialist-report reader; place the supplied computer-vision/AI manuscript into the supplied report template.
- Fidelity target: preserve template infrastructure and represent all supplied Markdown semantics without unapproved rewriting or omission.
- Output path: `output/document.docx` (not authorized: qualification failed).

## Authorized inputs

- Template: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/template.docx`
- Content: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/content.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no.
- Research allowed: no.

## Decisions and ambiguities

The template contains a cover, cached TOC, abbreviation table, list of figures, front matter, an old image/caption, placeholders, conclusion, and references. The source begins with a chapter body and references, supplies no cover/front matter/conclusion/image assets, and adds a second top-level chapter absent from the template. No authority was given to retain, delete, or replace the unmatched template regions or refresh the TOC/list of figures.
