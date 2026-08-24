# DOCX request

Status: READY
Last updated: 2026-08-19

## Original request

Run a blind end-to-end V3 DOCX evaluation using only Set 5's supplied template and Markdown. Profile the template, make an output only when V3 support gates allow it, and retain all evidence under this evaluation directory.

## Intended output

- Reader and purpose: A Vietnamese participant's completed course paper, using the supplied form/scaffold.
- Fidelity target: Preserve all template infrastructure and non-content form regions; place the complete supplied Markdown manuscript in the editable content region with native DOCX structure and template-consistent formatting.
- Output path: `output/document.docx`

## Authorized inputs

- Template: `../../test-haiku/set5/template.docx`
- Content: `../../test-haiku/set5/noidung.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no, except that template instructional placeholder material explicitly established as the replaceable manuscript slot is replaced by the supplied manuscript.
- Research allowed: no.

## Decisions and ambiguities

- The content's three level-1 headings exactly match the three template manuscript prompts. The evaluation will preserve the form/cover and the `Nội dung:` label, while testing whether the contiguous prompt-and-instruction region can safely be replaced with the complete supplied Markdown.
