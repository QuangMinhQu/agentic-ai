# DOCX Fidelity V3 implementation report

Date: 2026-08-19
Status: IMPLEMENTED WITH RUNTIME QUALIFICATION GATES OPEN

## Delivered

- Replaced both production DOCX skills with a Markdown-first V3 workflow and progressive-disclosure
  references.
- Added authoritative `RULE.md` files, five artifact templates, support/placement/component/QA
  contracts, and an OfficeCLI capability record for 1.0.144.
- Switched `.claude/agents/docx.md` to V3 as the default and retained `docx_fidelity_v2/` only as
  rollback/formal-comparison bridge.
- Archived V1 skill-local scripts and stale V1 references outside production skill packages.
- Added initial V3 style-compat artifacts with an independent structural inventory, semantic group
  plan, no-silent-loss compatibility gate, run log, and QA report.
- Added a policy-driven mutation-authority extension for strict slots, hybrid scaffolds, and
  managed manuscripts. It requires explicit approval and rehearsed ownership operations before a
  builder may replace stale body material or manage TOC/bookmarks/media.
- Added mandatory role-fidelity repair loops. A safe visual/formatting mismatch now produces a
  Markdown delta ledger and bounded scoped repairs, rather than an immediate rejection; renderer
  absence is explicitly a visual-environment block.

## Verified runtime facts

- OfficeCLI 1.0.144 exposes resident sessions, atomic batch, typed paragraph/section/bookmark
  operations, Markdown import, section/header-footer readback, validate, and bounded raw access.
- The style template has one physical section, 137 paragraphs, two tables, 26 fields, no
  bookmarks, and six images. Its TOC/PAGEREF fields and section/header/footer infrastructure are
  explicitly preserved in the V3 profile.
- The compatibility content is grouped as front matter, abstract, manuscript, references, and
  appendix with special-component exceptions rather than a per-block JSON binding.

## Evidence gate still open

The first recorded style-compat run lacked a screenshot backend and therefore rightly could not
qualify a slot or claim `QA VERIFIED`. Chromium was installed later and elevated-host OfficeCLI
PNG rendering was proven, but a blind sandbox may still lack access to that backend; visual QA
must record the actual runtime result. The same fixture also names four figures but provides no
image assets, so building a caption-only document would violate the no-silent-loss rule. The
recorded pre-mutation result is `REJECT`; no source input was modified.

## Required environment follow-up

1. Ensure the active execution environment can access a supported headless browser/Playwright
   backend for OfficeCLI rendering.
2. Provide the four figure assets or approve their interpretation as textual placeholders.
3. Approve and rehearse a mutation policy for `title-area`/`manuscript` on template copies, then run V3 build/QA and optional
   V2 formal bridge.
4. Run the multi-section, component, adversarial, corpus, and blind-holdout milestones only after
   those per-slot rehearsals pass. Do not retire V2 before that evidence exists.
