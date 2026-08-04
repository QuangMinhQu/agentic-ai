# Open Item #2 — the agent-authored role-style batch: measurements, review, decision

*2026-08-03. Subject: `SKILLS_CONVERSION_REPORT.md` §7 item 2. Nothing here has been applied
to the skills yet.*

Reviewer: **GPT 5.6 Terra Thinking**, via Perplexity Pro (`manual_review`, thread
`10151f33cbdc`). `review_independence: cross-model`. Executor: Claude Opus 5.

---

## 1. The open item was wrong about its own mitigations

Quoted from the report:

> **The role-style batch is agent-authored.** … It is the one place a typo produces a
> silent geometry loss rather than an error — though gate 9 still catches a role that
> matches nothing, and the WARN on typography coverage catches a size that never landed.

Both mitigations were tested and neither holds.

**Fault injection, five full builds.** The pipeline text was extracted out of the skill
files and executed verbatim. `map.json` was never modified, so the Lua filter always asked
for the correct style name. The only variable is the error injected into PREP step 2.

| Arm | Injected | Gates 1–10 | Ground truth |
|---|---|---|---|
| control | none | GATE PASS | affiliations 8.5pt; palette `10pt:128 12pt:23 8.5pt:21 16pt:1` |
| typo | `name` = `"Tpl Afiliation"` | GATE REJECT (gate 1, duplicate styleId) | — |
| typo2 | `name` = `"Tpl Affil Line"` | GATE REJECT (gate 1, duplicate styleId) | — |
| **omit** | entry dropped entirely | **GATE PASS** | affiliations **10pt**; style exists with no size; `8.5pt:21 → 13` |
| **wrongval** | `8.5pt` written `10pt` | **GATE PASS** | style really is 10pt; affiliations 10pt |

- **Gate 9 cannot see PREP step 2 at all.** It counts blocks the Lua filter matched, which
  is unaffected by whether the style was created or what geometry it carries. All five arms
  printed `ROLE affiliation -> Tpl Affiliation : 4 block(s)`.
- **The typography WARN never fired.** It printed the identical line —
  `WARN typography coverage: template 5 distinct sizes, output 4` — in all five arms. The
  palette keeps four entries after the loss; only the counts change. It never rejects anyway.
- The two name-mismatch arms are caught **by accident**: pandoc derives a styleId from the
  name it wanted and collides with the one PREP already created. It is a duplicate-id
  error, not a check of the thing that matters.

## 2. What `officecli batch` actually does (measured)

| Input | Result |
|---|---|
| `props: {"siez": …}`, `{"sizee"}`, `{"nam"}`, `{"bolld"}`, `{"itallic"}` | fuzzy **auto-corrected** to `size`/`name`/`bold`/`italic`, and it says so |
| `props: {"indnet": …}`, `{"aling": …}` | `ERROR: UNSUPPORTED props` — beyond fuzzy range |
| `props: {"Size": "7.5pt"}` | accepted, verified to land correctly |
| `props: {"size": "banana"}` | `ERROR: Invalid font size` + `atomic: no changes were applied` |
| `props: {"measured": …}` | `ERROR: UNSUPPORTED props: measured` + atomic rollback |
| op with sibling fields `"why"`, `"measured"` | `Error: batch item[0]: unknown field(s)` |
| `map.json` (an object) to `--input` | `Error: Batch input must be a JSON array. Got: object.` |
| `batch --commands '[{"command":"get",…}]' --json` | full `format` readback; exit **0** present, **1** absent |

Two consequences. Malformed input is loud and safe — `batch` is atomic and rolls the whole
array back. And there is **no field anywhere**, sibling or inside `props`, that can carry
`why` or `measured`, which is what kills candidate A below.

## 3. The candidates, and what the review changed

**A — `analyzing-docx-template` writes `<template>.styles.json`, literally the batch array.**
Rejected. officecli's strict schema means the audit fields cannot travel with the
operations, so the artifact splits in two with a cross-file name link — the duplication A
was meant to remove, relocated. The reviewer added a second objection that is stronger:
it contradicts `invariants.md` §7, *"The output must be reproducible from `content.md` +
`template.docx` + `map.json` alone."*

**A″ — PREP step 2 compiles its batch from `map.json` inside the pasted block.** Accepted in
principle. Verified to reproduce the hand-written control exactly, with the agent typing
none of it. Same technique PREP step 1 already uses for its 83 operations.

**B — add a read-back gate.** Accepted, and expanded. The prototype caught all four
injected faults and passed the control.

The reviewer's verdict: ship **A″ + expanded B**, and *"do not ship B alone: it turns silent
corruption into rejection, which is valuable, but knowingly preserves an avoidable
manual-copy step that has already failed under controlled fault injection."*

## 4. Reviewer findings, verified before acceptance

Per the project's review contract, every factual claim was checked against this machine
before being accepted.

### ACCEPTED — `sed`/`grep` JSON parsing is not acceptable, and the prototype already has the bug

> *"It selects lines containing `"id"` and then searches that same line for `"name"` and
> `"size"`. It therefore depends on each style object remaining one line, even though the
> map schema itself demonstrates multiline objects."*

**Confirmed, and worse than described.** Fed a two-line entry — the exact shape
`role-map.md`'s own documented schema example uses — the extraction yields:

```
id=TplAffiliation   name=Tpl Affiliation    size=8.5pt    basedOn=
id=TplTitle         name=Tpl Title          size=         basedOn=
```

`basedOn` is lost on the first, `size` **and** `bold` on the second. No error is raised.
Compiling that map would produce role styles with no geometry — reintroducing the exact
silent loss the change exists to remove. This applies to A″ and to gate R alike.

### ACCEPTED WITH CORRECTION — the prescribed fix is unavailable; a different parser is

The reviewer prescribed `jq` inside the pasted block, with a fail-closed availability check,
and said: *"If `jq` cannot be treated as an available build dependency, then choose A +
expanded R instead; do not fall back to regex parsing of JSON."*

**`jq` is NOT installed on this machine.** But `python3` is — 3.13.12, conda base — and it
is **already in the docx agent's permission allowlist** (`"python3 *": allow`). It parses
the two-line map correctly, including `"bold": true` as a JSON boolean:

```
parsed OK: [('TplAffiliation', '8.5pt', None, 'Normal'), ('TplTitle', '16pt', True, 'Normal')]
```

So the reviewer's requirement — *a real parser, not regex* — is satisfiable without falling
back to A. A `python3 -c` invocation inside the pasted block is dictated build text, the
same status as the existing `awk` and `grep` blocks; it is not a script file in `scripts/`.

This retracts a claim made earlier the same day in `DOCX_AGENT_SYNC_PENDING.md` §4, that
`"python3 *": allow` was a dead permission entry. Under this design it is load-bearing.

### ACCEPTED — gate 9 has a second hole, wider than the reviewer stated

> *"gate 9 currently runs only when `ROLELOG` is nonempty. If `$MAP` exists but pandoc fails
> before creating a log, the gate can be skipped rather than rejected."*

**Confirmed, and it passes in both degenerate shapes, not just one:**

| `ROLELOG` state | gate 9 |
|---|---|
| empty (filter never ran) | *did not run at all* — `[ -s "$ROLELOG" ]` is false |
| holds a pandoc error, no `ROLE` lines | prints **`OK role map fully matched`** |
| holds a genuine `: 0 block(s)` line | `FAIL` — the one case it was built for |

So a build where the role filter never executed reports the same `OK` as a build where every
role matched. Fix: when `$MAP` is in use, a missing, empty, or `ROLE`-less log is a FAIL.

### ACCEPTED — the residual-failure list was too narrow

Wrong or omitted `bold` / `align` / `indent` / `spaceBefore` / `spaceAfter`, and a wrong
`basedOn` or `type`, are all well-formed, schema-valid, and invisible to every current gate.
The five arms only covered size, omission and name. Gate R must therefore compare **every**
declared field, and must additionally assert that no role style declares a font — that is
`invariants.md` §2 and `role-map.md`'s "Never a font", currently unenforced.

Also accepted: a map-integrity preflight (duplicate ids, duplicate names, a `roles[].style`
naming no `styles[].name`, a declared style no role reaches) belongs before PREP, using the
same real parser.

### REJECTED — the "nine versus ten" inconsistency

> *"It currently labels both 'ten assertions' and 'nine delivery gates'."*

The shipped artifacts are consistent: `gates.md:3` "Nine assertions plus a visual pass",
`SKILL.md:6` "nine delivery gates", `SKILL.md:34` "9 assertions + contact sheet". The word
*ten* appears only in the review prompt's own framing, which I wrote. No artifact edit is
warranted. (`gates.md` numbers the contact-sheet comment `# 10.` while calling it a visual
pass; that is a numbering label, not a claim about the gate count.)

## 5. Decision

Ship **A″ + expanded gate R**, both compiled and verified with `python3` rather than
`sed`/`grep`, plus the gate 9 repair. Concretely:

1. **PREP step 2 becomes a pasted block** that compiles `styles[]` into the `officecli batch`
   array with a real JSON parser. The agent authors nothing. Delete the "this part is not
   mechanical" sentence — the naming judgement happened in `analyzing-docx-template`; the
   build step only compiles it. The reviewer's reading of `invariants.md` §3 is that A″
   *respects* it, because *"manual re-transcription weakens the invariant: it creates a
   second, unreviewed semantic fork of the map."*
2. **Gate R on `$OUT`**, comparing `id`, `name`, `type`, `basedOn` and every geometry key
   present in the map, and asserting no font field on any role style. Authoritative, because
   the delivered artifact is what must be verified.
3. **The same check on `$REF` right after PREP**, as a preflight diagnostic only — it
   localises a fault to map compilation before pandoc runs.
4. **Gate 9 repair:** when `$MAP` is in use, missing / empty / `ROLE`-less log is a FAIL.
5. **Map-integrity preflight** in `analyzing-docx-template`, same parser.

## 5b. Scope approved by the project owner, 2026-08-03

All four fix packages are in scope for implementation once the skills side settles:

- [x] Gate R, expanded, on `$OUT` — all declared fields, plus the no-font assertion
- [x] The same check on `$REF` after PREP, as a preflight diagnostic
- [x] Gate 9 repair — missing / empty / `ROLE`-less log is a FAIL when `$MAP` is in use
- [x] Map-integrity preflight in `analyzing-docx-template`

The parser question below is still open, and it gates items 1, 2 and 4 (all three need to
read `map.json`). Item 3 does not depend on it.

## 6. Parser decision — SETTLED

**`python3`, chosen by the project owner on 2026-08-03**, after the stakes were laid out:
every fix package that reads `map.json` needs *some* reader; regex is measured to fail on
the documented schema; and the structural precedent is the multi-line `awk` program already
inside PREP step 1. The artifact the August conversion retired was a 391-line file in
`scripts/` that the agent never read — dictated text inside SKILL.md is a different thing.

## 7. Implemented 2026-08-03 — what shipped, and how it was verified

| File | Change |
|---|---|
| `building-docx-from-template/SKILL.md` | PREP step 2 rewritten as a pasted block that compiles `$MAP` with `python3`; refuses a map declaring a font (invariants §2); adds a presence preflight on `$REF`. Gate count 9 → 10 in the frontmatter and the phase box; `MAP` added to the gate hand-off. |
| `references/gates.md` | Gate 9 repaired (keyed on `$MAP`; a log with no `ROLE` line now FAILs). **Gate 10 added** — reads every declared role style back out of `$OUT` in one `batch --json` call and compares `name`/`type`/`basedOn`/`size`/`align`/`indent`/`spacing`/`bold`/`italic`, plus a no-font assertion. Contact sheet renumbered to 11. `MAP` added to the variable block, and to the FAIL table. |
| `references/invariants.md` | §3 gains the "stop re-deciding what already landed in the map" corollary; §5 gains the 2026-08-03 fault-injection incident and the instruction to *check* that a claimed gate actually covers what you say it does. |
| `references/pandoc-officecli-gotchas.md` | §7 gains four measured entries: the twips round-trip, the fuzzy prop matcher, the three spellings of `indent`, and why lengths must never be string-compared. |
| `analyzing-docx-template/SKILL.md` | Step 5 gains the map-integrity preflight (duplicate ids/names, role pointing at a missing style, style no role reaches, font on a role style, absent or unparseable map) and a paragraph saying the map is now executed literally. |
| `references/role-map.md` | `styles[]` documented as compiled-and-gated rather than read by a human; formatting explicitly free because the parser is real; "how to know the map is right" grown from two checks to four, with an explicit note that gate 10 cannot audit the map itself. |
| `.opencode/agent/docx.md` | All four pending items applied — see §7.1. |

### 7.1 Agent file

Must-rule **0** added for the `officecli load_skill` collision, with a matching
`"officecli load_skill*": deny` above the `officecli *` allow. The equation figure corrected
to 6 of 6. Must-rule 3 strengthened rather than carved out — since PREP step 2 is now a
pasted block, "paste the blocks whole" is true *without exception*, and the rule now says so
and adds "never hand-write an `officecli batch` array". The "Which skill" table names
`<template>.map.json` and states what a missing map costs. Dead permission entry
`bash .opencode/skills/*` removed; `python3 *` kept and annotated as load-bearing.
`"*": ask` left in place for the rest — `cp`, `mktemp` and `sed` are writes, so a blanket
allowlist for the pasted blocks' shell utilities was not obviously correct and was not made.

### 7.2 Verification — the shipped text, extracted from the files and run

The harness reads the bash fences **out of** the skill files, so it re-tests whatever those
files currently say rather than a copy.

| Arm | Injected | Result |
|---|---|---|
| control, Springer pair | none | **10 OK + contact sheet, 1 WARN → GATE PASS** |
| control, `test_format_template` (680 styles) | none | **10 OK + contact sheet, 2 WARN → GATE PASS** |
| `skipprep2` | PREP step 2 never run | GATE REJECT — gate 10, 10 mismatches (`BASEDON … actual=BodyText`, `SIZE … actual=None`, …) |
| `tamper` | `TplAffiliation` set to 10pt after PREP | GATE REJECT — gate 10, `SIZE TplAffiliation declared=8.5pt actual=10pt` |
| `nofilter` | built without `apply_roles.lua` | GATE REJECT — gate 9, `no ROLE line … apply_roles.lua did not run` (this arm **passed** before the repair) |

Map-integrity preflight, run on all three fixtures and two synthetic maps: `MAP OK` on both
real maps; `MAP ABSENT` with an explanation on `style_format_template`; `MAP REJECT` listing
all seven defects in a deliberately broken map; `MAP UNPARSEABLE` on malformed JSON.

### 7.3 One bug this work introduced and fixed

Gate 10's first version compared lengths as strings and **REJECTed a correct build** of
`test_format_template`: the map says `indent: "0.5cm"`, officecli stores twips and reads
back `14.15pt`. Fixed by converting both sides to points with a 0.1pt (two-twip) tolerance,
falling back to literal comparison when either side is unparseable. Verified that
`0.5cm ≡ 14.15pt` and `12 ≡ 12pt` and `1in ≡ 72pt` all match while `0.5cm` vs `0.9cm`,
`8.5pt` vs `10pt`, and a missing value all still mismatch. The measurement is now in the
gotchas catalogue so the next person does not rediscover it.

## 8. Round two, same day — the analysis end had the same defect

Fixing the build end raised the obvious question: the agent still transcribed the *cluster
table* into the map by hand. Same class of error, one step upstream. Two changes, both
skill-only.

**Step 4 was printing evidence nobody could read.** The "sample line for each cluster"
command passed all 83 measured properties to `--compact`, so every sample line was ~78
empty `key=` fields with the text buried inside, and `head -20` did not group samples by
cluster. The one command whose entire job was *let the agent see the text* made the text
unreadable. Rewritten to print, per numbered cluster: paragraph count · whether it lives in
table cells · the property record · **three real lines of text**. On
`style_format_template` this immediately separated four table-data clusters from four real
roles — including one red cluster that reads like template instructions and is in fact a
highlighted row of results (`XGB / 0.832105 / 0.353052`), which I had guessed wrong myself
an hour earlier.

**Step 5 now generates the map.** The agent supplies only judgement — which numbered cluster
is which role, what to call it, which blocks get it — and the geometry is copied out of the
cluster record. Style ids are derived from the style name the way Word derives them. The
full cluster record is preserved in `measured`, so what was *dropped* stays auditable:
`font.cs`, `font.ea`, `color`, `lineRule`, `lineSpacing` never reach a style, which is
invariants §2 enforced by construction rather than by remembering.

**Geometry vocabulary extended.** `hangingIndent`, `firstLineIndent` and `rightIndent` were
measured to work on a paragraph style and to read back under the same names, so the map
schema, the PREP compiler and gate 10 all carry them now. A reference list finally keeps its
hanging indent instead of silently flattening to a left margin.

### 8.1 A second false positive, found the same way as the first

Gate 10 REJECTed the first correct build of `style_format_template` on
`ALIGN TplReference declared=justify actual=both`. officecli canonicalises the alignment
enum to its OOXML spelling on write: measured `justify → both`, `start → left`,
`end → right`, with `left`/`right`/`center`/`distribute` unchanged. Fixed with an alias
table. This is the twips bug in a different type, and the general rule is now written into
the gotchas catalogue: **never compare a stored value against the word you wrote without
normalising first.**

### 8.2 Regression after both rounds

| Pair / arm | Result |
|---|---|
| Springer, control | 10 OK + contact sheet → **GATE PASS** |
| `test_format_template` (680 styles), control | 10 OK + contact sheet → **GATE PASS** |
| `style_format_template`, control — **first build this fixture ever had a map** | `ROLE title 1 · author 4 · affiliation 4 · reference 5`; 10 OK + contact sheet → **GATE PASS** |
| `tamper` / `skipprep2` | GATE REJECT — gate 10 |
| `nofilter` | GATE REJECT — gate 9 |

### 8.3 `officecli` MCP server disabled

The `load_skill` collision was closed at the source rather than by prompt. The server is
`"enabled": false` in `~/.config/opencode/opencode.jsonc` with the reason inline and backups
beside it; `codegraph` untouched. Nothing was lost — every skill block already calls
`officecli` through bash. Must-rule 0 and the `"officecli load_skill*": deny` entry stay as
a second layer, because re-enabling the server would restore the surface.

Why the prompt-only fix could never have worked: `permission.skill` is inert here. The model
never called the `skill` tool — it reached `load_skill` through bash. A rule asks a model to
avoid something; removing the server means there is nothing to avoid.

## 9. Still open

- **The `style_format_template` map is a draft that has not been reviewed by a human.** It
  builds and passes, but two of its four selectors carry judgement worth a second opinion:
  `affiliation` matches `^Khoa `, which is institution-specific, and `title` takes only the
  first level-1 header, so the paper's **English title is left as a normal heading**. Both
  are recorded in the map's `why` fields.
- **Nothing has been run through the actual OpenCode agent.** Every result here comes from
  the pipeline text executed directly. Must-rule 0 in particular is untested on
  `Qwen3.6-27B-GGUF` — though it now matters less, since disabling the MCP server removed
  the surface the rule guards.
- **Untested territory is unchanged**: text boxes, floating anchored figures, multiple
  `sectPr`, chapter-restarting numbering. Three A4 single-section Latin-script templates is
  still the whole evidence base.


Whether a `python3 -c` JSON parse inside a pasted block is within the "no code, no scripts"
constraint. It is not a file in `scripts/` and it is not agent-authored implementation — it
is dictated text like the existing `awk` blocks — but the pipeline just spent a conversion
removing Python, so the call belongs to the project owner, not to me.

If the answer is no, the fallback ordering is: (a) install `jq` and use the reviewer's
prescription verbatim; (b) candidate A + expanded gate R, accepting the §7 reproducibility
conflict and documenting it. **Regex parsing of JSON is not on the list** — it is measured to
fail on the documented schema.

## 7. Reproduction

Harness and all five build arms: `/tmp/.../scratchpad/oi2/` (`run.sh`, `gateR.sh`,
`out_{control,typo,typo2,omit,wrongval2}.docx`). The harness extracts the PREP and gate
blocks out of the skill files rather than restating them, so re-running it after any skill
edit re-tests the shipped text.
