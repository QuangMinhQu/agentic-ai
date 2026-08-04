---
type: paper
node_id: paper:li2026_skillsbench_benchmarking_how
title: "SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks"
authors: ["Xiangyi Li", "Yimin Liu", "Wenbo Chen", "Bingran You", "Zonglin Di", "Yifeng He", "Terry Yue Zhuo", "Chenguang Wang", "Yizhou Sun", "Wei Wang", "Dawn Song"]
year: 2026
venue: "arXiv preprint (arXiv:2602.12670)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2602.12670"
  s2: null
tags: ["agent-skills", "benchmark", "skill-efficacy", "paired-evaluation", "preprint"]
added: 2026-07-27T03:49:58Z
---

# SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks

## One-line thesis
Paired no-Skills vs curated-Skills evaluation over 87 tasks in 8 domains: curated Skills lift mean pass rate 33.9% to 50.5% (+16.6 pp), and focused bundles of at most three modules beat exhaustive bundles.

## Problem / Gap
Agent Skills were adopted at ecosystem scale before any methodology existed to quantify whether they help. Existing agent benchmarks conflate model capability, harness design, and augmentation, so a Skill's specific contribution could not be isolated.

## Method
A paired-evaluation protocol: each task is run under a matched baseline condition (task instruction only) and an augmented condition (task plus a curated Skills bundle), holding model, harness, and environment fixed. 87 deterministically verifiable tasks across 8 domains passed a multi-tier filter (structural checks, oracle validation, AI-text provenance detection, skill-leakage detection, human review). Evaluated over 18 model-harness configurations (GPT-5.5, Claude Opus, Gemini Pro, DeepSeek paired with OpenHands, Gemini CLI, Claude Code, Codex CLI), three trials per cell, fresh Docker container per run, temperature 0. Primary metric is task-macro pass rate; secondary is normalized gain g = (pass_skill - pass_vanilla) / (1 - pass_vanilla).

## Key Results
- Aggregate: 33.9% -> 50.5% pass rate, **+16.6 pp absolute**, 25.5% normalized gain; per-configuration range +4.1 to +25.7 pp.
- Bundle size is non-monotonic: 1 Skill +18.0 pp, 2-3 Skills +19.0 pp, but **>=4 Skills only +10.1 pp**.
- Documentation length shows the same shape: compact/standard +19.0 to +21.5 pp, detailed +14.5 pp, **comprehensive +0.7 pp**.
- Domain spread: Natural Science +28.8 pp, Media & Content +24.1 pp, Cybersecurity +18.9 pp, Software Engineering +11.6 pp, Mathematics/OR +9.7 pp.
- **Self-generated Skills underperform baseline** (-8.1 to -11.5 pp) where curated Skills gain +18.2 to +24.8 pp.
- 13 of 87 tasks (15%) show negative deltas; lower-baseline configurations benefit most.

## Assumptions
- Skills are separable artifacts, distinguishable from task instructions and from latent model capability.
- Deterministic pytest-style verification is authoritative, avoiding LLM-as-judge subjectivity.
- Three trials per condition-task-model cell give adequate statistical confidence.
- Docker sandboxes faithfully represent the real workflows the tasks stand in for.
- Human-authored oracle solutions represent achievable, non-pre-baked targets.

## Limitations / Failure Modes
- Terminal-agent harnesses only; GUI/computer-use agents are not evaluated.
- Three trials may be too few for high-variance configurations, and domain sample sizes are uneven.
- Self-generated Skills were tested on only three configurations, so the negative result is weakly powered.
- No analysis of skill-task pairing optimality: the benchmark measures curated bundles, not whether the right skill reached the right task.

## Reusable Ingredients
- **The paired-evaluation protocol itself** — matched with/without conditions, fixed harness and model — transfers directly to evaluating any context augmentation (retrieval, memory, scaffolding), including internal ARIS skills.
- BenchFlow: open multi-turn agent benchmarking harness with uniform Skill injection and trajectory logging.
- The quality-filtering pipeline (structural gates, leakage detection, provenance verification, human review) as a template for vetting an internal skill corpus.
- 87 tasks with self-contained Docker environments, deterministic verifiers, and oracle solutions.

## Open Questions
- Which harness affordances actually drive Skill utilization, given large harness-model interaction effects?
- Can negative-delta cases be prevented by letting skills declare applicability constraints ("use only if...") and fallbacks?
- Do findings on 87 tasks survive scaling to thousands of tasks and finer domain partitions?

## Claims
- `claims/skills-improve-agent-task-success` (supports)
- `claims/fewer-focused-skills-beat-bundles` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Supplies the missing quantitative floor under the design survey in `skills-design-survey.md`: the vendor doctrine of concise, focused SKILL.md bodies is now empirically corroborated (compact docs +19-21.5 pp vs comprehensive +0.7 pp; <=3 modules beating >=4). The paired protocol is the concrete way to test ARIS skills for office-auto and ToxAgent instead of assuming they help.

