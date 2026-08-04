# Academic Lineage Map of Anthropic's *Building Effective Agents*

**Scope.** A concept-by-concept excavation of every idea asserted in Anthropic's engineering
post *Building Effective AI Agents*, mapped to (a) the pre-LLM research tradition it descends
from, (b) the peer-reviewed LLM-era work that formalises or tests it, (c) the empirical
evidence for and against it as of 2026-07-27, and (d) the schools of thought that disagree.

**Relationship to `research.md`.** `research.md` is a *forward* SOTA update (what happened
after Dec 2024: MCP, Skills, benchmarks, frameworks). This document is the *backward and
sideways* pass: where each idea in the post came from, who owns it academically, and what the
literature says about whether it works. There is deliberately almost no overlap. A short
list of corrections to `research.md` is in §9.

**Evidence tags used throughout.**

| Tag | Meaning |
|---|---|
| `[CANON]` | Pre-LLM canonical work, archival venue, decades of citation |
| `[PR]` | Peer-reviewed at a recognised venue (ICLR/NeurIPS/ICML/ACL/CHI/JSS/TMLR/…) |
| `[PP]` | arXiv preprint, no acceptance verified — treat as low-confidence |
| `[IND]` | Industry blog / vendor documentation — practice evidence, not academic evidence |
| `[UNVER]` | Attribution or venue not verified in this pass; verify before citing |

---

## §0. Provenance of the artifact itself

Before mapping the content, three facts about the document matter for how it should be cited.

**0.1 — It is not a paper.** *Building Effective Agents* is an engineering blog post by
Erik Schluntz and Barry Zhang, published December 2024. It has no peer review, no method
section, no released evaluation, and no reproducible artifact beyond cookbook notebooks. Its
entire empirical basis is one sentence: the authors "worked with dozens of teams building LLM
agents across industries." Every quantitative claim in the post is absent — there are none.
This is important because the post has since become, by citation volume, **the most-used
taxonomy in the agent-patterns literature**, including in peer-reviewed venues. A blog post
with n=0 reported measurements is functioning as a field-defining reference. That asymmetry
is itself a research finding.

**0.2 — It is a living document, and citations must pin a version.** The post now lives at
`anthropic.com/engineering/building-effective-agents` (earlier: `/research/`, `/news/`). The
framework list has changed between versions:

| Version | Frameworks named |
|---|---|
| Dec 2024 (widely reproduced) | LangGraph from LangChain; Amazon Bedrock's AI Agent framework; Rivet; Vellum |
| Live page, 2026-07-27 | **Claude Agent SDK**; **Strands Agents SDK by AWS**; Rivet; Vellum |

The two third-party frameworks in the top slots were replaced by Anthropic's own SDK and by
AWS's newer SDK. This is ordinary documentation maintenance — both replacements shipped after
December 2024 — and no integrity claim is intended: the five patterns, the three principles,
and the surrounding advice ("start by using LLM APIs directly… frameworks create extra layers
of abstraction that can obscure the underlying prompts and responses") are unchanged.

**The methodological consequence is real regardless of intent:** the post is a mutable URL
being cited as a fixed reference. A paper citing "Anthropic 2024" for the current framework
list is citing text that did not exist in 2024, and there is no version identifier on the page
to disambiguate. Cite with an access date, and quote rather than paraphrase anything
version-sensitive. Web-archive verification of exact revision dates was not possible in this
pass (`web.archive.org` unreachable from this environment) — `[UNVER]` on the precise revision
date; the *content* difference is confirmed by multiple independent reproductions of the
December 2024 text.

**0.3 — Its authority is derived, not demonstrated.** The post's persuasive force comes from
Anthropic's position as a model vendor, not from evidence presented. Where the post agrees
with peer-reviewed findings (§3), that agreement is convergent, not causal. Where it
disagrees or is silent (§6), academia has generally not corrected it, because the post is
rarely treated as a falsifiable claim.

---

## §1. Complete concept inventory

Fifty distinct assertable concepts, grouped. Verbatim anchors quoted where the exact wording
carries load. Concept IDs (C1…C50) are referenced throughout §3.

### 1.1 Definitional layer

| ID | Concept | Verbatim anchor |
|---|---|---|
| C1 | **Agentic systems** as umbrella term | "all these variations as **agentic systems**" |
| C2 | **Workflows** | "systems where LLMs and tools are orchestrated through predefined code paths" |
| C3 | **Agents** | "systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks" |
| C4 | The workflow/agent boundary is *architectural*, not capability-based | (implied by C2/C3 contrast) |

### 1.2 Design-philosophy layer

| ID | Concept |
|---|---|
| C5 | Find the simplest solution possible; add complexity only when it demonstrably improves outcomes |
| C6 | Agentic systems trade latency and cost for task performance — make the trade deliberately |
| C7 | A single LLM call with retrieval and in-context examples is often enough |
| C8 | Frameworks add abstraction that obscures prompts/responses and invites unnecessary complexity |
| C9 | Start with direct API calls; if using a framework, understand its underlying code |
| C10 | Reduce abstraction layers when moving to production |
| C11 | Measure performance; iterate on evidence, not on architecture aesthetics |

### 1.3 Building block

| ID | Concept |
|---|---|
| C12 | **Augmented LLM** = LLM + retrieval + tools + memory |
| C13 | The model generates its own search queries, selects tools, decides what to retain |
| C14 | Tool interfaces should be tailored to the specific use case |
| C15 | **Model Context Protocol** as the integration substrate for third-party tools |

### 1.4 The five workflow patterns

| ID | Concept | "When to use" anchor |
|---|---|---|
| C16 | **Prompt chaining** — decompose into fixed sequential steps, each call processes prior output | "ideal for situations where the task can be easily and cleanly decomposed into fixed subtasks" |
| C17 | **Programmatic gate** between chain steps (validation checkpoint) | — |
| C18 | **Routing** — classify input, dispatch to specialised downstream task | "works well for complex tasks where there are distinct categories that are better handled separately, and where classification can be handled accurately" |
| C19 | Routing enables **separation of concerns** and specialised prompts | — |
| C20 | **Cost routing** — easy queries → Haiku, hard queries → Sonnet | — |
| C21 | **Parallelization** | "effective when the divided subtasks can be parallelized for speed, or when multiple perspectives or attempts are needed for higher confidence results" |
| C22 | **Sectioning** | "Breaking a task into independent subtasks run in parallel" |
| C23 | **Voting** | "Running the same task multiple times to get diverse outputs" |
| C24 | Guardrails-by-sectioning: one instance answers, a separate instance screens | — |
| C25 | **Orchestrator-workers** — central LLM decomposes dynamically, delegates, synthesises | "well-suited for complex tasks where you can't predict the subtasks needed" |
| C26 | Orchestrator ≠ parallelization: subtasks are *determined by the model*, not predefined | — |
| C27 | **Evaluator-optimizer** — generator + evaluator in a loop | "particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value" |
| C28 | Applicability test: human feedback demonstrably improves output **and** the LLM can supply comparable feedback | — |
| C29 | Patterns are composable building blocks, not prescriptive templates | — |

### 1.5 Autonomous agents

| ID | Concept | Verbatim anchor |
|---|---|---|
| C30 | Agent starts from a command or interactive clarification with a human | "Agents begin their work with either a command from, or interactive discussion with, the human user" |
| C31 | Then plan and operate independently | "agents plan and operate independently, potentially returning to the human for further information or judgement" |
| C32 | **Ground truth from the environment at each step** | "crucial for the agents to gain 'ground truth' from the environment at each step (such as tool call results or code execution) to assess its progress" |
| C33 | **Human checkpoints** at milestones or on blockers | — |
| C34 | **Stopping conditions** (e.g. max iterations) to retain control | — |
| C35 | **Compounding errors** | "The autonomous nature of agents means higher costs, and the potential for compounding errors" |
| C36 | **Sandboxed testing + guardrails** | "We recommend extensive testing in sandboxed environments, along with the appropriate guardrails" |
| C37 | Implementation is simple; the difficulty is in tool design | "It is therefore crucial to design toolsets and their documentation clearly and thoughtfully" |

### 1.6 The three principles

| ID | Concept |
|---|---|
| C38 | Maintain **simplicity** in agent design |
| C39 | Prioritise **transparency** by explicitly showing the agent's planning steps |
| C40 | Carefully craft the **agent-computer interface (ACI)** through tool documentation and testing |

### 1.7 Appendix 1 — domain fit

| ID | Concept |
|---|---|
| C41 | Customer support fits agents: conversation + tool-mediated action + measurable resolution |
| C42 | Outcome-based pricing (charge only for successful resolutions) is a confidence signal |
| C43 | Coding fits agents because solutions are **verifiable by automated tests** |
| C44 | SWE-bench Verified as the reference task: solve GitHub issues from the PR description alone |
| C45 | Human review remains necessary for alignment with broader system requirements |

### 1.8 Appendix 2 — ACI engineering

| ID | Concept |
|---|---|
| C46 | Tool definitions deserve as much prompt engineering as the main prompt — arguably more |
| C47 | Format choice matters: diffs vs. full rewrites; code in markdown vs. JSON |
| C48 | Give the model enough tokens to think before it "writes itself into a corner" |
| C49 | Keep formats close to naturally occurring internet text; remove formatting overhead |
| C50 | **Poka-yoke your tools** — change arguments so mistakes are harder to make (absolute-path example) |

---

## §2. The ten research schools the post silently draws on

The post reads as a single coherent voice, but it is a confluence of ten distinct traditions
with different journals, different vocabularies, and — critically — different failure
theories. Naming them is the main analytical contribution of this document, because each
school comes with decades of known negative results that the post does not inherit.

| # | School | Core venues | What it contributes to the post | What it knows that the post omits |
|---|---|---|---|---|
| **S1** | **Distributed AI / Multi-Agent Systems** | AAMAS, JAAMAS, ICMAS | Orchestrator-workers, delegation, agent definitions (C25, C1–C3) | Coordination cost grows superlinearly; task allocation is a hard problem with its own protocols |
| **S2** | **Classical planning & layered robot control** | AIJ, IJCAI, ICAPS | The workflow↔agent spectrum itself (C2–C4) | The deliberative-vs-reactive war of the late 1980s was settled by *hybrid three-layer* architectures, not by picking a side |
| **S3** | **Cognitive architectures** | Cognitive Science, TMLR | The augmented-LLM decomposition (C12) | Memory must be *typed* (working/episodic/semantic/procedural); "memory" as one box is an under-specification |
| **S4** | **Hierarchical RL & decision-theoretic control** | NeurIPS, ICML, AIJ | Orchestrator-workers, stopping conditions (C25, C34) | Temporal abstraction has a formal semantics (options/SMDP); termination conditions are a first-class design object |
| **S5** | **Software architecture & workflow patterns** | ICSE, FSE, JSS, TOSEM | All five workflow patterns (C16–C29) | These patterns were catalogued and formally analysed 20+ years ago with trade-off documentation the post lacks |
| **S6** | **HCI & human-automation interaction** | CHI, UIST, IEEE T-SMC | Human checkpoints, transparency, ACI-as-HCI (C33, C39, C44, C46) | Levels of automation are a 45-year-old research object; "show planning steps" ≠ transparency |
| **S7** | **NLP prompting & inference-time scaling** | ACL, NeurIPS, ICLR | Chaining, voting, evaluator-optimizer (C16, C23, C27) | Most of these have known ceilings and documented negative results |
| **S8** | **Quality / reliability engineering** | (industrial, non-CS) | Poka-yoke, guardrails, defence in depth (C50, C36) | Mistake-proofing is a *source-inspection* doctrine: catch at the point of creation, not downstream |
| **S9** | **Measurement science for agents** | NeurIPS D&B, TMLR | SWE-bench, "measure and iterate" (C11, C44) | Accuracy-only leaderboards systematically mislead; cost and reliability must be co-reported |
| **S10** | **Formal models of computation & concurrency** | LICS, CONCUR, Petri Nets, TOSEM | The implicit execution semantics of *all* five patterns (C16–C29) | Control flow with loops, checkpoints, and recovery has a formal semantics — Statecharts and Petri nets — with decidable properties (reachability, deadlock, liveness) that a prose pattern description cannot express |

**On S10 (added after cross-model review).** This school was missing from the first pass and is
the most consequential omission in this document's own coverage. Anthropic's five patterns are
described as prose plus a box diagram; the systems that actually implement them —
LangGraph, Temporal, Restate, and every durable-execution agent runtime — are **state
machines**, and their guarantees come from that fact, not from the pattern description.

- Harel, *Statecharts: A Visual Formalism for Complex Systems*, **Science of Computer
  Programming** 8(3):231–274, 1987 `[CANON]` — hierarchical states, orthogonal regions,
  history states. Orthogonal regions are C22 (sectioning); hierarchical states are C25
  (orchestrator-workers); history states are exactly what checkpoint/resume in an agent
  harness implements.
- Petri nets and **workflow nets** `[CANON]` — the formal substrate underneath van der Aalst's
  workflow patterns, which is why that catalogue can state soundness conditions. The Anthropic
  patterns inherit the vocabulary of workflow patterns without the net semantics that made
  them checkable.

**Consequence:** the properties practitioners most want from an agent harness — will it
terminate, can it deadlock, is a partially-executed run resumable, is a retry idempotent — are
decidable questions in S10 and unanswerable in the post's vocabulary. The 2026 "agent harness"
literature (§4) is in the process of rediscovering this; some of it already uses
labelled-transition-system semantics and separates safety from liveness properties.

---

## §3. Concept-by-concept lineage

### 3.1 — C1–C4: "Agentic systems", workflows, agents

**Pre-LLM ancestry.** The post's definitional move — an agent is a system that *maintains
control over how it accomplishes tasks* — is a restatement of the autonomy criterion that
multi-agent systems research settled on in the mid-1990s.

- Wooldridge & Jennings, *Intelligent Agents: Theory and Practice*, **Knowledge Engineering
  Review** 10(2):115–152, 1995 `[CANON]`. Establishes the weak/strong agency distinction, with
  weak agency = autonomy + social ability + reactivity + pro-activeness. Anthropic's C3 is
  almost exactly the *autonomy* clause of weak agency, with the other three dropped.
- Franklin & Graesser, *Is it an Agent, or Just a Program? A Taxonomy for Autonomous Agents*,
  ATAL '96 / Springer LNCS 1193, 1997 `[CANON]`. The canonical answer to precisely the
  question Anthropic is asking. Their criterion: an agent pursues *its own agenda* so as to
  effect what it senses in the future. Under this definition, Anthropic's "workflows" are not
  agents at all and Anthropic's "agents" are borderline, because the agenda is supplied by the
  user, not generated.
- Russell & Norvig's percept→actuator formulation `[CANON]` supplies the sensing/acting frame
  that C32 (ground truth from environment) depends on.

**The deeper structural ancestor (S2).** The workflow-vs-agent axis is a re-run of the
deliberative-vs-reactive debate:

- Brooks, *A Robust Layered Control System for a Mobile Robot*, IEEE J. Robotics and
  Automation 2(1):14–23, 1986 `[CANON]` — the subsumption architecture, arguing that competent
  behaviour needs no central plan, only layered reactive behaviours.
- Gat, *On Three-Layer Architectures* (in *Artificial Intelligence and Mobile Robots*, 1998)
  and Firby's RAPs `[CANON]` — the resolution: neither pure deliberation nor pure reaction, but
  a **hybrid** with a reactive control layer, a sequencing/executive layer, and a deliberative
  planning layer.

**This is the single most important omission in the post.** Anthropic frames workflow and
agent as a *choice on a spectrum*. Robotics settled thirty years ago on a *layered composition*
where all three exist simultaneously at different time constants. Modern coding agents in fact
implement the three-layer architecture (deliberative: plan/todo list; executive: the tool loop
with retries; reactive: hooks, guardrails, hard stops) — but the post gives no vocabulary for
that, so practitioners re-derive it ad hoc. **This is a live publishable gap** (see §7, G1).

**LLM-era formalisation.**
- Sumers, Yao, Narasimhan & Griffiths, *Cognitive Architectures for Language Agents (CoALA)*,
  **TMLR** (arXiv 2309.02427) `[PR]`. Decomposes a language agent into typed memory modules
  (working / episodic / semantic / procedural), an action space split into *internal* actions
  (reasoning, retrieval, learning) and *external* actions (grounding), and a decision cycle.
  CoALA is the academically rigorous version of Anthropic's C12 and C1–C3 combined, and it is
  explicitly rooted in Soar/ACT-R (S3).
- Sapkota, Roumeliotis & Karkee, *AI Agents vs. Agentic AI: A Conceptual Taxonomy,
  Applications and Challenges*, **Information Fusion** vol. 126, 2025 `[PR]`. Draws the line
  differently from Anthropic: "AI Agents" = modular, tool-assisted, task-specific; "Agentic
  AI" = multi-agent collaboration + dynamic decomposition + persistent memory + coordinated
  autonomy. **Note the collision:** Anthropic's "agent" is Sapkota's "AI Agent", while
  Anthropic's "orchestrator-workers workflow" is closer to Sapkota's "Agentic AI". Two
  incompatible taxonomies both in wide use. Any paper using either term must define it.

**Verdict.** Anthropic's definitions are *operationally useful and academically thin*. They
are a one-dimensional projection (who controls the control flow) of a space that MAS research
treats as at least four-dimensional.

---

### 3.2 — C5–C11: The simplicity doctrine

**Ancestry.** This is not an AI idea; it is a software-engineering and ML-ops idea.

- Sculley et al., *Hidden Technical Debt in Machine Learning Systems*, NIPS 2015 `[PR]`, and
  the companion *Machine Learning: The High-Interest Credit Card of Technical Debt* `[PR]`.
  Glue code, pipeline jungles, and configuration debt are exactly what C8's "abstraction that
  obscures the underlying prompts" describes, a decade earlier and with a cost model.
- The GoF *Design Patterns* (1994) `[CANON]` warning against pattern over-application.

**LLM-era empirical support — strong.**
- Kapoor, Stroebl, Siegel, Nadgir & Narayanan, *AI Agents That Matter*, **TMLR** (arXiv
  2407.01502) `[PR]`. The most important academic ally of C5. Findings: (i) agent benchmarks
  focus narrowly on accuracy while ignoring cost, so state-of-the-art agents are "needlessly
  complex and costly"; (ii) simple baselines, properly tuned, match or beat elaborate agent
  architectures at a fraction of the cost; (iii) the community has drawn mistaken conclusions
  about *where* accuracy gains come from. They propose joint cost-accuracy optimisation and a
  Pareto-frontier reporting norm.

This is the rare case where a peer-reviewed paper independently validates a blog-post claim
with a mechanism: complexity appears to help because evaluation ignores its price.

**Nuance the post misses.** Kapoor et al. also show that *the same* complexity that is wasteful
for a model developer may be correct for a downstream developer, because their objectives
differ (headline capability vs. per-task cost). "Simplest solution" is therefore
objective-relative, not absolute. The post asserts it as absolute.

**Verdict.** C5 is the best-supported claim in the entire post. `[PR]`-backed.

---

### 3.3 — C12–C15: The augmented LLM

**Ancestry — three separate traditions fused into one box.**

*Retrieval:*
- Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, **NeurIPS
  2020** `[PR]` — the parametric/non-parametric memory split that C12 assumes.

*Tools:*
- Karpas et al., *MRKL Systems*, arXiv 2205.00445, 2022 `[PP]` — the first clean statement of
  "neural model + discrete expert modules + router" for LLMs.
- Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools*, **NeurIPS
  2023** `[PR]` — self-supervised API-call insertion; establishes that tool use is learnable
  rather than purely promptable.
- Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, **ICLR 2023
  (oral)** `[PR]` — the interleaving of thought and action that is the actual algorithm behind
  C12 + C32. ReAct is the single most load-bearing citation for the entire post and is *not
  cited by it*.

*Memory:*
- Park et al., *Generative Agents: Interactive Simulacra of Human Behavior*, **UIST 2023**
  `[PR]` — memory stream + retrieval scoring (recency/importance/relevance) + reflection.
- Packer et al., *MemGPT*, arXiv 2310.08560 `[PP]` — OS-style virtual context management,
  the direct ancestor of modern compaction.
- CoALA `[PR]` (above) — the typed-memory correction.

**Critique.** C12's "memory" is a single undifferentiated box. Both CoALA and Generative
Agents show that memory type determines the retrieval policy: episodic memory needs
recency-weighted retrieval, semantic memory needs similarity retrieval, procedural memory
needs *no* retrieval at all because it should be compiled into code or skills. Collapsing
these is precisely the error that produces the "just stuff everything in a vector DB"
anti-pattern. **Anthropic's own later work (Agent Skills, Oct 2025) is procedural memory
rediscovered** — and Voyager (Wang et al., **TMLR 2024** `[PR]`) had already named it a *skill
library*.

**C15 (MCP).** No academic ancestry; a 2024 industry protocol. Its closest conceptual
ancestors are FIPA agent communication standards `[CANON]` and, for the tool-discovery aspect,
service-oriented architecture registries (UDDI/WSDL) `[CANON]`. Covered forward in
`research.md`.

---

### 3.4 — C16–C17: Prompt chaining

**Direct academic ancestor — and it is unambiguous.**

- Wu, Terry & Cai, *AI Chains: Transparent and Controllable Human-AI Interaction by Chaining
  Large Language Model Prompts*, **CHI 2022** `[PR]`. This paper *names the pattern*,
  two and a half years before the Anthropic post. Its claims are stronger and evidenced:
  chaining improves not only task quality but **transparency, controllability, and
  debuggability**, because intermediate outputs become inspectable and unit-testable. The user
  study is the evidence base Anthropic's C16 lacks.
- Wu et al., *PromptChainer* (CHI 2022 Extended Abstracts) `[PR]` `[UNVER on exact venue form]`
  — the authoring-tool follow-up.

**Reasoning-side ancestors:**
- Wei et al., *Chain-of-Thought Prompting*, **NeurIPS 2022** `[PR]`.
- Zhou et al., *Least-to-Most Prompting Enables Complex Reasoning in Large Language Models*,
  **ICLR 2023** `[PR]` — decompose into subproblems solved in sequence, each conditioned on
  prior answers. This is C16 exactly, with compositional-generalisation experiments.
- Khot et al., *Decomposed Prompting: A Modular Approach for Solving Complex Tasks*, **ICLR
  2023** `[PR]` — adds explicit program state and heterogeneous module dispatch, i.e. C16 + C18
  fused.

**Software-architecture ancestor (S5):**
- Pipes-and-filters and the sequential control-flow patterns in van der Aalst, ter Hofstede,
  Kiepuszewski & Barros, *Workflow Patterns*, **Distributed and Parallel Databases** 14:5–51,
  2003 `[CANON]`. C17 (the programmatic gate) is the *Exclusive Choice* / *Deferred Choice*
  control-flow pattern with a validation predicate.

**Verdict.** C16 is the best-established pattern in the post, with a CHI paper that both
predates it and provides evidence for a *stronger* claim (transparency) than Anthropic makes.
Anthropic's framing loses the human-in-the-loop dimension that motivated the original work.

---

### 3.5 — C18–C20: Routing

**Ancestry — the oldest and cleanest lineage in the document.**

- Jacobs, Jordan, Nowlan & Hinton, *Adaptive Mixtures of Local Experts*, **Neural Computation**
  3(1):79–87, 1991 `[CANON]`. A gating network learns which expert to trust per input;
  divide-and-conquer specialisation. C18 is this, with LLMs as experts and a prompt as the
  gate.
- Shazeer et al., *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts
  Layer*, **ICLR 2017** `[PR]` — the scaling-era revival.
- Hohpe & Woolf, *Enterprise Integration Patterns*, Addison-Wesley 2003 `[CANON]` — the
  **Content-Based Router**: inspect message content, route to a channel. C18 is a
  Content-Based Router whose predicate is an LLM classification. The EIP catalogue also
  documents the failure modes Anthropic omits (routing-table maintenance, misroute recovery,
  ordering guarantees).

**LLM-era instantiation of C20 (cost routing):**
- Chen, Zaharia & Zou, *FrugalGPT* (arXiv 2305.05176) `[PP]` — LLM cascades with early exit.
- Ding et al., *Hybrid LLM* `[PR]` `[UNVER on venue]` and Ong et al., *RouteLLM: Learning to
  Route LLMs with Preference Data* (arXiv 2406.18665) `[PP]` — learned routers between a strong
  and a weak model.
- The literature distinguishes two mechanisms Anthropic conflates: **routing** (parallel model
  pool, one dispatch decision up front) vs. **cascading** (sequential, escalate on low
  confidence). Cascades give a confidence-calibrated fallback; routers do not. C20 as written
  is a router, but the "small model handles easy queries" motivation is a cascade motivation.

**Empirical status.** Cost savings are real but vendor-reported and workload-dependent;
figures in the 30–85% range circulate `[IND]`. There is no venue-quality head-to-head of
LLM-routing versus always-strong-model under matched quality constraints that this pass could
locate. The honest statement is: **routing's cost benefit is well-attested industrially and
under-measured academically.**

**Critique.** C18's own precondition — "where classification can be handled accurately" — is
the entire difficulty, and the post gives no method for establishing it. Classical MoE at
least *learns* the gate from data. Anthropic's router is a hand-written prompt whose error rate
is typically never measured. A misroute is an unrecoverable failure in a system with no
fallback: the specialised downstream prompt will confidently answer the wrong kind of question.

---

### 3.6 — C21–C24: Parallelization (sectioning and voting)

Two patterns with entirely different ancestries, merged under one heading. This merger is an
analytical error in the post.

#### Sectioning (C22, C24)

- **MapReduce** (Dean & Ghemawat, OSDI 2004) `[CANON]` and the master-worker/fork-join pattern
  from parallel computing `[CANON]`.
- **Scatter-Gather** from Hohpe & Woolf 2003 `[CANON]` — broadcast to multiple recipients,
  aggregate responses. C22 is Scatter-Gather; C24 (screening instance in parallel with the
  answering instance) is a *Message Filter* plus defence-in-depth.
- The independence assumption is the whole game and is inherited unexamined. van der Aalst's
  *Parallel Split* / *Synchronization* patterns `[CANON]` document exactly when it fails.

**LLM-era instantiation of C24 (guardrail-by-sectioning):** Llama Guard-style input/output
classifiers, NVIDIA NeMo Guardrails' rails architecture, and Anthropic's own Constitutional
Classifiers `[IND]` + `[PP]`. The pattern is now standard production practice; the academic
literature on *formal guarantees* for guardrail classifiers is nascent and preprint-stage.

#### Voting (C23)

Completely different school — ensembles and inference-time scaling.

- Dietterich, *Ensemble Methods in Machine Learning*, MCS 2000 `[CANON]`; bagging and majority
  vote `[CANON]`. Ensembles help iff base learners are accurate **and diverse**; correlated
  errors defeat voting. LLM samples from the *same* model at temperature are strongly
  correlated — a fact the post does not mention.
- Wang et al., *Self-Consistency Improves Chain of Thought Reasoning in Language Models*,
  **ICLR 2023** `[PR]` — sample k reasoning paths, marginalise, take the modal answer. This is
  C23's canonical form.
- Du, Li, Torralba, Tenenbaum & Mordatch, *Improving Factuality and Reasoning in Language
  Models through Multiagent Debate*, **ICML 2024** `[PR]` — the "multiple perspectives"
  variant.

**Negative result the post should have inherited:**
- Smit, Grinsztajn, Duckworth, Barrett & Pretorius, *Should we be going MAD? A Look at
  Multi-Agent Debate Strategies for LLMs*, **ICML 2024** `[PR]`. Under matched compute budget,
  multi-agent debate **does not reliably beat self-consistency or simple ensembling**, and is
  markedly more hyperparameter-sensitive. Anthropic's "multiple perspectives … for higher
  confidence" (C21) is precisely the claim this paper fails to reproduce at fixed budget.
- Contrast: Li et al., *More Agents Is All You Need* (arXiv 2402.05120) `[PP]` finds that
  naive sampling-and-voting scales with agent count, with gains correlated to task difficulty.

**Synthesis — and the scope limit on the negative result.** Smit et al. tested *multi-turn
debate*, in which agents see and respond to each other across rounds. It does **not** test
independent parallel sampling with majority vote, which is what C23's literal wording
("running the same task multiple times to get diverse outputs") describes, and which
self-consistency `[PR]` supports well. So:

- **C23 as literally written (independent sampling + vote): supported.** `[PR]`
- **C21's "multiple perspectives" gloss, when implemented as debate or cross-talk: not
  supported at matched budget.** `[PR]`
- **Neither is supported *unconditionally*, because both scale cost linearly in k** and the
  post gives no cost caveat at all.

The failure mode the post never mentions is the one ensemble theory has known since
Dietterich 2000: samples from one model at one temperature have **correlated errors**, so the
diversity premise that makes voting work is exactly the premise least satisfied here.

---

### 3.7 — C25–C26: Orchestrator-workers

The pattern with the deepest and most-ignored ancestry — four separate schools converge here.

**S1 — Distributed AI:**
- Smith, *The Contract Net Protocol: High-Level Communication and Control in a Distributed
  Problem Solver*, **IEEE Transactions on Computers** C-29(12):1104–1113, 1980 `[CANON]`. A
  manager announces a task, contractors bid, the manager awards, and the contractor may
  recursively subcontract. This is C25 with a *negotiation* mechanism and an explicit
  task-allocation semantics. Anthropic's orchestrator assigns unilaterally — Contract Net
  would call that the degenerate case where bidding is skipped.
- Erman, Hayes-Roth, Lesser & Reddy, *The Hearsay-II Speech-Understanding System*, **ACM
  Computing Surveys** 12(2):213–253, 1980 `[CANON]`; Nii, *Blackboard Systems*, AI Magazine
  1986 `[CANON]`. The blackboard alternative: shared global working memory, opportunistic
  knowledge-source activation, **no central orchestrator**. Directly relevant to the
  context-sharing critique of multi-agent systems, since a blackboard *by construction* gives
  every worker full shared context.

**S4 — Hierarchical RL:**
- Dayan & Hinton, *Feudal Reinforcement Learning*, NIPS 5, 1992 `[CANON]` — managers set
  subgoals for sub-managers; explicitly the manager/worker abstraction.
- Sutton, Precup & Singh, *Between MDPs and Semi-MDPs: A Framework for Temporal Abstraction in
  Reinforcement Learning*, **Artificial Intelligence** 112(1–2):181–211, 1999 `[CANON]` — the
  options framework: an option is ⟨initiation set, policy, **termination condition**⟩. The
  termination condition is a first-class object. C34 (stopping conditions) is an option's β,
  under-specified.
- Dietterich, *Hierarchical RL with the MAXQ Value Function Decomposition*, JAIR 13:227–303,
  2000 `[CANON]`.

**S5 — Software architecture:** orchestration-vs-choreography in SOA `[CANON]`; the Master-
Worker pattern `[CANON]`.

**LLM-era instantiation:**
- Shen et al., *HuggingGPT*, **NeurIPS 2023** `[PR]` — LLM as controller dispatching to
  specialist models.
- Wu et al., *AutoGen*, **COLM 2024** `[PR]` — conversable-agent framework; group chat as
  orchestration.
- Hong et al., *MetaGPT*, **ICLR 2024** `[PR]` — encodes SOPs as role assignments in an
  assembly line. Notable because it is the academic form of "encode your procedure", which
  Anthropic later commercialises as Agent Skills.
- Li et al., *CAMEL*, **NeurIPS 2023** `[PR]` — role-playing communicative agents.

**The counter-evidence:**
- Cemri, Pan, Yang et al., *Why Do Multi-Agent LLM Systems Fail?*, **NeurIPS 2025 (Datasets &
  Benchmarks Track)** `[PR]`, arXiv 2503.13657. MAST: a 14-mode failure taxonomy in 3
  categories — (i) system/specification design, (ii) **inter-agent misalignment**, (iii) task
  verification. Built from expert annotation of 150 traces (κ = 0.88) and scaled to
  **MAST-Data, 1600+ annotated traces across 7 MAS frameworks**. Headline: most failures are
  *design* failures, not model-capability failures. Directly indicts naive C25 use.
- Cognition's *Don't Build Multi-Agents* (Walden Yan, 2025) `[IND]`: subagents that cannot see
  each other's work make silently conflicting decisions. This is the *exact* problem the
  blackboard architecture was invented to solve in 1980, and neither the post nor the blog
  cites it.

**Verdict.** C25 is a 1980 pattern with a 1992 RL formalisation, re-presented in 2024 without
either the negotiation semantics, the termination semantics, or the coordination-failure
literature. **The strongest single lineage finding in this document.**

---

### 3.8 — C27–C28: Evaluator-optimizer

**Ancestry.**
- Generate-and-test from classical AI `[CANON]`; actor-critic in RL `[CANON]`; the
  generator/discriminator split.
- **The verification asymmetry**: verifying a solution is often cheaper than producing one.
  Formalised for LLMs by Lightman et al., *Let's Verify Step by Step*, **ICLR 2024** `[PR]`,
  which shows process supervision (per-step feedback) substantially beats outcome supervision,
  and releases PRM800K. This is the theoretical justification for why C27 can work at all.

**LLM-era instantiation:**
- Madaan et al., *Self-Refine: Iterative Refinement with Self-Feedback*, **NeurIPS 2023**
  `[PR]` — one model as generator, feedback provider, and refiner; no training required.
- Shinn et al., *Reflexion*, **NeurIPS 2023** `[PR]` — verbal reinforcement into episodic
  memory across attempts.
- Gou et al., *CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing*,
  **ICLR 2024 (poster)** `[PR]` — critique **with external tools**, i.e. verification grounded
  outside the model. (Venue confirmed at cross-model review.)
- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, **NeurIPS 2023
  (D&B)** `[PR]` — the evaluator half of C27, with its documented pathologies: **position
  bias, verbosity bias, self-enhancement bias**, and limited reasoning ability.

**The decisive negative result:**
- Huang, Chen, Mishra, Zheng, Yu, Song & Zhou, *Large Language Models Cannot Self-Correct
  Reasoning Yet*, **ICLR 2024** `[PR]`. **Intrinsic** self-correction — revising using only the
  model's own capabilities, with no external signal — does not reliably improve reasoning and
  frequently degrades it. Apparent gains in earlier work came from oracle labels telling the
  model *when* to stop revising.
- Stechly, Valmeekam & Kambhampati, **ICLR 2025** `[PR]` — self-verification limitations on
  reasoning and planning tasks, same direction.

**This is the sharpest divergence between the post and the literature — but state it
precisely.** There are three regimes, not two, and the post's pattern sits in the middle one:

| Regime | Feedback source | Evidence |
|---|---|---|
| **R1 — intrinsic** | Same model, same context, "now check your answer" | Fails: Huang et al., ICLR 2024 `[PR]`; Stechly et al., ICLR 2025 `[PR]` |
| **R2 — separate-call evaluator, same model family** | A second LLM call with an evaluator prompt; no external oracle. **This is what the Anthropic diagram shows.** | Under-evidenced. Better than R1 because the evaluator is not conditioned on the generator's own reasoning trace, but it inherits the LLM-as-judge pathologies of Zheng et al., NeurIPS 2023 `[PR]` — position, verbosity and **self-enhancement** bias — and the last of these bites hardest when generator and evaluator share a model family. |
| **R3 — exogenous verifier** | Test suite, compiler, type checker, retrieved document, tool call, different model family, human | Works: CRITIC, ICLR 2024 `[PR]`; Lightman et al., ICLR 2024 `[PR]`; and the whole coding-agent result |

C28 states the precondition as "the LLM can provide such feedback" — a capability claim that
does not distinguish R2 from R3. The corrected precondition is a **grounding** claim: the
loop's value scales with how much of its feedback signal originates outside the generator. The
post's own examples straddle this without noticing — literary translation is R2 at best,
complex search with document checking is R3.

**Practical restatement, evidence-grounded:** the evaluator-optimizer loop works in proportion
to how much of its feedback is externally grounded. Literary translation (the post's own
example) is the *weakest* case, because the criterion is taste and the evaluator is the same
model family. Coding is the strongest case — which is exactly what C43 says, without noticing
that the same principle demotes its other example.

---

### 3.9 — C30–C37: The autonomous agent loop

**C32 — ground truth from the environment.** The load-bearing concept, and the one the post
gets most right.

- Ancestry: Harnad's symbol-grounding problem (1990) `[CANON]`; the sense-act loop `[CANON]`;
  RL's reward/transition feedback `[CANON]`.
- LLM-era: **ReAct** (ICLR 2023) `[PR]` is the algorithm. Yang et al., *SWE-agent*, **NeurIPS
  2024** `[PR]`, shows environment feedback quality is a first-class performance lever.
- The strong version of C32 — *the availability of environmental ground truth determines
  whether an agent is viable at all* — is what unifies C32, C43 and the evaluator-optimizer
  analysis above. **The post states this three times in three places without ever naming it as
  one principle.** Naming it is §7's G2.

**C35 — compounding errors.** Now formally characterised.
- Sinha, Arun, Goel, Staab & Geiping, *The Illusion of Diminishing Returns: Measuring Long
  Horizon Execution in LLMs*, **ICLR 2026** `[PR]`, arXiv 2509.09677. Key results: (i) with
  constant per-step accuracy p and no self-correction, completion probability over t steps is
  pᵗ, so the horizon achievable at success rate s is H_s(p) ≈ ln s / ln p — **superlinear in
  p** above ~70–80%; (ii) failures on lengthened simple tasks are *execution* failures, not
  reasoning failures, isolable by supplying the plan and knowledge; (iii) per-step accuracy
  **degrades as step count grows**, and (iv) **self-conditioning**: models become more
  error-prone when their context contains their own prior errors.

Result (iii) and (iv) are worse than Anthropic's C35. C35 says errors compound; the paper says
the *per-step error rate itself rises* with history length, so the true curve is worse than
pᵗ. Directly motivates compaction, context isolation, and error-scrubbing — and implies that
"just show the agent its mistakes" (a naive reading of C39/C27) is actively harmful.

**C33–C34 — human checkpoints and stopping conditions.** Deep HCI ancestry (S6), entirely
uncited:
- Sheridan & Verplank, *Human and Computer Control of Undersea Teleoperators*, MIT 1978
  `[CANON]` — the original **10 levels of automation**, from fully manual to fully autonomous,
  with intermediate levels defined by *who proposes, who vetoes, and who is informed*.
- Parasuraman, Sheridan & Wickens, *A Model for Types and Levels of Human Interaction with
  Automation*, **IEEE T-SMC-A** 30(3):286–297, 2000 `[CANON]` — automation applies
  independently to four stages (information acquisition, information analysis, decision
  selection, action implementation), each at its own level. **A single "autonomy dial" is the
  wrong model** — a well-designed agent can be fully autonomous in acquisition and fully
  manual in action implementation.
- Horvitz, *Principles of Mixed-Initiative User Interfaces*, **CHI 1999** `[CANON]` — when
  should the system act versus ask? Answered with expected-utility reasoning over the cost of
  interrupting versus the cost of acting wrongly. C33 poses this question and offers no
  criterion; Horvitz offers a criterion.
- LLM-era: Feng, McDonald & Zhang, *Levels of Autonomy for AI Agents*, Knight First Amendment
  Institute / arXiv 2506.12469, 2025 `[PP]` — five levels indexed by the **user's role**:
  operator, collaborator, consultant, approver, observer. Argues autonomy level is a *design
  decision separable from capability*. This is the modern restatement of Sheridan & Verplank
  for LLM agents and is the reference C33 should have.
- Also relevant to the 45-year-old literature: **automation-induced complacency** and the
  **out-of-the-loop performance problem** — humans supervising reliable automation lose the
  situational awareness needed to intervene when it fails. C45 ("human review remains
  crucial") assumes a reviewer who is both attentive and competent to review; human-factors
  research says reliable automation systematically destroys both. **Unaddressed anywhere in
  the agent literature I surveyed** — see §7, G4.

**C36 — sandboxing and guardrails.** Ancestry: defence in depth `[CANON]`; Reason's Swiss
cheese model of accident causation (1990) `[CANON]`; runtime verification `[CANON]`. LLM-era:
Llama Guard-family classifiers, NeMo Guardrails' input/dialog/retrieval/execution/output rails,
Constitutional Classifiers `[IND]`/`[PP]`. Formal-guarantee work exists only at preprint stage
as of 2026-07.

---

### 3.10 — C38–C40: The three principles under scrutiny

**C38 — Simplicity.** Supported. See §3.2; Kapoor et al. `[PR]` is the citation.

**C39 — Transparency ("explicitly showing the agent's planning steps"). Contested, and this is
the weakest principle in the post.**

The claim conflates two things: *displaying* the plan and the plan being *the reason for the
behaviour*. The faithfulness literature says these come apart:

- Turpin, Michael, Perez & Bowman, *Language Models Don't Always Say What They Think:
  Unfaithful Explanations in Chain-of-Thought Prompting*, **NeurIPS 2023** `[PR]`. CoT
  explanations systematically misrepresent the true cause of a prediction. Injecting a biasing
  feature (e.g. reordering options so the answer is always "(A)") changes the answer while the
  stated reasoning never mentions the bias.
- Lanham et al., *Measuring Faithfulness in Chain-of-Thought Reasoning*, Anthropic 2023 `[IND]`
  `[PP]`. Faithfulness varies enormously by task, and — the uncomfortable finding — **larger,
  more capable models produce less faithful reasoning on most tasks**. Tests: early answering,
  adding mistakes, paraphrasing, filler tokens.

So a displayed plan is a *user-experience* artifact and an *auditability* artifact, but not
reliably a *mechanistic* one. Worse, it interacts badly with the self-conditioning result from
Sinha et al. `[PR]`: keeping a visible, growing trace of prior steps in context is precisely
the condition that raises per-step error rate.

The honest restatement of C39: **show planning steps for human oversight and debuggability
(the AI Chains, CHI 2022 argument `[PR]`), not because they explain the model.** Anthropic's
own research group published the evidence for this caveat, and the engineering post does not
carry it.

**C40 — ACI.** Strongly supported. See §3.12.

---

### 3.11 — C41–C45: The domain-fit appendix

**C41–C42 — customer support.** The uncited ancestry is task-oriented dialogue systems (S6/S7):
frame-based dialogue (GUS, Bobrow et al. 1977) `[CANON]`; POMDP-based statistical dialogue
management (Young et al., Proc. IEEE 2013) `[CANON]`; MultiWOZ (EMNLP 2018) `[PR]`. The
"conversation + API call + database state change" architecture is thirty years old; what
changed is that the dialogue policy is now a prompt rather than a learned POMDP policy.

Modern evaluation anchor:
- Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains*,
  **ICLR 2025** `[PR]`, arXiv 2406.12045. Retail and airline domains, LLM-simulated users,
  policy documents, database-state-based success judgement. **Introduces pass^k** ("all k
  attempts succeed") against the prevailing pass@k, precisely to expose the reliability
  collapse that C42's outcome-based pricing would actually be exposed to.
- Barres et al., *τ²-bench* (arXiv 2506.07982) `[PP]` — dual control, where user and agent both
  call tools; adds telecom.

**C42 is a stronger claim than it looks**: outcome-based pricing is only rational if pass^k
reliability is high, because the vendor absorbs every failed attempt. τ-bench exists because
that number is much lower than pass@1 suggests.

**C43–C45 — coding agents.** The correct generalisation of C43 is the verification-asymmetry
principle (§3.9): coding works because a compiler and a test suite are *free, fast, external
verifiers*. Anchors: SWE-bench (Jimenez et al., **ICLR 2024** `[PR]`); SWE-agent (**NeurIPS
2024** `[PR]`).

Counterweight for C45's optimism about deployment readiness:
- Xu et al., *TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks*,
  **NeurIPS 2025 (D&B)** `[PR]`, arXiv 2412.14161. A self-hosted simulated software company:
  175 professional tasks, browsing, coding, and communication with simulated colleagues. Best
  agent autonomously completes **~30%** of tasks. Simple tasks yes; long-horizon tasks no.

---

### 3.12 — C46–C50: The ACI school

**The academic anchor is unambiguous and peer-reviewed:**
- Yang, Jimenez, Wettig, Lieret, Yao, Narasimhan & Press, *SWE-agent: Agent-Computer Interfaces
  Enable Automated Software Engineering*, **NeurIPS 2024** `[PR]`, arXiv 2405.15793,
  OpenReview `mXpq6ut8J3`. Thesis: **LM agents are a new class of end user with their own needs
  and abilities, and deserve purpose-built interfaces**. Interface design — not prompt, not
  model — is shown to be a dominant performance lever. This is C40/C46 with an ablation.

**Pre-LLM ancestry (S6 + S8):**
- Gibson's affordances (1979) and Norman's *The Design of Everyday Things* (1988/2013)
  `[CANON]` — affordances, signifiers, constraints, and **forcing functions**. C46's "put
  yourself in the model's shoes" is user-centred design with a non-human user; C50 is a forcing
  function.
- **Shigeo Shingo**, *Zero Quality Control: Source Inspection and the Poka-Yoke System*
  (Productivity Press, English translation 1986) `[CANON]`, from the Toyota Production System.
  The doctrine is stronger than Anthropic's use of it: poka-yoke is *source inspection* —
  prevent the defect at the moment of creation rather than detect it downstream. Applied
  properly to C50, this means: do not validate the agent's arguments after the call and return
  an error (downstream inspection); make the malformed argument **unrepresentable** in the
  schema (source inspection). Anthropic's absolute-path example is genuine source inspection;
  most production "poka-yoke" tool design is actually downstream inspection wearing the name.
- Reason, *Human Error* (1990) `[CANON]` — the slips/lapses/mistakes/violations taxonomy, and
  the argument that error-tolerant design beats exhorting the operator to be careful. This is
  the exact argument for C46's "more time optimizing tools than the overall prompt".

**Empirical evidence on tool documentation quality — substantial and mostly recent:**
- Qin et al., *ToolLLM*, **ICLR 2024** `[PR]` — 16k+ real APIs; documentation heterogeneity is
  named as a core difficulty; average tool documentation in ToolBench ≈ 2,530 tokens, much of
  it noise that degrades retrieval and selection.
- Li et al., *API-Bank*, **EMNLP 2023** `[PR]` — 73 tools, 314 dialogues, 753 calls; evaluates
  planning/retrieving/calling separately.
- *Berkeley Function Calling Leaderboard (BFCL)* — AST-based structural correctness rather than
  string match; multi-turn and parallel-call categories `[PR]` `[UNVER on venue]`.
- Consistent finding across this literature: **missing or wrong parameter descriptions hurt
  more than missing function descriptions**, and removing code examples from documentation
  causes the largest single accuracy drop observed (reported drops from the 0.66–0.82 band to
  0.22–0.39 in one controlled study) `[PP]`. This is direct quantitative support for C46 and
  the strongest evidence in the post's favour anywhere in the appendices.

**Anthropic's own follow-up.** *Writing effective tools for agents* (2025) `[IND]` extends C46
with tool consolidation, response-format control, and token efficiency — covered forward in
`research.md`.

---

### 3.13 — Where these lineages break

*Added after cross-model review, which correctly pressed on the difference between intellectual
descent and surface analogy. Every mapping in §3 is a claim about **what problem the pattern
solves**, not about mechanism. The mechanisms differ sharply, and the differences are
themselves informative — each one is a design affordance the ancestor has and the LLM version
has thrown away.*

| Mapping | The ancestor's mechanism | What the LLM version actually does | What was lost |
|---|---|---|---|
| Orchestrator-workers ← **Contract Net (1980)** | Decentralised, market-based: task announcement → bids → award → recursive subcontracting. Control is distributed; the manager evaluates competing bids. | A central LLM decomposes and dispatches unilaterally. No announcement, no bid, no award. | **Bidding as capability discovery.** Contract Net's manager does not need to know which worker is competent — the bid reveals it. The LLM orchestrator must guess worker competence from a prompt, and there is no mechanism to correct a bad guess. |
| Orchestrator-workers ← **Feudal RL (1992)** | Fixed abstraction hierarchy; managers set explicit subgoals; **reward hiding** — workers are reinforced for satisfying their manager's subgoal irrespective of the super-goal. Learned. | Zero-shot prompt dispatch. No reward signal, no learned decomposition, no hierarchy discipline. | **Reward hiding as a specification device.** Feudal RL's insight is that a worker should be judged *only* on its subgoal. The LLM analogue — a subagent evaluated only against its brief — is exactly the property that produces MAST's inter-agent misalignment when the brief is wrong, and nobody designs for it explicitly. |
| Routing ← **MoE (Jacobs et al. 1991)** | Gate and experts trained **jointly, end-to-end**; the gate learns soft assignment from expert loss residuals; experts specialise *because* the gate routes to them. | An uncalibrated zero-shot LLM classifier prompt in front of independently-authored downstream prompts. No joint optimisation, no calibration, no co-adaptation. | **The gate/expert co-adaptation loop.** In MoE, gate and experts are fitted to each other. In the LLM pattern they are authored separately by a human, which is why misroute rate is both the dominant error term and never instrumented (→ G5). |
| Poka-yoke tools ← **Shingo (source inspection)** | The defect is made **physically impossible** — asymmetric pins, fixtures that will not seat wrong. | Under free-form decoding, the model still emits any token sequence; a schema parser rejects it afterwards. That is **downstream detection wearing the name.** | **True source inspection is available and rarely used:** constrained decoding — grammar-constrained or JSON-schema-constrained sampling — makes the malformed argument unrepresentable *at generation time*. This is the sharpest reframing in this document, and it converts G6 from a wording study into a mechanism study. |
| Workflow↔agent ← **Three-layer architectures (Gat 1998)** | The layers exist because of a **hard time-scale separation**: millisecond sensorimotor loops cannot wait on second-scale symbolic search. | Both "workflow" and "agent" run in the same discrete, high-latency generation engine. A Python `while` loop around an API call is not a sub-symbolic reactive layer. | **The latency argument does not transfer.** What does transfer is the *control-authority* argument: 3T separates who may override whom, and that separation (hooks and hard stops overriding the tool loop, which overrides the plan) is real in modern harnesses and unnamed in the post. G1 should be framed on control authority, **not** on time constants. |

**The general form of the finding:** in every case the pre-LLM ancestor had a *mechanism* —
bidding, reward hiding, joint training, physical impossibility, priority-based override — and
the LLM version replaced that mechanism with a prompt. The lineages are real as problem
statements. They are aspirational as mechanisms. **The gap between the two is where most of
this document's research proposals live.**

---

## §4. The academic reception of the post itself

The post is now an object of study, not just a source.

| Work | Status | Position on the post |
|---|---|---|
| Liu, Lo, Lu, Zhu, Zhao, Xu, Harrer & Whittle, *Agent Design Pattern Catalogue*, **Journal of Systems and Software** vol. 220, 2025 (arXiv 2405.10467) | `[PR]` | The peer-reviewed counterpart, and it **predates** the Anthropic post (May 2024). 18 architectural patterns with context/forces/trade-offs and a decision model, in the proper software-architecture pattern-language form. Anthropic's five patterns are a subset presented without forces or trade-offs. **If you need a citable pattern catalogue, cite this, not the blog.** |
| Xia, Liu, Lu, Zhu, Sejdinovic & Xu, *AgentOps Pattern Catalogue* (SSRN) | `[PP]` | Operations/observability patterns; the missing operational half. |
| Huang & Zhou, *A Two-Dimensional Framework for AI Agent Design Patterns: Cognitive Function and Execution Topology*, arXiv 2605.13850, 2026 `[UNVER on submission date — the fetched page reported "March 2026" but the identifier encodes May 2026; treat the ID as authoritative]` | `[PP]` | **The sharpest published critique.** Argues Anthropic's taxonomy captures only *execution topology* — how data flows — and is therefore ambiguous: "the same Orchestrator-Workers topology can implement Plan-and-Execute, Hierarchical Delegation, or Adversarial Verification — three patterns with fundamentally different failure modes." Proposes a 7×6 matrix (cognitive function × topology) → 28 patterns. Maps Anthropic's five as: chaining = Chain+sequential reasoning; routing = Route+action selection; parallelization = Parallel; orchestrator-workers = Orchestrate (multiple patterns); evaluator-optimizer = Loop+reflection. |
| Roitman, *The Hitchhiker's Guide to Agentic AI: From Foundations to Systems*, arXiv 2606.24937 (Jun 2026) | `[PP]` | Full-stack synthesis positioning the patterns inside memory architectures, harness design, MCP, and multi-agent topologies. |
| The 2026 **"agent harness"** literature — e.g. *From Question Answering to Task Completion: A Survey on Agent System and Harness Design* (arXiv 2606.20683); *Architectural Design Decisions in AI Agent Harnesses* (arXiv 2604.18071); *Harness Engineering for Agentic AI Coding Tools* (arXiv 2602.14690); *Code as Agent Harness* (arXiv 2605.18747) | `[PP]` | An entire emerging subfield whose organising claim is that **harness design, not model choice, determines production reliability** — the scaled-up version of the post's C37/C40. Layered taxonomies (7-layer ETCLOVG variants) are proposed but not yet converged; treat specific layer schemes as unsettled. |
| Spring AI, LangChain, and numerous SDKs shipping the five patterns as named APIs | `[IND]` | The taxonomy has become de-facto API vocabulary, which entrenches it beyond its evidential support. |

**The core reception finding:** a peer-reviewed pattern catalogue with proper trade-off analysis
existed *seven months before* the blog post and is cited a small fraction as often. Adoption
followed vendor authority, not evidence quality.

---

## §5. Where the post is wrong, outdated, or under-specified as of 2026-07-27

| # | Claim | Status | Basis |
|---|---|---|---|
| 1 | Evaluator-optimizer works "when the LLM can provide such feedback" (C28) | **States a capability precondition where the evidence demands a grounding precondition** | Huang et al., ICLR 2024 `[PR]` kills regime R1; Zheng et al., NeurIPS 2023 `[PR]` limits R2; CRITIC + Lightman `[PR]` support R3. See the R1/R2/R3 table in §3.8. The critique targets ungrounded loops, **not** the pattern as such. |
| 2 | Parallelization/voting gives "higher confidence results" (C21) | **Cost-unqualified; and the "multiple perspectives" gloss is unsupported at matched budget** | Smit et al., ICML 2024 `[PR]` refutes *debate*, not independent-sample voting; self-consistency `[PR]` supports the literal C23. Correlated errors (Dietterich 2000 `[CANON]`) are the unmentioned failure mode for both. |
| 3 | "Prioritize transparency by showing planning steps" (C39) | **Sound as an operational principle; unsound if read as explanation** | Turpin et al., NeurIPS 2023 `[PR]`; Lanham et al. `[IND]`. The auditability/debuggability justification (AI Chains, CHI 2022 `[PR]`) survives intact and is the one to state. |
| 4 | Compounding errors (C35) | **Understated** | Sinha et al., ICLR 2026 `[PR]`: per-step accuracy itself degrades with history, plus self-conditioning on own errors. |
| 5 | Workflow vs. agent as a binary/spectrum (C2–C4) | **Wrong shape** | S2's hybrid three-layer architectures `[CANON]`: real systems are layered, not positioned on a dial. |
| 6 | Single "memory" in the augmented LLM (C12) | **Under-typed** | CoALA `[PR]`: memory must be typed; retrieval policy follows type. |
| 7 | Routing precondition "where classification can be handled accurately" (C18) | **Circular, no method given** | Classical MoE `[CANON]` learns the gate; the post's gate is an unmeasured prompt. |
| 8 | Human review as the safety backstop (C45) | **Assumes an attentive reviewer** | Human-automation literature `[CANON]`: reliable automation induces complacency and out-of-the-loop degradation. |
| 9 | Framework list (C8/C9) | **Superseded and silently rewritten** | See §0.2. |
| 10 | SWE-bench Verified as the agent yardstick (C44) | **Saturated and contaminated** | See `research.md` §4. |

**What the post gets right, and deserves credit for:** C5 (simplicity, `[PR]`-supported by
Kapoor et al.), C32 (environmental ground truth — the correct central insight), C37 and
C40/C46 (tool/ACI design as the dominant lever, `[PR]`-supported by SWE-agent and the
tool-documentation literature), C43 (verifiability explains domain fit), and C29
(composability). That is a strong hit rate for a document with no reported experiments.

---

## §6. Concept → school → canonical citation (quick reference)

| Concept | Owning school | Single best pre-LLM citation | Single best LLM-era citation |
|---|---|---|---|
| Agent / agentic system (C1–C3) | S1 | Wooldridge & Jennings 1995 `[CANON]` | CoALA, TMLR `[PR]` |
| Workflow↔agent spectrum (C4) | S2 | Gat, *On Three-Layer Architectures* 1998 `[CANON]` | — (gap, see G1) |
| Simplicity (C5) | S5/S9 | Sculley et al., NIPS 2015 `[PR]` | Kapoor et al., TMLR `[PR]` |
| Augmented LLM (C12) | S3 | — | CoALA `[PR]`; ReAct, ICLR 2023 `[PR]` |
| Retrieval (C12) | S7 | — | Lewis et al., NeurIPS 2020 `[PR]` |
| Tools (C12–C14) | S7 | — | Toolformer, NeurIPS 2023 `[PR]` |
| Memory (C12) | S3 | Soar / ACT-R `[CANON]` | Generative Agents, UIST 2023 `[PR]` |
| Prompt chaining (C16) | S6/S7 | van der Aalst et al. 2003 `[CANON]` | **AI Chains, CHI 2022** `[PR]`; Least-to-Most, ICLR 2023 `[PR]` |
| Programmatic gate (C17) | S5/S10 | Workflow Patterns 2003 `[CANON]` | — |
| Execution semantics of all patterns (C16–C29) | S10 | **Harel, Statecharts, Sci. Comput. Program. 1987** `[CANON]`; Petri/workflow nets `[CANON]` | agent-harness preprints, 2026 `[PP]` |
| Checkpoint / resume / retry | S10 | Statechart history states `[CANON]`; durable execution `[CANON]` | — (gap) |
| Routing (C18–C20) | S7/S5 | **Jacobs et al. 1991** `[CANON]`; Content-Based Router 2003 `[CANON]` | RouteLLM `[PP]` |
| Sectioning (C22) | S5 | Scatter-Gather (EIP 2003); MapReduce, OSDI 2004 `[CANON]` | — |
| Voting (C23) | S7 | Dietterich, MCS 2000 `[CANON]` | Self-Consistency, ICLR 2023 `[PR]`; *contra* Smit et al., ICML 2024 `[PR]` |
| Guardrail screening (C24) | S8 | Defence in depth; Reason 1990 `[CANON]` | Llama Guard / NeMo Guardrails `[IND]` |
| Orchestrator-workers (C25) | S1/S4 | **Contract Net, Smith 1980** `[CANON]`; Feudal RL 1992 `[CANON]` | AutoGen, COLM 2024 `[PR]`; *contra* MAST, NeurIPS 2025 `[PR]` |
| Evaluator-optimizer (C27) | S7 | Actor-critic; generate-and-test `[CANON]` | Self-Refine, NeurIPS 2023 `[PR]`; *contra* Huang et al., ICLR 2024 `[PR]` |
| Ground truth from env. (C32) | S2/S4 | Harnad 1990; sense-act loop `[CANON]` | ReAct, ICLR 2023 `[PR]`; SWE-agent, NeurIPS 2024 `[PR]` |
| Human checkpoints (C33) | S6 | **Sheridan & Verplank 1978**; Horvitz, CHI 1999 `[CANON]` | Levels of Autonomy, arXiv 2506.12469 `[PP]` |
| Stopping conditions (C34) | S4 | Options framework, AIJ 1999 `[CANON]` | — (gap) |
| Compounding errors (C35) | S9 | Reliability theory `[CANON]` | Illusion of Diminishing Returns, ICLR 2026 `[PR]` |
| Transparency (C39) | S6 | Norman 1988 `[CANON]` | *contra* Turpin et al., NeurIPS 2023 `[PR]` |
| ACI (C40, C46) | S6/S8 | Norman 1988; Shingo 1986 `[CANON]` | **SWE-agent, NeurIPS 2024** `[PR]` |
| Poka-yoke tools (C50) | S8 | **Shingo 1986** `[CANON]` | Tool-doc studies `[PP]` |
| Customer support fit (C41) | S7 | POMDP dialogue, Proc. IEEE 2013 `[CANON]` | τ-bench, ICLR 2025 `[PR]` |
| Coding fit (C43) | S9 | — | SWE-bench, ICLR 2024 `[PR]`; TheAgentCompany, NeurIPS 2025 `[PR]` |

---

## §7. Research gaps worth a paper

Derived from the mismatches above; each is stated as a testable claim.

**G1 — The layered-architecture reframing.** *Reframed after review: on **control authority**,
not on time constants (see §3.13).* *Claim: LLM agent systems that explicitly separate a
deliberative layer (plan), an executive layer (the tool loop with retry/repair), and a reactive
layer (hooks, guardrails, hard stops) with a defined override order outperform both "pure
workflow" and "pure agent" systems at matched cost, and the margin grows with horizon length.*
No one has ported the 3T argument to LLM agents. Cheap CPU-feasible test: same task suite,
three harness configurations, measure pass^k and cost. **Highest-value gap in this document**
— and the cross-model reviewer independently selected it as the one to pursue, on the grounds
that it replaces a false binary with a concrete, implementable architecture.

**G2 — Verifier availability as the deciding variable.** *Claim: the presence, latency, and
fidelity of an external verifier predicts agent success better than model capability or
architecture choice.* Unifies C32, C27/C28, C43. Testable by holding the model fixed and
varying verifier quality (full test suite → partial → LLM judge → none) across the same tasks.
Would give the field the *actual* selection rule the post gestures at.

**G3 — Head-to-head evaluation of the five patterns.** No controlled study comparing prompt
chaining / routing / parallelization / orchestrator-workers / evaluator-optimizer on a shared
task suite under matched token budget with pass^k reporting was found in this pass. The
taxonomy is universally taught and never benchmarked. Straightforwardly CPU-feasible with
small hosted models. *Review note: the cross-model reviewer challenged this absence claim and
offered a counter-citation, which was checked and found to be fabricated (see §10). The claim
stands, but a dedicated systematic search — not a keyword sweep — should precede any submission
that asserts novelty here. Lowest-novelty gap on this list regardless; treat it as the control
experiment inside G1 or G2 rather than a paper of its own.*

**G4 — Automation complacency in agent supervision.** Forty-five years of human-factors
evidence says reliable automation destroys the supervisor's ability to catch its failures.
C45 depends on human review. *Claim: reviewer catch-rate for agent-introduced defects declines
measurably as agent reliability rises.* Requires a human study; high novelty, directly
policy-relevant.

**G5 — Router error as an unmeasured failure surface.** *Claim: in production routing
workflows, misroute rate is the dominant error term and is almost never instrumented.* Cheap
to measure; likely to be a strong negative result against naive C18.

**G6 — Source inspection vs. downstream inspection in tool design.** *Sharpened after review.*
Shingo's distinction has a precise mechanical analogue in LLM tool use that the ACI literature
has not exploited: **constrained decoding** (grammar- or JSON-schema-constrained sampling)
makes a malformed argument *unrepresentable at generation time* — genuine source inspection —
whereas post-call schema validation with an error message back to the model is downstream
detection. Most systems that call themselves poka-yoke are the latter.
*Claim: for a fixed tool surface, constrained-decoding source inspection reduces per-step error
and total tokens more than an equivalently informative downstream validation loop, and the gap
widens with task horizon (because each downstream rejection injects an error into context and
triggers the self-conditioning effect of Sinha et al.).* Directly extends the SWE-agent ACI
result with a mechanism rather than a wording guideline. CPU-feasible with small local models
plus a constrained-decoding library.

**G7 — The blackboard alternative to orchestrator-workers.** Cognition's context-sharing
critique is exactly the problem Hearsay-II solved in 1980. *Claim: a shared-blackboard
multi-agent design exhibits fewer MAST inter-agent-misalignment failures than an
orchestrator-workers design at matched token cost.* Some 2025–2026 preprints have begun this;
none with MAST as the dependent measure.

---

## §8. Caveats on this document

- Every `[PR]` tag reflects a venue attribution seen in this pass's sources. Items still marked
  `[UNVER]` — BFCL venue; Hybrid LLM venue; PromptChainer exact venue form; the arXiv
  2605.13850 submission date; the exact revision date of the Anthropic post — must be checked
  against the primary record before appearing in a submission bibliography. (Gou et al. CRITIC
  = ICLR 2024 was resolved at review and is no longer `[UNVER]`.)
- Three citations were challenged at cross-model review and **verified as originally written**:
  the author order of arXiv 2405.10467 (Yue Liu is first author — confirmed against the arXiv
  abstract page), the Sapkota et al. *Information Fusion* placement (DOI
  10.1016/j.inffus.2025.103599 located), and the ICLR 2026 status of arXiv 2509.09677 (a
  September 2025 submission is exactly on the ICLR 2026 cycle). See §10.
- Pre-LLM `[CANON]` citations (Smith 1980, Jacobs 1991, Sheridan & Verplank 1978, Shingo 1986,
  Erman et al. 1980, Sutton/Precup/Singh 1999, Gat 1998, Norman 1988, Reason 1990) are recalled
  and corroborated by secondary sources located in this pass, not read in full here. Page and
  volume numbers should be verified at citation time.
- 2026-dated arXiv identifiers (2602.*, 2604.*, 2605.*, 2606.*, 2607.*) are recent preprints
  with no acceptance record; the "agent harness" layer taxonomies in particular are unsettled
  and mutually inconsistent. Cite them as evidence that a subfield exists, not for specific
  numbers.
- The quantitative tool-documentation figures (2,530-token average; 0.66–0.82 → 0.22–0.39 drop
  without code examples) come from `[PP]` sources via search-result summaries and were not read
  in the original. Verify before quoting.
- No claim in this document rests on running an experiment; it is a literature map.

---

## §9. Corrections and additions to `research.md`

| Item | `research.md` says | Corrected status |
|---|---|---|
| τ-bench (Yao et al., 2406.12045) | "preprint" | **ICLR 2025** (poster) `[PR]` |
| MAST (Cemri et al., 2503.13657) | "NeurIPS 2025 (poster)"; ">200 execution traces" | **NeurIPS 2025 Datasets & Benchmarks Track**; taxonomy built from **150** expert-annotated traces (κ=0.88), scaled to **MAST-Data: 1600+ traces across 7 frameworks** |
| *Illusion of Diminishing Returns* (2509.09677) | "submitted to ICLR 2026 / treat as preprint" | **ICLR 2026** `[PR]` — promote to peer-reviewed; also add findings (iii) per-step accuracy degrades with step count and (iv) self-conditioning |
| TheAgentCompany | not present | **NeurIPS 2025 D&B** `[PR]`; ~30% autonomous completion on 175 professional tasks — add as the reality check on deployment claims |
| Anthropic post version | treated as a stable 2024 reference | Framework list silently revised; pin version + access date |

**Additions to make to `research.md`'s framing:** the ACI section (§6 there) should cite Shingo
1986 and Norman 1988 as the doctrinal source of poka-yoke rather than treating it as an
Anthropic coinage; and the multi-agent section (§1 there) should note that Cognition's
context-sharing argument restates the 1980 blackboard rationale.

---

## §10. Review log

**Round 1 — 2026-07-27.** Executor: Claude (`claude-opus-5`). Reviewer: Gemini via the
`gemini-review` MCP bridge, resolved model id **`gemini-3.6-flash`**, backend `api`, 58.3 s.
`review_independence: cross-model`. The complete artifact was passed verbatim; no summary,
excerpt, or pre-diagnosis was supplied. Trace:
`.aris/traces/lineage-review/2026-07-27_run01/`. `acceptance_status: accepted_with_revisions`.

**Accepted and applied (9):**

1. Missing school — formal state machines, Statecharts (Harel 1987), Petri/workflow nets → new
   **S10** in §2, plus rows in §6. The strongest single omission found.
2. Poka-yoke ← Shingo breaks down without **constrained decoding**; post-call schema validation
   is downstream detection → §3.13 and a rewritten, much stronger **G6**.
3. Contract Net's bidding and Feudal RL's reward-hiding are absent from the LLM version →
   §3.13.
4. MoE's gate/expert **joint training** is absent from prompt-based routing → §3.13.
5. The 3T analogy rests on a time-scale separation that does not transfer; reframe on **control
   authority** → §3.13 and **G1** rewritten.
6. The Huang et al. self-correction result kills regime R1, not the evaluator-optimizer pattern
   as such → **R1/R2/R3 table** added to §3.8; §5 row 1 rewritten.
7. Smit et al. refutes multi-turn *debate*, not independent-sample voting → §3.6 synthesis and
   §5 row 2 rewritten.
8. The CoT-faithfulness critique does not touch the *operational* case for showing planning
   steps → §3.10 already held this position; §5 row 3 rewritten to say so plainly.
9. §0.2's "silently revised" framing insinuated bad faith where routine documentation
   maintenance explains the change → reframed; the methodological point (pin the version) kept.

**Rejected after verification (3) — all three were reviewer errors:**

| Reviewer claim | Verification | Outcome |
|---|---|---|
| Author order of arXiv 2405.10467 is wrong; "lead authors are Qinghua Lu and Xiwei Xu" | Fetched the arXiv abstract page: author order is **Yue Liu, Sin Kit Lo, Qinghua Lu, Liming Zhu, Dehai Zhao, Xiwei Xu, Stefan Harrer, Jon Whittle** | Rejected; original correct |
| Sapkota et al. in *Information Fusion* vol. 126 is "hallucinated or misattributed", confidence 90% | DOI **10.1016/j.inffus.2025.103599** and ScienceDirect PII **S1566253525006712** both located | Rejected; original correct |
| G3's absence claim is false — counter-cites "Wang et al., *To Agent or Not to Agent?*, arXiv:2410.03816" | arXiv **2410.03816** is *Modeling and Analysis of Spatial and Temporal Land Clutter Statistics in SAR Imaging Based on MSTAR Data*. No paper by that title was found. | **Rejected — the reviewer's counter-citation is fabricated.** G3 stands, with a caveat added. |

The reviewer additionally asserted that a September-2025 arXiv preprint "cannot" hold ICLR 2026
status. This is wrong on the conference timeline (ICLR 2026 submissions closed September 2025;
decisions issued early 2026; the conference precedes this document's date). No change made.

**Standing lesson for this project:** a fabricated counter-citation delivered with high stated
confidence is exactly the failure mode this document's §3.8 predicts for regime R2 — an
evaluator with no exogenous grounding. Every reviewer-supplied citation was checked against a
primary source before acceptance, and one in three of the bibliographic challenges was wrong.
Do not apply reviewer findings unverified.

---

*Compiled 2026-07-27. Sources: the live Anthropic post (fetched twice, verbatim-quoted), plus
targeted literature search across arXiv, OpenReview, NeurIPS/ICML/ICLR/CHI/ACL proceedings,
ACM DL, SpringerLink, and ScienceDirect. Cross-model review: §10.*
