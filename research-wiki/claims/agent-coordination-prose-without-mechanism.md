---
type: claim
node_id: claim:agent-coordination-prose-without-mechanism
name: "Community agent definitions describe coordination they cannot perform"
description: "22.9% of agent definitions carry an inter-agent coordination section; 1.4% of those grant any delegation mechanism."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D7"
tags: ["agents", "subagents", "orchestration", "industry-evidence", "coordination"]
date: 2026-07-30
added: 2026-07-30T11:21:57Z
---

# Community agent definitions describe coordination they cannot perform

**status:** `drafted`

## Statement
The most common H2 heading across 2,118 deduplicated agent definitions is 'Communication Protocol' (13.0%), ahead of 'Development Workflow' (11.8%) and 'Integration with Other Agents' (10.4%). 484 definitions (22.9%) carry an inter-agent coordination section, and of those only 7 (1.4%) contain any delegation mechanism -- the Agent/Task tool in their tools list or a reference to it in the body. Corpus-wide, 0.7% of bodies mention the delegation tool at all, 2.2% mention subagents, and the delegation tool is granted by only 9.6% of the agents that restrict tools. This reproduces, one abstraction layer up, the D1 finding that the LLM-era industry ships problem statements and prose where its pre-LLM ancestors shipped mechanisms.

## Honest scope
The 1.4% figure is a lower bound on intent, not a proof of impossibility: an agent that omits tools entirely (43.4% of the corpus) inherits the delegation tool and could in principle delegate. The measurement asks whether the file grants or references the mechanism it describes, which is the authoring defect of interest. It does not measure whether such sections harm task outcomes.

## Evidence chain
analyze.py H2-heading census + conformance.py section E over the same 2,118-file corpus; second code path (lint_agents.py rule E080) reports 29.0% coordination-without-mechanism over a 496-file slice of wshobson/agents, VoltAgent/awesome-claude-code-subagents and 0xfurai/claude-code-subagents. Vendor mechanics that make the sections inert are documented: subagents report only to their caller, peer messaging requires SendMessage plus a sibling roster, and the Agent(type) allowlist is ignored inside a subagent definition.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

