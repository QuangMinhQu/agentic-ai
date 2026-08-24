# QA report

Output: `output/document.docx`
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS | hashes; outline | originals unchanged; no transform/omission |
| 1 Capability/preconditions | PASS | approved policy and rehearsal | host workaround qualified |
| 2 Execution integrity | PASS | run log | output copy and rollback documented |
| 3 Schema/issues | PASS WITH NONCRITICAL ISSUES | validate; `view issues --json` | validation passes; 37 indent suggestions not a measured template delta |
| 4 Structural policy conformance | PASS | section/field/bookmark/picture queries | refs invariant; only header PAGE; 0 bookmarks/pictures |
| 5 Semantic structure | PASS | outline/table query | source order; two source tables 7×5 and 2×19 |
| 6 Formatting readback | PASS WITH LIMIT | direct gets and ledger | typed roles repaired; title caps has no scoped Set recipe |
| 7 Visual audit | BLOCKED — VISUAL BACKEND | `officecli help render` | returns unknown format |
| 8 Delivery claim | BLOCKED — VISUAL BACKEND | gates above | visual environment handoff required |

## Delivery claim

`BLOCKED — VISUAL BACKEND`

## Limits and transformations

No rewrite, omission, raw XML, or unapproved writer was used.

## Policy conformance

| Managed action | Required post-state | Observed post-state | Status |
|---|---|---|---|
| body replacement | source-only body | 73 paragraphs and 2 source tables | PASS |
| stale TOC/PAGEREF | none in body | one preserved header PAGE | PASS |
| bookmarks/media | removed | 0/0 | PASS |
| infrastructure | unchanged | section/header-footer refs unchanged | PASS |

## Fidelity deltas and repair loop

Ledger: `fidelity-delta.md`

| Role/issue | Initial delta | Repair iterations | Final typed/visual state | Result |
|---|---|---:|---|---|
| headings/body | Markdown defaults | 2 | sampled typed metrics match | visual blocked |
| tables | width/header differences | 2 | width/header match; geometry visual pending | visual blocked |
| title caps | no Set recipe | 0 | no unsafe workaround | handoff limitation |

## Output facts

- Pages/sections: pages unrendered; 1 section.
- Visual review status: BLOCKED — VISUAL BACKEND.
- Original template unchanged: yes.
- Original content unchanged: yes.
