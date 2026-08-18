# Run log — `analyzing-docx-template` cold-start evaluation

Template: `style_format_template.docx` (copied to my own working directory, never touched
under `experiments/templates/`). All outputs live under
`experiments/skill-eval/iteration-1/eval-2-analyze-unseen-template/with_skill/outputs/`.

No separate content `.md` exists for this template. Per the task instructions, that is
stated honestly below rather than worked around: `CONTENT` was left unset for step 6, and
every role in the resulting map and contract is explicitly `UNVERIFIED` against real content.

Read first, as instructed: `.opencode/skills/building-docx-from-template/references/invariants.md`.

---

## 1. Commands run, in order

### Setup (given by the task)
```bash
mkdir -p .../with_skill/outputs/
cp .../experiments/templates/style_format_template.docx .../with_skill/outputs/
```

### Reading, before any command
- Read `.opencode/skills/analyzing-docx-template/SKILL.md` in full.
- Read `.opencode/skills/building-docx-from-template/references/invariants.md` in full (the
  skill's own "read first" instruction).
- Sanity-checked tool versions: `which officecli pandoc python3`, `officecli --version`,
  `pandoc --version`.

### Step 1 — Survey
Pasted the step-1 block from SKILL.md verbatim, with `TPL=style_format_template.docx`. Ran
it as two Bash tool calls (survey commands, then the `while read` declared/-loop) because
that was a convenient place to inspect intermediate output — the *text* of the block was
never altered, shortened, or retyped; both halves are one continuous fenced block in
SKILL.md. Output: `outline`, `stats.txt` ("defines 34 styles, uses 8"), `styles.tsv`,
`used-styles.txt` (8 styles: Normal, List Paragraph, heading 1/2/3, toc 1/2/3), and one
`declared/<style>.txt` per used style.

### Step 1b — pandoc vocabulary / poisoned styles
Pasted the block from `references/style-vocabulary.md` verbatim, unchanged, in one call.
Result: 10 of 12 pandoc-reachable styles POISONED, including `Normal` itself (via
`cs=Angsana New`, not in the template's own measured font vocabulary of
{Times New Roman, Calibri}), plus a `THEME-UNRESOLVED` list for several `*Theme` slots.

### Step 2 — Truthfulness verdict
Pasted the python3 block + the `officecli raw .../styles | grep -oP '<w:rPrDefault>...'`
line verbatim. Result: `verdict.json` → `DIRECT-FORMATTED`, `definitions_truthful=false`
(contradicted: `List Paragraph`, `heading 1`), `map_required=true` (67 real-text `Normal`
paragraphs). Read `verdict.json` back to confirm the file matched the printed output.

### Step 3 — Lens B / free round-trip gate
Pasted the block verbatim: native custom-style census, `roundtrip.md`, `rt.docx`, and the
`census.diff` (Style Distribution only). Result: `Normal: 83` → `BodyText: 50` +
`FirstParagraph: 22`, no heading/toc/custom-style mismatch.

Beyond the letter of the step, I did **not** accept "Normal splits into BodyText/
FirstParagraph, that's expected" as a full explanation without checking the arithmetic —
see §2.1 below. This meant additional commands not in the pasted block:
- `officecli view <TPL|rt.docx> stats` (full, unrestricted) to compare total paragraph
  counts and the `Empty Paragraphs` stat on both sides.
- `officecli query <TPL> paragraph --compact --fields style,text` (unfiltered) plus several
  `awk`/`grep` passes to reconcile how many `Normal` paragraphs are body-only vs. table
  cells vs. empty, cross-checked against `verdict.json`'s `normal_real_text=67`.

### Step 4 — Roles / clustering
Ran `officecli help docx paragraph` to derive `FIELDS` (per the block's own instruction to
compute the field list from the schema, not type it). Pasted the clustering python3 block
verbatim. Result: `clusters.tsv` — 37 clusters, 21 of them carrying real (non-table,
non-empty) text.

Beyond the letter of the step: wrote a short read-only python3 script (not a "block to
paste", just a report format change) to print every non-table, non-empty cluster's **full,
untruncated** text in document order, since `clusters.txt`'s printed samples are capped at
86 characters and 3 lines per cluster — step 4's own text says "read the ranked list with
its sample text... that is the judgement, and it is yours", and 86-character fragments were
not enough to tell a bilingual title from a repeated English sub-title from a discussion
paragraph. Also ran a document-order dump (`officecli query ... paragraph --compact --fields
style,text | grep -v /tbl`) to establish the actual front-matter sequence (title / empty /
author-email / affiliation, interleaved) and `officecli get` on several individual
paragraphs (by `paraId`) for full text and raw run structure — see §2.4.

### Step 5 — Pick (the one hand-authored file)
Read `references/role-map.md` and `references/map-compiler.md` in full, as the step
instructs, before writing any selector. Read `scripts/compile_map.py` itself (permitted:
"read compile_map.py if you need to know what a rejection means; do not reimplement it") to
understand the exact accounting rule (`real - claimed` against `clusters.tsv`'s real-text
column) and the exact `styles[]` geometry vocabulary (`compiled.geom` /`compiled.bool`).

Before writing patterns, ran additional checks that are not part of any pasted block, all
read-only against `roundtrip.md`:
- Confirmed figure/table captions round-trip with literal digits, not Word `SEQ` fields
  (`grep` for the caption text; `officecli raw .../body | grep SEQ` found none).
- Grepped candidate literal anchors (`Đại học`, `Từ khoá`, `Keywords`) against `roundtrip.md`
  for uniqueness/false-positive risk before committing to them as patterns.
- Diagnosed and fixed a Unicode-normalization mismatch (see §2.3) via a small python3
  script, then extracted every Vietnamese pattern anchor (`Hình`, `Bảng`, `Từ khoá`,
  `Tóm tắt`, `Tài liệu tham khảo`, `Đại học`) byte-for-byte from `roundtrip.md` instead of
  typing them.
- Fetched full untruncated quotes for every paragraph I planned to cite in a `why` field, via
  `officecli query ... --fields text`, parsed into a small JSON dict, so no Vietnamese text
  in `pick.json` was hand-typed (see §2.2 — my first attempt hand-typed some and produced
  garbled diacritics).

Wrote `pick.json` via a generator script (`gen_pick.py`, kept in my scratch directory, not
under the template's evidence tree) rather than typing JSON directly, specifically to
guarantee the Unicode/quote correctness above. **The generator script is my own tool for
authoring the one hand-written file the skill allows — it is not, and does not replace, any
skill-supplied block.** `pick.json` itself is a plain, static, human-readable JSON file, and
is the actual artefact judged by the compiler.

### Step 6 — Compile, stamp, dry-run, validate
First attempt: pasted the block verbatim with `TPL=style_format_template.docx`. Failed —
see §2.5 (path resolution). Re-ran with `CC=`/`FILTER=` set to absolute paths, block
otherwise unchanged. Result: `MAP OK: 12 styles, 12 roles` on the **first structurally valid
attempt** — but see §2.6: I did not stop there. Read `dryrun-template.txt`'s `CLAIM` lines
(not just the summary `ROLE ... : N block(s)` counts) for every role, found two real
discrepancies against my own hand-count (`author-emails`: 4 not 5; `figure-caption`: 5 not
6), traced both to ground truth (`officecli get` on specific paragraphs, direct inspection
of `roundtrip.md`), found one was a genuine bug in my map (`subtitle`'s `index`) and one was
a genuine, verified template inconsistency (an image+caption fused into one paragraph, not
fixable via selector). Fixed `pick.json` (regenerated via the same script, only the
`subtitle` role's `index` and two `why` fields changed) and **re-ran the whole step-6 block
again**, per the skill's own instruction ("`MAP REJECT` means fix `pick.json` and re-run the
whole block" — this run was not a `MAP REJECT`, but the same discipline applied since the
map was wrong in a way the compiler's own checks do not catch). Second run: `MAP OK: 12
styles, 12 roles`, `author-emails`/`figure-caption`/`body-text` counts now consistent with
manual verification. Also checked `roles.json`'s `warn` list (empty) and confirmed via
`grep "^CLAIM" ... | awk '{print $4}' | sort | uniq -c` that all 72 claims across every role
are type `Para` — nothing structural (`Header`/`Table`) was swallowed by any role, including
the `body-text` fallback.

### Step 7 — Report
Pasted the block from `references/evidence.md` verbatim. Result: `CONTRACT OK: 8 styles, 12
roles -> TEMPLATE_CONTRACT.md`. Read the generated contract in full and cross-checked one row
against its source file (see §2.7 — a real display bug, not something I introduced).

Did **not** proceed into `building-docx-from-template` (out of scope for this task) and did
**not** hand-edit `TEMPLATE_CONTRACT.md`, `style_format_template.map.json`, or `pick.json`
after compilation, per invariants §7 ("never hand-edit the output") and §3 ("once a
decision has landed, stop re-deciding it").

---

## 2. Where the skill was ambiguous, contradictory, under-specified, or I had to guess

### 2.1 — Step 3's round-trip census: an unverified 1-paragraph residual
The skill explicitly pre-approves `Normal` → `BodyText`+`FirstParagraph` and "empty
paragraphs disappear" as expected, non-failure outcomes of the census diff, and the diff
itself showed zero heading/toc/custom-style mismatch — a clean pass by the skill's own
literal gate. Digging one level further (not required by the step, but in the spirit of the
invariant that an unverified waiver is exactly what burned both prior cold-start runs):
total paragraphs dropped 137→126 (11 lost), all inside the `Normal` bucket. The global
`Empty Paragraphs: 10 → 0` stat verifies 10 of those 11. **The remaining 1-paragraph gap is
not independently explained.** I did not invent a merge story for it (the skill names this
exact failure mode: "Both cold-start runs waved through a `2 → 1` custom-style drop with a
plausible caption-wrapping story that neither verified"). Recorded as unverified, not as a
failure — the skill's own gate criterion (heading/toc/custom-style counts) passed cleanly.

### 2.2 — Hand-typing Vietnamese is unsafe; I caught my own mistake
My first draft of `pick.json` (before the version that was actually compiled) hand-typed
Vietnamese sample quotes directly into `why` fields and produced visibly garbled diacritics
(wrong combining marks, dropped characters) — a transcription error, not a tool bug. I
discarded that draft before running the compiler and rebuilt every quote from `officecli`'s
own `query` output via a small parsing script, so no Vietnamese text in the final `pick.json`
was typed by a human/model hand. This is not something the skill warns about, but it is
squarely the kind of thing invariants §5 ("silence is the enemy") would want caught — a
garbled `why` field is silently wrong prose, not a mechanically-checked value, so nothing in
the compiler would have caught it.

### 2.3 — Unicode normalization mismatch: a real, undocumented pitfall
`officecli`'s text output is consistently NFC (precomposed). **`pandoc`'s round-tripped
markdown (`roundtrip.md`) is inconsistently normalized — neither pure NFC nor pure NFD**
(verified: `text == unicodedata.normalize('NFC', text)` and the NFD equivalent are both
`False` over the whole file). Concretely, "Hình", "Bảng", "Đại học", "Tài liệu tham khảo",
"Phụ lục" all happen to be stored precomposed (NFC) in `roundtrip.md`, while "Từ khoá" and
"Tóm tắt" are stored **decomposed** (NFD: `ư` + combining grave, `a` + combining acute,
etc.) in the same file. A pattern hand-typed the normal way (as any input method produces,
NFC) for `^Từ khoá%p` or `^Tóm tắt` would have **silently matched nothing**, and — because
there is no content corpus — the compiler's own validation would not have caught this as an
error: a pattern matching 0 in the template with no content supplied is only a `WARN`, not a
`bad` (hard reject), and it reads identically to "this is a legitimate structural selector
that just happens not to fire on this document." This is a distinct, more subtle failure mode
than invariants §9's documented `BYTE_CLASS` issue (`%a` matching only the first byte of a
multi-byte character) — that issue is about the **pattern's own class syntax**; this one is
about **the literal bytes of the corpus itself** disagreeing with what a human would type.
Neither `role-map.md` nor `invariants.md` mentions it. I resolved it by extracting every
Vietnamese pattern literal byte-for-byte from `roundtrip.md` (NFD-normalized search, mapped
back to the original substring) rather than typing any of them, and verified each extracted
anchor's uniqueness in the corpus before using it. I recommend this be added as an incident
to `invariants.md` alongside §9's `BYTE_CLASS` note, since the mechanism and the failure mode
(silent, not caught by any gate when no content corpus exists) are exactly what §5 warns
against in general.

### 2.4 — `index` selector semantics are more subtle than `role-map.md` documents
`role-map.md` says: `index` — "only the Nth otherwise-matching block; omit to take all of
them." I read this as "the Nth block in the whole document satisfying `block`/`pattern`/
`section`" and wrote `title` (`index:1`) then `subtitle` (`index:2`), intending `index:2` to
mean "the document's second paragraph" (the title's wrapped continuation line).

**That is not what happened.** The dry-run's own `CLAIM` log (not the summary `ROLE ... : N
block(s)` count, which looked entirely plausible on its own) showed `subtitle` claiming
block **3** — "Nguyễn Hồ Nhật Minh: 11247321@st.neu.edu.vn", an author-email line — while
the true second title line ("để đánh giá rủi ro tổn thương thận cấp tính") fell through,
unclaimed, to the `body-text` fallback. The actual mechanic, reverse-engineered from this
evidence plus a second confirmed-correct case (`abstract-vi`/`abstract-en`, both correctly
scoped by `section` + `index:1`): **`index` counts the Nth match among blocks not already
claimed by an earlier-listed role**, evaluated fresh at each role's own turn. Since `title`
(listed above `subtitle`) already claimed the document's actual first `Para` block,
`subtitle`'s own scan started counting from block 2 onward — so its own "2nd match" landed on
block 3. The fix was `index:1` for `subtitle`, not `index:2` — its first available candidate,
once `title` had already taken the true first one. Re-ran step 6 after the fix; confirmed via
`CLAIM` lines that `subtitle` now claims exactly the intended paragraph and `author-emails`
now claims all 5 (the fifth had been miscounted the same way one level down, since
`subtitle`'s wrong claim did not itself touch an author-email line but the miscount pattern
is the same mechanism family — see the actual before/after `CLAIM` diffs in
`outputs/style_format_template.evidence/dryrun-template.txt`, regenerated by the second
step-6 run).

This is the single most consequential finding in this run: it is a **silent** map-authoring
bug that (a) the compiler's structural/type checks do not catch (the claimed block was still
type `Para`, so no "stolen structural block" warning fired), (b) the summary `ROLE : N
block(s)` count does not surface (both the buggy and the fixed map showed `subtitle:
template=1`, identical), and (c) is only visible by reading the per-block `CLAIM` records —
exactly the distinction invariants §5's own 2026-08-10 incident describes ("a scalar count
cannot separate matched what it was written for from swallowed the document"), just one
selector-key away from the case that incident already documents. I recommend `role-map.md`'s
`index` row be rewritten to state explicitly that counting is scoped to blocks unclaimed at
that role's turn, with a short worked example of two stacked bare-`index` roles, since the
current wording reads naturally (and wrongly) as "position in the whole document."

### 2.5 — Step 6's script auto-discovery does not cover the task's own working directory
The step-6 block's default path (`CC="${CC:-.opencode/skills/analyzing-docx-template/
scripts/compile_map.py}"`) and its fallback (`find . ~/.config/opencode -name
compile_map.py`) both assume the shell's current directory is the project/repo root (or an
ARIS-style `~/.config/opencode` skill install). The task explicitly directs the analysis to
run from a dedicated `outputs/` directory outside the repo's own skill tree, and from there
both the primary path and the `find` fallback failed to locate `compile_map.py` /
`apply_roles.lua` (`find .` only searches under `outputs/`; `~/.config/opencode` does not
exist on this machine — skills here live under the project's own `.opencode/skills/`). The
block's own error message says to set `CC=`/`FILTER=` explicitly, which I did, using the
absolute paths I had already read the files from in step 5. Not a defect in the compiler
itself, but a real gap between "where the skill expects to be run from" and "where the task
tells you to do your work."

### 2.6 — `MAP OK` is not the same as "the map is correct"
Both compiler runs printed `MAP OK` with no `WARN` and no `bad` entries. The first `MAP OK`
map still had the `subtitle` bug from §2.4. This is not a contradiction in the skill (its own
text is explicit: "Note what gate 10 does not do: it compares the document to this map, so if
the map itself carries a wrong measurement, [it] confirms the wrong measurement faithfully")
— but it is worth stating plainly as a working conclusion: **passing `MAP OK` on the first
try is not evidence the map is semantically right**, only that it is internally consistent
and structurally sound. The only way I found the real bug was reading the `CLAIM` log by
hand and cross-checking counts against my own independent read of the document — exactly the
discipline invariants §5 asks for, not something automated by the block itself.

### 2.7 — A concrete display bug in the shipped `evidence.md` contract generator
`TEMPLATE_CONTRACT.md`'s "Styles the body uses" table silently truncates any multi-word font
name at the first space. Ground truth
(`outputs/style_format_template.evidence/declared/Normal.txt`):
`font.ascii=Times New Roman ... font.cs=Angsana New`. What the generated contract shows:
`font.ascii=Times ... font.cs=Angsana`. Root cause: the generator's own regex
(`\b(?:size|bold|italic|align|basedOn|font[^\s=]*)=\S+`) captures the property value with
`\S+`, which stops at the first whitespace — so "Times New Roman" and "Angsana New" (both
real, different font names, not abbreviations) are silently cut down to "Times" and
"Angsana" in the rendered table. This does not corrupt the underlying `declared/*.txt` files
(those remain complete and correct, and are what a downstream build would actually read) but
it does mean **the contract's own displayed font names cannot be trusted at face value** —
which matters specifically because font provenance is invariant §1/§2's central concern. I
did not hand-edit the generated contract to fix this (per §7's "never hand-edit the output"
and the instruction not to paste a different pipeline); flagging it here and recommending the
regex be changed to capture up to the next recognized key or end-of-line instead of `\S+`.

### 2.8 — SKILL.md's step 7 prose does not match `evidence.md`'s actual script
SKILL.md step 7 says: "You supply two things and nothing else: the role names already in
`pick.json`, and one sentence for `note` on where this template keeps its look." The actual
`evidence.md` block is **fully automated** — it takes no manual input at the point it runs,
reads role names from `roles.json`/the compiled map automatically, and (checked by reading
the whole script) **never reads or displays any `note` field anywhere in its output.** I did
set a `note` in `pick.json` (which correctly flows into `style_format_template.map.json`'s
top-level `note`, per `map-compiler.md`'s own schema — confirmed present in the compiled
map), but it does not appear anywhere in `TEMPLATE_CONTRACT.md`. This looks like a stale
description left over from an earlier, more manual version of the step; I ran the shipped
script exactly as written rather than trying to reconcile the prose by hand-inserting a note
into the generated contract.

### 2.9 — A phantom file reference in `evidence.md`'s own layout table
`references/evidence.md`'s layout table lists `MANIFEST.txt` as "written by every block
appends" / "read by contract footer." No block pasted at any step (1, 1b, 2, 3, 4, 6, 7) ever
writes to a file by that name, `references/evidence.md`'s own step-7 script never reads one,
and a repo-wide grep for `MANIFEST` inside both docx skills' directories finds exactly the
one mention in that table row. Confirmed no such file exists anywhere under the evidence
directory. Not load-bearing (nothing depends on it), but a dead/stale reference worth fixing.

### 2.10 — Cluster-merging judgement: grounded in the compiler's schema, not just visual intuition
`role-map.md` explicitly licenses exactly one merge case: colour-only differences between
clusters are "Google-Docs export noise... merge them." Several of my clusters differ instead
by `bold.cs`/`font.ea`/`italic.cs` (e.g. cluster #3 vs #10 vs #16, all "body-text"; cluster #5
vs #11, both "references"). I did not merge these on my own visual judgement about whether
those properties "render." Instead, reading `compile_map.py` directly showed the map's
`styles[]` geometry vocabulary is fixed to `compiled.geom` (`size, align, indent,
spaceBefore, spaceAfter, hangingIndent, firstLineIndent, rightIndent`) and `compiled.bool`
(`bold, italic`) — `color`, `bold.cs`, `italic.cs`, `font.ea/cs`, `lineSpacing`, `lineRule`
are outside that vocabulary entirely and **cannot** contribute to a role's style regardless of
what I decide. So clusters differing only in fields outside that vocabulary produce
byte-identical `styles[]` entries by construction, not by my guess about rendering. Where a
cluster differed by a field that **is** in the vocabulary (`rightIndent` on cluster #31 vs.
body-text's #3; `rightIndent` variance across the figure-caption siblings), I did not merge
silently — I picked one canonical cluster and disclosed the dropped geometry explicitly in
`skipped`/`why` rather than averaging or hiding it. `role-map.md`/`SKILL.md` do not state the
geometry vocabulary anywhere in prose; it is only visible by reading the compiler script,
which step 5's own text permits ("read `compile_map.py` if you need to know what a rejection
means") but does not require for ordinary use — a colder read of just `SKILL.md` step 4/5
would not have surfaced this and could plausibly have produced either far more roles (one per
raw cluster) or an unjustified, purely-visual merge.

### 2.11 — The affiliation selector is a disclosed, not resolved, weak point
This template's affiliation lines ("Khoa Khoa học dữ liệu và Trí tuệ nhân tạo, Trường Công
nghệ, Đại học Kinh tế Quốc dân") carry no digit/footnote-marker prefix, unlike
`role-map.md`'s own worked example (`^%d+%u`, "affiliation lines open with a superscript
index then an uppercase word"). I used a literal keyword match on "Đại học" ("University"),
verified unique against this document (5/5 hits, zero false positives among ~188 Para
blocks) — but this is a Vietnamese-specific convention word that will not fire on a
non-Vietnamese future content file. No stronger structural anchor was measurable on this
template. Recorded as a disclosed limitation in the role's `why`, not solved.

---

## 3. Steps skipped or partially done

- **None of steps 1–7 were skipped.** The one branch explicitly named by the task — "there is
  no separate content `.md` for this template, so the step that asks whether one exists
  should be answered honestly" — was answered honestly: `CONTENT` was left unset for step 6,
  and the contract correctly and automatically states every role is `UNVERIFIED` as a result
  (this is the tool's own output, not something I added).
- Step 6 was run **twice** in full (not partially) — the first run was a legitimate `MAP OK`
  that I chose not to treat as final, for the reasons in §2.4/§2.6. This is a repetition of
  the whole block, not a partial run, and both runs' full output is preserved in
  `outputs/style_format_template.evidence/dryrun-template.txt` (second run overwrote the
  first; the first run's counts are quoted verbatim in §2.4/§1 above from my own terminal
  capture) and `roles.json`/`style_format_template.map.json` (final, second-run state).
- I did not run anything from `building-docx-from-template` (build/gates 1–10). Out of scope
  for this task, which is scoped to `analyzing-docx-template` only.
- I did not open the `.docx` in Word or any renderer at any point. No visual claim is made
  anywhere in `pick.json`, the map, or the contract — every place a visual question came up
  (the figure-caption `rightIndent` variance, whether it was deliberate) is explicitly marked
  "not verified visually," per invariants §8.

---

## 4. Conclusions

**Verdict (computed, step 2):** `DIRECT-FORMATTED`. `definitions_truthful=false` (2 of 8 used
styles — `List Paragraph`, `heading 1` — contradict their own declarations).
`map_required=true` (67 `Normal` paragraphs carry real, distinctly-formatted text). The
template's typographic identity — title, authors, affiliation, abstract, keywords, figure/
table captions, references, body prose — lives almost entirely in direct paragraph formatting
on `Normal`, not in named styles; only 8 of 34 declared styles are ever used, and most of
what makes the document look like an academic paper is invisible to a style-name-only build.

**Map (step 5/6):** 12 roles compiled from 12 of the 21 real-text-carrying clusters, with the
other 9 disclosed in `skipped` with a reason each (same-role siblings differing only in
non-modelled properties; genuine template inconsistencies; one deliberately-unmodelled
template-specific bilingual convention). `MAP OK`, zero `WARN`, zero `bad`, on the corrected
second run. All 72 block claims across every role are type `Para` — no `Header`/`Table` block
was swallowed by any role, checked directly against the `CLAIM` log rather than assumed.

**What step 7's generated contract itself states as still unverified** (quoted from
`TEMPLATE_CONTRACT.md`, not restated from memory):
- "No content corpus was supplied, so the `in real content` column is `n/a` and every
  selector here is **UNVERIFIED**: a dead selector and a legitimate shape selector are
  indistinguishable from the template alone." — applies to **all 12 roles**.
- "layout: gates 1-10 are structural. Nothing here has seen a rendered page."
- "TOC page numbers: require Word on Windows; out of scope for this pipeline."

**What I additionally found and am disclosing on top of the contract's own list** (none of
this is in `TEMPLATE_CONTRACT.md`'s text, since step 7's generator only prints what it
measured mechanically; these are process/investigation findings, recorded here per the task's
instructions rather than folded silently into the deliverable):
- The 1-paragraph residual in the step-3 census diff (§2.1) — 10 of 11 lost paragraphs
  verified via the `Empty Paragraphs` stat, 1 not independently explained.
- The Unicode-normalization mismatch between `officecli` (NFC) and `roundtrip.md` (mixed) —
  a real, undocumented, silently-failing pitfall for Vietnamese (or any combining-diacritic)
  pattern authoring (§2.3).
- The `index` selector's true scoping rule, which is not what `role-map.md`'s prose describes
  and produced a genuine, silent bug in my own first map (§2.4) — caught only by reading the
  `CLAIM` log, not by any automated check.
- A concrete font-name-truncation display bug in the shipped `evidence.md` contract generator
  (§2.7), verified against ground truth.
- Two documentation/implementation mismatches in the skill itself: the unused `note` field
  (§2.8) and the phantom `MANIFEST.txt` reference (§2.9).
- Several genuine, verified template-authoring inconsistencies that were disclosed rather
  than silently smoothed over: reference [13] missing its hanging-indent geometry; figure
  caption "Hình 2" fused into its image's paragraph (confirmed via the image's own alt text
  appearing as that block's plain text in the `CLAIM` log, not assumed); a `rightIndent`
  variance across figure captions and one body paragraph.

All of the above — evidence ledger, `pick.json`, the compiled map, `dryrun-template.txt`,
`roles.json`, and `TEMPLATE_CONTRACT.md` — live under
`outputs/style_format_template.evidence/`, `outputs/style_format_template.map.json`, and
`outputs/TEMPLATE_CONTRACT.md` respectively. Nothing under `experiments/templates/` or
`.opencode/skills/` was modified at any point.
