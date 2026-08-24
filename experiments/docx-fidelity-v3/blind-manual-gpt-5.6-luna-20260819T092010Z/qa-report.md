# QA report

Output: `output/document.docx`
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS | `content-plan.md`; final outline/stats/paragraph readback; input hashes | 93 paragraphs and 9 tables; source order and all 13 references present; inputs unchanged; no sentinels/placeholders |
| 1 Capability/preconditions | PASS | profile, policy, content plan, rehearsal evidence | exact approved inputs and qualified operations |
| 2 Execution integrity | PASS | `run-log.md`; output copy and OfficeCLI save/close | output was copied from immutable input; batches matched amended plan; no rollback |
| 3 Schema/issues | PASS | final `officecli validate --json`; final `view ... issues --json` | validation passed; no critical issues; remaining 3 duplicate-style and 13 empty-paragraph warnings are baseline/non-critical and were not globally edited |
| 4 Structural policy conformance | PASS | `work/final-sections.json`, `final-fields.json`, `final-bookmarks.json`, `final-tables.json`; carrier readback | 2 sections and geometry/header refs preserved; only 2 PAGE fields remain; stale bookmarks/media absent; carrier preserved; 9 source tables present |
| 5 Semantic structure | PASS | `work/final-outline.txt`, `final-stats.json`, paragraph/table readback | 11 headings in source order, 93 paragraphs, 9 tables, 13 references, no old body/figure content |
| 6 Formatting readback | PASS | exemplar profile; repair readback; final issues; `fidelity-delta.md` | 65 scoped imported body paragraphs repaired to 28.35pt first-line indent; no remaining imported F-format issues; headings/tables/body samples typed-read back |
| 7 Visual audit | PASS | exact final screenshot command; `render/contact.png`, `repair-1-correct.png`, pages 3/7/12 | actual renders succeeded and were inspected; cover, hierarchy, wrapping, tables, pagination, headers/footers, and repaired body role accepted |
| 8 Delivery claim | PASS | gates 0–7 above | all V3 QA gates pass; representative assurance only, not exhaustive formal comparison |

## Delivery claim

`QA VERIFIED`

## Limits and transformations

No semantic transformations. Native OfficeCLI Markdown import is the only approved source-to-document conversion. Policy-authorized stale template structures are removed exactly as declared.

## Policy conformance

| Managed action | Required post-state | Observed post-state | Status |
|---|---|---|---|
| stale-front-matter remove | no stale lists/fields/media; carrier remains | no stale owned fields/bookmarks/media/table; carrier and sections preserved | PASS |
| manuscript-body replace | complete Markdown body in order | 93 paragraphs, 9 tables, 11 headings, 13 references; old body absent | PASS |

## Fidelity deltas and repair loop

Ledger: `fidelity-delta.md`

| Role/issue | Initial delta | Repair iterations | Final typed/visual state | Result |
|---|---|---:|---|---|
| imported body first-line indent | 65 missing-indent issues | 1 | 65 targets read back at 28.35pt; final render accepted | PASS |

## Output facts

- Pages/sections: 2 physical sections; final contact sheet and representative pages rendered successfully
- Visual review status: PASS — actual OfficeCLI screenshots reviewed
- Original template unchanged: yes
- Original content unchanged: yes
