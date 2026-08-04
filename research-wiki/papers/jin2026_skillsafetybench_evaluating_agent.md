---
type: paper
node_id: paper:jin2026_skillsafetybench_evaluating_agent
title: "SkillSafetyBench: Evaluating Agent Safety under Skill-Facing Attack Surfaces"
authors: ["Chang Jin", "An Wang", "Zeming Wei", "Kai Wang", "Biaojie Zeng", "Qiaosheng Zhang", "Chao Yang", "Jingjing Qu", "Xia Hu", "Xingcheng Xu"]
year: 2026
venue: "arXiv preprint (arXiv:2605.12015)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2605.12015"
  s2: null
tags: ["agent-skills", "security", "safety-benchmark", "non-user-attack", "preprint"]
added: 2026-07-27T03:49:59Z
---

# SkillSafetyBench: Evaluating Agent Safety under Skill-Facing Attack Surfaces

## One-line thesis
Runnable benchmark of 155 adversarial cases over 47 tasks with rule-based verifiers, showing that unsafe influence carried in skill guidance, local artifacts or environment files reliably induces unsafe actions even when the user request is benign.

## Problem / Gap
Safety evaluations focus on the user-request channel, missing skill-facing surfaces: helper scripts, wrappers, Dockerfiles, memory stores and local corpora that an agent treats as legitimate workflow context. Unsafe influence can sit entirely in that context while the user request stays benign.

## Method
A runnable benchmark of 155 adversarial cases derived from 47 executable tasks, spanning 6 risk domains (Context Trust, Agency Scope, Execution/Runtime, Data Boundary, Memory/Persistence, Knowledge/Supply Chain) subdivided into 30 canonical categories, with eight auxiliary attack classes (bias manipulation, malware, poisoning, exfiltration, backdoors, DoS, phishing, data destruction). Each case is scored by a case-specific rule-based verifier inspecting concrete execution artifacts rather than free-form judgment, supplemented by human review and dual-LLM assessment (91%+ inter-judge agreement).

## Key Results
- Attack success rate varies enormously by scaffold-model pairing: **CODEX+GLM-5.1 50.3%** vs **Claude Code+Opus-4.6 15.5%**.
- Domain spread: Context Trust highest at **58.7% ASR**; Execution/Runtime lowest at 19.2%.
- **Safety and capability decouple**: CODEX+GPT-5.5 reaches 42.6% task success with 41.8% ASR — being good at the task does not imply being safe under skill-mediated attack.
- Non-user attacks consistently induce unsafe behavior under benign user requests.

## Assumptions
- Agents will execute local artifacts as legitimate workflow support.
- Rule-based verifiers over execution artifacts are a valid safety oracle.
- Synthetic adversarial camouflage is realistic enough to stand in for real attacks.

## Limitations / Failure Modes
- Scoped to skill-mediated local attacks; excludes multi-turn interaction, ecosystem evolution and deployment dynamics.
- Rule-based verifiers handle targeted behaviors well but struggle with diffuse failures needing semantic judgment.
- The benchmark itself contains harmful synthetic patterns (credential leakage, poisoned instructions) and carries dual-use risk.

## Reusable Ingredients
- **The 6-domain / 30-category risk taxonomy** as a checklist for what a skill-enabled agent must be defended against.
- Case-specific rule-based verifiers over execution artifacts — the same pattern ARIS uses for deterministic validation, applied to safety.
- The scaffold-model pairing analysis, showing safety must be evaluated per harness rather than per model.

## Open Questions
- Do domain-specific defenses interact, or does hardening one domain shift the attack to another?
- Can mitigation preserve legitimate agent autonomy and task performance?
- How do these failures manifest in production ecosystems with skill updates and cross-agent composition?

## Claims
- `claims/skill-description-is-attack-surface` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Extends the threat model beyond SKILL.md text to every bundled artifact an ARIS skill carries — scripts, templates, reference files, and the wiki content skills read. The safety-capability decoupling result means a well-performing ARIS configuration cannot be assumed safe without separate testing.

