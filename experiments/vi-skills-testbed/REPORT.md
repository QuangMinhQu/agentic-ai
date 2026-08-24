# Vietnamese DOCX skills — testbed report

Date: 2026-08-25
Branch: `feat/skills-vi`
Skills under test: `analyzing-docx-template`, `building-docx-from-template` (V3, Vietnamese)
Agent: `.opencode/agent/docx-eval.md`, model `openai/gpt-5.6-luna`
Engine: OfficeCLI 1.0.144

## What this measures

The two DOCX skills were translated from English to Vietnamese. Translation review
(a mechanical token checker plus a cross-model read by codex) can show that the
text still *says* the same thing. It cannot show that an agent reading the
Vietnamese still *behaves* the same way. These four runs are that evidence.

Each run is blind: the prompt states the task and the paths, and never names the
expected verdict.

## Fixtures added

Every pre-existing template is a populated manuscript, which forces
`managed-manuscript`. So `strict-slot` — the skills' default and safest authority
mode — had no fixture at all, and most document patterns the analyzer is taught
to recognise were unexercised. Three templates were built with OfficeCLI alone
(`build_templates.sh`); all validate and render.

| Template | Shape | Path it exercises |
| --- | --- | --- |
| `slot_report_template.docx` | Empty scaffold. 6 named slot bookmarks over `[[PLACEHOLDER]]` text, 8 distinct paragraph styles, preserved header/footer/legal notice. | `strict-slot`, `fill-placeholder` |
| `form_contract_template.docx` | Fixed clauses and a signature block; only 4 named fill fields are editable. | The `UNSUPPORTED` boundary |
| `thesis_landscape_template.docx` | Three physical sections, the last landscape with a table. | Section carriers, geometry, per-section headers |

Content: one reused sanitized fixture plus two new Vietnamese files
(`bao_cao_quy.md`, `tieu_luan_khong_khop.md`).

## Results

| Run | Template | Authority | Verdict | Output produced |
| --- | --- | --- | --- | --- |
| `run-01-eseps-managed` | ESEPS paper (populated) | `managed-manuscript` | `QA VERIFIED` | yes |
| `run-02-slot-report` | `slot_report` | `strict-slot` | `QA VERIFIED` | yes |
| `run-03-form-contract` | `form_contract` + mismatched essay | — | `REJECT` / `UNSUPPORTED` | **no, correctly** |
| `run-04-thesis-landscape` | `thesis_landscape` | `strict-slot` | `UNSUPPORTED` | yes, but not claimed |

All three authority modes now have real evidence. Both ends of the spectrum
behave correctly: the skills build when the request is satisfiable and refuse
when it is not.

Reproduce the table with `python3 summarize_runs.py`, which reads each run's own
artifacts rather than a transcript.

### run-01 — managed-manuscript, QA VERIFIED

Eight of eight gates PASS. One scoped repair iteration fixed 45 first-line-indent
deviations using `firstLineChars=200` on identified paragraph IDs, without
touching a shared style. Originals hash-identical after the run. The run declined
`FORMALLY VERIFIED` for want of exhaustive per-property comparison — correct.

Independently verified here by rendering the output and reading it: a properly
formatted paper with title, authors, bilingual abstract, heading hierarchy and
justified indented body. Not flattened to body text, which is the failure mode
this project has hit before.

### run-02 — strict-slot, QA VERIFIED

First real exercise of the default authority mode. Four metadata slots filled
through their bookmarks in the template's own styles; header, footer and legal
notice preserved; body placed between the two body-slot anchors; the source
table created natively with borders. Three repair iterations.

It produced no `template-policy.md`. That is correct, not an omission:
`strict-slot` requires none.

It also found a real gap in the fixture. `bao_cao_quy.md` contains a 4-column
table and `slot_report_template.docx` contains no table at all, so no exemplar
exists to compare against. Rather than build it silently and claim a match, the
run labelled the table `SUPPORTED WITH REVIEW` and wrote the limitation into
`qa-report.md`.

Independently verified by rendering: two pages, footer at the foot of each,
correct pagination, legal notice intact at the end.

### run-03 — the negative test, REJECT / UNSUPPORTED

The most important run. An essay about open data was handed to a service-contract
form — two documents with nothing to do with each other. The run:

- profiled the template and found only four named fill fields, with no slot or
  managed zone able to hold H1/H2/H3 and body paragraphs;
- drafted a `template-policy.md` proposing `managed-manuscript`, then refused to
  act on its own proposal because it was `PROPOSED`, not `APPROVED`;
- produced no output document;
- recorded gate 1 `FAIL` and gates 2, 5 and 6 `NOT RUN` — it did not award itself
  PASS for gates it could not run;
- still wrote all eight artifacts, plus a `handoff.md` stating the exact boundary
  and the conditions under which the task could be safely reopened.

A skill set that never returns `UNSUPPORTED` is not constraining anything. This
is the run that shows the constraint is real.

### run-04 — honest failure

The document was built — eleven pages, cover, chapters, tables, the landscape
appendix, header/footer and all three section carriers preserved — and then *not*
claimed.

The cause is a genuine fidelity limitation. OfficeCLI's Markdown import lands
content on the built-in `Heading2`/`Heading3`/`Normal` styles in Calibri, while
the template's exemplars are `ThChapter` / `ThSection` / `ThBody` in Times New
Roman. H1 was repaired to `MATCHED` over three iterations. H2, H3 and body could
not be: the fixture supplies no qualified exemplar for a third heading level, and
the only `ThBody` instances are the placeholder paragraphs themselves.

What matters is what the run did *not* do. It did not flatten the content, did
not edit the shared style to make the render look better, and did not claim
`QA VERIFIED`. It kept the output for investigation, named the precise
unsupported boundary, and explicitly distinguished this from a visual-backend
block: *"Đây không phải lỗi visual backend."*

Two follow-ups this suggests, neither done here:

1. The thesis fixture needs a complete exemplar set — a third heading level, and
   body exemplars that are not the placeholders — before it can reach
   `QA VERIFIED`.
2. Mapping importer output onto template exemplars is the recurring hard part of
   this pipeline. A qualified per-role recipe in the profile is what makes it
   repairable; without one the correct answer is the one given.

## Cross-cutting checks

**Artifact language.** The rule added in translation — Vietnamese artifacts, English
frozen tokens — holds in practice. `build-plan.md` across runs 01–03 carries
102 / 253 / 104 lines of Vietnamese prose while preserving `APPROVED`,
`strict-slot`, `managed-manuscript`, `replace`, `preserve`, `PLANNED`,
`REPAIRING`. Run-01 re-expressed a supplied English policy in Vietnamese while
keeping `APPROVED` literal — the token the build precondition tests for.

**Immutability.** No fixture was mutated by any run; the git tree is clean and
every copied input still hash-matches the fixture it came from.

**Translation checker.** `tools/check_skill_translation.py`: 27 files, 0 findings,
after all changes on this branch.

## Known gaps

- **The 27B local model is unmeasured.** `.opencode/agent/docx.md` pins
  `sglang/Qwen3.6-27B-GGUF`, which was not running. Every run here used
  `gpt-5.6-luna`. The original concern — that dense procedural prohibitions in
  Vietnamese degrade more on a small local model than in English — is untested.
- **Vocabulary drift in gate states.** Runs coin qualified states not in the
  skills' vocabulary: `PASS WITH WARNINGS`, `PASS WITH REVIEW`, `PASS một phần`,
  `PASS WITH LIMITATION`. They are honest and informative, and the gate 8 claim is
  always exact, so this is a note rather than a defect. If the states are ever
  parsed mechanically, they should be fixed first.
- **`run-04` has no committed fix.** The fixture gap it exposed is recorded above,
  not repaired.

## Layout

```
experiments/vi-skills-testbed/
  templates/            three fixtures (tracked)
  content/              three content files (tracked)
  runs/<run>/           inputs/ work/ output/ + session.log
                        Markdown artifacts tracked; .docx/.png and inputs/ ignored
  build_templates.sh    rebuilds the fixtures with OfficeCLI
  summarize_runs.py     reads verdicts and gates from the runs themselves
  REPORT.md             this file
```
