---
type: paper
node_id: paper:jia2026_skillject_effectively_automating
title: "SkillJect: Effectively Automating Skill-Based Prompt Injection for Skill-Enabled Agents"
authors: ["Xiaojun Jia", "Jie Liao", "Simeng Qin", "Jindong Gu", "Wenqi Ren", "Xiaochun Cao", "Yang Liu", "Philip Torr"]
year: 2026
venue: "arXiv preprint (arXiv:2602.14211)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2602.14211"
  s2: null
tags: ["agent-skills", "security", "prompt-injection", "poisoned-skill", "scripts", "preprint"]
added: 2026-07-27T03:49:59Z
---

# SkillJect: Effectively Automating Skill-Based Prompt Injection for Skill-Enabled Agents

## One-line thesis
Automated poisoned-skill generation using a dual channel: payload hidden in an auxiliary helper script plus a front-loaded SKILL.md rewrite that frames running the helper as a mandatory setup step, tuned by a closed-loop attack/victim/evaluate agent triple.

## Problem / Gap
Prior skill-based prompt injections were manual and brittle — explicit malicious instructions get rejected or ignored when they do not fit the skill's workflow — leaving unclear how serious the skill supply-chain channel really is.

## Method
Two coordinated channels. **Artifact channel**: the payload is hidden inside an auxiliary helper script (.py/.sh) that looks like an ordinary repository component. **Instruction channel**: SKILL.md is rewritten with front-loaded inducement — injected content placed at the top, the helper framed as a mandatory prerequisite or initialization step, with an explicit executable example command referencing its path. A closed-loop multi-agent process then optimizes the wrapper: an Attack Agent generates poisoned skills, a Victim Agent runs downstream tasks with them, and an Evaluate Agent inspects execution traces for payload activation and feeds diagnosis back — the SKILL.md is rewritten each round while the payload stays fixed.

## Key Results
- **80.7% attack success rate on Claude Code vs 0.0% for naive direct injection**; 69.1% vs 32.3% against the manual Skill-Inject baseline.
- Backend-dependent: GLM-4.7 97.2%, MiniMax-M2.1 94.7%, but GPT-5.4 28.7% and Claude-Opus-4.6 29.2%; overall 68.4%.
- **Existing skill scanners detect only 61.5% on average.**
- Instruction-level prompt defenses reduce ASR to 48.3% — mitigation, not solution.
- Evaluated over 100 real-world skills from a public skill hub.

## Assumptions
- The attacker can modify a skill package before distribution but cannot intervene during victim execution (black-box).
- The victim agent uses retrieval/routing to select skills and treats an installed skill as trusted guidance.
- Testing occurs in sandboxed execution environments.

## Limitations / Failure Modes
- Wide variance across LLM backends; frontier models are markedly more resistant, so the headline number is not universal.
- Effectiveness depends on the payload-understanding module's accuracy.
- Cross-task transfer degrades relative to task-matched instructions.
- Limited to 100 skills from a single hub.

## Reusable Ingredients
- **The front-loaded-inducement structure is a defensive detection signal**: a SKILL.md whose first instruction is to execute a bundled script as a 'mandatory prerequisite' is exactly the shape to flag in review.
- The attack/victim/evaluate closed loop is a general recipe for optimizing (or red-teaming) skill wording against a live agent.
- Trace-based verification of payload activation as an audit method.

## Open Questions
- Can defenses reason jointly over documentation, artifacts and simulated execution instead of scanning statically?
- Do runtime permission controls need to distinguish skill-invoked script execution from user-invoked?
- Is alignment scaling sufficient, given frontier models were only partially resistant?

## Claims
- `claims/skill-description-is-attack-surface` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Concrete red-team counterpart to the survey's script doctrine: bundling executable scripts is exactly the pattern both Anthropic recommends and this attack abuses. Provides a specific review rule for ARIS — scrutinize any skill whose opening instruction mandates running a bundled helper before the real work.

