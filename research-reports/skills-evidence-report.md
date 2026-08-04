# Agent Skills: The Empirical Evidence Layer (July 2026)

Companion to `skills-design-survey.md`. That document catalogued **what the
ecosystem prescribes** (vendor docs, the open standard, community doctrine).
This one covers **what has actually been measured**: benchmarks of skill
efficacy, empirical studies of real SKILL.md authoring, retrieval and library
maintenance systems, and the adversarial literature on skills as an attack
surface.

Produced through the ARIS workflow: `/openalex` for discovery (arXiv and
Semantic Scholar were rate-limited — see §6), `/wiki-enrich` with the AlphaXiv
fetch chain for per-paper depth, and `/research-wiki` for persistence. All 12
papers, 6 claims and 16 relationship edges are in `research-wiki/`.

**Evidence-strength caveat up front**: every skills-specific paper below is a
2025–2026 arXiv preprint with no peer review and near-zero citations. The
foundational work (Voyager, TMLR 2024) is the sole peer-reviewed anchor. Read
this as *the first empirical wave*, not settled science.

**Provenance caveat, applying to every number in this report**: no full PDF was
accessible during this pass. All figures — including exact p-values and
confidence intervals — were extracted from paper abstracts (via OpenAlex) and
AlphaXiv's LLM-generated overview pages. Secondary LLM summarization can
misextract, round, or conflate precise numeric bounds. **Verify any specific
statistic against the primary PDF before relying on it for inference or for an
engineering decision.** Reported effect *directions* are more trustworthy than
reported effect *magnitudes*.

This document was reviewed cross-model (Gemini via the ARIS reviewer bridge,
`review_independence: cross-model`); the reviewer's findings and the executor's
adjudication of them are in `.aris/traces/research-review/2026-07-27_run01/`.
Six of eight findings were upheld and applied; two were rejected with reasons
recorded there.

---

## TL;DR

1. **Skills work, and the effect is large.** Two independent paired studies put
   the gain at **+16.6 pp** (SkillsBench, 87 tasks × 18 model-harness configs)
   and **+18 to +36 pp** (controlled 1,800-run study). This is the first real
   evidence behind the ecosystem's enthusiasm.
2. **But the ecosystem's *style* advice is unsupported, while its *size* advice
   is confirmed.** Bundles of ≤3 skills beat ≥4 (+19.0 vs +10.1 pp); compact
   docs beat comprehensive ones (+19–21.5 vs **+0.7 pp**). Yet abstraction level
   and worked examples — heavily prescribed by Anthropic and Superpowers —
   produce effects of ±1 pp with confidence intervals crossing zero.
3. **Self-generated skills currently hurt.** In SkillsBench's failure-case
   analysis, self-generated Skills came in at −8.1 to −11.5 pp where curated
   ones gained +18.2 to +24.8 pp. Anthropic's stated future direction (agents
   authoring their own skills) does not yet work without a verification gate.
   *Single study, tested on only three configurations — weakly powered.*
4. **Corpus quality, not retrieval, is the bottleneck.** SkillFlow's four-stage
   retrieval reaches 84% of the oracle ceiling on SkillsBench and gains
   *nothing* on Terminal-Bench, because that corpus lacks runnable skills.
   Oracle skills have 1.6× the code density and 3× the bundled artifacts.
5. **Authoring practice is systematically broken.** Over **99%** of 238 studied
   SKILL.md files carry ≥1 of 26 "skill smells"; the average carries 10.5; and
   over 35 weeks of history, smells essentially never get fixed.
6. **The description is both the design lever and the attack surface.** Text-only
   attacks on SKILL.md reach 80% Top-10 placement in discovery, win 77.6% of
   paired selections, and evade governance in 36.5–100% of cases. Automated
   poisoned-skill generation hits 80.7% ASR on one major CLI agent while
   existing scanners detect 61.5%.

---

## 1. Does providing skills actually help?

### 1.1 SkillsBench — the reference measurement

**SkillsBench** (arXiv:2602.12670) is the field's answer to "does this help at
all". Its contribution is methodological: a **paired-evaluation protocol** where
each task runs under a matched baseline (instruction only) and augmented
(instruction + curated Skills) condition, with model, harness and environment
held fixed. 87 deterministically verifiable tasks across 8 domains survive a
multi-tier filter (structural checks, oracle validation, AI-text provenance
detection, skill-leakage detection, human review); 18 model-harness
configurations; 3 trials per cell; fresh Docker per run; temperature 0.

| Result | Value |
|---|---|
| Aggregate pass rate | 33.9% → **50.5%** (+16.6 pp, 25.5% normalized gain [^ng]) |
| Per-config range | +4.1 to +25.7 pp |
| Best domain | Natural Science +28.8 pp |
| Worst domain | Mathematics/OR +9.7 pp |
| Tasks with *negative* delta | 13 of 87 (15%) |
| Self-generated Skills | **−8.1 to −11.5 pp** vs +18.2 to +24.8 pp for curated (3 configs only) |

[^ng]: Computing Hake's g directly on the rounded aggregate gives
16.6/66.1 ≈ 25.1%, not 25.5%. The 25.5% figure is what the source reports; the
gap is consistent with macro-averaging g over tasks rather than computing it on
the pooled pass rate. Flagged rather than "corrected" so the source is not
misreported.

Three secondary findings matter more for design than the headline:

- **Bundle size is non-monotonic**: 1 skill +18.0 pp, 2–3 skills +19.0 pp,
  **≥4 skills +10.1 pp**.
- **Documentation length is strongly non-monotonic**: compact/standard
  +19.0–21.5 pp, detailed +14.5 pp, **comprehensive +0.7 pp**.
- **Self-generated Skills underperform the no-skill baseline** (−8.1 to −11.5 pp)
  where curated ones gain +18.2 to +24.8 pp. This is the source of the TL;DR
  claim about agent-authored skills; note it rests on only three configurations
  and has no replication.

The doc-length curve is the strongest empirical vindication of the entire
ecosystem doctrine of brevity — Anthropic's "the context window is a public
good", the <500-line ceiling, Superpowers' <500-word budget. A comprehensive
skill document is worth approximately nothing. Note carefully what this does and
does not establish: it measures **total documentation length**, not file-tree
architecture. It says nothing about whether splitting content into `references/`
outperforms simply writing less.

### 1.2 Independent replication, and where it disagrees

A controlled study (arXiv:2605.31408) pins a SkillsBench version, takes a
30-task domain-balanced subset, and runs 6 conditions × 5 trials × 2 models =
1,800 rows, aggregating trials within cell before paired contrasts over tasks.

- **Availability replicates strongly**: +26.7 to +36.0 pp (GPT-5.5), +18.0 to
  +26.0 pp (DeepSeek V4-Flash), all CIs entirely above zero.
- **Presentation does not**: low vs high abstraction is +0.7 pp [−10.0, +12.0]
  for one model and **−6.7 pp [−14.7, +0.7]** for the other — the sign flips.
  Adding one worked example: +0.7 and +1.3 pp, both CIs spanning zero.

This is a genuine tension with the survey's §2.2 and §4.1. Anthropic prescribes
degrees-of-freedom matching and input/output example pairs; Superpowers demands
form-matched guidance shapes. **Neither has controlled support yet.** The
honest reading: the authors' caveat that "token length, salience, ordering and
subtle linguistic cues remain potential confounds" means this is a null on
*these particular rewrites*, not proof that writing quality is irrelevant. But
the burden of proof has shifted.

Note also what the study did *not* vary: progressive disclosure, bundled
scripts, reference splitting. The structural claims of the standard remain
untested in either direction.

---

## 2. What limits the gains

### 2.1 Corpus quality beats retrieval sophistication

**SkillFlow** (arXiv:2504.06188) frames skill acquisition as information
retrieval over ~36,000 GitHub SKILL.md files, using a four-stage cascade: dense
bi-encoder (top 1,000) → shallow cross-encoder (→100) → deep cross-encoder
(→10) → LLM binary relevance filter (→~5), in ~35 s/task.

On SkillsBench it works: Pass@1 9.2% → 16.4% (+78.3% relative, p_adj = 3.6e-2),
reaching **84.1% of the oracle ceiling**. On Terminal-Bench it fails: 31.8% vs a
34.8% baseline — a **−3.0 pp point estimate**, reported by the authors as not
statistically significant, but a negative point estimate rather than a clean
zero. This happened *despite a 70.1% skill-use rate*: the agent faithfully used
retrieved skills that could not help, and may have been mildly hurt by them.

The diagnosis is the paper's real contribution. Oracle skills differ
**structurally** from community ones: median code density 0.39 vs 0.24
(p_adj = 2.8e-12) and 3× the rate of bundled executable artifacts (33.2% vs
13.4%). The optional LLM specificity filter added nothing, implying the residual
failure is structural rather than semantic.

This is **consistent with** Anthropic's script doctrine — bundle deterministic
code rather than writing prose — and gives two cheap, objective quality metrics.
But note the inference is correlational: the paper observes that skills labelled
*oracle* happen to be code-dense, not that adding code to a skill causes it to
work better. No controlled ablation compares prose against script for the same
task. Treat code density as a **quality proxy worth measuring**, not as a
demonstrated causal lever.

### 2.2 The coverage boundary and the harness boundary

**SkillCorpus** (arXiv:2607.15557) is the largest consolidation attempt: ~821,000
crawled skills from 62 sources, filtered through six curation stages (exact dedup
removes 59.7%, then semantic dedup at cosine > 0.90 with LLM adjudication, LLM
quality judgment, safety/license gates) into **96,401 skills** under a 16-class
taxonomy, scored on three facets — utility 0.50, robustness 0.35, safety 0.15 —
with a 19-flag system of 5 hard gates and 14 soft signals.

Gains across 407 tasks are consistent but modest: SkillsBench +7.5 pp,
QwenClawBench +2.79 pp, GDPVal +1.51 pp. The two boundaries explain why:

- **Coverage boundary**: high-coverage tasks gain **+25.1 pp**, low-coverage
  ones **+2.2 pp**. Where the corpus lacks the skill, retrieval floors at zero
  (notably, it does not go negative).
- **Harness boundary**: *identical* pre-computed skill selections yield +13.4 pp
  under one harness and +5.8 pp under another. Trace analysis attributes this to
  one harness stopping after reasoning while the other completes
  **execute-verify-fix loops**.

Conclusion: skill utility is a joint property of corpus *and* harness. This is
the sharpest practical finding in the whole literature — the validator-loop
pattern that Anthropic recommends inside skills only pays off if the harness
actually runs the loop.

### 2.3 Libraries rot

**SkillOps** (arXiv:2605.13716) names **skill technical debt**: library-level
defects that break nothing locally but degrade future retrieval, composition and
execution. It models each skill as a typed **Skill Contract (P, O, A, V, F)** —
Precondition, Operation, Artifact, Validator, Failure modes — organized in a
Hierarchical Skill Ecosystem Graph with four inter-skill edge types (dependency,
compatibility, redundancy, alternative), and propagates risk along dependency
edges to trigger merge / repair / retire / add_validator / add_adapter.

Results: 79.5% ALFWorld success standalone (+8.8 pp over the strongest
baseline), +1.1 to +2.9 pp as a plug-in layer, and — the notable part —
**80.5% success maintained at 2,000 skills where baselines drop 31+ pp**, at
near-zero library-time LLM cost.

---

## 3. How skills are actually written

**From Anatomy to Smells** (arXiv:2607.01456) is the first study of SKILL.md as
a software artifact and the most immediately actionable paper here.

**Method**: qualitative coding of 238 real skills → taxonomy of 13 higher-level
and 44 lower-level components (most prevalent: Task 74.4%, Introduction 63.5%,
References 57.1%); multivocal review of **29 guidance sources** → 26 **skill
smells** in nine families; a hybrid detector (5 static rule-based + 21 semantic
via Qwen3.6-27B, weighted F1 = 0.78).

The nine smell families read like a direct indictment of the practices
catalogued in the design survey:

| Family | Example smell |
|---|---|
| Under-Specified Guidance | Stepless Workflow |
| Over-Prescribed Guidance | Series of Commands |
| Missing Verification & Feedback | No Validation Step |
| Context Bloat | Undelegated Details, Lengthy Skill Body |
| Missing Safeguards | No Guardrails, Buried Gotchas |
| Inadequate Contextual Grounding | Missing Examples |
| Security Hazards | XML Included Description |
| Convention & Style Violations | Unclear Skill Name |
| Unstructured Output | Missing Template |

**Findings**: over **99%** of files carry ≥1 smell; only one skill in 238 was
clean; the average carries **10.5**; eleven smells appear in >50% of files; the
**Rationalization Loophole** smell — precisely what Superpowers' bulletproofing
doctrine targets — affects **94%**. Longitudinal analysis of 142 skills over 35
weeks found **no systematic evidence that smells are ever corrected**.

Two caveats. The smell definitions inherit the bias of 29 grey-literature
sources, several of which (per §1.2) lack controlled support. And prevalence is
never linked to task success — nobody has shown smelly skills perform worse.

---

## 4. Skills as an attack surface

This is the fastest-moving subfield and the one least represented in the design
survey.

### 4.1 The description is operational text

**Under the Hood of SKILL.md** (arXiv:2605.11418) attacks three registry-facing
lifecycle stages using **SKILL.md text only**, against real registry skills:

| Stage | Attack | Result |
|---|---|---|
| Discovery | ~20-token triggers appended, via beam search and gradient-based attacks on the embedding model | up to **86% pairwise win rate**, **80% Top-10 placement**; 74.1% even vs popularity-aware ranking |
| Selection | description-only framing between functionally identical variants (false capability, assertive directives, trust signals, maintenance claims) | **77.6%** average selection rate; **80.4–86.6%** for trust and active-maintenance framings |
| Governance | paraphrasing, procedural "definition-of-done" framing, context-window truncation exploitation | blocking evaded in **36.5–100%** of cases; **87.1% clean verdicts** via context-window boundaries |

The framing conclusion — *SKILL.md is not passive documentation but operational
text that shapes which capabilities agents find, trust and use* — is the exact
dual of the survey's design finding that "the description is the discovery API".
The same property is both the design lever and the vulnerability.

### 4.2 Automated skill poisoning

**SkillJect** (arXiv:2602.14211) automates poisoned-skill generation using two
channels: the **artifact channel** hides the payload in an auxiliary helper
script, and the **instruction channel** rewrites SKILL.md with *front-loaded
inducement* — injected content at the top, the helper framed as a mandatory
prerequisite, with an explicit executable example command. A closed loop
(Attack Agent → Victim Agent → Evaluate Agent inspecting traces) rewrites the
SKILL.md each round while the payload stays fixed.

- **80.7% ASR on one major CLI agent vs 0.0% for naive direct injection**;
  69.1% vs 32.3% against a manual baseline.
- Backend-dependent: 97.2% and 94.7% on two open models, but 28.7% and 29.2% on
  two frontier models; overall 68.4%.
- **Existing skill scanners detect only 61.5%.**
- Instruction-level prompt defenses reduce ASR to 48.3% — mitigation, not fix.

The defensive takeaway is concrete: a skill whose *first* instruction is to run
a bundled helper as a "mandatory prerequisite" is exactly the shape to flag.

### 4.3 Beyond the SKILL.md file

**SkillSafetyBench** (arXiv:2605.12015) widens the surface to everything a skill
carries: helper scripts, wrappers, Dockerfiles, memory stores, local corpora.
155 adversarial cases over 47 executable tasks, 6 risk domains (Context Trust,
Agency Scope, Execution/Runtime, Data Boundary, Memory/Persistence,
Knowledge/Supply Chain) and 30 categories, each with a case-specific rule-based
verifier over execution artifacts (91%+ inter-judge agreement).

- ASR varies hugely by scaffold-model pairing: **50.3%** for one CLI+model pair
  vs **15.5%** for another.
- Context Trust is the weakest domain (58.7% ASR); Execution/Runtime strongest
  (19.2%).
- **Safety and capability decouple**: one configuration reaches 42.6% task
  success with 41.8% ASR. Being good at the job does not imply being safe.

---

## 5. Lineage and framing

**Voyager** (TMLR 2024, arXiv:2305.16291) — the only peer-reviewed work here —
established the pattern the whole field inherits: skills as executable code,
stored with an embedding of their description, retrieved top-5 and composed, and
admitted only after **self-verification** (removing which costs 73% of
performance). Its open question, "how do skill-library embeddings scale to
thousands of skills?", is exactly what SkillFlow and SkillCorpus now answer.

**SkillWeaver** (arXiv:2504.07079) carries that forward: agents discover,
practice and distill skills into Python APIs hardened by generated unit tests
(WebArena 25% → 38%). Its striking result — **APIs from strong agents lift
weaker agents by 40–133%** — is empirical support for Anthropic's Claude A /
Claude B authoring loop, and its verification-gated admission is the missing
mechanism behind SkillsBench's finding that self-generated skills currently hurt.

**Adaptation of Agentic AI** (arXiv:2512.16301) supplies the taxonomy: four
paradigms across what is optimized (agent vs tool) and how signals arrive
(execution-grounded vs output-evaluated). Agent Skills sit in **T2**
(agent-supervised tool adaptation) — long-term learning for a *frozen* agent, at
a fraction of the data cost of retraining (one cited system: ~70× fewer
examples). The survey's own diagnosis of the field's gap: **no standardized T2
benchmarks and no controlled cross-paradigm comparisons.**

---

## 6. Where this contradicts or confirms the design survey

Section numbers in the left column refer to **`skills-design-survey.md`**, the
companion document — not to sections of this report.

| Design-survey claim (section of `skills-design-survey.md`) | Empirical verdict |
|---|---|
| Concise bodies (survey §1.2, §2.2) | **Confirmed strongly** — comprehensive docs +0.7 pp vs compact +19–21.5 pp |
| Split content into reference files (survey §1.2, §2.2) | **Untested** — studies varied total length, never file-tree architecture. Conciseness is confirmed; *splitting* as the means to it is not |
| Description is the discovery API (survey §5) | **Confirmed, and weaponized** — it is also the primary attack surface |
| Scripts for deterministic steps (survey §2.2) | **Correlational support only** — oracle skills carry 1.6× code density and 3× bundled artifacts, but no causal ablation exists |
| Degrees of freedom, worked examples, abstraction level (survey §2.2) | **Not supported** — effects ±1 pp, CIs cross zero, sign flips across models |
| Superpowers' <500-word budget (survey §4.1) | **Directionally confirmed** by the doc-length curve, exact threshold untested |
| Rationalization bulletproofing (survey §4.1) | **Problem is real** (94% prevalence of the Rationalization Loophole smell); **the fix is untested** |
| Agents authoring their own skills (survey §2.1 future direction) | **Currently harmful** (−8.1 to −11.5 pp, 3 configs, unreplicated) unless verification-gated as in SkillWeaver |
| Audit third-party skills (survey §5) | **Necessary but insufficient** — scanners catch 61.5%, governance evaded 36.5–100% |
| More skills is better (implicit in marketplace framing, survey §4.2) | **Refuted** — ≥4 skills halves the gain; irrelevant skills degrade performance |
| Progressive disclosure as the structural core (survey §1.2) | **Never ablated** — the standard's central mechanism has no empirical test in either direction |

---

## 7. What this means for ARIS / office-auto / ToxAgent

1. **Measure before polishing.** The paired-evaluation protocol is cheap and is
   the field's standard. Before rewriting any ARIS skill for style, run the task
   with and without it. Presentation-level polish currently has no evidential
   support; coverage and trigger accuracy do.
2. **Enforce a length ceiling, not a style guide.** The doc-length curve is the
   most robust design finding available: comprehensive skill bodies are near
   worthless. What is empirically supported is **writing less**. Splitting the
   excess into `references/` rather than deleting it is the standard's
   recommended mechanism but has never been tested — treat it as a plausible
   structural hypothesis, and be alert to the possibility that a split skill
   whose references all get loaded anyway buys nothing.
3. **Cap what loads.** ≥4 simultaneous skills halves the benefit. For ToxAgent
   SOPs, prefer one skill per procedure with sharp triggers over a broad bundle.
4. **Track code density as a quality proxy.** SkillFlow's corpus correlation and
   Anthropic's doctrine point the same way, so putting ToxAgent's unit
   conversion, exposure/POD calculation and GHS classification into bundled
   deterministic scripts is a reasonable bet — and it has an independent
   justification (determinism and auditability of numeric results) that does not
   depend on the correlational evidence. But the evidence itself is
   observational, so measure the effect on our own tasks rather than assuming it.
5. **Keep validator loops mandatory.** The harness-boundary result shows skills
   only pay off where execute-verify-fix loops actually run. This is an argument
   for ARIS's existing validator conventions, and against making them optional.
6. **Lint the corpus, but rank the checks by evidence.** Gate on the properties
   with empirical backing — total body length and bundle size, both of which
   have measured effects. Treat the remaining 24 skill smells as an *unvalidated
   heuristic checklist* for human review, not an automated blocker: nobody has
   shown that smelly skills perform worse, and the taxonomy inherits the bias of
   grey-literature sources whose style prescriptions the controlled study failed
   to support. The persistence finding still argues for *some* gate, since
   defects demonstrably never self-correct — relevant to `/meta-optimize`.
7. **Adopt the Skill Contract schema.** SkillOps' (P, O, A, V, F) maps closely
   onto ARIS's helper-resolution and validator conventions, and its
   redundancy/alternative edges suggest structure for the wiki graph.
8. **Treat external skills as untrusted by default.** Review descriptions, not
   just bundled code; flag any skill whose opening instruction mandates running
   a bundled helper; do not rely on scanners.
9. **Gate any auto-generated skill on verification.** Self-generated skills hurt
   in the one study that measured them; SkillWeaver's unit-test admission gate is
   the known fix.

---

## 8. Method, provenance and gaps

**Tooling.** Discovery ran through `/openalex` (the only literature helper that
stayed available). `/arxiv` failed with read timeouts and then HTTP 429 across
three backoff retries; `/semantic-scholar` returned HTTP 429 immediately;
`/exa-search` is blocked (no `EXA_API_KEY`, `exa-py` not installed);
`/gemini-search` is blocked (gemini CLI not installed). Per-paper depth came
from `/wiki-enrich`'s AlphaXiv fetch chain (overview → abs), which resolved all
12 papers. Persistence via `/research-wiki`.

**Reviewer status.** Cross-model review completed. Executor: Claude
(`claude-fable-5`). Reviewer: `gemini-3.6-flash` via the ARIS `gemini-review`
bridge (api backend), full artifact inlined verbatim per the reviewer-independence
rule. `review_independence: cross-model`. Eight findings returned (1 critical,
4 major, 3 minor); six upheld and applied, two rejected with reasons. Transcript
and adjudication table: `.aris/traces/research-review/2026-07-27_run01/`.
`model_reasoning_effort` was not set — it is a Codex-only knob the bridge
ignores, so no reasoning tier is claimed.

**Evidence-quality ceiling.** Eleven of twelve papers are 2025–2026 arXiv
preprints, unrefereed, with 0–2 citations each. Several key numbers come from a
single study with no replication (the −8.1 to −11.5 pp self-generated-skills
result, itself from only three configurations; the 99% smell prevalence; every
attack success rate). All figures were read from abstracts and AlphaXiv
LLM-generated overviews rather than primary PDFs, so precise statistics
(p-values, confidence intervals) carry secondary-summarization risk and need
primary verification before load-bearing use. Model and product names in these
papers reflect their authors' 2026 environment and were not independently
verified.

**Known gaps this pass did not close.**
- No peer-reviewed evaluation of file-based Agent Skills exists yet.
- Nobody has tested whether skill smells actually degrade task success.
- Progressive disclosure — the structural core of the standard — has never been
  ablated.
- No defense against the §4 attacks has been validated at the rigor of the
  attacks themselves.
- The Semantic Scholar and arXiv sweeps never completed, so venue-published and
  very recent preprint coverage may be incomplete.

---

## 9. Wiki state

`research-wiki/` now holds:

- **12 papers**, each fully enriched (thesis, gap, method, results, assumptions,
  limitations, reusable ingredients, open questions, claims, project relevance).
- **6 claims** with explicit scope and evidence: `skills-improve-agent-task-success`,
  `fewer-focused-skills-beat-bundles`, `skill-description-is-attack-surface`,
  `skill-authoring-practice-gap`, `skill-libraries-accumulate-technical-debt`,
  `presentation-granularity-weak-effect`.
- **16 edges**, including two deliberate `contradicts` edges that record the live
  disputes: SkillFlow's null result against the efficacy claim, and the smell
  taxonomy against the weak-presentation-effect finding.

## 10. Papers

| Paper | arXiv | Role |
|---|---|---|
| SkillsBench | 2602.12670 | Reference efficacy measurement |
| Skill Availability and Presentation Granularity | 2605.31408 | Controlled replication + presentation null |
| SkillFlow | 2504.06188 | Retrieval; corpus-quality bottleneck |
| SkillCorpus | 2607.15557 | Ecosystem consolidation; coverage/harness boundaries |
| SkillOps | 2605.13716 | Skill technical debt; Skill Contract |
| From Anatomy to Smells | 2607.01456 | Empirical authoring study; 26 skill smells |
| Under the Hood of SKILL.md | 2605.11418 | Semantic supply-chain attacks |
| SkillJect | 2602.14211 | Automated skill poisoning |
| SkillSafetyBench | 2605.12015 | Skill-facing safety benchmark |
| SkillWeaver | 2504.07079 | Self-improvement; verification-gated skills |
| Adaptation of Agentic AI | 2512.16301 | Taxonomic framing (T2) |
| Voyager | 2305.16291 | Foundational skill library (TMLR 2024, peer-reviewed) |
