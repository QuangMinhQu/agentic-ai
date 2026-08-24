# The delivery gates — read every line

**Any FAIL means do not deliver.** Fix the cause, never the gate (`invariants.md` §4).

**`build_docx.py` runs these itself and writes the verdict to `$W/gates.txt`.** You do not
normally invoke this script; you read what the build printed. Run it directly only to
re-check a document built elsewhere, or after someone edited one by hand.

```bash
python3 "$SK/scripts/gates.py" --tpl "$TPL" --out "$OUT" --md "$MD" \
  ${MAP:+--map "$MAP"} --build-log "$W/build.log" | tee "$W/gates.txt"
```

Exit 0 is `GATE PASS`, 1 is `GATE REJECT`, 2 means the runner itself could not start.

Two arguments are load-bearing and both fail *quietly* if you get them wrong:

- **`--map`** — the gates that check the role map skip themselves without it. Passing no map
  is not a neutral default, it is a smaller gate set.
- **`--build-log`** — the log `build_docx.py` wrote. Four gates read it (build provenance,
  roles, images, the maths exemption). Without it they report that they had no log; they do
  not pass silently.

The gates never repair anything and never write to `$OUT`. The only file they create is the
contact-sheet PNG, unless you pass `--no-screenshot`.

---

## What the gates check

### Provenance — did the shipped tools do this?

| Gate | Catches |
|---|---|
| built by the shipped build script | The log's `tool_sha` differs from the installed `build_docx.py`, so a different version — or an improvised sequence of officecli calls — produced this file. `invariants.md` §3 asks for this in prose; prose does not land (§11), so it is a sha a retyped copy cannot reproduce. |
| the map was produced by the compiler | The map has no `compiled` stamp, was edited after compilation, or was stamped by a compiler that is not the installed one. Measured 2026-08-03: 2 of 2 models hand-wrote the map instead of running the compiler, and both carried keys the compiler cannot express. |

### Package — is it a valid, clean OOXML file?

| Gate | Catches |
|---|---|
| schema validate | An OOXML shape Word will refuse or repair. Zero exit plus no output is `SKIP/LIMITED`: no evidence is not a PASS or a document-caused FAIL. |
| section count matches the template | **The reason this pipeline exists.** pandoc's writer collapsed a multi-section template to one section unconditionally and every gate of the day passed. Nothing else here looks at sections. |
| page geometry matches per section | A surviving section whose `pgSz`/`pgMar` changed — same count, wrong paper. rsid noise is stripped before comparing. |
| OPC content types agree with the package | A part declared but absent, or present but undeclared. Word shows a repair prompt while `validate` reports no errors. |
| no template metadata reached the output | `dc:creator`, `dc:title`, `cp:lastModifiedBy`, `cp:lastPrinted` from whoever wrote the template. A real disclosure that nothing on screen shows. |
| updateFields is on | Without it the TOC and every PAGE field render as the template's stale numbers until someone presses F9. |
| every image reference resolves | A drawing pointing at a media part that is not in the package. |
| every image the build embedded is in the body | The build announced N images and the body holds a different number of drawings. Measured 2026-08-10: pandoc 3.x wraps images in a `Figure` block, the planner had no branch for it, and six images vanished with nothing printed. |

*Counting media parts is deliberately **not** a gate: the build strips the template's body, so the template's own figures should disappear, and a part can survive with nothing pointing at it (13 in, 1 out, zero references to that one — measured on the Springer template).*

### Styles — did the formatting actually land?

| Gate | Catches |
|---|---|
| heading styles are applied | Any Header kind that fell back to body text, including a partial hierarchy such as styled Heading1/2 plus an unmapped Header3. One correctly styled level does not excuse another flattened level. |
| block kind formatting fallback | A non-heading kind such as `CodeBlock` or `ListItem` fell back to body formatting. This is WARN because some templates intentionally use body geometry, but it belongs in the four-state tally rather than only in `build.log`. |
| headings are not numbered twice | A heading whose text already starts `1.` / `2.1.` while its Heading style also carries nonzero `numPr`; Word would render both numbering sources. |
| no dangling style references | A `w:pStyle` naming a style that does not exist. Word resolves it to nothing and the paragraph silently renders as body text — flattening. Measured 2026-08-10: the planner wrote a style NAME where a styleId was required, so every role paragraph dangled while 271 of 271 operations reported success. |
| font vocabulary and provenance | (a) a font that is not in the template's vocabulary, used or declared; (b) a font arriving via a style the template never defined. (a) alone misses the measured bug — Calibri leaked through `eastAsia` while `ascii` was clean, so Latin text looked right and everything else did not. |
| the build used the template's map | A `<template>.map.json` sitting beside the template that this run ignored. Every other map check returns early when there is no map, so omitting `--map` used to buy a flattened document **and** a clean sheet — the two gates that would have seen it did not run. Measured 2026-08-13: a model called the build with neither `--md` nor `--map`. `build_docx.py` now finds the map itself, so this gate covers the standalone path: gates re-run by hand, or a document built elsewhere. With no map anywhere it WARNs instead, naming the two gates that did not run. |
| role map fully matched | A role that matched nothing: a stale map, whose content silently reverts to body formatting. **No `ROLE` line at all** is also a failure — measured 2026-08-03, an empty log skipped this gate, so a build where the roles never ran looked identical to one where every role matched. |
| role styles match the map | The delivered styles disagree with the map's values, a style is missing, or a role style carries a font (`invariants.md` §2, which nothing else checks). Measured 2026-08-03: with 10pt where the map said 8.5pt, every other gate passed while 8 runs rendered at body size. Lengths are compared as measurements, not spellings — 0.5cm and 14.15pt are the same value, and the tolerance is 0.1pt (two twips). |
| every role in an unverified map claimed something here | Only runs when the map's stamp says `verified_against_content: false` — i.e. the analysis had no content corpus, so every selector in it was UNVERIFIED and **this build is the first real content the map has ever met**. It prints what each role claimed, in words, and FAILs a `required` role that claimed nothing. It cannot tell you a claim is *wrong* — nothing mechanical can — which is why it prints the text. Measured 2026-08-16 on Opus 5: a map whose `title` role was `{"block":"Para","index":1}` claimed the first author line, set it in centred bold ALL CAPS, and passed 19 OK / 1 WARN / 0 FAIL. The claim text is the only place that was visible. |
| role styles carry what the template was measured to have | A property the template's cluster record carries that the delivered style does not. **Every other gate here is self-referential** — the document is checked against the map, the map against the compiler — so nothing asked whether either matched the *template*, and a property the survey never measured was invisible end to end. Measured 2026-08-16 on `style_format_template.docx`: the template sets its title in ALL CAPS and every cluster at `lineSpacing=1.3pt lineRule=atLeast`; the delivered document had neither, and GATE PASS read 18 of 18. Two causes, one symptom — `officecli query paragraph` does not roll `caps` up from the runs, and the compiler's hand-typed vocabulary dropped `lineSpacing` under the belief it was "not expressible on a paragraph style". The gate reads the map's own `measured` field, so it needs the measurement rather than the template, and a property officecli refuses on a style is reported as `not carried` with the refusal quoted instead of failing. |

- **heading formatting matches the template** — compares size/weight/slant, fonts, colour,
  spacing/line rule, alignment, indents, keep-with pagination and numbering after coalescing
  paragraph-direct → inherited → style values. Drift on Heading1..9 is a **FAIL**: being on a
  named style proves mechanism, not appearance. Measured 2026-08-18 on a Word-resaved
  template, the old four-property check passed while headings lost 13/3pt spacing, 20pt
  hanging indent and numId/level; this gate reported all eleven effective differences.
- **shared style drift** — for every non-heading style the template and the output both use, what the
  template's paragraphs *render* as versus what the output's do (direct value if set, else the
  inherited one — officecli reports `effective.X` only when a value is inherited, so neither
  field alone is what a reader sees). Measured 2026-08-16: `heading 1` declares 18pt and 9 of
  its 11 template paragraphs override to 13pt bold, so the delivered headings were 38% larger
  and lost bold across the hierarchy, through `GATE PASS` — no role, no map entry, no gate,
  because the map only reaches styles it creates. WARN rather than FAIL because the fix is a
  `restyle[]` entry in `pick.json` back in the analysis skill, not something the build can do;
  it goes quiet once that lands. These non-heading differences remain WARN because content
  can legitimately use a subset of a template's body variants.

### Counting the sheet

The line before the verdict is the count, and it is the only one to quote:

```
TALLY 20 OK, 1 WARN, 0 SKIP, 0 FAIL -- 21 line(s) on this sheet.
```

It exists because the count was being estimated. Measured twice on 2026-08-16 with the sheet
on screen: "15 checks", then "23 gates", both for 21 lines.

### WARN, never a REJECT

These can be legitimately true of a correct document, so they are reported and never block:

- **literal LaTeX in the body** — a FAIL normally, but only a WARN when the build log says
  `N math node(s) written as literal text`. That is `--allow-math-loss` doing what it was
  asked. Say it in the report; never call such a document maths-complete.
- **typography coverage** — the output uses fewer distinct sizes than the template. Usually
  means the front matter needs roles; sometimes the content is legitimately more uniform.
- **orphan media** — parts inherited from the template that nothing references. Dead weight,
  not a delivery failure.
- **bracketed placeholders** — `[Hình 1]`, `[Table 2]` that will print literally.

### The visual pass

The last gate writes a contact sheet, every page in one PNG, beside the output. Gates above
it are structural and cannot see layout.

First establish whether you can read images at all. If you cannot, that is **not** a build
failure: report `visual_verification: none`, say plainly that you did not look, and tell the
user to open the sheet. The structural gates are then your ceiling.

If you can see it, look for what no assertion can: table columns so narrow the text breaks
mid-word, orphan headings at a page foot, blank pages, a caption separated from its figure.
Confirm a suspect page at full resolution before judging:

```bash
officecli view "$OUT" screenshot --page 5 -o "$W/p5.png"   # then read it
```

---

## Gates that used to be here and are not any more

Recorded rather than deleted, because a check that disappears without a reason gets
reinvented (`invariants.md` §4 cuts both ways — a gate removed for a *good* reason must say
which).

| Gate | Why it went |
|---|---|
| **display equations survived (≥ N)** | **Reconsider — the premise expired 2026-08-16.** This row said the gate "cannot pass by construction" because officecli could not write OMML. It can, and does. A count of `<m:oMath>` in the output against the `Math` nodes pandoc found is now a checkable assertion, and it is the one signal that would catch a formula silently falling back to text. Not implemented yet; the `no literal LaTeX leaked` gate covers the loud half of it. |
| font provenance clause (b): *never via a style PREP created* | PREP no longer exists, and the styles `build_docx.py` creates come from the map and carry geometry only. The clause is now "via a style the template defined, or one the map declares", and the no-font-on-a-role-style half is enforced where it belongs, in the role-styles gate. |
| `no dangling style references` **rationale** | Kept as a gate, new reason. It was written against a pandoc-specific failure (injected styles inheriting from names only pandoc's reference-doc defines) — but the check itself is engine-agnostic, and it is what would have caught the officecli writer's styleId bug on 2026-08-10. Deleting it with the rest of the pandoc-era set would have removed the most valuable one. |
| `every table's style exists` | Folded into `no dangling style references`, which checks `pStyle`, `rStyle` and `tblStyle` in one pass. The old version shelled out to officecli once per style. |
