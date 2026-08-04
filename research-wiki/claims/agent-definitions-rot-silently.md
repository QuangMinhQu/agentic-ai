---
type: claim
node_id: claim:agent-definitions-rot-silently
name: "Agent definitions rot silently: stale tool names narrow an agent with no error"
description: "10.7% of definitions with a tools list name a tool the harness cannot resolve; a partially stale list is silently narrowed rather than rejected."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D7"
tags: ["agents", "subagents", "tooling", "industry-evidence", "drift"]
date: 2026-07-30
added: 2026-07-30T11:30:49Z
---

# Agent definitions rot silently: stale tool names narrow an agent with no error

**status:** `drafted`

## Statement
Claude Code resolves an agent's tools list against a 43-tool inventory. A list in which some entries do not resolve is silently narrowed; only a list where nothing resolves refuses to launch. Measured over 1,049 Claude-vocabulary definitions carrying a tools line, 10.7% name at least one unresolvable tool -- LS alone in 106 files, plus TeamCreate/TeamDelete which the agent-teams doc states no longer exist -- and 198 files name MultiEdit, which the permissions doc now calls the legacy MultiEdit tool. None named only unresolvable tools, so none hard-failed: they launch quieter and weaker than their authors intended, with no error. Separately, background execution has been the default since v2.1.198 and a background subagent keeps only 19 built-ins plus MCP tools, so the same definition resolves to different tools in foreground and background. The Task tool was renamed Agent in v2.1.63 with the alias still honoured, so Task references are NOT an instance of this rot.

## Honest scope
The dated-model-pin variant of this finding is heavily concentrated: 137 of 139 dated pins (99%) are one collection, 0xfurai/claude-code-subagents, which sets model: claude-sonnet-4-20250514 in all 138 of its files. The corpus-wide 6.5% is one author's default replicated 137 times, so it is the right illustration and the wrong basis for a rate. Tool-name resolution was checked against a docs snapshot fetched 2026-07-30; the harness inventory changes, so the measurement dates quickly. Static analysis only: no agent was launched to confirm the narrowing behaviour, which is taken from the documentation.

## Evidence chain
Paren-aware tokenizer over raw frontmatter tools values, checked against the 43-tool inventory extracted from code.claude.com/docs/en/tools-reference.md (2026-07-30), with documented aliases and the legacy set handled separately. Second code path: experiments/lint_agents.py rules E041/W041/E060. Numbers in research-reports/agents-industry-report.md sections 4.4 and 4.9.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

