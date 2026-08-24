# Build plan

Status: PLANNED
Last updated: 2026-08-19

## Inputs and output

- Template: `../clean-inputs/style-eseps/template.docx` (SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`)
- Template profile: `template-profile.md` (QUALIFIED, same template identity, OfficeCLI 1.0.144)
- Template policy/approval: `template-policy.md` (APPROVED, managed-manuscript, same template identity)
- Authority mode: `managed-manuscript`
- Content plan: `content-plan.md`
- Output copy: `work/build.docx` (working copy) → delivered as `output/document.docx`

## Preconditions

1. `template-policy.md` is APPROVED for the exact template identity — confirmed (SHA-256 matches).
2. `template-profile.md` records QUALIFIED for the `whole-manuscript` zone and every component this
   build needs, on OfficeCLI 1.0.144 — confirmed by re-reading the profile.
3. `content-plan.md` maps every source group and every source absence to the policy — confirmed
   (G1–G6, no UNSUPPORTED, all 3 source absences covered).
4. `work/build.docx` is a fresh copy of the immutable template (SHA-256 verified identical to the
   template before any mutation). Zone anchors re-resolved on this copy: start
   `/body/p[@paraId=6C31C263]` = `/body/p[1]` ("AXKI: Hệ thống chấm điểm AI…"), end
   `/body/p[@paraId=7C080CD1]` = `/body/p[137]` (empty) — both unique, matching the profile exactly.

## Preserved invariants

`/section[1]` geometry/columns/header-footer refs; `/header[1..3]`, `/footer[1..3]` content;
`/styles/*`; `/numbering` (no new definition — `numId=7` is reused, not created). All of these are
outside the `whole-manuscript` zone and receive no mutation in this plan.

## Managed ownership and expected post-state

| Zone/structure | Policy action | Before inventory | Expected post-build state | Evidence checkpoint |
|---|---|---|---|---|
| `whole-manuscript` (`/body/p[1..137]` + `/body/tbl[1..2]`) | replace | 137 paragraphs, 2 tables, 26 fields, 71 bookmarks, 6 images (all inside the zone) | 0 pre-existing paragraphs/tables/fields(body)/bookmarks/images remain; only the new content.md-derived paragraphs/tables exist | Re-query paragraph/table/field/bookmark counts after removal, and again after insertion |
| TOC/PAGEREF fields | remove | 25 `PAGEREF …\h` fields | 0 remain; only the header's `PAGE` field (outside the zone) survives | `officecli query field --json` post-build → expect 1 match, `fieldType: page` |
| Heading bookmarks | remove | 71 `_Toc…` bookmarkStart/End pairs | 0 remain | `officecli raw /document` grep `bookmarkStart` post-build → expect 0 (per profile Known Limitation #1, `query bookmark` itself is not trustworthy here) |
| Content-owned media/captions | remove | 6 inline images + 5 "Hình N." captions | 0 remain | `officecli query picture --json` post-build → expect 0 matches |
| Cover page | remove (none existed) | none | none | Visual audit: manuscript begins directly with the title, no separate cover |

## Fidelity repair authority

- Scoped role formatting repair allowed by policy: yes
- Maximum distinct repair iterations per role/issue class: 3 (per `template-policy.md` "Fidelity repair authority" table)
- Visual-review environment and handoff path: `officecli view <file> screenshot` (html render path) is
  confirmed working in this environment; renders written to `render/`. No handoff needed unless the
  backend becomes unavailable mid-build, in which case mark `BLOCKED — VISUAL BACKEND` and hand off
  `work/build.docx` + `fidelity-delta.md`.

| Role/issue class | Template exemplar | Authorized output target scope | Expected typed/visual result |
|---|---|---|---|
| Title/author/affiliation | `paraId 6C31C263`/`4D9B0C48`/`5032FF8C` | G1 paragraphs only | Centered; title bold+caps, author plain, affiliation italic |
| H1 front-matter | `paraId 0840C8F2` ("Tóm tắt") | G2/G3/G5 heading paragraphs only | Bold, justify, 13pt; spaceBefore per content-plan's H1 sub-role rule |
| H1 numbered/appendix | `paraId 6F4F6C3E` | G4/G6 heading paragraphs only | Bold, justify, 13pt, 10pt/10pt spacing |
| H2 | `paraId 7B6CAC6A` | G4 H2 paragraphs only | Bold, black, TNR-cs |
| H3 | `paraId 2CC055AB` | G4 H3 paragraphs only | Italic, TNR, justify, 2pt/2pt |
| Body/abstract-italic/keywords | `paraId 58B30174`/`38699AF8`/`40092BD6` | G2–G5 body paragraphs only | Justify, 13pt, correct italic/mixed-run per role |
| Bullet list | `paraId 0C59BD6B` | The 2 §2.3 bullets only | ListParagraph, `numId=7` reused |
| Reference entry | `paraId 3EC0A233` | The 5 G5 reference paragraphs only | Hanging indent 28.1pt, auto line spacing |
| Table caption | `paraId 48ACB218` | The 1 §4.2 caption paragraph only | Centered italic |
| Results table | `/body/tbl[1]` | The new results table only | Bold header row + bold column-1 |
| Appendix table | `/body/tbl[2]` | The new appendix table only | Bold header row, muted grey column-1 body |

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| `whole-manuscript` start | `/body/p[@paraId=6C31C263]` | Resolved on `work/build.docx`, unique, = `/body/p[1]` | First structural batch (removal) |
| `whole-manuscript` end | `/body/p[@paraId=7C080CD1]` | Resolved on `work/build.docx`, unique, = `/body/p[137]` | First structural batch (removal) |
| Insertion point after removal | `/body` (empty) | Re-query after removal batch confirms 0 paragraphs, 0 tables | Insertion batch |

## Ordered mutation phases

| Phase | Intent | Stable selectors | Re-query after? | Expected readback |
|---:|---|---|---|---|
| 1 | Remove the entire managed zone (2 tables + 137 paragraphs, end-to-start) | `/body/tbl[2]`, `/body/tbl[1]`, `/body/p[137]`…`/body/p[1]` | Yes | `stats` → 0 paragraphs, 0 tables; `section` unchanged; `field` → 1 (header PAGE only); bookmarkStart raw count → 0 |
| 2 | Insert G1–G6 content in strict document order (paragraphs and tables interleaved in one ordered batch so `/body` append order matches the source order) | `add` with `parent=/body` | Yes | `stats` paragraph/table counts match content.md's block counts; outline matches content-plan's heading tree |
| 3 | Apply table header-row bold/color emphasis (not settable via `data` seeding) on both new tables | `/body/tbl[1]/tr[1]/tc[*]`, `/body/tbl[2]/tr[1]/tc[*]`, plus `tbl[1]` body column-1 bold | Yes | Header cells bold; results-table column-1 bold; appendix-table column-1 body color `#444746` |
| 4 | Save, independent readback (validate, issues, structural re-query), render, QA | — | Yes | `validate` passes; visual review confirms every role |

## OfficeCLI batches

Generated via Python into `work/build-remove-zone.json` (139 `remove` commands, identical shape to
the qualified rehearsal) and `work/build-insert-content.json` (ordered `add`/`set` commands built
directly from content.md's parsed blocks, applying the exact typed recipe from template-profile.md
per role — see `run-log.md` for the executed command counts and batch summaries). Table header/body
emphasis applied as a small follow-up `set` batch (Phase 3).

## Rollback/retry rule

If Phase 1 or Phase 2 batch reports any `success: false` item, or if the post-Phase-1 re-query shows
a nonzero paragraph/table/field/bookmark count, stop, discard `work/build.docx`, and re-copy the
template before retrying — never resume mutation on a partially-changed copy with stale assumptions.

## Repair iterations

<!-- Filled during execution if a repairable delta is found; see fidelity-delta.md. -->

## Execution result

<!-- Filled after execution. -->
