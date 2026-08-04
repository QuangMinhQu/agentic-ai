---
type: paper
node_id: paper:wang2023_voyager_openended_embodied
title: "Voyager: An Open-Ended Embodied Agent with Large Language Models"
authors: ["Guanzhi Wang", "Yuqi Xie", "Yunfan Jiang", "Ajay Mandlekar", "Chaowei Xiao", "Yuke Zhu", "Linxi Fan", "Anima Anandkumar"]
year: 2023
venue: "TMLR 2024 (arXiv:2305.16291)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2305.16291"
  s2: null
tags: ["agent-skills", "skill-library", "foundational", "embodied-agent", "tmlr"]
added: 2026-07-27T03:49:59Z
---

# Voyager: An Open-Ended Embodied Agent with Large Language Models

## One-line thesis
Introduces the executable skill library as a growing store of code-based skills that the agent writes, verifies and composes, the direct conceptual ancestor of file-based Agent Skills.

## Problem / Gap
Embodied agents trained by RL or imitation struggle with systematic exploration, interpretability and generalization, and LLM agents lacked lifelong learning: continuously acquiring, updating, accumulating and transferring knowledge over long horizons.

## Method
Three components. An **automatic curriculum** where GPT-4 proposes progressively harder tasks from agent state (inventory, equipment, nearby blocks, biome, health) plus completed/failed history, acting as in-context novelty search. A **skill library**: each completed task yields an executable JavaScript function over Mineflayer APIs, stored with an embedding of its GPT-3.5-generated description in a vector database; for a new task the model drafts a general approach, retrieves the top-5 relevant skills, and composes them — preventing catastrophic forgetting and enabling cumulative growth. An **iterative prompting** loop combining environment feedback, execution errors and a separate GPT-4 critic's self-verification, up to four refinement rounds.

## Key Results
- **3.3x more unique items** discovered (63); tech-tree milestones **15.3x/8.5x/6.4x faster** (wood/stone/iron); only method reaching diamond.
- Traversed 2.3x longer distances; **zero-shot generalization** to all novel tasks where baselines solved none.
- Ablations: removing self-verification costs 73% of performance; removing the curriculum costs 93%.

## Assumptions
- The LLM reliably generates executable code from natural-language task descriptions.
- Minecraft's discrete action space with text feedback suffices for learning.
- Vector similarity over skill descriptions correlates with compositional usefulness.
- Task success is deterministically verifiable from chat logs and state inspection.

## Limitations / Failure Modes
- High proprietary-API cost and dependence on a black-box model.
- Occasional hallucination, and the agent sometimes gets stuck despite refinement.
- Text-only interaction, no visual perception.

## Reusable Ingredients
- **The skill library itself** — code-as-skill, description-embedded, retrieved top-k and composed — the direct conceptual ancestor of file-based Agent Skills and of retrieval systems like SkillFlow.
- Self-verification as an admission gate before a skill enters the library.
- Code-as-actions for interpretability and compositionality.
- LLM-as-curriculum-generator.

## Open Questions
- How do skill-library embeddings scale to thousands of skills?
- What minimum context length enables effective skill retrieval?
- How should conflicting or contradictory skills be resolved?

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Establishes the lineage for the whole SKILL.md line documented in `skills-design-survey.md`: retrieval over description embeddings, verification-gated admission, and composition of stored skills all originate here, and its open question about scaling skill retrieval is precisely what SkillFlow and SkillCorpus now attempt to answer.

