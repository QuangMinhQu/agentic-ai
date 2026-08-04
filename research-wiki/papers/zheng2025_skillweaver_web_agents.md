---
type: paper
node_id: paper:zheng2025_skillweaver_web_agents
title: "SkillWeaver: Web Agents can Self-Improve by Discovering and Honing Skills"
authors: ["Boyuan Zheng", "Michael Y. Fatemi", "Xiaolong Jin", "Zora Zhiruo Wang", "Akshat Gandhi", "Yueqi Song", "Yuji Iketani", "Jayanth Srinivasa", "Gaowen Liu", "Graham Neubig", "Yu Su"]
year: 2025
venue: "arXiv preprint (arXiv:2504.07079)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2504.07079"
  s2: null
tags: ["agent-skills", "self-improvement", "skill-synthesis", "web-agents", "skill-transfer", "preprint"]
added: 2026-07-27T03:49:59Z
---

# SkillWeaver: Web Agents can Self-Improve by Discovering and Honing Skills

## One-line thesis
Agents autonomously synthesize reusable skills as APIs by exploring a website, practicing, and distilling experience; yields 31.8% relative gain on WebArena and up to 54.3% when strong-agent APIs are transferred to weaker agents.

## Problem / Gap
Web agents overfit to specific site structures and lack self-improvement: existing methods either need external supervision or store natural-language routines that cannot be formally verified, with no explicit abstraction of reusable procedural knowledge.

## Method
A three-stage skill-centric loop. **Discovery**: the LLM inspects webpage observations (screenshots, URLs, accessibility trees) and proposes novel short-horizon skills targeting reusable functionality. **Practice**: a base agent attempts the proposed task, an LLM reward model judges success, and successful trajectories are synthesized into Python functions. **Distillation**: synthesized APIs are hardened as standalone unit tests, with the LLM generating parameter values as test cases. Iterating expands a library of lightweight, plug-and-play APIs.

## Key Results
- WebArena success 25% -> 38% over 160 iterations; **31.8% relative improvement**, and **39.8%** on real-world websites.
- **Skill transfer**: APIs synthesized by strong agents lift weaker agents by **40-133%** across five websites (up to 54.3% on WebArena).

## Assumptions
- LLMs can reliably identify reusable skills and generate functional test cases.
- The reward model determines task completion accurately enough to gate library admission.
- Short-horizon single-API-call skills compose into complex behaviors.

## Limitations / Failure Modes
- Test-case generation quality is the acknowledged weak link in LLM reasoning here.
- Composition and generalization mechanisms across synthesized APIs remain underdeveloped.
- Practice-time exploration cost is substantial (160 iterations).

## Reusable Ingredients
- **Verification-gated skill admission**: a skill enters the library only after passing generated unit tests — the strongest available answer to the corpus-quality problem raised by SkillFlow.
- The propose -> practice -> distill curriculum as a template for auto-authoring skills.
- Demonstrated **skill transfer from strong to weak agents**, which supports the Anthropic Claude A / Claude B authoring loop empirically.

## Open Questions
- Do better exploration strategies materially improve discovery?
- Can composition and generalization emerge autonomously rather than being engineered?
- How does knowledge transfer behave across heterogeneous agent architectures?

## Claims
_No claims tracked yet — populate via /proof-checker._

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
The empirical anchor for Anthropic's stated future direction of agents authoring and evaluating their own skills, and for the ARIS `/meta-optimize` loop. Its verification-gated admission rule is the mechanism ARIS would need before allowing auto-generated skills into `.claude/skills/`.

