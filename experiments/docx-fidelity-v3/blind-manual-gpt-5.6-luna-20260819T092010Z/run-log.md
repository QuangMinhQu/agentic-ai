# Run log

Output: `output/document.docx`
Last updated: 2026-08-19

| Sequence/time | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---|---|---|---|
| 2026-08-19T09:20Z | `officecli --version`; SHA-256 | OfficeCLI 1.0.144; template hash matched policy | none |
| 2026-08-19T09:20Z | baseline outline/stats/query/validate/issues | 2 sections, 57 paragraphs, 1 table, 17 fields, 1 image; validation passed | baseline non-critical style/empty-paragraph warnings preserved |
| 2026-08-19T09:21Z | baseline screenshot | `render/template-contact.png` succeeded and was visually inspected | none |
| 2026-08-19T09:25Z | rehearsal Batch A: 41 qualified end-to-start removals | all 41 succeeded; carrier `49349C0D` retained | no rollback |
| 2026-08-19T09:25Z | rehearsal post-remove query | 2 sections, header/footer PAGE fields only, 0 tables/images/bookmarks | expected stale owned structures absent |
| 2026-08-19T09:26Z | rehearsal Markdown add after carrier | sentinel added at `/body/p[@paraId=7A7499D0]`; 1 table; H1/H2 outline | typed issue was local first-line indent; no repair in disposable rehearsal |
| 2026-08-19T09:27Z | rehearsal validate/issues/screenshot | validation passed; render `render/rehearsal-contact.png` succeeded and was inspected | baseline empty/style warnings remained |
| 2026-08-19T09:31Z | output copy, preflight, qualified Batch A removal | 41/41 removals succeeded; carrier preserved; preflight anchors resolved | no rollback |
| 2026-08-19T09:32Z | output Markdown import after carrier | 93 paragraphs, 9 tables, 0 images; outline and content order matched source | no semantic transform |
| 2026-08-19T09:33Z | independent output readback/validate/issues/baseline screenshot | validation passed; 81 issues initially, including 65 scoped missing-indent issues; `render/contact.png` succeeded | entered mandatory REPAIRING state |
| 2026-08-19T09:34Z | planned repair attempt with invalid batch key `prop` | OfficeCLI rejected before mutation: `unknown field(s) "prop"; valid ... props` | no mutation; plan amended; not counted as repair iteration |
| 2026-08-19T09:35Z | Repair iteration 1, corrected 65-target typed batch using `props.firstLineIndent=28.35pt` | 65/65 succeeded; representative readback shows `firstLineIndent=28.35pt`; final issues count 16 with no F issues; validation passed | kept; no protected regression |
| 2026-08-19T09:36Z | repair and final screenshots | `render/repair-1-correct.png`, exact final `render/contact.png`, and representative pages 3, 7, 12 succeeded and were visually inspected | visual PASS |

## Deviations from build plan

None for the planned qualification rehearsal. The rehearsal sentinel is disposable and will not enter the delivery output.

## Policy-owned actions

| Structure | Policy action | Before/after evidence | Result |
|---|---|---|---|
| stale-front-matter | remove | 41 successful OfficeCLI removals; carrier and sections re-queried | qualified |
| manuscript-body | replace | old range removed; sentinel Markdown inserted after carrier; outline/table/readback/validate/render passed | qualified |
| old fields/bookmarks/media | remove; preserve header/footer fields | 17 fields reduced to 2 PAGE fields; 0 bookmarks; 0 images | qualified |

## Fidelity repair iterations

| Iteration | Role/issue | Hypothesis and scoped targets | Before/after readback | Visual result | Kept or rolled back |
|---:|---|---|---|---|---|
| 0 | rehearsal sentinel | qualification only; no delivery repair | import/readback succeeded | rehearsal render accepted | disposable rehearsal |
| 1 | imported body first-line indent | 65 imported IDs inside manuscript-body; typed recipe from body exemplar | before: 65 missing-indent issues; after: 65 readback updates and no F issues; validation passed | pages 3, 7, 12 and final contact accepted; kept |
