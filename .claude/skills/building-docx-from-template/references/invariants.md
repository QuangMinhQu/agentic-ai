# Invariants of the DOCX template pipeline

<!-- Eleven rules. Each carries the incident that earned it; none is here because it sounded
     prudent. §10 and §11 were added 2026-08-08 after the cold-start evaluation of two
     models -- see SKILLS_V2_VERIFICATION.md at the project root for the measurements. -->

Read this **before writing or changing any command** in either docx skill. These are not
style preferences. Each one is here because it was violated once and something measurable
broke; the incident is quoted so you can judge whether your case is the same case.

Both skills obey these. If a new step contradicts one, the step is wrong, not the
invariant — or the invariant needs a new incident written under it.

---

## 1. The template owns typography

Nothing in this pipeline may introduce a font, size, weight, or spacing the template did
not already have. Everything the output renders must trace back to the template or to the
author's markdown.

*Incident:* pandoc's docx writer silently substitutes its own Calibri definition for any
style name the reference-doc does not define. Measured on `style_format_template.docx`:
Times New Roman fell 749 → 108 runs while Calibri rose 49 → **832**. Nothing errored.

## 2. Alias, never copy

A style this pipeline creates carries `{name, basedOn}` and **nothing else** — no size, no
font, no alignment, no indent.

**Scope: only styles the pipeline creates.** A style the template already defines belongs to
the template and is left exactly as the template has it, even when the map names it —
`build_docx.py` reports that with `STYLES <id> already defined by the template, left as the
template has it`, and that line is the desirable outcome, not a warning. The rule is about
what this pipeline may *introduce*; it was never a licence to normalise the template.

*Incident:* the first version copied pandoc's own definitions in. That dragged in `Title`
centred, `AbstractTitle` bold+centred, `Heading4/6/8` italic and `BlockText` at a 480-twip
indent — and it survived every property-stripping list written to stop it. A style with no
properties has nothing to impose; the values then resolve through the template's own
inheritance chain. This is why the font gate can be a checkable invariant rather than a
statistic: **no style this pipeline created may be the source of any value.**

Role styles from a template map are the one bounded exception: they carry the *geometry*
the analysis measured (size / weight / alignment / indent) and still **never a font**, so
they never become a font source.

## 3. Scripts measure, the agent names, gates verify

A command may report that 17 paragraphs share `hangingIndent=17.65pt, size=8.5pt`. It may
not decide that those 17 paragraphs are a reference list. That is a semantic judgement and
it belongs to you.

The reverse also holds: **your judgement must land in a file a machine can check.** That
file is `<template>.map.json`. A naming decision that stays in the conversation is
re-invented, differently, on the next run.

And once it has landed, **stop re-deciding it.** The build compiles `styles[]` into its
batch; it does not retype it. Re-transcribing a decision already recorded in the map is not
the agent exercising judgement — it forks the map into a second, unreviewed copy, and §5
below records what that cost.

## 4. A gate never repairs, and is never weakened to pass

When a gate FAILs, fix the cause. Do not relax the threshold, narrow the pattern, or skip
the gate "just this once".

*Incident:* the 2026-07-31 audit found a build where **every structural gate passed while
the template's whole look had been flattened**. The gates were not lying — they were
measuring the wrong things. The fix was more independent assertions, never fewer.

Corollary: **a gate you did not run is a gate that FAILed.** Run `scripts/gates.py`, and pass
it `--map` and `--build-log` — the gates that read those degrade to "I had no input" without
them, which is a smaller gate set rather than a neutral default.

A checker that ran but returned no evidence is different again: record `SKIP/LIMITED`.
Measured 2026-08-18, `officecli validate` sometimes exited zero with no output; treating that
as FAIL blamed the document for an indeterminate tool result, while treating it as PASS
invented evidence. The tally therefore has four states: OK, WARN, SKIP, FAIL.

## 5. Silence is the enemy

Any mechanism that can fail invisibly must emit a signal some gate can read.

*Incident:* a role in the map that matches zero blocks produces a document that is
structurally perfect and typographically reverted — indistinguishable from success by
every other check. Hence the filter prints one `ROLE … : N block(s)` line per role whether
it matched or not, and the `role map fully matched` gate rejects on `0` unless the map
says `"required": false`. An optional zero is not silent success: it emits
`WARN optional template fields omitted`, and the delivery report names the omitted roles.

*Incident, 2026-08-03:* the role-style step used to be hand-transcribed from the map. Five
fault-injection builds measured what happened when the transcription was wrong. Dropping one
entry, or writing `10pt` where the map said `8.5pt`, produced **GATE PASS** on all nine
assertions while 8 runs of 8.5pt silently rendered at body size. Both mitigations the report
had credited were fictional: the role gate counts blocks the selector matched, which no
transcription error in the style step can affect, and the typography WARN printed the
identical line in the clean build and both corrupted ones. Two fixes followed — the step is
compiled rather than typed, and the `role styles match the map` gate reads the delivered
styles back and compares them to the map.

*Incident, 2026-08-10:* the signal was there and said nothing. `ROLE body-text : 79 block(s)`
was read as coverage; the 79 were every heading and every table in the document, each wrapped
in a body style and stripped of its outline level. A scalar cannot separate *matched what it
was written for* from *swallowed the document* — so the filter now emits one `CLAIM` line per
claimed block with its index and type, and every selector check in the compiler is a
predicate over that record. Emitting a number is not the same as emitting evidence.

When you add a mechanism, ask: *if this silently did nothing, which gate would notice?*
If the answer is none, you are not finished. And when you write down that a gate covers
something, **check that it does** — the claim above survived a full report and an audit
before anyone ran it. Then ask the second question: *if it did the wrong thing loudly, would
the signal look any different?*

## 6. pandoc reads; officecli writes

pandoc parses the markdown to an AST and never touches the output file. officecli writes the
content into a **copy of the template**, so `sectPr`, `numbering.xml`, the style tree,
headers and footers are carried over rather than regenerated.

*This invariant was the exact opposite until 2026-08-10, and both directions were earned by
measurement. Read both incidents before proposing a third reversal.*

*Incident that made pandoc the writer:* six real display equations were fed to
`officecli add --type equation`. It wrote one **empty** equation (`\left[ … y_i … \right]`),
leaked literal `\big` into body text twice, and produced literal LaTeX in 6 of 6 files.
pandoc produced 0. Both files passed `validate` — schema validity says nothing about whether
a formula rendered.

*Incident that took it away, 2026-08-10:* pandoc's docx writer **collapses a multi-section
template to one section, unconditionally**. A two-section template came back with one
`sectPr`, taking that section's page size, margins, headers and footers with it — and the
entire gate set of the day passed, because not one gate looked at sections. The measurement
that settles the direction is a comparison on the same content and the same templates: the
officecli writer preserves the section signature exactly, and loses only maths.

*Incident that removed the price, 2026-08-16:* this section said for six days that the
officecli writer **cannot write formulas at all**, and the build refused maths-bearing
content on that basis. Re-measured on the ESEP manuscript: 23 of 24 math nodes go through
`add --type equation` into structured `<m:oMath>` — fractions, sums with limits, accents,
bold vectors — and the 24th loses only its `\big` sizing hint. `--allow-math-loss` inverted
from a rescue into an opt-OUT. **Nothing in this pipeline refuses a formula.**

*The two math incidents above contradicted each other, and the re-measurement asked for here
was done on 2026-08-17.* The 2026-08-10 account says the six equations "were fed to
`officecli add --type equation`"; `build_docx.py`'s header says that measurement went through
the *paragraph* path and `--type equation` was never tried. Both cannot be true, and which
account is right is not recoverable — but the claim that rests on it is. All three fixtures
were rebuilt from their real corpora:

| fixture | build log | display equations | `<m:oMath>` in the output |
|---|---|---:|---:|
| `test_format_template` | `MATH 64 node(s) -> OMML` | 10 of 10 | 64 |
| `style_format_template` | `MATH 24 node(s) -> OMML` | 8 of 8 | 24 |
| `no_style_format_template` | `MATH 2 node(s) -> OMML` | 2 of 2 | 2 |

**"Six of six came out as literal LaTeX" does not reproduce through `--type equation` on any
corpus this repo has.** So do not cite the 2026-08-10 number for anything; the present
behaviour is settled and the log line `MATH <n> node(s) -> OMML` is the thing to read. Two
real losses were measured, and neither is the writer failing to reach OMML:

* `\big` and friends — a sizing hint, stripped by `COSMETIC_TEX` with a line saying so.
* `\tag{1}` — an equation NUMBER, which officecli's parser does not know. It is deliberately
  **not** stripped: `build_docx.py` removes only TeX that means nothing, so anything that
  might carry meaning reaches the literal-LaTeX gate instead of being deleted in silence. The
  `no_style` fixture carries two of them and therefore builds to `GATE REJECT`, recorded as
  such in `experiments/skill-eval/evals/build-baseline.json`. That is the invariant working:
  the alternative — a delivered document whose equation numbers have quietly vanished — is
  the failure this whole file exists to prevent.

Re-running this is one command: `python3 experiments/skill-eval/scripts/run_evals.py --stage build`.

*Process note, earned here:* the runtime gained OMML on 2026-08-16 and five documents kept
saying it could not, for a day, including the agent's own must-rule. A capability claim lives
in five places — this file, `SKILL.md`'s "What this cannot do", its frontmatter description,
the `gate_latex` docstring, and `.claude/agents/docx.md` — and changing a script is not
finished until all five agree. Nothing caught this; §5's question ("which gate would notice?")
has no answer for prose, which is the strongest argument for keeping capability claims few
and in one place.

## 7. Never hand-edit the output; rebuild from scratch

Every fix goes into the map, the template, or the build script, then the whole build runs
again. Never patch `out.docx` and ship it.

The output must be reproducible from `content.md` + `template.docx` + `map.json` alone.
A hand-patched output makes every gate result meaningless, because the thing that was
gated is no longer the thing that was produced.

Related: **never edit the template.** The build works on a copy of it (`officecli merge`).

## 8. No visual claim without having read the image

Structural gates are blind to pagination: orphan headings at a page foot, blank pages,
table columns breaking mid-word (`Attention U-/Net`), a caption divorced from its figure.
All of these pass every check in this pipeline.

So the contact sheet is generated on every build — and `visual_verification: none` is a
perfectly acceptable answer when you cannot see it. **Inferring layout from structure and
calling it verified is not.** Say plainly that you did not look, and tell the user to open
the PNG or the .docx.

## 9. Ask the tool, don't remember the tool

`officecli help docx <element>` is pinned to the installed binary. These skill files are
not. When a property name, enum, alias or default is uncertain, query help — and when help
and a skill file disagree, **help wins** and the skill file needs fixing.

The same applies to any style-name list: the analysis skill's font audit *measures* its
candidates from `pandoc --print-default-data-file reference.docx` and from
`references/default-style-map.json`, never from memory. And `default-style-map.json` is
data, not code: a name in it is a guess with a fallback, so adding one can only reduce
warnings -- it can never change a template that already resolved.

## 10. Compute, don't ask

Any enum the agent picks by judgement that is **derivable from data already measured** must
be computed instead. Earned 2026-08-03: the truthfulness verdict was a three-item enum, and
three models — a local 27B, a free hosted model, and the frontier model that wrote the gold
map — produced three different answers on the same template, one of them inventing a value
outside the vocabulary. The template's real state was *definitions truthful AND a role still
living in direct formatting*, which the enum had no box for. Measured 2026-08-08: both halves
are derivable — truthfulness is a count of paragraphs contradicting their own style,
map-necessity is a count of `Normal` paragraphs carrying real text. A hole in an enum does not
average out across models; it catches all of them at the same point.

The computation must cover the claim it names. Measured 2026-08-18 on a Word-resaved,
schema-readable template, `definitions_truthful` compared only size/bold/italic/alignment and
returned true while the same Heading paragraphs overrode spacing, hanging indent, numbering,
colour, keepNext and font. The output then used the named style and still did not look like
the template. `verdict.json.comparison_fields` is now the auditable full formatting
vocabulary, and the delivery gate independently compares the effective heading face.

## 11. No advisory prose. A finding lands in a check or it does not land

Measured across two cold-start runs: every *enforced* step — pasted blocks, integrity checks,
gate commands — ran near-perfectly on both models, and every *advisory* step degraded. The
poisoned-style warning, written as prose in a traps section, had **0/2 compliance** while
costing context on every run: strictly negative. So a new finding becomes a line inside a
check that already exists, or it does not enter the skill. Corollary, from the same data: a
skill file that grows gets read less, so the enforcing version must also be the shorter one.

*Scope of the evidence:* both runs were weak local models on a cold start, which is the
condition this pipeline is built for — an operator who has never seen the template and
cannot hold the skill in memory. A strong model with the whole file in context complies with
prose far better, so read this rule as *prose is not load-bearing*, not as *prose is
useless*. The reasoning that explains **why** a check exists is what stops the next person
deleting it; the check is what stops them ignoring it. Keep both, and keep the reasoning
next to the check rather than in a section of its own.

*Applied 2026-08-10:* the rule was itself only prose until then. "Paste the block whole" was
written down, and a model retyped the map compiler anyway, dropped four checks including
every WARN, and reported `MAP OK` on a map that wrapped every heading in a body style. The
enforcing version is a sha: `build_docx.py` and `compile_map.py` stamp their own hash into
their output, and a gate compares it against the installed file. A paraphrase cannot
reproduce a sha. Every long block has since moved out of the markdown into a script for the
same reason — there is nothing left to retype.

---

## What this pipeline cannot do (state these, don't work around them)

* `officecli refresh` needs Word + Windows. TOC page numbers and PAGE fields stay
  unresolved until the user opens the file in Word. `view issues --type
  field_not_evaluated` will always report them. Expected, not a defect.
* Every render is officecli's headless Chromium, not Word. Colour and border differences
  between that PNG and Word are often renderer artefacts — check `view html` for the real
  CSS value before chasing one.
* `validate` passing means the XML is schema-legal. It says nothing about whether the
  document is right.
* **Mathematical formulas: yes, as real OMML** — see §6. What is *not* guaranteed is full
  LaTeX coverage: officecli's TeX parser drops constructs it does not know, and names each one
  in the log as it goes, so read those lines instead of assuming a clean parse.
  `--allow-math-loss` is the opt-OUT that degrades every formula to italic literal text;
  a document built with it is not maths-complete and must never be called that.
* Verified on three A4, Latin-script templates with one main body font, one of them
  two-section. Text boxes, floating anchored figures, and chapter-restarting numbering are
  untested territory. Multiple `sectPr` is no longer untested: it is now gated, and it is
  the reason §6 reversed.
