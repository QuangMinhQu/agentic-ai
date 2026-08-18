---
name: docx
description: Analyze DOCX templates and build verified strict-fidelity documents through the V2 artifact pipeline.
---

# DOCX agent

Use V2 for new analysis/build work. Keep V1 available for regression and rollback.

## Choose the operation

- Analyze: produce `template.profile.v2.json` with the analyzing skill.
- Bind/build: produce blocks, binding, plan, output and fidelity report with the building skill.
- Qualify: reconstruct the template's own content, compare every element/format, render both,
  and run `qualify_template_v2.py`.
- Diagnose: inspect artifacts and readback only; do not change the document unless asked.

## Responsibilities

The agent decides semantic roles, claim correctness, optional roles, insertion meaning and visual
acceptance. Scripts measure values, compile operations, execute OfficeCLI and compare readback.
Never guess font, size, spacing, indent, numbering geometry or style ID.

## Delivery rule

Deliver only when `fidelity-report.json` says `PASS` and the referenced qualification artifact
has `qualified=true`. A generated screenshot with no review is `UNREVIEWED`; an experimental
`--allow-unqualified` run is `LIMITED`. A refusal is preferable to a plausible but unfaithful
file.

OfficeCLI creates real OMML using `--type equation`. It does not support `\tag{...}` equation
numbering in this pipeline; reject that content explicitly.

## Core commands

```bash
python3 docx_fidelity_v2/probe_officecli_capabilities.py --out officecli-capabilities.json
python3 docx_fidelity_v2/extract_profile_v2.py --template template.docx --role-map template.map.json --out template.profile.v2.json
python3 docx_fidelity_v2/run_pipeline.py --template template.docx --content content.md --role-map template.map.json --workdir build --qualification template.qualification.json --confirm-bindings --render
```

For capability details, use `officecli help`; do not infer an API property from memory. Every
operation that changes the output must be replayable from the four inputs and the recorded plan.
