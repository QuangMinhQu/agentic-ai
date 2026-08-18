# Architecture v2 — what the two docx skills look like after the backlog is applied

Companion to `SKILLS_IMPROVEMENT_BACKLOG.md`, which says *what* to fix. This says *what the
thing becomes*: the file layout, what each file owns, what flows between them, and what is
still authored by hand.

> **STATUS 2026-08-09 — BUILT.** The analysing skill is written and runs: every block was
> extracted out of the shipped markdown and executed on the real template, in one paste,
> from a clean directory — 393-line `SKILL.md` → 314 lines plus three reference files, both
> deliverables produced, `MAP OK: 2 styles, 3 roles`, `CONTRACT OK: 11 styles`. Running it
> found three defects that neither the design nor the injections had: step 6 reassigned
> `TPL` and broke a live session; there was no way to point a role at a style the template
> already defines (the legitimate half of run 2's `List Paragraph`); and nothing rejected an
> unstamped map, because the compiler always stamps — the check belongs in the build's gate
> 10, where a bypassing map actually arrives. All three are fixed and re-tested.
>
> **STATUS 2026-08-08 — LOCKED for `analyzing-docx-template`.** Every mechanism in the
> analysing half has been either measured to work or measured to fail and corrected in
> place; `SKILLS_V2_VERIFICATION.md` is the transcript (E1–E8). Three specifications were
> refuted by that run and rewritten: B2's substring form, B1's claim to reach M1 alone, and
> the `apply_roles.lua` edit (not needed — v2 touches no script). One gap was found that
> reading could not find: the 0/0 quadrant, now an explicit WARN state.
>
> **NOT locked:** `building-docx-from-template`. It has never been cold-start tested, and
> nothing here should be read as a plan for it beyond the two edits it inherits
> (`gates.md` reject messages, `invariants.md` §10/§11).

Design is constrained by three things that are not negotiable:

- **Markdown-only deliverable.** What ships is `SKILL.md` + reference markdown. The only
  scripts are the three Lua filters, and only because they execute inside pandoc's process
  where no tool call can replace them (`invariants.md` §6). Architecture v2 adds **zero**
  new script files.
- **Enforcement, not prose** (`backlog` E1/E2). Every new rule lands inside a block the
  agent pastes and whose output it must report, or it does not enter the skill.
- **The file must not grow.** `analyzing-docx-template/SKILL.md` is 393 lines today and
  MiMo demonstrated that the longer it is, the less of it is read. v2 must add enforcement
  while the narrative file gets *shorter*.

---

## The three moves that define v2

### Move 1 — one block per step, not two

Today step 5 is two separate pasted blocks: a compiler, then an integrity check. That is
precisely what made the compiler optional — you can run the second without the first, and
2/2 models did exactly that (hand-write, then validate). In v2, **compile → stamp → validate
→ dry-run is a single program**. There is no way to obtain a valid map except by running it,
because the stamp it emits is what the validator (and gate 10) require.

This also solves a duplication problem: `GEOM`/`BOOL` currently exist in two places
(`analyzing/SKILL.md:255-257` and the build's PREP key translation). One program, one
definition.

### Move 2 — an evidence ledger on disk

Every measuring block currently prints to the terminal and the agent retypes what it saw
into the contract. That transcription step is where MiMo fabricated the `declared` column
and where Qwen dropped the Calibri finding. In v2, each block **writes a file** into
`<template>.evidence/`, and later steps read those files rather than the agent's memory of
them.

### Move 3 — the contract is generated, not authored

With the ledger in place, `TEMPLATE_CONTRACT.md` is assembled by a block from the evidence
files. The agent contributes exactly two things to it: the role names and one prose note.
Fabrication stops being *visible on inspection* (backlog C4, the weak form) and becomes
*unrepresentable* — there is no field for a number that no command produced.

This is invariants §3 (*scripts measure, the agent names, gates verify*) applied to the one
artifact that had escaped it.

---

## File tree

```
.opencode/
  agent/
    docx.md                                     CHANGED  114 → ~120
  skills/
    analyzing-docx-template/
      SKILL.md                                  CHANGED  393 → ~300   (narrative only)
      references/
        role-map.md                             CHANGED  198 → ~215
        map-compiler.md                         NEW      ~170   the step-6 block
        evidence.md                             NEW      ~110   ledger layout + contract generator
        style-vocabulary.md                     NEW      ~60    shared with the build skill
    building-docx-from-template/
      SKILL.md                                  CHANGED  302 → ~295
      references/
        invariants.md                           CHANGED  142 → ~165   (+2 invariants)
        gates.md                                CHANGED  225 → ~240   (reject messages)
        pandoc-officecli-gotchas.md              UNCHANGED  152
      scripts/
        apply_roles.lua                         UNCHANGED  137   (already prints ROLE counts)
        sup_sub.lua                             UNCHANGED   42
        ast_probe.lua                           UNCHANGED   75
```

Plus, outside the skills (test assets, not shipped):

```
experiments/
  coldstart/
    canary.md                                   NEW   the pre-flight question + answer key (C6)
    inputs/mimo-broken.map.json                 NEW   the known-bad map, as build-skill input (D1)
    expected/                                   NEW   what each check must print on it
```

And at runtime, next to the template being analysed:

```
<template>.docx
<template>.map.json           the deliverable, now stamped
<template>.evidence/          the ledger — regenerable, gitignored
```

---

## What each file owns

### `analyzing-docx-template/SKILL.md` — narrative only

Keeps the 7-step checklist, the *why* paragraphs that carry measured incidents, and one
pointer per step to the block that step runs. Loses every long heredoc: those move to
`references/map-compiler.md` and `references/evidence.md`, the same way the build skill
already keeps its gates in `references/gates.md`.

The step list changes shape in two places:

```
1 SURVEY    + the pandoc-vocabulary poison table          (A4, now a numbered sub-step)
2 VERDICT     computed, not chosen                        (A1)
3 LENS B    + the round trip, moved up from step 6        (feeds 6; A3 verified not waived)
4 ROLES       cluster the direct formatting               (unchanged)
5 PICK        the hand-authored file — the only judgement (unchanged in kind, isolated by name)
6 COMPILE     one block: compile → stamp → validate → dry-run   (A2, B1, B2, C1, C3)
7 REPORT      generate the contract from the ledger       (C4, A4)
```

Moving the round trip from 6 to 3 is what makes B1 possible: the dry-run needs
`roundtrip.md` to exist *before* the map is validated. It also removes a duplicated pandoc
invocation — old steps 3 and 6 both converted the template.

Renaming old step 5 to **PICK** matters more than it looks. It names the one hand-authored
artifact, so "paste the block whole" becomes true without exception everywhere else — the
carve-out that `DOCX_AGENT_SYNC_PENDING.md` §2b had to negotiate disappears.

### `references/map-compiler.md` — NEW, the heart of v2

One python program, pasted as one block. Inputs: `pick.json`, `paragraphs.tsv`,
`roundtrip.md`, the template's style list. Outputs: `<template>.map.json` and a verdict
line. Contains, in order:

1. **`GEOM` / `BOOL`** — declared once, for the whole pipeline.
2. **Compile.** Geometry copied from the cluster record; the agent never retypes a number.
3. **Stamp.** The map gains
   ```json
   "compiled": { "hash": "<sha256 of pick.json + paragraphs.tsv>",
                 "geom": ["size", "align", …], "bool": ["bold", "italic"],
                 "tool": "map-compiler v2", "at": "2026-08-.." }
   ```
   The key set travels **inside the artifact**, so the validator and gate 10 read the legal
   vocabulary from the map instead of each holding their own copy. Extending the compiler
   extends every check downstream, automatically, and no check ever names `lineSpacing`.
4. **Validate** (backlog C1 + A2): unstamped or hash-mismatched map → `MAP REJECT`; any
   `styles[]` key outside `compiled.geom | compiled.bool | {id,name,basedOn,measured}`;
   `id`/`name` colliding with a style the template already defines; the `basedOn` graph must
   resolve to a style that exists and contain no cycle (self-reference is the length-1 case);
   every `pattern` must be a well-formed **Lua** pattern — Lua has no backslash escapes at
   all, so *any* `\` in the field is a foreign-language import, whatever letter follows it;
   plus the existing font/duplicate/linkage checks.
5. **Sample-text detector** (B2): a `pattern` containing no Lua character class is a pure
   literal; if B1's template column answers it, the selector is bound to the template's own
   sample text → `MAP REJECT`, with the hint to key on shape or spell it as `section:`.
   `section` selectors exempt. **Read B1's hit count — do not substring-test the corpus**:
   the substring form was measured to false-positive a legitimate `^Hình %d` caption role
   (`SKILLS_V2_VERIFICATION.md` E7).
6. **Coverage accounting** (C3): `clusters with real text: N | roles written: M | skipped:
   <reason>`. Every cluster carrying real text must become a role or carry a one-line
   reason in `pick.json`; an unexplained gap prints as a failure.
7. **Reject messages name the upstream step** (C2): every reject branch ends with
   `→ return to step N and …`, plus the one branch that produced an evasion, spelled out:
   deleting a style is correct only for a pandoc-native style the build already reaches.

### The dry-run (B1) — no script changes at all

`apply_roles.lua` already prints `ROLE <id> -> <style> : N block(s)` and already exits 0 on
zero matches. **Verified 2026-08-08: the dry-run needs no `DRY_RUN` mode and no edit to any
script** — running the build's own filter to `/dev/null` is the whole implementation, so the
analysis tests the exact matcher the build will use, with no possibility of drift:

```bash
ROLE_MAP="$MAP" pandoc -f markdown -t docx \
  --lua-filter="$SK/scripts/apply_roles.lua" "$EV/roundtrip.md" -o /dev/null 2>&1 \
  | grep '^ROLE ' | tee "$EV/dryrun-template.txt"
```

**Two columns, and the contrast is the signal.** Measured (`SKILLS_V2_VERIFICATION.md`
E2/E3): a dry-run against the template alone does *not* expose a sample-text selector —
those selectors were copied out of the template, so the template answers them (MiMo's four
scored 1, 1, 2, 1, not 0, refuting the analysis report's §15.3 prediction). Run the same
filter a second time against any available content `.md`. The signature table is exact on
the real artifacts:

| template | content | meaning |
|---|---|---|
| >0 | 0 | **sample-text-bound → REJECT** (4/4 of MiMo's bad roles; 0 false positives on gold) |
| >0 | >0 | structural landmark → fine |
| 0 | >0 | structural, content-bound → fine |
| 0 | 0 | **ambiguous → WARN** (see below) |

**The 0/0 quadrant is the real hole**, and fault injection is what found it: a dead literal
(`^Trưởng`) and a legitimate shape selector (`^Chương %d`) are *indistinguishable* when the
template answers neither, and no analysis-time check can separate them. So the dry-run's
verdict is three-way, not binary, and a `WARN: unverifiable without content` must be carried
into `TEMPLATE_CONTRACT.md` as an explicit unverified claim. Caption roles live here
permanently: Word caption numbers are `SEQ` fields and round-trip to `..`, so `%d` never
matches a template's own captions.

### `references/evidence.md` — NEW, the ledger and the contract generator

Defines `<template>.evidence/`:

| File | Written by | Consumed by |
|---|---|---|
| `styles.tsv` | step 1 `officecli query style --compact` | contract, compiler (name collisions) |
| `declared/*.txt` | step 1 `officecli get /styles/<id>` verbatim | contract's `declared` column |
| `pandoc-vocab.tsv` | step 1b, `style present? rPr poisoned?` | contract, A4 |
| `measured.tsv` | step 2 `view annotated` | verdict computation |
| `verdict.json` | step 2, computed | contract, map |
| `paragraphs.tsv` | step 4 field dump (was a `mktemp`) | compiler, stamp hash |
| `clusters.txt` | step 4 | pick authoring, coverage accounting |
| `roundtrip.md` / `census.diff` | step 3 | B1, B2, A3 |
| `pick.json` | **the agent** | compiler |
| `dryrun.txt` | step 6 | contract |
| `MANIFEST.txt` | every block appends | contract footer: file, sha, command |

Then the contract generator: a block that reads the ledger and writes
`TEMPLATE_CONTRACT.md`. The `declared` column is a verbatim slice of `declared/*.txt` — a
value that no command produced cannot be expressed. The agent fills two placeholders (role
names, one prose note) and nothing else.

### Step 4's display cap — CHANGED, and it is not cosmetic

The shipped block prints the top 12 clusters. Measured on the test template: there are **14**,
and **cluster #13 carries real body text**. A cluster the agent is never shown cannot become
a role, which is the flattening finding one level up. v2 caps only clusters with *no* real
text and always prints every cluster carrying real body text — which on this template makes
the output *shorter* (7 rows, not 12). Coverage accounting (C3) then ranges over exactly the
set the agent saw.

### `references/style-vocabulary.md` — NEW, shared by both skills

The pandoc emitted-style vocabulary is currently measured in the build's PREP and typed as
prose in the analysis skill's step 1. A4's generic form needs the *measured* list on the
analysis side too. One block, two callers — the build pastes it in PREP, the analysis pastes
it in step 1b to produce `pandoc-vocab.tsv`. Neither file holds a hand-typed list, and no
style is ever named in a rule: the Calibri trap becomes one row in a generated table.
Measured source: `pandoc --print-default-data-file reference.docx` → 50 styles.

**A font slot is not the only way a font leaks.** Verified 2026-08-08: `TOC Heading` in the
test template declares no literal font at all — only `font.asciiTheme=majorHAnsi` — and the
template's theme resolves that to **Cambria**, outside its own vocabulary. So the audit must
resolve theme tokens against `officecli raw /theme` before comparing, or the leak is
invisible in every `font.*` slot. Running this check on the unmodified template found three
poisoned styles where the whole evaluation had reported none: `Body Text`, `Body Text Char`
(the mechanism `gates.md` documents for `VerbatimChar`), and `TOC Heading`.

### `references/role-map.md` — CHANGED

Gains: the `compiled` block in the schema; the selector law ("a selector keys on structural
shape; a literal that occurs verbatim in the template's own text is sample-text-bound and
will be rejected"); the coverage procedure from C3; the tightened `why` field (must quote a
measured cluster/section, may not speculate about a content file). Loses nothing.

### `invariants.md` — CHANGED, +2 rules

- **§10 — compute, do not ask.** Any enum the agent currently picks by judgement that is
  derivable from data already measured must be computed. Earned by: three models, three
  different verdicts, one spot.
- **§11 — no advisory prose.** A finding lands as a line inside an existing check or it does
  not enter a skill. Earned by: ~0% compliance on advisory prose across two runs, at full
  context cost.

Both follow the file's existing discipline — each rule carries the incident that earned it.

### `gates.md` — CHANGED

Gate 9 and gate 10 reject messages gain the `→ return to step N` line (C2). Gate 10 reads
its legal key set from `compiled.geom`/`compiled.bool` instead of its own copy. Gate
numbering and behaviour otherwise unchanged — invariants §4: a gate is added, never
weakened.

### `agent/docx.md` — CHANGED

The hand-off row gains `<template>.evidence/`; must-rule 3 ("paste the blocks verbatim")
loses its exception, because PICK is now the only hand-authored file and is named as such.
Permission list gains nothing new — the ledger writes go where `mktemp`/`cp` already do.

---

## Data flow

```
template.docx
   │
   ├─1─ officecli survey ─────────────► styles.tsv, declared/*.txt
   ├─1b─ pandoc vocabulary probe ─────► pandoc-vocab.tsv        (A4)
   ├─2─ declared vs measured ─────────► measured.tsv, verdict.json   (A1: computed)
   ├─3─ pandoc round trip ────────────► roundtrip.md, census.diff    (A3: demonstrated)
   ├─4─ cluster the direct formatting ► paragraphs.tsv, clusters.txt
   │
   └─5─ THE AGENT WRITES ─────────────► pick.json      ← the only judgement in the pipeline
           │
           └─6─ map-compiler (one block)
                  compile → stamp(hash, geom, bool)
                  validate (C1) · sample-text (B2) · coverage (C3)
                  dry-run via apply_roles.lua (B1)
                     │
                     ├──► template.map.json   (stamped; gate 10 reads its schema from here)
                     └──► dryrun.txt
           │
           └─7─ contract generator ───► TEMPLATE_CONTRACT.md  (declared column = verbatim)

                                   ↓  hand-off
                        building-docx-from-template
                        PREP 1 (aliases, font audit, borders)
                        PREP 2 (role styles compiled from map)
                        BUILD  (pandoc + sup_sub + apply_roles)
                        GATES 1-11
```

---

## What is still hand-authored after v2

Exactly two things, and this is by design — the backlog's §E5 irreducible remainder:

1. **`pick.json`** — which numbered cluster is which role, what to call it, and what shape
   its selector keys on.
2. **the contract's one prose note** — where this template keeps its look.

Everything else is compiled, computed, or generated. The judgement surface shrinks from "a
whole JSON file plus a contract" to "a list of names and selectors", and B1+B2 are the two
checks that test even that.

---

## What v2 deliberately does **not** contain

| Rejected | Why |
|---|---|
| New `.py` files | The 2026-08-03 conversion retired 1,206 lines of them; blocks pasted from markdown had near-100% compliance on both models. Reverting is not an upgrade. |
| A second matcher for the dry-run | It would drift from `apply_roles.lua`, and a dry-run that tests a different matcher tests nothing. Dry-run mode goes *inside* the filter. |
| GBNF / grammar-constrained decoding | Needs harness control of tool-call decoding, which a `SKILL.md` cannot request; buys only the two narrowest defects, which the free checks already catch. |
| DSPy `Assert`/`Suggest` | API removed in DSPy 2.6; `Refine`/`BestOfN` lack the module-targeted backtracking that was the whole reason to want it. C2 keeps the idea for free. |
| The "Wait" probe | Targets error *detection*; the observed failure was the write. |
| Any new advisory prose | invariants §11. |

---

## Genericity audit — is any of this a patch?

Scored against the backlog's own criterion: *a change is a patch if you could not have
written it without knowing the specific bug*. Operational test: does a literal from an
observed failure (`lineSpacing`, `\d`, `BÁO CÁO CHUYÊN ĐỀ`, `Body Text`, `Normal`) appear in
the rule?

| Element | Tier | Literal in the rule? | Verdict |
|---|---|---|---|
| `compiled` stamp + hash | 1 | no | Generic. Deletes the hand-written path; catches every error only a hand can make, including ones never seen |
| Legal key set read from `compiled.geom/bool` | 2 | no | Generic, and self-extending: widening the compiler widens every downstream check |
| A1 computed verdict | 1 | no | Generic. The enum stops being answerable wrongly |
| A4 pandoc-vocabulary table | 2 | no — the list is measured, not typed | Generic. The Calibri trap becomes one row, not a rule |
| A3 waiver must be demonstrated | 2 | no | Generic — applies to every count drop, not to `Bảng biểu - title` |
| B1 dry-run | 1 | no | Generic: it is a measurement, not a rule. Written without knowing any bug |
| B2 sample-text detector | 2 | no | Generic in form — **but see the hole below** |
| C1 key whitelist / collision / basedOn graph | 2 | no (after this revision) | Generic |
| C1 Lua-pattern check | 2 | **was a patch — fixed above** | `\d`/`\w`/`\s` was a blacklist of the three escapes MiMo happened to use. Restated as a closed world over the *language*: Lua has no backslash escapes, so any `\` is foreign |
| C1 `basedOn` self-reference | 2 | **was narrow — widened above** | Self-reference is a length-1 cycle. The general rule is resolvability + acyclicity |
| C3 coverage accounting | 2 | no | Generic — "every cluster with real text", never `byline`/`reference` |
| C4 generated contract | 1 | no | Generic. A value no command produced becomes unrepresentable |
| Evidence ledger | 1 | no | Generic infrastructure |
| C2 reject messages | mixed | **the message text, yes** | The *pattern* (every reject branch names its return step) is generic; the wording of each branch is written from the incident that produced it. Acceptable — it is help text, not a decision rule — but do not count it as a generic check |
| C6 canary | — | one sample | A filter for one known failure mode, not a capability test. Kept **outside** the skill for exactly this reason. Its value decays as models change; do not grow it into a rule set |

### Measured, 2026-08-08

The audit above was run, not asserted — `SKILLS_V2_VERIFICATION.md` has the transcript. On
the two shipped maps plus four never-observed injections, the **current** check returned
`MAP OK` 6 times out of 6; the v2 set rejects every one of them and passes both controls
(clean gold map, and a shape selector). Two rules in this document were refuted by that run
and are corrected in place: B2's substring formulation (false-positived a legitimate caption
role) and B1's claim to reach M1 on its own (measured 1 match, not 0). One gap was found
that reading could not have found: the 0/0 quadrant below.

### Three honest limits that genericity of *form* does not buy

1. **The hole is not where I first said it was.** I flagged the `section` exemption as the
   seam; injection found the real one: the **0/0 quadrant**, where a dead selector and a
   legitimate shape selector are provably indistinguishable at analysis time. The `section`
   exemption held on every artifact tested (MiMo's `section` role scored 13 against real
   content — it was the one selector in that map that worked). Guessing where a check leaks
   is exactly what injection replaces.
2. **Closed-world protects the dimension you closed over, not the one you did not look at.**
   Every check here validates `styles[]`, `roles[].match`, and coverage — because that is
   what two runs on **one template** produced. Nothing yet validates `roles[].as` semantics,
   list/numbering behaviour, or anything on the build side, which has never been cold-start
   tested. The check set reflects where we happened to look, not where the risk is.
3. **Tier 1 moves failure modes, it does not delete them.** A generated contract cannot hold
   a fabricated number, but it can silently omit a column and still look authoritative. The
   generator therefore needs a completeness assertion (every kept style has a row; every role
   has a dry-run count) or it trades a visible defect for an invisible one.

### The only thing that actually settles this question

Form is checkable by reading; coverage is not. This project already learned the hard way that
*a claim that a gate covers something is not evidence that it does* — five fault-injection
builds on 2026-08-03 showed two documented mitigations were fiction. So before any of these
is called generic:

> **Fault-injection matrix.** For each check, write down an instance that was **never
> observed in either run** and inject it. `size.rtl` as a foreign key (not `lineSpacing`); a
> pattern using `%d` correctly but keyed on a heading that exists only in the template; a
> `basedOn` cycle of length 3; a poisoned `VerbatimChar` (not `Body Text`); a cluster with
> real text left out of `pick.json` with no reason line. A check that only fires on the
> original incident is a patch wearing a closed-world costume.

Convergence is then read off the rerun, per backlog E6 — new errors of a *new class* mean we
are patching; same class, caught, means we are converging.

## Order of construction

Each step leaves the pipeline working; nothing below depends on anything above it being
perfect.

1. **`apply_roles.lua` dry-run mode** + the 4-line dry-run block → B1 lands standalone,
   before any restructuring.
2. **`references/map-compiler.md`** — merge the two existing blocks, add the stamp, C1, B2,
   C3, C2. This is the single largest piece of work and delivers A2, B2, C1, C2, C3 at once.
3. **`references/evidence.md`** + persist the existing `mktemp` outputs → C4, and A4's table
   gets somewhere to live.
4. **`references/style-vocabulary.md`** + step 1b → A4.
5. **Computed verdict** → A1. Cheap once `measured.tsv` and `clusters.txt` are files.
6. **`invariants.md` §10/§11, `gates.md` messages, `docx.md`** → the doctrine catches up
   with the code.
7. **Fault-injection matrix** (see the genericity audit) — inject one *never-observed*
   instance per check. Cheap, deterministic, and the only evidence that a check is generic
   rather than shaped around the incident that produced it. Runs before any model is
   involved. **Complete for the analysing half, 2026-08-08** — E1–E11 in
   `SKILLS_V2_VERIFICATION.md`: every check fires on an instance never observed in either
   run, every control passes, and three of the injections found design defects that reading
   had missed (theme-font leak, step-4 display cap, B2's substring form).
8. **Cold-start rerun** with both models, plus the build-skill run on `mimo-broken.map.json`
   → the only way to learn whether this converged or merely moved the wording (backlog D1,
   E6).
