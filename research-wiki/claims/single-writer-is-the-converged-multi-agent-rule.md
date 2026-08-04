---
type: claim
node_id: claim:single-writer-is-the-converged-multi-agent-rule
name: "Fan out over reading and judging, keep writing single-threaded"
description: "Five shipped primitives from three vendors enforce single-writer; the two doctrine camps are compatible on this point, not convergent."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D7"
tags: ["agents", "multi-agent", "orchestration", "industry-evidence", "doctrine"]
date: 2026-07-31
added: 2026-07-31T03:59:11Z
---

# Fan out over reading and judging, keep writing single-threaded

**status:** `drafted`

## Statement
Five mechanisms shipped by three independent vendors enforce the same shape: Claude Code subagents return a summary to the caller and the caller writes; dynamic workflow scripts have no filesystem or shell access, only the agents they spawn do; agent teams have no worktree isolation between teammates, so the documented remedy is manual file-ownership partitioning; Claude Code's built-in Explore and Plan agents are read-only with Write and Edit denied; opencode's built-ins split explore/scout/plan/summary from build. The doctrine literature is compatible with this at one point: Cognition (2025-06-12) argued against multi-agent entirely, Anthropic argued for it and then published failure modes for its own architecture (2026-01-23: 3-10x tokens, context loss at handoffs, telephone game, early victory, problem-centric decomposition), and Cognition revised (2026-04-22) to say multi-agent works where writes stay single-threaded and additional agents contribute intelligence rather than actions, while parallel-writer swarms still fail.

## Honest scope
CORRECTED after manual cross-model review: an earlier version framed this as two rival doctrines CONVERGING. That overstates the symmetry. Camp A (Cognition) moved partway onto Camp B's (Anthropic's) ground; Camp B refined its own pro-multi-agent position by adding failure modes without moving toward Camp A. The defensible claim is COMPATIBILITY at one point -- both warn against parallel writers and both endorse a clean-context reviewer -- not mutual convergence. The mechanism evidence is independent of the doctrine story and is what the claim actually rests on. Nobody has published an experiment comparing single-writer against parallel-writer architectures on the same workload; the 3-10x token figure is a vendor estimate with no published method. Nothing in any harness enforces single-writer: the only mechanism making it structural for a writing agent is isolation: worktree or a PreToolUse hook. Treat as the best-supported design heuristic in the field, not an established result.

## Evidence chain
cognition.com/blog/dont-build-multi-agents (2025-06-12); cognition.com/blog/multi-agents-working (2026-04-22); claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them (2026-01-23); code.claude.com/docs/en/{sub-agents,agent-teams,workflows}.md and sst/opencode agents.mdx, read directly 2026-07-30, re-verified 2026-07-31. Synthesis and the correction in research-reports/agents-industry-report.md section 3.1; applied to a live architecture decision in .opencode/agent/docx.md (the single docx operator agent; the 2026-07-30 design note that first recorded it has been deleted).

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

