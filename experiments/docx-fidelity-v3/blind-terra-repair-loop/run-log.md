# Run log

Output: `output/document.docx`
Last updated: 2026-08-19

| Sequence/time | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---|---|---|---|
| 1 | OfficeCLI inventory | 1 section, 137 body paragraphs, 2 tables, 26 fields, 6 pictures | infrastructure profiled |
| 2 | rehearsal removal/import | preserved refs; host→Markdown→host removal works | empty-body Markdown import is a no-op |
| 3 | output replacement | 137 stable-ID removals; source import | stale body structures removed |
| 4 | scoped repairs | headings/body/tables repaired | first 74-target body batch rolled back; corrected 73-target retry passed |
| 5 | QA | validate PASS; render command unavailable | visual handoff required |

## Deviations from build plan

The corrected body count was 73, not 74. The failed batch rolled back atomically; no partial mutation was retained.

## Policy-owned actions

| Structure | Policy action | Before/after evidence | Result |
|---|---|---|---|
| legacy body/TOC | remove | 137 paragraphs/25 body PAGEREFs → 73 source paragraphs/only header PAGE | PASS |
| heading bookmarks/media | remove | old spans/6 pictures → 0/0 | PASS |
| infrastructure | preserve | same section geometry/header-footer refs | PASS |

## Fidelity repair iterations

| Iteration | Role/issue | Hypothesis and scoped targets | Before/after readback | Visual result | Kept or rolled back |
|---:|---|---|---|---|---|
| 1 | headings/front/table headers | importer defaults differ | role metrics adjusted to 13pt Times New Roman | blocked | kept |
| 2 | body/tables | corrected body scope and width repair | sampled body 12→13pt; tables 9065/9070→9170/100% | blocked | kept |
