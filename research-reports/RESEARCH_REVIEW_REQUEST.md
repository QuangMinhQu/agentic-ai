# Research Review Request — Agent Skills Design Survey

## Your role

You are a senior reviewer for a top-tier venue (NeurIPS / ICML / a systems track
such as OSDI, or a rigorous survey venue). Act adversarially. **Start from the
assumption that this document is broken somewhere — your job is to find where.**
Trust nothing the author asserts. Judge the artifact on its own terms, not on the
author's framing of it.

## What the artifact is

A **survey / technical report**, not an experimental paper. It claims to
characterize how four constituencies — an open standard body (agentskills.io),
Anthropic, OpenAI, and the GitHub community — actually design, structure, and
test "Agent Skills" (a folder-plus-`SKILL.md` format for supplying procedural
knowledge to LLM agents). It is a companion to a broader SOTA report and is
intended to drive engineering decisions on three downstream systems (ARIS,
office-auto, ToxAgent).

Because it is a survey, the relevant standards of evidence are:

- **Attribution fidelity** — is each claim traceable to the source it is
  attributed to, and is that source of the strength implied?
- **Primary vs. secondary discipline** — the document labels some sources as
  self-reported aggregators. Is that labeling applied consistently, or does
  secondary/self-reported material get promoted to fact elsewhere?
- **Synthesis validity** — §5 asserts a set of universal agreements and a set of
  genuine disagreements, then offers an interpretation ("the disagreements track
  skill type"). Is that interpretation actually supported, or is it a tidy story
  imposed on heterogeneous sources?
- **Inference discipline** — §6 derives action items for the authors' own
  projects. Do those follow from §1–§5, or do they smuggle in premises never
  established?

## Review objective — answer all of these

1. **Logical gaps and unjustified claims.** Where does the document assert more
   than its sources can carry? Flag every load-bearing claim whose stated source
   type (spec text, vendor doc, blog post, aggregator statistic, one person's
   reading of a system prompt) is weaker than the confidence with which it is
   stated.
2. **The convergence claim.** §5 "Everyone agrees on" lists six items. Are all
   six genuinely attested across all four constituencies, or are some
   generalizations from one or two? Name any that are overreach.
3. **The disagreement table.** Is the Anthropic / OpenAI / Superpowers contrast
   in §5 a fair reading, or does it manufacture conflict where the sources are
   addressing different questions? Note in particular the "Description content"
   row and the "Scripts vs prose" row.
4. **The §5 interpretation.** "The disagreements track skill type" — is this
   established, merely plausible, or unfalsifiable as written? What evidence
   would be needed to actually support it?
5. **Missing coverage.** What would a well-informed reader of this literature
   expect to see that is absent? Consider: failure modes and negative results,
   security/prompt-injection treatment beyond one quoted caveat, any empirical
   evaluation of whether skills improve agent task success, cost/benefit
   evidence, and constituencies not surveyed.
6. **Structural and narrative weaknesses.** Is the organization (standard →
   vendors → community → synthesis → implications) the right one? Does the TL;DR
   overstate relative to the body?
7. **Sufficiency.** Is the contribution sufficient for a top venue as a survey?
   If not, state plainly what it currently is (e.g., a competent internal
   engineering briefing) and what the shortest path to a publishable
   contribution would be.

## Constraints on your answer — please follow exactly

- **Do not use web search.** Judge from the text and from your own knowledge.
- **Do not invent citations.** If you believe a claim is factually wrong or a
  source is misattributed, say so and mark it
  `VERIFY: <what to check> against <which primary source>` — do **not** produce
  an arXiv ID, DOI, venue, or author list from memory as a refutation. A
  fabricated counter-citation is worse than a flagged uncertainty. This is a
  hard requirement; a previous reviewer of a sibling artifact failed it.
- Distinguish clearly between (a) *this claim is wrong*, (b) *this claim is
  overstated given its source*, and (c) *this claim needs checking*.
- Be brutally honest. Do not soften. If the document is fundamentally sound and
  the flaws are cosmetic, say that too rather than manufacturing severity.

## Output format

1. **Verdict** — one paragraph: what this document is, and whether it holds up.
2. **Findings**, each numbered and labeled `CRITICAL` / `MAJOR` / `MINOR`, each
   with: the claim quoted or located by section, why it fails, and the concrete
   fix.
3. **Mock review scores** — Soundness, Presentation, Contribution (1–4 each) and
   Overall (1–10), with one line of justification each.
4. **What would move this toward accept** — ranked, with effort estimates.
5. A line reading `Reviewed by: <exact model name you are>`.

---

## Artifact under review

Full verbatim contents of `/home/minhquang/research/agentic-ai/skills-design-survey.md`
(23,200 characters, 406 lines). Nothing has been omitted, summarized, or edited.

```markdown
# Agent Skills Design Survey — How the Ecosystem Builds Skills (July 2026)

Companion deep-dive to `research.md` (Part 2). Scope: how Anthropic, OpenAI, the
open standard (agentskills.io), and the GitHub community actually design,
structure, and test Agent Skills. Primary sources only, plus clearly-labeled
community sources.

---

## TL;DR

- **The format has converged into a genuine cross-vendor standard.** One folder,
  one `SKILL.md` (YAML frontmatter `name` + `description`, then Markdown body),
  optional `scripts/`, `references/`, `assets/`. Spec at agentskills.io; as of
  early 2026 adopted by 16+ tools (Claude Code, Codex CLI, Cursor, Gemini CLI,
  GitHub Copilot, VS Code, Goose, OpenCode, OpenHands, Antigravity, ...), with
  `.agents/skills/` emerging as the shared cross-client install location.
- **Every implementation runs the same 3-tier progressive disclosure**:
  (1) name+description catalog at startup (~50–100 tokens/skill),
  (2) full `SKILL.md` body on activation (<5k tokens recommended / <500 lines),
  (3) bundled files loaded or executed only on demand.
- **Design doctrine converges on five rules**: write for the trigger (the
  description is the API), be ruthlessly concise ("Claude is already smart"),
  match the degrees of freedom to task fragility, push deterministic work into
  scripts, and iterate from observed agent failures — never from imagination.
- **The community's main contribution is rigor**: Jesse Vincent's Superpowers
  treats skill-writing as TDD (RED-GREEN-REFACTOR with baseline runs *without*
  the skill), a taxonomy of skill types (discipline / technique / pattern /
  reference) each with its own test style, and "rationalization bulletproofing"
  for rules agents are tempted to break.

---

## 1. The open standard (agentskills.io — primary source)

### 1.1 Format

A skill is a directory containing at minimum `SKILL.md`:

```
skill-name/
├── SKILL.md          # required: frontmatter + instructions
├── scripts/          # optional: executable code
├── references/       # optional: docs loaded on demand
├── assets/           # optional: templates, images, data
└── ...
```

Frontmatter fields:

| Field | Required | Constraints |
|---|---|---|
| `name` | yes | 1–64 chars; lowercase `a-z0-9-`; no leading/trailing/double hyphen; **must match directory name** |
| `description` | yes | 1–1024 chars; what the skill does **and when to use it**, with trigger keywords |
| `license` | no | short license name or pointer to bundled file |
| `compatibility` | no | ≤500 chars; env requirements (product, packages, network). Most skills don't need it |
| `metadata` | no | arbitrary string→string map (author, version, ...) |
| `allowed-tools` | no | experimental; space-separated pre-approved tools |

Body: free-form Markdown, no required sections. In practice: overview → when to
use → numbered workflow → examples → edge cases.

### 1.2 Progressive disclosure (normative)

| Tier | Loaded | When | Budget |
|---|---|---|---|
| 1. Catalog | name + description | session start, all skills | ~100 tokens/skill |
| 2. Instructions | full SKILL.md body | on activation | <5000 tokens recommended; keep <500 lines |
| 3. Resources | scripts/references/assets | when instructions reference them | unbounded (scripts never enter context — only their output) |

Other normative guidance: relative paths from skill root; **references one level
deep from SKILL.md** (no chains); keep individual reference files focused;
validate with `skills-ref validate ./my-skill`.

### 1.3 Host-side integration guide (how agents implement skills)

The standard also specifies the harness side:

- **Discovery**: scan project-level and user-level scopes; both a client-native
  dir (`.claude/skills/`, `.codex/skills/`) and the cross-client
  `.agents/skills/` convention. Project skills override user skills on name
  collision. **Gate project-level skills on workspace trust** (untrusted repos
  must not silently inject instructions).
- **Parsing**: lenient validation — warn but load on cosmetic violations; skip
  only if description missing or YAML unparseable.
- **Catalog injection**: XML/JSON/bullet list of name+description+location in
  the system prompt (or in the description of a dedicated `activate_skill`
  tool), plus a short behavioral instruction telling the model how to load a
  skill. Hide disabled skills entirely; omit the block if no skills exist.
- **Activation**: model-driven (model reads catalog, decides, loads via
  file-read or a dedicated tool with enum-constrained names) plus user-explicit
  (`/skill` or `$skill` mention intercepted by the harness).
- **Context lifecycle**: **exempt skill content from compaction/pruning**;
  deduplicate re-activations; optional subagent delegation (run the skill in an
  isolated session, return a summary).
- **Permissions**: allowlist the skill directory so bundled scripts don't
  trigger a permission dialog per file.

---

## 2. Anthropic (primary sources)

### 2.1 Engineering rationale ("Equipping agents for the real world with Agent Skills", 16 Oct 2025)

- Skills = "organized folders of instructions, scripts, and resources that
  agents discover and load dynamically"; analogy: onboarding guide → table of
  contents → chapter → appendix.
- Scripts serve **dual roles**: executable tools (run without entering the
  token stream) and readable reference implementations.
- vs alternatives: no retraining (vs fine-tuning); procedural + deterministic
  code (vs RAG's static retrieval); complementary to MCP ("MCP provides
  connectivity, Skills provide procedural knowledge").
- Future direction: agents authoring/evaluating their own skills.

### 2.2 Authoring doctrine (platform.claude.com skill best-practices — the most detailed vendor guidance anywhere)

**Core principles**
1. **"The context window is a public good."** Every loaded token competes with
   conversation history. Default assumption: *Claude is already very smart* —
   only add what it doesn't know; challenge every paragraph's token cost.
2. **Degrees of freedom** — match specificity to fragility:
   - *High freedom* (prose heuristics) when many approaches are valid (code review).
   - *Medium freedom* (pseudocode/parameterized template) when a preferred pattern exists.
   - *Low freedom* ("run exactly this script, do not modify flags") for fragile,
     order-dependent operations (migrations). Analogy: open field vs narrow
     bridge with cliffs.
3. **Test with every model you'll run it on** (Haiku needs more guidance; Opus
   needs less explanation).

**Naming & description**
- Gerund-form names recommended (`processing-pdfs`, `analyzing-spreadsheets`);
  avoid `helper`/`utils`; reserved words "anthropic"/"claude" banned.
- Description in **third person**, includes both *what* and *when*, with
  concrete trigger keywords ("Use when working with PDF files or when the user
  mentions PDFs, forms, or document extraction"). It's the sole signal for
  selection among 100+ skills.

**Structure patterns** (all three observed in production document skills)
1. *High-level guide with references*: quick-start inline; FORMS.md /
   REFERENCE.md / EXAMPLES.md linked.
2. *Domain-split references*: `reference/finance.md`, `reference/sales.md`, ... —
   a sales question never loads finance schemas; SKILL.md is a router, even
   suggesting `grep` over the reference dir.
3. *Conditional details*: basic path inline, advanced paths behind links
   (REDLINING.md, OOXML.md).
- References strictly one level deep (nested chains cause partial `head -100`
  reads); reference files >100 lines get a table of contents.

**Process patterns**
- *Workflows as copyable checklists* Claude ticks off step by step.
- *Feedback loops*: run validator → fix → repeat; works with scripts
  (`validate.py`) or documents-as-validators (STYLE_GUIDE.md).
- *Templates* (strict "ALWAYS use this exact structure" vs flexible "sensible
  default") and *input/output example pairs* for style-sensitive output.
- *Conditional workflow*: explicit decision points routing to sub-workflows.
- Avoid: time-sensitive info (use an "old patterns" collapsible), inconsistent
  terminology, offering many library options (give one default + escape hatch),
  Windows paths.

**Scripts**
- **Solve, don't defer**: scripts handle their own error cases instead of
  failing back to Claude.
- **No voodoo constants** (Ousterhout): every timeout/retry justified in a
  comment — "if you don't know the right value, how will Claude?"
- State intent explicitly: "*Run* analyze_form.py" (execute) vs "*See*
  analyze_form.py for the algorithm" (read).
- **Plan-validate-execute** for batch/destructive work: emit a machine-checkable
  plan file (`changes.json`), validate it with a script, only then execute;
  verbose validator errors ("Field 'x' not found. Available fields: ...").
- Use vision when inputs render as images (PDF→PNG then analyze layout).
- Declare dependencies explicitly; note claude.ai can pip/npm-install but the
  API code-execution sandbox has **no network**.
- MCP tools referenced from skills must use fully-qualified `Server:tool` names.

**Evaluation & iteration**
- **Evaluations before documentation**: run baseline without the skill on
  representative tasks, log concrete failures, write ≥3 eval scenarios
  (query + files + expected_behavior rubric), write the *minimal* skill that
  passes, iterate.
- **Claude A / Claude B loop**: one Claude instance co-authors and refines the
  skill; a fresh instance (B) uses it on real tasks; observed failures of B go
  back to A. Models understand the format natively — no meta-prompt needed.
- Observe navigation: unexpected read order, missed links, over-read files
  (promote to SKILL.md), never-read files (delete or re-signal).

**Ship checklist** (abridged): specific description with triggers; body <500
lines; refs one level deep; consistent terms; scripts solve-don't-defer; no
magic numbers; ≥3 evals; tested on all target models.

### 2.3 skill-creator (Anthropic's own meta-skill, anthropics/skills repo)

Five-stage loop: capture intent → interview & research → write SKILL.md →
test & evaluate → iterate. Distinctive principles beyond the docs:
- **Generalize, don't overfit**: if a fix only patches one failing test prompt,
  rewrite with a different metaphor instead.
- **Lean prompting**: delete instructions that make the model waste effort.
- **Theory of mind**: explain *why* a rule exists rather than bare imperatives —
  understanding transfers further than rote compliance.
- **Bundled repetition**: when test runs independently re-derive the same helper
  code, factor it into `scripts/`.
- Ships a real eval harness: parallel with-skill vs baseline runs, scripted
  assertions, benchmark aggregation (mean ± sd deltas incl. tokens/duration),
  blind A/B comparator agents, and a skill-packaging script.

### 2.4 Claude Code implementation specifics (code.claude.com/docs)

- **Locations & precedence**: enterprise (managed) → personal
  (`~/.claude/skills/`) → project (`.claude/skills/`, discovered up to repo
  root **and** in nested subdirectories for monorepos); plugins namespaced
  `plugin:skill`; symlinks followed; live file-watching (no restart needed).
  Slash commands were merged into skills (`.claude/commands/*.md` still works).
- **Frontmatter extensions beyond the standard**:
  - `disable-model-invocation: true` — user-only trigger (deploy/commit-style
    side-effectful workflows); description stays *out* of context.
  - `user-invocable: false` — model-only background knowledge, hidden from `/` menu.
  - `allowed-tools` / `disallowed-tools` — per-turn permission grant/removal.
  - `context: fork` + `agent:` + `background:` — run the skill in a subagent.
  - `arguments` / `argument-hint` with `$ARGUMENTS`, `$0..$N`, named `$var`
    substitution.
  - `` !`command` `` **dynamic context injection** — shell commands run before
    the model sees the content, output inlined (e.g. `!`git diff HEAD``).
  - `${CLAUDE_SKILL_DIR}` expansion so bundled scripts can be pre-permitted.
- **Lifecycle**: rendered skill content persists in context for the session;
  identical re-invocations dedupe to a short note; `allowed-tools` grants clear
  each user turn. Project skills' tool grants activate only after workspace
  trust is accepted.

---

## 3. OpenAI Codex (primary source: developers.openai.com → learn.chatgpt.com/docs/build-skills)

Adopted the same SKILL.md format (Dec 2025). Implementation specifics:

- **Discovery hierarchy** (highest→lowest): `.agents/skills` in CWD → parent →
  repo root → `~/.agents/skills` → `/etc/codex/skills` → built-in system
  skills. Symlinks followed; changes auto-detected.
- **Invocation**: explicit `$skill` (Codex/IDE) or `@skill` (ChatGPT); implicit
  matching of prompts against descriptions. Activation rule (per Jesse
  Vincent's read of the system prompt): *"If the user names a skill OR the task
  clearly matches a skill's description, you must use that skill for that
  turn."* Discovery is done with a system prompt + a "Discovery" meta-skill +
  the ordinary file-read tool — no bespoke skill tools.
- **Context budget**: catalog capped at **2% of the context window** (or 8,000
  chars if unknown).
- **Vendor extension `agents/openai.yaml`** (optional, UI/deps metadata):
  `interface` (display name, icons, brand color, default prompt), `policy`
  (`allow_implicit_invocation: false`), `dependencies.tools` (including MCP
  servers with transport+URL). Per-skill disable via `~/.codex/config.toml`.
- **Authoring guidance**: one job per skill; **prefer plain instructions over
  scripts unless you need determinism or external tooling**; imperative steps
  with explicit inputs/outputs; front-load trigger words in the description and
  test it against realistic prompts; package as a plugin for distribution.

---

## 4. Community methodology (GitHub)

### 4.1 Superpowers / `writing-skills` (obra, Jesse Vincent) — the de-facto community doctrine

A skills *framework* + software-development methodology (~100+ skills:
test-driven-development, systematic-debugging, brainstorming, writing-plans,
subagent-driven-development, ...). Its meta-skill `writing-skills` is the most
rigorous public treatment of skill authoring:

- **TDD for documentation — the Iron Law**: *"If you didn't watch an agent fail
  without the skill, you don't know if the skill teaches the right thing."* No
  skill (or edit) ships without a failing baseline first.
  - RED: ≥3 pressure scenarios (time pressure, sunk cost, exhaustion) run
    *without* the skill; record verbatim rationalizations.
  - GREEN: minimal skill addressing exactly those rationalizations; re-run.
  - REFACTOR: close newly-discovered loopholes; re-test until none remain.
- **Skill-type taxonomy with matched testing**:
  | Type | Example | Test | Pass criterion |
  |---|---|---|---|
  | Discipline-enforcing | TDD, verify-before-done | max-pressure scenarios | compliance under stress |
  | Technique | condition-based-waiting | application + variation | correct transfer to new cases |
  | Pattern | reducing-complexity | recognition + counter-example | knows when *not* to apply |
  | Reference | APIs, commands | retrieval + gap coverage | finds & applies correct info |
- **Description = triggering conditions ONLY** — never summarize the workflow,
  because *"an agent may follow the description instead of reading the full
  skill."* Format: "Use when …" + symptoms/error strings/tool names.
  (Note: stricter than Anthropic's what+when guidance — see §5.)
- **Tighter token budgets than the spec**: frequently-loaded skills <200 words;
  others <500 words; getting-started workflows <150 words each.
- **Form matching**: pressure-violations need prohibitions + rationalization
  table + red-flags list; wrong-shaped output needs a positive recipe (not a
  prohibition list); omissions need a REQUIRED-fields template; conditional
  behavior needs observable predicates. Prohibition-based fixes *backfire* on
  shaping problems.
- **Rationalization bulletproofing**: forbid specific workarounds explicitly
  ("Delete means delete — don't keep as 'reference', don't 'adapt' while
  testing"); early principle: *"Violating the letter of the rules is violating
  the spirit."*
- **Anti-patterns**: narrative one-off examples; multi-language dilution (one
  excellent example beats five mediocre ones); code inside flowcharts; generic
  file names; untested "this seems clear" edits.
- **When NOT to write a skill**: one-off solutions; things already documented
  upstream; project conventions (belongs in instructions files/CLAUDE.md);
  mechanical constraints better enforced by validation.
- Tested with a dedicated eval harness (superpowers-evals "drill") across
  Claude Code, Cursor, Gemini, Copilot.

### 4.2 Marketplaces & directories

- **SkillsLLM (skillsllm.com)**: ~3,989 open-source skills, 10 categories
  (AI agents 3,131; MCP servers 539; CLI tools 169; ...), aggregate ~9.4M
  GitHub stars; "security-vetted" listings + a Security Checker tool; covers
  Claude Code, Codex CLI, ChatGPT, Cursor, OpenCode. (Aggregator — treat
  counts/vetting claims as self-reported.)
- **VoltAgent/awesome-agent-skills**: ~1,500 curated skills explicitly from
  official dev teams + community: Anthropic, Google (Gemini API, Workspace
  CLI), **Microsoft (133 skills for Azure/AI Foundry)**, Vercel, Cloudflare,
  Netlify, OpenAI, Stripe, Figma, Sentry, MongoDB, Hugging Face, **Trail of
  Bits (security audit skills)**; links via officialskills.sh.
- Other curated lists: karanb192/awesome-claude-skills (50+ verified),
  travisvn/awesome-claude-skills, Prat011/awesome-llm-skills (works across
  Claude Code / Codex / Gemini CLI), kevinslin/skills, llmskills.directory.
- **Adoption**: standard opened 18 Dec 2025; by Mar 2026, 16+ tools support it
  (Claude Code/claude.ai, Codex, Cursor, Gemini CLI, GitHub Copilot, VS Code,
  JetBrains Junie, Goose, OpenCode, OpenHands, Amp, Antigravity, Letta, ...)
  — secondary-source count, direction is unambiguous.

### 4.3 Simon Willison (expert blog, not peer-reviewed)

"Claude Skills are awesome, maybe a bigger deal than MCP" (16 Oct 2025):
skills cost ~dozens of tokens each at startup vs MCP servers' tens of
thousands; they piggyback on the LLM's native filesystem/CLI competence instead
of a protocol; near-zero implementation barrier → predicts a "Cambrian
explosion" (borne out by §4.2). Caveat he stresses: the whole model rests on a
**safe sandboxed execution environment** — "the word *safe* is doing a lot of
work" (prompt injection, malicious skills).

---

## 5. Convergence and disagreements

**Everyone agrees on:**
1. Folder + SKILL.md + frontmatter; description is the discovery API.
2. Three-tier progressive disclosure with a lean tier-1 catalog.
3. Concise bodies; split into on-demand reference files; refs one level deep.
4. Scripts for deterministic/fragile steps; only script *output* enters context.
5. Iterate from observed agent behavior (evals/baselines), not from imagination.
6. Trust/security gating: skills are code execution; audit third-party skills;
   project-level skills require workspace trust.

**Real disagreements (design tensions):**

| Question | Anthropic | OpenAI Codex | Superpowers (community) |
|---|---|---|---|
| Description content | what + when, 3rd person, keywords | front-load trigger words, scope + boundaries | **triggers only** — a workflow summary gets executed *instead of* the skill body |
| Scripts vs prose | prefer scripts for deterministic ops | **prefer instructions**; scripts only when determinism/external tooling required | scripts/tools only for heavy reference or reusable tools |
| Body budget | <5k tokens / <500 lines | (2% catalog cap; no body number published) | **<500 words**, <200 if frequently loaded |
| Testing bar | ≥3 evals + multi-model testing | test description vs realistic prompts | mandatory RED-GREEN-REFACTOR incl. pressure scenarios |
| Who triggers | model by default; per-skill opt-outs both directions (`disable-model-invocation`, `user-invocable: false`) | explicit `$skill` + implicit matching; per-skill `allow_implicit_invocation` | auto-trigger is the point ("agent checks for relevant skills before any task") |

**Interpretation**: the disagreements track *skill type*. Reference-style skills
(Anthropic's document skills) tolerate longer bodies and benefit from bundled
scripts; discipline-style skills (Superpowers' TDD) need tiny, trigger-pure,
pressure-tested prose. The Superpowers taxonomy (§4.1) is the cleanest way to
decide which regime applies.

---

## 6. Implications for this project (ARIS / office-auto / ToxAgent)

1. Our ARIS SKILL.md corpus already follows the standard shape; the two highest
   -leverage upgrades from this survey are (a) **description hygiene** — audit
   descriptions to be trigger-rich and workflow-free, (b) **baseline-first
   testing** of any new skill (run the task without the skill, log the failure,
   then write the minimal fix).
2. For deterministic steps in ToxAgent SOPs (unit conversion, GHS
   classification, QA/QC), the Anthropic script doctrine applies directly:
   solve-don't-defer scripts, plan-validate-execute with a machine-checkable
   intermediate file, verbose validator errors.
3. Adopt the **degrees-of-freedom** rubric explicitly when writing SOP skills:
   narrow-bridge steps get exact commands; open-field steps get heuristics.
4. Claude Code extensions worth using here: `disable-model-invocation` for
   side-effectful workflows, `context: fork` for noisy multi-step skills,
   `` !`command` `` dynamic injection for skills that need fresh state (git
   diff, experiment logs).

---

## 7. Sources

**Primary (vendor/standard):**
- https://agentskills.io/specification.md — Agent Skills spec
- https://agentskills.io/integrate-skills.md — host integration guide
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- https://code.claude.com/docs/en/skills — Claude Code implementation
- https://github.com/anthropics/skills (incl. `skill-creator`, document skills)
- https://developers.openai.com/codex/skills (→ learn.chatgpt.com/docs/build-skills)
- https://github.com/openai/codex/blob/main/docs/skills.md
- https://github.com/agentskills/agentskills — spec repo + `skills-ref` validator

**Community (expert, not peer-reviewed):**
- https://simonwillison.net/2025/Oct/16/claude-skills/
- https://github.com/obra/superpowers (esp. `skills/writing-skills/SKILL.md`)
- https://blog.fsck.com/2025/12/19/codex-skills/ — Jesse Vincent on Codex skills

**Aggregators/directories (self-reported stats):**
- https://skillsllm.com/ · https://github.com/VoltAgent/awesome-agent-skills ·
  https://github.com/karanb192/awesome-claude-skills ·
  https://github.com/travisvn/awesome-claude-skills ·
  https://github.com/Prat011/awesome-llm-skills · https://www.llmskills.directory/
```

---

End of artifact. Please begin your review.
