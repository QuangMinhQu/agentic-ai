# Visual baseline and repair eligibility

## Purpose

A profile must provide more than a style name. For every role that a build may create, capture a
template exemplar that lets a later builder diagnose a visual mismatch: exact OfficeCLI path,
typed readback, a rendered page/crop when rendering is available, and the semantic reason it is
the comparison target.

Compare roles, not whole documents pixel-for-pixel. A manuscript with new text naturally
repaginates; its H2/body/table-header/reference roles must nevertheless match the corresponding
template exemplars unless the policy records an accepted difference.

## Repair eligibility

A role is `REPAIRABLE` when all are true:

1. The output targets are inside an approved managed zone or explicit strict slot.
2. The template has a semantic exemplar and typed property readback.
3. The profile records an OfficeCLI mutation/readback recipe for the role.
4. The recipe has a scope that cannot alter preserved surfaces or unrelated output roles.

For example, an imported H2 may be repaired using a measured H2 exemplar only on imported H2
paragraph IDs inside the managed zone. Editing every paragraph with a shared `Normal` style is
not a scoped repair when a cover or header also uses that style.

## Required baseline record

For each body, heading, list, table-header/table-cell, caption, reference, and approved exception
record:

| Item | Required evidence |
|---|---|
| Semantic role | Why this exemplar is the correct comparison target |
| Structural target | Stable template path and expected output target scope |
| Typed baseline | Fonts in every relevant slot, size, color, emphasis, alignment, spacing, indents, pagination flags, table/cell properties as applicable |
| Visual baseline | Render page/crop or `VISUAL BACKEND BLOCKED` with exact environment error |
| Repair recipe | Measured OfficeCLI operation and post-mutation readback |

If the renderer is unavailable, capture the typed baseline and continue capability/rehearsal work.
The profile's visual status is `BLOCKED`, not `UNSUPPORTED`; a later visual environment must
finish the visual comparison before any delivery claim.

## Classification

- `MATCHED`: typed/readback and visual comparison accepted.
- `REPAIRABLE`: a scoped role mismatch exists or visual proof is pending, but a safe recipe is
  available. It requires the builder's repair loop; it is not delivery authorization.
- `UNSUPPORTED`: no safe target scope, exemplar, write/readback recipe, or authority exists.

Never use a style name, a generic Markdown heading, or a successful import as a visual match.
