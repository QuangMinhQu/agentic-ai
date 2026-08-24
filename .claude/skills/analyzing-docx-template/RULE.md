# Rules — analyze DOCX template (V3)

## Non-negotiable rules

1. Treat the supplied template as immutable. Rehearse only on a named copy and record the
   template identity (relative path, checksum, and OfficeCLI version).
2. Use OfficeCLI MCP first; use the CLI with the same command only when MCP is unavailable.
   Read `officecli help` before relying on an unfamiliar element, property, enum, or selector.
3. Separate physical Word sections, semantic slots, and content groups. A heading is not a
   section and a section is not automatically a slot.
4. Choose anchors in order: unique bookmark, stable `paraId`, unique verified text/role signature,
   then a V3-namespaced bookmark created on the rehearsal copy. Numeric indexes are local to one
   unchanged batch only.
5. Preserve fields, TOC, bookmarks, header/footer, section carriers, theme, numbering, media,
   logo/ornament, fixed legal/form text, and every region outside an explicit editable slot or
   an approved managed zone. A policy must explicitly own each field/bookmark/media action;
   populated content is not implicit deletion permission.
6. Select exemplars by their real semantic role and readback, not style name or majority count.
   Prefer clone recipes only after confirming that a clone cannot duplicate fields, bookmarks, or
   relationships; otherwise use a measured typed recipe.
7. Do not fabricate a fallback. Missing anchor, exemplar, writer capability, or preservation proof
   is `UNSUPPORTED` for that slot/component.
8. A generated render is not a reviewed render. `QUALIFIED` requires structural readback and a
   human visual inspection of representative pages.
9. Classify the authority as `strict-slot`, `hybrid-scaffold`, or `managed-manuscript`. Only an
   approved policy may widen authority beyond strict slots; a proposed policy is evidence, not
   permission.
10. A visual or role-format mismatch inside a scoped, policy-authorized target is `REPAIRABLE`,
    not an immediate refusal. Capture its exemplar, typed delta, and safe repair recipe so the
    builder must attempt correction. Only a missing authority/scope/recipe is `UNSUPPORTED`.

## Evidence and claims

Keep evidence concise and reproducible: command/MCP action, stable path or ID, observed result,
and the conclusion it supports. Do not paste raw XML or giant query dumps into the profile.

`PROFILED` means inspected only. `QUALIFIED` applies only to explicitly named, rehearsed slots.
`UNSUPPORTED` is a safe final result and must state the exact boundary. Never call a profile
formally verified: that term requires an exhaustive comparison outside this analysis workflow.
