---
type: claim
node_id: claim:skills-became-cross-vendor-distribution-channel
name: "Agent Skills became a cross-vendor format and a developer-relations distribution channel within nine months"
description: "Microsoft, GitHub, Cloudflare, Elastic, HashiCorp, Supabase, Vercel, LangChain and OpenAI all ship first-party skills or skill infrastructure; vendors publish their own docs as skills."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D4"
tags: ["agent-skills", "standardisation", "vendor-adoption", "docs-as-skills", "industry-evidence"]
date: 2026-07-29
added: 2026-07-29T10:08:54Z
---

# Agent Skills became a cross-vendor format and a developer-relations distribution channel within nine months

**status:** `drafted`

## Statement
Between October 2025 and July 2026 the SKILL.md format moved from a single-vendor convention to a cross-vendor artefact with independent implementations, a package manager, and a discovery RFC: Microsoft Agent Framework implements the frontmatter contract field-for-field plus MCP-hosted skills under a skill:// URI scheme; GitHub shipped 'gh skill' (install/search/update/publish/preview) targeting agentskills.io with per-host install paths; Cloudflare drafted /.well-known/agent-skills/index.json with SHA-256 digests. A distinct adoption mode also appeared that prior passes did not model: infrastructure vendors publishing their own product documentation as skills so that customers' coding agents ingest it correctly.

## Honest scope
Does NOT establish that skills behave identically across harnesses - every portability claim found is documentation-derived, and no source measured same-file behaviour on two runtimes. The Cloudflare RFC is a draft with no other named participating vendors. Organisation sweeps were rate-limited, so absence of an organisation from the list is not evidence it ships nothing.

## Evidence chain
Microsoft Learn Agent Skills doc (updated 2026-07-10): name<=64, description<=1024, license, compatibility<=500, metadata, allowed-tools marked experimental; advertise ~100 tokens/skill, load <5000 tokens recommended. GitHub Changelog 2026-04-16: gh skill with --agent claude-code|cursor|codex|gemini|antigravity. cloudflare/agent-skills-discovery-rfc v0.2.0 draft, 2026-01-17 / 2026-03-12. First-party repos measured: openai/skills, microsoft/{skills,azure-skills,waza,SkillOpt}, cloudflare/skills, elastic/agent-skills (70 skills), hashicorp/agent-skills, supabase/agent-skills, langchain-ai/{langchain-skills,skills-benchmarks}, vercel/vercel-plugin (48), BerriAI/litellm-skills, crewAIInc/skills. Adoption curve: 29x repo-creation spike in 2025-10, the month Agent Skills shipped; second spike 2026-04 coincident with gh skill.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

