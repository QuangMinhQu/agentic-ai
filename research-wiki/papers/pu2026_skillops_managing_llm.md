---
type: paper
node_id: paper:pu2026_skillops_managing_llm
title: "SkillOps: Managing LLM Agent Skill Libraries as Self-Maintaining Software Ecosystems"
authors: ["Hongji Pu", "Xinyuan Song", "Liang Zhao"]
year: 2026
venue: "arXiv preprint (arXiv:2605.13716)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2605.13716"
  s2: null
tags: ["agent-skills", "skill-library", "technical-debt", "maintenance", "preprint"]
added: 2026-07-27T03:49:59Z
---

# SkillOps: Managing LLM Agent Skill Libraries as Self-Maintaining Software Ecosystems

## One-line thesis
Names skill technical debt as library-level defects that harm future retrieval and composition, and maintains libraries with typed Skill Contracts plus a hierarchical ecosystem graph at near-zero library-time LLM cost (79.5% ALFWorld success, +8.8 pp over the strongest baseline).

## Problem / Gap
Skill-based agent research addresses task-time retrieval, planning and repair, while library-time maintenance is unexplored. As libraries grow through addition, reuse, patching and dependency drift, they accumulate defects that no single-skill fix resolves.

## Method
Introduces **skill technical debt** — library-level defects that do not break a skill locally but degrade future retrieval, composition and execution — and a method-agnostic plug-in to manage it. Each skill is represented as a typed **Skill Contract (P, O, A, V, F)**: Precondition, Operation, Artifact, Validator, Failure modes. Skills are organized in a **Hierarchical Skill Ecosystem Graph**: internal P-O-A-V-F node graphs plus external skill-to-skill edges of four types (dependency, compatibility, redundancy, alternative). ContractGraph-Propagated Diagnosis propagates risk scores along dependency edges, scoring library health on utility, redundancy, compatibility, failure-risk and validation-gap, and triggering maintenance actions: merge, repair, retire, add_validator, add_adapter.

## Key Results
- **79.5% ALFWorld task success standalone** (200-skill library), +8.8 pp over the strongest baseline (LLM_Skill_Planner 70.6%).
- As a plug-in layer: Hybrid Retrieval +2.90 pp, SkillWeaver +2.46 pp, Dense-only +1.12 pp.
- **Scales**: holds 80.5% success at 2,000 skills where baselines drop 31+ pp.
- **Near-zero library-time LLM calls or tokens** (rule-based maintenance); task-time token use decreased in 24 of 35 scenarios.
- Ablation: `add_adapter` removal causes a large performance cliff.

## Assumptions
- Skills can be formally modeled as typed contracts with explicit preconditions and outputs.
- Observable signals (utility logs, failure traces, type information) suffice to diagnose library health.
- Downstream agents benefit from a cleaner library without architectural changes on their side.

## Limitations / Failure Modes
- Evaluated on ALFWorld with API-centric skills; transfer to free-form file-based SKILL.md corpora is argued, not demonstrated.
- Maintenance is rule-based, so it detects only debt expressible in the contract schema.
- Gains are smaller for baselines that already filter at task time.
- No explicit limitations section in the paper.

## Reusable Ingredients
- **The Skill Contract (P, O, A, V, F)** as a schema for making ARIS skill preconditions, artifacts and validators explicit and machine-checkable.
- Four typed inter-skill edges (dep / comp / red / alt) for modelling a skill corpus as a graph rather than a flat directory.
- Five-dimensional health scoring and the merge/repair/retire/add_validator/add_adapter action set as a maintenance vocabulary.

## Open Questions
- How does diagnosis scale with deeply nested dependency graphs?
- Can maintenance actions be triggered beyond rule-based signals without reintroducing LLM cost?
- What happens when skill semantics drift while code stays fixed, and how are faulty repairs rolled back?

## Claims
- `claims/skill-libraries-accumulate-technical-debt` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
ARIS already runs a 63-skill corpus with cross-references and shared helper contracts, which is precisely the regime where skill technical debt accrues. The Skill Contract schema maps closely onto ARIS's existing helper-resolution and validator conventions and offers a formal way to lint them; the redundancy/alternative edges also suggest structure for `research-wiki/graph`.

