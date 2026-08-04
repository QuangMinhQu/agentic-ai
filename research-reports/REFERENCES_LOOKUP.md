# References Quick-Lookup

**Companion to:** `THUAT_NGU_KHAI_NIEM_AGENTIC.md` · **Compiled:** 2026-07-29
**Scope:** every source cited in the terminology document, resolved to the fullest
form recorded in this project's source documents
(`building-effective-agents-academic-lineage.md`, `skills-evidence-report.md`,
`BAO_CAO_TONG_HOP_VI.md`). This file is bibliographic only — verdicts and findings
stay in the terminology document.

## How to look things up

1. **You know the name** ("Voyager", "Smit", "Contract Net") → **Table 1**, alphabetical A–Z.
2. **You are reading a section** of the terminology doc and want its sources → **Table 2** (§ → keys).
3. **You need a blog, standard, or date** (non-academic) → **Table 3**.
4. **Before citing anything in a formal document** → read *Verification status* at the end.

## Reliability labels (same as the terminology doc)

| Label | Meaning |
|---|---|
| `CANON` | Pre-LLM classic, decades of citations |
| `PR` | Peer-reviewed at a reputable venue (ICLR/NeurIPS/ICML/CHI/TMLR/JSS…) |
| `PP` | arXiv preprint, not yet accepted — low reliability |
| `IND` | Vendor blog/docs — practice evidence, not scholarship |

---

## Table 1 — Academic references (A–Z)

| Key | Full citation | Tier | In § | Role |
|---|---|---|---|---|
| Adaptation of Agentic AI | arXiv 2512.16301 | PP | 8 (background, not named in doc) | Taxonomy of agent adaptation |
| AI Chains | Wu, Terry & Cai, *AI Chains: Transparent and Controllable Human-AI Interaction by Chaining LLM Prompts*, CHI 2022 | PR | 2.1, 4.2 | Named prompt chaining 2.5 yrs before the blog; user study |
| AutoGen | Wu et al., *AutoGen*, COLM 2024 | PR | 2.5 | Conversable-agent framework |
| Brooks 1986 | Brooks, *A Robust Layered Control System for a Mobile Robot*, IEEE J. Robotics and Automation, 1986 | CANON | 1.4 | Subsumption architecture; reactive side of the debate |
| CAMEL | Li et al., *CAMEL*, NeurIPS 2023 | PR | 2.5 | Role-playing communicative agents |
| Chain-of-Thought | Wei et al., *Chain-of-Thought Prompting*, NeurIPS 2022 | PR | 2.1 | Reasoning-side ancestor of chaining |
| CoALA | Sumers, Yao, Narasimhan & Griffiths, *Cognitive Architectures for Language Agents*, TMLR, arXiv 2309.02427 | PR | 1.5, 1.8, 5.1, 5.2 | Typed memory (working/episodic/semantic/procedural) |
| Contract Net | Smith, *The Contract Net Protocol: High-Level Communication and Control in a Distributed Problem Solver*, 1980 | CANON | 2.5, 9.2 | Bidding = capability discovery; orchestrator ancestor |
| CRITIC | Gou et al., *CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing*, ICLR 2024 | PR | 2.6, 3.2, 9.1 | Evidence for R3 (exogenous verifier) |
| Dayan & Hinton 1992 | Dayan & Hinton, *Feudal Reinforcement Learning*, NIPS 5, 1992 | CANON | 2.5 | Reward hiding; managers set subgoals |
| Decomposed Prompting | Khot et al., *Decomposed Prompting: A Modular Approach for Solving Complex Tasks*, ICLR 2023 | PR | 2.1 | Modular task decomposition |
| Dietterich 2000 | Dietterich, *Ensemble Methods in Machine Learning*, MCS 2000 | CANON | 2.4 | Ensembles need accurate AND diverse members |
| FIPA | FIPA agent-communication standards (1990s–2000s) | CANON | 1.6 | Nearest ancestor of MCP (agent interop) |
| Franklin & Graesser 1997 | Franklin & Graesser, *Is it an Agent, or Just a Program? A Taxonomy for Autonomous Agents*, 1997 | CANON | 1.1, 1.3 | Agent = pursues its own agenda test |
| From Anatomy to Smells | arXiv 2607.01456 | PP | 8.5 | 26 skill smells; >99% of 238 SKILL.md have ≥1 |
| FrugalGPT | Chen, Zaharia & Zou, *FrugalGPT*, arXiv 2305.05176 | PP | 2.2 | LLM cascades with early exit |
| Gat 1998 | Gat, *On Three-Layer Architectures*, in *Artificial Intelligence and Mobile Robots*, 1998 | CANON | 1.4, 9.2 | Resolved deliberative-vs-reactive with hybrid layers |
| Generative Agents | Park et al., *Generative Agents: Interactive Simulacra of Human Behavior*, UIST 2023 | PR | 1.5 | Memory-stream agent simulacra |
| Gibson 1979 | Gibson, *The Ecological Approach to Visual Perception*, 1979 | CANON | 4.3 | Affordances; ACI ancestry |
| GoF 1994 | Gamma, Helm, Johnson & Vlissides, *Design Patterns*, 1994 | CANON | 4.1 | Pattern-overuse warning |
| Harel 1987 | Harel, *Statecharts: A Visual Formalism for Complex Systems*, Science of Computer Programming, 1987 | CANON | 9.4 | History states = checkpoint/resume; S10 school |
| Harnad 1990 | Harnad, *The Symbol Grounding Problem*, 1990 | CANON | 3.1 | Grounding; ancestor of environmental ground truth |
| Hearsay-II | Erman, Hayes-Roth, Lesser & Reddy, *The Hearsay-II Speech-Understanding System*, ACM Computing Surveys, 1980 | CANON | 2.5, 7.2 | Blackboard: shared context by construction (→ G7) |
| Hidden Technical Debt | Sculley et al., *Hidden Technical Debt in Machine Learning Systems*, NIPS 2015 | PR | 4.1 | Simplicity is an SE/ML-ops idea |
| Hohpe & Woolf 2003 | Hohpe & Woolf, *Enterprise Integration Patterns*, Addison-Wesley 2003 | CANON | 1.2, 2.2, 2.3 | Content-Based Router; Scatter-Gather; Message Filter |
| Horvitz 1999 | Horvitz, *Principles of Mixed-Initiative User Interfaces*, CHI 1999 | CANON | 3.3 | Act-vs-ask criterion via expected utility |
| HuggingGPT | Shen et al., *HuggingGPT*, NeurIPS 2023 | PR | 2.5 | LLM controller dispatching to models |
| Huang et al. 2024 | Huang, Chen, Mishra, Zheng, Yu, Song & Zhou, *Large Language Models Cannot Self-Correct Reasoning Yet*, ICLR 2024 | PR | 2.6 | Kills R1 (intrinsic self-correction) |
| Huang & Zhou 2026 | Huang & Zhou, *A Two-Dimensional Framework for AI Agent Design Patterns: Cognitive Function and Execution Topology*, arXiv 2605.13850, 2026 | PP | 9.3 | Sharpest critique: blog captures only execution topology |
| Jacobs et al. 1991 | Jacobs, Jordan, Nowlan & Hinton, *Adaptive Mixtures of Local Experts*, Neural Computation, 1991 | CANON | 2.2, 9.2 | MoE: gate+experts co-trained; routing ancestor |
| Kapoor et al. | Kapoor, Stroebl, Siegel, Nadgir & Narayanan, *AI Agents That Matter*, TMLR, arXiv 2407.01502 | PR | 4.1, 6.3 | Cost–accuracy Pareto; simplicity mechanism |
| Lanham et al. 2023 | Lanham et al., *Measuring Faithfulness in Chain-of-Thought Reasoning*, Anthropic, 2023 | IND/PP | 4.2 | CoT faithfulness measurement |
| Least-to-Most | Zhou et al., *Least-to-Most Prompting Enables Complex Reasoning in Large Language Models*, ICLR 2023 | PR | 2.1 | Easy-to-hard decomposition |
| Levels of Autonomy | *Levels of Autonomy for AI Agents*, arXiv 2506.12469, 2025 | PP | 3.3 | 5 levels indexed by user role; autonomy ≠ capability |
| Lewis et al. 2020 | Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020 | PR | 1.5 | RAG origin |
| Lightman et al. | Lightman et al., *Let's Verify Step by Step*, ICLR 2024 | PR | 2.6, 3.2 | Verification asymmetry; process supervision |
| Liu et al. 2025 | Liu, Lo, Lu, Zhu, Zhao, Xu, Harrer & Whittle, *Agent Design Pattern Catalogue*, Journal of Systems and Software vol. 220, 2025, arXiv 2405.10467 ✓ | PR | 9.3 | 18 patterns w/ forces & trade-offs, 7 months BEFORE the blog |
| LLM-as-a-Judge | Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, NeurIPS 2023 (D&B) | PR | 2.6 | Position/verbosity/self-enhancement bias (limits R2) |
| MapReduce | Dean & Ghemawat, *MapReduce*, OSDI 2004 | CANON | 2.3 | Sectioning ancestor |
| MAST | Cemri, Pan, Yang et al., *Why Do Multi-Agent LLM Systems Fail?*, NeurIPS 2025 (D&B), arXiv 2503.13657 ✓ | PR | 2.5, 7.1, 7.2 | 14 failure modes; 150 traces κ=0.88 → MAST-Data 1600+ |
| MemGPT | Packer et al., *MemGPT*, arXiv 2310.08560 | PP | 1.5 | OS-style virtual context management |
| MetaGPT | Hong et al., *MetaGPT*, ICLR 2024 | PR | 2.5 | SOPs as role assignments |
| MRKL | Karpas et al., *MRKL Systems*, arXiv 2205.00445, 2022 | PP | 1.5 | First clean statement of LLM+tools |
| Multiagent Debate | Du et al., *Improving Factuality and Reasoning in Language Models through Multiagent Debate*, ICML 2024 | PR | 2.4 | The "multiple perspectives" claim origin |
| Norman 1988 | Norman, *The Design of Everyday Things*, 1988 | CANON | 4.3 | User-centred design; ACI ancestry |
| Options framework | Sutton, Precup & Singh, *Between MDPs and Semi-MDPs: A Framework for Temporal Abstraction in RL*, Artificial Intelligence, 1999 | CANON | 2.5, 3.5 | Termination condition β as first-class object |
| Parasuraman et al. 2000 | Parasuraman, Sheridan & Wickens, *A Model for Types and Levels of Human Interaction with Automation*, 2000 | CANON | 3.3, 3.4 | Automation per stage, not one knob |
| Petri / workflow nets | Petri nets and workflow nets (formal substrate of van der Aalst's patterns) | CANON | 9.4 | Soundness conditions for workflows |
| ReAct | Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, ICLR 2023 (oral) | PR | 1.5, 3.1 | THE load-bearing citation the blog never makes |
| Reason 1990 | Reason, *Human Error* (Swiss cheese model), 1990 | CANON | 3.7, 4.3 | Error-tolerant design beats "be careful" |
| Reflexion | Shinn et al., *Reflexion*, NeurIPS 2023 | PR | 2.6 | Verbal reinforcement into episodic memory |
| RouteLLM | Ong et al., *RouteLLM: Learning to Route LLMs with Preference Data*, arXiv 2406.18665 | PP | 2.2 | Learned strong/weak-model routers |
| Russell & Norvig | Russell & Norvig, *Artificial Intelligence: A Modern Approach* | CANON | 1.3 | Percept→actuator agent framing |
| Sapkota et al. 2025 | Sapkota, Roumeliotis & Karkee, *AI Agents vs. Agentic AI: A Conceptual Taxonomy*, Information Fusion, 2025, DOI 10.1016/j.inffus.2025.103599 ✓ | PR | 1.1 | The colliding taxonomy |
| Self-Consistency | Wang et al., *Self-Consistency Improves Chain of Thought Reasoning in Language Models*, ICLR 2023 | PR | 2.4 | Supports independent-sample voting |
| Self-Refine | Madaan et al., *Self-Refine: Iterative Refinement with Self-Feedback*, NeurIPS 2023 | PR | 2.6 | Iterative refinement loop |
| Shazeer et al. 2017 | Shazeer et al., *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*, ICLR 2017 | PR | 2.2 | Modern sparse MoE |
| Sheridan & Verplank 1978 | Sheridan & Verplank, *Human and Computer Control of Undersea Teleoperators*, MIT, 1978 | CANON | 3.3 | Original 10 levels of automation |
| Shingo 1986 | Shingo, *Zero Quality Control: Source Inspection and the Poka-Yoke System*, 1986 | CANON | 4.4, 9.2 | Source inspection vs downstream detection (→ G6) |
| Sinha et al. | Sinha, Arun, Goel, Staab & Geiping, *The Illusion of Diminishing Returns: Measuring Long Horizon Execution in LLMs*, ICLR 2026, arXiv 2509.09677 ✓ | PR | 1.7, 3.6, 4.2 | pᵗ decay; per-step degradation; self-conditioning |
| Skill Availability & Presentation Granularity | arXiv 2605.31408 | PP | 6.4, 8.2 | 1,800-run replication; presentation-style null |
| SkillCorpus | arXiv 2607.15557 | PP | 8.4, 9.1 | Harness boundary: +13.4 vs +5.8 pts |
| SkillFlow | arXiv 2504.06188 | PP | 5.2 | Retrieval can't fix a thin corpus |
| SkillJect | arXiv 2602.14211 | PP | 8.6 | Automated skill poisoning, 80.7% ASR |
| SkillOps | arXiv 2605.13716 | PP | 8.5 | Skill technical debt; Skill Contract (P,O,A,V,F) |
| SkillSafetyBench | arXiv 2605.12015 | PP | 8.6 | Skill-facing safety benchmark |
| SkillsBench | arXiv 2602.12670 | PP | 6.4, 8.2 | Paired-eval protocol; +16.6 pts headline |
| SkillWeaver | arXiv 2504.07079 | PP | 8.3 | Unit-test gate for self-generated skills (25%→38%) |
| Smit et al. 2024 | Smit, Grinsztajn, Duckworth, Barrett & Pretorius, *Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs*, ICML 2024 | PR | 2.4 | Debate ≯ self-consistency at matched budget |
| SWE-agent | Yang, Jimenez, Wettig, Lieret, Yao, Narasimhan & Press, *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering*, NeurIPS 2024, arXiv 2405.15793 | PR | 3.1, 4.3 | ACI design is the dominant lever (ablated) |
| SWE-bench | Jimenez et al., *SWE-bench*, ICLR 2024 | PR | 6.1 | GitHub-issue benchmark; now saturated+contaminated |
| τ-bench (Tau-bench) | Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains*, ICLR 2025, arXiv 2406.12045 ✓ | PR | 6.2 | Introduced pass^k |
| TheAgentCompany | Xu et al., *TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks*, NeurIPS 2025 (D&B), arXiv 2412.14161 | PR | 6.2 | ~30% autonomous completion on 175 tasks |
| Tool-doc ablation study | Un-named controlled study on tool documentation (0.66–0.82 → 0.22–0.39 when code examples removed) | PP | 4.3 | ⚠ numbers unverified — locate primary before citing |
| Toolformer | Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools*, NeurIPS 2023 | PR | 1.5 | Self-taught tool use |
| ToolLLM | Qin et al., *ToolLLM*, ICLR 2024 | PR | 4.3 | ~2,530-token avg tool docs, mostly noise |
| Turpin et al. 2023 | Turpin, Michael, Perez & Bowman, *Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting*, NeurIPS 2023 | PR | 4.2 | CoT systematically unfaithful |
| UDDI / WSDL | SOA service-registry standards | CANON | 1.6 | Registry ancestor of MCP |
| Under the Hood of SKILL.md | arXiv 2605.11418 | PP | 8.6 | Discovery manipulation: 80% Top-10, 77.6% pairwise |
| van der Aalst et al. 2003 | van der Aalst, ter Hofstede, Kiepuszewski & Barros, *Workflow Patterns*, 2003 | CANON | 1.2, 2.1, 2.3 | Formal catalogue of all five patterns, 20 yrs early |
| Voyager | Wang et al., *Voyager: An Open-Ended Embodied Agent with Large Language Models*, TMLR 2024, arXiv 2305.16291 | PR | 1.8, 5.2, 8.3, 9.1 | Skill library + self-verification gate (−73% without) |
| Wooldridge & Jennings 1995 | Wooldridge & Jennings, *Intelligent Agents: Theory and Practice*, Knowledge Engineering Review, 1995 | CANON | 1.1, 1.3 | Weak agency: autonomy + social + reactive + proactive |

✓ = bibliographic details verified against the primary record during the 2026-07-27 review round (see *Verification status*).

---

## Table 2 — Section → references (reverse index)

| § | Topic | References (keys in Table 1/3) |
|---|---|---|
| 1.1 | Agentic system | Building Effective Agents · Wooldridge & Jennings 1995 · Franklin & Graesser 1997 · Sapkota et al. 2025 |
| 1.2 | Workflow | van der Aalst et al. 2003 · Hohpe & Woolf 2003 · Brooks 1986 (robotics debate) |
| 1.3 | Agent | Wooldridge & Jennings 1995 · Franklin & Graesser 1997 · Russell & Norvig |
| 1.4 | Workflow↔agent axis | Brooks 1986 · Gat 1998 |
| 1.5 | Augmented LLM | Lewis et al. 2020 · MRKL · Toolformer · ReAct · Generative Agents · MemGPT · CoALA |
| 1.6 | MCP | FIPA · UDDI/WSDL · MCP/AAF donation (T3) |
| 1.7 | Subagent / context isolation | Cognition (T3) · Sinha et al. |
| 1.8 | Agent Skills | Voyager · CoALA · Agent Skills standard (T3) |
| 2.1 | Prompt chaining | AI Chains · Chain-of-Thought · Least-to-Most · Decomposed Prompting · van der Aalst et al. 2003 · Hohpe & Woolf 2003 |
| 2.2 | Routing | Jacobs et al. 1991 · Shazeer et al. 2017 · Hohpe & Woolf 2003 · FrugalGPT · RouteLLM |
| 2.3 | Sectioning | MapReduce · Hohpe & Woolf 2003 · van der Aalst et al. 2003 · guardrail stack (T3) |
| 2.4 | Voting / debate | Dietterich 2000 · Self-Consistency · Multiagent Debate · Smit et al. 2024 |
| 2.5 | Orchestrator-workers | Contract Net · Hearsay-II · Dayan & Hinton 1992 · Options framework · HuggingGPT · AutoGen · MetaGPT · CAMEL · MAST |
| 2.6 | Evaluator-optimizer | Lightman et al. · Self-Refine · Reflexion · CRITIC · LLM-as-a-Judge · Huang et al. 2024 |
| 3.1 | Environmental ground truth | Harnad 1990 · ReAct · SWE-agent |
| 3.2 | Verifier & asymmetry | Lightman et al. · CRITIC |
| 3.3 | Human checkpoint / LoA | Sheridan & Verplank 1978 · Parasuraman et al. 2000 · Horvitz 1999 · Levels of Autonomy |
| 3.4 | Automation complacency | 45-yr human-factors canon (see Parasuraman et al. 2000) |
| 3.5 | Stopping condition | Options framework |
| 3.6 | Compounding errors | Sinha et al. |
| 3.7 | Sandbox & guardrails | Reason 1990 · guardrail stack (T3) |
| 4.1 | Simplicity | Hidden Technical Debt · GoF 1994 · Kapoor et al. |
| 4.2 | Transparency / CoT faithfulness | Turpin et al. 2023 · Lanham et al. 2023 · AI Chains · Sinha et al. |
| 4.3 | ACI | Gibson 1979 · Norman 1988 · Reason 1990 · SWE-agent · ToolLLM · Tool-doc ablation study |
| 4.4 | Poka-yoke / constrained decoding | Shingo 1986 |
| 5.1 | Typed memory | CoALA |
| 5.2 | Procedural memory / skill library | Voyager · CoALA · SkillFlow |
| 6.1 | SWE-bench & contamination | SWE-bench · OpenAI contamination audit (T3) |
| 6.2 | pass^k | τ-bench · TheAgentCompany |
| 6.3 | Cost–accuracy Pareto | Kapoor et al. |
| 6.4 | Paired-eval protocol | SkillsBench · Skill Availability & Presentation Granularity |
| 7.1 | MAST taxonomy | MAST |
| 7.2 | Multi- vs single-agent | Cognition (T3) · Anthropic multi-agent (T3) · Hearsay-II · MAST |
| 8.1 | SKILL.md & progressive disclosure | Agent Skills standard (T3) |
| 8.2 | Skill efficacy | SkillsBench · Skill Availability & Presentation Granularity |
| 8.3 | Self-generated skills & gate | Voyager · SkillWeaver |
| 8.4 | Harness boundary | SkillCorpus |
| 8.5 | Skill smells / SkillOps | From Anatomy to Smells · SkillOps |
| 8.6 | Description attack surface | Under the Hood of SKILL.md · SkillJect · SkillSafetyBench |
| 9.1 | External verifier variable | Huang et al. 2024 · CRITIC · Voyager · SkillCorpus · Sinha et al. |
| 9.2 | Mechanism replaced by prompt | Contract Net · Jacobs et al. 1991 · Shingo 1986 · Gat 1998 · Voyager |
| 9.3 | Authority beats evidence | Liu et al. 2025 · Huang & Zhou 2026 |
| 9.4 | State-machine semantics (S10) | Harel 1987 · Petri / workflow nets |

---

## Table 3 — Industry sources & standards `[IND]`

| Key | What & where | Date | In § |
|---|---|---|---|
| Building Effective Agents | Schluntz & Zhang, Anthropic engineering blog — the root artifact of the whole project | Dec 2024 | all |
| Cognition | *Don't Build Multi-Agents*, Cognition blog — context-sharing critique | 2025 | 1.7, 7.2 |
| Anthropic multi-agent | *How we built our multi-agent research system*, Anthropic blog — +90.2% breadth-first, ~15× tokens | Jun 2025 | 7.2 |
| Agent Skills standard | Anthropic launch Oct 2025; opened as standard at agentskills.io; 16+ tools, `.agents/skills/` cross-vendor by Mar 2026 | Dec 18, 2025 | 1.8, 8.1 |
| MCP / AAF | Model Context Protocol; donated to Agentic AI Foundation (Linux Foundation; co-founders Anthropic, Block, OpenAI); >97M SDK downloads/mo, >10k servers at donation; RC "stateless core" 2026-07-28 | Dec 9, 2025 | 1.6 |
| Guardrail stack | Llama Guard (Meta) · NeMo Guardrails (NVIDIA) · Constitutional Classifiers (Anthropic) — production guardrail practice | 2023–2025 | 2.3, 3.7 |
| OpenAI contamination audit | Verbatim gold-patch reproduction found in frontier models; SWE-bench Verified reporting stopped; SWE-bench Pro introduced (~23% public set) | 2025 | 6.1 |
| Superpowers | Community skill collection; source of "bulletproofing" / form-matching doctrine (style effects not replicated) | 2025 | 8.2, 8.5 |

---

## Verification status — read before formal citation

- **Verified against the primary record** (2026-07-27 cross-model review round), marked ✓ in
  Table 1: Liu et al. 2025 author order (Yue Liu first author — arXiv 2405.10467); Sapkota et
  al. DOI 10.1016/j.inffus.2025.103599; Sinha et al. accepted at ICLR 2026 (arXiv 2509.09677);
  τ-bench accepted at ICLR 2025 (arXiv 2406.12045); MAST venue = NeurIPS 2025 Datasets &
  Benchmarks (arXiv 2503.13657).
- **arXiv IDs appear only where a project source document records them.** Rows without an ID
  give venue + year only — resolve the ID from the primary source before putting the entry in
  a bibliography. Pre-LLM `CANON` citations were recalled from memory in the lineage document
  and are standard, but spot-check page-level details before submission use.
- **All Group-8 skill-paper numbers** were read from abstracts / AI summaries, not the PDFs:
  effect *directions* are reliable, exact magnitudes are not.
- **Reviewer-supplied citations are not trustworthy by default.** Observed on 2026-07-27:
  3 of 12 reviewer bibliographic findings were wrong, including one fully fabricated
  counter-citation (arXiv 2410.03816 — actually a SAR-imaging paper). Always check a primary
  source before accepting a venue, author order, date, or counter-citation.
