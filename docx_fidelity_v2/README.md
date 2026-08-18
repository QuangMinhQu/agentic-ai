# DOCX Fidelity V2

This package implements the strict, replayable V2 path beside the unchanged V1 scripts.

Typical workflow:

```bash
python3 docx_fidelity_v2/probe_officecli_capabilities.py --out officecli-capabilities.json
python3 docx_fidelity_v2/extract_profile_v2.py --template template.docx --role-map template.map.json --out template.profile.v2.json
python3 docx_fidelity_v2/extract_content_blocks.py --content content.md --out content.blocks.json
python3 docx_fidelity_v2/bind_content_v2.py --blocks content.blocks.json --profile template.profile.v2.json --role-map template.map.json --confirm --out content.binding.json
python3 docx_fidelity_v2/compile_officecli_plan.py --template template.docx --content content.md --profile template.profile.v2.json --blocks content.blocks.json --binding content.binding.json --qualification template.qualification.json --out officecli-plan.json
python3 docx_fidelity_v2/execute_officecli_plan.py --plan officecli-plan.json --out out.docx
python3 docx_fidelity_v2/verify_fidelity_v2.py --plan officecli-plan.json --output out.docx --report fidelity-report.json
```

`run_pipeline.py` runs those stages and records wall-clock timing. Strict mode never creates
`Tpl *` styles and never falls back to Normal/body implicitly; every generated element uses a
measured base style plus measured direct formatting.

Before promoting a template for strict delivery, rebuild its own extracted content and run
`qualify_template_v2.py` against the original. A normal content build is not a substitute for
self-reconstruction qualification.

For a qualification candidate, use `run_pipeline.py --self-reconstruction`; after machine and
visual review pass, create `template.qualification.json` with `qualify_template_v2.py`. Use
`--allow-unqualified` only for benchmarks: that flag deliberately caps the verdict at `LIMITED`.
