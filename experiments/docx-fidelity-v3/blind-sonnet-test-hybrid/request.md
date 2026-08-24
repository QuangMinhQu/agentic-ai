# DOCX request

Status: READY  
Last updated: 2026-08-19

## Original request

Strictly blind end-to-end V3 DOCX evaluation of the approved hybrid-scaffold pair. Preserve cover and infrastructure; remove only stale front matter and replace only manuscript body, using OfficeCLI only.

## Intended output

- Reader and purpose: blind V3 fidelity-evaluation artifact.
- Fidelity target: preserve policy-owned infrastructure and reproduce all supplied Markdown body semantics using qualified template role recipes.
- Output path: `output/test-computer-vision-hybrid.docx`

## Authorized inputs

- Template: `../clean-inputs/test-computer-vision/template.docx`
- Policy: `template-policy.md` (approved)
- Content: `../clean-inputs/test-computer-vision/content.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no, except policy-authorized removal of source-absent stale surfaces.
- Research allowed: no.

## Mutation authority

- Requested mode: hybrid-scaffold.
- Policy approval/owner: User-authorized blind V3 hybrid-scaffold test, 2026-08-19.
- Explicit permission for TOC/bookmark/media actions: remove only stale-front-matter/body-owned instances described by the policy.
