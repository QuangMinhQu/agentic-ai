---
type: claim
node_id: claim:agent-governance-surface-is-unused
name: "The per-agent governance surface is shipped and unused"
description: "Across 2,118 real agent definitions, permissionMode/hooks/mcpServers/background are used 0.0% of the time, so a shared agent file cannot carry its own guarantees."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D7"
tags: ["agents", "subagents", "industry-evidence", "governance", "frontmatter"]
date: 2026-07-30
added: 2026-07-30T11:29:18Z
---

# The per-agent governance surface is shipped and unused

**status:** `drafted`

## Statement
Claude Code ships a 16-field subagent frontmatter contract of which only name and description are required. First-hand measurement of 2,118 deduplicated agent definitions from 42 high-star GitHub repositories (2026-07-30) finds a mean of 3.32 official fields per agent (median 3): description 99.9%, name 98.7%, tools 59.2%, model 51.7%, color 19.1%. The four fields constituting the per-agent governance surface -- permissionMode, hooks, mcpServers, background -- are used by 0.0%; skills 0.05% (one file), memory 0.8%, disallowedTools 1.0%. 43.4% omit tools entirely and inherit every tool available to subagents; 63.9% of those that do restrict still grant Bash. 27.2% carry at least one non-spec field the harness never reads, across 44 invented names, including allowedTools (1.6%), the slash-command field name, so those agents are unrestricted while appearing restricted.

## Honest scope
CRITICAL SCOPE, added after cross-model review: 0.0% frontmatter adoption does NOT mean these agents run ungoverned. Session-level governance is invisible in these files -- settings.json hooks fire inside subagents, permission rules and modes can come from settings or CLI flags, and MCP servers can be configured project-wide. The claim is bounded to the agent-definition layer, and what survives is that a shared agent file cannot carry its own guarantees: copied into another repository, whatever session-level configuration protected it stays behind. Also file-weighted, not author-weighted: SHA dedup removes byte-identical copies only, so template families survive and every percentage is a rate among files. Static analysis only -- no running agent was observed. No claim is made that using these fields improves outcomes; no A/B measurement of agent-definition efficacy was found.

## Evidence chain
parse_corpus.py + conformance.py over 6,688 frontmatter markdown files from 42 depth-1 clones; contract transcribed from code.claude.com/docs/en/sub-agents.md and tools-reference.md fetched 2026-07-30. Claude-targeted subset (n=1,884, excluding 234 GitHub Copilot .agent.md files) moves no field by more than 2.3pp. Reproduced through a second independent code path (experiments/lint_agents.py) over a 496-file slice of the three largest collections: 98.2% no governance field. Numbers in research-reports/agents-industry-report.md sections 4.2 and 4.9; cross-model review disposition in Appendix C.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

