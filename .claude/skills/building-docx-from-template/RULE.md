# Rules — build DOCX from template (V3)

## Non-negotiable rules

1. Read the request, exact qualified profile, content plan, and build plan before mutating a file.
   The original template and original content are immutable.
2. Every content group has one primary slot; every visible component is covered by a default group
   policy, an exception recipe, or an explicit `UNSUPPORTED` decision. Never let an orphan fall
   through to body formatting.
3. Use qualified stable anchors. If an anchor no longer resolves uniquely, stop and re-profile or
   update the plan; do not fall back to an old numeric index.
4. Mutations must originate in a complete `build-plan.md`. Make the output by copying the template,
   use OfficeCLI MCP first/CLI fallback, batch related mutations atomically, and re-query after
   structural changes.
5. Preserve all profile invariants except the explicit, approved managed actions in the template
   policy. Section carriers and section properties are infrastructure, not disposable content.
   Do not clone an exemplar known to carry a field, bookmark, or relationship without its
   rehearsed cleanup recipe.
6. Pandoc is an optional Markdown inspector only. Do not use Pandoc, LibreOffice, Word automation,
   python-docx, project scripts, or ZIP/XML editing to write the delivery DOCX.
7. Never silently omit, flatten, or semantically rewrite content. Equation or component transforms
   require explicit user permission and a before/after record in `content-plan.md`.
8. Independently query the saved output, render it, inspect the render, and rerun affected gates
   after every fix. A successful command or schema validation alone is not a delivery result.
9. `hybrid-scaffold` and `managed-manuscript` require an approved policy, a matching qualified
   profile, and a complete ownership map. A proposal, prior output, or the existence of stale
   manuscript content is not authority to remove, regenerate, or keep it.
10. A formatting or visual mismatch on a role with a qualified scoped target is a mandatory
    `REPAIRING` state. Create/update `fidelity-delta.md`, attempt distinct bounded repairs, and
    re-run affected gates. Reject only under the termination evidence in
    [repair-loop.md](references/repair-loop.md); never use a broad shared-style edit to make the
    first render look better.
11. A missing screenshot backend is `BLOCKED — VISUAL BACKEND`. Continue safe typed/readback
    repair and hand the artifact to an available visual environment; do not claim visual PASS or
    call the template unsupported for an environment-only failure.

## Claims

`QA VERIFIED` requires all QA gates, including visual review, to pass. It is not exhaustive
machine proof. `FORMALLY VERIFIED` additionally requires recorded exhaustive comparison evidence.
If a required gate is not run, lower the claim; do not infer a pass.
