---
type: paper
node_id: paper:wang2026_skillcorpus_consolidating_evaluating
title: "SkillCorpus: Consolidating and Evaluating the Open Skill Ecosystem for Real-World LLM Agents"
authors: ["Yanze Wang", "Pengfei Yao", "T R Sun", "Chuanrui Hu", "Y H Xiao", "Yunyun Han", "Yifan Chen", "Jun Sun", "Yafeng Deng"]
year: 2026
venue: "arXiv preprint (arXiv:2607.15557)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2607.15557"
  s2: null
tags: ["agent-skills", "ecosystem", "corpus", "skill-retrieval", "taxonomy", "preprint"]
added: 2026-07-27T03:49:58Z
---

# SkillCorpus: Consolidating and Evaluating the Open Skill Ecosystem for Real-World LLM Agents

## One-line thesis
Crawls ~821,000 community skills and filters them to 96,401 across a 16-class taxonomy with utility/robustness/safety facets; a retrieval-and-selection stack yields consistent but bounded gains (+7.5 pp on SkillsBench), limited by corpus coverage and harness boundaries.

## Problem / Gap
The open skill ecosystem is large but fragmented, redundant, and uneven in quality, and it was unknown whether consolidating it into a single curated corpus actually helps real agent tasks, or where that help stops.

## Method
A four-stage pipeline: (1) aggregation from 62 public sources via five ingestion mechanisms; (2) six-stage curation including parsing, two-tier deduplication (exact matching removes 59.7%; semantic cosine > 0.90 with LLM adjudication for borderline cases), LLM quality judgment, and safety/license gates; (3) matching with a fine-tuned embedding and ranking stack plus an LLM selector that reads full skill bodies before injection; (4) evaluation across three benchmarks. Quality is decomposed into three facets — utility (task class well scoped with clear triggers), robustness (body consistent with promised functionality), safety (injection, credential leakage) — scored 0.50u + 0.35r + 0.15s under a 19-flag taxonomy with five hard gates. Output: 96,401 skills from ~821,000 crawled, under a 16-class taxonomy (Dev 22.4%, Data 14.1%, Writing 8.2%, DevOps-Infra 7.8%).

## Key Results
- Consistent gains across 407 tasks: **SkillsBench +7.5 pp**, QwenClawBench +2.79 pp, GDPVal +1.51 pp; all exceed twice their standard error.
- **Coverage boundary**: per-task gain tracks retrieval-match score — high-coverage tasks gain **+25.1 pp**, low-coverage categories only **+2.2 pp**. Where the corpus lacks skills, gains floor at zero rather than going negative.
- **Harness boundary**: identical pre-computed skill selections produce different outcomes per harness — Raven +13.4 pp vs OpenClaw +5.8 pp on SkillsBench (Qwen3.5-397B). Traces suggest OpenClaw stops after reasoning while Raven completes execute-verify-fix loops.
- Conclusion: skill utility is **a joint property of corpus and harness**, not of the skill alone.

## Assumptions
- Crawled public repositories are a representative sample of the open skill ecosystem.
- LLM-based quality judgment and the 19-flag taxonomy approximate human quality assessment well enough to gate a corpus.
- A composite score weighting utility above robustness above safety reflects downstream usefulness.
- Retrieval-match score is a valid proxy for corpus coverage of a task.

## Limitations / Failure Modes
- On high-baseline benchmarks (GDPVal, QwenClawBench) judge noise and ceiling effects compress observable gains.
- Evaluated on two open backbones plus one frontier robustness check, so backbone generalization is partial.
- Safety facet is a gate, not an adversarial evaluation; it does not test the attacks in `saha2026_under_hood_skillmd`.
- Dataset, models and code released only upon acceptance (2026 preprint).

## Reusable Ingredients
- **The three-facet quality decomposition (utility / robustness / safety) with hard-gate flags** — a directly portable acceptance rubric for an internal skill corpus.
- Two-tier dedup (exact then semantic with LLM adjudication) for any growing skill library.
- The coverage-boundary diagnostic: correlate per-task gain with retrieval-match to tell a coverage problem from a harness problem.

## Open Questions
- What harness affordances (execute-verify-fix loops) are necessary for skills to pay off, and can they be specified rather than discovered?
- How should a corpus be grown to close coverage gaps in a targeted way rather than by bulk crawling?

## Claims
- `claims/fewer-focused-skills-beat-bundles` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
The harness-boundary result is the most actionable finding for ARIS: a well-written skill produces very different returns depending on whether the harness runs execute-verify-fix loops, which is exactly what ARIS skills encode as validator loops. It argues for keeping feedback loops mandatory in ToxAgent SOP skills rather than optional.

