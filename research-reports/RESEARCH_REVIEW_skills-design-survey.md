# Research Review — `skills-design-survey.md`

| | |
|---|---|
| **Artifact** | `/home/minhquang/research/agentic-ai/skills-design-survey.md` (23,200 chars, 406 lines) |
| **Date** | 2026-07-27 |
| **Executor** | Claude Code (`claude-opus-5`) |
| **Reviewer** | **GPT-5.6 Terra Thinking via Perplexity Pro**, through the `manual_review` MCP (browser mode) |
| **Review independence** | `cross-model` |
| **Acceptance status** | `accepted` — the reviewer named its own model, so this is not a provisional verdict |
| **Rounds** | 1 |
| **Thread ID** | `8094f77d4909` (resumable) |
| **Trace** | `.aris/traces/research-review/2026-07-27_run03/` |

Web search was disabled for this review by explicit instruction, and the reviewer
was forbidden from producing counter-citations from memory — it was required to
emit `VERIFY:` markers instead. It complied: **four `VERIFY:` markers, zero
fabricated arXiv IDs, DOIs, venues, or author lists.** This is the exact failure
that occurred in `.aris/traces/lineage-review/2026-07-27_run01`, where a
different reviewer offered a fabricated arXiv ID as a refutation.

---

## 1. Verdict

> "A competent internal engineering briefing that has been dressed in the
> language of a survey."

The reviewer's central charge is **inconsistent source-strength discipline**: the
document labels its weak sources correctly in the body, then spends them as hard
facts in the TL;DR and in the synthesis. Its engineering utility is not disputed;
its standing as a publishable survey is.

**Scores** — Soundness 2/4 · Presentation 3/4 · Contribution 2/4 · **Overall 4/10**
(reviewer notes it would score 7–8 as an internal technical report).

---

## 2. Findings and adjudication

11 findings: 3 CRITICAL, 5 MAJOR, 3 MINOR. **10 accepted, 1 rejected, 3 severity-adjusted.**

| # | Finding | Sev. (reviewer → adjudicated) | Ruling |
|---|---|---|---|
| F1 | Codex activation rule sits in the primary-source section but comes from Jesse Vincent's read of a system prompt | CRITICAL → **MAJOR** | **Uphold, demoted.** The inline attribution *does* exist at line 240. The real defect is narrower: §3's header claims "primary source: developers.openai.com" while this item is community-sourced. |
| F2 | The "2% of context window" catalog cap carries no inline source | CRITICAL → **MAJOR** | **Uphold.** Verified: [line 243](skills-design-survey.md#L243) states the figure bare. Load-bearing — it feeds the §5 "Body budget" row. |
| F3 | TL;DR states "16+ tools" unhedged while §4.2 labels it a secondary-source count | CRITICAL → **MAJOR** | **Uphold, demoted.** Verified internally: [line 15](skills-design-survey.md#L15) vs [line 321](skills-design-survey.md#L321). It is a self-inconsistency, not an unsupported claim. |
| F4 | Convergence item 6 (workspace trust) is not attested for OpenAI Codex | MAJOR | **Uphold.** Verified: §3 describes the discovery hierarchy with no trust gate anywhere. |
| F5 | The "Description content" row manufactures a 3-way conflict; Anthropic and OpenAI are compatible | MAJOR | **Uphold.** The genuine tension is binary — vendors (what+when) vs Superpowers (triggers-only). |
| F6 | "The disagreements track skill type" is unfalsifiable as written | MAJOR | **Uphold.** Strongest logical finding. No evidence that either camp's guidance is *conditioned* on skill type; the story is imposed, not derived. |
| F7 | SkillsLLM's ~9.4M aggregate GitHub stars is an uninformative statistic | MAJOR | **Uphold.** A repo with 5M stars that merely *contains* one skill contributes 5M. |
| F8 | §6 implication 1 ("workflow-free") silently resolves a §5 disagreement in Superpowers' favour | MAJOR | **Uphold.** Verified: [line 368](skills-design-survey.md#L368). Strongest inference-discipline finding — §6 contradicts §5's own framing. |
| F9 | TL;DR "**Every** implementation runs the same 3-tier progressive disclosure" | MINOR | **Uphold.** [Line 18](skills-design-survey.md#L18). Tiers 2/3 are never evidenced for Codex specifically. |
| F10 | "Future direction: agents authoring their own skills" is unsourced | MINOR | **REJECTED.** [Line 113](skills-design-survey.md#L113) sits under the §2.1 heading, which names the 16 Oct 2025 Anthropic engineering post as the source for every bullet beneath it. The reviewer read the bullet without its heading. |
| F11 | VoltAgent's "official dev teams" framing is repo self-description | MINOR | **Uphold.** Inconsistent with the discipline applied to SkillsLLM three lines earlier. |

### Reviewer blind spot worth recording

The reviewer's single biggest gap claim — *"no empirical evidence that skills
improve task success"* — is **partly already answered inside this repo** by the
sibling artifact [skills-evidence-report.md](skills-evidence-report.md), which
was deliberately out of scope for this call. The reviewer could not have known
this. The correct fix is therefore a **cross-reference**, not new research: the
survey should state that the evidence question is treated in the companion
document and summarize its conclusion in one line.

---

## 3. Missing coverage (reviewer, accepted as stated)

- Failure modes and negative results — nothing on erroneous triggering, skill loops, or description collisions at scale.
- Security beyond Willison's one-line caveat — no threat model for prompt injection via skill body, supply chain via third-party directories, or the `` !`command` `` dynamic-injection surface in §2.4.
- Empirical task-success evidence — see the blind-spot note above.
- Cost/latency at scale — token budgets are quoted, but nothing measures 50 skills loaded at once.
- Constituencies named in the adoption list but never surveyed: **Google Gemini CLI**, GitHub Copilot, JetBrains Junie, Goose, OpenHands.
- Versioning — spec opened 18 Dec 2025, survey written Jul 2026; ~7 months of drift go untreated.

---

## 4. Prioritized action list

No GPU is required for any item; this is a documentation artifact.

| Pri | Action | Findings closed | Effort |
|---|---|---|---|
| **P1** | **Source-strength pass.** Hedge the TL;DR "16+ tools"; attribute or hedge the 2% cap; move the Codex activation quote under a community-source label; add "(per repo self-description)" to VoltAgent; drop the 9.4M star count. | F1, F2, F3, F7, F11 | ~30 min, no research |
| **P2** | **Rewrite the §5 interpretation as an explicit hypothesis** with a stated prediction and an admission it is unverified. | F6 | ~15 min |
| **P3** | **Make §6 own its choice.** State that ARIS adopts Superpowers' trigger-only doctrine *over* Anthropic's what+when, and why (ARIS skills are largely discipline-enforcing). | F8 | ~15 min |
| **P4** | **Qualify convergence items 6 and the TL;DR "five rules"** — say which constituencies actually attest each, and hedge "Every implementation". | F4, F9 | ~20 min |
| **P5** | **Collapse the "Description content" row** to the real binary tension. | F5 | ~10 min |
| **P6** | **Cross-reference `skills-evidence-report.md`** for the empirical-evidence question, with a one-line summary of its conclusion. | blind spot | ~10 min |
| **P7** | **Add a threat-model subsection** covering injection, supply chain, and `` !`command` `` — matters directly for ToxAgent, which ingests external data. | missing coverage | ~2 h |
| **P8** | **Survey Google Gemini CLI + GitHub Copilot** as constituencies, or narrow the document's stated scope to exclude them. | missing coverage | ~3 h |

**P1–P6 are a single editing pass (~1.5 h) that closes 9 of the 10 accepted
findings.** P7–P8 change what the document covers and are a scope decision, not
a correction.

### Open `VERIFY:` items — check against primary sources before editing

Per the project rule that reviewer factual assertions get checked first, these
four are unresolved (web search was off for this review):

1. The exact Codex invocation-obligation wording — `developers.openai.com/codex/skills` and `openai/codex → docs/skills.md`.
2. The 2% / 8,000-char catalog cap — same two sources.
3. Whether Codex specifies any workspace-trust or project-level permission gate.
4. Whether Gemini CLI's skills implementation has published documentation.

---

## 5. What this run does not establish

- **Single round, single reviewer.** No round-2 rebuttal was run, so none of the reviewer's readings were contested back to it. The thread (`8094f77d4909`) stays open for that.
- **The overall 4/10 is a survey-venue score.** The document was never written as a venue submission; the reviewer was asked to judge it as one, and said explicitly it would rate 7–8 as an internal technical report. Do not read 4/10 as "this document is wrong."
- **No edits have been applied** to `skills-design-survey.md`. The artifact is unchanged as of this report.
