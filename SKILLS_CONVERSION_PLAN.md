# Converting the DOCX pipeline into skills — evidence, plan, and the parts that should not convert

*2026-08-03. Written against the user's knowledge-vs-code proposal (`convert_pipeline_to_skills.md`, since deleted), the four
prior research passes in `research-reports/`, and a fresh measurement of the vendor and
community skill corpora taken today. Every ecosystem number below was produced by a
command run on this machine; every quote was pulled from the raw file, not from a search
summary. Companion files: `SKILLS_CONVERSION_REPORT.md` (what was actually done),
`DOCX_BRIDGE_DESIGN.md` (why), `SKILL_RESEARCH_FINDINGS.md` (the 2026-07-30 pass).*

---

## 1. The proposal has six separable claims. They do not stand or fall together.

The source doc bundles them, which makes it an all-or-nothing decision. Separated, each
can be judged on its own evidence:

| # | Claim | Verdict |
|---|---|---|
| **P1** | Split knowledge out of code into `references/` | **ADOPT, narrowed** — for knowledge that generalizes past one implementation |
| **P2** | One `.md` spec per script (`probe_template.md` ↔ `probe_template.py`) | **REJECT** — no prior art in 32 vendor/community skills measured; doubles the drift surface for knowledge that is already prose inside the file |
| **P3** | `references/invariants.md` — the philosophy of the pipeline | **ADOPT — the best idea in the proposal**, and the one thing genuinely missing today |
| **P4** | `architecture.md` as a knowledge graph of the phases | **ADOPT, small** — one page, in `SKILL.md` or one reference, not a graph of ten files |
| **P5** | Delete the scripts; the LLM orchestrates the tools directly | **REJECT for this pipeline**, on measurement (§5), not on principle |
| **P6** | Skill = Knowledge + Reasoning + Tools, not Knowledge + Scripts | **REJECT as a universal** — it is one of *two* legitimate skill shapes, and this pipeline is squarely the other one |

The rest of this document is the evidence for those verdicts and the migration plan that
follows from them.

---

## 2. What the ecosystem actually does — measured today, 2026-08-03

### 2.1 Anthropic's own 18 skills (`anthropics/skills`, `main`, via the GitHub trees API)

| Structure | Count | Which |
|---|---|---|
| `SKILL.md` only | 3 | `brand-guidelines`, `frontend-design`, `doc-coauthoring` |
| `SKILL.md` + `scripts/` | 5 | **`docx` (59 files)**, `pptx` (54), `xlsx` (51), `web-artifacts-builder`, `webapp-testing` |
| + assets/templates/fonts/examples | 6 | `algorithmic-art`, `canvas-design` (81 fonts), `theme-factory`, `internal-comms`, `slack-gif-creator`, `claude-api` |
| **has a `references/` directory** | **1** | `skill-creator` — and it holds exactly one file, `schemas.md` |
| reference material at the skill root instead | 2 | `pdf` (`reference.md`, `forms.md`), `mcp-builder` (`reference/`, 4 files) |

**One skill in eighteen has `references/`.** The three Office skills — the closest
possible analogue to our problem — have **no knowledge files at all**: a short `SKILL.md`
and a large `scripts/`.

### 2.2 The vendor exemplar for our exact domain

`skills/docx/SKILL.md` is **91 lines** and ships **59 script files**. Its shape:

1. a task-selection table (`Create` / `Edit` / `Read` → three different approaches),
2. a bullet list of *measured footguns* — "Table shading: use `ShadingType.CLEAR`, never
   `SOLID` (renders black)", "**Never use `\n`** — use separate `Paragraph` elements",
   "`PageBreak` must be inside a `Paragraph`",
3. a mandatory **verify-the-output** loop: convert to PDF, rasterise, *read the images*,
4. dependencies.

That is, almost line for line, the shape our two `SKILL.md` files already have (134 and
150 lines: routing table, measured traps, gate table, mandatory contact-sheet read). **We
are not far from the vendor pattern; we are already in it.**

### 2.3 `obra/superpowers` — the most influential community system

14 skills. 6 single-file. `references/` appears in **one** skill (4 harness-tool files).
The 19 sibling `.md` files are *techniques and sub-agent prompts*
(`root-cause-tracing.md`, `defense-in-depth.md`, `code-reviewer.md`), never documentation
*of* a script. The nearest thing to a doc/code pair is
`condition-based-waiting.md` + `condition-based-waiting-example.ts` — and the `.ts` is an
**example the reader copies**, not an implementation the agent runs.

**Across 32 skills from the two most-studied libraries in the ecosystem, the "one markdown
per script" pattern occurs zero times.** That is the whole basis for the P2 verdict.
Novelty is not disqualifying — this is a research project, and a genuinely new pattern is
a legitimate output — but it has to be justified by its own measured benefit, not adopted
because it is how skills are done. It is not.

### 2.4 What the spec says, verbatim

From [agentskills.io/specification](https://agentskills.io/specification.md):

> `scripts/` — Contains executable code that agents can run.
> `references/` — Contains additional documentation that agents can read when needed…
> Keep individual reference files focused. Agents load these on demand, so smaller files
> mean less use of context.
> Keep your main `SKILL.md` under 500 lines. Move detailed reference material to separate
> files.
> Keep file references one level deep from `SKILL.md`. **Avoid deeply nested reference
> chains.**

The last line is a direct constraint on P4's knowledge-graph idea: a graph of ten
cross-linked reference files *is* a nested reference chain. The spec's own layout for
multi-file references is flat and **variant-shaped**, from `skill-creator`:

```
cloud-deploy/
├── SKILL.md (workflow + selection)
└── references/
    ├── aws.md
    ├── gcp.md
    └── azure.md          ← "Claude reads only the relevant reference file"
```

References earn their place when the agent reads **one of N** and skips the rest. Ten
files that all describe one linear pipeline do not have that property — the agent needs
all of them or none.

### 2.5 The vendor's own criterion for bundling a script

From [`skill-creator/SKILL.md` line 304](https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md), verbatim:

> **Look for repeated work across test cases.** Read the transcripts from the test runs and
> notice if the subagents all independently wrote similar helper scripts or took the same
> multi-step approach to something. If all 3 test cases resulted in the subagent writing a
> `create_docx.py` or a `build_chart.py`, that's a strong signal the skill should bundle
> that script. Write it once, put it in `scripts/`, and tell the skill to use it. This
> saves every future invocation from reinventing the wheel.

The criterion is **empirical repetition**, not "is this orchestration or computation".
Applied here it is decisive in one direction: our scripts exist *because* the same work
was done by hand across three templates and kept coming out differently. That is the
signal, already observed, that the vendor says means "bundle it".

And line 302, which the proposal is right about and which we should adopt:

> If you find yourself writing ALWAYS or NEVER in all caps, or using super rigid
> structures, that's a yellow flag — if possible, reframe and explain the reasoning so
> that the model understands why the thing you're asking for is important.

Our `agent/docx.md` currently has five imperative must-rules, repeated top and bottom, in
bold. By this guidance that block should carry its *why* — which it partly does ("never
build with `officecli --type equation` — it was measured to fail 3 of 6 real formulas").
The ones without a why are the ones to fix.

---

## 3. What the prior passes already established (do not re-litigate)

From `research-reports/skills-report.md` (D6) and `skills-industry-report.md` (D4), both
already measured:

* **Length**: 100–200 lines ≈ 1,000–2,000 tokens is the sweet spot for a methodology
  skill; waza warns above 2,500 tokens; the hard cap is 5,000. Claude Code preserves the
  **first ~5,000 tokens** of an invoked skill across compaction — so a 200-line body is
  entirely inside the protected zone, and anything past it is for-this-task-only.
* **Selection vs execution**: triggering reads only `name` + `description` (~77 tokens per
  skill, measured over 814 skills). A long body does not hurt triggering; a bloated
  description does.
* **Density beats volume**: SkillsBench — compact skills **+18.9pp** vs comprehensive
  documentation **+5.7pp**; and **2–3 modules per task +20.0pp** vs **4+ modules +5.2pp**.
  This is the strongest single argument against a ten-file `references/` tree: the
  proposal's own diagram has the agent reading 4+ modules for one build.
* **Bundling costs**: portability (a harness that will not execute scripts makes them
  inert) and security review burden. Both real, neither decisive here — the harness is
  ours and the scripts are ours.
* **The Help-First Rule** (from `SKILL_RESEARCH_FINDINGS.md` §2.1, the vendor
  `officecli-docx` skill): do not tabulate what a runtime oracle can answer. Point at
  `officecli help docx <element>`; help is pinned to the binary, the skill file is not.
  **This rule pre-empts about half of the reference files the proposal wants** —
  `officecli.md` and `pandoc.md` should not exist; they would be a snapshot of something
  queryable and would rot.

---

## 4. The knowledge is already written — measured in this repo today

Prose (docstrings + comments) as a share of non-blank lines:

| File | non-blank | prose lines | prose share |
|---|---|---|---|
| `font_provenance.py` | 87 | 40 | **46%** |
| `promote_roles.py` | 168 | 56 | **33%** |
| `prep_reference.py` | 345 | 106 | **31%** |
| `probe_template.py` | 182 | 26 | 14% |
| `build_and_gate_v2.sh` | 141 | 74 | **52%** |
| `build_and_gate.sh` (v1) | 122 | 45 | 37% |
| `apply_roles.lua` | 126 | 47 | 37% |
| `sup_sub.lua` | 39 | 11 | 28% |
| `ast_probe.lua` | 70 | 6 | 8% |

Two consequences:

1. **Extraction is a move, not a write.** The proposal reads as though the knowledge must
   be authored; a third of it already exists in publishable form. `prep_reference.py`'s
   module docstring is already a `prep.md`; `build_and_gate_v2.sh`'s header is already a
   changelog + rationale; `font_provenance.py`'s docstring is already the design argument
   for the gate.
2. **That is also the argument against P2.** Knowledge sitting *next to* the code it
   describes cannot drift from it — you edit the loop and the comment above it is in the
   diff. Knowledge in a sibling `.md` drifts silently, and nothing in this pipeline would
   detect it, because no gate reads markdown. Moving `font_provenance.py`'s 40 prose lines
   into `font_provenance.md` converts a file that cannot lie into two files that can
   disagree.

**The seam should therefore be: does this knowledge outlive its implementation?**
* "Never copy typography; alias instead" — outlives it. → `references/invariants.md`.
* "`markRPr.*` is excluded because it styles the pilcrow" — belongs to `promote_roles.py`
  and dies with it. → stays a comment.

---

## 5. Is the pipeline really 80–90% "Type A pure orchestration"?

The proposal's own taxonomy (A = orchestration → convertible; B = deterministic algorithm
→ keep; C = tool wrapper → delete) is good. The 80–90% estimate was a guess made without
the code. Measured against the code, per executable unit:

| Unit | What it actually does | Type | Could an agent do it with tool calls? |
|---|---|---|---|
| `probe_template.probe()` | 6 officecli/pandoc calls | A | yes |
| `probe_template.effective_by_style()` | parse hundreds of `view annotated` lines, most-common per style | B | not reliably — volume |
| `probe_template` style filter + liar detection | set logic over **680 defined styles**, numeric declared-vs-measured compare | B | no |
| `probe_template` contract emission | markdown formatting | C | yes — an LLM writes prose better |
| `promote_roles.collect()` + clustering | group ~170 paragraphs **and their runs** by exact identity of the direct-property record | **B** | no — this is a group-by over a few thousand key/value pairs |
| `prep.pandoc_style_universe()` | 2 subprocesses + zip read + regex union over three sources | A+B | partly |
| `prep.depth()` + ordered insert | order style inserts by `basedOn` chain depth so no parent dangles | **B** | no — *this is literally the proposal's own Type B example: parse XML → build graph → topological sort* |
| `prep` alias synthesis (~49 styles) | string templating × N | A | yes, but 49 decisions |
| `prep` font audit | per-style decision from measured data | A | yes |
| `prep.table_border_xml()` | find `tblBorders`, else promote first instance's `tcBorders`, synthesize `insideH` | B | no |
| `prep.Batch` | atomicity + **25× speed** (150s → 6s) | A | yes, and 25× slower, non-atomic |
| `font_provenance` | set algebra over **every run × 4 font slots**, aggregate violations by source | **B** | no — hundreds to thousands of runs |
| `apply_roles.lua` | AST transform **inside pandoc's process** | B | **physically no** |
| `sup_sub.lua` | same | B | **physically no** |
| `ast_probe.lua` | same | B | **physically no** |
| `build_and_gate*.sh` gates | 9 deterministic assertions | **D — see below** | could, *should not* |

**Three findings the estimate missed:**

1. **Three of the nine scripts are unreachable by an agent, in principle.** Lua filters run
   inside pandoc while it converts. pandoc's `custom-style` is reachable in exactly two
   ways: a filter, or `::: {custom-style="…"}` hand-written into the markdown — and that
   second option was already measured, tried, and **rejected as D1 in
   `DOCX_BRIDGE_DESIGN.md`** because it welds the content to one template. There is no
   third path. "Script biến mất" cannot happen for these.
2. **The heaviest units are group-by and set algebra over hundreds of records**, not
   branching. An agent would have to pull a multi-thousand-line JSON dump into context and
   compare property records by eye. That is the most expensive and least reliable thing an
   LLM can be asked to do, and it is precisely what `promote_roles.py` and
   `font_provenance.py` are.
3. **The gates are a fourth category the taxonomy lacks.** Call it **Type D —
   adversarial verification**: code whose entire value is that it does *not* share a brain
   with the thing it is checking. `DOCX_BUILD_AUDIT_20260731.md`'s headline finding was
   that **every structural gate passed while the template's look was flattened**. The fix
   was more independent assertions, not more reasoning. An agent that both produced the
   document and judged it has, by construction, no independent evidence — and the one
   gate that most needs independence (gate 9, "every role matched at least one block")
   exists specifically to catch a *silent* failure the same agent had no reason to suspect.

Honest recount: **orchestration is roughly 30–40% of the lines** — and it is almost
exactly the part that is already prose in the comments. That is the convertible fraction.

---

## 6. Target architecture

Keeping the vendor shape (short body + scripts) and adopting the proposal's genuinely
missing piece (invariants), with the Help-First Rule deleting half the proposed files.

```
.opencode/skills/
├── analyzing-docx-template/
│   ├── SKILL.md                     ~150 lines  workflow · traps · handover
│   └── scripts/  probe_template.py  promote_roles.py
└── building-docx-from-template/
    ├── SKILL.md                     ~180 lines  workflow · gate table · escape hatches
    ├── references/
    │   ├── invariants.md            ~60 lines   ★ NEW — the constitution
    │   ├── failure-modes.md         ~90 lines   gate → cause → fix, one entry per gate
    │   └── pandoc-officecli-gotchas.md  131 lines  EXISTS — measured bug catalogue
    └── scripts/  (unchanged, 7 files)
```

**Four reference files total, not ten.** What was cut and why:

| Proposed file | Verdict |
|---|---|
| `officecli.md`, `pandoc.md` | **Cut.** Help-First Rule — `officecli help docx <element>` is version-pinned; a copy in markdown rots |
| `architecture.md` | **Cut as a file**, kept as ~15 lines at the top of each `SKILL.md`. The pipeline is linear; a linear thing does not need a graph |
| `prep.md`, `probe_template.md`, `promote_roles.md`, `build.md`, `repair.md` | **Cut.** §4 — this knowledge is implementation-bound and already lives beside the code that can't drift from it |
| `template_contract.md`, `role_mapping.md` | **Cut as separate files**, merged into the schema section each skill already needs. The map schema belongs where the map is written |
| `gates.md` | **Renamed** `failure-modes.md` and reframed: the agent does not need to know what the gate *is* — the script prints that. It needs to know what to do when it FAILs |
| `invariants.md` | **Adopted whole.** The one file that carries knowledge no script can hold |
| `limitations.md` | **Merged** into `invariants.md`'s last section — the honest-limits block already exists in both `SKILL.md`s |

### 6.1 `invariants.md` — draft content

Each invariant gets the measured incident that justifies it. Without the incident it is
a slogan, and the vendor's own guidance (§2.5) says a rule without a *why* is a yellow
flag. Target ~8 entries, ~60 lines:

| # | Invariant | The incident that earned it |
|---|---|---|
| 1 | **The template owns typography.** Nothing in the pipeline may introduce a font, size, or spacing the template did not have | pandoc's Calibri default: Times New Roman 749 → 108 runs, Calibri 49 → **832** |
| 2 | **Alias, never copy.** A synthesized style carries `{name, basedOn}` and nothing else | copied definitions dragged in `Title` centred, `AbstractTitle` bold, `Heading4/6/8` italic — and survived every property-stripping list |
| 3 | **Scripts measure; the agent names; gates verify.** No script may guess a semantic label; no agent judgement may stay unrecorded | `promote_roles.py` can see 17 paragraphs share a hanging indent; only a reader knows that means "references" |
| 4 | **A gate never repairs.** Fix the cause; a weakened gate is a deleted gate | the audit: every gate passed on a flattened document |
| 5 | **Silence is the enemy.** Any mechanism that can fail invisibly must emit a signal a gate can read | gate 9 exists because a role matching zero blocks is otherwise indistinguishable from success |
| 6 | **pandoc writes; officecli prepares and repairs.** Never the reverse | `--type equation`: officecli leaked literal LaTeX on 6 of 6 formulas, pandoc on 0 |
| 7 | **Never hand-edit a `.docx`.** Every fix goes into PREP or REPAIR, then rebuild from scratch | otherwise the output is not reproducible from its inputs, and no gate result means anything |
| 8 | **No visual claim without having read the image.** `visual_verification: none` is an acceptable answer; a guess is not | structural gates are blind to pagination — the one limit the toolchain cannot remove |

Invariants 1, 2, 4, 5 and 8 are the ones a *new script* could break without any existing
gate noticing. That is what makes the file worth its tokens: it is the only artefact that
constrains code not yet written.

### 6.2 One skill or two?

Anthropic's `docx` skill covers create / edit / read in **one** 91-line file with a
task-selection table — precedent for merging phases. Against merging: our two phases have
genuinely different triggers and different outputs, and the analysis phase is legitimately
useful alone.

**Recommendation: keep two, and fix the chaining instead.** The chaining seam is where
this actually fails today (the agent must notice "no contract yet" and run the other skill
first), and that is a two-line fix in each `SKILL.md`, not an architecture change. Revisit
only if `invariants.md` has to be duplicated to stay one level deep in both skills — that
duplication would be the first real cost of the split.

---

## 7. Migration plan — five phases, each with an exit test

No phase lands without its test passing. The 4 content×template builds from
`DOCX_BRIDGE_DESIGN.md §5` are the fixed benchmark throughout: **9 PASS gates, ~21 s, 4
distinct font sizes, 0 dangling styles, 19 `view issues`.** Any phase that moves those
numbers has regressed something.

| Phase | Work | Exit test |
|---|---|---|
| **0 — Promote v2** | Point both `SKILL.md`s at `build_and_gate_v2.sh`; delete the stale `experiments/build_and_gate.sh`; add `promote_roles.py` to the analysis checklist (at the time it was in **no** skill file) | all 4 builds still pass; `style_format_template` still builds with 0 roles |
| **1 — `invariants.md`** | Write the 8 entries with their incidents. Link from both `SKILL.md`s with *when to read it*: "before writing or changing any script in this pipeline" | a fresh agent, given only `invariants.md` + a proposed diff that copies a style definition, rejects the diff |
| **2 — `failure-modes.md`** | Move the gate-meaning table out of `SKILL.md` and expand: per gate, the symptom, the phase to look in, the two most likely causes, and the fix that is *not* weakening the gate | inject 3 known faults (poison `BodyTextChar`; stale role id in the map; break the OMML repair) → agent reaches the right phase from the gate line alone |
| **3 — Trim the bodies** | With 1–2 landed, cut both `SKILL.md`s to ≤180 lines: routing, workflow checklist, decision points, honesty rules. Everything measured-but-situational moves to a reference | line count + a re-run of all 4 builds through the *documented* path, not the script path |
| **4 — Optional: convert the convertible** | The ~30–40% orchestration fraction (§5): the font-audit loop and the alias loop are the only serious candidates | §8's A/B benchmark — and it must **win**, not tie |

Phases 0–3 are strictly additive and carry no risk to output quality. Phase 4 is the only
one that can regress the document, which is why it is last and gated by a measurement.

---

## 8. The benchmark that settles P5 instead of arguing it

This project already owns the rarest thing in skill design: a **deterministic, measurable
outcome** (9 gates + `view issues` count + font-size palette) over **4 fixed
content×template pairs**. So the disagreement is testable, and `skill-creator` ships the
exact harness shape for it — `evals/` with baseline vs. with-skill runs, reporting
`pass_rate`, `time`, and `tokens` with mean ± stddev.

**Experiment: knowledge-only PREP vs `prep_reference.py`.**

| | Arm A (control) | Arm B (treatment) |
|---|---|---|
| PREP | `prep_reference.py` | agent reads `references/prep.md` + calls officecli directly |
| Everything else | identical | identical |
| Runs | 4 pairs × 5 repeats | 4 pairs × 5 repeats |
| Measured | gates passed, `view issues`, distinct font sizes, dangling styles, wall time, tokens, **variance across repeats** | same |

The decisive column is **variance**. Arm A's variance is zero by construction. If Arm B is
also zero across 20 runs, the proposal is right and the script is dead weight. If Arm B
scatters — a missed alias here, an unaudited character style there — then the script is
buying exactly what the source doc concedes it buys, and the concession has a number
attached instead of being a caveat at the bottom of the page.

Do this on **PREP only**. It is the fairest test (mostly Type A, the proposal's best case)
and the cheapest to reverse.

---

## 9. Risks

| Risk | Why it is real here | Mitigation |
|---|---|---|
| **Doc/code drift** | Nothing in this pipeline reads markdown, so a stale reference file is invisible forever | Keep implementation-bound knowledge in comments (§4). For the 4 reference files, add a line to `invariants.md`: a script change that contradicts a reference is an incomplete change |
| **Module overload** | SkillsBench: 4+ modules per task → +5.2pp vs +20.0pp for 2–3 | 4 reference files total, and `SKILL.md` says *when* to read each — never "read references/" |
| **Losing the audit trail** | The scripts' comments are the only record of what was measured and rejected | Extraction must **move** the prose, never summarize it. A comment that names a measurement is evidence; a paraphrase is not |
| **Reference files that rot** | `officecli.md`/`pandoc.md` would be stale the next release | Cut them; Help-First Rule |
| **Phase 4 regression going unnoticed** | An LLM-run PREP fails *quietly* — that is the pipeline's signature failure mode | Never run phase 4 without §8's variance measurement |
| **Security surface** | Snyk: 36.8% of 3,984 skills carry ≥1 security issue; malicious ones pair a payload with injection | Unchanged by this work — the scripts are ours and local — but it is why "more scripts" is not free in a skill that might ever be shared |

---

## 10. What I would do first, in order

1. **Phase 0**, today. It is pure cleanup and it removes the largest live discrepancy in
   the project: the documented path and the good path are different paths.
2. **`invariants.md`**. It is the proposal's real contribution, it costs ~60 lines, and it
   is the only artefact that constrains code that does not exist yet.
3. **`failure-modes.md`**, because the REJECT loop is where an agent currently improvises
   most.
4. **Then stop and measure** before converting any script. Phases 0–3 make the skill
   better under every reading of the evidence. Phase 4 is a bet, and this project has the
   apparatus to settle bets instead of taking them.

The one-sentence version: **the proposal's diagnosis is right — knowledge and code are
tangled — but its prescription (delete the code) treats the tangle as a code problem when
the measurement says it is a documentation problem.** Untangle by publishing the knowledge
that generalizes, and leave the deterministic core exactly where the vendor, the spec, and
this project's own audit all put it.

---

## Sources

Measured today (2026-08-03) via the GitHub trees API and raw file fetches:

- [anthropics/skills](https://github.com/anthropics/skills) — 18 skills; structure counted per skill
- [skills/docx/SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/docx/SKILL.md) — 91 lines, 59 bundled script files
- [skills/skill-creator/SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md) — 485 lines; lines 88–108 (progressive disclosure, variant-shaped references), 300–306 (explain the why; bundle on repeated work)
- [obra/superpowers](https://github.com/obra/superpowers) — 14 skills; sibling `.md` files classified
- [Agent Skills specification](https://agentskills.io/specification.md) — directory semantics, 500-line guidance, "avoid deeply nested reference chains"

Background read during this pass:
[Agent Skills spec repo](https://github.com/agentskills/agentskills) ·
[Microsoft Learn — Agent Skills](https://learn.microsoft.com/en-us/agent-framework/agents/skills) ·
[Firecrawl — Agent Skills explained](https://www.firecrawl.dev/blog/agent-skills) ·
[Atlan — Agent skill best practices](https://atlan.com/know/ai-agent/ai-agent-skills/agent-skill-best-practices/) ·
[Agentman — SKILL.md anatomy](https://agentman.ai/blog/build-your-first-agent-skill-skillmd-anatomy)

In-repo prior passes (read, not re-derived): `research-reports/skills-report.md` (D6:
length, bundling, SkillsBench, waza) · `research-reports/skills-industry-report.md` (D4:
814-skill corpus, conformance, advertise cost) · `SKILL_RESEARCH_FINDINGS.md` (Help-First
Rule, officecli equation measurement) · `DOCX_BRIDGE_DESIGN.md` · `DOCX_BUILD_AUDIT_20260731.md`
· `SKILLS_CONVERSION_REPORT.md`
