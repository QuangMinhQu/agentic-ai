# QA report

Output: `output/document.docx`
Last updated: 2026-08-19

| Gate | Status | Evidence command/review | Result and fixes |
|---:|---|---|---|
| 0 Scope/content integrity | PASS | `content-plan.md` Coverage check; `sha256sum`/`md5sum` on template.docx/content.md before and after (unchanged) | All 18 headings, both abstracts/keyword lines, every body paragraph, the 1 bullet list, 1 inline-code span, 1 bracketed caption, both tables, all 5 references mapped to G1–G6; the 2 Approved transformations (caption brackets, inline-code delimiter) are typography-only, no wording/data changed; no sentinels/placeholders in delivered output |
| 1 Preconditions | PASS | `template-profile.md` QUALIFIED status re-read; `template-policy.md` APPROVED, same SHA-256; anchors re-resolved unique on `work/build.docx` before mutation (run-log.md step 2) | managed-manuscript mode preconditions all met per `mutation-authority-execution.md` |
| 2 Execution integrity | PASS | run-log.md steps 3–9; output is a copy (`work/build.docx`, never the original); `officecli save`/`close` completed | 139/139, 73+2/75, 73/73 batch items succeeded across the three mutation phases, 0 failures |
| 3 Schema/issues | PASS | `officecli validate` (clean, both mid-build and final); `officecli view … issues --json` → 31 issues, all `F*` "Body paragraph missing first-line indent" | This is the known template-inauthentic heuristic documented in `template-profile.md` Known Limitation #2 — the original, unmodified template's own body paragraphs also lack first-line indent, confirmed by direct readback. Not applied as a "fix" since doing so would diverge from the template. No schema/critical issue of any kind. |
| 4 Structural policy conformance | PASS | run-log.md "Policy-owned actions" table; `/section[1]` format dict compared before/after (byte-identical); header/footer content unchanged; `numId=7` reused, no new numbering definition; no style edited | TOC/PAGEREF fields 26→1 (header PAGE only), bookmarks 71→0, images 6→0, all as declared; no unexpected blank pages (confirmed page 7 is beyond content, not an in-document blank page) |
| 5 Semantic structure | PASS | `officecli view … outline` — all 24 headings present in correct nesting (10 H1, 13 H2, 2 H3, matching `heading 1/2/3` style counts exactly); title correctly excluded from the outline (style `Normal`, matching both request.md's decision and the template's own convention) | The genuinely empty §4.3.2 heading (no body text in the source) is present with nothing after it, matching content.md exactly — not an omission |
| 6 Formatting readback | PASS (after repair) | Per-role readback against `template-profile.md` exemplars: title/author/affiliation, H1 both sub-roles (spot-checked "Tóm tắt"=24/6pt, "Abstract"/"Tài liệu tham khảo"=none/6pt, numbered+"Phụ lục 1"=10/10pt), H2/H3, body/abstract-italic, mixed-run keywords ×2, inline-code run, bullet list (`numId=7` reused), reference hanging-indent, table caption, both table shapes/header/body-emphasis | 2 deltas found and repaired — see `fidelity-delta.md` (inline-code font `font.latin`; 114-paragraph `lineSpacing`). Both kept, both verified by re-readback. No further deltas found on re-check. |
| 7 Visual audit | PASS (after repair) | Rendered and read back, all on the final repaired copy: template baseline (`render/template-contact.png`, `render/template-page1.png`) and output (`render/build-contact-v2.png`, `render/build-page1-fixed.png`, `render/build-v2-page2..7.png`) | Every role visually reviewed against its template exemplar: title/author/affiliation block density, heading hierarchy, bullet glyph (hyphen, matching the template's own numId=7 rendering), inline-code font distinction (confirmed on `render/build-v2-page3.png`), table borders/header emphasis/column emphasis, reference hanging indent, header page-number field (confirmed present on every page including page 1, matching the template's own — pre-existing, non-`titlePg` — behavior), section transition into the appendix table, and a clean 6-page end with no trailing blank page (`render/build-v2-page7.png` confirmed blank/beyond-content). The pre-repair renders (`build-page1..8.png`, `build-contact.png`) that first surfaced the lineSpacing delta were reviewed in-session and then superseded/removed during cleanup once the post-repair `build-v2-*`/`build-page1-fixed` set was generated as the durable evidence trail — see `run-log.md` step 22a. |
| 8 Delivery claim | — | See below | `QA VERIFIED` |

## Delivery claim

**`QA VERIFIED`**

## Limits and transformations

- Two Approved transformations from `content-plan.md` were applied: the §3.3 inline-code span
  (backtick delimiters replaced by a Consolas run, text unchanged) and the §4.2 bracketed caption
  line (enclosing `[`/`]` dropped, rendered with the template's own caption typography). Both are
  typography-only; no wording, data, or citation content was added, removed, or reworded.
- The bilingual keywords-line mixed-run recipe (bold label + normal remainder) is extrapolated from
  the template's one available English "Keywords:" exemplar; no Vietnamese "Từ khoá:" exemplar
  exists in the template. Recorded as a limitation in `template-profile.md`, not a fabrication —
  the typed pattern (bold label, normal body) is identical either way.
- The H1 front-matter `spaceBefore` has no single value that reproduces the source template exactly
  at every position (the template itself is inconsistent: 24pt/unset/unset across its three
  unnumbered headings). The build reproduces this per-position, citing the same template evidence —
  see `template-profile.md` Known Limitation #3 and `content-plan.md`'s H1 sub-role rule.
- content.md's second (English) H1 title is rendered with the generic front-matter H1 recipe, not
  the template's own (unused, bold/caps/centered `Normal`-style) secondary-title convention — this
  is an explicit instruction from `request.md` ("subsequent H1/H2/H3 nodes retain outline roles"),
  not a build limitation.
- `officecli view … issues` reports 31 "missing first-line indent" findings that do not apply to
  this template family (see Gate 3). No other issue of any severity was found.

## Policy conformance

| Managed action | Required post-state | Observed post-state | Status |
|---|---|---|---|
| Whole-manuscript body replace | Only content.md-derived body content remains | 73 paragraphs / 2 tables, all traced to G1–G6 in `content-plan.md` | MATCH |
| TOC/PAGEREF removal | No stale PAGEREF/TOC fields | 1 field remains, `fieldType: page`, inside preserved `/header[2]` | MATCH |
| Heading-bookmark removal | No old heading bookmark targets | 0 `bookmarkStart` (raw-XML grep) | MATCH |
| Content-owned media/caption removal | No old inline image relationships or figure captions | 0 pictures; the only caption present ("Bảng 1. …") is a G4 exception sourced from content.md itself, not template-owned | MATCH |
| Cover-page absence | Markdown title/author content begins the manuscript normally | Confirmed by visual audit of page 1 | MATCH |
| Section/header/footer/style/numbering preservation | Unchanged invariants | `/section[1]` format byte-identical pre/post; header/footer content unchanged; no style edited; `numId=7` reused not created | MATCH |

## Fidelity deltas and repair loop

Ledger: `fidelity-delta.md`

| Role/issue | Initial delta | Repair iterations | Final typed/visual state | Result |
|---|---|---:|---|---|
| §3.3 inline-code run font | `font.ascii`/`font.hAnsi` prop names silently ignored; run rendered in default Times New Roman | 1 | `font.latin: Consolas` confirmed by readback and visually distinct on the rendered page | ACCEPTED |
| Title/author/affiliation/H1/body/abstract/keywords/bullet `lineSpacing` (114 paragraphs) | Property omitted from the condensed build recipe; visibly looser vertical rhythm than the template | 1 | `lineSpacing: 1.3pt`, `lineRule: atLeast` on all 114 targets; re-rendered title-block density matches the template | ACCEPTED |

## Output facts

- Pages/sections: 1 physical section (unchanged from template); 6 rendered pages (html render path; native Word repagination unavailable in this environment — see Known Limitations)
- Visual review status: Reviewed — contact sheet + 9 full-resolution pages read back and judged directly against the template's own render (both pre- and post-repair)
- Original template unchanged: yes (SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`, verified at start and end of the run)
- Original content unchanged: yes (MD5 `32c9ef9ecdf65963b75f05b212dc93a5`, verified at end of the run)
