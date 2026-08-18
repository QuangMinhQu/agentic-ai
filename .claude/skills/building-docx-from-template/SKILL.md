---
name: building-docx-from-template
description: >
  Builds a .docx from a Markdown content file plus a .docx template, so the output carries
  the content in the template's formatting. Writes the content into a copy of the template
  with officecli, so sections, numbering and the style tree survive byte-for-byte, then runs
  the delivery gates that REJECT on failure. Use when the user has content in .md and a
  template .docx and wants them combined, says "ghép nội dung vào template", "build docx from
  markdown", "áp template", or supplies template.contract.md / template.map.json. NOT for
  analysing a template on its own — that is `analyzing-docx-template`. Writes mathematical
  formulas as real OMML; see "What this cannot do" for what it still cannot carry.
---

# Building a DOCX from Markdown + Template

**pandoc reads; officecli writes.** pandoc parses the markdown to an AST and never touches
the output file. officecli writes the content into a *copy of the template*, so every part
the template owns — `sectPr`, `numbering.xml`, the style tree, headers and footers — is
carried over rather than regenerated.

That is the reverse of what this skill did before 2026-08-10, and `references/invariants.md`
§6 records both the measurement that made pandoc the writer and the one that took it away:
pandoc's docx writer **unconditionally collapses a multi-section template to one section**.
A two-section template came back with one `sectPr`, and no gate saw it.

**Read first:** `references/invariants.md`. Everything below is an application of it.

**Tools:** `officecli`, `pandoc` (AST only), `python3`. **Inputs:** `content.md`,
`template.docx`, optionally `<template>.map.json` (the role map — the bridge from
`analyzing-docx-template`) and `<template>.contract.md`.

**Ask the tool, don't guess a flag:** `officecli help docx <element>` is pinned to the
installed binary and outranks this file.

## The pipeline

One script does the whole build, because every step of it must survive verbatim and none of
it is a judgement call:

```
scripts/build_docx.py
  pandoc -t json          content.md → AST                         (pandoc never writes)
  math count              MATH n -> OMML, or a WARN if --allow-math-loss degraded them
  map stamp check         the map's numbers came from the compiler, not from memory
  officecli merge         template.docx → out.docx, whole package
  strip body              remove the template's own text, KEEP sectPr-carrying paragraphs
  create role styles      only styles the template does not already define
  plan                    AST → officecli operations, styles resolved in three tiers
  PREFLIGHT               every style id resolvable BEFORE anything is written
  officecli batch         one atomic write
  sanitise                scrub metadata, drop customXml, set updateFields
  GATES                   runs gates.py itself; any FAIL = do not deliver
```

It is a file and not a pasted block for the reason `invariants.md` §3 gives: measured three
times on 2026-08-10, a model asked to paste a long block retyped it instead and lost parts of
it silently. `BUILD tool_sha=…` in the output is the stamp a gate can check — a retyped copy
cannot reproduce it.

## Setup

**Or skip it.** The build is one self-contained command, and the map is found beside the
template without being named:

```bash
python3 .claude/skills/building-docx-from-template/scripts/build_docx.py \
  --md <content.md> --tpl <template.docx> --out <out.docx>
```

If that path does not exist, the skill is installed elsewhere:
`find . ~/.config/opencode ~/.claude -name build_docx.py`. Measured 2026-08-13: a model typed
`scripts/build_docx.py` from memory, got `No such file or directory`, and recovered with
exactly that `find`.

The block below still works and prints what it derived, which is useful when several paths are
in play. Your shell probably does not survive between tool calls, so every value is *derived*:
re-pasting this block is a no-op that always reproduces the same paths.

```bash
MD=content.md; TPL=template.docx; OUT=out.docx
MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""     # the role map, if one exists
# This skill's directory, wherever it is installed -- never a bare relative path. Measured
# 2026-08-10: a wrong $SK silently degraded the build with nothing printed. Same fallback
# shape the map compiler already uses.
[ -n "$SK" ] || SK=$(dirname "$(dirname "$(find . "$HOME/.config/opencode" "$HOME/.claude" \
  -path '*building-docx-from-template/scripts/build_docx.py' 2>/dev/null | head -1)")")
W="${OUT%.docx}.build"; mkdir -p "$W"                    # derived, not random
[ -f "$SK/scripts/build_docx.py" ] \
  && echo "SETUP ok  out=$OUT  map=${MAP:-none}  sk=$SK  w=$W" \
  || echo "SETUP STOP: cannot locate this skill's scripts/. Set SK=<skill dir> and re-paste."
```

`SETUP STOP` means stop. There is nothing to build without `$SK`.

## BUILD

```bash
python3 "$SK/scripts/build_docx.py" --md "$MD" --tpl "$TPL" --out "$OUT" ${MAP:+--map "$MAP"}
```

**That is the whole build.** It writes its own log to `$W/build.log`, then runs the delivery
gates itself and writes their verdict to `$W/gates.txt`. `--map` is optional: with none given
the build takes `<template>.map.json` if it sits beside the template and prints `MAP auto …`;
with no map anywhere it says so, loudly, because that build creates **zero role styles** and
the two gates that would notice cannot run. There is no second command to
remember, because a second command is one that gets skipped — measured 2026-08-11 on
`nemotron-3-nano-30b-a3b`, which teed the log correctly and then never ran the gates at all.

Exit codes: `0` everything passed · `1` a required role matched nothing · `2` the gates
REJECTed (or the build refused: a bad map, a rollback).

Add `--plan-only` to print the operation list and write nothing. `--allow-math-loss` degrades
every formula to literal text on purpose — it is an opt-OUT of OMML, not a repair, so do not
pass it unless the user asked for literal TeX. `--no-gates` exists and says so in the output;
a run that used it has verified nothing.

**Read the log before doing anything else.** Every line is one of these:

| Line | Means |
|---|---|
| `BUILD tool_sha=… defaults=N kind(s)` | which engine ran, and how many block kinds the default style map covers |
| `STRIP …` | the template's own body text removed; section-break carriers kept |
| `STYLES created N role style(s)` / `… already defined by the template, left as the template has it` | the map's styles. The second form is correct and desirable — a template that already defines the style owns it |
| `PACKAGE paragraphs_kept=N tables_kept=N section_break_carriers=N` | **carriers = the template's section count − 1.** A section break lives in the paragraph that ends a section; the final section's `sectPr` hangs off `<w:body>` itself and is not a carrier. So a one-section template correctly reports `0`, and a two-section template reports `1`. Count the template's own with `unzip -p tpl.docx word/document.xml \| grep -c '<w:sectPr'` and compare |
| `CLAIM <role> <index> <kind> <text>` | which block a role matched, and on what text |
| `ROLE <id> -> <style> : N block(s)` | **a `0` that is not `(optional)` makes the exit code 1.** An optional zero omits that field and becomes a named delivery WARN; a required zero is a stale selector or missing required content |
| `IMAGE <name>` | an image was embedded. No line = no image was embedded |
| `PLAN N operation(s)` | size of the batch about to be sent |
| `PREFLIGHT N distinct style(s), all resolvable` | every style id was checked before the write |
| `WRITE Batch complete: N succeeded, 0 failed` | the write. **Anything other than `0 failed` is a rollback** — officecli batches are atomic, so a non-zero means *nothing* was written |
| `SANITISE …` | metadata scrubbed, `updateFields` set |
| `WARN unrecognised block kind …` | a formatting loss, named. See "Style resolution" below |
| `WARN the map carries no compiled stamp` | the map's numbers were never verified. Re-run the analysis skill's step 6 |
| `STOP: …` | the build refused. It names the cause and what to fix; do not work around it |

## Style resolution — three tiers

Every block kind gets its paragraph style from the first tier that answers:

1. **the map's `blockStyles`** — what this template's analyst decided. A name here that the
   template does not define is a `STOP`, not a fallback: the map is wrong and silently using
   something else would hide that.
2. **`references/default-style-map.json`** — candidate names common enough across Word
   templates to be worth guessing, filtered by what this template actually defines. It is
   **data**: adding a name needs no edit to the script, and a name there is always a guess
   with a fallback, so adding one can only reduce WARNs.
3. **neither → `WARN` naming the kind and every name tried**, then fall back to the body
   style. The formatting loss is real and is reported; it is never silent.

This shape is taken from mammoth's style map: mapping outside the converter, shipped defaults
overridable, and an "unrecognised style" message rather than a quiet fallback to body text.

To fix a WARN, declare the style in the map's `blockStyles` — not in the script.

## Lists, tables and images

Lists use **real Word numbering** (`numPr`), never a typed `"• "` or `"1. "`. A typed bullet
survives every structural gate and is wrong in exactly the way this pipeline exists to
prevent: it is text that looks like formatting.

Images are embedded from paths relative to the markdown file. pandoc 3.x wraps an image in a
`Figure` block together with its caption — if you are extending the planner, note that the
caption lives at `block["c"][1][1]` and reading the whole Figure gives you the alt text and
the caption concatenated (measured: that printed every caption twice).

## What this cannot do

**Mathematical formulas: it can, and this entry used to say it could not.** officecli writes
real OMML through `add --type equation` — fractions, sums with limits, accents, bold vectors.
The old claim — "6 of 6 display equations came out as literal LaTeX" — measured the *paragraph*
path, where TeX is text by definition, and never tried `--type equation`.

Measured 2026-08-17 on all three repo fixtures, which is the evidence to cite because it is
re-runnable here (`run_evals.py --stage build`) rather than a one-off on a manuscript nobody
else has:

| fixture | log | display equations | `<m:oMath>` |
|---|---|---:|---:|
| `test_format_template` | `MATH 64 node(s) -> OMML` | 10 of 10 | 64 |
| `style_format_template` | `MATH 24 node(s) -> OMML` | 8 of 8 | 24 |
| `no_style_format_template` | `MATH 2 node(s) -> OMML` | 2 of 2 | 2 |

Nothing here refuses a document for having formulas in it.

So the honest report for a maths document is `MATH <n> node(s) -> OMML` from the log, and the
one thing still worth saying is that officecli's TeX parser is not LaTeX: a construct it does
not know is named in the log as it is dropped, so read those lines rather than assuming a
clean parse. `--allow-math-loss` is the **opt-OUT** — it writes each formula as italic literal
text, which is legible and is not a formula. It exists for a user who explicitly wants the
TeX source visible; reaching for it to "be safe" makes a worse document than doing nothing.

**What it genuinely cannot carry: equation numbers.** `\tag{1}` is not a sizing hint, so it is
not stripped — `build_docx.py` deletes only TeX that means nothing, and an equation number
means something. The macro reaches the body as the four characters `\tag`, and the
literal-LaTeX gate REJECTs the build. That is the intended outcome and there is no flag for
it: the alternative is a document whose equation numbers have silently disappeared. Measured
2026-08-17 on `no_style_noidung.md`, whose two numbered equations make it the one fixture that
does not deliver. If a document needs numbered equations, number them in the surrounding text,
or say the pipeline cannot carry them — do not add `\tag` to the cosmetic list.

*This entry was wrong from 2026-08-16 to 2026-08-17 — the runtime changed and five documents
did not. It cost nothing here only because no test content had formulas. If you change what a
script can do, the paired edit is to this file, `references/invariants.md` §6, the
`gate_latex` docstring in `scripts/gates.py`, and `.claude/agents/docx.md` must-rule 1.*

Also, every time: TOC and PAGE fields stay unresolved until the user opens the file in Word
(`officecli refresh` needs Word + Windows), and `validate` passing does not mean the document
looks right.

## GATE

The build already ran them. Read every line of the `GATES for …` block it printed, and the
copy in `$W/gates.txt`.

`references/gates.md` says what each gate catches and why — read it on any FAIL. Fix the
cause; a weakened gate is a deleted gate (`invariants.md` §4).

To re-run them on their own, after a hand edit or on a document built elsewhere:

```bash
python3 "$SK/scripts/gates.py" --tpl "$TPL" --out "$OUT" --md "$MD" \
  ${MAP:+--map "$MAP"} --build-log "$W/build.log" | tee "$W/gates.txt"
```

## Report

Give the output path, the gate lines verbatim, then the limits — honestly.

**Never count the gate sheet yourself.** The last line before `GATE …` is a `TALLY`, and it is
the only gate count to quote:

```
TALLY 20 OK, 1 WARN, 0 SKIP, 0 FAIL -- 21 line(s) on this sheet.
```

`SKIP` is the fourth state: a tool produced no determinate evidence. In particular,
`officecli validate` exiting zero with no output is `SKIP/LIMITED`, never a fabricated PASS
and never a document-caused FAIL. Quote it and keep the overall gate verdict based on real
FAIL lines.

Measured twice on 2026-08-16, both times with the sheet on screen: one run reported "15
checks", the next "23 gates", for the same 21 lines. A count you estimated is the one claim in
a delivery report a reader cannot check without redoing your work.

**If the sheet says the map was never verified against content**, it then lists what every role
claimed here — one line each, with the text. Read those lines and put the doubtful ones in your
report. The gate only fails a role that claimed *nothing*; a role claiming the *wrong* block
passes every check there is, and the claim text is the one place it shows.

```
visual_verification: screenshot   # you read the contact sheet
visual_verification: html         # screenshot failed, you read `view html` instead
visual_verification: none         # you looked at nothing -- say so plainly
```

If the contact sheet is too compressed to judge, render representative or suspect pages at
full resolution instead of scripting image crops:

```bash
officecli view "$OUT" screenshot --page 5 -o "$W/p5.png"
```

Read the page PNGs and name the pages sampled in the report.

## When something is stranger than a gate message

`references/pandoc-officecli-gotchas.md` — the measured bug catalogue. Load it when a gate
fails in a way this file does not explain. Not before; it is a lookup table, not a chapter.

**Escape hatches, lowest first:** L1 typed props (`--prop style=Heading1`) → L2 dotted attrs
(`ind.left=`, `pbdr.top=`, `font.ea=`) → L3 `raw-set` with raw XML. L3 has no schema
protection; always `validate` after.
