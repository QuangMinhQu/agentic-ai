# Run log

Output: no delivery output authorized; rehearsal is `work/rehearsal.docx`
Last updated: 2026-08-19

| Step | OfficeCLI action | Result | Note |
|---:|---|---|---|
| 1 | Version/help and preflight queries: stats, section, paragraph, table, field, bookmark, picture, header/footer, outline, validate, issues | OfficeCLI 1.0.144; 1 section, 137 direct body paragraphs, 2 tables, 26 fields, 0 bookmark matches, 6 pictures; validation passed | Template SHA-256 matched approved policy. |
| 2 | Created `work/rehearsal.docx` as an immutable-template copy | Copy exists | DOCX reading/mutation thereafter was OfficeCLI only. |
| 3 | `officecli open rehearsal.docx` | Resident startup failed: `SocketException (13): Permission denied` | No mutation through resident mode. |
| 4 | Standalone `officecli batch`: remove `tbl[2]`, `tbl[1]`, p137→p1; add original Markdown at `/` | 140 succeeded, 0 failed | Documented OfficeCLI standalone batch path; no raw/clone/alternate writer. |
| 5 | Save/close and independent inventory/structure readback | 73 paragraphs, 2 tables, 0 pictures; header PAGE only; infrastructure preserved; validation passed | 45 advisory first-line-indent issues remain. |
| 6 | Screenshot contact sheet, then pages 1–5 | Every call failed | `No headless browser available`; qualification stopped. |

## Policy-owned actions

| Structure | Before → after | Result |
|---|---|---|
| Whole manuscript | 137 direct paragraphs + 2 tables → 73 source paragraphs + 2 source tables | Structurally passed; visual gate blocked. |
| TOC/PAGEREF | 25 body PAGEREF + header PAGE → header PAGE only | Passed. |
| Old content images/captions | 6 → 0 pictures | Passed to available readback. |
| Physical infrastructure | One section, geometry, header/footer refs/content | Unchanged. |

## Deviation

Resident OfficeCLI was blocked by a local socket permission error. Standalone OfficeCLI batch completed the same planned atomic operation; no scope changed. No retry or delivery build was attempted after visual QA failed.
