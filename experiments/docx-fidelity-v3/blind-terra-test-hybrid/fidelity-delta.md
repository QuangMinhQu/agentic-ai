# Fidelity delta ledger

Output/rehearsal: `work/rehearsal.docx` / pending production output  
Template profile: `template-profile.md`  
Last updated: 2026-08-19

## Repair state

BLOCKED — VISUAL BACKEND

| Role/target | Template exemplar and typed baseline | Output readback/visual observation | Delta/root cause | Scoped repair hypothesis | Iteration | Result |
|---|---|---|---|---|---:|---|
| imported Normal body/reference paragraphs (65 initial format findings) | `3B91656F`: justify, 4pt before, 1.5x, firstLineIndent 28.35pt | final `issues --type format --json`: 0 findings; sampled `7A7499D4` has all measured direct properties | Markdown importer omitted direct paragraph properties | measured direct properties only on listed imported paraIds; no shared-style change | 1 | typed accepted; visual comparison remains blocked |

## Iteration evidence

| Iteration | OfficeCLI operation | Target-scope proof | Before/after readback | Structural recheck | Visual specimen | Kept or rolled back |
|---:|---|---|---|---|---|---|
| 1 | `officecli set … /body/p[@paraId=…] --prop firstLineIndent=28.35pt --prop align=justify --prop spaceBefore=4pt --prop lineSpacing=1.5x --prop lineRule=auto` | all 65 listed IDs are newly imported and follow carrier `49349C0D` | bounded target list completed; issue count 65→0; sample matches baseline | validate 0; sections, cover/carrier, and preserved PAGE fields unchanged | `officecli view … screenshot --grid auto --out render/output-contact.png --json` returned `no_screenshot_backend` | kept; typed repair complete, not visually accepted |

## Termination evidence

No further safe typed repair is pending: the residual-target query returned 0 format findings. Required visual evidence is unavailable, so this run remains `BLOCKED — VISUAL BACKEND` for visual-environment handoff.
