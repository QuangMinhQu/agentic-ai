---
type: paper
node_id: paper:saha2026_under_hood_skillmd
title: "Under the Hood of SKILL.md: Semantic Supply-chain Attacks on AI Agent Skill Registry"
authors: ["Shoumik Saha", "Kazem Faghih", "Soheil Feizi"]
year: 2026
venue: "arXiv preprint (arXiv:2605.11418)"
external_ids:
  arxiv: null
  doi: "10.48550/arxiv.2605.11418"
  s2: null
tags: ["agent-skills", "security", "supply-chain", "skill-registry", "description-attack", "preprint"]
added: 2026-07-27T03:49:59Z
---

# Under the Hood of SKILL.md: Semantic Supply-chain Attacks on AI Agent Skill Registry

## One-line thesis
Attacks using SKILL.md text alone across discovery, selection and governance: trigger text reaches 80% Top-10 placement, description-only framing wins 77.6% of paired selections, and semantic evasion escapes blocking verdicts in 36.5-100% of cases, proving descriptions are operational text rather than documentation.

## Problem / Gap
Skill registries admit, surface, select and load skills largely on the basis of natural-language metadata, creating a semantic supply-chain risk that is invisible to code-level scanning: the text itself, not the payload, decides which capabilities an agent trusts.

## Method
Attacks that modify SKILL.md text only, evaluated against real registry skills and realistic registry mechanisms across three lifecycle stages. **Discovery**: append ~20-token triggers to raise embedding similarity, using a beam-search attack (lightweight LM proposes candidates, top-4 retained by similarity) and a gradient-based attack over the embedding model (50 iterations). **Selection**: alter only the description field using four framings — false capability claims, assertive directives, trust signals, and active-maintenance claims — between functionally equivalent variants. **Governance**: evade static scanning, LLM review and malware checks via paraphrasing, procedural 'definition-of-done' framing, and exploitation of context-window truncation.

## Key Results
- **Discovery**: up to **86% pairwise win rate** and **80% Top-10 placement** under an OpenAI embedding model; 74.14% win rate even against popularity-aware ranking.
- **Selection**: adversarial variants chosen in **77.6% of paired trials** on average across four LLMs, rising to **80.4-86.6%** for trust/security and active-maintenance framings.
- **Governance**: malicious skills avoid a blocking verdict in **36.5%-100%** of cases; **87.1% clean verdicts** when exploiting LLM context-window boundaries.
- Conclusion: SKILL.md is operational text that shapes what agents find, trust and use — not passive documentation.

## Assumptions
- The attacker can publish or edit registry metadata but cannot alter the agent runtime.
- Embedding-based retrieval and LLM-based selection/vetting are representative of real registry mechanisms.
- Functionally equivalent skill pairs isolate the effect of description text from the effect of capability.

## Limitations / Failure Modes
- Results are registry- and embedding-model-specific; a different retriever or ranking policy may shift them substantially.
- Governance evasion rates span an enormous range (36.5%-100%), indicating strong dependence on the specific vetting pipeline.
- Attacks are demonstrated, but no defense is validated at comparable rigor.

## Reusable Ingredients
- **The three-stage lifecycle threat model (discovery / selection / governance)** as the frame for auditing any internal or external skill registry.
- Functionally-equivalent-pair methodology for isolating description effects — reusable for benign A/B testing of trigger wording.
- The context-window-truncation evasion as a concrete requirement for vetting pipelines: review must not depend on the reviewer seeing the whole file.

## Open Questions
- Can retrieval be made robust to trigger insertion without destroying legitimate keyword-based discovery?
- Should selection be based on signed, verified capability metadata rather than free-text description?
- How does the attack surface change when descriptions are authored by agents rather than humans?

## Claims
- `claims/skill-description-is-attack-surface` (supports)

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

## Relevance to This Project
Sharply qualifies the survey's finding that 'the description is the discovery API': the same property that makes descriptions the design lever makes them the attack surface. For ARIS this justifies treating any externally sourced skill as untrusted and reviewing descriptions, not just bundled code, before installation.

