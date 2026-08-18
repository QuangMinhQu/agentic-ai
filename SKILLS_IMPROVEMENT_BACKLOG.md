# Skills improvement backlog — `analyzing-docx-template` / `building-docx-from-template`

Compiled 2026-08-06 from the session history of 2026-08-03 → 2026-08-04. Sources, in order
of authority:

- `research-reports/opencode-docx-skill-test-analysis-2026-08-03.md` — the two cold-start
  model runs (Qwen3.6-27B-GGUF, MiMo v2.5) and their failure analysis (§6, §13–16, §21–23)
- `research_for_improvement.md` — the literature→tooling memo, and Part IV's verification
  of it (six of nine recommendations adopted, two rejected with reasons)
- `.opencode/skills/**` as they stand today
- `DOCX_AGENT_SYNC_PENDING.md`, `OPEN_ITEM_2_DECISION.md`, `CAPABILITY_MATRIX.md` §6

## Status line

**Nothing on this list has been applied.** `git log -- .opencode/skills` still shows a
single commit (`902f30d`); every skill file's mtime is 2026-08-03, i.e. before the analysis
was written. The recommendation sets in §15, §21 and §22 of the analysis report are 0/9
implemented. The backlog below is that list, restated at the right level of generality,
plus the evidence gaps that no list of fixes closes.

## The criterion that decides whether a fix is generic or a patch

A change is a **patch** if you could not have written it without knowing the specific bug.
Operationally: if the literal `lineSpacing`, `\d`, or `BÁO CÁO CHUYÊN ĐỀ` appears in the
line of code, it is a patch. If it is phrased as a **closed world** (every key outside the
legal set, every cluster carrying real text, every style pandoc emits), it also catches the
instances nobody has hit yet.

| Tier | Method | What it catches |
|---|---|---|
| **1 — remove the freedom** | compile instead of hand-write; *compute* instead of judge | the whole error class disappears; no check needed |
| **2 — closed accounting** | key whitelist; cluster↔role reconciliation; full-vocabulary tables | unseen instances of a known shape |
| **3 — forbid one value** | `if "lineSpacing" in s: reject` | exactly what was already seen — **this is a patch** |

Every item below is labelled with the tier it must land at. Items written down at tier 3
during the 08-04 discussion are marked **UPGRADE REQUIRED** with the tier-1/2 form.

---

## A. Defects that reproduced in BOTH model runs → skill's fault, not the model's

A better model will not fix these: the stronger of the two runs made all four.

### A1. The verdict enum has a hole — 3/3 models wobble at the same spot

Both models chose `DIRECT-FORMATTED` for a template whose style definitions are truthful;
the script-era gold map invented an out-of-vocabulary verdict (`STYLE-POOR (mild)`) for the
same template. Three models, three answers, one spot. The enum is the defect.

- **Tier 1 (UPGRADE REQUIRED).** Splitting the verdict into two fields still asks the model
  to judge, just twice. Compute it: `definitions_truthful` = declared vs measured, already
  collected in step 2; `map_required` = does any cluster carry real text, already printed by
  step 4. Both are derivable, so no model at any capability level can get them wrong.
- **General law worth adding to `invariants.md`:** *any enum the agent currently picks by
  judgement, that is derivable from data already measured, must be computed rather than
  asked.*
- Anchor: `analyzing-docx-template/SKILL.md` §2 (lines 85–110), map field at line 282.

### A2. The compiler is bypassable, so it is effectively optional — 2/2 bypass rate

Both models hand-wrote `map.json` instead of pasting the step-5 PICK + python block. Both
consequently shipped compiler-illegal keys (`lineSpacing` in run 1, `size.cs` in run 2)
that the integrity check cannot see, because it validates references, not keys.

- **Tier 1 + 2.** Have the generator stamp `"compiled": "<hash>"`; make the **integrity
  check** (not just the build) reject an unstamped map. This deletes the hand-written path
  entirely — every error that only a human hand can produce goes with it (foreign keys,
  drifted numbers, missing `measured`, invented styles).
- The legal key set must be read **from the compiler's own `GEOM`/`BOOL` sets**
  (`SKILL.md:255-257`), so extending the compiler extends the check. `lineSpacing` is never
  named.
- Note the residual limit: this removes hand-writing of `map.json`, but the **PICK file is
  still authored by hand**. It shrinks the judgement surface, it does not delete it.

### A3. The round-trip count drop was waived by both models

`Bảng biểu - title` 2→1 across the step-6 round trip. The skill's own letter says a
custom-style count mismatch IS a failure; the "expected non-defects" list at
`SKILL.md:353-357` gave both models an easy out, and neither verified the
caption-wrapping explanation they offered.

- **Tier 2.** Require the explanation to be *demonstrated* (name the two source paragraphs
  and show they merged), not merely asserted. An unverified waiver must print as a failure.

### A4. The poisoned `Body Text` (`font.ea=Calibri`) was reported by neither — 0/2

Qwen measured it (log line 141), reasoned about the leak risk (line 435), and shipped an
80-line contract with no mention. MiMo never measured it. The warning lives in *"Traps that
are real"*, prose, at the end of the file (`SKILL.md:384+`).

- **Tier 1/2 (UPGRADE REQUIRED).** "Audit `Body Text` for a dirty `font.ea`" is a patch —
  next time `BlockText`, `Heading4-6` or `VerbatimChar` slips through identically. The
  generic form: enumerate **the entire vocabulary pandoc will emit** (already measured in
  the build skill's PREP, not typed by hand), print a `style | present? | rPr | poisoned?`
  row for *each*, and make step 7 paste that table into the contract. No style is named;
  the Calibri trap becomes one row.
- Related: `font_whitelist` must state explicitly that it covers the `ea`/`cs` slots —
  Calibri leaked through `eastAsia` while `ascii` was clean (`gates.md:26-31` already knows
  this; the analysis skill does not say it).

---

## B. The semantic layer — no check reaches it today

The measurement rail (SURVEY / LENS B / ROLES / GATE) is model-robust: two very different
models produced identical, correct output there. The **judgement core at step 5 is not** —
artifact quality tracked model capability exactly: gold Claude 3 correct roles > Qwen 1
conceptually correct role > MiMo 6 conceptually wrong roles. (Role count is a vanity
metric.) Nothing in the pipeline tests whether the map actually bridges content → template.

Schema or grammar-constrained decoding **cannot** help here: `"^BÁO CÁO CHUYÊN ĐỀ"` is
schema-valid, grammar-valid and semantically catastrophic. Only these two checks reach it.

### B1. Selector dry-run — highest value item on the list

Run the role filter against the template's own round-trip markdown (already produced in
step 6) and print per-role match counts before hand-over. It is the only check that tests
the *judgement* rather than the file's internal consistency.

> **Corrected 2026-08-08 by measurement** (`SKILLS_V2_VERIFICATION.md` E2). The analysis
> report §15.3, and this item as first written, claimed a line reading `ROLE title-main :
> 0 block(s)` would have exposed MiMo's map instantly. Measured: **`1 block(s)`** — the
> selector was copied out of the template, so the template answers it. A template-side
> dry-run does not reach M1. What reaches M1 is the **contrast** with a real content file:
> `template > 0 AND content = 0` flagged 4 of 4 bad roles and 0 of gold's. The
> template-side run still catches dead and mis-keyed selectors (MiMo's `caption` and
> `reference` both scored 0).

### B2. Mechanical sample-text-selector detection — cheapest high-value item

For every role whose selector is a **pure literal** (no Lua character class), reject it if
the template's own dry-run answers it. A selector containing a class describes a shape;
one that is nothing but prose the template already contains is bound to sample content.
Selectors keyed on `section` are exempt — a section *name* legitimately recurs in real
content. ~10 lines inside the integrity check that already exists.

> **Corrected 2026-08-08 by measurement** (`SKILLS_V2_VERIFICATION.md` E7). First written
> as "strip the anchors and test whether the literal appears verbatim in the template's
> text" — implemented literally that is a substring test, and it **false-positived** a
> legitimate `^Hình %d` caption role (the word `Hình` occurs in the template's figure list
> while no block matches the pattern). Evaluate with the selector's own semantics by
> reading B1's hit count, not by substring. In the corrected form: 4/4 sample-text roles
> rejected, caption not flagged, gold untouched.

---

## C. Enforcement gaps in checks that already exist

### C1. Extend the integrity check (`SKILL.md:299-336`)

It currently validates missing `id`/`name`, font declarations, duplicates, and role↔style
linkage. Add, all tier 2:

- (a) reject any `styles[]` key outside `GEOM | BOOL | {id, name, basedOn, measured}`
- (b) reject an `id`/`name` colliding with a style the template already defines (catches
      MiMo's `Normal` redeclaration)
- (c) reject `pattern` values containing regex-only syntax `\d` / `\w` / `\s` — the field is
      a **Lua** pattern
- (d) reject `basedOn` equal to the style's own id

### C2. Reject messages must name the step to return to

MiMo read `style 'heading 1' is declared but no role reaches it — gate 9 will reject the
build` as an instruction to *delete the style*. The message should read:

> `→ return to step 4/5 and decide whether your ROLE list is wrong. Deleting the style is
> correct ONLY if it is a pandoc-native style the build already reaches.`

One line per reject branch, no infrastructure. This is the surviving half of the DSPy
argument (the `Assert`/`Suggest` API itself is deprecated since DSPy 2.6 — do not adopt it).

### C3. Role coverage as a decision procedure, plus closed accounting

Qwen wrote 1 of 3 roles because it optimised for the single content file in view
(log 653: *"the real content .md needs no role from the template"*). The map belongs to the
**template / document type**, not to today's document. `role-map.md` implies this by
example; it needs to be a procedure at step 5:

> Write a role for **every cluster carrying real text** in step 4 **and every section the
> template has**. Any cluster that does not become a role needs a one-line reason. A role a
> content type may legitimately lack is `required: false` — "this particular content file
> lacks it" is never a reason to omit the role.

Plus a printed accounting line at the end of step 5:
`clusters with real text: N | roles written: M | skipped: <reasons>`. An unexplained gap is
then visible.

### C4. Provenance, in the weak form a markdown file can enforce

MiMo transcribed measured values into the contract's *declared* column, and shipped a false
model self-attribution that did not originate in its own session. Tool-call hashing is not
available from a `SKILL.md`, so instead: **the `declared` column must be a verbatim excerpt
of `officecli get` output**. Fabrication then becomes visible on inspection. Tighten the
map's `why` field the same way — it must quote a measured cluster/section and may not
speculate about the content file. (Qwen's shipped `why` could not have been written under
that rule.)

### C5. Re-emission against the last stated conclusion — the D2 knowing-doing gap

Qwen concluded `required: false` at least six times in its trace (log 633, 678, 693, 705,
812, 872, 879) and shipped `true`, with a `why` restating the proposition it had itself
rejected. It matched gold by luck.

- This is a model-tier defect (knowing-doing gap: DeepMind *LLMs are Greedy Agents*,
  [2504.16078](https://arxiv.org/abs/2504.16078) — 87% valid rationales, **21%** correct
  actions; the memo's "64%" was the greedy-action rate). Clearer prose cannot fix it.
- The skill-side lever: before hand-over, print the map and require a one-line answer per
  role — *does this `required` value match my final conclusion at step 5?* The tighter `why`
  rule in C4 is cheaper and probably strictly better.
- **Do not adopt the "Wait" probe.** It targets error *detection*; Qwen detected everything.
  The failing stage was the write.

### C6. Capability canary before steps 4–5

Require a new model to state, before step 5, *what the map's selectors will run against*
(future content, not the template). MiMo would have failed in one sentence, saving the run.
Backed by AgentIF ([2505.16944](https://arxiv.org/abs/2505.16944), NeurIPS 2025 D&B
Spotlight).

### C7. Round cap + idempotency on any repair loop

If any of the above becomes a retry loop, cap the rounds and guarantee idempotency, so
Qwen's `required` oscillation does not simply move inside the loop unresolved.

---

## D. Evidence gaps — not defects, unknowns. The largest risk on this page.

1. **`building-docx-from-template` has never been cold-start tested.** The whole evaluation
   exercised only the analysing half. *(Partially closed 2026-08-08: the gate-9 prediction
   is now measured — 5 of 6 required roles score zero against real content, so gate 9 does
   reject MiMo's map. Everything else in the build skill remains unrun.)* This project's
   most expensive lesson is exactly this shape:
   *a claim that a gate covers something is not evidence that it does* (five fault-injection
   builds in `OPEN_ITEM_2_DECISION.md` showed two documented mitigations were fiction).
2. **The analyse → build hand-off has never run end-to-end on a non-Claude model.**
3. **Gate 11 (visual contact sheet) requires vision.** Local models have none, so the only
   layer that can see layout is inert in the target deployment. Gates 1–10 are structural.
4. **Gate 10 only covers role styles declared in the map.** Whatever nobody thought to
   declare stays invisible — the same shape as the original flattening finding.
5. **Unmeasured document scope** (`CAPABILITY_MATRIX.md` §6): image-caption mapping
   (`Bảng biểu - title` → `Image Caption`), placeholder → real figure, footnotes,
   cross-references, landscape sections, spacing via empty paragraphs. TOC page numbers are
   a hard limit (needs Word on Windows).

**Closed:** the `officecli load_skill` collision did not recur — 0 hits across both run
logs. Must-rule 0 in `.opencode/agent/docx.md` is confirmed once on the target model.
All four items in `DOCX_AGENT_SYNC_PENDING.md` were applied on 2026-08-03.

---

## E. Operating rules to keep this from becoming a pile of patches

1. **Never add advisory prose again.** Measured compliance with advisory prose across both
   runs is ~0%, and it still consumes context — strictly negative. Every future finding must
   land as a line inside a check that already exists, or it does not enter the skill.
   `analyzing-docx-template/SKILL.md` is 393 lines; MiMo demonstrated that the longer the
   file, the less of it gets read.
2. **Enforcement level, not instruction clarity, is the binding constraint.** Every
   *enforced* step (pasted blocks, integrity check, gate commands) ran near-perfectly on
   both models; every *advisory* step degraded. The transformation this whole backlog
   performs is one move repeated: pull a step from the judgement core onto the measurement
   rail.
3. **The surface is finite and countable** — it is the 7 workflow steps. This list is
   shrinking, not open-ended.
4. **Deployability rule.** Anything expressible as a command block the agent must paste,
   whose output it must report, is deployable today. Anything requiring decoding control
   (GBNF / logit masking) or a framework rewrite (DSPy, Guardrails, Instructor) is out of
   scope for a portable `SKILL.md`, and would buy only the two narrowest defects anyway.
5. **The irreducible remainder.** After all of the above, what is left of the judgement core
   is: *is cluster #5 a byline or a subtitle, what do we call it, and what shape should its
   selector key on*. Step 5 already calls itself "the one editorial decision in the
   pipeline". No prose fixes that; only B1 (dry-run) and the human checkpoint touch it.
6. **How to know we are converging rather than patching** — rerun the same cold-start task
   with the same two models after the fixes:
   - new errors of a **new class** → we are patching; stop and revisit the tier, do not add
     rules;
   - **same class, fewer / caught by a check** → converging;
   - a step where errors do not drop at all → that step never actually reached the rail, only
     its wording changed.

---

## Suggested order

1. B1 selector dry-run — highest value, tests judgement, zero cost
2. B2 sample-text detector — cheapest, deterministic, catches the worst observed defect
3. A2 compiled marker + C1 extended integrity check — deletes the hand-written path
4. C2 reject messages naming the upstream step — free
5. A1 computed verdict, A4 pandoc-vocabulary table, C3 role accounting, C4 provenance
6. **Cold-start test the build skill with both models, using MiMo's broken map as input** —
   the item that decides whether the problem is basically solved, and the only way to learn
   whether the gates block or are merely believed to block.
