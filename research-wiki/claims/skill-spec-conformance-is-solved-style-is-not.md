---
type: claim
node_id: claim:skill-spec-conformance-is-solved-style-is-not
name: "Agent Skills spec conformance is essentially solved; the failures are stylistic and structural, not syntactic"
description: "99-100% of real SKILL.md files satisfy every machine-checkable spec rule, while style doctrine and the one unenforced spec rule are widely violated."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D4"
tags: ["agent-skills", "skill-authoring", "spec-conformance", "frontmatter", "industry-evidence"]
date: 2026-07-29
added: 2026-07-29T10:08:42Z
---

# Agent Skills spec conformance is essentially solved; the failures are stylistic and structural, not syntactic

**status:** `drafted`

## Statement
Across 814 SKILL.md files from 33 top-starred repositories, every machine-checkable constraint in the agentskills.io spec is met 99-100% of the time (frontmatter present, name present and <=64 chars with valid charset, description present and <=1024 chars). The violated rules are the unenforceable ones: 'name must equal parent directory' is broken by 19.6% of vendor skills systematically to obtain namespacing the format lacks, and style guidance is followed loosely (16.2% community / 10.2% vendor exceed 500 lines; 27-32% of descriptions contain no trigger phrasing). Claims that skill files are systematically malformed are not supported by this corpus.

## Honest scope
Does NOT contradict smell-based findings on their own terms - 'smell' is defined against style guidance, not the spec, so both can hold. Does NOT generalise beyond high-star public repositories: selection was by star count, so low-star, private, and marketplace-only skills are unrepresented. The trigger-phrasing check is a regex and yields a lower bound on compliance.

## Evidence chain
First-hand measurement, 2026-07-29. Community cohort n=421 (13 repos): frontmatter/name/description 100%, name==dir 96.7%, description<=1024 99.8%, states-when 73.2%, <=500 lines 83.8%. Vendor cohort n=393 (20 first-party corporate repos): frontmatter/name/description 99.0%, name==dir 80.4%, states-when 68.4%, <=500 lines 89.8%. Namespacing defection is legible in elastic/agent-skills (name='observability-manage-slos', dir='manage-slos'). Fragmentation: non-spec fields version 16.4%, triggers 13.1%, preamble-tier 10.0% (community) and retrieval 7.4%, chainTo 6.6% (vendor) outrank spec-optional license 6.2% and compatibility 0.0% in the community cohort.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

