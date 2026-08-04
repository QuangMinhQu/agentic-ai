---
type: claim
node_id: claim:no-shared-agent-definition-contract
name: "The vendor agent format and the largest registry schema have diverged past compatibility"
description: "A registry schema that forbids twelve legitimate vendor fields rejects 92.9% of the wild corpus and 41.2% of its own contents."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D7"
tags: ["agents", "subagents", "registry", "interoperability", "industry-evidence"]
date: 2026-07-30
added: 2026-07-30T11:29:18Z
---

# The vendor agent format and the largest registry schema have diverged past compatibility

**status:** `drafted`

## Statement
Claude Code publishes a 16-field subagent frontmatter format. The largest agent directory measured, davepoon/buildwithclaude, validates submissions with AJV against a schema requiring name+description+category, setting additionalProperties:false, and constraining tools to a string matching ^[A-Za-z, ]+$. Two of those constraints are genuine incompatibilities: additionalProperties:false forbids all twelve optional vendor fields including model (53.8% of the Claude-targeted subset) and color, so a conforming submission cannot express model routing, permission mode, hooks, memory, MCP scoping or worktree isolation; and the tools regex structurally cannot express an MCP tool name, the YAML-list form (20.7%), or the documented Agent(worker) syntax. Validated over 1,884 Claude-targeted definitions the schema rejects 92.9%, and the registry's own repository reaches only 58.8% conformance, with 52 of its own files carrying the model field its schema forbids. Every other major collection scores 0%. Separately, high-star collections converge on distribution rather than schema: wshobson/agents ships 7 harness targets and affaan-m/ECC ships 8, spanning Claude Code, Cursor, Gemini, opencode and Codex manifests.

## Honest scope
REFRAMED after cross-model review. The registry schema governs submissions to a web directory, not agent files in general, and it is entitled to house rules: the required category field (whose own schema description reads 'Category for organizing the subagent') and the 500-char description cap are indexing artifacts, not protocol claims. Since category accounts for 92.6 of the 92.9 percentage points, the headline rejection rate is mostly house rules; the genuine incompatibilities reject 75.3% (additionalProperties) and 8.9%+14.9% (tools pattern). The claim is therefore about divergence between this registry and the vendor format, NOT proof that no portable agent format could exist. Star counts are single-day GitHub search API values, unverified against a second source.

## Evidence chain
scripts/subagent-schema.json read verbatim from the cloned repository, re-implemented and run over the corpus, with a per-repository control. Multi-harness manifest inventory by direct filesystem check of the 42 clones. Tables in research-reports/agents-industry-report.md section 5; review disposition in Appendix C.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

