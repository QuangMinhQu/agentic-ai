---
type: claim
node_id: claim:skill-libraries-accumulate-technical-debt
name: "Skill libraries accumulate library-level technical debt"
description: "Defects invisible at single-skill level harm downstream retrieval and composition."
node_type: claim
status: drafted
provenance: "external-literature"
tags: ["agent-skills", "skill-library", "maintenance", "technical-debt"]
date: 2026-07-27
added: 2026-07-27T03:51:02Z
---

# Skill libraries accumulate library-level technical debt

**status:** `drafted`

## Statement
As skills are added, reused, patched and re-linked, skill libraries accumulate library-level defects (skill technical debt) that do not break any individual skill but degrade future retrieval, composition and execution; maintenance is a distinct library-time concern from task-time retrieval.

## Honest scope
SkillOps (2026 preprint), evaluated on ALFWorld with a rule-based maintenance implementation; generalization to file-based SKILL.md corpora is argued rather than demonstrated.

## Evidence chain
SkillOps reaches 79.5% ALFWorld task success standalone (+8.8 pp over the strongest baseline) with no additional task-time LLM calls, and improves retrieval-heavy baselines by 0.68-2.90 pp at near-zero library-time token cost.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

