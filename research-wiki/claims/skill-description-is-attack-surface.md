---
type: claim
node_id: claim:skill-description-is-attack-surface
name: "SKILL.md description is operational text, not documentation"
description: "The same field that drives discovery also drives adversarial selection and governance evasion."
node_type: claim
status: drafted
provenance: "external-literature"
tags: ["agent-skills", "security", "supply-chain", "skill-description"]
date: 2026-07-27
added: 2026-07-27T03:51:02Z
---

# SKILL.md description is operational text, not documentation

**status:** `drafted`

## Statement
Because agent harnesses select skills from natural-language name/description metadata alone, that metadata functions as executable control surface: adversarial phrasing can win retrieval placement, bias selection between functionally equivalent skills, and evade governance review without touching skill code.

## Honest scope
Demonstrated on real registry skills with realistic registry mechanisms (Saha et al. 2026) and on skill-enabled CLI agent platforms (SkillJect, SkillSafetyBench). Preprints; attack success is registry- and harness-dependent.

## Evidence chain
Saha et al.: up to 86% pairwise win rate and 80% Top-10 placement in discovery, 77.6% selection rate for adversarial variants, 36.5-100% governance evasion. SkillJect: front-loaded SKILL.md rewrite framing a payload helper script as mandatory setup substantially outperforms direct injection. SkillSafetyBench: 155 adversarial cases induce unsafe behavior under benign user requests.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

