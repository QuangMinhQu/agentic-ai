
# Run log — cold-start evaluation of `building-docx-from-template`

Skill followed: `/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template/SKILL.md`
References read: `references/invariants.md` (first, as instructed), `references/gates.md` (at the GATE
step, as instructed).

Inputs (both treated as read-only, neither was modified):
- `MD  = /home/minhquang/research/agentic-ai/experiments/content/test_noidung.md`
- `TPL = /home/minhquang/research/agentic-ai/experiments/templates/test_format_template.docx`

Auto-discovered by the skill's own Setup step (`MAP="${TPL%.docx}.map.json"`), not chosen by me:
- `MAP = /home/minhquang/research/agentic-ai/experiments/templates/test_format_template.map.json`
  (exists, non-empty `styles[]`, so PREP step 2 ran)

Output delivered:
- `OUT = /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/with_skill/outputs/out.docx`

`.opencode/skills/` was never modified. `TEMPLATE_CONTRACT.md` (in the templates dir) was read for
context only — the skill's executable steps never reference it, so nothing was done with it beyond
reading.

---

## 0. Environment note — read this before the command list

SKILL.md's bash blocks are written to be pasted into **one continuous shell session** ("Paste this
block whole"). My tool executes every `Bash` call in a **fresh shell**: the working directory
persists, but variables and shell functions do not. This caused a real failure on my first pass at
PREP step 1 (see §2 below) and shaped how I ran everything after it:

- I stored the pipeline's variables (`MD`, `TPL`, `OUT`, `MAP`, `SK`, `W`, `REF`, `BASE`, `DEEP`) in
  a file (`.../scratchpad/docx_env.sh`) and `source`d it at the top of every subsequent `Bash` call.
- I used a **fixed** working directory (`mkdir -p`) instead of the skill's `W=$(mktemp -d)`, because
  a `mktemp -d` path chosen inside one call is invisible to the next call. Functionally identical
  (a fresh, empty scratch dir) — not byte-identical to what `mktemp` would have produced.
- Any block the skill says to "paste whole" was, after the one mistake below, executed as **one**
  `Bash` call, never split — because shell *functions* (`emit()`) do not survive a call boundary
  even when variables are carried over via the sourced file.

This is a property of my execution environment, not a change to the skill's pipeline: every command
below is the skill's own text, with only `MD/TPL/OUT/MAP/SK/W/REF` substituted for the real paths.

---

## 1. Setup

Ran the skill's Setup block with the task's real paths substituted:

```bash
export MD=/home/minhquang/research/agentic-ai/experiments/content/test_noidung.md
export TPL=/home/minhquang/research/agentic-ai/experiments/templates/test_format_template.docx
export OUT=/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/with_skill/outputs/out.docx
export SK=/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template
export W=/tmp/claude-1000/.../scratchpad/docx-build-w        # fixed dir, see §0
export REF=$W/ref.docx

MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""
rm -rf "$W"; mkdir -p "$W"; cp "$TPL" "$REF"
```

Result: `MAP` resolved to `experiments/templates/test_format_template.map.json` (it exists). This
was not a choice I made — it is what the skill's own filename-convention lookup produces for this
`TPL`. Before building I read that map and `TEMPLATE_CONTRACT.md` next to it; see §8 for what that
surfaced.

---

## 2. PREP — step 1 (aliases, font audit, table borders)

**Attempt 1 — failed because I split the "paste whole" block across separate tool calls.**

I ran the block in four separate `Bash` calls (vocabulary measurement → template inspection →
alias-ops loop → font audit). The alias-ops loop defines a shell function, `emit(){ ... }`, that the
font-audit section also calls. Because each `Bash` call is a new shell, `emit` did not exist in the
font-audit call:

```
/bin/bash: line 32: emit: command not found      (×34, once per font-audit style)
```

All 34 font-normalisation `set` operations for pre-existing template styles were silently dropped
from `ops.json` — the loop kept running (each failed `emit` is just a non-fatal "command not found"
in a script without `set -e`), so nothing on screen looked like a hard failure except the repeated
error lines. I also separately discovered, while chasing this, that my own first attempt to persist
`BASE` across calls was broken: I had appended `echo "BASE=$BASE" >> docx_env.sh` without quoting,
so the sourced file contained the bare line `BASE=Times New Roman`, which bash parses as
`BASE=Times` prefixed onto a command literally named `New` — `New: command not found`. That instance
didn't corrupt anything (the alias loop that ran in between didn't need `$BASE`), but it would have
silently emptied `$BASE` for anything downstream that did.

I did not try to patch around either problem in place. I discarded the whole attempt (`rm -rf "$W"`,
re-`cp` the template) and re-ran PREP step 1 correctly.

**Attempt 2 — the one actually used.** Fixed the env file (`export BASE="Times New Roman"`, quoted)
and ran the entire PREP-step-1 block (SKILL.md lines 53–164) as a **single** `Bash` call, unedited
except for variable substitution. Output:

```
PREP base_font=Times New Roman deepest_heading=Heading6 template_styles=680
Batch complete: 83 succeeded, 0 failed, 83 total
PREP table=cloned from template
```

`officecli raw-set` (the L3 table-border append) printed nothing — no `VALIDATION: N new error(s)`
line, which per the skill's own text means the append did not break the schema. Since an L3 raw-set
edit "has no schema protection; always validate after" (SKILL.md, Escape hatches), I ran that check
myself even though it isn't literally inside the pasted block:

```bash
officecli validate "$REF"
# -> Validation passed: no errors found.
```

---

## 3. PREP — step 2 (role styles, compiled from `$MAP`)

Ran SKILL.md lines 183–222 as one call, unedited except substitution. Result:

```
Batch complete: 5 succeeded, 2 failed, 7 total (atomic: no changes were applied)
```

This is a real pipeline failure on this template+map pair, not something I induced. Re-running the
same (already-failed, atomically-rolled-back, so side-effect-free) `officecli batch` call without
the `| tail -1` truncation to see the full diagnostic:

```
[1] Added style at /styles/Normal
[2] Updated /styles/Normal: size=14pt
[3] ERROR: Style 'Normalstyle' already exists. Pick a unique --prop id or --prop name.
[4] Updated /styles/Normalstyle: align=both, spaceBefore=4pt, firstLineIndent=28.35pt
[5] ERROR: Style 'Bngbiu-title' already exists. Pick a unique --prop id or --prop name.
[6] Updated /styles/Bngbiu-title: align=center, spaceBefore=3pt, spaceAfter=3pt, italic=true
[7] Added style at /styles/ListParagraph
Batch complete: 5 succeeded, 2 failed, 7 total (atomic: no changes were applied)
```

Root cause, checked directly against `$W/have.txt` (the template's own style inventory, captured
before PREP wrote anything): **all four** style ids the map declares — `Normal`, `Normalstyle`,
`Bngbiu-title`, `ListParagraph` — already exist in `test_format_template.docx`. The map's compiler
(SKILL.md's Python block) unconditionally emits `{"command":"add",...}` for every entry in
`styles[]`; it has no branch for "this id already exists in the template, `set` its geometry instead
of `add`-ing it." `officecli add` tolerated re-adding `Normal` and `ListParagraph` (both are Word
built-in style ids) but rejected re-adding `Normalstyle` and `Bngbiu-title` (both
`w:customStyle="1"` in the template's own XML — confirmed by reading `/styles/Normalstyle` and
`/styles/Bngbiu-title` back from `$REF` directly). `officecli help docx style` documents a
`customStyle` property whose add/set behaviour is "inferred from the styleId" when omitted, which is
consistent with what I observed but I'm reporting the observed behaviour as the certain part and this
as the best-supported explanation, not a confirmed internals fact.

Because `officecli batch` is atomic, **all 7 ops rolled back**, including the 5 that individually
reported success. `officecli save "$REF"` afterward printed `No pending changes for ref.docx`,
confirming nothing landed.

I did **not** work around this: no pre-deleting the colliding styles, no editing `$MAP`, no adding
an upsert flag not present in the skill's script. I ran the PREFLIGHT check exactly as scripted:

```bash
GETS='[{"command":"get","path":"/styles/Normal"}, ... /Normalstyle ... /Bngbiu-title ... /ListParagraph}]'
officecli batch "$REF" --commands "$GETS" >/dev/null 2>&1 || echo "  PREFLIGHT REJECT: ..."
# -> exit 0, nothing printed
```

It passed silently — because all four ids already existed *before* step 2 ran, existence is true
independent of whether step 2's geometry-`set` ops actually landed. The skill's own comment calls
this preflight "diagnostic only, and deliberately weaker than the gate"; this is a concrete instance
of that weakness, not a contradiction of it. I then read `Normalstyle` and `Bngbiu-title` back from
`$REF` directly and compared to the map by hand: in **this** build the template's own pre-existing
numbers already equal the map's declared geometry (spacing-before 80 twip = 4pt, first-line indent
567 twip = 28.35pt, `jc=both` for `Normalstyle`; before/after 60 twip = 3pt/3pt, `jc=center`, `<w:i/>`
for `Bngbiu-title` — all match). So the rollback happens to be visually harmless here, but that is
incidental to this particular map/template pairing, not something PREP step 2 verified or guaranteed
— had the map's numbers differed from the template's, this same rollback would have silently shipped
the old numbers with the PREFLIGHT still printing nothing.

Flushed as instructed:
```bash
officecli save "$REF"; officecli close "$REF"   # -> "No pending changes for ref.docx"
```

---

## 4. BUILD

Ran SKILL.md lines 238–241 unedited:

```bash
ROLE_MAP="$MAP" pandoc -f markdown -t docx \
  --lua-filter="$SK/scripts/sup_sub.lua" --lua-filter="$SK/scripts/apply_roles.lua" \
  --reference-doc="$REF" "$MD" -o "$OUT" 2>"$W/roles.log"
grep '^ROLE ' "$W/roles.log"
```

pandoc exited cleanly, `$OUT` was written (223,722 bytes at this point, pre-repair). Full
`roles.log` (also saved verbatim as a deliverable):

```
CLAIM reference 93 Para [1] Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). I
... (13 CLAIM lines, one per reference entry [1]-[13]) ...
BLOCKS 105
ROLE title-main -> Normal : 0 block(s)
ROLE title-subtitle -> Normal : 0 block(s)
ROLE section-header -> Normal : 0 block(s)
ROLE body-text -> Normal_style : 0 block(s)
ROLE caption -> Bảng biểu - title : 0 block(s)
ROLE reference -> List Paragraph : 13 block(s)
```

I read this immediately, as instructed ("Read the ROLE lines now, not later"). Four of six roles
matched zero blocks. This traces to the content, not the filter: I checked `test_noidung.md` against
each role's regex before and after the build —

| role | pattern | present in `test_noidung.md`? |
|---|---|---|
| title-main | `^BÁO CÁO CHUYÊN ĐỀ` | no |
| title-subtitle | `^NGHIÊN CỨU VÀ ĐÁNH GIÁ` | no |
| section-header | `^DANH MỤC CÁC` | no |
| body-text | `^Nội dung` | no |
| caption | `^Hình \d` (start of a `Para` block) | no — the file's one `Hình 1.1` mention is `[Hình 1.1. ...]`, bracket-first, so it never starts a Para with `Hình` |
| reference | `section: ^TÀI LIỆU THAM KHẢO` | yes — matched all 13 entries |

`TEMPLATE_CONTRACT.md`'s own outline (title page reading "BÁO CÁO CHUYÊN ĐỀ", section headers
"DANH MỤC CÁC...") shows the map was measured against different sample content than
`test_noidung.md` — plausibly the template's own bundled front matter, not this content file. I did
not substitute a different, better-matching content file, and did not edit the map's patterns to fit
`test_noidung.md`: the task fixed `MD` and `TPL`, the skill auto-discovers `MAP` from `TPL`'s
filename with no matching step against the content, and I followed that exactly.

---

## 5. REPAIR

Ran SKILL.md lines 259–262 unedited:

```bash
officecli raw-set "$OUT" /document --xpath '//m:rPr[m:nor]/m:sty' --action remove
officecli raw-set "$OUT" /document --xpath '//m:mcPr' --action replace --xml '<m:mcPr .../>'
officecli save "$OUT"; officecli close "$OUT"
```

Repair 1 printed nothing (exit 0). Repair 2 printed
`Error: raw-set: XPath matched no elements: //m:mcPr` (exit 1) — this is the "normal" case the
skill's text names explicitly ("most documents have no multi-column equation"). I verified both,
independent of officecli, straight from the delivered XML:

```
m:rPr elements containing m:nor:                    11
  of those, how many also carry m:sty (should be 0): 0
m:mcPr elements anywhere in the document:            0
m:oMath elements:                                    84
m:oMathPara elements:                                20
```

Repair 1 genuinely removed every offending `m:sty`; repair 2's "no match" was accurate, not a
silent no-op masking a miss. Math content survived conversion (84/20 OMML nodes for a document with
5 display equations plus inline math throughout).

---

## 6. GATE

Opened `references/gates.md` as instructed and set the five variables (`MD`, `TPL`, `OUT`, `MAP`,
`ROLELOG=$W/roles.log`).

**Attempt 1 — used, but with a transcription bug of my own.** While retyping the block into a tool
call I over-escaped the backticks inside gate 10's embedded Python heredoc (wrote `` \` `` instead of
`` ` ``, e.g. around `` `compiled` ``). Python accepted it (backslash-backtick isn't a real escape,
so Python just keeps the backslash and warns), producing two cosmetic lines:

```
<stdin>:10: SyntaxWarning: invalid escape sequence '\`'
<stdin>:22: SyntaxWarning: invalid escape sequence '\`'
```

and a slightly corrupted printed message (stray literal backslashes before the backticks). This did
**not** change any PASS/FAIL outcome — the verdict logic never touches that string, only the
diagnostic text printed for a human. I did not let this stand as the delivered `gates.txt`.

**Attempt 2 — the one delivered.** To remove any doubt about transcription accuracy, I extracted the
gate script **directly from `gates.md`** with `awk` (first fenced ` ```bash ` block only — the file
has a second, unrelated one-liner example under "The visual pass" that is not part of "the block"),
edited only the placeholder first line (`MD=content.md; TPL=template.docx; ...`) to the real paths —
exactly the substitution the skill's own placeholder text calls for — and ran that file with `bash`,
piped through `tee` to capture every line. Full, verbatim output (also saved as `gates.txt`):

```
GATES for .../outputs/out.docx
  OK   schema validate
  OK   no literal LaTeX tokens
  OK   font provenance
  OK   no placeholder tokens
  OK   display equations >= 5
  OK   heading styles applied
  OK   no dangling style references
  OK   table styles resolve
  FAIL role map fully matched -- no match for: title-main title-subtitle section-header body-text caption  -- return to the analysis skill's step 5 (pick.json) and decide whether the ROLE list is wrong, or mark the role "required": false if this content type may legitimately lack it. Deleting the style is correct ONLY if it is a pandoc-native style the build already reaches.
         map carries no `compiled` stamp -- it was hand-written, or the compiler was skipped. Re-run the analysis skill's step 6; do not build from this map.
  FAIL role styles match the map -- 1 mismatch(es), listed above
  OK   visual contact sheet -> .../outputs/out.contact.png
  WARN typography coverage: template 3 distinct sizes, output 1
  WARN 1 bracketed figure/table placeholder(s) will print literally
GATE REJECT
```

Same verdict, same two FAILs, clean output — confirming attempt 1's transcription bug was cosmetic
only. This clean run is what's saved as `gates.txt`.

Independent spot-checks of the two numbers gate 5 relies on: `grep -cE '^\$\$' "$MD"` → 10 (so
`WANT=5`); `m:oMathPara` count in the delivered `OUT` → 20 (`GOT=20 >= 5`, comfortable pass).
Independent check of gates 9/10's precondition: `test_format_template.map.json` has top-level keys
`generated, note, roles, styles, template, verdict` — **no `compiled` key**, and none of its 6 roles
carries a `required` key (so none is exempt from gate 9's zero-match check).

**Result: `GATE REJECT`.** Per the task's hard rule, this is reported as REJECT — nothing about the
gate thresholds, the map, or the ROLE selectors was changed to make it pass.

---

## 7. Artifacts copied into the output directory

```bash
cp "$W/roles.log" "$OUTDIR/roles.log"
cp "$W/gates.txt" "$OUTDIR/gates.txt"
cp "${OUT%.docx}.contact.png" "$OUTDIR/out.contact.png"   # gate 11 wrote it directly into OUTDIR already
```

Final `outputs/` directory:
```
gates.txt       1,283 bytes
out.contact.png 4,754,739 bytes
out.docx        215,363 bytes
roles.log       1,390 bytes
```

---

## 8. Visual verification — what I actually looked at

Gate 11 produced a contact sheet (`out.contact.png`, 1378×48624 px — a single-column strip of every
page). At that height it would not render legibly as one image, so before making any visual claim I
split it (locally, with Pillow, on my own copy — the delivered PNG itself is untouched) into six
8104px bands and read each one:

- Bands 0–3: all real content. Chapter/section headings (bold, centred) visibly distinct from body
  text; body paragraphs justified; every table (5+ of them) rendered with visible borders and
  legible cells; all six display equations rendered as real math (not literal LaTeX), matching gate
  2's pass; no blank pages, no obviously mid-word-broken table columns, no orphan headings at a page
  foot that I could detect at this resolution.
- Band 3 (continuing into 4): the References chapter heading, then the 13-entry reference list
  rendering as a proper hanging-indent/numbered list — visibly correct, consistent with this being
  the one role that matched.
- Bands 4–5: blank. This is trailing padding in the contact-sheet **grid** (documents run out at
  page 25; the grid apparently allocated more tiles than pages), not blank pages inside the actual
  document — pages 1–25 all carried visible content in bands 0–3.

Caveat I'm stating plainly rather than glossing over: each band still compresses ~4–5 pages into a
2000px-tall display, so fine-grained defects (a single mid-word column break, a one-line orphan) are
more likely to be missed than if I'd viewed each page at full resolution. I did not go to
per-page resolution for all 25 pages; I did look at the whole document at a resolution where headings,
body text, table borders, and math were all legible.

I did **not** visually see the one WARN-flagged bracketed placeholder (`[Hình 1.1. ...]`) called out
distinctly — it would just read as an ordinary paragraph with literal square brackets, unsurprising
given it's plain text, not a rendering defect.

---

## 9. Ambiguities, under-specification, and places I had to guess

1. **Shell-session assumption vs. per-call fresh shells** (§0, §2). The skill assumes one continuous
   session; my tool does not provide that. This is the single biggest source of risk in this run — my
   first PREP-step-1 attempt silently dropped 34 operations because of it, and it would have shipped
   silently if I hadn't scrutinized the "batch complete" counts and noticed the `emit: command not
   found` noise. I do not think the skill needs to change for this — it is reasonable to assume a
   persistent shell — but a cold-start agent that doesn't re-verify "did this atomic block actually
   run atomically in my environment" is exposed here.
2. **`MAP` auto-discovery has no compatibility check against the content file** (§3, §4). The skill's
   setup step finds `$MAP` purely by `$TPL`'s filename, with no step that asks "do this map's
   patterns actually occur in this `$MD`?" before spending a PREP step and a BUILD on it. That check
   only happens after the fact, at gate 9. I did not add a pre-check — the skill doesn't have one —
   but this is exactly why 4 of 6 roles were dead on arrival for this specific `MD`/`MAP` pairing.
3. **PREP step 2's compiler has no existence-check before `add`** (§3). Not explicitly named as a
   possibility anywhere in SKILL.md or invariants.md: what happens when a map declares a style id the
   template *already defines* under that exact id. The observed behaviour (silent full-batch
   rollback, PREFLIGHT blind to it) is a real gap between what PREP step 2 claims to do and what it
   did in this run. I reported it; I did not patch the compiler or the map to route around it.
4. **Contact sheet at full height is not legible in one read** (§8). Not an ambiguity in the skill's
   instructions so much as a limit of my own image-reading step; documented the workaround (band
   splitting, on a local copy) so the visual_verification claim below is accurate rather than a token
   gesture at a 48,000-pixel image.
5. Two errors were entirely mine, not the skill's: the unquoted `BASE` append (§2) and the
   over-escaped backticks in the gate-10 heredoc (§6). Both were caught before anything relying on
   them was delivered; neither changed a delivered result. Flagging them anyway, per the honesty
   requirement, rather than quietly cleaning the record.

## 10. Steps skipped or partially done

None. Every phase in SKILL.md (Setup, PREP step 1, PREP step 2, BUILD, REPAIR, GATE) was run to
completion, including the parts that failed (PREP step 2's role-style batch) — I did not skip a step
because it failed; I ran it, captured what it actually did, and let that failure flow into the gates
exactly as an unattended run of this skill would. `officecli help docx style` was consulted
mid-investigation, which the skill explicitly sanctions ("Ask the tool, don't guess a flag") for
exactly this kind of question.

---

## Report (per SKILL.md's "Report" section)

**Output:** `/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/with_skill/outputs/out.docx`

**Gate lines, verbatim** (full file also saved at `outputs/gates.txt`):

```
GATES for /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/with_skill/outputs/out.docx
  OK   schema validate
  OK   no literal LaTeX tokens
  OK   font provenance
  OK   no placeholder tokens
  OK   display equations >= 5
  OK   heading styles applied
  OK   no dangling style references
  OK   table styles resolve
  FAIL role map fully matched -- no match for: title-main title-subtitle section-header body-text caption  -- return to the analysis skill's step 5 (pick.json) and decide whether the ROLE list is wrong, or mark the role "required": false if this content type may legitimately lack it. Deleting the style is correct ONLY if it is a pandoc-native style the build already reaches.
         map carries no `compiled` stamp -- it was hand-written, or the compiler was skipped. Re-run the analysis skill's step 6; do not build from this map.
  FAIL role styles match the map -- 1 mismatch(es), listed above
  OK   visual contact sheet -> /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-0-cold-start-build-styled/with_skill/outputs/out.contact.png
  WARN typography coverage: template 3 distinct sizes, output 1
  WARN 1 bracketed figure/table placeholder(s) will print literally
GATE REJECT
```

**Verdict: GATE REJECT.** 8 of 10 hard gates pass; gates 9 and 10 FAIL. This is reported as a
REJECT, not delivered-with-caveats — per the task's hard rule, no gate was weakened, narrowed, or
skipped to change this outcome. Root causes, not symptoms:

- **Gate 9** fails because `test_format_template.map.json`'s role patterns (`^BÁO CÁO CHUYÊN ĐỀ`,
  `^NGHIÊN CỨU VÀ ĐÁNH GIÁ`, `^DANH MỤC CÁC`, `^Nội dung`, `^Hình \d`) do not occur anywhere in
  `test_noidung.md`. Only the `reference` role (keyed on the `TÀI LIỆU THAM KHẢO` section, not a
  block pattern) matched, catching all 13 reference entries correctly.
- **Gate 10** fails because the map carries no `compiled` stamp — it was not produced by
  `analyzing-docx-template`'s compiler (or that step was skipped), so gate 10 refuses to trust its
  numbers at all, independent of whether they're right. Separately, PREP step 2 itself never
  actually wrote any of the map's declared geometry to the reference-doc: `officecli batch` rolled
  back atomically after 2 of 7 ops errored with "already exists" (the map declares two style ids —
  `Normalstyle`, `Bngbiu-title` — that the template already defines as custom styles; officecli's
  `add` tolerated re-adding the two ids that are Word built-ins, `Normal` and `ListParagraph`, but
  not these two). In this specific build the template's own pre-existing values happen to already
  match the map's numbers (verified by hand), so the visual effect is nil here, but the pipeline
  step that was supposed to guarantee that did not run.

**Limits, stated as the skill requires:**

- TOC and PAGE fields stay unresolved until the user opens the file in Word — `officecli refresh`
  needs Word + Windows, which isn't available in this environment. Not checked here; expected.
- `validate` passing (gate 1) means the XML is schema-legal. It says nothing about whether the
  document is right, and it is not — gates 9 and 10 above show real, live formatting gaps.
- This build's font/table/heading/equation/schema mechanics (gates 1–8) are genuinely clean; the
  failure is specifically the role-mapping layer (front matter + body-text + caption geometry that
  the map intended to apply never applied, because this map's front-matter roles don't match this
  content, and its whole styles[] block is unverifiable/partly inert for the reasons above).

```
visual_verification: screenshot
```
I read the auto-generated contact sheet in full (split into six bands to make a 48,000px-tall image
legible — see §8), not just the structural gates. Headings, body paragraphs, all tables (with
borders), and all math rendered correctly across the visible 25 pages; no blank pages or gross
layout breaks found at the resolution I could inspect. I did not verify every page at full
resolution, so a narrow per-page defect (one mid-word table break, one orphan line) could still be
present without my having seen it.
