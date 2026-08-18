# What every script in the two DOCX skills does

*Written 2026-08-16, from the installed files under `.claude/skills/`. Line counts and
behaviours are read out of the code, not remembered. Where a script's behaviour was earned by
a measurement, the measurement is named — those comments are the reason the files are the size
they are, and they are the part worth not deleting.*

---

## The shape of the whole thing

Two skills, eight live scripts, one direction of flow. Nothing is interactive and nothing
carries state between calls: every script takes `--tpl` and re-derives its own paths, because
each bash call gets a fresh shell and a variable set in one is empty in the next.

```
  template.docx
       │
       │  ── ANALYSIS ──────────────────────────────────────────────────
       ▼
  survey.py  ──calls──▶ vocabulary.py   (font audit)
       │     ──calls──▶ verdict.py      (truthfulness, computed)
       │     ──calls──▶ cluster.py      (direct-formatting clusters)
       ▼
  <template>.evidence/          the ledger: 20-odd measurement files
       │
       ▼
  pick.json                     ◀── THE ONLY HAND-WRITTEN FILE IN EITHER SKILL
       │
       ▼
  compile_map.py  ──runs──▶ build_docx.py --roles-only   (the dry-run IS the real matcher)
       │
       ├──▶ <template>.map.json      compiled, stamped, validated, promoted
       ▼
  make_contract.py
       └──▶ <template>.contract.md   generated from the ledger, for a human
       
       │  ── BUILD ─────────────────────────────────────────────────────
       ▼
  content.md + template.docx + map.json
       │
       ▼
  build_docx.py   pandoc READS (markdown → AST) · officecli WRITES (into a copy of the template)
       │
       ├──▶ out.docx, out.ops.json, out.build/build.log
       ▼
  gates.py        19 gate functions, ~20-22 lines on a sheet · REJECT on failure
       └──▶ out.build/gates.txt, out.contact.png
```

The division of labour is one sentence, and every script obeys it:
**scripts measure, the agent names, gates verify.**

---

## Analysis skill — `.claude/skills/analyzing-docx-template/scripts/`

### `survey.py` — 527 lines — steps 1, 1b, 2, 3, 4 in ONE command

```bash
python3 survey.py --tpl template.docx
```

Writes the whole evidence ledger and prints the ranked cluster list, the poisoned styles, the
verdict and the round-trip census. Everything it prints is also kept in `<evidence>/survey.log`.

| It measures | Into |
|---|---|
| outline, stats, every style the template *defines* and every one the body *uses* | `outline.txt`, `stats.txt`, `styles.tsv`, `used-styles.txt`, `declared/` |
| font audit (delegates to `vocabulary.py`) | `vocab-audit.txt` |
| truthfulness verdict (delegates to `verdict.py`) | `verdict.json`, `verdict-report.txt`, `docdefaults.xml` |
| lens B: round-trips the template through pandoc, so the contract is tested at zero cost | `roundtrip.md`, `rt.docx`, `census.diff`, `custom-styles.txt`, `pandoc-ref.docx` |
| every paragraph's **direct** (non-inherited) property record | `paragraphs.tsv` → `cluster.py` → `clusters.tsv`, `clusters.txt` |

Two behaviours that are not obvious and were both paid for:

- **It is a script rather than five pasted shell blocks.** Measured 2026-08-13 on
  `nemotron-3-nano-30b-a3b`: the model split step 1's block across tool calls, `$TPL` was empty
  from the second command on, `officecli view "" outline` replied with its whole help page six
  times, and 44 bash calls later the run had produced no contract and no map. The ledger this
  script writes was compared file-by-file against the blocks' and is byte-identical.
- **It fills paragraph columns from the RUNS** when every run in a paragraph agrees, for
  exactly the properties a paragraph style can carry — both sides of that filter read out of
  officecli's own schemas. `officecli query paragraph` rolls `size`, `bold`, `italic` and
  `color` up to the paragraph but **not `caps`**, so a template whose title is ALL CAPS reached
  the cluster table with `caps=` empty, no role could declare it, and the delivered title came
  out mixed-case with every gate green. The same filter keeps `lang.latin` (207 paragraphs on
  that template), `bdr` (88) and `noproof` (26) out of the record with no hand-written
  exclusion list.

### `vocabulary.py` — 155 lines — step 1b, the font audit

Which styles a build may land on has the template already **poisoned** — a style whose own
definition names a font the template never uses anywhere, so any content put on it silently
picks that font up. The legal font set is the template's **own usage**, measured, not a
whitelist anyone chose. Resolves theme font references; prints one row per style with a verdict
(`POISONED`, `THEME-UNRESOLVED`, clean). Step 7 pastes the table into the contract verbatim and
refuses to generate a contract if this never ran.

### `verdict.py` — 139 lines — step 2, truthfulness, **computed**

For each style the body uses: how many of its own paragraphs locally override a property that
style declares, with a different value? That is a counting question, and the answer is one of a
2×2 — `TRUTHFUL`, `TRUTHFUL+ROLES`, `DIRECT-FORMATTED`, `DIRECT-FORMATTED+ROLES` — plus
`map_required`.

It is computed rather than chosen because **three models, including a frontier one, gave three
different answers when this was an enum they picked from.**

It also writes `style-overrides.json`: per style, the value a **majority** of its own
paragraphs actually carry, per property. `contradicted` records which definitions are fiction;
this records what the truth is, which is the only thing that can repair one. `cluster.py`
cannot supply it — it groups only paragraphs on `Normal`, which is every paragraph except the
headings. A style whose paragraphs disagree with each other gets no entry: there is no single
truth to restore, and guessing one would be worse than leaving the declaration alone.

### `cluster.py` — 98 lines — step 4, the roles no style name can hold

A role is defined with nothing to choose:

> a **role** is a maximal set of paragraphs whose **direct** property record is identical.

officecli makes that exact: it reports `effective.<prop>` for an inherited value and the bare
property for one set locally, so the feature set is *whatever the template itself overrode* —
data, not a decision. An earlier version clustered on a hand-picked `(size, bold, italic)`
tuple and collapsed 39/27/11 distinct formats down to 6/7/4, merging exactly the axes that
carried the meaning.

Ranks clusters by paragraph count, prints each with up to three lines of its real text, and
writes `clusters.tsv`. Two details:

- **Clusters with real text are never capped**; empty ones are. One template has 14 clusters,
  an older version printed the top 12, and #13 carried real text — a cluster nobody is shown
  cannot become a role.
- **Each cluster carries a 4-hex fingerprint of its record**, printed as `#13 (ae7f)` and stored
  in the TSV. Ranks move: widening the survey by one property renumbered a caption cluster from
  #15 to #14, and a curated `pick.json` saying `"cluster": 15` then compiled a body cluster's
  geometry into the caption style. Ties are now broken by the record string as well, so equal
  counts no longer reorder on their own.

### `pick.json` — **not a script; the one file a human or agent writes**

Which numbered cluster is which role, what to call it, and what shape its selector keys on —
plus a one-line reason for every cluster deliberately *not* turned into a role. Everything else
in both skills is measured or generated. It may carry `"fingerprint": "ae7f"` beside
`"cluster": 13`, and the compiler verifies the pair.

Three top-level keys beyond `roles`/`skipped`, each covering a case a role cannot:

| key | for | example |
|---|---|---|
| `blockStyles` | a block KIND that should land on a style the template already has | `{"Header3": "heading 3"}` |
| `restyle[]` | a template style whose own paragraphs contradict its declaration | `heading 1` declares 18pt, 9/11 of its paragraphs set 13pt |
| `note` | one sentence on where this template keeps its look | — |

A role creates a **new** style, so neither of the first two can be expressed as one: the first
reaches a style that exists, the second repairs one. Both are validated against the template
and both accept either the `w:name` or the `styleId`.

### `compile_map.py` — 931 lines — step 6: compile, probe, stamp, dry-run, validate, promote

```bash
python3 compile_map.py --tpl template.docx [--content content.md]
```

The largest script, and the one doing the most distinct jobs:

1. **Probes officecli for its property vocabulary.** A scratch document, a scratch style, one
   `set` per distinct property the picked clusters carry, at the value the template measured —
   keep what sticks. Asked by *doing* rather than by reading `officecli help docx style`,
   because that help is wrong in both directions: `hangingIndent` works and is undocumented,
   `indent` is refused outright and must be spelled `leftIndent`. The vocabulary that used to be
   hand-typed dropped `lineSpacing`/`lineRule` under the belief they were "not expressible on a
   paragraph style", which cost every role the template's 1.3pt leading.
2. **Copies geometry from the cluster record.** You name clusters; it copies their measured
   numbers, so a value cannot drift between step 4 and the map. Negative lengths are clamped to
   0 with a WARN (officecli refuses them and rolls the whole batch back), and the original
   survives verbatim in `measured`.
3. **Rejects a pick that cannot work**, each with a named measurement behind it — a role on the
   document's **default** style (a no-op that flattens everything, which one model produced and
   the compiler accepted as `MAP OK`); a `map_required` template whose map creates no style at
   all; a fingerprint that no longer matches its number; a `pattern` containing a backslash
   (Lua has no backslash escapes, so it silently matches nothing); a Lua letter class on a
   non-ASCII corpus (`%a` never matches `Ụ`); a real-text cluster that is neither a role nor
   explained; a `why` that does not name the cluster it came from.
4. **Dry-runs the REAL matcher** — `build_docx.py --roles-only` — against the template's own
   round-trip and, when given, a content corpus. Never a copy of the matcher; the build's own
   code answers.
5. **Contrast-tests every selector across the two corpora.** A selector copied out of the
   template answers the template by construction and answers real content never. This runs for
   `section:` selectors too, which it did not until 2026-08-16 — and the compiler's own
   rejection messages recommend `section:` as the way out of a REJECT, so the path of least
   resistance led to the one selector nothing checked.
6. **Prints what each role actually CLAIMED, in words, per corpus.** This is the feedback loop
   the whole judgement step depends on. Counts cannot answer *"did this selector claim the thing
   I meant?"* — a map whose `title` role styled the first author line as the paper's title read
   `template=1 Para:1 content=1 Para:1`, compiled `MAP OK`, and passed every delivery gate.
7. **Flags roles whose selector does not reach their own cluster**, meaning the template column
   cannot validate that role at all. On a direct-formatted template the correct `title` selector
   claims the table-of-contents heading in the round-trip, because the real title is a `Normal`
   paragraph and pandoc has no heading to give it.
8. **Stamps the map** with `tool_sha` (this script's own sha256), `body_sha`, `inputs_sha`, the
   probed vocabulary, the waiver table, and `verified_against_content`. A hand-written map has
   no stamp; an edited one fails `body_sha`; a retyped compiler cannot produce `tool_sha`.
   **Editing this file invalidates every existing `.map.json`** — recompile them all.
9. **Promotes** the candidate to `<template>.map.json` only after it validates, and writes
   `roles.json` — the per-role verdict step 7 quotes rather than re-deriving.

### `make_contract.py` — 227 lines — step 7, the human-readable contract

Generates `<template>.contract.md` from the ledger and **refuses to generate anything if a step
never ran**. The agent supplies exactly two things: the role names already in `pick.json`, and
one sentence on where this template keeps its look.

Two sections worth knowing:

- **`### Coverage`** — how many of the template's real-text clusters the map actually measures
  into a role style. The roles table used to show one tidy row claiming 97 paragraphs while 20
  of 21 clusters had been deferred to it; the count is the number a summary is most tempted to
  leave out.
- **Which roles the `in the template` column cannot judge**, named individually instead of
  lumped under a blanket "everything is UNVERIFIED".

---

## Build skill — `.claude/skills/building-docx-from-template/scripts/`

### `build_docx.py` — 1248 lines — the whole build, in one command

```bash
python3 build_docx.py --tpl template.docx --md content.md --out out.docx [--map m.json]
```

**pandoc reads; officecli writes.** pandoc parses the markdown into its JSON AST — the mature
markdown reader, kept — and officecli writes into a *copy of the template*, so `sectPr`,
numbering, the style tree and header/footer survive byte-for-byte. The price is that officecli
cannot write OMML for arbitrary LaTeX, so cosmetic TeX its parser rejects (`\big`,
`\displaystyle`, …) is stripped and each removal named, and anything else unknown reaches the
literal-LaTeX gate rather than being quietly deleted.

What it does in order: find the map beside the template if `--map` was omitted (a forgotten flag
used to buy a flattened document *and* a clean gate sheet) → strip the template's body while
keeping the paragraphs that carry section breaks → create the map's role styles → match roles
against the AST and emit a `CLAIM`/`ROLE` record for each → plan every block as an officecli
operation → write them in one atomic batch → sanitise the package (drop customXml, scrub author
metadata, set `updateFields`) → run `gates.py`.

Non-obvious behaviours, all measured:

- **Role styles are created before any content references them.** Without that the planner
  writes `style=Tpl Title` on a paragraph whose style does not exist, Word resolves it to
  nothing, and the document renders at body size — structurally perfect, typographically flat.
- **`lineSpacing` and `lineRule` are written together, in that order.** Setting `lineSpacing`
  alone rewrites the rule to `exact`; at 1.3pt that clamps every line and piles the text on
  itself.
- **A refused property does not cost the document all its styles.** officecli's `batch` is
  atomic, so one value it will not write rolls the whole style creation back. On failure the
  styles are created bare and each property set individually, with every refusal named.
- **Display equations do not advance the paragraph counter.** officecli wraps one in its own
  `<w:p>` but addresses it as `/body/oMathPara[N]`; advancing the counter put every later path
  one too high and officecli rejected 75 of 273 operations — atomically, so nothing was written.

### `gates.py` — 773 lines — 19 gate functions, run automatically after every build

```bash
python3 gates.py --tpl t.docx --out o.docx --md c.md [--map m.json] [--build-log …]
```

Exit 0 = `GATE PASS`, 1 = `GATE REJECT`, 2 = the runner itself could not run. Every gate is a
command or a count, never a judgement, so two runs on the same file give the same verdict.

Grouped by what they protect:

| group | gates |
|---|---|
| package integrity | schema validate · OPC content types · no dangling style references |
| template fidelity | section count · page geometry per section · font vocabulary **and provenance** · no template metadata leaked · `updateFields` on |
| content survival | no placeholder tokens · no literal LaTeX leaked · every image reference resolves · every embedded image is in the body · heading styles applied |
| the role map | the build used the template's map · role map fully matched · **every role in an unverified map claimed something here** · the map was produced by the compiler · role styles match the map · **role styles carry what the template was measured to have** |
| honesty | visual contact sheet (with an instruction to actually read it) · built by the shipped build script · a `TALLY` line |

Three of these exist because of a specific failure and are worth calling out:

- **`role styles carry what the template was measured to have`** closes the loop every other
  gate leaves open. All the others are self-referential — the document is checked against the
  map, the map against the compiler — so *nothing asked whether either matched the template*. A
  property the survey never measured was absent at every stage and green at every stage: the
  template's title was ALL CAPS and the output's was not, with 18 of 18 gates passing. This gate
  reads the map's `measured` field, which is the cluster record verbatim, so it needs the
  measurement rather than the template.
- **`every role in an unverified map claimed something here`** only runs when the map's stamp
  says it was compiled without a content corpus. That map's selectors were all `UNVERIFIED` by
  the analysis skill's own contract, and *this build is the first real content they have ever
  met* — so the gate prints what each role claimed, in words, and fails a required role that
  claimed nothing. It cannot tell you a claim is *wrong*; nothing mechanical can, which is
  precisely why it prints the text.
- **`TALLY 20 OK, 1 WARN, 0 FAIL — 21 line(s)`** exists because the count was being estimated.
  Measured twice on the same 21-line sheet, both times with the sheet on screen: one report said
  "15 checks", the next "23 gates".

### `apply_roles.lua` · `sup_sub.lua` — **retired 2026-08-10, nothing runs them**

Kept deliberately, as evidence rather than as code. `apply_roles.lua` is the reference
implementation `build_docx.py` was ported from and cites by name; the port silently dropped the
`section` and `after` selectors, and this file is how that was diagnosed. `sup_sub.lua` records
why raw-HTML `<sup>`/`<sub>` handling is necessary at all — pandoc's docx writer drops raw
`<sup>` silently, and 13 superscript affiliation markers vanished before anything replaced it.
Do not add features to either; add them to `build_docx.py`.

---

## Things that hold across all of them

1. **Ask the tool, don't guess.** `officecli help docx <element>` is pinned to the installed
   binary and outranks any skill file — and where the help is itself wrong, the compiler
   *probes* the binary instead of reading it.
2. **Compute, don't ask.** Anything three models would answer three ways is derived: the
   truthfulness verdict, the cluster feature set, the writable property vocabulary.
3. **Compile, don't transcribe.** The map is compiled from `pick.json` and stamped with the
   compiler's own sha, because 2 of 2 models hand-wrote the map instead of running the compiler
   and both carried keys the compiler cannot express.
4. **Every measurement lands in a file**, and the step after reads the file rather than the
   conversation.
5. **Show the consequence, don't just count it.** Coverage, claim text, TALLY — each added
   after a real defect hid inside a number that looked fine.
