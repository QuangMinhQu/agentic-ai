# Run log

Output: `output/document.docx`
Last updated: 2026-08-19

| Sequence/time | Action or command | Result/IDs | Warnings, rollback, or deviation |
|---|---|---|---|
| 1 | `cp template.docx work/build.docx`; `sha256sum` both | Match `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229` | None |
| 2 | `officecli get work/build.docx /body/p[1]` and `/body/p[137]` | Resolved zone anchors: start `paraId=6C31C263`, end `paraId=7C080CD1`, both unique | None |
| 3 | `officecli open work/build.docx` | Resident started | None |
| 4 | Phase 1: `officecli batch --input work/build-remove-zone.json` (139 `remove` commands: `/body/tbl[2]`, `/body/tbl[1]`, `/body/p[137]`…`/body/p[1]`, end-to-start) | `{total:139, succeeded:139, failed:0}` | None |
| 5 | `officecli view stats` | 0 paragraphs, 0 tables (empty-body transitional state) | None — matches the qualified rehearsal in `template-profile.md` |
| 6 | Phase 2: content insertion — 73 `add …/body --type paragraph` calls (batched where single-run; individual `add` + `add …/r --type run` for the 3 multi-run paragraphs: VN keywords, EN keywords, §3.3 inline-code line) + 2 `add …/body --type table` (results 7×5, appendix 2×19, seeded via `--prop data=`) | 73 paragraphs, 2 tables, 4 extra runs added, 0 failures | None |
| 7 | Phase 3: `officecli batch` — 73 `set` commands for table header/body cell emphasis (bold header rows, bold results-table column 1, muted-grey appendix-table column 1, 13pt size on every cell) | `{total:73, succeeded:73, failed:0}` | None |
| 8 | `officecli save work/build.docx` | Saved | None |
| 9 | `officecli validate work/build.docx` | "Validation passed: no errors found." | None |
| 10 | Independent readback: title (`caps`/`bold`/`align`), keywords mixed-run, inline-code run, table shapes/cells, H1 spacing per sub-role, `/section[1]`, field count, bookmark raw-grep count, `view outline` | All matched the plan **except** the inline-code run's font (see fidelity-delta.md iteration 1) | See Fidelity repair iterations below |
| 11 | Visual QA: `officecli view … screenshot --grid auto` (contact sheet) and `--page 1..8` (full-resolution pages) | Renders written to `render/build-contact.png`, `render/build-page1..8.png` | Page 1 title-block spacing visibly looser than the template's own page 1 — flagged for repair (iteration 2, below) |
| 12 | Cross-check: rendered `render/template-page1.png` from the *original, unmodified* template for direct comparison | Confirmed the "1" shown in the page-1 header field is a pre-existing template characteristic (no `w:titlePg` in either document's `sectPr`, so the "different first page" header is inert in both) — **not** a build regression | No action needed; documented in qa-report.md |
| 13 | Repair iteration 1: `set /body/p[@paraId=7FA37606]/r[2] --prop font.latin=Consolas` | Readback confirmed `font.latin: Consolas` | Kept — see fidelity-delta.md |
| 14 | Repair iteration 2: queried all `whole-manuscript` paragraphs with style ∈ {Normal, Heading1, ListParagraph} missing `lineSpacing`; found 114; `officecli batch` of 114 `set … --prop lineSpacing=1.3pt --prop lineRule=atLeast` | `{total:114, succeeded:114, failed:0}` | Kept — see fidelity-delta.md |
| 15 | `officecli save`; `officecli validate`; `officecli close work/build.docx` | Saved, validated clean, resident closed | None |
| 16 | Re-verify preserved surfaces post-repair: `/section[1]` format, `field` count, `bookmarkStart` raw count, `view stats` | All unchanged from step 9/10 (formatting-only repairs, no structural regression) | None |
| 17 | Re-render post-repair: `render/build-page1-fixed.png`, `render/build-contact-v2.png`, `render/build-v2-page5..7.png` | Title-block density now matches the template; still exactly 6 pages; last content page (6) is the appendix table; page 7 confirmed blank/beyond-content (no trailing blank page inside the document) | None |
| 18 | Final gate sweep on the repaired copy: `officecli view … issues`, `query picture`, `raw` bookmark grep, `query field`, `view stats`, `validate` | 31 issues, all the same known false-positive "missing first-line indent" heuristic (see `template-profile.md` Known Limitation #2); 0 pictures; 0 bookmarks; 1 field (header PAGE only); stats unchanged; validate clean | None |
| 19 | `cp work/build.docx output/document.docx`; `sha256sum` | `ab095c5a36bd1e635921de455fea4505e34e658e86080a57c75c013102c400f6` | None |
| 20 | `officecli validate output/document.docx` | "Validation passed: no errors found." | None |
| 21 | Re-verified originals: `sha256sum` template.docx, `md5sum` content.md | Both unchanged from the run's start | None |
| 22 | Cleanup: removed `work/probe.docx` (ad hoc property probe, not part of the build) and `work/_batch_chunk.json` (transient intermediate) | — | Kept `work/gen_build_batch.py`, `work/execute_build.py`, and all `work/*.json` plan/batch files as build evidence — see `final-report.md` Skill Friction for why they exist |
| 22a | Cleanup: also removed the pre-repair render set (`render/build-contact.png`, `render/build-page1..8.png`) once step 17's post-repair `build-v2-*`/`build-page1-fixed.png` renders existed, then regenerated `render/build-v2-page2..4.png` (which step 17 had not covered) so the final `render/` directory fully backs every citation in `qa-report.md` Gate 7 | — | The pre-repair pages were genuinely reviewed in-session (that review is what found the lineSpacing delta) before being superseded on disk — see qa-report.md Gate 7 note |

## Deviations from build plan

None in substance. Two scoped repairs (Phase-4/Gate-6–7 findings) were executed under the mandatory
repair loop rather than being anticipated in `build-plan.md`'s original phases — this is the expected
use of the repair loop, not a deviation from it, and both are recorded in `fidelity-delta.md` with
full before/after evidence.

## Policy-owned actions

| Structure | Policy action | Before/after evidence | Result |
|---|---|---|---|
| TOC/PAGEREF fields | remove | Before: 25 `PAGEREF …\h` fields (+1 header `PAGE` field = 26 total). After: 1 field total, `fieldType: page`, still inside `/header[2]` | Conforms — matches `template-policy.md` |
| Heading bookmarks | remove | Before: 71 `_Toc…` `bookmarkStart`/`bookmarkEnd` pairs (raw-XML grep; `query bookmark` itself under-reports — see `template-profile.md` Known Limitation #1). After: 0 (raw-XML grep) | Conforms |
| Content-owned media/captions | remove | Before: 6 inline images + 5 "Hình N." captions inside the zone. After: `query picture` → 0 matches; captions removed with their zone paragraphs | Conforms |
| Cover page | remove (none existed) | Visual audit: `output/document.docx` page 1 begins directly with the manuscript title, no separate cover | Conforms |
| Whole-manuscript body | replace | Before: 137 paragraphs / 2 tables (template). After: 73 paragraphs / 2 tables, all content.md-derived | Conforms |

## Fidelity repair iterations

See `fidelity-delta.md` for the full ledger. Summary: 2 issue classes identified during Gate 6–7
QA, both repaired in 1 iteration each (well inside the 3-iteration cap), both kept, no rollback.
