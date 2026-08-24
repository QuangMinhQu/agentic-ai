# The evidence ledger, and the contract that is generated from it

Every measuring block writes a file; later steps read those files. Nothing is carried in your
head from one step to the next, and the contract is **generated**, not written.

The reason is measured. Both cold-start runs printed their measurements to the terminal and
then retyped them into the contract, and that transcription is where the damage happened:
one model dropped a poisoned style it had measured and reasoned about; the other filled a
`declared` column with values it had never read, and shipped a provenance line that did not
originate in its own session. Neither is a knowledge failure. Remove the retyping and both
become impossible rather than merely visible.

## Layout

`EV="${TPL%.docx}.evidence"` — beside the template, found with no configuration, safe to
delete and regenerate.

| File | Written by | Read by |
|---|---|---|
| `styles.tsv` | 1 · `officecli query style --compact` | contract, compiler (collisions) |
| `used-styles.txt` | 1 · `view stats` Style Distribution | contract |
| `declared/<style>.txt` | 1 · one verbatim `officecli get` per used style | contract's `declared` column |
| `pandoc-vocab.txt` · `vocab-audit.txt` | 1b · `style-vocabulary.md` | contract |
| `measured.tsv` · `verdict.json` | 2 · declared-vs-measured | contract, compiler |
| `roundtrip.md` · `census.diff` | 3 · the free gate | dry-run, contract |
| `paragraphs.tsv` · `clusters.tsv` · `clusters.txt` | 4 · clustering | compiler, coverage |
| `pick.json` | **5 · you** | compiler |
| `map.candidate.json` · `dryrun-template.txt` · `dryrun-content.txt` | 6 · `compile_map.py` | contract |
| `roles.json` — **step 6's verdict per role**, written only if it accepted the map | 6 · `compile_map.py` | contract |
| `MANIFEST.txt` | every block appends | contract footer |

Deliverables leave the ledger: `<template>.map.json` next to the template,
`<template>.contract.md` beside it.

## Step 7 — generate the contract

```bash
python3 .claude/skills/analyzing-docx-template/scripts/make_contract.py --tpl <template.docx>
```

`--evidence`, `--map` and `--out` are derived from `--tpl`, so nothing has to survive from an
earlier tool call; pass them explicitly only when a path is not where the template is. (Until
2026-08-13 this block read `$TPL` and `$SK` out of a shell opencode had already discarded.)

The contract is written **beside the template**, as `<template>.contract.md`, for the same
reason the map is: a build given a template finds both with no configuration, and a project
holding two templates cannot end up with one `TEMPLATE_CONTRACT.md` describing whichever was
analysed last. Pass `--out TEMPLATE_CONTRACT.md` if the task explicitly asks for that name.

## Why the refusal matters more than the generation

Injection-tested 2026-08-08, three holes punched into a complete ledger one at a time — a
missing `declared/` measurement, a role absent from the dry-run, a step-1b that never ran.
All three refused and named the missing thing. The failure mode this closes is not a wrong
number: it is a contract that is silently **shorter** than the evidence, and therefore reads
as though the missing row was checked and found clean.

## Why the contract no longer holds an opinion

It used to compute its own per-role verdict from the two match counts. Measured 2026-08-10:
that verdict printed `ok` for a role that had wrapped every heading in the document in a body
style, because 79 blocks is 79 blocks whatever they were. The same judgement was being made
twice, and the second copy ran on the poorer input — step 6 can see block types, shadowing
and selectivity; step 7 could see two integers.

So step 7 reads `roles.json` and quotes it. A judgement belongs to whichever step can see the
most, and lands in a file every later step reads rather than being re-derived — the same rule
as invariants §3, applied to the pipeline's own steps instead of to the agent. The refusals
above are what make quoting safe: no `roles.json` means step 6 refused the map or never ran,
and a `body_sha` that does not match means the page would be describing a different map.
