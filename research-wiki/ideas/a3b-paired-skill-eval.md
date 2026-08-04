---
type: idea
node_id: idea:a3b-paired-skill-eval
title: "Paired with/without-skill evaluation of office-auto on Qwen3.6-A3B"
stage: proposed
outcome: pending
added: 2026-07-29T10:09:22Z
based_on: ["paper:li2026_skillsbench_benchmarking_how", "paper:xu2026_skill_availability_presentation"]
target_gaps: []
tags: ["office-auto", "agent-skills", "paired-evaluation", "a3b", "eval", "small-model", "repositioned"]
---

# Paired with/without-skill evaluation of office-auto on Qwen3.6-A3B

**stage:** `proposed`  ·  **outcome:** `pending`

Novelty as an evaluation DESIGN is lost (Microsoft shipped waza run --baseline, Feb 2026); repositioned to the small-model/CPU regime, where the result is still unknown.

## Thesis
REPOSITIONED 2026-07-29 after industry evidence pass D4. The paired with/without-skill design is no longer novel: microsoft/waza ships 'waza run --baseline', which runs every eval task twice (skills enabled, then skills stripped) and computes a skill_impact metric wired to a CI exit code; its design doc (docs/design/194-baseline-skill-impact.md, 2026-02-18) states the motivating question as 'Do our skills actually help, or are they noise?'. What waza does NOT cover is the regime this project can reach: it evaluates via Copilot executors against frontier hosted models. The open question is therefore not whether the paired design works, but whether the paired RESULT holds on a small local model on CPU, where the instruction-following headroom that makes skills pay off may simply not exist. Restated hypothesis: skill availability delta shrinks, vanishes, or inverts as model capability drops, and the silent-omission failure mode dominates at A3B scale.

## Key risks
Novelty risk is now on the claim, not the method - the contribution must be the small-model boundary, and any write-up that presents paired A/B as new is wrong and must cite waza. Feasibility: no GPU on this machine, so serving must be CPU-feasible; local sglang serving may differ from the documented model (agent pins 27B, docs design for 35B-A3B); 5 trials likely underpowered for high-variance configs; skill-off condition needs care so the agent is not simply broken (permission.skill deny still leaves bash tools available). Additional risk surfaced by D4: at small skill counts the advertise cost (~77 tokens/skill measured) is negligible, so this design tests availability, NOT the selection-at-scale failure that D4 identifies as the field's real open problem.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

