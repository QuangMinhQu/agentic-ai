---
type: claim
node_id: claim:progressive-disclosure-fails-at-scale
name: "Skill advertise cost is confirmed and linear; skill selection reliability at scale is reported but untested"
description: "Post-review revision: the advertise cost CONFIRMS vendor doctrine rather than contradicting it; the selection-degradation finding is downgraded to a testable hypothesis."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D4; revised after cross-model review 2026-07-29 (Perplexity / GPT 5.6 Terra Thinking)"
tags: ["agent-skills", "progressive-disclosure", "context-budget", "skill-selection", "industry-evidence", "revised-after-review"]
date: 2026-07-29
added: 2026-07-29T10:30:12Z
---

# Skill advertise cost is confirmed and linear; skill selection reliability at scale is reported but untested

**status:** `drafted`

## Statement
ESTABLISHED: every installed skill's name+description is resident in the system prompt on every request at a measured floor of ~77 tokens/skill (n=814 real SKILL.md, 33 top-starred repos, 2026-07-29), and this cost grows linearly with installed-skill count. This CONFIRMS the vendor-documented band of ~50-100 tokens/skill rather than contradicting it - no vendor claimed the advertise step was free. What is contradicted is only the popular restatement that progressive disclosure lets you install many skills 'with no context penalty'. REPORTED BUT NOT ESTABLISHED: that selection reliability degrades in heavy configurations (production audit <30% description-match trigger rate and 45% of skills never triggered; one issue reporting 0/10 should-trigger at 40+ skills; one architectural complaint at 100+ skills). UNTESTED: whether any such degradation is a function of skill count specifically, since no source separates skill count from MCP-server count, rule-file count, or total system-prompt size.

## Honest scope
Does NOT claim progressive disclosure fails, nor that a threshold has been identified. The three practitioner sources are complaint-mode reports with no counterweight sample of successful large installations; the 0/10 case confounds skill count with 8 MCP servers and 15+ rule files; 'closed as not planned' means maintainers declined the request, NOT that they accepted the reporter's diagnosis. Token figures are chars/4 (+/-25%) and count name+description only, so 77 is a floor, not a central estimate. The corpus total (~63k tokens for 814 skills) is a scale illustration; nobody installs 814 skills.

## Evidence chain
First-hand: 814 SKILL.md across 33 repos; community 421 skills = 32,122 tokens, vendor 393 skills = 30,710 tokens of advertise cost; mean 77 tokens/skill. Confirms D2 section 1.2 ('~50-100 tokens/skill') and Microsoft Agent Framework docs ('~100 tokens per skill'). Reported-only: imaclaw.ai production audit 2026-03-18 (53 skills = 24.9 KB = 26.2% of context, 45% never triggered, <30% trigger rate, 70-80% with cross-references, dynamic loading defeated by 50-100 KB cache rewrites/turn); anthropics/claude-code #34648 (2026-03-15, closed not planned, 0/10 at 40+ skills, confounded); #11045 (2025-11-05, closed not planned, hidden/router primitives declined). Proposed decisive test in report section 8: sweep skill count over {5,20,40,80,160} with two arms - system-prompt size held constant vs skill count held constant - measuring fire/no-fire only, CPU-feasible.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

