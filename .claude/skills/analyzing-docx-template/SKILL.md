---
name: analyzing-docx-template
description: Measure a DOCX template into a reusable strict-fidelity V2 profile without guessing typography or embedding content-specific selectors.
---

# Analyze a DOCX template for strict fidelity

The outcome is `template.profile.v2.json`: measured recipes with source paths, base styles,
direct formatting, full effective font slots, table/cell recipes, placement scope, and runtime
capability provenance. A profile is reusable; semantic selectors for one manuscript belong in
`content.binding.json`, not in the profile.

## Workflow

1. Probe the installed runtime once per OfficeCLI version:

   ```bash
   python3 docx_fidelity_v2/probe_officecli_capabilities.py --out officecli-capabilities.json
   ```

2. If this template already has a reviewed V1 role map, use it only as instance data for role
   names and exemplars. Do not copy its selectors into the V2 profile, and do not edit it: V1
   gates still hash it. A role the template demonstrably has but the map never named goes in a
   separate `template.roles.v2.json` overlay, whose roles never claim by selector -- only an
   explicit review decision may assign one.

3. Measure every paragraph, run, table/cell and section:

   ```bash
   python3 docx_fidelity_v2/extract_profile_v2.py \
     --template template.docx \
     --role-map template.map.json \
     --role-overlay template.roles.v2.json \
     --capabilities officecli-capabilities.json \
     --out template.profile.v2.json
   ```

   The profile accounts for every body-level element. A complex field spanning several elements
   -- a table of contents and its cached entries -- becomes a preserved region rather than
   something to rebuild element by element. If any body element cannot be accounted for, the
   template is `UNSUPPORTED`.

4. Read the exemplar paths and representative render. The agent, not a regex, decides which
   recipe is body/title/author/caption/reference. The engine decides all numeric formatting
   from measurement.

5. Validate the artifact:

   ```bash
   python3 docx_fidelity_v2/validate_artifact.py template.profile.v2.json
   ```

## Required decisions

- A dominant `body` role is mandatory.
- Every used heading level needs an explicit measured recipe.
- ASCII, High ANSI, East Asia and complex-script font slots are separate evidence.
- Named styles do not prove appearance; retain direct and effective formatting separately.
- Inline variation stays on runs and must not be promoted to a paragraph role.
- A screenshot being generated means `generated`, never `reviewed` or `accepted`.
- A template is not usable for strict delivery until it has rebuilt itself. Measuring it is
  step one of qualification, not the end of the job.

## Refusal boundary

Return `UNSUPPORTED` before build when the template has multiple placement sections without an
anchor model, requires cover/form/signature content to remain in place, contains a visually
critical property without tested write/readback, or has no body recipe. Never invent a font,
size, style ID, role or insertion position.

V1 remains available at
`.claude/skills/analyzing-docx-template/scripts/survey.py` and `compile_map.py` for rollback and
regression only. Do not alter V1 evidence while qualifying V2.
