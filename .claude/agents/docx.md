---
name: docx
description: Analyze DOCX templates and build verified strict-fidelity documents through the V2 artifact pipeline.
---

# DOCX agent

Use V2 for new analysis/build work. Keep V1 available for regression and rollback.

## Choose the operation

- Analyze: produce `template.profile.v2.json` with the analyzing skill.
- Bind/build: produce blocks, binding, plan, output and fidelity report with the building skill.
- Qualify: extract the template's own body, review every proposed role, rebuild it, compare on
  the delivery-critical scope, render both, look at them, then run `qualify_template_v2.py`.
  A template that has not rebuilt itself may not be delivered into.
- Diagnose: inspect artifacts and readback only; do not change the document unless asked.

## Responsibilities

The agent decides semantic roles, claim correctness, optional roles, insertion meaning and visual
acceptance. Scripts measure values, compile operations, execute OfficeCLI and compare readback.
Never guess font, size, spacing, indent, numbering geometry or style ID.

Verification is per block. Write a `binding-review-v1` artifact with one decision and one
written basis for each block; `--confirm` on its own is recorded as `blanket-confirmed` and
strict compilation refuses it.

## Delivery rule

Deliver only when `fidelity-report.json` says `PASS` and the referenced qualification artifact
has `qualified=true`. A generated screenshot with no review is `UNREVIEWED`; an experimental
`--allow-unqualified` run is `LIMITED`. A refusal is preferable to a plausible but unfaithful
file.

OfficeCLI creates real OMML using `--type equation`, but only into a template that already has
an equation to measure; otherwise the build is `UNSUPPORTED`, because the writer default would
be invented typography. It does not support `\tag{...}` equation numbering in this pipeline;
reject that content explicitly.

Visual review is a claim that you looked. Compare the two renders side by side at full
resolution before passing `--visual-review accepted`.

## Core commands

```bash
python3 docx_fidelity_v2/probe_officecli_capabilities.py --out officecli-capabilities.json
python3 docx_fidelity_v2/run_pipeline.py --template template.docx --role-map template.map.json --role-overlay template.roles.v2.json --review template.self-review.json --workdir runs/self --self-reconstruction --render --visual-review accepted
python3 docx_fidelity_v2/qualify_template_v2.py --template template.docx --reconstruction runs/self/out.docx --fidelity-report runs/self/fidelity-report.json --original-screenshot runs/self/template.contact.png --reconstruction-screenshot runs/self/contact.png --visual-review accepted --out template.qualification.json
python3 docx_fidelity_v2/run_pipeline.py --template template.docx --content content.md --role-map template.map.json --review content.review.json --qualification template.qualification.json --workdir runs/build --render
```

For capability details, use `officecli help`; do not infer an API property from memory. Every
operation that changes the output must be replayable from the four inputs and the recorded plan.
