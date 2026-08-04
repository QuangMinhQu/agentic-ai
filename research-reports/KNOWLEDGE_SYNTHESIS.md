# Agentic AI — Consolidated Knowledge Synthesis

**Date:** 2026-07-27 · **Scope:** what the three research passes in this project
collectively establish, where they agree, where they contradict each other, and
what is still unknown.

**Source documents synthesised here:**

| # | Document | What it is |
|---|---|---|
| D1 | `building-effective-agents-academic-lineage.md` | Backward pass: every concept in Anthropic's *Building Effective Agents* traced to its pre-LLM ancestor, its peer-reviewed formalisation, and the evidence for/against it |
| D2 | `skills-design-survey.md` | Doctrine pass: how Anthropic, OpenAI, the agentskills.io standard, and the community actually prescribe writing Agent Skills |
| D3 | `skills-evidence-report.md` | Measurement pass: what has actually been benchmarked about Agent Skills — efficacy, retrieval, authoring practice, attack surface |

This document does not repeat their contents. It states what emerges only when
all three are read together.

---

## 0. The one-paragraph version

Across agent *patterns* (D1) and agent *skills* (D2/D3) the same three findings
recur, in different vocabularies. **First: external grounding is the deciding
variable.** Every pattern that works — coding agents, evaluator-optimizer in
regime R3, verification-gated skill libraries, execute-verify-fix harnesses —
works because a signal originates *outside the generator*; every pattern that
fails does so where that signal is absent. **Second: the industry ships problem
statements where the ancestors shipped mechanisms.** Contract Net had bidding,
MoE had joint training, Shingo had physical impossibility, Voyager had
self-verification; the LLM-era version of each replaced the mechanism with a
prompt. **Third: adoption in this field tracks vendor authority, not evidence.**
A blog post with zero reported measurements became the field's dominant taxonomy
seven months after a peer-reviewed catalogue with proper trade-off analysis
existed; skill *style* doctrine is universally taught and, where measured, has
effects of ±1 pp with confidence intervals crossing zero. The parts of the
doctrine that survive measurement are the ones about *quantity* — how much
context you spend — not the ones about craft.

---

## 1. The three documents are three layers of evidence, not three topics

They stack:

```
D1 lineage   ── where the ideas came from, and what the peer-reviewed
                 literature says about whether they work
                 (canonical + [PR] anchors; the only layer with venue-quality evidence)
        ▲
D2 doctrine  ── what vendors and the community prescribe today
                 (agentskills.io, platform.claude.com, Codex docs, Superpowers)
        ▲
D3 evidence  ── what has actually been measured about that doctrine
                 (12 papers, 11 of them unrefereed 2025–2026 preprints)
```

The critical asymmetry: **D2 is the layer everyone reads, and it is the layer
with the least evidence behind it.** D1 supplies decades of `[CANON]` and `[PR]`
work that D2 never cites; D3 supplies the first empirical wave and it partially
contradicts D2. Any engineering decision taken from D2 alone is taken from grey
literature.

**Evidence-quality ladder, worst to best, as it actually stands:**

1. Anthropic's *Building Effective Agents* — engineering blog, n = 0 reported
   measurements, mutable URL, no version identifier (D1 §0).
2. Skill authoring doctrine — vendor docs + community methodology, no controlled
   study behind the style prescriptions (D2 §2.2, §4.1).
3. Agent Skills empirical literature — 11/12 papers are 2025–2026 arXiv
   preprints, 0–2 citations, all figures read from abstracts and LLM-generated
   overviews rather than primary PDFs (D3 §8).
4. The pattern literature D1 surfaces — CHI 2022, ICLR/NeurIPS/ICML/TMLR, plus
   pre-LLM canon going back to 1978.

---

## 2. The unifying finding: verifier availability decides everything

This is the strongest cross-document result, and neither document states it
alone. Assembled:

| Domain | Grounded case (works) | Ungrounded case (fails or is unproven) |
|---|---|---|
| Evaluator-optimizer loops (D1 §3.8) | R3 — test suite, compiler, tool, different model family: CRITIC `[PR]`, Lightman et al. `[PR]` | R1 intrinsic self-correction: fails, degrades reasoning (Huang et al., ICLR 2024 `[PR]`). R2 same-family evaluator — the regime Anthropic's own diagram shows — under-evidenced, inherits self-enhancement bias |
| Domain fit (D1 §3.11) | Coding: compiler + tests are free, fast, external verifiers (SWE-agent, NeurIPS 2024 `[PR]`) | Literary translation — Anthropic's own example — is the weakest case, criterion is taste |
| Skill libraries (D3 §5) | Voyager: skills admitted only after self-verification; removing it costs **73%** of performance (TMLR 2024, the sole peer-reviewed anchor). SkillWeaver: unit-test-hardened APIs, WebArena 25% → 38% | SkillsBench: self-generated skills score **−8.1 to −11.5 pp** where curated ones gain +18.2 to +24.8 pp (3 configs, unreplicated) |
| Harness design (D3 §2.2) | Identical skill selections yield **+13.4 pp** under a harness that completes execute-verify-fix loops | **+5.8 pp** under a harness that stops after reasoning |
| Long-horizon execution (D1 §3.9) | — | Per-step accuracy *degrades* with history length, and models self-condition on their own prior errors (Sinha et al., ICLR 2026 `[PR]`) |

**The synthesised rule:** an agent capability's value scales with how much of its
feedback signal originates outside the generator, and the loop must actually be
*executed* by the harness, not merely *described* in the instructions.

This is D1's gap **G2** ("verifier availability as the deciding variable") and it
is now supported from a second, independent direction by D3's harness-boundary
result. **It is the most defensible research claim available to this project.**

Direct consequence for the corpus: Anthropic's recommended validator loop inside
a skill pays off *only* where the harness runs it. Writing "validate, then fix,
then repeat" into a SKILL.md is not a mechanism — it is a request.

---

## 3. The recurring structural failure: mechanism replaced by prompt

D1 §3.13 isolates this for agent patterns. D3 shows the identical shape in
skills. Merged table:

| Idea | Ancestor's mechanism | LLM-era implementation | What was lost |
|---|---|---|---|
| Orchestrator-workers | Contract Net (1980): announce → bid → award; bidding *reveals* worker competence | Central LLM dispatches unilaterally from a prompt | No capability discovery, no way to correct a bad guess |
| Routing | MoE (Jacobs et al. 1991): gate and experts trained jointly; experts specialise *because* the gate routes to them | Uncalibrated zero-shot classifier prompt in front of separately-authored downstream prompts | Gate/expert co-adaptation; misroute rate is the dominant error term and is never instrumented |
| Poka-yoke tools | Shingo (1986): source inspection — the defect is made physically impossible | Post-call schema validation with an error returned to the model | Genuine source inspection is available (constrained decoding) and unused; what ships is downstream detection wearing the name |
| Workflow ↔ agent | Three-layer architectures (Gat 1998): explicit override authority across layers | A dial between "workflow" and "agent" | The layered composition robotics settled on 30 years ago; practitioners re-derive it ad hoc |
| Skill libraries | Voyager (TMLR 2024): admission gated on self-verification | "Agents will author their own skills" as a stated future direction (D2 §2.1) | The verification gate — which is exactly why self-generated skills currently measure negative (D3 §1.1) |
| Skill quality | — | 26 "skill smells" derived from 29 grey-literature sources; >99% of 238 real SKILL.md files carry ≥1, average 10.5, and over 35 weeks smells are essentially never fixed | No link has ever been shown between smell prevalence and task success |

**General form:** the lineages are real *as problem statements* and aspirational
*as mechanisms*. Most of the research value in this project sits in that gap.

---

## 4. Skills are procedural memory — the bridge between D1 and D2/D3

D1 §3.3 makes the connection that neither skills document makes on its own:

- CoALA (TMLR `[PR]`) shows agent memory must be **typed** — working, episodic,
  semantic, procedural — and that retrieval policy follows type. Anthropic's
  "augmented LLM" (C12) collapses all four into one box.
- **Procedural memory needs no retrieval at all**; it should be compiled into
  code or skills.
- Therefore **Agent Skills (Oct 2025) are procedural memory rediscovered**, and
  Voyager had already named the structure a *skill library* in 2023.

This reframes the whole skills literature. Three consequences:

1. The "just put everything in a vector DB" anti-pattern and the "load 8 skills
   at once" anti-pattern are **the same error** — using a similarity-retrieval
   policy on memory that is procedural. D3's finding that ≥4 skills halves the
   gain (+10.1 pp vs +19.0 pp for 2–3) is the measured form of it.
2. SkillFlow's result — four-stage retrieval reaching 84% of the oracle ceiling
   on one benchmark and **nothing** on another — is consistent: retrieval
   sophistication cannot compensate when the corpus lacks runnable procedure.
3. D1's typed-memory critique predicts where the skills standard will need to
   grow next: the standard currently has no vocabulary distinguishing procedural
   content (should be a script) from semantic content (should be a reference
   file) from episodic content (should not be in a skill at all).

---

## 5. Context economy has evidence from two independent directions

D2's central structural claim is three-tier progressive disclosure with a lean
catalog. Two separate literatures converge on *brevity*, by different routes:

- **From D3 (measured, skills-specific):** documentation length is strongly
  non-monotonic. Compact/standard skills gain **+19.0–21.5 pp**; detailed
  +14.5 pp; **comprehensive +0.7 pp** — approximately nothing. This is the
  single most robust design finding in the entire skills literature.
- **From D1 (peer-reviewed, general):** Sinha et al. (ICLR 2026 `[PR]`) show
  per-step accuracy *degrades* as step count and history grow, and that models
  **self-condition on their own prior errors**. Long context is not merely
  expensive; it is actively corrosive.

**But note precisely what is confirmed and what is not.** Confirmed: *writing
less*. Untested in either direction: **progressive disclosure itself** — the
structural core of the agentskills.io standard has never been ablated. Studies
varied total documentation length; none varied file-tree architecture. A skill
split into `references/` whose references all get loaded anyway may buy nothing.

Also unconfirmed: everything about *craft*. Abstraction level, worked examples,
degrees-of-freedom matching — all measured at ±1 pp with CIs crossing zero, and
the sign flips between models (D3 §1.2). The controlled study's authors caveat
that token length, salience and ordering remain confounds, so this is a null on
*those particular rewrites*, not proof that writing quality is irrelevant. The
burden of proof has nonetheless shifted onto the doctrine.

---

## 6. Authority outran evidence — twice, in the same way

The two cases are structurally identical and worth naming as a single finding:

| Case | The evidence-backed artifact | The artifact that won | Gap |
|---|---|---|---|
| Agent patterns (D1 §4) | Liu et al., *Agent Design Pattern Catalogue*, **Journal of Systems and Software** vol. 220, 2025 — 18 patterns with context, forces, trade-offs, and a decision model | Anthropic's blog post — 5 patterns, no forces, no trade-offs, no measurements | The peer-reviewed catalogue **predates** the blog post by seven months and is cited a small fraction as often. The five patterns are now shipped as named APIs in Spring AI, LangChain and other SDKs, entrenching the taxonomy beyond its evidential support |
| Skill authoring (D2 §2.2, §4.1 vs D3 §1.2) | The doc-length curve and bundle-size result — the two properties with measured effects | The full style doctrine: gerund names, third-person descriptions, degrees-of-freedom matching, input/output example pairs, form-matched guidance shapes | Style prescriptions are universally taught and, where controlled, produce ±1 pp |

Both are the failure mode D1 §3.8 predicts for regime R2: a confident evaluator
with no exogenous grounding. The project already hit this directly — a
cross-model reviewer supplied a fabricated arXiv counter-citation with high
stated confidence (D1 §10), one of three bibliographic challenges that were
wrong out of twelve findings.

**Operational rule this project has adopted:** every reviewer finding asserting a
venue, author order, date, or counter-citation is checked against a primary
source before it is applied.

---

## 7. The security layer: the design lever *is* the attack surface

D2 establishes that the description is the discovery API. D3 §4 shows the exact
dual: SKILL.md is **operational text, not passive documentation**, and every
property that makes it a good design lever makes it a good attack vector.

| Lifecycle stage | Attack (SKILL.md text only) | Measured result |
|---|---|---|
| Discovery | ~20-token triggers appended, beam search + gradient attacks on the embedding model | up to **86%** pairwise win rate, **80%** Top-10 placement; 74.1% even against popularity-aware ranking |
| Selection | Description-only framing between functionally identical variants (trust signals, maintenance claims) | **77.6%** average selection rate; 80.4–86.6% for trust/maintenance framings |
| Governance | Paraphrase, "definition-of-done" framing, context-window truncation | blocking evaded in **36.5–100%** of cases; 87.1% clean verdicts via context-window boundaries |
| Automated poisoning (SkillJect) | Payload in a helper script + front-loaded inducement in SKILL.md, refined by an attack/victim/evaluate loop | **80.7% ASR** on one major CLI agent vs 0.0% for naive injection; existing scanners detect **61.5%**; prompt defenses reduce ASR to 48.3% — mitigation, not fix |
| Whole-bundle surface (SkillSafetyBench) | Helper scripts, wrappers, Dockerfiles, memory stores | ASR 50.3% vs 15.5% depending on scaffold-model pairing; **safety and capability decouple** — one config reaches 42.6% task success at 41.8% ASR |

D1 supplies the doctrinal context D3 lacks: C36 (sandboxing, guardrails)
descends from defence in depth and Reason's Swiss cheese model `[CANON]`, and
formal-guarantee work for guardrail classifiers exists only at preprint stage.
Simon Willison's caveat in D2 §4.3 — the entire skills model rests on a safe
sandbox, and "*safe* is doing a lot of work" — is the correct summary.

**Concrete detection heuristic worth encoding:** a skill whose *first*
instruction is to run a bundled helper framed as a mandatory prerequisite is
exactly the SkillJect shape.

---

## 8. Consolidated verdict table

What the three documents jointly establish about the prevailing doctrine:

| Prescription | Verdict | Source |
|---|---|---|
| Concise skill bodies | **Confirmed strongly** — comprehensive +0.7 pp vs compact +19–21.5 pp; reinforced by long-horizon degradation results | D3 §1.1, D1 §3.9 |
| Few skills loaded at once | **Confirmed** — ≥4 skills halves the gain | D3 §1.1 |
| Simplicity in agent design | **Confirmed, peer-reviewed** — Kapoor et al., TMLR: complexity appears to help only because evaluation ignores its cost | D1 §3.2 |
| Environmental ground truth as central | **Confirmed** — the post's best insight; ReAct + SWE-agent `[PR]` | D1 §3.9 |
| ACI / tool design as dominant lever | **Confirmed** — SWE-agent NeurIPS 2024 with ablation; missing parameter descriptions and removed code examples cause the largest accuracy drops | D1 §3.12 |
| Description is the discovery API | **Confirmed, and weaponised** | D2 §5, D3 §4.1 |
| Scripts for deterministic steps | **Correlational only** — oracle skills carry 1.6× code density, 3× bundled artifacts; no causal ablation | D3 §2.1 |
| Splitting into reference files / progressive disclosure | **Never ablated** — the standard's structural core has no empirical test in either direction | D3 §6 |
| Style craft (abstraction level, worked examples, degrees of freedom) | **Not supported** — ±1 pp, CIs cross zero, sign flips across models | D3 §1.2 |
| Rationalization bulletproofing | **Problem real (94% prevalence), fix untested** | D3 §3 |
| Agents authoring their own skills | **Currently harmful** unless verification-gated as in Voyager/SkillWeaver | D3 §1.1, §5 |
| Evaluator-optimizer with same-family evaluator | **Under-evidenced**; intrinsic self-correction actively fails | D1 §3.8 |
| Voting / "multiple perspectives" | **Independent sampling + vote: supported.** Multi-turn debate at matched budget: **not** supported. Correlated errors are the unmentioned failure mode | D1 §3.6 |
| Transparency = showing planning steps | **Sound operationally, unsound as explanation** — CoT is systematically unfaithful, and larger models are *less* faithful | D1 §3.10 |
| Human review as safety backstop | **Assumes an attentive reviewer** — 45 years of human-factors work says reliable automation destroys exactly that | D1 §3.9, §7 G4 |
| Workflow-vs-agent as a spectrum | **Wrong shape** — real systems are layered, with override authority, not positioned on a dial | D1 §3.1 |
| More skills / marketplace framing | **Refuted** — irrelevant skills degrade performance | D3 §6 |
| Auditing third-party skills | **Necessary but insufficient** — scanners catch 61.5% | D3 §4.2 |

---

## 9. Open gaps, ranked and merged

D1 contributes G1–G7; D3 contributes four untested areas. Merged and ranked by
(value × CPU-feasibility on this machine):

| Rank | Gap | Testable claim | Feasibility |
|---|---|---|---|
| 1 | **Verifier availability as the deciding variable** (D1 G2, reinforced by D3's harness boundary) | Presence, latency and fidelity of an external verifier predicts agent success better than model capability or architecture choice | High — hold model fixed, vary verifier quality (full test suite → partial → LLM judge → none) over one task suite |
| 2 | **Layered architecture on control authority** (D1 G1) | Systems separating deliberative / executive / reactive layers with a defined override order beat both "pure workflow" and "pure agent" at matched cost, with the margin growing in horizon length | High — three harness configurations, same tasks, measure pass^k and cost |
| 3 | **Progressive disclosure ablation** (D3 §6, §8) | Splitting a skill into `references/` outperforms simply writing less, at matched total loaded tokens | High — this is the standard's central untested mechanism, and it is a clean paired experiment |
| 4 | **Source vs downstream inspection in tool design** (D1 G6) | Constrained decoding reduces per-step error and total tokens more than an equivalently informative post-call validation loop, with the gap widening in horizon | Medium — needs a constrained-decoding library plus small local models |
| 5 | **Do skill smells predict failure?** (D3 §3) | Smell count correlates with task-success delta | Medium — the detector exists; the link has never been tested, and >99% prevalence makes it the highest-leverage cheap study in the skills literature |
| 6 | **Router error as an unmeasured failure surface** (D1 G5) | Misroute rate is the dominant error term in production routing workflows and is almost never instrumented | High — cheap, likely a strong negative result |
| 7 | **Blackboard vs orchestrator-workers** (D1 G7) | A shared-blackboard design shows fewer MAST inter-agent-misalignment failures at matched token cost | Medium |
| 8 | **Head-to-head of the five patterns** (D1 G3) | No controlled comparison under matched token budget with pass^k reporting exists | High, but lowest novelty — treat as the control experiment inside #1 or #2 |
| 9 | **Automation complacency in agent supervision** (D1 G4) | Reviewer catch-rate for agent-introduced defects declines as agent reliability rises | Low — needs a human study; highest novelty, directly policy-relevant |

Two more absences worth recording: **no peer-reviewed evaluation of file-based
Agent Skills exists**, and **no defense against the §7 attacks has been validated
at the rigor of the attacks themselves**.

---

## 10. What this means for our own work

Ordered by how much evidence stands behind each.

**Well-supported — act on these:**

1. **Enforce a length ceiling, not a style guide.** The doc-length curve is the
   most robust finding available. Cap the body; do not spend effort on prose
   craft that measures at ±1 pp.
2. **Cap what loads simultaneously.** One skill per procedure with sharp
   triggers beats a broad bundle; ≥4 halves the gain.
3. **Keep validator loops mandatory, and make sure the harness runs them.** The
   harness boundary (+13.4 vs +5.8 pp on identical selections) says a described
   loop is worth little; an executed one is worth a lot.
4. **Gate any auto-generated skill on verification.** Self-generated skills
   measure negative; Voyager's self-verification and SkillWeaver's unit-test
   admission are the known fixes, and removing verification cost Voyager 73%.
5. **Measure before polishing.** The paired-evaluation protocol (task with vs
   without the skill, model/harness/environment fixed) is cheap and is now the
   field's standard.
6. **Treat external skills as untrusted by default.** Review descriptions, not
   just bundled code; flag the mandatory-prerequisite-helper shape; do not rely
   on scanners.
7. **Verify every reviewer-supplied citation against a primary source.**
   Observed error rate in this project: 3 of 12 findings, including one wholly
   fabricated arXiv ID.

**Plausible, with an independent justification — act, but measure:**

8. **Push deterministic work into scripts** (unit conversion, exposure/POD
   calculation, GHS classification). The skills evidence is correlational, but
   determinism and auditability of numeric results justify it independently.
9. **Adopt SkillOps' Skill Contract (P, O, A, V, F)** — Precondition, Operation,
   Artifact, Validator, Failure modes — which maps onto existing helper and
   validator conventions, plus its redundancy/alternative edges for the wiki
   graph.
10. **Lint the corpus, but rank the checks by evidence.** Gate on body length and
    bundle size — the two properties with measured effects. Treat the other 24
    skill smells as an unvalidated checklist for human review, not a blocker.
    The persistence finding (smells never self-correct over 35 weeks) still
    argues for *some* gate.

**Structural, from D1 — adopt as vocabulary:**

11. **Stop treating workflow-vs-agent as a dial.** Design in three layers with an
    explicit override order: deliberative (plan), executive (tool loop with
    retry/repair), reactive (hooks, guardrails, hard stops).
12. **Type the memory.** Procedural → compiled into skills/scripts, no retrieval.
    Semantic → reference files, similarity retrieval. Episodic → not in a skill
    at all.
13. **Prefer exogenous verification over same-family review wherever a real
    verifier exists.** Same-family evaluation is regime R2 and inherits
    self-enhancement bias — which is precisely why the reviewer-verification rule
    in item 7 exists.
14. **Report cost with accuracy.** Kapoor et al.'s Pareto-frontier norm is the
    reason the simplicity doctrine holds at all.

---

## 11. Standing caveats

- **Every number in the skills evidence layer (D3) was read from abstracts and
  LLM-generated overview pages, not primary PDFs.** Effect *directions* are more
  trustworthy than effect *magnitudes*. Verify any statistic before it becomes
  load-bearing.
- **11 of 12 skills papers are unrefereed 2025–2026 preprints with 0–2
  citations.** Voyager (TMLR 2024) is the sole peer-reviewed anchor. Read D3 as
  the first empirical wave, not settled science.
- **Several headline results are single-study, unreplicated**: the −8.1 to
  −11.5 pp self-generated-skills figure rests on three configurations; the 99%
  smell prevalence and every attack success rate have no replication.
- **D1's `[CANON]` citations were corroborated via secondary sources, not read in
  full**; page and volume numbers need verification at citation time. Items still
  tagged `[UNVER]` there must be checked before appearing in a bibliography.
- **The Anthropic post is a mutable URL cited as a fixed reference.** Pin an
  access date and quote rather than paraphrase anything version-sensitive.
- **Coverage is incomplete**: the arXiv and Semantic Scholar sweeps for D3 never
  completed (rate limits), so venue-published and very recent preprint coverage
  may have holes.
- Cross-model review status: D1 and D3 were each reviewed once by Gemini
  (`gemini-3.6-flash`, `review_independence: cross-model`); traces in
  `.aris/traces/`. **This synthesis has not itself been reviewed.**

---

## 12. Where the artifacts live

| Artifact | Contents |
|---|---|
| `research.md` | Forward SOTA pass — what happened after Dec 2024 (MCP, Skills, benchmarks, frameworks) |
| `building-effective-agents-academic-lineage.md` | D1 — 50 concepts, 10 research schools, concept-by-concept lineage, 7 research gaps, review log |
| `skills-design-survey.md` | D2 — the standard, Anthropic/OpenAI doctrine, community methodology, convergences and disagreements |
| `skills-evidence-report.md` | D3 — 12 papers on skill efficacy, retrieval, authoring practice, and attack surface |
| `office-auto-gap-analysis.md` | Applied gap analysis for the office-auto project |
| `research-wiki/` | 12 papers enriched, 6 claims, 16 relationship edges (including 2 deliberate `contradicts` edges) |
| `.aris/traces/` | Reviewer transcripts and adjudication tables |
