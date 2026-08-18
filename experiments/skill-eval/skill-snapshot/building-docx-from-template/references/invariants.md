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

Corollary: **a gate you did not run is a gate that FAILed.** Paste the gate block whole.

## 5. Silence is the enemy

Any mechanism that can fail invisibly must emit a signal some gate can read.

*Incident:* a role in the map that matches zero blocks produces a document that is
structurally perfect and typographically reverted — indistinguishable from success by
every other check. Hence the filter prints one `ROLE … : N block(s)` line per role whether
it matched or not, and gate 9 rejects on `0` unless the map says `"required": false`.

*Incident, 2026-08-03:* PREP step 2 used to be hand-transcribed from the map. Five
fault-injection builds measured what happened when the transcription was wrong. Dropping one
entry, or writing `10pt` where the map said `8.5pt`, produced **GATE PASS** on all nine
assertions while 8 runs of 8.5pt silently rendered at body size. Both mitigations the report
had credited were fictional: gate 9 counts blocks the Lua filter matched, which no PREP error
can affect, and the typography WARN printed the identical line in the clean build and both
corrupted ones. Two fixes followed — the step is now compiled rather than typed, and gate 10
reads the delivered styles back and compares them to the map.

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

## 6. pandoc writes the document; officecli prepares and repairs it

Never the other way round.

*Incident:* six real display equations were fed to `officecli add --type equation`. It
wrote one **empty** equation (`\left[ … y_i … \right]`), leaked literal `\big` into body
text twice, and produced literal-LaTeX in 6 of 6 files. pandoc produced 0. Both files
passed `validate` — schema validity says nothing about whether a formula rendered.

## 7. Never hand-edit the output; rebuild from scratch

Every fix goes into PREP (the reference-doc) or REPAIR (the post-pandoc XML repair), then
the whole build runs again. Never patch `out.docx` and ship it.

The output must be reproducible from `content.md` + `template.docx` + `map.json` alone.
A hand-patched output makes every gate result meaningless, because the thing that was
gated is no longer the thing that was produced.

Related: **never edit the template.** PREP works on a copy.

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

The same applies to pandoc's style vocabulary: it is *measured* at build time from
`pandoc --print-default-data-file reference.docx` plus a probe conversion, never typed
from memory into a list.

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

## 11. No advisory prose. A finding lands in a check or it does not land

Measured across two cold-start runs: every *enforced* step — pasted blocks, integrity checks,
gate commands — ran near-perfectly on both models, and every *advisory* step degraded. The
poisoned-style warning, written as prose in a traps section, had **0/2 compliance** while
costing context on every run: strictly negative. So a new finding becomes a line inside a
check that already exists, or it does not enter the skill. Corollary, from the same data: a
skill file that grows gets read less, so the enforcing version must also be the shorter one.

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
* Verified on three A4, single-section, Latin-script templates with one main body font.
  Text boxes, floating anchored figures, multiple `sectPr` and chapter-restarting
  numbering are untested territory.
