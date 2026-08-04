---
type: claim
node_id: claim:skills-improve-agent-task-success
name: "Curated agent skills measurably raise task success"
description: "Paired no-skill vs with-skill evaluations show large, replicated gains on agentic tasks."
node_type: claim
status: drafted
provenance: "external-literature"
tags: ["agent-skills", "efficacy", "benchmark"]
date: 2026-07-27
added: 2026-07-27T03:51:02Z
---

# Curated agent skills measurably raise task success

**status:** `drafted`

## Statement
Providing curated Agent Skills at inference time raises agent task pass rates by roughly 16-36 percentage points relative to a matched no-skill baseline, replicated across two independent benchmark studies and multiple model-harness configurations.

## Honest scope
Measured on SkillsBench (87 tasks, 8 domains, 18 model-harness configs) and a controlled 30-task subset (1,800 runs, 2 models). Both are 2026 preprints without peer review; gains are benchmark-specific and do not transfer to Terminal-Bench where the corpus lacks runnable skills.

## Evidence chain
SkillsBench: 33.9% -> 50.5% mean pass rate (+16.6 pp, 25.5% normalized gain), per-config +4.1 to +25.7 pp. Xu & Wu controlled study: +26.7 to +36.0 pp (GPT-5.5), +18.0 to +26.0 pp (DeepSeek V4-Flash). SkillFlow: SkillsBench Pass@1 9.2% -> 16.4% but no gain on Terminal-Bench.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

