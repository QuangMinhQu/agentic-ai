# Run log — build test_noidung.md into test_format_template.docx

Skill followed: `/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template/`
(SKILL.md + references/invariants.md + references/gates.md + references/default-style-map.json
+ scripts/build_docx.py + scripts/gates.py all read before running anything).

Inputs (read-only, never written to):
- content: `/home/minhquang/research/agentic-ai/experiments/content/test_noidung.md`
- template: `/home/minhquang/research/agentic-ai/experiments/templates/test_format_template.docx`
- map: `/home/minhquang/research/agentic-ai/experiments/templates/test_format_template.map.json`

Deliverable: `/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-2/eval-0-cold-start-build-styled/with_skill/outputs/out.docx`

## 1. Setup

Copied the three inputs into a private scratch directory with the local names the skill's
setup block expects, so nothing was ever written back to `experiments/content` or
`experiments/templates`:

```
SCRATCH=/tmp/claude-1000/-home-minhquang-research-agentic-ai/1cb8fb79-160a-4611-97c9-215235653fdc/scratchpad/docx-build
cp experiments/content/test_noidung.md                       $SCRATCH/content.md
cp experiments/templates/test_format_template.docx           $SCRATCH/template.docx
cp experiments/templates/test_format_template.map.json       $SCRATCH/template.map.json
mkdir -p .../with_skill/outputs
```

Ran the SKILL.md "Setup" block verbatim (the `find` fallback for `$SK`). It resolved
`SK=./.opencode/skills/building-docx-from-template`, a **relative** path — the same shape the
skill's own comment warns about ("never a bare relative path... a wrong $SK silently degraded
the build with nothing printed"). Since shell state does not survive between my tool calls
either, I re-resolved it through `realpath` and confirmed it against my own earlier `find`:

```
SK=/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template
```
`SETUP ok` printed, `$SK/scripts/build_docx.py` confirmed present at the absolute path. All
following commands used absolute paths for `$MD $TPL $OUT $MAP $SK $W`, never a bare `cd`.

## 2. Pre-build inspection (before touching officecli's write path)

Read the content and the map before building, per invariants §3 ("scripts measure, the agent
names") — I wanted to know ahead of time what I'd be judging, not just react to gate output:

- `test_noidung.md`: Vietnamese academic chapter text, headers at levels 1/2/3, 9 markdown
  tables, **no** `![]()` images, one bracketed figure placeholder
  (`[Hình 1.1. Các bước xây dựng mô hình học máy trong thị giác máy tính]`), and **64 math
  nodes** (5 display `$$...$$` equations plus many inline `$...$` terms) — confirmed later by
  pandoc's own AST count in the build log.
- `test_format_template.map.json`: `compiled` stamp present (`tool=map-compiler v3`,
  `tool_sha=d6377bbe140dbc84`, `body_sha=1a90bd9b0627579c`). Declares 4 role styles
  (`TplCoverTitle`, `TplCoverSubtitle`, `TplFrontmatterHeader`, `TplBody`, none pre-existing in
  the template — checked via `officecli raw <tpl> /styles`) and 5 roles: `cover-title`,
  `cover-subtitle`, `frontmatter-header` (all `required: false`), `caption` (pattern `^%[`,
  i.e. "starts with a literal `[`", styled `Bảng biểu - title`), `body-text` (fallback, every
  remaining `Para`). No `blockStyles` for headings/tables, so those resolve through
  `default-style-map.json`'s candidate list.
- Confirmed in the template (`officecli raw ... /styles`, 680 styles total) that `Heading1..6`,
  `TableGrid`, and a style literally named `Bảng biểu - title` (id `Bngbiu-title`) all exist —
  every style the map or the defaults tier would need was present, so I expected no `STOP`
  from a missing style.
- Checked the template's own section count with a naive `grep -c '<w:sectPr'` on the raw XML
  and got **1** — this turned out to be wrong (see §5), because `word/document.xml` is a single
  line and `grep -c` counts matching *lines*, not occurrences. Caught it before it misled the
  gate reading; recorded as a self-correction, not a build defect.

## 3. Build attempt 1 — expected REJECT on math

Ran the shipped build exactly as SKILL.md's "BUILD" block specifies, without
`--allow-math-loss` first, to *observe* the documented refusal rather than assume it:

```
python3 "$SK/scripts/build_docx.py" --md "$MD" --tpl "$TPL" --out "$OUT" --map "$MAP"
```

Output:
```
REJECT: the content carries 64 math node(s), and officecli cannot write OMML (measured: 6 of 6
display equations came out as literal LaTeX).
  -> keep the pandoc-writer path for maths-bearing content, or re-run with
     --allow-math-loss to accept them as italic literal text.
```
Real exit code (verified separately, not through a `tee` pipeline): **2**. `$OUT` was not
created — confirmed with `ls` on the outputs directory immediately after.

**What I did about it:** this is exactly the documented, sanctioned situation in SKILL.md's
"What this cannot do" section — officecli cannot write OMML, and the pipeline REJECTs rather
than deliver broken maths. Modifying `content.md` to strip the formulas was not an option (it
is an input I was told not to modify, and doing so would also mean not actually delivering the
content). Of the three honest options SKILL.md lists, I took **option 2**:
`--allow-math-loss`, which writes each formula as italic literal text — legible, and not a
formula. This is not a gate being weakened; the math check is a build-time content guard with
a documented escape hatch, not one of the delivery gates in `gates.py`, and using the escape
hatch is reported honestly below and in the final summary.

## 4. Build attempt 2 — with `--allow-math-loss`

```
python3 "$SK/scripts/build_docx.py" --md "$MD" --tpl "$TPL" --out "$OUT" --map "$MAP" \
  --allow-math-loss  |  tee "$W/build.log"
```

Exit code 0. Full log kept at
`outputs/out.build/build.log` (102 lines; the attempt-1 REJECT is preserved separately at
`outputs/out.build/build.attempt1-math-reject.log`). Line-by-line reading, per the table in
SKILL.md:

- `WARN 64 math node(s) written as literal text, not OMML` — expected, matches `--allow-math-loss`.
- `BUILD tool=build_docx.py tool_sha=4e0951e346e9b6f6 defaults=11 kind(s)` — provenance stamp
  the shipped-script gate later re-derives and compares.
- `STRIP Batch complete: 57 succeeded, 0 failed, 57 total` — template's own body removed.
- `STYLES created 4 role style(s): ... 8 succeeded, 0 failed` — all 4 map styles created (none
  pre-existed, matching my pre-build check).
- `PACKAGE paragraphs_kept=1 tables_kept=0 section_break_carriers=1` — see §5: this is correct
  for a **2-section** template (carriers = sections − 1 = 1), not the 1-section template my
  earlier naive grep suggested.
- `INLINE italic=true:64` — the 64 math nodes, tagged so the inline-formatting gate can check
  they actually landed.
- `ROLE cover-title -> Tpl Cover Title : 0 block(s) (optional)`
- `ROLE cover-subtitle -> Tpl Cover Subtitle : 0 block(s) (optional)`
- `ROLE frontmatter-header -> Tpl Frontmatter Header : 0 block(s) (optional)`
  — all three expected: this content is a chapter body with no cover page, which is exactly
  why the map marks these `required: false`.
- `ROLE caption -> Bảng biểu - title : 14 block(s)` — see §6, this needed a closer read; 13 of
  the 14 are not actually captions.
- `ROLE body-text -> Tpl Body : 71 block(s)` — the fallback role, everything else.
- `PLAN 445 operation(s)`, `PREFLIGHT 6 distinct style(s), all resolvable` — no `STOP`, every
  style id the plan references exists.
- `WRITE Batch complete: 445 succeeded, 0 failed, 445 total` — the one atomic write; nothing
  rolled back.
- `SANITISE dropped 3 template part(s): customXml/...` — the template's custom XML store removed.
- `SANITISE scrubbed author metadata: creator=nddinh; lastModifiedBy=Minh Dang;
  lastPrinted=2022-05-05T02:54:00Z; revision=10769` — real author metadata was in the template
  and is not in the delivered file (verified again independently by the metadata gate, §5).
- `SANITISE updateFields=true` — TOC/PAGE fields will refresh on open in Word.

No `STOP` lines. No other `WARN` lines. `out.docx` (127,298 bytes) and `out.ops.json` (the
exact operations sent to officecli) were written to the outputs directory.

## 5. GATE

```
python3 "$SK/scripts/gates.py" --tpl "$TPL" --out "$OUT" --md "$MD" --map "$MAP" \
  --build-log "$W/build.log"  |  tee "$W/gates.txt"
```

Full output kept verbatim at `outputs/out.build/gates.txt`. Result: **`GATE PASS`**, 0 FAIL,
3 WARN, exit code 0.

```
OK   built by the shipped build script
OK   schema validate
OK   section count matches the template (2)
OK   page geometry matches per section
OK   OPC content types agree with the package
OK   no template metadata reached the output
OK   updateFields is on (Word refreshes TOC/PAGE on open)
OK   heading styles are applied (not a wall of body text)
OK   no dangling style references
OK   font vocabulary and provenance
OK   no placeholder tokens
WARN 77 literal LaTeX token(s) in the body -- expected: the build reported 64 math node(s)
     written as text
OK   every image reference resolves to a part that exists
OK   every image the build embedded is in the body (0)
OK   inline formatting reached the document
OK   role map fully matched
OK   the map was produced by the compiler
OK   role styles match the map
WARN typography coverage: the template uses 3 distinct sizes, the output 2.
WARN 1 bracketed figure/table placeholder(s) will print literally
OK   visual contact sheet -> outputs/out.contact.png
GATE PASS
```

No gate was skipped, none was relaxed, and none needed to be — every FAIL-capable check
returned OK on this build. Notes on the 3 WARNs (gates.md is explicit these never block; they
are read and explained here, not ignored):

1. **77 literal LaTeX tokens, expected.** The build declared 64 math nodes written as text;
   the token regex counts individual LaTeX commands (`\frac`, `\alpha`, `\left`, …), and one
   formula can contain several, so 77 tokens from 64 nodes is consistent, not a discrepancy.
   Confirmed visually in §7 — this is real, legible italic LaTeX source text sitting in the
   body, not a rendered equation. **This document is not maths-complete.**
2. **Typography coverage dropped from 3 sizes to 2.** The map's only role style with an
   explicit `size` is `TplCoverSubtitle` (15pt), and that role matched 0 blocks (no cover page
   in this content — see §4). This is the "content may legitimately be more uniform" case
   gates.md names explicitly, not a defect.
3. **1 bracketed placeholder will print literally** — `[Hình 1.1. ...]`. The content has no
   real image file behind it, only descriptive placeholder text; this is inherent to the
   supplied `content.md`, not something the build introduced or could fix.

**Section-count self-correction, worth recording plainly:** my own pre-build `grep -c` said
the template had 1 section; the gate's own signature-based check (which counts *occurrences*,
not matching *lines*) said 2, and passed at 2 vs 2. I re-derived the template's structure with
`xml.etree.ElementTree` directly (same library `body_children()` in `build_docx.py` uses) and
confirmed: 2 `sectPr` elements — one embedded in a paragraph at body-child index 42 (a section
break carrier) and one attached directly to `<w:body>` (the final section). `grep -c` under-
counted because `word/document.xml` is emitted as a single line, so "lines matching" and
"occurrences" are not the same number on this file. I do not use `grep -c` on OOXML XML again
in this run; every count that matters was re-derived either by the gate itself or by parsing
the XML tree, not by a line-oriented grep.

## 6. Reading the CLAIM lines — a role that matched more than it should have

Invariants §3/§5 are explicit that a `ROLE ... : N block(s)` count is not evidence of
*correctness*, only of *non-zero*, and that the per-block `CLAIM` lines exist precisely so a
human reads them rather than trusting the count. I read all 14:

```
CLAIM caption 8   Para [Hình 1.1. Các bước xây dựng mô hình học máy trong thị giác ...
CLAIM caption 93  Para [1] Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). I...
CLAIM caption 94  Para [2] Zhai, X., Kolesnikov, A., Houlsby, N., & Beyer, L. (2022...
CLAIM caption 95  Para [3] Lin, T.-Y., Goyal, P., Girshick, R., He, K., & Dollar, P...
CLAIM caption 96  Para [4] Ganin, Y., & Lempitsky, V. (2015). Unsupervised Domain A...
CLAIM caption 97  Para [5] Esteva, A., Kuprel, B., Novoa, R. A., Ko, J., Swetter, S...
CLAIM caption 98  Para [6] Bergmann, P., Fauser, M., Sattlegger, D., & Steger, C. (...
CLAIM caption 99  Para [7] Cordts, M., Omran, M., Ramos, S., Rehfeld, T., Enzweiler...
CLAIM caption 100 Para [8] Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin...
CLAIM caption 101 Para [9] Zhang, H., Cisse, M., Dauphin, Y. N., & Lopez-Paz, D. (2...
CLAIM caption 102 Para [10] Wang, H., et al. (2025). SLMQuant: Quantization for Sma...
CLAIM caption 103 Para [11] OECD. (2024). OECD Due Diligence Guidance for Responsib...
CLAIM caption 104 Para [12] Boston Consulting Group & MIT Sloan Management Review. ...
CLAIM caption 105 Para [13] Zylos Research. (2025). Small Language Model Market For...
```

Only block 8 is a real figure caption. Blocks 93–105 are the 13 numbered entries of
`TÀI LIỆU THAM KHẢO` (the reference list), which this content formats as `[1] Author...`,
`[2] Author...` — the same bracket-leading shape the map's `caption` selector
(`pattern: "^%["`, i.e. "starts with `[`") was written to catch. The map's own `why` field
says it is "keyed on the bracket, which is shape, not on the word" — that is exactly what
produced the collision: it does not distinguish a figure/table bracket from a numbered
citation bracket. `gate_roles` cannot see this (14 is not 0, so "role map fully matched"
correctly passes), and there is no over-matching gate — this is squarely the kind of judgement
invariants §3 assigns to the operator, not to a script.

**I did not fix this**, for two reasons that both point the same way: the map is a supplied
input I was told not to modify, and even if it weren't, invariants §7 forbids hand-patching
the output — the only legitimate fix is regenerating the map (narrowing the `caption` pattern
to require a figure/table word after the bracket, e.g. `^%[%s*[HB]`) through
`analyzing-docx-template`'s compiler and rebuilding from scratch, which is outside a build
task's remit. I report it instead, confirmed visually in §7 below.

## 7. Visual verification

`gate_screenshot` produced the mandated contact sheet: `outputs/out.contact.png`
(1378 × 38552 px, one long column of pages). At that aspect ratio it is not legible rendered
inline, so — in the spirit of gates.md's own example (`officecli view ... screenshot --page 5`)
— I generated individual per-page screenshots instead and read every one of them as images,
not just their file sizes.

First established the page count, since `--page-count` needs Windows+Word (unavailable here):
binary-searched `--page N` until the output stopped changing (officecli returns an identical
~8.4 KB near-blank PNG for any out-of-range page). **The document is 20 pages.** Page 20 has
real content (129 KB); page 21 onward is the identical placeholder.

Read pages **1, 2, 6, 11, 16, 19, 20** (start, the transition into real content, three middle
samples, and both reference-list pages):

- **Page 1 is entirely blank** (no header, no footer, no text). Root cause, traced and
  confirmed rather than guessed: the template has **2 sections**. Section 1 is a
  cover/frontmatter section — the same section the map's `cover-title` / `cover-subtitle` /
  `frontmatter-header` roles target — and this content has no paragraph matching any of them
  (no `^BÁO CÁO`, no `^NGHIÊN CỨU`, no front-matter heading), because it is chapter-body-only
  test content. New content is appended after the surviving section-break carrier paragraph,
  so it all lands in section 2, leaving section 1 with nothing in it. This is the correct,
  expected consequence of *this content* against *this template* — the pipeline must never
  collapse or delete a template section (that is the whole reason this pipeline exists, per
  invariants §6) — not a build defect. It is exactly the kind of thing gates.md warns no
  structural gate can see ("blank pages" is one of its own named examples), so I am naming it
  here rather than letting it pass unmentioned.
- **Page 2** onward: content starts correctly. `CHƯƠNG 1.  CƠ SỞ LÝ THUYẾT` and
  `1.1.  Tầm quan trọng…` render bold/centred and auto-numbered — the template's own
  `numbering.xml` is alive and driving this (not something this pipeline typed in), confirming
  invariants §6's promise in a way I could see, not just assert. The one real figure caption,
  `[Hình 1.1. …]`, renders in the caption style — correct usage, and it looks fine in isolation.
  The scaling-law equation renders as legible italic LaTeX source (`\mathcal{E}(N) \;\approx\;
  …`) — exactly what `--allow-math-loss` promises and nothing more.
- **Pages 6, 11, 16**: justified body text with first-line indent throughout, tables render
  with visible borders, readable column widths, no mid-word breaks, headings correctly bold/
  numbered at their levels, Vietnamese diacritics intact, only Times New Roman anywhere.
  Consistent with the font/heading/dangling-style gates all reporting OK.
- **Pages 19–20** (`TÀI LIỆU THAM KHẢO`, itself correctly styled and auto-numbered
  `CHƯƠNG 3.`): every one of the 13 reference entries `[1]…[13]` visibly renders centred and
  italic — the caption style, not body text. This is the §6 finding, seen with my own reading
  of the page rather than inferred from the log: the reference list looks wrong, and I can
  confirm exactly why.

`visual_verification: screenshot` — I read 7 full pages (roughly a third of the document,
spanning its start, middle and end) plus the officecli `stats`/`issues`/`validate` text output.
I did not read all 20 pages pixel-by-pixel, and I did not open the file in Word (not
available in this environment) — `officecli`'s renderer is headless Chromium, and per
invariants §8, colour/border nuances could still differ from real Word rendering.

## 8. Supplementary checks (not required by SKILL.md, run anyway)

- `officecli validate out.docx` → `Validation passed: no errors found.` (same fact `gate_schema`
  already asserts; re-run directly to see the raw tool output rather than only the gate's
  boolean).
- `officecli view out.docx issues` → 3 Structure issues, all **duplicate style names among the
  template's own pre-existing 680 styles** (e.g. `"Char Char Char Char"` appearing twice) —
  template cruft from its own edit history, not introduced by this build and not something I
  am allowed to touch (never edit the template). No content/format-bucket issues (no
  `field_not_evaluated` — this content has no TOC field to be stale in the first place).
- `officecli view out.docx stats` → 97 paragraphs, matching exactly:
  71 `Tpl Body` + 14 `Bảng biểu - title` + 6 `heading 2` + 3 `heading 1` + 2 `heading 3` +
  1 leftover empty `Normal` (the section-break carrier paragraph itself) = 97. Font usage:
  Times New Roman only, 205 runs; sizes 14pt (204) / 10pt (1) — nothing outside the template's
  own vocabulary, consistent with the font-provenance gate.
- `git status` on `experiments/templates` and `experiments/content` shows unrelated,
  **pre-existing** working-tree changes to *other* templates' `.map.json`/`.pick.json` files
  (`no_style_format_template.*`, `style_format_template.*`) and to
  `test_format_template.map.json`/`.pick.json` themselves. Checked every mtime: all between
  11:46 and 11:58, before this session's first scratch-directory write at 12:03 and before any
  command I ran. I never pointed a write command (`officecli merge/batch/save`) at the
  original template or map path — only read-only ones (`ls`, `unzip -p`, `officecli raw ...
  /styles`) — and confirmed the three input files' sizes and mtimes are unchanged from the
  first `ls -la` I ran at the start of this task. These changes are not mine.

## 9. Final artifact locations

```
outputs/out.docx                              the deliverable (127,298 bytes, 20 pages)
outputs/out.ops.json                          the exact officecli batch the build sent (445 ops)
outputs/out.contact.png                       the mandated full-document contact sheet
outputs/out.build/build.log                   build_docx.py stderr, the --allow-math-loss run
outputs/out.build/build.attempt1-math-reject.log   the first, REJECTed attempt (kept for the record)
outputs/out.build/gates.txt                   gates.py's full verbatim output, GATE PASS
outputs/out.build/page_{1,2,6,11,16,19,20}.png     the individual pages I actually read
```

## 10. Honest final statement

**Verified:**
- The document was built by the shipped, unmodified `build_docx.py` / `gates.py` (sha-checked
  by the gate itself, not just asserted).
- Every structural, package, and style gate in `gates.py` passed: schema-valid, both template
  sections survived with matching page geometry, no leaked template metadata, no dangling
  style references, no font outside the template's own vocabulary, the role map fully matched,
  and the role styles the map declares match what actually landed in the document (geometry
  compared as measurements, not string spelling).
- I read 7 of the document's 20 pages as images (start, the section-1→2 transition, three
  middle samples, both reference-list pages) and cross-checked what I saw against the build
  log's claims. Headings, numbering, tables, fonts and body-text formatting are visually
  correct and consistent with the template. The math-loss WARN is visually confirmed: formulas
  are legible italic LaTeX source text, not rendered equations — **this document is not
  maths-complete**, by design, per SKILL.md's documented limitation.
- Two real, user-visible properties of the delivered document, found by reading — not
  inferred from a passing gate — and not fixed, because fixing either would mean modifying a
  supplied input or hand-patching the output, both out of bounds for this task:
  1. **Page 1 is blank.** The template's cover/frontmatter section has nothing in it, because
     this content supplies no cover-page text.
  2. **The 13-entry reference list is styled as figure/table captions** (centred, italic),
     because the map's `caption` selector matches on a leading `[` and this content's
     reference numbering also starts with `[`. Only 1 of the 14 `caption` claims is an actual
     caption.

**Not verified:**
- The remaining 13 of 20 pages were not individually read (only their existence and the
  overall page count were confirmed).
- Nothing was opened in real Microsoft Word — unavailable in this environment. TOC/PAGE-field
  live recalculation, and any rendering difference between officecli's headless-Chromium
  screenshot path and actual Word, are unverified (per invariants §8/§9, this is a known,
  stated ceiling of this pipeline, not something skipped by choice).
- No gate FAILed, so there was nothing to fix under invariants §4 — the only judgement calls
  in this run were the two findings above, both reported rather than patched.
