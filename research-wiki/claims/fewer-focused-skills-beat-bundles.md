---
type: claim
node_id: claim:fewer-focused-skills-beat-bundles
name: "Focused skill bundles outperform exhaustive ones"
description: "Loading more skills degrades performance; selection quality dominates library size."
node_type: claim
status: drafted
provenance: "external-literature"
tags: ["agent-skills", "skill-selection", "retrieval", "context-engineering"]
date: 2026-07-27
added: 2026-07-27T03:51:02Z
---

# Focused skill bundles outperform exhaustive ones

**status:** `drafted`

## Statement
Agent performance is maximized by a small number of task-relevant skills (roughly three or fewer modules); adding irrelevant skills to context degrades results, making retrieval and selection the binding constraint rather than library size.

## Honest scope
SkillsBench measures bundle-size effect directly; SkillFlow measures the retrieval framing over a ~36K-skill corpus; SkillCorpus measures a curated 96,401-skill corpus. All preprints.

## Evidence chain
SkillsBench: focused Skills with at most three modules outperform larger or exhaustive bundles, and smaller models with Skills can match larger models without them. SkillFlow: 'equipping an agent with too many skills, particularly irrelevant ones, degrades performance'; retrieval reaches 84.1% of the oracle ceiling. SkillCorpus: gains bounded by a coverage boundary and a harness boundary (+7.5 pp max).

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

