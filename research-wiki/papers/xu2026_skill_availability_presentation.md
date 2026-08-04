---
type: paper
node_id: paper:xu2026_skill_availability_presentation
title: "Skill Availability and Presentation Granularity in Large-Language-Model Agents: A Controlled SkillsBench Study"
authors: ["Xiaonan Xu", "Wenjing Wu"]
year: 2026
venue: "arXiv preprint (arXiv:2605.31408)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2605.31408"
  s2: null
tags: ["agent-skills", "ablation", "presentation-granularity", "skill-design", "preprint"]
added: 2026-07-27T03:49:59Z
---

# Skill Availability and Presentation Granularity in Large-Language-Model Agents: A Controlled SkillsBench Study

## One-line thesis
Controlled 1,800-run study: skill availability raises pass rate by 18-36 pp, but abstraction level and adding a worked example produce small, model-dependent effects whose confidence intervals cross zero.

## Problem / Gap
Vendor and community authoring guidance prescribes specific presentation styles (abstraction level, worked examples), but the efficacy of these presentation choices had never been tested under rigorous, controlled conditions separate from the effect of skill availability itself.

## Method
Six skill conditions over a pinned SkillsBench version: no_skill baseline, original_curated, high_abstract (principle-based, no examples), medium_no_example, medium_with_example, and low_abstract (checklist-style step-by-step). 30 oracle-validated tasks (15 hard, 15 medium) across 11 domains, 5 trials per task-condition-model cell, 2 reasoning-enabled models (GPT-5.5 medium reasoning; DeepSeek V4-Flash high reasoning). 1,800 rows total, 900 per model; trials aggregated within cell before paired contrasts are estimated over the 30 tasks, with bootstrap confidence intervals.

## Key Results
- **Skill availability vs none: +26.7 to +36.0 pp (GPT-5.5), +18.0 to +26.0 pp (DeepSeek V4-Flash)** — all CIs entirely above zero.
- **Low vs high abstraction: +0.7 pp [-10.0, +12.0] (GPT-5.5), -6.7 pp [-14.7, +0.7] (DeepSeek)** — CIs include zero, and the sign flips across models.
- **Adding one worked example: +0.7 pp [-5.3, +6.0] and +1.3 pp [-6.0, +9.3]** — CIs include zero.
- Mean-reward robustness checks preserve the same conclusion.

## Assumptions
- Rewritten skill variants preserve semantic equivalence despite differing format and length.
- Binary pass/fail (reward == 1.0) adequately captures task success.
- Five trials per cell adequately represent condition performance.
- The two model configurations, though not compute-matched, give meaningful cross-model signal.

## Limitations / Failure Modes
- Only a 30-task subset; generalization to the full benchmark is untested.
- Content audits cannot guarantee semantic equivalence — token length, salience, ordering and subtle linguistic cues remain confounds, so a null on presentation may partly be a null on *these particular rewrites*.
- Models are not compute-matched, so cross-model comparisons are descriptive only.
- Tests prose-style variation only; it does **not** test structural choices such as progressive disclosure, bundled scripts, or reference splitting.

## Reusable Ingredients
- The six-condition ablation design (availability + 4 presentation variants + curated control) as a template for testing authoring guidance rather than assuming it.
- Task-as-inference-unit aggregation with bootstrap CIs, which prevents trial-level pseudo-replication.

## Open Questions
- Do more or richer examples matter where a single example did not?
- Does presentation interact with reasoning mode, given the sign flip between models?
- Would a larger study resolve effects this small, or are they genuinely negligible next to availability?

## Claims
- `claims/skills-improve-agent-task-success` (supports)
- `claims/presentation-granularity-weak-effect` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Directly tempers the authoring-doctrine section of `skills-design-survey.md`: the ecosystem's detailed style prescriptions (abstraction level, worked examples) currently lack controlled empirical support, whereas coverage — having a skill at all for a given task — is the dominant term. For ARIS this argues for spending effort on skill coverage and trigger accuracy before prose polish.

