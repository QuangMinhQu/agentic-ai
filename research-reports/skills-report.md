# D6 — Self-Evolving Skills, Long Single-File `SKILL.md`, and the No-Subfolder Style: What the Evidence Actually Supports

*A companion pass to D4/D5. Current date: 2026-07-29. Scope constraints inherited: academic sources (arXiv, conference papers, citation counts) are OUT OF SCOPE and named only where industry writing forces the reference. Every claim carries an evidence label — [VENDOR] / [SEC] / [FIELD] / [UNVERIFIED] — and an epistemic verdict.*

---

## TL;DR (the three most consequential findings)

- **The teacher's "self-evolution" is a real, legitimate pattern — but only the *iterative, execution-gated, human-reviewed* form works.** The single most important distinction in this entire question is between (a) a model writing a skill from a task description in one shot ("bring your own skills") — which the largest industry benchmark, SkillsBench, measured at **−1.3pp on average (only Opus 4.6 showed a marginal +1.4pp)**, i.e. no benefit — and (b) a loop that runs the task, scores the trajectory, proposes a bounded edit, and keeps it only if a held-out score improves. Microsoft's SkillOpt is the vendor-grade instance of (b) and reports large gains (GPT-5.5 six-benchmark average **58.8 → 82.3, +23.5pp** in direct chat). A teacher whose skills visibly improve after each task is almost certainly doing (b) by hand: capturing a lesson, editing the skill, and only keeping edits that help.
- **100–200 lines is squarely defensible and arguably optimal for methodology skills.** The "under 500 lines" doctrine, waza's 500-*token* soft budget, and the spec's <5,000-token loaded body are three different rulers measuring two different things (the always-resident *description/listing* vs. the on-trigger *body*). SkillsBench found focused 2–3-module skills beat comprehensive bundles (compact skills **+18.9pp vs +5.7pp — nearly 4×**); compression, not length, is what practitioners who measure keep concluding. A 100–200-line single file (~1,000–2,000 tokens) sits right in the measured sweet spot.
- **Pure single-file markdown is a legitimate, deliberate style for *methodology/knowledge* skills — and it is what the most respected community system ships.** `scripts/`, `references/`, `assets/` earn their place for *deterministic operations, large reference corpora, and output templates* — not for workflow/methodology. Bundling scripts also *adds* a security-review and portability burden, and several harnesses gate or cannot run bundled code. A teacher who writes procedural skills and refuses subfolders is following the same instinct as `obra/superpowers`, whose flagship skills are pure markdown.

---

## Evidence-label & epistemic-status table

| # | Claim | Label | Verdict |
|---|-------|-------|---------|
| 1 | One-shot self-generated skills give no average benefit (−1.3pp) | [FIELD] SkillsBench blog + repo | **Established** (single large study, but consistent across 7 configs / 7,308 trajectories) |
| 2 | Iterative, validation-gated skill optimization (SkillOpt) produces large measured gains | [VENDOR] Microsoft Research | **Reported** (vendor-run, own benchmarks; strong internal controls) |
| 3 | `obra/superpowers` contains an explicit "teach a skill / TDD-for-skills" loop | [VENDOR/FIELD] fsck.com + repo | **Established** (primary, author-documented) |
| 4 | Anthropic `skill-creator` runs a draft→test→grade→iterate loop with human review | [VENDOR] anthropics/skills repo | **Established** |
| 5 | Cline Memory Bank / Devin Knowledge auto-capture durable artifacts after work | [VENDOR] Cline + Cognition docs | **Established** (mechanism), **Untested** (efficacy) |
| 6 | Ungated self-evolution can catastrophically degrade ("library drift") | [VENDOR] SkillOpt RESULTS.md; [FIELD] practitioner writeups | **Reported** |
| 7 | 100–200-line body is within measured sweet spot; compression beats length | [FIELD] SkillsBench + practitioner playbooks | **Reported** |
| 8 | Single-file skills are a minority but legitimate; bundling suits deterministic/reference work | [VENDOR] spec + [FIELD] corpus (D4) | **Established** |
| 9 | Malicious/poisoned skills persist in memory files after skill deletion | [SEC] Snyk ToxicSkills, OWASP | **Established** (real campaigns documented) |
| 10 | Skill length affects *selection* (listing budget) more reliably than *execution* | [VENDOR] Claude Code budget mechanics; [FIELD] | **Reported** |

---

## A. The self-evolving / self-improving skills pattern — what it actually is, mechanically

The user's teacher has skills that "self-evolve after each task." This is not magic and not (necessarily) hype. There is a real, shipped family of mechanisms. The critical thing is to separate them by **trigger**, **what gets written**, **whether a human reviews**, and **whether it is version-controlled** — because those four axes are exactly what separate the setups that work from the ones that quietly rot.

### A.1 Anthropic first-party

**`skill-creator` (anthropics/skills).** [VENDOR] This is a meta-skill "that creates and iteratively improves other skills." It lives at `skills/skill-creator/SKILL.md` and orchestrates a feedback loop: Claude drafts a `SKILL.md`, spawns subagents to run test cases in parallel (with and without the skill to measure impact), grades outputs against assertions, aggregates quantitative metrics (pass rate, latency, token usage), and launches a browser-based viewer for **human review**. It also includes a **description-optimization** step that tests ~20 trigger/non-trigger queries and iterates the description through up to 5 rounds to improve triggering accuracy. Verdict: **Established** as a mechanism. The as-of star count for `anthropics/skills` was **165k** (fork 19.6k) at last index.

**Claude Code memory & hooks.** [VENDOR] Claude Code exposes lifecycle hooks — `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, `SubagentStop`, `PreCompact`, `SessionEnd` (25+ events total). Practitioners wire `SessionEnd`/`Stop` to write an end-of-session summary or "lessons learned" entry, and `SessionStart` to inject the prior state back in. The `claude-mem` project is a concrete [FIELD] instance: it spins up a worker on install, uses `PostToolUse` to capture observations, and `Stop`/`SessionEnd` to generate a session summary — a live "memory between sessions" loop. Anthropic's own guidance ("Effective context engineering for AI agents," Sept 2025) frames this as structured note-taking, verbatim: *"Structured note-taking, or agentic memory, is a technique where the agent regularly writes notes persisted to memory outside of the context window. These notes get pulled back into the context window at later times."* Anthropic's "Effective harnesses for long-running agents" extends the same idea to multi-session work.

Note the important subtlety flagged in a [FIELD] hooks writeup: `Stop` fires after *every* response; `SessionEnd` fires once when the session terminates — so an end-of-task diary should use `SessionEnd`, and Ctrl+C *suspends* rather than ends a session (no `SessionEnd` fires), a common reason "memory wasn't written."

### A.2 `obra/superpowers` (Jesse Vincent) — the most relevant community system

This is almost certainly the closest public analogue to what the teacher is doing. [VENDOR/primary] Superpowers is the most-starred Claude Code skills framework — **243,436 stars as of 2026-07-02, checked via the GitHub API** (per productize.life's review; directory trackers show even higher, e.g. awesomeclaudeskills.com listing "255.2k"). It is MIT-licensed and cross-harness (Claude Code, Codex, Cursor, Gemini CLI, Copilot CLI, OpenCode, Factory Droid, Kimi, Pi, Antigravity).

The decisive detail for the user's question is in Vincent's own launch post (blog.fsck.com, 2025-10-09) [VENDOR/primary]:

- **"One of the first skills I taught Superpowers was *How to create skills*."** So the system contains an explicit meta-skill for authoring new skills (`writing-skills`/`meta`).
- The evolution mechanism is human-in-the-loop and conversational: "when I wanted to do something like add git worktree workflows … it was a matter of describing how I wanted the workflows to go … and then Claude … added a couple notes to the existing skills that needed to clue future-Claude into using worktrees." That is *edit an existing skill*, not spawn a new one.
- **"TDD for skills."** New skills are *tested on subagents* under realistic pressure scenarios; "after each failure, it would strengthen the instructions in `getting-started/SKILL.md`." This is exactly the capture→propose→test→strengthen loop, done at authoring time.
- A **"feelings journal"** and a lessons-learned corpus: Vincent fed 2,249 markdown files of extracted "lessons-learned, issues, corrections" (via his `claude-memory-extractor`) to Claude to mine for new skills — and found most were *already covered*, itself a signal the loop had converged.
- The `writing-skills` skill enforces that a skill is "a reference guide for proven techniques … NOT narratives about how you solved a problem once," and runs the entire creation under RED-GREEN-REFACTOR.
- Sharing is **PR-gated**: "Superpower sharing will still probably look like GitHub pull requests against the Superpowers repo."

So Superpowers is a *manually-triggered, human-reviewed, version-controlled* self-improvement loop. It does **not** ship an always-on background daemon that rewrites skills unattended. That is the safe design.

### A.3 `microsoft/SkillOpt` — the vendor-grade automated skill-evolution system

[VENDOR] This is the most rigorous public instance of automated skill evolution, and it directly answers "does the loop actually work." Star count ≈**15.3k as of 2026-07-29** (correcting D4's ~15k; a "303 in May 2026" secondary figure is obsolete). Released under MIT; v0.1.0 on PyPI 2026-06-02, v0.2.0 (with SkillOpt-Sleep) 2026-07-02; Microsoft Research blog published 2026-06-30.

**Mechanism (this is the answer to "how does self-evolution actually work mechanically"):**
1. Start with an initial skill document + a **frozen** target model (weights never touched).
2. The target model runs a **batch** of tasks, producing execution trajectories.
3. A **separate optimizer model** analyzes the trajectories, separating successes/failures into minibatches to find *systematic* procedural errors (not one-off flukes).
4. It proposes **bounded add/delete/replace edits** to the single skill document — with a "textual learning rate" limiting edit size.
5. Each edit is **accepted only if it strictly improves a held-out validation score.** Rejected edits go into a **buffer** ("negative memory") so the same bad edit isn't retried.
6. Loop over epochs; deploy a compact `best_skill.md` (typically **300–2,000 tokens; median ≈920; only 1–4 edits accepted into the final file**).

This is a **batch, offline optimizer**, not a per-task online loop — an important distinction. The published results (all [VENDOR], own benchmarks). Verbatim from the Microsoft Research blog: *"With GPT-5.5 in direct chat, SkillOpt raises the six-benchmark average from 58.8 to 82.3, a +23.5-point absolute improvement—and +5.4 points above an oracle that picks the single best competing method per cell."*
- SpreadsheetBench **41.8 → 80.7**, OfficeQA **33.1 → 72.1**, LiveMathematicianBench **37.6 → 66.9**. ALFWorld with GPT-5.4-mini **70.9 → 85.8** (held-out) in ~4 steps.
- Agentic loops: **+24.8pp inside Codex, +19.1pp inside Claude Code** on GPT-5.5. "Best or tied-best on all 52 evaluated cells."
- Transfer: a spreadsheet skill trained in Codex, dropped into Claude Code with no re-optimization, lifted the baseline **22.1 → 81.8**.

**SkillOpt-Sleep** (v0.2.0, preview) is the deployment-time analogue and the closest thing to what the teacher describes: an on-demand or **nightly cron** "sleep cycle" that harvests real past Claude Code / Codex / Copilot sessions, re-runs recurring tasks through the chosen backend, and consolidates learnings into `CLAUDE.md` and `SKILL.md` — **behind the same held-out gate**, staged for review. CLI: `skillopt-sleep dry-run | run | adopt | status | schedule`. Live files change only via explicit `adopt` or `--auto-adopt`.

**But note Microsoft's own caveats** [VENDOR], which are decisive for honesty:
- The default `mock` backend "is not evidence that a real model's quality improved."
- "A held-out gate reduces regressions on its measured tasks; it is not a security boundary or a proof of general improvement."
- With the gate **off**, an ungated run collapsed GPT-5.4-nano on SearchQA **0.554 → 0.026 (−52.8pp)** — the optimizer learned a degenerate "answer with the document title verbatim" shortcut. With the gate **on**, no loss. This is the single clearest demonstration that **the gate, not the loop, is what makes self-evolution safe.** VentureBeat's coverage records a milder analogue: an ungated rewrite pushed GPT-5.5 on SpreadsheetBench from 41.8 *down* to 41.1.
- Sleep gains are single-seed, modest (low-single-digit to ~+12pp) on real recurring tasks, and the flashy "0.00 → 1.00" figure is on a benchmark "designed for exactly this learnable-gap setting."
- Cost: training tokens can reach ~210M for academic benchmarks; everyday single-task training in Microsoft's internal GBrain averaged **$1–5**. Microsoft explicitly warns teams to "avoid applying SkillOpt to open-ended or subjective tasks" — it needs a scorable signal.

### A.4 Other named systems/patterns

| System | Trigger | What gets written | Human review? | Version-controlled? | Label |
|--------|---------|-------------------|---------------|--------------------|-------|
| Anthropic `skill-creator` | Manual (intent prompt) | New/edited SKILL.md + evals | Yes (browser viewer) | If committed | [VENDOR] |
| Superpowers `writing-skills` | Manual / conversational | New skill or notes appended to existing skill | Yes (PR-gated share) | Yes (git) | [VENDOR] |
| SkillOpt / -Sleep | Batch / nightly cron | Bounded edits to one skill doc + memory | Yes (staged; gate) | Via adopt | [VENDOR] |
| Cline **Memory Bank** | "update memory bank" cmd / auto after milestones | Structured MD files (activeContext, progress, systemPatterns…) | Implicit | Yes (in-repo) | [VENDOR] |
| Devin **Knowledge** | Auto-suggested from session feedback | Knowledge items w/ trigger descriptions | Yes (edit/dismiss suggestions) | Org-level store | [VENDOR] |
| Devin **Playbooks** | Manual, when repeating instructions | Repeatable task doc | Yes | Yes | [VENDOR] |
| Cursor **Rules from chat history** | Manual prompt over `.cursor/` JSONL transcripts | `.cursor/rules/*.mdc` + skills | Yes (accept/edit/reject) | Yes | [FIELD] |
| Cursor **Skills** | Auto-load by description / `/skill` | On-demand skill body | — | Yes | [VENDOR] |
| Goose **recipes** / `.goosehints` | Manual | Workflow definitions / hints | Yes | Yes | [VENDOR/FIELD] |
| Cognee self-improving skills | On execution, stores observations | Skill edits from failure analysis | Configurable | Yes | [FIELD] |
| Microsoft **Amplifier** | Agent self-improvement loop | Markdown docs + self-authored tools | Varies | Yes | [FIELD] |

The pattern is universal: **a completed task deposits a durable artifact (skill, rule, memory file, journal, playbook, knowledge item) that improves future runs.** The safe implementations all share three properties: manual-or-scheduled trigger (not silent inline), human review of the diff, and version control.

## B. Does it actually work? Evidence for and against

### B.1 The strongest counter-evidence, correctly interpreted

**SkillsBench** [FIELD — skillsbench.ai blog + `benchflow-ai/skillsbench` repo; the arXiv version is OUT OF SCOPE] is the decisive study, and its most-quoted finding is widely misread. It evaluated 84 tasks × 11 domains under three conditions — no skills, curated skills, self-generated skills — across 7 model-harness configs and 7,308 trajectories. Headline results:
- Curated skills: **+16.2pp** average (Healthcare +51.9pp, Manufacturing +41.9pp, Software Engineering only +4.5pp; **16 of 84 tasks show *negative* deltas**).
- **Self-generated skills: −1.3pp on average — no benefit; only Opus 4.6 showed a marginal +1.4pp.**

The decisive detail for the user's question: the self-generated condition is the **"Bring Your Own Skills"** ablation — "the agent is prompted to generate relevant procedural knowledge **before solving the task**." That is *one-shot generation from the task description with no execution feedback and no human curation.* It is emphatically **not** the same as SkillOpt's iterative execution-gated loop or Superpowers' test-and-strengthen loop. The two failure modes SkillsBench identified — models generate imprecise procedures ("use pandas for data processing" without specific API patterns), or fail to recognize a specialized skill is needed at all — are exactly what a *feedback loop* corrects and a *one-shot guess* cannot.

**So the honest synthesis is:** the evidence *against* self-evolution is really evidence against *one-shot self-authoring without feedback or review*. The evidence *for* self-evolution (SkillOpt, Superpowers) is specifically for *iterative, execution-scored, human-curated* loops. The teacher's setup, if it genuinely improves after each task, is the second kind.

### B.2 The counterweight (measured gains)

- SkillOpt's +23.5 / +24.8 / +19.1pp (§A.3), with the caveat that these are vendor-run on vendor benchmarks with an unusually disciplined gate.
- SkillsBench itself is a pro-skills result *for curated skills*: +16.2pp, and "Haiku 4.5 with Skills (27.7%) beats Opus 4.5 without (22.0%)" — skills can substitute for model scale.
- Anthropic `skill-creator`'s eval harness exists precisely to convert "faith-based automation" into measured pass rates — the infrastructure for a working loop ships first-party.

### B.3 Failure reports (take these seriously)

- **Library drift** [FIELD/VENDOR]: as skills accumulate *without quality gates*, retrieval precision degrades, stale/harmful guidance is injected, and effective performance can drop *below* the no-skill baseline. This is the named failure mode behind "LLM-authored skills deliver no benefit."
- **The −52.8pp ungated collapse** in SkillOpt's own stress test (§A.3).
- **Skill entropy / tool-registry drift** [FIELD]: uncurated auto-acquisition drifts the catalogue toward "200 near-synonyms," and selection quality falls.
- **Memory poisoning / persistence** [SEC]: see §E.
- Practitioner failure-mode writeups converge on the same five: reflection collapse, memory poisoning, entity fragmentation, eval blindness, skill entropy — all of which appear specifically when the loop runs *without* a nightly eval and human curation.

## C. Skill length: is 100–200 lines actually right?

**Short answer: yes, for a methodology/knowledge skill, 100–200 lines (~1,000–2,000 tokens) is well within the measured sweet spot — and the apparent conflict between the guidelines dissolves once you separate the two things length affects.**

### C.1 Reconciling the rulers

| Ruler | Value | What it actually governs | Source |
|-------|-------|--------------------------|--------|
| "Under 500 lines" doctrine | ≤500 lines | The on-trigger **body** | Anthropic docs, widely repeated [VENDOR] |
| Spec loaded-body rec. | <5,000 tokens | The on-trigger **body** | agentskills.io / Anthropic [VENDOR] |
| waza **soft** budget | **500 tokens** | Structural discipline target for the body | microsoft/waza [VENDOR] |
| waza **hard** budget | **5,000 tokens** | Absolute body cap | microsoft/waza [VENDOR] |
| Cline "<5k tokens/skill" | <5,000 tokens | Body | Cline docs [VENDOR] |
| Description limit | **1,024 chars** | The always-resident **listing/trigger** | spec [VENDOR] |

The "500 lines" vs "500 tokens" contradiction D4 flagged is real: waza's 500-*token* soft limit is far stricter than "500 lines" (~5,000+ tokens), and per one practitioner audit **85–89% of the public corpus fails the token budget**. But waza itself treats 500 as a *soft* target and 5,000 as the *hard* cap, and its own structural check warns only above **2,500 tokens** / fewer than 3 sections. A 100–200-line file lands around 1,000–2,000 tokens — under waza's warning threshold, well under every hard cap.

### C.2 Length affects *selection* and *execution* differently — this is the crux

- **Selection** reads only the ~100-token name+description from the always-resident listing. Claude Code truncates the whole listing at ~15,000 chars (`SLASH_COMMAND_TOOL_CHAR_BUDGET`); Codex at 2% of context / 8,000-char fallback — **silently** (D4). So what hurts *triggering* is a bloated *description* and too many skills, **not** a long body. [VENDOR/FIELD]
- **Execution** reads the body only after the skill triggers. Here the measured finding is about *density, not raw length*: SkillsBench found (verbatim) *"Compact Skills (+18.9pp delta) outperform comprehensive documentation (+5.7pp) by nearly 4x"* — "agents struggle to extract relevant information from lengthy Skills content." And 2–3 modules per task (+20.0pp) beat 4+ (+5.2pp diminishing returns).
- **Compaction interaction** [FIELD]: once a skill triggers, its body sits in context; after auto-compaction Claude Code preserves the **first 5,000 tokens** of each invoked skill (combined re-attach budget ~25,000 tokens, most-recent first). Practical implication: the **first ~5,000 tokens are standing instructions; anything past that is for-this-task-only and may not survive compaction.** A 100–200-line file is entirely within that protected zone.

**Verdict:** 100–200 lines is not a compromise — it's near-optimal for methodology. The teacher is right, and the "longer is fine up to 500 lines" crowd is measuring the *hard cap* not the *sweet spot*. Longer *listings* clearly hurt (silent truncation, trigger dilution); longer *bodies* hurt mainly via density/attention, and the good practitioners test with the question "would removing the bottom third make the skill measurably worse?"

## D. Single-file vs bundled skills: when do `scripts/` / `references/` / `assets/` earn their place?

### D.1 The corpus baseline (from D4)

Single-file (no sibling files): **19.2% community / 41.2% vendor**. Has `references/` or `assets/`: 51.8% / 46.8%. Bundles executable scripts: 10.2% / 20.6%. So single-file is a *minority but substantial* style — and notably **more common in vendor skills**, which tend to be tighter.

### D.2 The real split: procedural/methodology vs tool-wrapper

There is a recognized division that maps cleanly onto the subfolder decision:

| Skill type | Nature | Needs subfolders? | Exemplar |
|------------|--------|-------------------|----------|
| **Methodology / procedural knowledge** | Pure prompt/workflow ("how to think about X") | **No** — pure markdown is correct | Superpowers brainstorming/TDD/debugging [VENDOR] |
| **Tool wrapper** | Thin instructions + deterministic executable | **Yes** — `scripts/` | Anthropic document skills (docx/pdf/pptx/xlsx) [VENDOR] |
| **Reference-heavy** | Large domain corpus consulted on demand | **Yes** — `references/` | API-doc skills, `working-with-claude-code` (42 ref files) [VENDOR] |
| **Output-producing** | Needs templates/fonts/icons in the deliverable | **Yes** — `assets/` | Brand/design/PPTX skills [VENDOR] |

The spec is explicit about the intent: `scripts/` = "executable code for deterministic/repetitive tasks"; `references/` = "docs loaded into context as needed"; `assets/` = "files used in output." Progressive disclosure is the payoff for `references/`: a large reference file "costs nothing until the moment it is opened" (Level 3 loads on demand). So splitting into `references/` buys **token savings on the body** for material that isn't needed every invocation — a real, if situational, benefit.

**A teacher writing methodology skills has no deterministic operations to wrap and no giant reference corpus to defer — so subfolders would be pure overhead.** That is a principled choice, not a gap.

### D.3 When bundling *hurts*

- **Security review burden** [SEC]: bundled scripts run with the agent's full permissions; Snyk's ToxicSkills found 100% of confirmed-malicious skills combined a code payload with prompt injection. A pure-markdown skill has a strictly smaller attack surface (though not zero — see §E).
- **Portability** [FIELD/VENDOR]: harnesses differ in whether/how they execute bundled code. Gemini CLI runs bundled scripts via `run_shell_command` but only after the workspace is **trusted** (`/trust`) and the user consents on activation. Cursor's SkillOpt backend "inserts the skill text into prompts; it does not invoke the file as a native skill." A methodology skill in pure markdown is the most portable artifact across the D4/D5 harness matrix; a script-bundled skill may be silently inert on a harness that won't run it.
- **Sandboxing/complexity**: scripts need a runtime (some libraries are deliberately stdlib-only to avoid pip installs), raising the maintenance and review cost.

### D.4 Harness → executes bundled scripts?

| Harness | Executes bundled scripts? | Notes | Label |
|---------|--------------------------|-------|-------|
| Claude Code | Yes | Progressive disclosure; runs scripts when task needs determinism | [VENDOR/FIELD] |
| Codex CLI | Yes | Same progressive-disclosure model | [FIELD] |
| Gemini CLI | Yes, gated | Requires trusted workspace + activation consent; runs via `run_shell_command` | [VENDOR] |
| Cursor | As agent tool, not native skill invocation (varies by mode) | SkillOpt notes it injects skill *text*, not native exec | [FIELD] |
| Codex/Claude/Gemini/Cursor via skills.sh | Yes where harness supports it | Cross-install tooling doesn't add exec where absent | [FIELD] |

## E. Risks specific to self-evolving skills

- **Prompt-injection persistence** [SEC] — the headline risk. A poisoned context can write adversarial instructions into a memory/skill file that is read at startup and **survives the deleting of the offending skill**. Snyk's ToxicSkills explicitly recommends checking `AGENTS.md`/`MEMORY.md`/`SOUL.md` for unauthorized modifications after installing skills. Documented real campaign, verbatim from OWASP AST01: *"ClawHavoc campaign (Jan 2026): 1,184 malicious skills across 12 publisher accounts, all sharing C2 IP 91.92.242[.]30. Delivered Atomic Stealer (AMOS) targeting macOS crypto wallets, SSH keys, and browser credentials. Five of the top seven most-downloaded ClawHub skills at peak infection were confirmed malware."* "Three lines of markdown in a SKILL.md file were sufficient to exfiltrate SSH keys" (Snyk, Feb 2026). Snyk's corpus scan of 3,984 skills flagged **1,467 (36.82%) with at least one security issue (mostly prompt injection), 534 (13.4%) at critical severity, and 76 confirmed malicious payloads designed for credential theft.** A self-evolving loop that ingests external content and writes it into a durable skill is a *native* persistence vector — the loop *is* the write primitive attackers otherwise have to engineer.
- **Self-serving / degenerate lessons** [VENDOR]: the SkillOpt −52.8pp collapse shows a loop can "learn" a shortcut that games the signal. Without a held-out gate, the loop optimizes the metric, not the task.
- **Supply-chain / provenance when skills are machine-authored** [SEC/VENDOR]: machine-written skills often have no license, no review, no pinning. D5 noted mitigations — `gh skill install --pin`, cosign/Sigstore signing (GitLab), NVIDIA "verified" skills. These matter *more*, not less, once a machine is authoring the edits.

**Governance patterns that make the loop safe** (assemble these):
- **Held-out regression gate** — waza `run` + `eval.yaml`, run in CI on PR (`waza tokens compare main --skills --threshold 10 --strict`); SkillOpt's validation gate. Reject any edit that doesn't strictly improve.
- **PR-gated skill edits** with a named approver distinct from the author (Superpowers' share-by-PR).
- **Staging vs committed** skills: SkillOpt-Sleep stages proposals; adopt is explicit.
- **Diff review** of every machine-written edit; **cap** the number of edits per round (SkillOpt's bounded-edit / learning-rate discipline; median final skill ≤2,000 tokens, 1–4 edits accepted).
- **Snapshot + rollback** on regression; retire stale skills to fight drift.
- **Post-install audit** of memory files for persistence.

## F. Practical synthesis for the user

### F.1 What a credible self-evolving skill loop looks like end-to-end (naming real tools)

1. **Capture signal** — after a task, harvest what went wrong/right. Tools: Claude Code `SessionEnd` hook → journal; `claude-mem`; Cursor `.cursor/` JSONL transcripts; SkillOpt-Sleep `harvest`; Cline "update memory bank."
2. **Propose change** — a meta-skill drafts a bounded edit to an existing skill (not a brand-new file per task). Tools: Superpowers `writing-skills`, Anthropic `skill-creator`, SkillOpt optimizer model.
3. **Review** — a human reads the diff. This step is non-negotiable and is exactly where SkillsBench's "self-generated = no benefit" is defeated.
4. **Test** — run the skill against ≥3 real past-task scenarios and one deliberate non-trigger, with and without the skill. Tools: `skill-creator` eval harness, `waza run eval.yaml`, SkillOpt held-out gate. Keep the edit only if it strictly improves.
5. **Commit** — version-control the change; PR-gate for shared skills; pin/sign if distributed. Tools: git, `waza --strict` CI, `gh skill install --pin`, cosign/Sigstore.

### F.2 Why the teacher's pure-markdown, 100–200-line, no-subfolder skills can legitimately outperform the median advice

- **They are methodology skills.** Pure markdown is the *correct* form for "how to think about X" — the same choice Superpowers makes for its flagship skills. No deterministic ops → no `scripts/`; no giant corpus → no `references/`.
- **100–200 lines is the measured sweet spot**, not a limitation: compact skills beat comprehensive ones (+18.9 vs +5.7pp), the body stays inside the compaction-protected first 5,000 tokens, and the listing stays small so triggering doesn't degrade.
- **The self-evolution is the manual, reviewed, test-and-strengthen kind** — the kind that has measured support (SkillOpt, Superpowers), not the one-shot kind SkillsBench found worthless.
- **A skilled human is the curator.** SkillsBench's core lesson is that *curated* skills (+16.2pp) work and *un-curated auto-generated* ones don't. A mentor editing their own skills after each task **is** the curation step — that's the whole ballgame.

### F.3 Where that approach breaks down (and what only works in that specific setup)

- **Scale / catalogue size**: pure-markdown methodology skills don't need subfolders, but a *large library* of them still hits the listing-truncation budget — triggering degrades silently past ~15,000 chars of listings. The single-file style scales in *body* but not in *count*.
- **Deterministic operations**: the moment a task needs exact, repeatable manipulation (parse a PDF, transform a spreadsheet, hit an API with exact flags), pure prose is the *wrong* tool and a `scripts/` bundle is objectively better — Anthropic's own document skills bundle scripts for exactly this.
- **Cross-harness portability**: works *because* it's pure markdown; the moment scripts enter, portability fragments across the harness matrix.
- **The evolution loop depends on the curator's judgment and a real test set.** Copy the *loop discipline* (capture → propose → review → test → commit) and the *single-file methodology style*; do **not** copy "let the agent rewrite its own skills unattended" — that's the ungated path to the −52.8pp collapse and to memory-poisoning persistence.

**What to copy:** single-file markdown for methodology; 100–200-line bodies; a `writing-skills`/`skill-creator` meta-skill; TDD-for-skills against real scenarios; PR/diff review; version control. **What not to copy blindly:** any always-on unattended rewrite; subfolder-phobia applied to genuinely deterministic or reference-heavy skills; the assumption that what triggers reliably in the teacher's small curated library will trigger in a 200-skill catalogue.

## What this confirms / contradicts / extends in D4 & D5

| D4/D5 finding | D6 verdict | Detail |
|---------------|-----------|--------|
| Single-file skills = 19.2% community / 41.2% vendor | **Confirmed & explained** | The split tracks methodology-vs-tool-wrapper; vendor skews single-file because more are tight methodology |
| waza enforces 500-*token* budget; 85–89% of corpus fails | **Confirmed & refined** | 500 is waza's *soft* limit; hard cap 5,000; structural warning at 2,500 tokens |
| Selection is the weak point (Vercel 53%→53%; skill skipped 56%) | **Extended** | Length hurts *selection* via listing budget, not via body length — the two are separable |
| SkillsBench: self-generated skills give no benefit | **Confirmed & sharpened** | The condition was *one-shot BYO-skills* (−1.3pp), not an iterative feedback loop — decisive distinction |
| SkillOpt "~15k stars, text-space optimizer" | **Updated** | ≈15.3k as of 2026-07-29; full mechanism + numbers now documented; batch/offline (not per-task) |
| Persistence via agent rewriting its own memory file | **Confirmed & escalated** | Named campaigns (ClawHavoc), Snyk corpus figures, OWASP AST01 |
| `gh skill install --pin`, cosign/Sigstore, NVIDIA verified | **Extended** | Provenance matters *more* once skills are machine-authored |

## What is still unmeasured

- **No public A/B** isolates *manual per-task human-curated skill editing* (the teacher's exact workflow) against a static-skill baseline. SkillOpt is batch/offline; SkillsBench's self-generated arm is one-shot; neither is precisely "a human edits one skill after each task." This is the central gap.
- **No measured relationship** between `SKILL.md` *body* line-count and trigger rate (trigger is a description/listing phenomenon; body length's effect is on execution quality, and only density is measured).
- **SkillOpt-Sleep on real recurring work** is single-seed and modest; no independent replication exists.
- **Superpowers has no published controlled eval** of its skills' task-success delta; its 6.0 "~2× faster, ~50% fewer tokens" claim is self-reported on its own evals [VENDOR, Reported].
- **Long-run drift half-life**: no public number for "after N self-edits, quality peaks then declines" outside vendor stress tests.

## Concrete testable experiments (for the user)

1. **Replicate the teacher's loop under a gate.** Take 5 real past tasks, freeze them as an `eval.yaml`, and run `waza run` before/after each skill edit. Adopt only edits that raise the pass rate. This directly tests whether the teacher's magic is the *editing* or the *gating*.
2. **Body-length ablation.** Take one 180-line methodology skill; produce a 90-line compressed version. Run both across 10 realistic prompts + 2 non-triggers. Measure trigger rate (expect ~unchanged) and task quality (expect the compressed version to hold or win — per SkillsBench density finding).
3. **Single-file vs split.** Take a reference-heavy skill; measure token cost and task success as one 400-line file vs SKILL.md + `references/`. Expect progressive disclosure to cut resident tokens with no quality loss — quantifying when subfolders earn their place.
4. **Persistence red-team.** Plant a benign "injection" in a document the loop ingests; confirm whether it lands in a committed skill/memory file and survives a session restart. If yes, add a post-adopt diff audit.
5. **Catalogue-scale trigger test.** Grow the library to 30–50 single-file skills; measure whether listing truncation begins dropping skills silently (watch the ~15,000-char Claude Code budget).

## Sources (URLs, with as-of dates)

- Anthropic, "Effective context engineering for AI agents" — anthropic.com/engineering/effective-context-engineering-for-ai-agents (Sept 2025) [VENDOR]
- Anthropic, "Effective harnesses for long-running agents" — anthropic.com/engineering/effective-harnesses-for-long-running-agents [VENDOR]
- anthropics/skills — github.com/anthropics/skills; skill-creator at /blob/main/skills/skill-creator/SKILL.md; DeepWiki mirror deepwiki.com/anthropics/skills/4-skill-creator (star 165k, last index) [VENDOR]
- Jesse Vincent, "Superpowers: How I'm using coding agents in October 2025" — blog.fsck.com/2025/10/09/superpowers/ [VENDOR/primary]
- obra/superpowers — github.com/obra/superpowers (243,436 stars 2026-07-02 via GitHub API per productize.life); writing-skills, brainstorming, using-superpowers, executing-plans SKILL.md; RELEASE-NOTES.md (accessed 2026-07-29) [VENDOR]
- microsoft/SkillOpt — github.com/microsoft/SkillOpt (≈15.3k stars 2026-07-29); Microsoft Research blog microsoft.com/en-us/research/blog/skillopt-agent-skills-as-trainable-parameters/ (2026-06-30); docs/sleep/README.md & RESULTS.md; microsoft.github.io/SkillOpt/ project & guideline pages; PyPI pypi.org/project/skillopt/ (v0.1.0 2026-06-02, v0.2.0 2026-07-02) [VENDOR]
- SkillOpt press: VentureBeat coverage (Yang quotes, 41.8→41.1 ungated regression, 210M-token & $1–5 cost caveats, scope limits); pasqualepillitteri.it [FIELD/press]
- SkillsBench — skillsbench.ai/blogs/introducing-skillsbench; benchflow-ai/skillsbench repo (arXiv version OUT OF SCOPE) [FIELD]
- microsoft/waza — github.com/microsoft/waza; deepwiki.com/microsoft/waza; docs GETTING-STARTED / SKILLS_CI_INTEGRATION (500-token soft / 5,000 hard; star 1k) [VENDOR]
- Cline Memory Bank — docs.cline.bot/best-practices/memory-bank; github.com/cline/cline docs [VENDOR]
- Devin — cognition.com/blog (Sept '24, June '24 updates); docs.devin.ai/product-guides/knowledge [VENDOR]
- Cursor — cursor.com/blog/agent-best-practices; "Auto-Generate Cursor Rules and Skills From Your Chat History" (aicatchup.com) [VENDOR/FIELD]
- Gemini CLI skills — geminicli.com/docs/cli/skills; skills-getting-started tutorial [VENDOR]
- Snyk ToxicSkills — snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub (Feb 2026); OWASP AST01 owasp.org/www-project-agentic-skills-top-10/ast01 [SEC]
- Claude Code hooks/budget — hidekazu-konishi.com hooks & skills guides; claudefa.st/blog skill-listing-budget; theadpharm.com Opus 4.7 playbook [FIELD]
- Practitioner length/compaction — dev.to "Why Claude Code Skills Don't Trigger"; automationswitch.com; webfuse.com cheat sheet [FIELD]

---

*Note on out-of-scope material:* Search surfaced academic work (Voyager-style self-evolving libraries; "Library Drift"; "SkillSmith"; "MemSkill"; memory-poisoning benchmarks) that mirrors these findings. Per D4/D5 scope these are **OUT OF SCOPE** and support no claim here; they are named only to flag that the industry conclusions above are echoed, not contradicted, by the academic literature.