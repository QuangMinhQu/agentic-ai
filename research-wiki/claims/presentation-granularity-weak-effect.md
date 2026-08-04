---
type: claim
node_id: claim:presentation-granularity-weak-effect
name: "Skill presence matters far more than skill presentation style"
description: "Abstraction level and worked examples show small, model-dependent, statistically uncertain effects."
node_type: claim
status: drafted
provenance: "external-literature"
tags: ["agent-skills", "ablation", "skill-design", "presentation"]
date: 2026-07-27
added: 2026-07-27T03:51:02Z
---

# Skill presence matters far more than skill presentation style

**status:** `drafted`

## Statement
Once a relevant skill is available, varying its presentation (low vs high abstraction guidance, adding one worked example) changes downstream task success by only a few percentage points with confidence intervals crossing zero, whereas availability itself moves success by tens of points.

## Honest scope
One controlled study (Xu & Wu 2026 preprint): pinned SkillsBench version, 30-task domain-balanced subset, 6 skill conditions, 5 trials per cell, 2 reasoning-enabled models, 1,800 rows. Narrow task subset; does not test structural choices like progressive disclosure or bundled scripts.

## Evidence chain
Low- vs high-abstraction guidance: +0.7 pp (GPT-5.5), -6.7 pp (DeepSeek V4-Flash), both 95% bootstrap CIs crossing zero. Adding one worked example to medium-abstraction guidance: +0.7 and +1.3 pp. Skill availability vs none: +18.0 to +36.0 pp.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

