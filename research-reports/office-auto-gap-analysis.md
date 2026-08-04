# office-auto (branch `new`) — Gap Analysis Against the Skills Research (July 2026)

Diagnosis of `Quang-s-Organization/office-auto@new` against the two research
artifacts in this workspace: `skills-design-survey.md` (what the ecosystem
prescribes) and `skills-evidence-report.md` (what has been measured). Repo read
in full at commit `8e8a6f7` (docs 01–20, both skills + 10 reference files, agent
definition, eval harness, samples, schemas).

**Reviewer status**: cross-model review completed (`gemini-3.6-flash` via the
ARIS bridge, `review_independence: cross-model`); findings and adjudication in
`.aris/traces/research-review/2026-07-27_run02/`.

---

## TL;DR

office-auto is **not failing at skill craftsmanship** — its two SKILL.md files
are among the better-written skills I have seen against the published doctrine.
Its problems are one level up:

1. **P1 — The charter fork is the real blocker.** Flow A (format induction,
   placeholder content, officecli-only build) is academically clean and green;
   the actual work need (build a real docx from `noidung.md` with 12 formulas
   and 9 tables) is provably impossible inside that charter because officecli's
   FormulaParser cannot handle the math. docs/17 correctly refuses to decide.
   Until the user/professor picks one of its three options, every further design
   doc deepens a system whose scope is undecided.
2. **P2 — The target model has never run the system.** Every design rule (10
   A3B laws, instruction budgets, thinking on/off) is derived from literature;
   the eval log shows only deterministic-script harness runs. There is no
   recorded end-to-end run of the Qwen A3B agent executing the skills, and no
   paired with/without-skill measurement on it — the exact protocol SkillsBench
   established as the field standard. The repo's own docs demand this test
   ("Bắt buộc test trên Qwen3.6-A3B thật") and it has not happened.
3. **P3 — The generalization proof is blocked on data, not design.** P6
   (zero-prior test on a real corpus) is the professor's acceptance criterion,
   and `samples/` still holds one synthetic file. The whole system is currently
   validated on n=1 synthetic sample it was co-developed with — the textbook
   overfitting regime the skill-creator doctrine warns about.
4. **P4 — Contract drift has already started** (SkillOps' "skill technical
   debt", live): the root `structure-spec.json` uses a schema dialect Skill 2
   would reject; the agent pins model `Qwen3.6-27B-GGUF` while every doc
   designs for `Qwen3.6-35B-A3B`; the byte-identical mirror-file rule has no
   automated check; three IR dialects now coexist.
5. **P5 — Runtime-regenerated probe scripts are the riskiest silent-failure
   channel.** The markdown-only constraint makes the agent rebuild `probe.lua`
   from a template every session; a mis-generated probe emits wrong evidence
   *silently* — the repo's own named failure mode. The fix that preserves the
   professor's constraint is a known-answer self-check gate; the bundled-script
   evidence from the research layer is adjacent support, not the main argument.

Ranked by leverage: decide P1 → run P2's paired eval (≈1 day, harness already
exists) → unblock milestone P6 (download 3 files) → add P4 drift gates (CI,
including the minutes-cheap root-spec fix) → add P5's self-check gate.

---

## 1. What office-auto is

One problem, two skills, one operator agent, all running locally on OpenCode
with a quantized Qwen MoE model (~3B active params/token):

```
DOCX ──inducing-doc-structure (pandoc probe→induce→verify→emit)──► structure-spec (md+json)
structure-spec ──building-docx-from-structure (officecli batch)──► DOCX (format only, placeholder bodies)
                round-trip parity gate: re-probe output, diff format fields, ≥0.95
```

Philosophy (the professor's criterion): the agent **discovers** the document's
grammar by probing; nothing is hardcoded; Vietnamese-legal patterns are demoted
to priors. Constraints: pandoc only reads, officecli only builds, skills are
markdown-only (no shipped scripts). Stage 2 (docs/18–20) is designing a "Regime
B" content build on top.

Status: vertical slice P0–P5 closed green (coverage / sequence-fit /
level-match / parity all 1.000 on one synthetic sample, 2026-07-01). P6
(real corpus, zero-prior) open. Stage-2 build pipeline designed, partially
proven (OMML bridge, Tier-3 table splice + dependency closure), not shipped.

## 2. What it already does right (credit where due)

Checked against the design survey §2 and the evidence report — the repo
independently converged on most of the doctrine, and in places goes beyond it:

| office-auto practice | Doctrine / evidence it matches |
|---|---|
| SKILL.md ≈ 90 lines, references/ one level deep, loaded per step | Progressive disclosure; <500-line ceiling; refs one level deep (survey §1.2, §2.2) |
| Exactly 2 skills, distinct triggers, "NOT for typesetting" in agent description | Bundle-size finding: ≤3 focused skills beat bundles (+19.0 vs +10.1 pp, SkillsBench) |
| Copy-in checklists, one action per step, ≤6 steps | Anthropic workflow-checklist pattern |
| VERIFY by CLI scores (coverage/fit/parity), never self-assessment | Harness-boundary finding: skills pay off where execute-verify-fix loops actually run (SkillCorpus); "A3B fails by silently dropping steps" matches IFScale's omission-error finding |
| Low-freedom recipes for brittle ops, judgement left free for induction | Degrees-of-freedom rubric (survey §2.2) |
| Must-rules at top AND bottom of the agent prompt | Primacy/recency placement, IFScale-informed |
| Eval harness with deterministic scorers + a no-skill baseline description | Evaluation-first doctrine; ≥3 scenario structure |
| Priors-not-rules, confidence + anomalies mandatory, "never hide low confidence" | Honest-limits practice most published skills lack |
| Agent = locked-down operator (permissions: pandoc/officecli/python3 allow, rm deny, webfetch deny, only 2 skills allowed) | Least-privilege scoping; stronger than most community practice (evidence report §4) |
| docs/14's density-not-length thesis, verified against IFScale | Consistent with the doc-length curve (compact +19–21.5 pp vs comprehensive +0.7 pp) and with the availability≫presentation result |

Two SKILL.md files run through the smell families of Hong et al. (evidence
report §3): no Stepless Workflow, no Missing Validation, no Buried Gotchas (the
traps are top-placed), no XML-in-description, clear naming, output templates
present. By the field's own taxonomy these are unusually clean skills. The
problems below are therefore *not* about writing better SKILL.md prose.

## 3. The problems

### P1 — The charter fork (strategic, decided by no one yet)

docs/17 is admirably honest: the technically winning path for building real
content (pandoc typesets, officecli post-processes) violates three chartered
decisions (pandoc-reads-only, placeholder-content-only, Flow B abolished), and
the charter-compliant path is **measured broken** for the actual document
(`officecli` FormulaParser leaks `\big`, drops `\mathcal`, fails 1/5 heavy
formulas from `noidung.md`).

This is a **toolchain capability bottleneck**: no SKILL.md phrasing will make
officecli render math its parser cannot handle — skill and prompt engineering
floor at zero where the underlying tool lacks the capability. (The research
layer found the same shape at corpus level: where capability is absent, gains
floor at zero regardless of retrieval or prompting quality.) And Flow A's green
parity says the induction system works *for what it models*; it says nothing
about the content-build need, which its IR cannot even represent (no
content/table/equation slots — docs/17 §3).

One important nuance the trichotomy under-sells: the repo has **already proven
a narrow bridge** (docs/18): pandoc used *only* to render each formula to OMML,
raw-set into the officecli build — measured at 0 errors on exactly the formulas
FormulaParser fails. This still touches the charter (pandoc appears on the
build side), but as a **surgical amendment** ("pandoc may render formula OMML,
nothing else") it is a materially smaller decision than re-allowing Flow B
wholesale. Worth putting on the table explicitly when the fork is decided.

The cost of not deciding is concrete: docs/18–20 (≈430 lines of design) build
Stage 2 on an assumption ("user adds build after induction") that reverses v5
without saying who approved the reversal; `structure-spec.json` at the repo
root was extracted under the Stage-2 schema and is now unreadable by the
chartered Skill 2 (see P4). The fork's three options differ in *whether the
charter changes*, not in technique — that is precisely why only the user and
the professor can close it, and why everything else queues behind it.

What the evidence can contribute to the decision: option 1 (pure Flow A)
maximizes the academic story and matches the professor's criterion; options 2/3
acknowledge the coverage boundary instead of fighting it. The one
evidence-backed warning: **do not** attempt to close the math gap by writing a
more detailed officecli skill — that is spending presentation effort where the
measured constraint is capability, the least effective lever in the entire
evidence base.

### P2 — Designed for A3B, never run on A3B (highest-information cheap fix)

The repo's A3B design chain is: IFScale (real, verified: 20 models, 68% at 500
instructions, primacy bias, omission errors) + Through the Valley (real,
verified — but see note C(b)) + Lost-in-the-Middle/RULER → 10 design laws →
instruction budgets (≤5–7 simultaneous constraints/step). Reasonable. But:

- The eval log (docs/11 §10, evals/README) records only **harness** runs:
  `probe.lua`/`score.py`/`build_from_spec.py` executed deterministically. The
  agent loop — A3B reading the catalog, invoking the skill, following the
  checklist, generating `probe.lua` from the reference template, deciding when
  to loop — has **no recorded run at all**, on any model.
- The repo says the right thing three times ("Must also be measured on
  Qwen3.6-A3B", docs/11 §6, docs/14 §8, evals/README) and has not done it.
- The evidence layer says this gap is where systems actually diverge: the
  harness boundary produced **+13.4 vs +5.8 pp from identical skills** under
  two harnesses; availability effects dwarf presentation effects; and small
  models sit on the steep part of every measured decay curve. Whether A3B can
  *execute this scaffold at all* — follow a 4-step checklist across a long
  tool-use session, regenerate a 100-line Lua filter faithfully, not silently
  skip VERIFY — is exactly the thing literature cannot answer and one afternoon
  of measurement can.

The paired protocol is nearly free here because the harness already exists:
run the induct agent on `sample-01` (a) with skills, (b) with skills disabled
(`permission.skill: deny`), ≥5 trials each, score with the existing
`score.py`, and additionally count **silent step-drops** (checklist items never
executed) — the failure mode both IFScale and the repo's own agent prompt
predict. Repeat once on a frontier model as the ceiling reference. Until this
runs, all ten A3B laws are untested hypotheses and every further tuning of them
is speculative.

### P3 — Milestone P6 is the binding constraint, and it is a data errand

To be fair to the repo: this is **not an unacknowledged flaw**. The maintainers
designed the two-tier corpus strategy a month ago (docs/11 §5: synth + ≥2 real
VN documents + ≥1 out-of-domain) and docs/20 §7 names the empty `samples/` as
"#1 blocker". The problem is purely that the milestone has not been executed —
and it has quietly become the binding constraint on the whole project, because
the zero-prior test it enables *is* the generality claim the professor asked
for.

What makes the delay costly rather than neutral: everything green so far is
green **on one file the system was co-developed with**
(`sample-01-generic-auto.docx`, itself synthesized by the harness). An eval set
of one, used during development, functions as a training set, and the
skill-creator principle ("generalize, don't overfit") has no bite with a single
test. The risk is not that the current design is wrong — it may well
generalize — but that nobody can know, and each additional design week tunes
further toward the clean case. The fix is hours of work: two downloaded
Thông tư/Nghị định + one English contract + metadata lines, then `run.sh` over
the corpus with priors on/off.

Note the risk concretely: Skill 1's anti-assumption section already encodes
three verified traps *discovered on the synth pipeline* (Heading1-no-space,
flush, auto-vs-manual). Real hand-typed QPPL documents are precisely where new
trap classes live (converted .doc files, style soup, manual TOCs — the root
`structure-spec.json` anomalies list already previews this). Every week of
design before corpus contact accumulates rules tuned to the clean case.

### P4 — Skill technical debt is no longer hypothetical

SkillOps defines skill technical debt as library-level defects that break
nothing locally but degrade future composition; Hong et al. measured that such
defects, once present, essentially never get fixed. office-auto already
exhibits four, all cheap to fix now and expensive later:

1. **Root `structure-spec.json` is in the wrong dialect.** It declares
   `"$schema": "flow-a/docx-structure-spec/1.0"` with
   `page_setup/typography/styles/...`; Skill 2's contract requires
   `spec_version` + `document.levels[]` and instructs the agent to **reject**
   nonconforming specs. The repo's most prominent artifact is thus un-buildable
   by the repo's own build skill (docs/17 flags this; it remains unfixed).
2. **Agent/model drift.** `.opencode/agent/induct.md` pins
   `model: sglang/Qwen3.6-27B-GGUF`; docs/16 §4 specifies
   `sglang/Qwen3.6-35B-A3B-GGUF` "explicit — poka-yoke". Either the docs or
   the config is wrong; if the machine actually serves 27B (a different
   architecture class), the entire A3B budget derivation targets a model that
   is not the one configured.
3. **The mirror-file rule is manual.** `grammar-schema.md ≡ spec-schema.md`
   "MUST stay byte-for-byte identical… verify with diff" — but nothing runs
   that diff. This is exactly the defect class that never self-corrects.
4. **Three IR dialects coexist**: the chartered `levels[]` contract, the
   Stage-2/root `flow-a/docx-structure-spec/1.0` dialect, and Regime B's
   `clusters[]+raw_fallback` schema (`schemas/regime-b-spec.schema.json`).
   docs/18's enriched-IR is a fourth in design. Without a declared migration
   story, Skill 2's LOAD+VALIDATE step will keep rejecting real artifacts.

Fix is one CI script (or a pre-commit hook): diff the mirrors, JSON-validate
every `*.spec.json` against its declared schema, grep the agent's model id
against docs/16, fail loudly. This is the "explicit gate" the persistence
finding says is the only thing that works.

### P5 — Runtime-regenerated probe scripts: the riskiest silent-failure channel

The professor's constraint — skills teach commands, ship no scripts — forces
Skill 1 to have the agent **regenerate `probe.lua` at runtime from a template
in references/probing.md** every session. The core problem needs no benchmark:

- The probe is the system's **measurement instrument**. Every downstream step
  (inventories, induction, verification, parity) consumes its output as ground
  truth. A mis-regenerated probe emits *plausible but wrong* evidence with no
  error — and silent failure is precisely the repo's own named A3B failure mode
  ("A3B fails by silently dropping steps"; risk register: "A3B tool-calling
  kém ổn").
- The harness itself concedes the point: `evals/` pins a verified `probe.lua`
  "so the harness is reproducible". The runtime path re-rolls, on every
  session, with a 3B-active model, a die the harness deliberately fixed.
- Adjacent (not decisive) research signals point the same way: skills bundling
  verified executables correlate strongly with quality (SkillFlow's code
  density, correlational), and the one benchmark that measured agent-authored
  skill content found it underperforming curated content (SkillsBench — noting
  that finding concerns authored *skill documents*, not template-driven code
  generation, so it transfers only loosely).

**The primary fix preserves the constraint**: a known-answer self-check gate.
Ship a 5-line known-answer docx as a sample; after generating `probe.lua`, the
agent must run it on that file and diff against the expected evidence JSON
before touching the real document. Verification-gated generation (the
SkillWeaver admission mechanism) recovers most of the safety at the cost of one
step, inside the markdown-only rule. Separately and optionally, the trade-off
is worth an open conversation with the professor — the pedagogical goal
("skills teach method, not canned code") is arguably served with the induction
logic in markdown while the measurement instrument ships pinned — but that is a
judgement call about teaching goals, not something the correlational evidence
can decide.

### C — Two citation-hygiene notes on the repo's own evidence chain

*(Labelled "C" to avoid colliding with the repo's milestone "P6".)*

(a) Both load-bearing anchors (IFScale 2507.11538, Through the Valley
2506.07712) verify as real with abstracts matching their use — good. Both are
unrefereed 2025 preprints; docs/14 presents them as "bằng chứng tier cao",
which overstates their review status. Worth one caveat line, same as this
workspace's own evidence report does.

(b) **Through the Valley is about *training*, not inference.** Its finding is
that SFT on long-CoT data degrades ≤3B models (up to −75% of pre-finetuning
performance, per the abstract). docs/14 §2–§3 uses it to argue "heavy cognitive
load punishes small models at inference" and "A3B recovers poorly once lost" —
an extrapolation across a training/inference boundary the paper does not cross.
The density thesis survives on IFScale alone; the Valley citation should be
reframed (suggestive analogy, not evidence) or dropped from the load-bearing
chain.

## 4. Recommendations, ordered by leverage

| # | Action | Cost | Unblocks |
|---|---|---|---|
| R1 | **Close the charter fork** (user + professor decide among docs/17's three options — plus the narrower fourth option §P1 identifies: a surgical "pandoc-for-OMML-only" amendment on top of the proven docs/18 bridge) | 1 conversation | Stage-2 legitimacy, IR consolidation, everything below |
| R2 | **Run the A3B paired eval**: induct agent on sample-01, skills on vs off, ≥5 trials, existing scorers + silent-drop count; one frontier run as ceiling | ~1 day, zero new code | Validates/refutes all 10 A3B laws; first real availability number for this system |
| R3 | **Execute milestone P6**: 2 real QPPL docs + 1 English contract into `samples/` with metadata; run corpus + zero-prior delta | hours | The professor's actual acceptance criterion |
| R4 | **Fix drift, then gate it**: step 1 — regenerate or explicitly quarantine the root `structure-spec.json` (minutes); step 2 — CI/pre-commit: mirror-diff, spec-schema validation of every `*.spec.json`, agent-model-id check against docs/16 | ~1 hour | Removes the standing contract violation and stops P4 compounding — the only intervention the persistence data supports |
| R5 | **Add the known-answer self-check gate to Skill 1** (§P5): generate probe.lua → run on shipped known-answer docx → diff expected evidence → only then touch the real file | ~1 hour | Closes the riskiest silent-failure channel *within* the markdown-only constraint |
| R6 | Reframe the Through-the-Valley citation in docs/14 (training-time finding used for an inference-time claim) and add a one-line preprint caveat | minutes | Keeps the repo's evidence chain clean for the professor's review |

Deliberately absent: any recommendation to rewrite the skills' prose. By both
the doctrine and the measurements, that is the lowest-leverage lever available
— the skills are already in the effective regime (compact, focused, ≤3-bundle),
and the presentation-granularity study found style rewrites move results by
±1 pp with CIs crossing zero.

## 5. Method & provenance

Repo cloned (branch `new`, commit `8e8a6f7`) and read directly — all 20 docs,
both SKILL.md files, agent definition, eval harness, schemas, samples metadata.
Literature verification via `/openalex` (both cited anchors resolved by DOI;
keyword search noisy). Comparison baselines: `skills-design-survey.md`
(2026-07-27) and `skills-evidence-report.md` (2026-07-27, cross-model
reviewed). ARIS skills exercised this pass: `/openalex`, `/research-wiki`
(logging + idea node), reviewer bridge per CLAUDE.md routing. `/exa-search`,
`/gemini-search` remain blocked (missing keys/CLI); `/arxiv`,
`/semantic-scholar` remained rate-limited at the time of writing.

Evidence-quality reminder inherited from the evidence report: the quantitative
anchors cited here (SkillsBench, SkillFlow, SkillCorpus, smells, SkillOps) are
unrefereed 2025–2026 preprints read via abstracts and LLM-generated overviews;
directions are more trustworthy than magnitudes. The office-auto findings
(P1–P5, C) do not depend on those magnitudes — each is verifiable directly in the
repo (file paths cited inline).
