---
name: analyzing-docx-template
description: >
  Analyses a .docx TEMPLATE and writes template.contract.md plus template.map.json — the
  build plan `building-docx-from-template` consumes. Probes the file through two lenses
  (officecli = what it contains, pandoc = what it can reproduce), leaves every measurement in
  a template.evidence/ ledger, computes whether the style definitions can be trusted, and
  compiles the typographic roles that live in direct formatting into a stamped, validated
  map. Use when the user supplies a template .docx and wants its structure/format analysed,
  says "phân tích template", "bóc format", "template contract", or before any
  markdown-into-template build. NOT for building the output document — that is
  `building-docx-from-template`.
---

# Analysing a DOCX Template

You **MEASURE** the template; you never describe it from memory. Every command writes its
output to a file, and the two deliverables are generated from those files — so a value no
command produced cannot appear in either one.

**Three commands, each taking `--tpl`, and nothing carried between them.** Every bash call
gets a **fresh shell**: a variable you set in one call is empty in the next. Measured
2026-08-13 on `nemotron-3-nano-30b-a3b` — the model set `TPL=…`, the next call saw `TPL=''`,
`officecli view "" outline` replied with its whole help page six times, and 44 bash calls
later the run had produced no contract, no map and no message to the user. Pass the path on
every command line; never rely on one surviving.

**Read first:**
`../building-docx-from-template/references/invariants.md` — the eleven rules both docx skills
obey. §3 is this skill's whole job: *scripts measure, the agent names, gates verify.*

**Tools:** `officecli`, `pandoc`, standard shell. **Ask the tool, don't guess:**
`officecli help docx <element>` is pinned to the installed binary and outranks this file.

## What you produce

| Artefact | Who writes it | Consumed by |
|---|---|---|
| `<template>.evidence/` | `survey.py` | the compiler and the contract |
| `<template>.map.json` | the compiler, from **your** `pick.json` | `building-docx-from-template`, executed |
| `<template>.contract.md` | generated from the ledger | a human, and you at build time |

You hand-author exactly **one file** in this entire skill: `pick.json` at step 5 — which
numbered cluster is which role, what to call it, and what shape its selector keys on. Step 5
calls itself the one editorial decision in the pipeline because it is the only one left.

## Workflow

```
- [ ] A  MEASURE   survey.py --tpl        preflight + steps 1, 1b, 2, 3 and 4 -> ledger
- [ ] B  PICK      write pick.json        step 5   ← the judgement call, and the only file
- [ ] C  COMPILE   compile_map.py --tpl   step 6   compile, stamp, dry-run, validate, promote
- [ ] D  REPORT    make_contract.py --tpl step 7   generate the contract from the ledger
```

One command at a time; read its output before the next. The step numbers are the ledger's,
and every script's error message uses them — `run step 1 (SURVEY) first` means run **A**.

## A — Measure: steps 1, 1b, 2, 3 and 4

```bash
python3 .claude/skills/analyzing-docx-template/scripts/survey.py --tpl <template.docx>
```

If that path does not exist, this skill is installed elsewhere:
`find . ~/.config/opencode ~/.claude -name survey.py`. Nothing else needs finding — the
script locates its own siblings.

It writes `<template>.evidence/` and prints the ranked cluster list, the poisoned styles, the
verdict and the round-trip census; the same text is kept in `<evidence>/survey.log`. **Read
what it prints.** On `SURVEY INCOMPLETE` fix the cause and re-run it: the ledger is missing
what those steps write, and step 7 refuses to generate a contract from an incomplete one.

Preflight stops two inputs before they become trusted maps: `MALFORMED` means fractional
half-point font sizes or duplicate style ids made the OOXML unmeasurable; re-save/repair the
template. `DEGENERATE-CLUSTERING` means at least 20 real-text clusters and at least 85% of
them are singletons; compiling those paragraph accidents would produce a template-specific
lookup table, not reusable roles. The compiler reads `preflight.json` and refuses both, so
neither classification is advisory prose.

*Until 2026-08-13 steps 1 to 4 were five pasted shell blocks that had to share one shell. The
blocks were correct and the arrangement was not — see the note under the title. The script
runs the same commands and calls the same three measurement scripts; its ledger was compared
file by file against the blocks' and is byte-identical.*

The rest of this section is how to READ what it measured. It is not optional: the script
produces the numbers, you produce the judgement, and step 5 needs both.

### 1 — Survey: what the template contains, and what it uses

Expect the two numbers to disagree violently: one real Word template **defines 680 styles and
uses 13**. Only the used ones are measured into `declared/` — dumping all 680 into the
contract destroys its usefulness and burns your context.

`styleId` ≠ `w:name`. Word derives the id by stripping non-ASCII and spaces:
`w:name="Bảng biểu - title"` → `styleId="Bngbiu-title"`, `"Grid Table Light"` →
`TableGridLight`. pandoc matches paragraph and character styles by **`w:name`** but table
styles by **`styleId`**. `styles.tsv` carries both; never carry only one.

### 1b — The font audit: what the template has poisoned

`vocabulary.py` measures the legal font set from the template's own usage, gathers the styles
a build may land on (pandoc's reference-doc vocabulary, the build's `default-style-map.json`,
and the styles this template actually uses), resolves theme font references, and writes one
row per style with a `POISONED` verdict to `<evidence>/vocab-audit.txt`. The survey prints
the `POISONED` and `THEME-UNRESOLVED` lines; `references/style-vocabulary.md` says how to read
the rest and what each verdict costs you downstream.

Step 7 pastes that table into the contract verbatim and **refuses to generate a contract if
this step never ran**. Do not summarise it here.

### 2 — Truthfulness verdict, computed over the whole effective face

A template can *have* styles whose definitions are fiction. That is a counting question, not
a judgement: for each style the body uses, how many of its own paragraphs locally override a
property that style declares, with a different value?

Three models — including a frontier one — produced three different answers when this was an
enum they chose from. It is now derived (invariants §10).

The comparison is not a four-property proxy. It covers spacing/line rule, alignment,
indents, keep-with pagination, numbering, colour, underline/strike, Latin/EA/CS fonts,
size/weight/slant and their complex-script counterparts. `comparison_fields` in
`verdict.json` is the auditable vocabulary. A property the writer cannot reproduce is still
measured; the compiler names it as `WAIVED` instead of making it disappear.

`verdict.py` writes `verdict.json` and the per-style report, and the survey also keeps the
docDefaults fallback in `<evidence>/docdefaults.xml` — matched with a **non-greedy** pattern,
because `officecli raw` prints the whole part on one line and a greedy `.*` matches from the
first opening tag to the last closing tag anywhere in the file. That mistake once swallowed
17 whole `<w:style>` elements.

The four labels are a 2×2, not a list to choose from. `TRUTHFUL+ROLES` is the state that had
no name and caught every model that met it: the definitions are honest **and** the template
still keeps a role in direct formatting, so the map is not optional.

### 3 — Lens B, and the free gate

The template already contains valid content, so round-tripping it through the pipeline tests
the contract at zero cost — and produces the corpus step 6's dry-run runs against
(`<evidence>/roundtrip.md`). The census of the two style distributions lands in
`<evidence>/census.diff`, and the custom styles pandoc can see in
`<evidence>/custom-styles.txt`.

Anything that survives lens B is round-trip safe; anything the template renders that does not
appear is carried by direct formatting — step 4's subject.

Expected and **not** failures: `Normal` becomes `Body Text` + `First Paragraph` (pandoc always
renames body text); empty paragraphs disappear; fonts drift to Calibri if the reference-doc
lacks pandoc's style names — that last one is an artefact of lens B itself, which uses the
pandoc writer on purpose. The real build does not go through `--reference-doc` at all, so it
is a finding about the round-trip, not about the delivered document.

A mismatch in `heading N` / `toc N` / **custom-style counts IS a failure**, and an
explanation is not a waiver. Both cold-start runs waved through a `2 → 1` custom-style drop
with a plausible caption-wrapping story that neither verified. If you believe two paragraphs
merged, name them and show it in the contract; otherwise the census difference stands as a
failure.

### 4 — Roles: the formatting no style name can hold

`--reference-doc` transfers **styles**. It transfers nothing that lives in direct run
formatting. A template can keep 170 of its 179 paragraphs on `Normal` and carry its entire
typographic identity in per-run overrides — title 16pt bold, affiliations 8.5pt, references
8.5pt with a hanging indent. pandoc has no style name to attach any of that to, so the build
collapses all of it to the body size, and **every structural gate still passes**, because
nothing is broken, only flattened.

A role is defined with nothing to choose:

> a **role** is a maximal set of paragraphs whose **direct** (non-inherited) property record
> is identical.

officecli makes that exact: it reports `effective.<prop>` plus `effective.<prop>.src` for an
inherited value, and the **bare** property for one set locally. So the feature set is whatever
the template itself chose to override — data, not a decision. (An earlier version clustered on
a hand-picked `(size, bold, italic)` tuple; on three templates it collapsed 39/27/11 distinct
formats down to 6/7/4, merging exactly the axes that carried the meaning.)

The field list comes from the schema, not from taste: the survey reads every paragraph
property `officecli help docx paragraph` lists, minus the resolved values (`effective.*`) and
the pilcrow's own formatting (`markRPr.*`, which styles the paragraph mark and not any text a
reader sees), in **schema order** — sorting it would rewrite every cluster record and can
renumber two clusters that tie, which would silently repoint a `pick.json` role.

A character property set on the **runs** rather than on the paragraph is filled in from the
runs, and only when every run in the paragraph agrees — runs that disagree are inline
formatting the content carries, never the paragraph's role. This is not cosmetic: measured
2026-08-16, `officecli query paragraph` rolls `size`, `bold`, `italic` and `color` up to the
paragraph but **not `caps`**, so a template whose title is ALL CAPS reached the cluster table
with `caps=` empty, no role could declare it, and the delivered title came out in mixed case
with every gate green. A property is filled from the runs exactly when a paragraph style can
carry it, which keeps `lang.latin` (207 paragraphs on that template), `bdr` (88) and `noproof`
(26) out of the record without a hand-written exclusion list.

Read the ranked list **with its sample text**. It will tell you that 17 paragraphs share
`hangingIndent=17.65pt, indent=16.95pt, size=8.5pt` and open with `[1] Kidney Disease:
Improving Global Outcomes…`, and that 11 others share `size=8.5pt` and read `Department of
Computer Science, …`. The property record proves a cluster exists; **only the text tells you
the first is a reference list and the second is affiliations.** That is the judgement, and it
is yours — but you now make it by reading, not by guessing.

Three things the output flags because each has produced a wrong role on a real template:

* **`ALL IN TABLE CELLS`** — that is somebody's data, not the template's typography.
* **Colour-only differences.** Records identical except `color=#444746` / `#1F1F1F` /
  `#000000` are Google-Docs export noise, not three roles. Merge them.
* **`(empty paragraph)` clusters.** Spacing belongs in `spaceBefore`/`spaceAfter`; an empty
  paragraph carries no role.

## B — PICK: the one file you write (step 5)

Write `<template>.evidence/pick.json` — the schema and worked examples are in `references/map-compiler.md`,
the selector semantics in `references/role-map.md`. Read `role-map.md` before writing a
selector; the three non-negotiable rules there (never a font, never the template's own sample
text, Lua patterns and not regex) are enforced by step 6 and will reject the map rather than
warn you.

**The map serves the template, not the document in front of you.** Write a role for every
cluster carrying real text and every section the template has. A cluster you do not turn into
a role needs a one-line reason in `skipped`. A role a content type may legitimately lack is
`"required": false` — *"this particular content file does not need it"* is never a reason to
omit a role, and step 6 counts what you covered against what step 4 found. Run 1 wrote 1 role
of 7 for exactly that reason, and its own trace records the moment: *"so the real content .md
needs no role from the template!"*

Copy geometry from nothing. You name clusters; the compiler copies their measured record, so
a number cannot drift between step 4 and the map.

**A role creates a NEW style; it cannot repair one the template already defines.** When a
template style's own paragraphs contradict its declaration — `heading 1` declaring 18pt while
9 of its 11 paragraphs set 13pt bold — no role can reach it, and the delivered headings come
out 38% larger than the template's with every gate green. That is what `restyle[]` is for; the
schema is in `references/map-compiler.md`, the measurement is in
`<evidence>/style-overrides.json`, and step 2's report already names the styles worth looking
at. Check the heading styles in particular: markdown `#` lands on them, so a lie there reaches
every section title in the document.

**With no content `.md`, key every selector on structural shape.** The cluster samples the
survey printed are the template's own text, and a selector copied from one is REJECTED at
step 6 unless a content corpus answers it too — one corpus cannot tell a landmark from a
copied string. Measured 2026-08-13: a run analysing a template on its own wrote `^Nội dung`
straight out of the sample text and spent four compile attempts on it. So on the
*analyse-only* branch the selectors must be structural (`block`, `level`, `index`, `section`,
`after`).

**Structural does not mean fewer roles.** Measured 2026-08-16 on Sonnet 4.5, analysing a
direct-formatted journal template with no corpus: it read the warning about unverifiable
front-matter selectors and answered by writing **no role at all** for the title, the authors,
the affiliations or the keywords — correctly reasoned, clearly reported, and the delivered
first page has the title in body type. An omitted role is a *guaranteed* flattening; an
unverified one is a hypothesis the build will test and name. Write the role, key it on shape,
and put the uncertainty in the report — that is what `required: false` and the contract's
`UNVERIFIED` column are for. Leaving the front matter to the fallback is the one outcome that
cannot be corrected downstream, because nothing downstream knows it was a decision.

There is one boundary: `required:false` only makes **zero claims** safe; it does not make a
wrong claim safe. If structural shape cannot distinguish a field from another block — for
example, an optional document title from a chapter that is also the first level-1 heading —
do not ship the broad selector as flexibility. With real content, defer that template cluster
in `skipped` with the semantic ambiguity named, so the chapter keeps its heading style. With
no content, keep the role explicitly optional and label it UNVERIFIED; the first content build
must take the agent's `verify-then-build` branch and judge the printed claim before writing.

In analyse-only mode, every role must spell out `required:true` or `required:false`; the
compiler rejects an implicit default. `true` asserts that every valid document in the
template's content family contains the role. `false` means absence is legitimate and will be
reported as a delivery WARN, not silently treated as success.

## C — Compile, stamp, dry-run, validate (step 6)

```bash
python3 .claude/skills/analyzing-docx-template/scripts/compile_map.py --tpl <template.docx> [--content <content.md>]
```

It compiles `pick.json` into `<template>.map.json`, stamps it, runs the build's own role
filter against the template's round-trip markdown and — if the task supplied a content `.md` —
against that too, validates, and only then promotes the candidate to the real map path.
`references/map-compiler.md` has the `pick.json` schema and what each rejection means.

Pass `--content path/to/content.md` if you have one. Without it, every selector that the
template does not answer is reported `UNVERIFIED`, because a dead selector and a legitimate
shape selector are indistinguishable with one corpus — and a bare literal selector that only
the template's own text answers is REJECTED rather than guessed at.

**`MAP OK` is not the check — the claim lines are.** Under every `ROLE` row the compiler
prints the first block that role actually claimed, in words, in each corpus:

```
ROLE title  template=1  Para:1     content=1  Para:1
     template #1   Para   AXKI: Hệ thống chấm điểm AI có thể giải thích được
     content  #2   Para   Trần Hoàng Long: 11247401@st.neu.edu.vn
```

That map compiled `MAP OK` with 11 roles and no warnings, and its `title` role styles the
first author as the paper's title. The counts said `1` and `1`. Read every claim line and ask
of each: *is that the thing I meant?* — it is the only question the numbers cannot answer, and
`role-map.md` explains why the `template=` column is especially untrustworthy for front matter.

`MAP REJECT` means fix `pick.json` and re-run the command. Never edit the generated map:
the stamp records a hash of its own body, so a hand edit is rejected on the next read.

The validation lives in `scripts/compile_map.py` and the stamp records that script's own
sha. **Do not retype it, shorten it, or work around a rejection by rewriting the selector
until the message stops** — every rejection names the measurement that produced it, and a
map stamped by anything but the shipped script is refused by the build's
`the map was produced by the compiler` gate.

## D — Report (step 7)

```bash
python3 .claude/skills/analyzing-docx-template/scripts/make_contract.py --tpl <template.docx>
```

It generates `<template>.contract.md` from the ledger, and refuses to generate anything if a
step never ran — `references/evidence.md` lists what it demands and why. You supply two things
and nothing else: the role names already in `pick.json`, and one sentence for `note` on where
this template keeps its look.

Then state what remains unverified, which the generated contract already lists: layout (gates
1-10 are structural and nothing has seen a rendered page), every role marked `UNVERIFIED` or
`DEAD`, and TOC page numbers, which need Word on Windows.
