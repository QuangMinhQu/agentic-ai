# DOCX request

Status: READY
Last updated: 2026-08-19

## Original request

Perform a strictly blind end-to-end V3 DOCX evaluation of the supplied ESEP template, Markdown, and approved policy. Use OfficeCLI only; qualify the policy-owned operation before a delivery build; otherwise retain only a rehearsal artifact.

## Intended output

- Reader and purpose: blind V3 fidelity-test delivery for the supplied Vietnamese/English ESEP manuscript.
- Fidelity target: preserve the template's physical infrastructure and replace only the policy-owned manuscript surface with all supplied Markdown.
- Output path: `output/ESEP-style-eseps.docx` only if all V3 gates pass.

## Authorized inputs

- Template: `../clean-inputs/style-eseps/template.docx`
- Template mutation policy: `template-policy.md` (reference copy of the supplied approved policy)
- Content: `../clean-inputs/style-eseps/content.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no.
- Research allowed: no.

## Mutation authority

- Requested mode: managed-manuscript.
- Policy approval/owner: APPROVED; User-authorized blind V3 mutation-authority test, 2026-08-19.
- Explicit permission for TOC/bookmark/media actions: remove only stale TOC/PAGEREF fields, heading bookmarks, and content-owned figures/captions within the named managed zone; preserve everything else listed by policy.
