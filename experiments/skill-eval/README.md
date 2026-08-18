# skill-eval — how the two docx skills are tested

Two different questions live in this directory, and confusing them is how a run gets reported
as evidence for something it never measured.

| Question | Answered by | Model in the loop? |
|---|---|---|
| Does the tooling still do what it did? | `scripts/run_evals.py` | no |
| Can a model *drive* the tooling? | `evals/evals.json`, run as an A/B | yes |

The second question is the interesting one and the expensive one. The first exists to make the
second meaningful: if the scripts underneath both arms have drifted, an A/B measures the drift
and calls it a model difference.

## The deterministic suite

```
python3 experiments/skill-eval/scripts/run_evals.py
```

Four stages, ordered so a failure is cheapest to diagnose at the top:

| Stage | Script | What a failure means |
|---|---|---|
| `units` | `test_units.py` | one of the two silent data-loss bugs came back |
| `analysis` | `characterize.py` | steps 1–6 no longer reproduce the map committed beside the fixture |
| `validator` | `inject.py` | a rejection branch of `compile_map.py` stopped firing, or changed its reason |
| `build` | `build_docx.py` + its gates | a fixture's delivery verdict changed |

Everything runs in `experiments/skill-eval/.work/`, which is gitignored: the fixtures are
copied there first, because both `survey.py` and `compile_map.py` write *beside the template*
and running them in `experiments/templates/` would overwrite the very files the suite checks
against.

### `characterize.py` — the maps still compile the same way

Replays the analysis on each fixture: `survey.py`, then the gold `pick.json`, then
`compile_map.py --content <the real corpus>`. Compares the map **without its stamp**, plus
`clusters.tsv`, plus the `MAP OK` line and the set of WARNs.

The oracle is the map committed beside the template. That is deliberate: `compile_map.py`
stamps `tool_sha` into every map it writes, and the build **rejects a map whose `tool_sha` is
not the installed compiler's**. So editing the compiler without recompiling all three fixture
maps leaves maps that fail their own gate — and this test is what reports that at the moment
the compiler changed, instead of weeks later inside somebody's build.

The stamp itself is not compared across runs (`tool_sha` changes by design on any edit); it is
checked for internal consistency instead — `body_sha` against the map it stamps, `tool_sha`
against the installed compiler, `template_sha` against the template.

To compare two *versions of the scripts* rather than against the committed maps:

```
python3 .../characterize.py --skills /path/to/backup --record base/
python3 .../characterize.py                          --against base/
```

### `inject.py` — the checks still fire

A correct `pick.json` never reaches a rejection branch, so a green fixture exercises almost
none of the validator. This harness mutates the gold pick one defect at a time and records
what the compiler says.

```
python3 .../inject.py --list          # what each mutation breaks
python3 .../inject.py                 # check against evals/expectations.json
python3 .../inject.py --record        # re-record, after a deliberate change
```

Each mutation declares whether it is supposed to be **caught**. One is not:
`role_declares_font` is *waived* — invariants §2 ("a role style never names a typeface") is
enforced by dropping the property, not by rejecting the map, so `MAP OK` is the right answer
and the assertion is that the font never reaches the map. Scoring that as a miss would push
someone to "fix" a rule that works.

Beyond caught/waived, every mutation's **verdict line and rejection reasons** are compared
against `evals/expectations.json`. That is what makes this useful during a refactor: not
merely "still rejected", but "rejected for the same reason, in the same words".

> A weak mutation reads exactly like a missing check. Two of the first ten were scored MISSED
> and both were the mutation's fault — one dropped the `skipped` entry of a cluster whose text
> is entirely inside table cells (`real=0`, so no reason is owed). Check the cluster's `real`
> column before believing a MISS.

Current state: **19 CAUGHT, 1 WAIVED, 0 MISSED** across 20 mutations.

### `build` — the delivery verdicts still hold

Each fixture is built from its real corpus with its committed map, and the result is compared
against `evals/build-baseline.json` — gate verdict, tally, and the names of any failing gates.

`no_style` is recorded as **`GATE REJECT`**, and that is not a bug waiting to be fixed.
`no_style_noidung.md` numbers two equations with `\tag{1}` / `\tag{2}`; officecli's formula
parser does not know that macro, and `build_docx.py` strips only TeX that is purely cosmetic,
so anything that might *mean* something reaches the literal-LaTeX gate rather than being
deleted in silence. An equation number means something. Requiring three green builds would
leave only two ways out and both are worse than the failure: add `\tag` to the cosmetic list
and throw the numbers away, or widen the gate and stop having one.

So the baseline records the verdict rather than demanding a verdict. A *new* failure still
fails the stage, and the day `\tag` gets real support, this baseline is what notices.

```
run_evals.py --stage build --record-build     # rewrite it, after reading the diff it prints
```

### `units` — the three failures no gate could see

`test_units.py` runs in seconds with no officecli and no fixtures. Three groups, and what they
have in common is that every one produced a well-formed, confidently-reported, wrong answer:

1. the newline a `<w:br/>` puts inside a quoted TSV field, which took a template's title out of
   every cluster while the map stayed "complete" with respect to the clusters it was shown;
2. the missing tie-break that made `cluster_texts()[n]` not necessarily cluster #n;
3. **capability prose that outlived the runtime it describes.**

The third is the one with no precedent. When the writer gained OMML on 2026-08-16, the claim
"officecli cannot write formulas" was live in five documents — six, counting `grade.py` — and
stayed wrong for a day. Invariants §5 asks "which gate would see it?", and for prose the answer
was none: every gate kept passing, because no predicate ever read the sentences.

So this group reads them. Three rules over the live surfaces (`.claude/agents/*.md`,
`.claude/skills/*/SKILL.md`, `references/*.md`, `scripts/*.py`, and this directory's scripts):

| Rule | What it forbids |
|---|---|
| a stale negative claim must sit within 6 lines of something retracting it | the claim surviving as if current |
| the six surfaces that own the claim must state the current capability | fixing by deletion, leaving the ability undocumented |
| the three prose surfaces must name the `\tag` limitation | a capability stated unbounded |

Globs, not a hand-listed set, so a new file under `.claude/` is covered the day it is written.
`skill-snapshot/` and the `iteration-*/` run logs are deliberately outside: they are *data
about a past state*, and editing them to agree with today's runtime would falsify the record of
what the model was actually shown.

Every group exercises its own detector against a known-broken input first — the tie-break check
reads source rather than behaviour (`compile_map.py` exits at import time), and the prose check
is a regex over English, so both would otherwise pass by silently matching nothing. Verified by
injection 2026-08-17: appending one bare stale sentence to `docx.md` fails the run and names the
file and line.

## The A/B evals

`evals/evals.json` describes three cold-start tasks for the `skill-creator` A/B harness, each
run twice: once with the skill available, once without. `scripts/grade.py` scores a run against
assertions that are commands and counts, never judgements, so both arms are graded identically.

Recorded runs live in `iteration-1/` and `iteration-2/`, each arm holding its `run_log.md`,
`grading.json`, `timing.json` and the artifacts it produced. Those cannot be replayed — a live
model run is not a function of the repo — which is why they are tracked rather than ignored.

`skill-snapshot/` is the version of the two skills those iterations were run against. Compare
it with `.claude/skills/` to see what changed since.

## After you edit `compile_map.py` — re-stamp the fixture maps

```
python3 experiments/skill-eval/scripts/recompile_maps.py            # what is stale
python3 experiments/skill-eval/scripts/recompile_maps.py --write     # re-stamp
```

The compiler writes its own sha256 into every map as `tool_sha`, and the build **rejects** a
map whose `tool_sha` is not the installed compiler's. That is what makes a retyped compiler
detectable rather than merely discouraged — and the price is that *any* edit to
`compile_map.py`, down to a comment, invalidates all three committed maps at once. Forgetting
this does not fail at the moment of the edit; it fails later, in someone's build, as
`GATE REJECT` on a map nobody touched.

`--write` **refuses** when the map body changed. A stamp-only change is exactly the case where
re-stamping blind would bury the one fact worth knowing, so you have to look at the difference
and pass `--allow-body-change` to say the new map is the intended one.

## Regenerating a fixture's evidence ledger

```
python3 experiments/skill-eval/scripts/build_ledger.py --tpl experiments/templates/foo.docx --work /tmp/foo
```

A driver over the skill's own `survey.py` — it does not reimplement a single measurement. It
used to, and that is why it could not have caught the newline-inside-a-TSV-record bug fixed on
2026-08-17: it wrote the same broken TSV by hand.

Step 5 (`pick.json`) is editorial and is never generated here. The gold picks live beside their
templates as `experiments/templates/<stem>.pick.json`.
