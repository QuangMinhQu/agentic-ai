# QA report

Output: `output/test-computer-vision-hybrid.docx`  
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS (typed) | source outline vs `view output outline` | supplied heading tree, eight source tables and 13 references represented; no transform |
| 1 Capability/preconditions | PASS (typed) | policy SHA/approval, profile anchors, OfficeCLI 1.0.144 | approved hybrid scope and rehearsed bounded recipe |
| 2 Execution integrity | PASS (typed) | run log; output copied from rehearsed template copy | only policy zones and repair-authorized imported targets touched |
| 3 Schema/issues | PASS (typed) | `validate --json` 0 errors; final `view issues --type format --json` 0 findings | no schema errors and no remaining imported format findings; unrelated pre-existing informational issues were not mutated |
| 4 Structural policy conformance | PASS (typed) | section/field/table/outline readback | two sections, carrier/cover/header-footer refs preserved; stale owned structures removed |
| 5 Semantic structure | PASS (typed) | output outline/table query | source H1/H2/H3 hierarchy, tables and reference section present |
| 6 Formatting readback | PASS (typed) | source exemplar `3B91656F`; final `issues --type format --json`; sampled target `get` | direct repair reduced 65→0; sample has justify, 4pt before, 1.5x, and 28.35pt first-line indent |
| 7 Visual audit | BLOCKED — VISUAL BACKEND | exact screenshot command and error in run log | no headless screenshot backend |
| 8 Delivery claim | BLOCKED — VISUAL BACKEND | gates 6–7 incomplete | no QA VERIFIED claim |

## Delivery claim

`BLOCKED — VISUAL BACKEND`

## Limits and transformations

No rewrite or content transformation. No safe typed repair remains. Visual QA alone requires a visual-capable environment.

## Policy conformance

| Managed action | Required post-state | Observed post-state | Status |
|---|---|---|---|
| stale-front-matter | no stale TOC/abbreviation/figure list/PAGEREF | 15 PAGEREF removed; no stale table/text in output outline | PASS typed |
| manuscript-body | supplied Markdown fully replaces old body | new source hierarchy and 9 tables total; old image/body absent | PASS typed |
| cover and carriers | preserved | cover text retained; `49349C0D` and two sections retained | PASS typed |

## Fidelity deltas and repair loop

Ledger: `fidelity-delta.md`

| Role/issue | Initial delta | Repair iterations | Final typed/visual state | Result |
|---|---|---:|---|---|
| imported Normal body/reference | 65 missing first-line-indent findings | 1 | 0 typed findings; visual unavailable | typed accepted / visual BLOCKED |

## Output facts

- Pages/sections: page count unavailable; 2 sections.
- Visual review status: BLOCKED — VISUAL BACKEND.
- Original template unchanged: yes.
- Original content unchanged: yes.
