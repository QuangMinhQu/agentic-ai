# QA report

Assessed artifact: `work/rehearsal.docx`; no delivery output exists.

| Gate | Status | Evidence |
|---:|---|---|
| 0 Scope/content integrity | PASS (rehearsal) | Original Markdown was imported directly; no source transform or omission recorded. |
| 1 Preconditions | FAIL (delivery) | Approved policy/hash/anchors exist, but profile cannot be QUALIFIED without visual rehearsal. |
| 2 Execution | PASS (rehearsal) | OfficeCLI batch: 140 succeeded, 0 failed; saved copy. |
| 3 Schema/issues | PASS with advisory issues | `validate` passed; issues query reports 45 advisory missing-first-line-indent findings, no schema/critical failure. |
| 4 Structural policy conformance | PASS (structural rehearsal) | Section/header/footer invariant matched; old PAGEREF/pictures absent; header PAGE preserved. |
| 5 Semantic structure | PASS (structural rehearsal) | Outline, native bullet list, source table dimensions/headers, references, appendix read back in source order. |
| 6 Formatting readback | NOT ACCEPTED | Title/front matter and body indentation were not visually accepted. |
| 7 Visual audit | FAIL / NOT RUN | OfficeCLI screenshot failed: `No headless browser available`. |
| 8 Delivery claim | UNSUPPORTED | Gates 1, 6, and 7 prevent delivery. |

## Claim

`UNSUPPORTED` — the exact stopped requirement is qualification gate 5 / QA gate 7: OfficeCLI render and actual visual review are unavailable. The approved policy does not waive this requirement.

## Policy post-state

- Whole body: structurally replaced by supplied Markdown (73 paragraphs, two source tables).
- TOC/PAGEREF: no stale body field remains; the preserved header PAGE field remains.
- Old media/captions: picture query returns zero.
- Physical layout/header/footer: unchanged by readback.
- Original template/content unchanged: yes.
