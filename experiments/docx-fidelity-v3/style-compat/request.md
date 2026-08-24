# DOCX request

Status: READY
Last updated: 2026-08-19

## Original request

Implement and validate the V3 agent-native DOCX workflow against the existing `style` compatibility
fixture without modifying its original template or content.

## Intended output

- Reader and purpose: migration evidence for the agent-native DOCX workflow.
- Fidelity target: V3 `QA VERIFIED` only if all evidence gates, including visual review, pass.
- Output path: `output/style-compat-v3.docx`.

## Authorized inputs

- Template: `../../templates/style_format_template.docx`
- Content: `../../content/style_noidung.compat.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no.
- Research allowed: no.

## Decisions and ambiguities

The content names figure placeholders but supplies no image assets. The V3 policy therefore blocks
a delivery build unless they are confirmed to be textual placeholders or the required images are
provided. This is recorded before mutation rather than silently producing caption-only figures.
