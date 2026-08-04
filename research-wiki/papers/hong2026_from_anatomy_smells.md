---
type: paper
node_id: paper:hong2026_from_anatomy_smells
title: "From Anatomy to Smells: An Empirical Study of SKILL.md in Agent Skills"
authors: ["David Boram Hong", "Aaron Imani", "Iftekhar Ahmed"]
year: 2026
venue: "arXiv preprint (arXiv:2607.01456)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2607.01456"
  s2: null
tags: ["agent-skills", "skill-md", "empirical-study", "skill-smells", "authoring-practice", "preprint"]
added: 2026-07-27T03:49:59Z
---

# From Anatomy to Smells: An Empirical Study of SKILL.md in Agent Skills

## One-line thesis
First systematic study of SKILL.md as a software artifact: a 13/44-level component taxonomy from 238 real skills plus skill smells derived from a multivocal review of 29 sources; over 99% of files carry at least one smell and smells rarely disappear as skills evolve.

## Problem / Gap
SKILL.md bodies are unstructured Markdown left entirely to the author, and despite rapid adoption nothing was known about how they are actually written or whether published authoring guidelines are followed in practice.

## Method
Three stages: (1) qualitative analysis of 238 real-world skills producing a taxonomy of 13 higher-level and 44 lower-level semantic components; (2) a multivocal literature review of 29 guidance sources, from which violations are formalized as 26 **skill smells** in nine families — Under-Specified Guidance, Over-Prescribed Guidance, Missing Verification & Feedback, Context Bloat, Missing Safeguards, Inadequate Contextual Grounding, Security Hazards, Convention & Style Violations, Unstructured Output; (3) an automated Skill Smell Detector combining rule-based scripts for 5 statically detectable smells with Qwen3.6-27B (4-bit, thinking mode, per-smell definitions with positive/negative examples) for the 21 semantic ones, reaching weighted F1 = 0.78.

## Key Results
- **Over 99% of SKILL.md files contain at least one skill smell**; only one skill in the sample was clean; the average skill carries **10.5 smells**.
- Eleven smells appear in over 50% of files; the **Rationalization Loophole** smell affects **94%** of skills.
- Most prevalent components: Task (74.4%), Introduction (63.5%), References (57.1%).
- Longitudinal analysis of 142 skills over 35 weeks found **no systematic evidence that smells are corrected over time** — once introduced they persist across commits.

## Assumptions
- The 29 reviewed sources collectively constitute legitimate best practice, so deviations are defects rather than alternatives.
- A 238-skill sample represents the broader ecosystem.
- An LLM detector at weighted F1 = 0.78 is accurate enough to support prevalence claims.
- Component taxonomy derived qualitatively generalizes beyond the coded sample.

## Limitations / Failure Modes
- Smell definitions inherit whatever bias exists in the 29 grey-literature sources; several of those prescriptions are themselves empirically untested (see `xu2026_skill_availability_presentation`).
- F1 = 0.78 leaves meaningful detector error under prevalence figures reported near 99%.
- Prevalence is measured, not linked to downstream task success — no evidence yet that smelly skills perform worse.
- 35-week longitudinal window is short relative to the ecosystem's age.

## Reusable Ingredients
- **The 26-smell taxonomy plus detector design** — directly adaptable as a lint pass over the ARIS `.claude/skills/` corpus.
- The 13/44 component taxonomy as a checklist for what a complete SKILL.md contains.
- The hybrid static-plus-LLM detection split, which keeps cheap checks cheap.

## Open Questions
- Do skill smells actually degrade agent task success, or are they cosmetic?
- Can smells be auto-remediated without human review, and would authors accept such fixes?
- Why do authors never revisit smells — lack of awareness, lack of tooling, or lack of incentive?

## Claims
- `claims/skill-authoring-practice-gap` (supports)
- `claims/presentation-granularity-weak-effect` (contradicts — presumes authoring style matters materially)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
The single most directly applicable paper for ARIS skill hygiene: it converts the informal doctrine catalogued in `skills-design-survey.md` into a checkable smell list, and its persistence finding predicts that ARIS skill defects will not self-correct without an explicit lint gate. Note the tension with the controlled study, which found presentation effects small.

