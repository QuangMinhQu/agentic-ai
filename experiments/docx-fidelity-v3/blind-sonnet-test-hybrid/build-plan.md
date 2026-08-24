# Build plan

Status: EXECUTED
Last updated: 2026-08-19

## Inputs and output

- Template: `../clean-inputs/test-computer-vision/template.docx` (SHA-256
  `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`)
- Template profile: `template-profile.md` (QUALIFIED, both managed zones)
- Template policy/approval: `template-policy.md` (APPROVED, 2026-08-19, blind V3 hybrid-scaffold test)
- Authority mode: `hybrid-scaffold`
- Content plan: `content-plan.md`
- Output copy: `output/test-computer-vision-hybrid.docx`

## Preconditions

1. `template-policy.md` is APPROVED for this exact template identity — confirmed (hash match).
2. `template-profile.md` records QUALIFIED rehearsal for both managed zones on OfficeCLI 1.0.144
   — confirmed; the profile's rehearsal in `work/rehearsal.docx` used the full production content
   (not a toy sentinel) and both zone operations, the markdown import, and all four repair batches
   were proven end to end with `validate` passing and 9 pages visually reviewed.
3. `content-plan.md` maps every source group and every source absence to the policy — confirmed.
4. This build plan records policy path, approval, mode, and expected post-build inventory — below.

## Preserved invariants

| Surface | Anchor | Invariant |
|---|---|---|
| Cover | `p[@paraId=5E9CB3ED]` … `p[@paraId=0F796C34]` (16 paragraphs before `MỤC LỤC`) | Byte-identical text/formatting before and after |
| Section-1 carrier | `p[@paraId=49349C0D]` | Present, `sectionBreak.*` properties unchanged |
| Section geometry | `/section[1]`, `/section[2]` | pageWidth/Height, all margins, `pageStart`, `pageNumFmt`, `titlePage`, break type unchanged |
| Headers/footers | `/header[1..3]`, `/footer[1]` | Same references, same content (including cached PAGE field text) |
| Styles/numbering | `/styles`, `/numbering` (abstractNum 11, numId 1/25) | No style or numbering-definition mutation; only paragraph-level `numId`/`numLevel` overrides on new manuscript paragraphs |

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| `stale-front-matter` | remove | 25 paragraphs (12 `toc 1/2/3`, 3 `table of figures`, 2 `DANH MỤC…` headers, 6 spacer/`Trang` Normal, 1 `MỤC LỤC` header) + 1 table (11x2 abbreviation glossary, 22 cell paragraphs) + 15 `PAGEREF` fields + 11 `_Toc*` bookmarks in-range | 0 of the above remain; carrier `p[@paraId=49349C0D]` intact | `query paragraph/table/field --json` after removal batch |
| `manuscript-body` | replace | 15 paragraphs (`GIỚI THIỆU`, `CƠ SỞ LÝ THUYẾT` h1/h2/h3, old picture+caption, `KẾT LUẬN`, `TÀI LIỆU THAM KHẢO`, old reference) + 1 picture + 1 `_Ref`/`_Hlk` bookmark set (3 bookmarks) | Removed content = 0; new content = 11 headings (3 h1, 6 h2, 2 h3), 52 body paragraphs, 13 reference paragraphs, 9 tables, 0 pictures, 0 bookmarks | `query paragraph/table/picture --json`, `view outline` after insertion + repair batches |

## Fidelity repair authority

- Scoped role formatting repair allowed by policy: yes (policy table "Fidelity repair authority",
  max 3 distinct iterations per role/issue class, scope = imported headings/body/lists/tables/
  references inside `manuscript-body` only)
- Maximum distinct repair iterations per role/issue class: 3
- Visual-review environment and handoff path: `officecli view … screenshot` (html render path) is
  available in this environment (verified during the profile rehearsal); no handoff needed.

| Role/issue class | Template exemplar | Authorized output target scope | Expected typed/visual result |
|---|---|---|---|
| Heading font size | `p[@paraId=051169A1]`/`05E2D782`/`15D7D3CD` (`effective.size=14pt`, inherited) | The 11 new heading paragraphs (`heading 1/2/3` styleId) inside `manuscript-body` | `size=14pt` explicit (matches effective baseline), no other property touched |
| Body-paragraph typed formatting | `p[@paraId=3B91656F]` | The ~52 new plain-`Normal` body paragraphs inside `manuscript-body` (identified by style=Normal, non-empty text, not `[N]…` reference pattern, not a table cell) | `align=justify, spaceBefore=4pt, lineSpacing=1.5x/auto, firstLineIndent=28.35pt, widowControl=false` |
| Reference-paragraph typed formatting | Same exemplar, minus `firstLineIndent`, minus `numId` reuse (see content-plan.md Exceptions) | The 13 `[N] …` paragraphs inside `manuscript-body` | `align=justify, spaceBefore=4pt, lineSpacing=1.5x/auto, widowControl=false`, no first-line indent, no auto-number |
| `TÀI LIỆU THAM KHẢO` numbering suppression | `p[@paraId=7FA7A178]` (`numPr ilvl=0 numId=0` override) | The single new `TÀI LIỆU THAM KHẢO` heading paragraph | `numId=0, numLevel=0` — no `CHƯƠNG N.` prefix |
| Table header emphasis | None in manuscript-body (see template-profile.md Known limitations #2) | Row-1 cells of all 9 new tables | `bold=true` on row-1 cells only |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| `stale-front-matter` start | `p[@paraId=7D417905]` (`MỤC LỤC`) | Unique in pristine copy (`query paragraph` 1 match) | First removal batch |
| `stale-front-matter` end | `p[@paraId=51F31B06]` (last `table of figures` entry) | Unique | First removal batch |
| `manuscript-body` start | `p[@paraId=04C2E2D0]` (`GIỚI THIỆU`) | Unique | Second removal batch |
| `manuscript-body` end | `p[@paraId=3F0FE4AF]` (last old reference) | Unique | Second removal batch |
| Insertion point | `p[@paraId=49349C0D]` (section-1 carrier, preserved) | Unique, still present after both removal batches (paraId-addressed, not index-addressed) | Insertion batch |

Note: this fresh output copy generates its own new `paraId` values for every inserted node (the
markdown importer does not reuse the rehearsal copy's IDs). Every post-insertion anchor below is
therefore re-resolved by fresh `query` on this copy, never assumed from the rehearsal.

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | Copy template → output; snapshot policy inventory | n/a | no | Baseline matches template-profile.md pristine counts |
| 2 | Remove `stale-front-matter` (25 paragraphs + 1 table), end-to-start by `paraId` | `p[@paraId=…]`, `/body/tbl[1]` | yes | 0 stale TOC/abbrev/figure-list paragraphs; carrier intact |
| 3 | Remove `manuscript-body` old content (15 paragraphs incl. picture+caption) | `p[@paraId=…]` | yes | 0 old GIỚI THIỆU…reference paragraphs; both sections' geometry unchanged |
| 4 | Insert markdown content after carrier | `add /body --type markdown --prop src=content.md --after 'p[@paraId=carrier]'` | yes | 11 headings + 52 body paragraphs + 13 references + 9 tables, 0 pictures |
| 5 | Repair: heading size → 14pt | `set` per new heading `paraId` | no (formatting only) | `effective.size`/`size`=14pt on all 11 |
| 6 | Repair: body-paragraph typed formatting | `set` per new body `paraId` | no | justify/4pt/1.5x/28.35pt/no-widow on all ~52 |
| 7 | Repair: reference-paragraph typed formatting | `set` per new reference `paraId` | no | justify/4pt/1.5x/no-indent on all 13 |
| 8 | Repair: suppress `TÀI LIỆU THAM KHẢO` numbering | `set numId=0 numLevel=0` on that one `paraId` | no | No `CHƯƠNG` prefix on readback/render |
| 9 | Repair: bold table header rows | `set bold=true` on row-1 cells of all 9 tables | no | `bold=true` readback on each row-1 cell |
| 10 | Save; independent re-query of the whole document; `validate`; `view issues` | n/a | yes | 0 schema errors; only the pre-known/accepted issue classes (cover empty-paragraph noise, style-name duplication, reference first-line-indent heuristic) remain |
| 11 | Visual audit: contact sheet + representative full-size pages | `screenshot --grid 4`, `screenshot --page N` | n/a | Matches rehearsal's accepted appearance |

## OfficeCLI batches

Executed as individual `officecli` CLI invocations (no MCP server registered in this session —
confirmed by `ToolSearch`), matching the exact command shapes proven in `template-profile.md`'s
rehearsal. See `run-log.md` for the full command/result ledger.

## Rollback/retry rule

If any removal or insertion in Phases 2–4 fails or resolves an anchor ambiguously, discard
`output/test-computer-vision-hybrid.docx` and re-copy the template before retrying — never patch
around a failed structural batch. (Not triggered: every phase succeeded on first attempt, matching
the already-rehearsed recipe.)

## Repair iterations

All five repair batches (Phases 5–9) were single-iteration successes, reusing the exact recipe
already proven in `template-profile.md`'s rehearsal (same target-selection logic, re-resolved
against this copy's own fresh `paraId`s). See `fidelity-delta.md` for the ledger and `run-log.md`
for before/after readback.

## Execution result

Executed successfully. All 11 phases completed; `validate` passed; independent re-query confirmed
every preserved invariant and every managed zone's expected post-state. See `run-log.md` and
`qa-report.md`.
