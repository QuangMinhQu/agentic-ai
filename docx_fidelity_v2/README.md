# DOCX Fidelity V2

This package implements the strict, replayable V2 path beside the unchanged V1 scripts.

## Qualify a template before delivering into it

A template may only be used for strict delivery after it has rebuilt itself. Run the
self-reconstruction, review the proposed bindings, then issue the qualification:

```bash
python3 docx_fidelity_v2/probe_officecli_capabilities.py --out officecli-capabilities.json
python3 docx_fidelity_v2/run_pipeline.py \
  --template template.docx --role-map template.map.json \
  --role-overlay template.roles.v2.json --capabilities officecli-capabilities.json \
  --review template.self-review.json --workdir runs/self \
  --self-reconstruction --render --visual-review accepted
python3 docx_fidelity_v2/qualify_template_v2.py \
  --template template.docx --reconstruction runs/self/out.docx \
  --fidelity-report runs/self/fidelity-report.json \
  --original-screenshot runs/self/template.contact.png \
  --reconstruction-screenshot runs/self/contact.png \
  --visual-review accepted --out template.qualification.json
```

`--self-reconstruction` without `--content` extracts the template's own body into
`template-content.md` plus a `template.self-sequence.json` that proposes a role for every
element with the evidence behind it. Read those proposals, then write a `binding-review-v1`
artifact with one decision and one written basis per block; the binder verifies nothing without
it. `--visual-review accepted` is a claim that someone actually compared the two renders.

## Build content into a qualified template

```bash
python3 docx_fidelity_v2/run_pipeline.py \
  --template template.docx --content content.md --role-map template.map.json \
  --capabilities officecli-capabilities.json --review content.review.json \
  --qualification template.qualification.json --workdir runs/build --render
```

Strict mode never creates `Tpl *` styles, never falls back to Normal implicitly, and never
invents typography the template does not carry: content whose block kind has no template
exemplar is refused before any operation runs. `--allow-unqualified` exists only for
benchmarks and deliberately caps the verdict at `LIMITED`.

## The stages, if you need them individually

```bash
python3 docx_fidelity_v2/extract_profile_v2.py --template template.docx --role-map template.map.json --out template.profile.v2.json
python3 docx_fidelity_v2/extract_self_content.py --template template.docx --profile template.profile.v2.json --out-content template-content.md --out-sequence template.self-sequence.json
python3 docx_fidelity_v2/extract_content_blocks.py --content content.md --out content.blocks.json
python3 docx_fidelity_v2/bind_content_v2.py --blocks content.blocks.json --profile template.profile.v2.json --role-map template.map.json --review content.review.json --out content.binding.json
python3 docx_fidelity_v2/compile_officecli_plan.py --template template.docx --content content.md --profile template.profile.v2.json --blocks content.blocks.json --binding content.binding.json --qualification template.qualification.json --out officecli-plan.json
python3 docx_fidelity_v2/execute_officecli_plan.py --plan officecli-plan.json --out out.docx
python3 docx_fidelity_v2/verify_fidelity_v2.py --plan officecli-plan.json --output out.docx --report fidelity-report.json
```

A V2 role overlay (`template.roles.v2.json`) adds roles a template demonstrably has but the V1
role map never named. Overlay roles never claim by selector; only an explicit review decision
may assign one, so the V1 map and the hashes V1 gates still check stay untouched.
