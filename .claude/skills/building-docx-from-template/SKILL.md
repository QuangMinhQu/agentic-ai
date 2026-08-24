---
name: building-docx-from-template
description: "Build a DOCX by placing semantic Markdown content groups into qualified template slots through OfficeCLI, with Markdown plans and evidence-based QA."
---

# Build DOCX from a template (V3)

Build on a copy of a qualified template. The source of truth is a reviewed set of Markdown
artifacts: `request.md`, `template-profile.md`, `content-plan.md`, `build-plan.md`, `run-log.md`,
`fidelity-delta.md`, and `qa-report.md`. OfficeCLI is the sole DOCX engine.

## Start here

1. Read the request, exact template profile, content, and [RULE.md](RULE.md).
   For `hybrid-scaffold` or `managed-manuscript`, also require an approved `template-policy.md`.
2. Create a group-level [content plan](templates/content-plan.md); do not default to a decision
   for every paragraph.
3. Check each component against the profile's support matrix before copying or opening the output.
4. Write a complete [build plan](templates/build-plan.md) before every mutation.
5. Execute only the plan on a template copy, then complete the run log and [QA report](templates/qa-report.md).

## Read only what the input needs

- Always before a build: [input normalization](references/input-normalization.md),
  [content grouping](references/content-grouping.md),
  [placement and mutation](references/placement-and-mutation.md), and [QA gates](references/qa-gates.md).
- When authority exceeds strict slots: [mutation-authority execution](references/mutation-authority-execution.md).
- When output formatting or visual review differs from an exemplar: [mandatory repair loop](references/repair-loop.md).
- When selecting or executing an OfficeCLI mutation: [OfficeCLI recipes](references/officecli-recipes.md).
- When content includes a special component: [component support](references/component-support.md).

## Required workflow

`read contract/policy → inspect/normalize content → group → map groups to slots or managed zones
→ compatibility gate → plan → mutate copy → independent readback → render/audit → diagnose delta
→ mandatory scoped repair loop → re-check → deliver`

Use OfficeCLI MCP first and the matching CLI fallback second. Keep one resident document session
when practical; use 1–3 coherent atomic batches, re-query anchors after structural changes, and
save/close before outside tools inspect the output. Pandoc may inspect or normalize Markdown; it
must never write the delivery DOCX.

## Delivery claims

- `QA VERIFIED`: Gates 0–7 in `qa-report.md` pass, including actual visual review. This is
  representative formatting/readback assurance, not exhaustive proof.
- `FORMALLY VERIFIED`: `QA VERIFIED` plus recorded exhaustive machine evidence from OfficeCLI or
  the V2 bridge.
- Otherwise, use `REJECT`, `UNSUPPORTED`, or `NOT RUN` honestly. Never silently omit, rewrite,
  flatten, or move content merely to make a document build.
- Use `BLOCKED — VISUAL BACKEND` when a renderer is unavailable. Preserve the repair artifact for
  a visual-review environment; do not mislabel an environment failure as template unsupported.

V2 remains available at `docx_fidelity_v2/` for migration comparison only; no V2 script belongs
in the default V3 build path.
