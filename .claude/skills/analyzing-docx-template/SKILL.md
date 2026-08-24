---
name: analyzing-docx-template
description: "Profile a DOCX template as a reusable V3 Markdown scaffold: physical sections, editable semantic slots, preserved regions, exemplars, and rehearsed support boundaries."
---

# Analyze a DOCX template (V3)

Create one human-readable `template-profile.md` for the exact template and OfficeCLI version.
The profile is evidence for safe scaffold editing, not a reconstruction recipe or a JSON schema.
Its only delivery result is a qualified profile plus a disposable rehearsal copy/contact sheet in
the selected work directory.

## Start here

1. Copy the template into `work/rehearsal.docx`; the original is immutable.
2. Create `request.md` from [the template](templates/request.md), then record template hash and
   `officecli --version`.
3. Read [RULE.md](RULE.md) before any mutation. If the template is populated or has no bounded
   slot, obtain or draft the required [mutation policy](templates/template-policy.md).
4. Inspect with OfficeCLI, profile ownership, slots/exemplars, rehearse every operation that a
   build will use, and write [the profile](templates/template-profile.md).
5. Return `QUALIFIED` only for rehearsed slots. Return `UNSUPPORTED` before a destructive
   mutation when an anchor, preservation boundary, or recipe cannot be proven.

## Read only what the template needs

- Always: [OfficeCLI inspection](references/officecli-inspection.md),
  [template model](references/template-model.md), [mutation authority](references/mutation-authority.md), and
  [qualification gates](references/qualification-gates.md).
- Selecting anchors or replacement boundaries: [slot and anchor design](references/slot-and-anchor-design.md).
- Recognising a cover, paper, form, appendix, or multi-section template:
  [document patterns](references/document-patterns.md).
- Establishing output role comparisons and repair scope: [visual baseline](references/visual-baseline.md).

## Required workflow

`intake → authority/policy check → help/capability check → inventory → visual/semantic inspection
→ preserved/managed map → slots → exemplars/support matrix → rehearsal → profile verdict`

Use `officecli` MCP when available; use the same CLI operation only as fallback. Record commands
and concise evidence in Markdown, never a generated JSON profile or a raw OOXML dump. Do not use
project-specific scripts, Pandoc as a DOCX writer, LibreOffice, Word automation, or ZIP/XML tools.

## Claim vocabulary

- `PROFILED`: inspected but not rehearsed; never a delivery authorization.
- `QUALIFIED`: every named slot or managed operation has stable anchors, the approved ownership
  policy, preservation checks, rehearsed recipes, and accepted visual evidence.
- `REPAIRABLE`: structure/ownership is safe and the profile provides a scoped role recipe, but
  formatting or visual matching still needs the builder's mandatory repair loop. It is not a
  delivery authorization.
- `UNSUPPORTED`: a requested slot/component has no safe, proven path. It is a boundary result,
  not permission to substitute body formatting.

V2 under `docx_fidelity_v2/` remains the rollback and optional formal-comparison bridge. It is
not part of this skill's normal workflow.
