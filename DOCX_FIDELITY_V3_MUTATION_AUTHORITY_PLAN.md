# DOCX Fidelity V3 mutation-authority plan

Date: 2026-08-19
Status: IMPLEMENTED

## Repair-loop extension (implemented 2026-08-19)

The initial mutation-authority policy controls *where* the builder may act. The V3 skills now also
require it to repair a visual or formatting mismatch when that target is policy-authorized and has
a measured exemplar. The analyzer records visual baselines and marks safe role mismatches
`REPAIRABLE`; the builder creates `fidelity-delta.md`, applies up to three distinct scoped repair
iterations, and rechecks structure/readback/render after each one. A missing renderer is now
`BLOCKED — VISUAL BACKEND`, not a template rejection. `REJECT` requires recorded termination
evidence: no safe scope/recipe, protected-invariant regression, or exhausted distinct repairs.

## Objective

Allow V3 to build from populated templates without treating their existing manuscript content as
immutable infrastructure, while retaining proof-based protection for all surfaces the user wants
to preserve.

## Implementation plan and outcome

| Step | Outcome | Status |
|---|---|---|
| Define authority modes | Added `strict-slot`, `hybrid-scaffold`, and `managed-manuscript` with explicit ownership boundaries. | Complete |
| Add an approval contract | Added `templates/template-policy.md`; unapproved proposals cannot authorize a build. | Complete |
| Qualify managed zones | Analyzer now inventories protected/managed structures and rehearses exact remove, replace, regenerate, and removal operations. | Complete |
| Execute policy safely | Builder now requires approved policy + matching qualified profile and snapshots before/after ownership inventories. | Complete |
| Treat Word infrastructure deliberately | TOC, bookmarks, content-owned media, template-only material, and source absences receive explicit preserve/regenerate/remove/generate decisions. | Complete |
| Strengthen QA | Gate 4 is now structural policy conformance and includes targeted visual checks for every managed boundary/regenerated surface. | Complete |
| Update routing/templates | V3 agent, request, content plan, build plan, run log, profile, and QA templates now carry policy evidence. | Complete |

## Decision model

| Authority mode | Appropriate template | Build behavior |
|---|---|---|
| `strict-slot` | Form or template with bounded placeholders | Replace only explicit slots; default when there is no approved policy. |
| `hybrid-scaffold` | Cover/front matter preserved, manuscript body rebuilt | Replace named zones and preserve the named surfaces around them. |
| `managed-manuscript` | Reusable paper/report template populated with stale example material | Rebuild the declared manuscript body; preserve physical layout and any separately protected surfaces. |

## Non-negotiable safeguards

1. Policy widening is explicit user/reviewer approval, never an agent inference.
2. No policy action may cross a section carrier or delete a protected relationship without a
   rehearsed OfficeCLI/readback recipe.
3. Source omissions require a named policy decision; `generate` needs approved supplied content.
4. The delivery must prove both preserved invariants and the expected post-state of managed
   structures. A passing schema validation does not prove policy conformance.

## Suggested policies for the two clean fixtures

These are proposals, not active authority:

- `style_format_template.docx`: `managed-manuscript`; preserve cover, sections, geometry,
  headers/footers, theme, and numbering; replace manuscript from the agreed abstract/body boundary
  through appendices; regenerate TOC/heading bookmarks; remove stale content-owned figures when
  the source supplies none.
- `test_format_template.docx`: `hybrid-scaffold`; first decide whether to preserve the cover and
  front matter, then replace the declared body range; remove or regenerate list-of-figures, old
  image/caption, conclusion, and TOC according to an approved source-absence policy.

Neither proposal may be used for a delivery until its anchors and all owned operations are
rehearsed and recorded as `QUALIFIED` in the template profile.
