---
type: paper
node_id: paper:jiang2025_adaptation_agentic_survey
title: "Adaptation of Agentic AI: A Survey of Post-Training, Memory, and Skills"
authors: ["Pengcheng Jiang", "Jiacheng Lin", "Zhiyi Shi", "Zifeng Wang", "He Li", "Yichen Wu", "Ming Zhong", "Manling Li", "Heng Ji", "Yejin Choi", "Dawn Song", "Jimeng Sun", "Jiawei Han"]
year: 2025
venue: "arXiv preprint (arXiv:2512.16301)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2512.16301"
  s2: null
tags: ["agent-skills", "survey", "adaptation", "memory", "post-training", "preprint"]
added: 2026-07-27T03:49:59Z
---

# Adaptation of Agentic AI: A Survey of Post-Training, Memory, and Skills

## One-line thesis
Unifies post-training, memory and skill systems under a single notion of adaptation with a four-paradigm framework, placing agent skills as tool-side agent-supervised adaptation (T2) alongside memory systems and lightweight subagents.

## Problem / Gap
Work on post-training, retrieval, memory and skill systems is fragmented, with no shared frame for comparing approaches that all aim to improve an agent after pretraining.

## Method
Organizes the field under a single notion of **adaptation** across two axes — what is optimized (agent vs tool) and how signals are obtained (execution-grounded vs output-evaluated) — producing four paradigms: **A1** tool-execution-signaled agent adaptation, **A2** agent-output-signaled agent adaptation, **T1** agent-agnostic tool adaptation, **T2** agent-supervised tool adaptation. Reviews post-training methods, adaptive memory architectures and agent skills within this frame, then compares cost, flexibility and generalization and surveys evaluation practice across deep research, software development, computer use and drug discovery.

## Key Results
- **Agent Skills are placed as T2** — tool-side, agent-supervised adaptation enabling long-term learning for a *frozen* agent, alongside memory systems and lightweight subagents.
- T2 is markedly data-efficient: one cited system reaches comparable accuracy with roughly **70x fewer training examples** than A2 approaches.
- Trade-off structure: A1/A2 cost more (retraining large models) and give broad parametric flexibility; T1/T2 cost less and give modular, incrementally updatable system-level change.
- Identified gap: **no standardized T2 benchmarks and no controlled cross-paradigm comparisons.**

## Assumptions
- Post-training, memory and skills are usefully comparable as instances of one 'adaptation' construct.
- The agent/tool and execution/output axes carve the space at meaningful joints.

## Limitations / Failure Modes
- A survey, not an experiment: paradigm comparisons are synthesized from heterogeneous reported results rather than measured under matched conditions.
- The absence of standardized T2 benchmarks the survey identifies also limits the strength of its own comparative claims.

## Reusable Ingredients
- **The four-paradigm frame** for arguing *why* to reach for skills instead of fine-tuning: same adaptation goal, far lower cost, no retraining, modular updates.
- The evaluation taxonomy (verifiable execution metrics, holistic utility metrics, dynamics-aware metrics) for designing skill evaluations.

## Open Questions
- How should agents and tools be co-adapted rather than optimized in isolation?
- How is continual adaptation achieved without catastrophic forgetting?
- What does safe adaptation look like when tools are modified from agent output?

## Claims
- `claims/skills-improve-agent-task-success` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Provides the taxonomic justification for the architectural choice already made in this project — skills over fine-tuning — and names the exact evidentiary gap this wiki is now partly filling: the shortage of standardized T2 benchmarks and controlled comparisons.

