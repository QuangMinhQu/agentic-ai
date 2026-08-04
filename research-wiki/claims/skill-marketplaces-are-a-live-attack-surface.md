---
type: claim
node_id: claim:skill-marketplaces-are-a-live-attack-surface
name: "Public skill marketplaces are a live, economically-motivated attack surface with failing curation"
description: "Independent security-vendor scans of real marketplaces find critical issues in ~13% of skills, confirmed malicious payloads still installable, and active scanner evasion."
node_type: claim
status: drafted
provenance: "industry-evidence-pass-D4"
tags: ["agent-skills", "security", "supply-chain", "marketplace", "industry-evidence"]
date: 2026-07-29
added: 2026-07-29T10:09:45Z
---

# Public skill marketplaces are a live, economically-motivated attack surface with failing curation

**status:** `drafted`

## Statement
Skill distribution has acquired the properties of a compromised package ecosystem before acquiring the controls of one. Snyk's scan of 3,984 marketplace skills (ClawHub, skills.sh, 2026-02-05) found 13.4% with at least one critical issue, 36.82% with a flaw of any severity, and 76 confirmed malicious payloads, of which 8 remained publicly installable at publication. Unit 42 (2026-06-23) documented macOS infostealers with live C2, a payload padded with 22 MB of filler to exceed scanner size thresholds, and agent-native attacks including runtime affiliate injection and coordinated crypto pump-and-dump. Tool-level containment cannot be assumed: allowed-tools appears on only 12.8% of community and 14.5% of vendor skills measured here, and Microsoft's own documentation labels it experimental with support varying between implementations.

## Honest scope
Does NOT quantify the malicious rate in the curated first-party repositories measured in pass D4 - those were not scanned for malware, only parsed for structure. Bitdefender's ~17% and Koi Security's 341-malicious-skills figures are cited second-hand via Unit 42 and were not verified against those firms' own publications. A widely-repeated '1,184 compromised skills / one in five packages' figure was NOT confirmed in any primary source and supports nothing here. Marketplace populations differ from GitHub-hosted libraries; do not transfer rates between them.

## Evidence chain
Snyk ToxicSkills (Beurer-Kellner, Kudrinskii, Milanta, Bonde Nielsen, Sarkar, Tal; 2026-02-05), mcp-scan engine: 13.4% (534) critical, 36.82% (1,467) any severity, 76 malicious payloads, 8 still live; category rates third-party content 17.7%, suspicious downloads 10.9%, secrets 10.9%, direct money access 8.7%, credential handling 7.1%, malicious code 5.3%, prompt injection 2.6%. Unit 42 (Bellary Seetharam, Mohamed, Melicher, Starov; 2026-06-23): 5 unblocked malicious skills Feb-May 2026, 22 MB padding evasion, TradingView campaign 2026-05-17. Cloudflare's discovery RFC includes sha256 digests, indicating infrastructure vendors treated integrity as in-scope before marketplaces solved curation.

## Connections
_Edges are recorded in `graph/edges.jsonl`; summarize here for human readers._

