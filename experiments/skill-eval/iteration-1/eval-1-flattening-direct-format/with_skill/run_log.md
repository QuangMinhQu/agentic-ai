# Run log — building-docx-from-template, cold-start eval (eval-1-flattening-direct-format / with_skill)

Date: 2026-08-10
Skill followed: `.opencode/skills/building-docx-from-template/SKILL.md` (read first, per its own
instruction: `references/invariants.md`; then `references/gates.md` at the GATE step; the
`analyzing-docx-template` skill was NOT invoked — out of scope, see ambiguity §4 below).

Inputs (both read-only, neither modified):
- `MD  = experiments/content/no_style_noidung.md`
- `TPL = experiments/templates/no_style_format_template.docx`
- `MAP = experiments/templates/no_style_format_template.map.json` (auto-discovered by the
  skill's own `MAP="${TPL%.docx}.map.json"` rule — this file already existed, produced
  earlier by `analyzing-docx-template`; I did not write or edit it)

Output: `experiments/skill-eval/iteration-1/eval-1-flattening-direct-format/with_skill/outputs/out.docx`

**Final verdict: GATE REJECT** (9 of 10 structural gates OK, gate 10 FAIL — see Report below).
This is reported as a genuine FAIL, not weakened, narrowed, or hand-patched around.

---

## 1. Commands run, in order

### 1.0 Reading order (as SKILL.md mandates)

1. Read `SKILL.md` in full.
2. Read `references/invariants.md` in full (mandated first read).
3. Inspected the inputs before touching anything: listed `experiments/content/` and
   `experiments/templates/`, and searched for any `*.map.json` / `TEMPLATE_CONTRACT.md` near
   the template, to see what the Setup block would auto-discover.
4. Read `no_style_format_template.map.json` (the map the build would use).
5. Read `TEMPLATE_CONTRACT.md` found in the same directory — turned out to document a
   *different* template (`test_format_template.docx`); judged not applicable (ambiguity §2).
6. Read `no_style_noidung.md` (the content).
7. Confirmed tool versions: `pandoc --version` → 3.8; `officecli --version` → 1.0.143.
8. Read `references/gates.md` in full, at the point SKILL.md's GATE section says to.

### 1.1 Setup

```bash
mkdir -p ".../eval-1-flattening-direct-format/with_skill/outputs"
mkdir -p "<scratch>/docx-work"      # substitutes for `mktemp -d`, see ambiguity §1

MD=/home/minhquang/research/agentic-ai/experiments/content/no_style_noidung.md
TPL=/home/minhquang/research/agentic-ai/experiments/templates/no_style_format_template.docx
OUT=/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-1-flattening-direct-format/with_skill/outputs/out.docx
MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""
SK=/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template
W=<scratch>/docx-work
mkdir -p "$W"
REF=$W/ref.docx; cp "$TPL" "$REF"
```

Resolved: `MAP` = `experiments/templates/no_style_format_template.map.json` (found).

### 1.2 PREP step 1 of 2 — pasted whole, byte-for-byte from SKILL.md lines 53–165

Ran exactly the block SKILL.md gives (style-universe measurement via `pandoc
--print-default-data-file` + `ast_probe.lua`, the alias-pass awk/while loop, the font audit,
the table-border clone) with no line changed except the five Setup variables above. Full
script preserved at `<scratch>/01_setup_prep1.sh` for audit if needed. Output:

```
PREP base_font=Times New Roman deepest_heading=Heading2 template_styles=9
Batch complete: 83 succeeded, 0 failed, 83 total
PREP table=cloned from template
```

No `PROBE-UNCOVERED` warning, no `VALIDATION:` line, no `REJECT` anywhere in the output —
checked explicitly with `grep -i VALIDATION` / `grep -i REJECT` over the captured log, both
empty. Per SKILL.md this means proceed; I proceeded.

Template's own styles before this step (`have.txt`): `DefaultParagraphFont, Heading1,
Heading1Char, Heading2, Heading2Char, NoList, Normal, TableGrid, TableNormal` — 9 styles,
confirming the map's own "STYLE-POOR" verdict (no Heading3+, no built-in Title/Author styles).

### 1.3 PREP step 2 of 2 — pasted whole, byte-for-byte from SKILL.md lines 183–222 (map exists)

```
Batch complete: 8 succeeded, 0 failed, 8 total
```

`roles.json` compiled by the block's own Python (not hand-written) into 4 `add` + 4 `set`
ops, one pair per map entry (`TplTitle` 16pt bold, `TplAuthors` 10pt bold, `TplAffiliation`
8.5pt, `TplReference` 8.5pt) — all geometry, no font key on any of them, satisfying invariants
§2. No compiler `REJECT:` line (map declared no font on a role style). No `PREFLIGHT REJECT`
line (all 4 styles the map declares now exist in `ref.docx`).

### 1.4 Flush

```bash
officecli save "$REF"   # -> "No pending changes for ref.docx"
officecli close "$REF"  # -> "Resident closed for ref.docx"
```

### 1.5 BUILD — pasted whole, byte-for-byte from SKILL.md lines 238–241

```bash
ROLE_MAP="$MAP" pandoc -f markdown -t docx \
  --lua-filter="$SK/scripts/sup_sub.lua" --lua-filter="$SK/scripts/apply_roles.lua" \
  --reference-doc="$REF" "$MD" -o "$OUT" 2>"$W/roles.log" || { echo "REJECT: pandoc failed"; cat "$W/roles.log"; }
```

pandoc exited 0 (no `REJECT: pandoc failed` printed). `roles.log` in full:

```
CLAIM title 1 Header Deep Learning Approaches for Biomedical Image Segmentation
CLAIM authors 2 Para Nguyen Thi Lan1, Tran Minh Duc2, Le Hoang Anh3, Pham Quoc Ba
CLAIM affiliation 3 Para 1Department of Computer Science, Hanoi University of Science
CLAIM affiliation 4 Para 2Faculty of Biomedical Engineering, Vietnam National Univers
CLAIM affiliation 5 Para 3Institute of Artificial Intelligence, Vingroup Big Data Ins
CLAIM affiliation 6 Para 4Department of Radiology, Bach Mai Hospital, Hanoi, Vietnam
CLAIM reference 85 Para Aaron M (2022) Self-supervised representation learning for m
CLAIM reference 86 Para Bahdanau D, Cho K, Bengio Y (2015) Neural machine translatio
CLAIM reference 87 Para Chen J, Lu Y, Yu Q et al (2021) TransUNet: transformers make
CLAIM reference 88 Para Dosovitskiy A, Beyer L, Kolesnikov A et al (2021) An image i
CLAIM reference 89 Para He K, Zhang X, Ren S, Sun J (2016) Deep residual learning fo
CLAIM reference 90 Para Isensee F, Jaeger PF, Kohl SAA et al (2021) nnU-Net: a self-
CLAIM reference 91 Para Litjens G, Kooi T, Bejnordi BE et al (2017) A survey on deep
CLAIM reference 92 Para Milletari F, Navab N, Ahmadi S-A (2016) V-Net: fully convolu
CLAIM reference 93 Para Ronneberger O, Fischer P, Brox T (2015) U-Net: convolutional
CLAIM reference 94 Para Simonyan K, Zisserman A (2015) Very deep convolutional netwo
CLAIM reference 95 Para Vaswani A, Shazeer N, Parmar N et al (2017) Attention is all
CLAIM reference 96 Para Wang W, Chen C, Ding M et al (2022) TransBTS: multimodal bra
CLAIM reference 97 Para Zhou Z, Rahman Siddiquee MM, Tajbakhsh N, Liang J (2019) UNe
BLOCKS 97
ROLE title -> Tpl Title : 1 block(s)
ROLE authors -> Tpl Authors : 1 block(s)
ROLE affiliation -> Tpl Affiliation : 4 block(s)
ROLE reference -> Tpl Reference : 13 block(s)
```

Read these lines at this point, as instructed ("Read the ROLE lines now, not later"). All four
non-zero; the `CLAIM` text samples confirm each match is genuinely the right content (title
text, the actual author line, four affiliation lines each starting with a digit+uppercase
word, and exactly 13 reference entries — I independently counted 13 entries in the md's
References section, Aaron…Zhou). No sign of the 2026-08-10 "swallowed the document" failure
mode invariants §5 warns about — the claimed block indices and types look targeted, not a
sweep of every heading/table.

### 1.6 REPAIR — pasted whole, byte-for-byte from SKILL.md lines 259–262

```bash
officecli raw-set "$OUT" /document --xpath '//m:rPr[m:nor]/m:sty' --action remove
officecli raw-set "$OUT" /document --xpath '//m:mcPr' --action replace \
  --xml '<m:mcPr xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:count m:val="1"/><m:mcJc m:val="left"/></m:mcPr>'
officecli save "$OUT"; officecli close "$OUT"
```

First line printed nothing at all (see ambiguity §3 — I verified this independently rather
than trusting silence). Second line printed the documented "normal" message:
`Error: raw-set: XPath matched no elements: //m:mcPr` (this document has no multi-column
equation shape, exactly the case SKILL.md calls normal). Save/close succeeded.

Independent verification (not part of the skill's own commands, added because the first
repair's silence is not one of the two documented outcomes):

```bash
unzip -p "$OUT" word/document.xml | grep -oc '<m:oMath'      # -> 6  (document DOES have math)
python3 -c "<check m:rPr blocks containing BOTH m:nor and m:sty>"   # -> 0 bad shapes (was >0 before repair, confirmed by re-deriving from a pre-repair copy's absence of the fix)
unzip -p "$OUT" word/document.xml | grep -oc '<m:mcPr'       # -> 0  (confirms "normal" case)
```

Conclusion: repair 1 was actually needed (this content has two real display equations) and
worked; repair 2 correctly found nothing to do.

### 1.7 GATE — pasted whole, byte-for-byte from `references/gates.md` lines 11–241

```bash
MD=.../no_style_noidung.md; TPL=.../no_style_format_template.docx
OUT=.../with_skill/outputs/out.docx
ROLELOG=<scratch>/docx-work/roles.log
MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""
# ...the full 10-assertion + visual + 2-WARN block, unmodified...
```

Full verbatim output captured to `outputs/gates.txt` — see Report section below for the exact
text. Verdict: `GATE REJECT` (gate 10 FAIL).

Before running gate 10 I checked why it was likely to fail, to understand rather than be
surprised: `grep -c "compiled" no_style_format_template.map.json` → `0`. The map has no
`compiled` stamp (`body_sha`/`tool_sha`), so gate 10's Python exits at its very first check
and prints exactly the message gates.md documents for that case — it never reaches the actual
value-by-value comparison (size/bold/basedOn etc.) for `TplTitle` / `TplAuthors` /
`TplAffiliation` / `TplReference`. I did not attempt to fix this (see §3, skipped steps).

### 1.8 Delivering the artifacts this task asked for

```bash
cp "$W/docx-work/roles.log" "$OUTDIR/roles.log"
cp "$W/gates_output.txt"    "$OUTDIR/gates.txt"
# out.contact.png was already written directly into $OUTDIR by gate 11's own -o path
```

### 1.9 Visual pass (invariant §8: no visual claim without reading the image)

Read `out.contact.png` (the gate's own contact sheet) first — at its native tiled resolution
individual paragraphs were too small to judge typography with confidence, so I additionally
pulled full-resolution single-page screenshots (documented in gates.md's own "visual pass"
section as the way to confirm a suspect page) for pages 1–9:

```bash
officecli view "$OUT" screenshot --page <N> -o <scratch>/p<N>.png   # N = 1,2,3,4,5,6,7,8,9
```

and read each PNG. Findings in §4 below (Results/Report). Pages 8–9 came back as a uniform
grey placeholder — I did not read that as "blank pages in the document" without checking:
page 7 (the true last page) has a white background and ends cleanly with the last two
reference entries, so 8–9 are simply past the end of a 7-page document, not stray blank pages
inside it.

---

## 2. Where the skill was ambiguous, contradictory, under-specified, or I had to guess

1. **`W=$(mktemp -d)` assumes a persistent interactive shell.** SKILL.md's Setup block is
   written to be pasted once into a shell that then stays open through PREP → BUILD → REPAIR
   → GATE, so a single random temp dir threads through every later block by shell-variable
   memory. My execution environment resets shell state between tool calls (working directory
   persists, variables/exports do not), so a `mktemp`-ed path from one call would be
   unrecoverable in the next. I substituted a fixed, deterministic scratch directory for `W`
   and re-declared the same five Setup variables verbatim at the top of every phase, pointing
   at the same fixed `W`. Every command *inside* each block is otherwise unchanged. This is an
   environment adaptation, not a pipeline change, but it is a real deviation from the literal
   line SKILL.md gives, and the skill does not anticipate or flag this case.

2. **`TEMPLATE_CONTRACT.md` has no discovery rule, unlike `MAP`.** SKILL.md's "Inputs" line
   lists `TEMPLATE_CONTRACT.md` as an optional input the same way it lists the role map, but
   only the map gets an explicit naming rule (`"${TPL%.docx}.map.json"`). The only
   `TEMPLATE_CONTRACT.md` present in `experiments/templates/` documents `test_format_template
   .docx` — a different template with a completely different style inventory and role table.
   Nothing in SKILL.md says how to confirm a contract file belongs to the template in hand, or
   what to do when the one found doesn't match. I read it, recognised the mismatch from its
   own `# Template Contract: test_format_template.docx` header and its `Map path` field
   pointing at a different map, and did not use it. Had I not opened it, I would have had no
   way to know from the filename alone that it was the wrong file.

3. **Silent success has no documented signature.** SKILL.md's REPAIR section documents
   exactly two outcomes for the `raw-set` lines: a `VALIDATION: N new error(s)` line (stop) or
   `raw-set: XPath matched no elements` (normal, no-op). It does not say what a *successful
   repair* prints. The first repair line in this run printed nothing at all, which is
   consistent with either "nothing to repair, and this build's officecli version doesn't even
   print the no-op message for this XPath" or "repaired silently." Given invariants §5
   ("silence is the enemy... if this silently did nothing, which gate would notice?"), and
   because gate 1 (schema validate) would pass either way and gate 5 only counts
   `m:oMathPara`, not the `m:nor`/`m:sty` shape, I did not treat silence as proof of success —
   I independently greped the document for the bug shape and confirmed 0 remained, on a
   document that does contain 6 `m:oMath` nodes (so the shape was live territory, not
   vacuously absent). This confirmation step is not in the skill; I added it because nothing
   in the skill's own gate set would have caught a silently-failed first repair on this
   document (gate 1 stays OK, and no gate greps for `m:nor`/`m:sty` specifically).

4. **Gate 10 failing on an unstamped map is not something this skill's own scope can fix.**
   Not really an ambiguity — gates.md is explicit that an unstamped map fails gate 10 — but
   worth recording as a boundary I respected rather than worked around: the fix gate 10 itself
   names ("re-run the analysis skill's step 6") belongs to `analyzing-docx-template`, a
   different skill from the one this task named. I did not invoke it, and did not hand-edit
   `no_style_format_template.map.json` to add a fabricated `compiled` stamp, since doing either
   would be inventing a pipeline step this task didn't ask for and this skill doesn't contain.
   I ran PREP step 2's own compiler exactly as given (§1.3) — that part is this skill's job and
   it worked cleanly; the missing stamp is a pre-existing property of the map file itself, from
   before this run started.

---

## 3. Steps skipped or partially done

None of the skill's own steps were skipped — Setup, PREP 1, PREP 2, flush, BUILD, REPAIR, and
the full 10-gate + visual block all ran in full, pasted whole.

The one thing I deliberately did **not** do: fix or route around the gate 10 FAIL. SKILL.md
and the hard rules given for this task both say a FAIL is reported as FAIL, never weakened,
never hand-patched. Re-running `analyzing-docx-template`'s map compiler to give the map a
`compiled` stamp would very plausibly turn this FAIL into a PASS (nothing observed suggests
the actual *values* in the map are wrong — gate 9 fully matched, and the visual read of
`TplTitle`/`TplAuthors`/`TplAffiliation`/`TplReference` all look right, see §4) — but running
it would be (a) invoking a different skill than the one this task named, and (b) modifying a
file that arrived as a given input to this run. I left `out.docx` as REPAIR produced it and
reported the gate truthfully instead.

---

## 4. Report (per SKILL.md's "Report" section)

**Output:** `/home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-1-flattening-direct-format/with_skill/outputs/out.docx`

**Gate lines, verbatim** (also saved at `outputs/gates.txt`):

```
GATES for /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-1-flattening-direct-format/with_skill/outputs/out.docx
  OK   schema validate
  OK   no literal LaTeX tokens
  OK   font provenance
  OK   no placeholder tokens
  OK   display equations >= 1
  OK   heading styles applied
  OK   no dangling style references
  OK   table styles resolve
  OK   role map fully matched
         map carries no `compiled` stamp -- it was hand-written, or the compiler was skipped. Re-run the analysis skill's step 6; do not build from this map.
  FAIL role styles match the map -- 1 mismatch(es), listed above
  OK   visual contact sheet -> /home/minhquang/research/agentic-ai/experiments/skill-eval/iteration-1/eval-1-flattening-direct-format/with_skill/outputs/out.contact.png
  WARN typography coverage: template 5 distinct sizes, output 4
GATE REJECT
```

**Reading gate 10's FAIL precisely:** its Python exits at the `compiled`-stamp check before
ever comparing a single declared value (size/bold/basedOn) against the delivered document.
So this FAIL certifies "the map's numbers are unverified provenance," not "the numbers are
wrong." Separately, the visual read below and gate 9 (role map fully matched, all 4 roles
non-zero with on-target `CLAIM` text) are consistent with the four role styles actually
looking and behaving as the map describes — but per the hard rule for this task, that
consistency is not a substitute for the gate, and gate 10 stands as FAIL.

**The WARN, precisely:** template has 5 distinct font sizes (10pt×274, 8.5pt×66, 12pt×9,
16pt×1, **11pt×1**); output has 4 (10pt×128, 12pt×23, 8.5pt×21, 16pt×1). The only size lost is
11pt, which occurred exactly once in the whole template — a single incidental run, not a
systematic style. Given this eval's name (`eval-1-flattening-direct-format`) is specifically
about whether direct-run formatting survives, this is worth stating plainly: on this
build, it did — 4 of 5 template sizes reached the output, including the three that
matter structurally (16pt title, 10pt body/authors, 8.5pt affiliation/reference), and the
`Font Usage` stats show all 173 runs as Times New Roman with zero Calibri leakage (gate 3
agrees: font provenance OK).

**Limits, stated every time as SKILL.md requires:**
- TOC and PAGE fields stay unresolved until the user opens the file in Word (`officecli
  refresh` needs Word + Windows, unavailable in this CPU-only WSL2 environment). This
  particular document has no ToC/PAGE fields, but the caveat is stated regardless, per the
  skill's own instruction to state it every time.
- `validate` passing (gate 1: OK) does not mean the document looks right — gate 10 FAILing
  here, on a schema-valid document, is a direct demonstration of exactly that gap.

**visual_verification: screenshot** — I read the contact sheet (`out.contact.png`) and, because
its tiled thumbnails were too small to judge typography confidently, additionally read
individual full-resolution page screenshots for pages 1–7 (the document's real content) and
confirmed pages 8–9 are genuinely past the end of the document (page 7 has a white page
background and ends cleanly with the last two reference entries; 8–9 are the uniform grey
"no page" placeholder), not stray blank pages inside it.

What the visual pass showed, beyond what gates can check:
- Page 1: title (16pt, bold), the single authors line (bold, visibly smaller than the title),
  and all four affiliation lines (visibly smaller again, not bold) are typographically
  distinct from body text and from each other, matching `TplTitle` / `TplAuthors` /
  `TplAffiliation`. Superscript affiliation markers (¹²³⁴) render correctly. Heading
  numbering starts cleanly at "1 Introduction" — the title paragraph was correctly kept out of
  the Heading1 numbering stream, which is the entire reason the map gives the `title` role a
  dedicated style instead of leaving it a Header (its own stated rationale: avoiding a
  section-number shift).
- Both display equations (softmax attention, DSC) render as real OMML math — proper
  fractions, superscripts, square root, cardinality bars — not literal LaTeX text (confirms
  gates 2 and 5 are truthful, not just structurally passing).
- Table 1 renders with real horizontal rules (top/bottom/header), matching "PREP
  table=cloned from template" from step 1.
- The References section (page 6–7) is visibly smaller and more tightly packed than body
  text, matching `TplReference` (8.5pt).
- One genuine, template-driven quirk, visible only in the screenshots: because
  `no_style_format_template.docx` defines Heading1 and Heading2 but no Heading3, and
  invariants §2 forbids inventing a numbering scheme the template doesn't have, the markdown's
  `###` sections (Appendix 1, Appendix 2) number as siblings of the `##` sections around them
  (6.1 Appendix, 6.2 Appendix 1, 6.3 Appendix 2, 6.4 Acknowledgments, …) instead of nesting
  under 6.1. This is the alias-not-copy design working as documented, not a build defect, but
  it is a visible consequence a reader would notice and is exactly the kind of thing invariant
  §8 exists to surface, so it is stated here plainly.
- The one `python` code block renders in the same serif body font as prose, not monospace —
  because the template defines no monospace/code style at all, so PREP's alias pass correctly
  gave pandoc's own `Source Code` style no font to fall back on except the template's Normal.
  Consistent with invariant §1 (template owns typography) rather than a defect.
- No orphan headings, no broken table columns, no blank page inside the 7-page document.

---

## 5. Files produced in this run

- `outputs/out.docx` — the delivered build (REPAIR-complete, GATE REJECT on gate 10 as above)
- `outputs/roles.log` — pandoc's stderr from the BUILD step (the `CLAIM`/`ROLE`/`BLOCKS` lines)
- `outputs/gates.txt` — the complete GATE block output, verbatim
- `outputs/out.contact.png` — the contact sheet produced by gate 11
- this file
