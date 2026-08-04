---
type: paper
node_id: paper:li2025_skillflow_scalable_efficient
title: "SkillFlow: Scalable and Efficient Agent Skill Retrieval System"
authors: ["Fangzhou Li", "Pagkratios Tagkopoulos", "Ilias Tagkopoulos"]
year: 2025
venue: "arXiv preprint (arXiv:2504.06188)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2504.06188"
  s2: null
tags: ["agent-skills", "skill-retrieval", "context-pollution", "preprint"]
added: 2026-07-27T03:49:59Z
---

# SkillFlow: Scalable and Efficient Agent Skill Retrieval System

## One-line thesis
Frames skill acquisition as information retrieval over ~36K GitHub SKILL.md files via a four-stage pipeline; raises SkillsBench Pass@1 from 9.2% to 16.4% but yields zero gain on Terminal-Bench, showing retrieval fails when the corpus lacks runnable high-quality skills.

## Problem / Gap
Community skill repositories have grown to tens of thousands of entries, but an agent cannot load them all, and loading irrelevant skills actively degrades accuracy and efficiency. No scalable mechanism existed to discover the pertinent procedural knowledge from a massive heterogeneous library.

## Method
Frames skill acquisition as an information-retrieval problem over ~36,000 community SKILL.md files indexed from GitHub, using a four-stage cascade that trades recall for precision: (1) dense bi-encoder retrieval (BAAI/bge-base-en-v1.5) over multi-query decompositions, top 1,000 by cosine similarity; (2) shallow cross-encoder rerank (ms-marco-MiniLM-L-6-v2) on 512-token truncations, 1,000 -> 100; (3) deep cross-encoder rerank (bge-reranker-v2-m3) on 4,096-token context, 100 -> 10; (4) LLM binary relevance filtering (GPT-4o-mini) with optional specificity check, yielding ~5 skills.

## Key Results
- SkillsBench Pass@1: 9.2% -> 16.4%, a **78.3% relative gain** (p_adj = 3.64e-2), reaching **84.1% of the oracle ceiling** (19.5%).
- Retrieval recovered 61.8% of oracle skills; agent utilization 68.8% vs 40.6% for the Vercel baseline (p_adj < 1e-6).
- Stage metrics: dense recall@1000 = 0.905; shallow reranker +48.9% R@1; LLM selector best precision@1 (0.563). Full pipeline ~35 s/task.
- **Terminal-Bench: no significant gain** (SkillFlow 31.8% vs baseline 34.8%), despite a 70.1% skill-use rate.
- Oracle skills differ structurally: median code density 0.39 vs 0.24 (p_adj = 2.83e-12) and 3x more bundled executable artifacts (33.2% vs 13.4%).

## Assumptions
- Community skills follow SKILL.md conventions well enough for consistent parsing and indexing.
- Dense embeddings of descriptions carry sufficient relevance signal for first-stage recall.
- Multi-query decomposition helps recall while single-query focusing helps precision.
- SkillsBench oracle skills are a valid gold standard for retrieval quality.

## Limitations / Failure Modes
- **Retrieval cannot rescue a bad corpus**: on Terminal-Bench the agent used retrieved skills but gained nothing, because the library lacked domain coverage and runnable content.
- Only two benchmarks (87 + 89 tasks), limiting generalization.
- The optional LLM specificity filter added negligible value, suggesting the residual failure is structural (skill quality) rather than semantic (matching).
- Pre-retrieval is fixed at task start; no interleaved retrieval during execution.

## Reusable Ingredients
- **Code density and bundled-artifact rate as measurable skill-quality proxies** — a cheap, objective lint for an internal skill corpus.
- The recall-to-precision cascade (dense -> shallow rerank -> deep rerank -> LLM selection) as a general pattern for procedural-knowledge retrieval.
- Multi-query decomposition for recall, single-query focus for precision.
- An indexed 36K SKILL.md corpus for further research.

## Open Questions
- Can skills be automatically enriched with executable artifacts instead of hand-curated?
- Does interleaved, dynamic retrieval during execution beat fixed pre-retrieval?
- What prevents skill poisoning once retrieval serves an open community corpus at scale?

## Claims
- `claims/skills-improve-agent-task-success` (contradicts — null result on Terminal-Bench)
- `claims/fewer-focused-skills-beat-bundles` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Gives the sharpest caveat for any plan to import community skills into ARIS: retrieval quality is not the bottleneck, corpus quality is. The code-density and bundled-artifact metrics are directly usable as an acceptance gate for ToxAgent SOP skills, matching the Anthropic doctrine that deterministic steps belong in scripts.

