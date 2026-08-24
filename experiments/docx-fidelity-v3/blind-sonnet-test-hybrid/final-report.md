# Final report — blind V3 hybrid-scaffold evaluation

Run directory: `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid`
Last updated: 2026-08-19

## Delivery verdict

**QA VERIFIED**

`output/test-computer-vision-hybrid.docx` — 30 pages, 2 physical sections, both managed zones
(`stale-front-matter` removed, `manuscript-body` replaced) executed exactly per the approved
`hybrid-scaffold` policy, all preserved surfaces (cover, section carriers/geometry, headers/footers,
styles/numbering) verified byte-for-byte and pixel-for-pixel unchanged. QA gates 0–8 all pass with
recorded evidence in `qa-report.md`, including actual visual review of a full-document contact sheet
plus 9 full-size pages judged role by role against the template's own exemplars — for the cover and
front-matter-removal roles, against a freshly rendered pristine-template page, not only self-
consistency with the rehearsal copy.

This is `QA VERIFIED`, not `FORMALLY VERIFIED` — representative formatting/readback assurance per
the delivery rule, not exhaustive machine proof. No V2/exhaustive-comparison bridge was run.

## What was built

- **Preserved** (never mutated): the 16-paragraph cover (`BÁO CÁO CHUYÊN ĐỀ` + report title), both
  section carriers/geometries, all 4 headers + 1 footer, `/styles` and `/numbering`.
- **Removed** (`stale-front-matter` managed zone): the stale table of contents (12 headings + 15
  `PAGEREF` fields), the abbreviation glossary table (11x2, borderless), and the stale list of
  figures — 25 paragraphs + 1 table + 15 fields + 2 in-zone bookmarks, all confirmed absent post-build.
- **Replaced** (`manuscript-body` managed zone): the old `GIỚI THIỆU`/`CƠ SỞ LÝ THUYẾT` skeleton,
  old figure+caption, `KẾT LUẬN`, `TÀI LIỆU THAM KHẢO`, and old reference (15 paragraphs + 1 picture
  + 9 in-zone bookmarks) with the complete supplied Markdown: 2 numbered chapters
  (`CHƯƠNG 1. CƠ SỞ LÝ THUYẾT`, `CHƯƠNG 2. ỨNG DỤNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN AI`), 6 numbered
  sub-headings, 52 body paragraphs, 9 data tables (3–4 columns), and an unnumbered
  `TÀI LIỆU THAM KHẢO` heading with 13 references.
- **Repaired** (mandatory bounded repair loop, 5 role classes, each resolved in 1 of the allowed 3
  iterations): heading font size (importer wrote 18/16/15pt instead of the template's inherited
  14pt), body-paragraph typed formatting (importer left plain `Normal` with no justify/spacing/
  indent), reference-paragraph typed formatting plus a deliberate numbering-mechanism adaptation
  (avoiding a double-numbering defect against the literal `[N]` citation markers already in the
  source text), `TÀI LIỆU THAM KHẢO` chapter-numbering suppression, and table header-row bold
  emphasis (no manuscript-body table exemplar existed in this template; used the safest
  non-fabricated default plus one in-vocabulary emphasis already pervasive in the template).

Full evidence trail: `template-profile.md` (analysis/rehearsal), `content-plan.md` +
`build-plan.md` (planning), `run-log.md` + `fidelity-delta.md` (execution/repair ledger),
`qa-report.md` (gates 0–8), `render/` (all screenshots read and judged with the Read tool).

## Session continuity note

This run was interrupted by a host-process exit partway through, after `fidelity-delta.md` and
`run-log.md` had been written but before `qa-report.md`/`final-report.md`. On resume, the prior
session's claims were **not** taken on trust: the actual output file on disk was independently
re-queried (`validate`, `get` on all 5 repaired-role exemplars, `query section/header/footer/field/
picture --json`) before writing the QA report, confirming every repair batch had in fact persisted
correctly and no open delta remained. Two additional full-size pages and a fresh pristine-template
render were captured in this resumed portion for a stronger cross-check (direct pixel comparison
against the actual original template, not only the disposable rehearsal copy).

## Skill friction

- **`officecli query <file> bookmark` silently under-counts.** On this template it returned
  `matches: 0` even though `get` on a specific paragraph showed a `bookmark` child, and a raw
  `w:bookmarkStart` scan found 12. `query "paragraph > bookmark"` and `query "p bookmark"` also
  returned 0. `analyzing-docx-template/references/officecli-inspection.md` lists `query <file>
  bookmark --json` as a standard, trustworthy inventory step with no caveat about this gap — a
  less careful run could conclude a template has zero bookmarks when it has a dozen, and skip the
  "policy must explicitly own each field/bookmark action" check entirely. I compensated by
  cross-referencing PAGEREF field `_Toc*` targets against paragraph proximity in a raw scan, but
  this is a workaround the skill doesn't mention, and the underlying tool gap is worth reporting
  upstream.

- **The markdown importer's typed-formatting behavior is undocumented, and it's exactly the shape
  the repair loop exists for.** `building-docx-from-template/references/input-normalization.md`
  and `officecli-recipes.md` describe the `add /body --type markdown` import's *content-model*
  limitations in detail (links/images degrade to text, table cells lose inline formatting, nested
  blockquotes flatten) but say nothing about its *formatting* behavior: it writes an explicit,
  oversized run-level `size` override on every heading (breaking inheritance from the target
  style's actual size) and leaves body/reference paragraphs on bare `Normal` with zero paragraph-
  level formatting, even when the target style name matches a heavily-formatted template style. In
  this run the deltas were real (18pt/16pt/15pt headings vs. an inherited 14pt baseline; body text
  with no justify/spacing/indent at all) and the mandatory repair loop handled them correctly and
  quickly — but nothing in the skill flags this as a *near-certain* consequence of the markdown
  import path, so a less careful run could plausibly skip the post-import formatting comparison
  and ship headings at the wrong size.

- **No guidance for "the only template table exists in a zone being deleted."** `building-docx-
  from-template/references/component-support.md` requires "an appropriate exemplar, shape check,
  header/cell readback" for tables but doesn't address the (plausible, and here actual) case where
  a hybrid-scaffold template's only table sits in the stale-front-matter zone being removed, with
  no table anywhere in the surviving manuscript-body. It's ambiguous whether that doomed-zone table
  is legitimate typed-baseline evidence (I judged yes, since typed properties can be read before
  deletion) or should be treated as "no exemplar exists" outright. I documented the judgment call
  at length in `template-profile.md`, but the skill itself gives no default answer, which cost real
  analysis time working out a defensible position from RULE.md's general "do not fabricate a
  fallback" / "measured typed recipe" language.

- **No guidance for "content already carries its own citation numbering literal text."**
  `component-support.md`'s "Lists" rule ("Require a rehearsed list/numbering path and exemplar or
  explicit recipe; never flatten to body") reads as pushing toward reusing the template's numbered-
  list exemplar for the reference role. Here the template's own reference exemplar used an
  auto-numbered `List Paragraph` (renders "1."), while the supplied Markdown already contained
  literal `[1]`…`[13]` markers matching its own inline citation style — reusing the exemplar's
  numbering mechanism verbatim would have produced a visible "1. [1] Krizhevsky…" double-numbering
  defect. This is a predictable clash for any academic-report template paired with pre-numbered
  content, but the skill has no language distinguishing "reuse the exemplar's typed formatting" from
  "reuse the exemplar's numbering mechanism" — I resolved it by keeping the former and discarding
  the latter, documented as a reasoned, disclosed adaptation (`SUPPORTED WITH REVIEW`), not a silent
  rewrite. A less careful run could go either way: blindly clone the numbering (visible defect) or
  refuse the whole reference group as `UNSUPPORTED` (unnecessary rejection).

- **Positive observation, not friction:** the deterministic `paraId` generation (the rehearsal copy
  and the final output copy — two independent `cp` + identical markdown-import operations —
  produced byte-identical new `paraId`s for every inserted node) made the two-skill workflow
  unexpectedly efficient: the exact repair recipe proven during analysis-phase rehearsal transferred
  to the build phase with zero adjustment, only independent re-verification (never blind reuse, per
  `build-plan.md`'s own anchor-resolution rule). This isn't documented anywhere in either skill and
  might be coincidental to this OfficeCLI version rather than a guaranteed contract — worth
  confirming before anyone relies on it deliberately.

- **Environment note, not a skill defect:** no `officecli` MCP server was registered in this session
  (confirmed via `ToolSearch`), so the entire run used the CLI fallback throughout, exactly as both
  skills' "MCP first, CLI fallback" rule permits.

## Files produced

- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/template-profile.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/content-plan.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/build-plan.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/run-log.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/fidelity-delta.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/qa-report.md`
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/final-report.md` (this file)
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/work/rehearsal.docx` (disposable rehearsal copy, retained as evidence)
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/output/test-computer-vision-hybrid.docx` (delivery)
- `/home/minhquang/research/agentic-ai/experiments/docx-fidelity-v3/blind-sonnet-test-hybrid/render/` (all screenshots — contact sheets and full-size pages — for rehearsal, output, and 2 fresh pristine-template comparison pages)
