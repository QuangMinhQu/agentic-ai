# Review Log — D4 Industry & Community Evidence Pass

**Artifact:** `skills-industry-report.md`
**Reviewer:** Perplexity AI (GPT 5.6 Terra Thinking) — non-Claude
**Lane:** `mcp__manual_review__review` (Perplexity Pro manual lane; `codex` MCP is
not installed on this machine, per the reviewer-routing override in `CLAUDE.md`)
**threadId:** `8ff6b6cfe91e` · **Date:** 2026-07-29 · **Rounds:** 1
**review_independence:** `cross-model` · **acceptance_status:** `reviewed`
**Transcript:** `.aris/traces/research-review/2026-07-29_run04/`

Per `CLAUDE.md`, every finding that asserts a fact was checked against a primary
source before being applied. Two were checked against the project's own prior
documents, one against the raw corpus JSON.

---

## Accepted and applied (9)

### A1 — §7 row 1 was a strawman against the project's own D2 pass
**Reviewer:** row 1's "Contradicted" verdict requires D2 to have claimed a *zero*
context penalty; if D2 claimed a reduced one, the row attacks a position D2 never
held.

**Verification:** checked `skills-design-survey.md` directly. D2 §1.2 states
tier-1 catalog cost as **"~50–100 tokens/skill"**, and its budget table says
**"~100 tokens/skill"**. D2 documented the cost accurately.

**Adjudication: accepted, and the finding understates the problem.** The measured
77 tokens/skill sits *inside* D2's stated band, so this pass **confirms** D2
rather than contradicting it. The "install many skills without a context penalty"
phrasing came from a secondary web summary of progressive disclosure, not from
D2, and was wrongly attributed. Row 1 inverted from **Contradicted → Confirmed**,
with the popular framing named as the actual target. TL;DR items 4 and 7 and §4.3
rewritten to match. **This was the most serious defect in the draft.**

### A2 — §2.1 / §2.2 hard inconsistency
**Reviewer:** "99.0% conformance on machine-checkable rules" (§2.1) and "19.6%
violate `name == directory`" (§2.2) cannot both stand, since the latter rule is
also normative and machine-checkable.

**Adjudication: accepted.** The split was defensible presentation but the summary
sentence over-claimed. §2.1 now states the combined result explicitly: six of
seven machine-checkable rules met 99–100%, the seventh met 96.7% / 80.4%.

### A3 — 77 tokens/skill is a floor, not a central estimate
**Reviewer:** every cross-check sits above 77, so the corpus figure is
systematically low; the directional bias was not surfaced.

**Adjudication: accepted.** §2.4 now labels it a floor and explains why
(`name`+`description` characters only, no harness formatting).

### A4 — Correcting reporter #11045 with a weaker instrument
**Reviewer:** using chars÷4 to correct a practitioner's estimate of their own
system inverts the burden of proof; they had a real tokenizer.

**Adjudication: accepted.** Also a population error — their estimate covered
their own skills, not this corpus. The correction has been withdrawn and the
comparison relabelled "not comparable".

### A5 — ±25% band used cosmetically
**Adjudication: accepted.** §2.4 now gives the range (~47,000–79,000 tokens) and
instructs the reader to take "tens of thousands", not 62,832. The "install the
full corpus" framing is flagged as a scale illustration, not a deployment.

### A6 — §4 overclaims on two closed issues plus one self-report
**Reviewer:** "progressive disclosure fails at scale" is not supportable at that
confidence; "closed as not planned" does not validate the reporter's diagnosis;
"the obvious fixes are blocked" overstates finality.

**Adjudication: accepted in full.** §4 retitled from "Where the doctrine breaks"
to "The selection problem: a hypothesis from practitioner reports", with an
explicit "what this section is not" preamble and a paragraph on what "closed as
not planned" does and does not mean. §4.3 replaced with a graded table separating
**established** / **reported, not established** / **untested** / **single-source**.

### A7 — Issue #34648 is confounded
**Reviewer:** 40+ skills varied together with 8 MCP servers, 15+ rule files and a
specific query set; 0/10 cannot be attributed to skill count.

**Adjudication: accepted.** Stated inline in §4.1, and it drove the experiment
design now in §8 — the sweep holds system-prompt size constant in one arm to
separate "too many skills" from "too much prompt".

### A8 — `[UNVERIFIED]` security figures doing argumentative work
**Reviewer:** Bitdefender's 17% and Koi's 341 sit alongside confirmed figures and
invite aggregation into "13–17% across independent studies".

**Adjudication: accepted.** Moved to a quarantined §6.2a with an explicit
instruction not to aggregate them with §6.1.

### A9 — The 29× adoption multiplier is statistically invalid
**Reviewer:** the base month is n = 1; the multiplier is noise.

**Adjudication: accepted.** Replaced with month-against-all-prior-history (29 in
October 2025 vs 30 in the preceding eight years), plus a confound note on search
visibility.

---

## Accepted in substance, arithmetic corrected (1)

### B1 — "median skill is ~3× over waza's budget"
**Reviewer:** inconsistent with the line counts, which imply ~6×; the document
mixes `name`+`description` token counts with full-file line counts.

**Verification against raw corpus JSON:** the reviewer derived ~6× by assuming
~60 chars/line. Measured median is **36.1 chars/line** (community) and 42.1
(vendor). Using measured body characters: median body is 7,188 chars ≈ 1,797
tokens (community) and 7,779 ≈ 1,944 (vendor) — i.e. **3.6× and 3.9×**, not 6×.

**Adjudication: the reviewer's number is wrong; the complaint is right.** The
document was mixing units. §5.2 now reports the budget comparison in the budget's
own unit and adds a stronger measured figure the draft had missed: **89.1% of
community and 84.7% of vendor skills exceed the 500-token budget.**

---

## Rejected (1)

### C1 — "§7 is self-adjudication and therefore not evidence"
**Reviewer:** the table is the same author scoring verdicts on their own prior
work with no external check, i.e. editorialising dressed as synthesis.

**Adjudication: rejected as a reason to remove, accepted as a reason to label.**
The table's function is a change log across four passes of one research
programme — a reader tracking what changed needs exactly this. Removing it would
hide revisions rather than expose them. A caveat now sits above the table stating
that the verdicts are self-adjudicated and are not independent confirmation, and
row 1 is explicitly marked as having been wrong in an earlier draft. Suppressing
the record is not the fix for the record being self-authored.

---

## Findings the reviewer did not raise

Recorded so a later pass can check whether they were missed or judged immaterial:

- The cohort split (community vs vendor) is the author's judgement and drives
  every comparison in §2.3 and §2.5; the reviewer did not challenge it.
- `Shopify/agent-skills` failed to clone and is absent from the vendor cohort
  while remaining in the §1.4 adoption table — a small asymmetry, disclosed in §2.
- The trigger-phrasing regex was accepted without challenge; it remains the
  weakest instrument in §2.3.
