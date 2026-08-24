# The font audit: which styles the template has already poisoned

A **poisoned** style is one whose own definition names a font the template never uses
anywhere. Any content the build puts on that style silently picks the font up, and the
delivery gate then rejects the document for a font outside the template's vocabulary —
correctly, but at the far end of the pipeline, after the analyst has moved on.

Neither half may be typed from memory (invariants §9): the legal font set is measured from
the template's own usage, and the styles to audit are measured too.

*Before 2026-08-10 this step existed to tell the build's PREP what to alias, and the
candidate list was pandoc's emitted-style vocabulary. PREP is gone — officecli writes into a
copy of the template and aliases nothing. The audit survives because the underlying question
did: a template style carrying a font the template never uses is a trap regardless of who
writes the document. The candidate list is now the union described below, which covers the
styles the officecli writer really lands on.*

## Why this exists as a numbered step and not as a warning

Measured across two cold-start runs on two different models: the poisoned-style warning,
written as prose in a "traps" section, had **0/2 compliance**. One model measured
`Body Text font.ea=Calibri`, reasoned in its trace that Calibri might leak, and shipped an
80-line contract that never mentioned it. The other never measured it. Nothing is wrong with
the sentence; a sentence is the wrong enforcement level.

## Who runs it

`survey.py --tpl <template.docx>` — this audit is one of the five steps it performs, and its
table lands in `<evidence>/vocab-audit.txt`. It measures pandoc's own reference-doc for the
widest candidate list (one input to the audit, not its definition), the build's
`default-style-map.json`, and the styles the template itself uses.

To re-run only this audit against an existing ledger:

```bash
python3 .claude/skills/analyzing-docx-template/scripts/vocabulary.py \
  --tpl <template.docx> --evidence <template>.evidence \
  --candidates <template>.evidence/pandoc-vocab.txt \
  --default-style-map .claude/skills/building-docx-from-template/references/default-style-map.json
```

## Reading the output

The table is not for you to summarise — **step 7 pastes it into the contract verbatim**, and
the contract generator refuses to run if this file is missing. Two lines matter to the build:

* **`POISONED`** — say so in the contract, and do not route content onto that style. The
  build's `font vocabulary and provenance` gate will reject a document that lands on one, so
  a poisoned style discovered here is a REJECT you have already been warned about. A
  character style cannot inherit from `Normal` (it hangs off `DefaultParagraphFont`), which
  is how a poisoned `Body Text Char` reaches `VerbatimChar` and turns every code run Calibri.
* **`THEME-UNRESOLVED`** — the theme declares no typeface for that slot. Nothing here can
  tell you what Word will render; say so in the contract rather than guessing.

## What this block found the first time it was run

On `test_format_template.docx`, unmodified, in a project where the whole evaluation had
reported **zero** poisoned styles:

```
Body Text        ea=Calibri                                POISONED
Body Text Char   ea=Calibri                                POISONED
TOC Heading      asciiTheme->Cambria hAnsiTheme->Cambria   POISONED
```

Injection-tested the same day: it fires on `Block Text` given `font.cs=Garamond` — a style
nobody had looked at, a font never seen in this project — and stays clean when the same style
is given `font.ascii=Arial`, a font the template genuinely uses.
