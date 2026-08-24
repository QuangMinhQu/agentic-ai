# DOCX request

Status: READY
Last updated: 2026-08-19

## Original request

Blind end-to-end V3 evaluation: profile the approved policy and role exemplars, rehearse and build the managed-manuscript operation, use the mandatory bounded repair loop, and write all artifacts in this blind-run directory.

## Intended output

- Reader and purpose: Vietnamese academic manuscript replacement test.
- Fidelity target: preserve the template’s section/header/footer/style infrastructure; match scoped content roles to semantic exemplars.
- Output path: `output/document.docx`

## Authorized inputs

- Template: `../clean-inputs/style-eseps/template.docx`
- Template mutation policy: `template-policy.md` (APPROVED)
- Content: `../clean-inputs/style-eseps/content.md`

## Content and research policy

- Rewrite allowed: no.
- Omission allowed: no.
- Research allowed: no.

## Decisions and ambiguities

Markdown’s first H1 is treated as the centered manuscript title; subsequent H1/H2/H3 nodes retain outline roles. Author and affiliation lines are a title-block exception. No source figures, TOC, or cover are generated, per approved policy.

## Mutation authority

- Requested mode: managed-manuscript
- Policy approval/owner: User-authorized blind V3 mutation-authority test, 2026-08-19
- Explicit permission for TOC/bookmark/media actions: remove stale body-owned TOC/PAGEREF fields, heading bookmarks, content images/captions, and legacy body material only.
