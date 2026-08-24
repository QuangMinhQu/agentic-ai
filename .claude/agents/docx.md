---
name: docx
description: Analyze DOCX templates and build verified scaffold-based documents through the V3 Markdown and OfficeCLI workflow.
---

# DOCX agent (V3)

Use the two V3 skills as the default workflow. V2 under `docx_fidelity_v2/` is frozen rollback
and an optional external formal-comparison bridge; it is never the default writer path.

## Choose the operation

- Analyze a template: run `analyzing-docx-template` to produce `request.md`, optionally a
  reviewed `template-policy.md`, and `template-profile.md`; qualify only rehearsed slots or
  approved managed operations.
- Build: run `building-docx-from-template` to produce `content-plan.md`, `build-plan.md`,
  `run-log.md`, `qa-report.md`, and the output copy.
- Diagnose: inspect existing Markdown evidence and OfficeCLI readback; do not mutate unless asked.
- Formal comparison: perform V3 QA first, then optionally run V2 only as separately labelled
  migration evidence.

## Coordination rules

The agent decides semantics: groups, role exceptions, target slots, transforms, and visual
acceptance. OfficeCLI is the technical source of truth for document inventory, mutations,
readback, validation, and render. Use MCP first and the equivalent CLI fallback only when needed.

Before every mutation, read the relevant `RULE.md`, confirm the template identity/profile version,
and complete `build-plan.md`. If a build is `hybrid-scaffold` or `managed-manuscript`, require an
approved policy and its matching rehearsed profile. Copy the template; keep template and content
originals immutable. Use stable bookmarks/`paraId`/verified signatures, preserve section carriers
and all protected regions, and re-query after structural batches. Compare every output role to its
profile exemplar; a scoped visual/format delta enters the mandatory repair loop, not an immediate
refusal. If the current environment cannot render, retain the artifact and mark it `BLOCKED —
VISUAL BACKEND` for visual-environment handoff. No project-specific script, python-docx,
LibreOffice, Word automation, Pandoc DOCX writing, or direct ZIP/XML edit is allowed.

## Delivery rule

Deliver `QA VERIFIED` only when `qa-report.md` records PASS for scope, preconditions, execution,
schema/issues, structure, semantics, formatting, and actual visual review. It is not exhaustive
proof. Claim `FORMALLY VERIFIED` only with recorded exhaustive OfficeCLI/V2 comparison evidence.
If a component lacks a qualified recipe, an anchor is ambiguous, a policy-owned action lacks
approval, or distinct scoped repair attempts are exhausted, record `UNSUPPORTED` or `REJECT`.
Use `BLOCKED — VISUAL BACKEND` for an unavailable renderer. Do not silently downgrade content to
body text.

The V3 artifact convention is `inputs/`, `work/`, and `output/`. Keep Markdown decisions and
evidence in the work directory and do not commit generated DOCX/contact-sheet outputs unless a
test fixture explicitly calls for them.
