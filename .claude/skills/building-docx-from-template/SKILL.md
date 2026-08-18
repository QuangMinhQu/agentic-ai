---
name: building-docx-from-template
description: Bind Markdown semantics to measured DOCX recipes, compile an atomic OfficeCLI plan, execute it, and verify strict fidelity independently.
---

# Build DOCX from a template with V2 strict fidelity

Strict mode is the default. A file is deliverable only when the template is self-reconstruction
qualified, every block has a verified binding, atomic execution succeeds, independent readback
passes, and visual review is accepted.

## Workflow

1. Parse Markdown into stable blocks:

   ```bash
   python3 docx_fidelity_v2/extract_content_blocks.py \
     --content content.md --out content.blocks.json
   ```

2. Review the block preview beside template exemplars. Create the per-build binding and confirm
   only decisions actually reviewed:

   ```bash
   python3 docx_fidelity_v2/bind_content_v2.py \
     --blocks content.blocks.json --profile template.profile.v2.json \
     --role-map template.map.json --confirm --out content.binding.json
   ```

3. Compile. Strict delivery requires an accepted qualification artifact:

   ```bash
   python3 docx_fidelity_v2/compile_officecli_plan.py \
     --template template.docx --content content.md \
     --profile template.profile.v2.json --blocks content.blocks.json \
     --binding content.binding.json --qualification template.qualification.json \
     --out officecli-plan.json
   ```

4. Execute exactly the recorded plan. The executor copies the template, then performs one
   atomic OfficeCLI batch:

   ```bash
   python3 docx_fidelity_v2/execute_officecli_plan.py \
     --plan officecli-plan.json --out out.docx
   ```

5. Verify package parts, section placement, base styles, all font slots, size/emphasis,
   paragraph geometry, outline/numbering, table/cell typography, equation counts and the
   execution receipt:

   ```bash
   python3 docx_fidelity_v2/verify_fidelity_v2.py \
     --plan officecli-plan.json --output out.docx \
     --report fidelity-report.json --screenshot contact.png
   ```

6. Read the screenshot. Re-run verification with `--use-existing-screenshot --visual-review
   accepted` only after inspection finds no defect.

## Non-negotiable gates

- No implicit fallback to Normal/body.
- No unverified or duplicate block binding.
- Font or size mismatch is `REJECT`, including table cells.
- Correct-looking heading text without `outlineLvl` is `REJECT`.
- Reference/caption roles are explicit semantic decisions, never count-based inference.
- No post-build edit outside `officecli-plan.json`.
- `--allow-unqualified` is for performance experiments only and can never produce delivery
  `PASS`.

OfficeCLI writes real OMML through `--type equation`; `\tag{...}` remains unsupported and must
be rejected rather than stripped as cosmetic text.

V1 remains at `scripts/build_docx.py` and `scripts/gates.py` as the rollback path until V2
qualification and holdout coverage are complete.
