# Cross-model review request — D7 agents pass, sections not yet reviewed, + one live architecture decision

## Your role

You are an external adversarial technical reviewer. You are NOT the author. Find errors,
unsupported claims, internal contradictions and wrong advice. Do not praise.

## What has already been reviewed, so you can skip it

An earlier cross-model round (Gemini) already reviewed the design guide and the report's
TL;DR + measurement sections (4.2, 4.8, 5). Seventeen findings, thirteen applied. **Those parts
are NOT in this document.** What follows is everything that reviewer never saw:

- Part A: report sections 1, 2, 3, 5.1, 6, 7, 8, 9, 10 — the vendor-mechanics and doctrine half
- Part B: a live engineering decision I have just made and want challenged

## What to judge

**On Part A:**
1. **Factual correctness of the vendor mechanics.** Sections 1, 2 and 6 assert specific
   behaviour of Claude Code, the OpenAI Agents SDK, Google ADK, Microsoft Agent Framework and
   opencode. If any mechanism is misstated, say what the correct behaviour is.
2. **The doctrine arc in section 3.** Is the "two rival camps converged on single-writer"
   synthesis a fair reading of those three posts, or am I forcing a tidy story onto a messier
   disagreement? This is the claim I would most like broken.
3. **Section 7's prompt-size argument.** It rests on reverse-engineered system prompts of
   unverified provenance. Is the caveat sufficient, or should the section be cut?
4. **Section 9's honesty.** Is the list of gaps complete, or is there a limitation I have
   failed to notice? In particular: is "no A/B measurement of agent-definition efficacy
   exists" correctly scoped as "not found" rather than "does not exist"?
5. Anything overstated, and anything that would embarrass me if a vendor engineer read it.

**On Part B:** is the single-agent decision correct, and is the reasoning sound? Argue the
other side properly if there is one.

## Hard constraint on your answer

**Do not invent citations.** If you assert a counter-fact — a documented behaviour, a version
number, an author, a date, a URL, a benchmark figure — either mark it `VERIFY:` so I check it
against a primary source, or say you cannot verify it. In the previous round the reviewer
fabricated a counter-claim (that `fable` is not a valid model alias; the docs list it twice)
and also fabricated its own model identity. I check every factual counter-claim. A fabricated
correction is worse than no finding.

Rank findings CRITICAL / MAJOR / MINOR. For each: what is wrong, why it matters, the concrete
fix. State your model name in a `Reviewed by:` line.

## Context

- All vendor documentation was fetched 2026-07-30 from code.claude.com/docs as markdown, and
  framework claims were read from cloned first-party source, not from blog summaries.
- Corpus figures quoted in these sections come from a first-hand measurement of 2,118
  deduplicated agent definitions across 42 repositories.
- Environment: Claude Code v2.1.x. No GPU on this machine.

---

# PART A — report sections not yet reviewed, complete and verbatim
## /home/minhquang/research/agentic-ai/research-reports/agents-industry-report.md

## 1. The vendor surface: one product, four primitives `[VENDOR]`

Read directly from `code.claude.com/docs` on 2026-07-30. The doc that matters most is
`/docs/en/agents.md`, which exists only to disambiguate the four:

> "[Subagents], [agent view], [agent teams], and [dynamic workflows] each parallelize work
> in a different way. The right one depends on whether you want to stay in each conversation
> yourself, hand tasks off and check back later, or have Claude coordinate a group of
> workers for you."

The `/docs/en/workflows.md` comparison table is the sharpest framing published by any
vendor, because it asks the *right* question — not "how many agents" but **who decides what
runs next**:

| | Subagents | Skills | Agent teams | Workflows |
|---|---|---|---|---|
| What it is | A worker Claude spawns | Instructions Claude follows | A lead agent supervising peer sessions | A script the runtime executes |
| **Who decides what runs next** | Claude, turn by turn | Claude, following the prompt | The lead agent, turn by turn | **The script** |
| Where intermediate results live | Claude's context window | Claude's context window | A shared task list | **Script variables** |
| What's repeatable | The worker definition | The instructions | The team definition | **The orchestration itself** |
| Scale | A few per turn | Same | A handful of peers | **Dozens to hundreds per run** |

*(Verbatim from `/docs/en/workflows.md`, "When to use a workflow".)*

### 1.1 The numbers, which are the actually useful part

Community writing about agents is almost entirely qualitative. The vendor documentation is
not. Every one of these is a hard constraint you can design against:

| Constraint | Value | Source |
|---|---|---|
| Subagents per session | **200** default (`CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION`, no upper bound, cannot be disabled) | sub-agents.md |
| Concurrent subagents | **20** default (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`); ultracode sessions exempt | sub-agents.md |
| Nesting depth | **3** layers below main (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); was 5, then 1, now 3 | sub-agents.md |
| Recommended team size | **3–5 teammates**, **5–6 tasks each**; "Three focused teammates often outperform five scattered ones" | agent-teams.md |
| Workflow concurrency | **16** agents, fewer on low-core machines | workflows.md |
| Workflow total | **1,000** agents per run | workflows.md |
| Workflow warning threshold | **>25 agents** or **>1.5M projected tokens** | workflows.md |
| Workflow size guideline | `small` <5, `medium` <15 (default), `large` <50 | workflows.md |

The depth-limit history is worth noting on its own: **5 → 1 → 3 within about half a dozen
patch versions.** Any design doctrine that assumes deep agent trees is building on a number
the vendor itself has changed twice.

### 1.2 Context isolation is total, and stated as such

The Agent SDK doc is unusually explicit, and this single sentence invalidates most
"orchestration" prose in the wild corpus:

> "A subagent's context window starts fresh, with no parent conversation, but isn't empty.
> **The only content you pass from parent to subagent is the Agent tool's prompt string**,
> so include any file paths, error messages, or decisions the subagent needs directly in
> that prompt."

What *does* load: the agent's own prompt plus environment details, the delegation message,
the full CLAUDE.md hierarchy, a git-status snapshot, any preloaded `skills`, and a sibling
roster (only when `SendMessage` is in its tools). What never loads: conversation history,
output style, the main conversation's auto memory. A subagent's context window is sized by
**its own** model, not the parent's — so delegating to Haiku hands the work a smaller window.

The two built-in research agents, `Explore` and `Plan`, are **the only** subagents that skip
CLAUDE.md and git status, and there is "no frontmatter field or per-agent setting to change
which agents skip them."

### 1.3 The tool surface is filtered twice, and the default is the restrictive path

This is the least-known and most consequential mechanic in the whole format:

- **Filter 1, applied to every subagent, even if you list the tool:** `AskUserQuestion`,
  `EndConversation`, `EnterPlanMode`, `ScheduleWakeup`, `TaskOutput`, `WaitForMcpServers`,
  `Workflow`; `ExitPlanMode` unless `permissionMode: plan`; `Agent` at the depth limit.
- **Filter 2, applied to *background* subagents — which since v2.1.198 is the default:** the
  subagent keeps every MCP tool but only these 19 built-ins: `Read`, `Grep`, `Glob`, `Bash`,
  `PowerShell`, `Edit`, `Write`, `NotebookEdit`, `WebFetch`, `WebSearch`, `TodoWrite`,
  `Skill`, `ToolSearch`, `EnterWorktree`, `ExitWorktree`, `Monitor`, `TaskStop`,
  `SendMessage`, `Artifact`.

The doc's own summary of the consequence: *"the same definition can resolve to different
tools in the foreground and the background."* The removal is silent unless it empties the
list.

### 1.4 Agent teams: what "experimental" actually costs you

Off by default (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). The published limitations are the
design constraints that matter more than the feature list: no session resumption for
in-process teammates; task status can lag and block dependents; **no nested teams**; lead is
fixed for the session's lifetime; permissions set at spawn from the lead; **no worktree
isolation between teammates**, so "two teammates editing the same file leads to overwrites
— break the work so each teammate owns a different set of files."

And the reuse trap, quoted because no community collection mentions it:

> "The teammate honors that definition's `tools` allowlist and `model`, and the definition's
> body is **appended** to the teammate's system prompt as additional instructions rather
> than replacing it." … "The `skills` and `mcpServers` frontmatter fields in a subagent
> definition **are not applied** when that definition runs as a teammate."

### 1.5 Dynamic workflows are the first vendor mechanism for cross-checking agents

The reason this primitive matters to research quality, not just scale:

> "Moving the plan into code also lets a workflow apply a repeatable quality pattern, not
> just run more agents: it can have independent agents **adversarially review each other's
> findings before they're reported**, or draft a plan from several angles and weigh them
> against each other."

The bundled `/deep-research` workflow "fans out web searches … cross-checks the sources it
finds, **votes on each claim**, and returns a cited report with claims that didn't survive
cross-checking filtered out," and as of v2.1.196 reports unverifiable claims as *unverified*
rather than refuted. That is a verification mechanism expressed in code — the thing D1 found
missing from nearly every LLM-era pattern. The script API is small: `agent(prompt, opts)`
spawns one, `pipeline(list, fn)` runs one per item, plain JS with top-level `await`, no
filesystem or shell access from the script itself.

---

## 2. Cross-vendor convergence: everyone shipped the same two delegation semantics `[VENDOR]`

Read from first-party source code, not documentation summaries.

**OpenAI Agents SDK** — `src/agents/agent.py`, `as_tool()` docstring, verbatim:

> "This is different from handoffs in two ways:
> 1. In handoffs, the new agent receives the conversation history. In this tool, the new
>    agent receives generated input.
> 2. In handoffs, the new agent takes over the conversation. In this tool, the new agent is
>    called as a tool, and the conversation is continued by the original agent."

**Claude Code** ships exactly this pair under different names: a subagent receives a
generated prompt string and returns a result to the caller (= agent-as-tool); a *fork*
(`/subtask`) inherits the parent conversation (= handoff-shaped), and is the only subagent
shape that escapes both tool filters.

**Google ADK** encodes the same axis declaratively — `include_contents: 'default' | 'none'`
controls whether history reaches the sub-agent, and `disallow_transfer_to_parent` /
`disallow_transfer_to_peers` control the transfer graph edge by edge. ADK also ships the
loop shapes as *classes* rather than prompts: `LlmAgent`, `SequentialAgent`,
`ParallelAgent`, `LoopAgent`, `RemoteA2aAgent`, `LangGraphAgent`, `ManagedAgent`.

**Microsoft Agent Framework** ships five named orchestrations as code in
`python/packages/orchestrations`: `_sequential`, `_concurrent`, `_group_chat`, `_handoff`,
`_magentic` — the last with a real `MagenticProgressLedger` and `MagenticPlanReviewRequest`,
i.e. the ledger is a data structure, not an instruction. Its package list
(`a2a`, `ag-ui`, `anthropic`, `claude`, `bedrock`, `gemini`, `copilotstudio`, `declarative`,
`durabletask`) is itself the finding: the framework layer has become vendor-neutral.

**opencode** is the most interesting divergence, because it went further than Anthropic on
scoping and *deprecated the allowlist*:

> "`tools` is **deprecated**. Prefer the agent's `permission` field for new configs, updates
> and more fine-grained control."

Its `permission` map takes `allow | ask | deny` per capability group, and `permission.task`
takes **glob patterns with last-match-wins** to control which subagents an agent may spawn —
plus the detail that makes it a real mechanism: *"When set to `deny`, the subagent is removed
from the Task tool description entirely, so the model won't attempt to invoke it."*
Claude Code's equivalent (`Agent(worker, researcher)`) applies **only** to an agent running
as the main thread; inside a subagent definition "any type list inside the parentheses is
ignored."

**LangChain deepagents** confirms the convergence from the other end. It calls itself "the
batteries-included agent harness" and its bundled feature list is, almost item for item, the
Claude Code feature set: sub-agents with isolated context, filesystem, context management
(summarize + offload to disk), shell, persistent memory, human-in-the-loop, skills, MCP
tools. Its stated architecture is three layers — LangGraph (runtime: state, checkpoints,
interrupts) → LangChain `create_agent` (model + tools + middleware loop) → deepagents
(opinionated defaults) — and everything the harness adds is implemented as **middleware**
around the loop, not as prompt text.

**Terminology note `[FIELD]`:** the word the industry settled on for this layer is
**harness**. Among repos surfaced by the GitHub search for "agent harness": deepagents
(27.0k★) "the batteries-included agent harness", `affaan-m/ECC` (235.9k★) "the agent harness
performance optimization system", `ruvnet/ruflo` (66.5k★) "the leading agent meta-harness",
`Hmbown/CodeWhale` (40.2k★) "community-driven agent harness", `xai-org/grok-build` (23.5k★)
"coding agent harness and TUI", `shareAI-lab/learn-claude-code` (72.7k★) "a nano claude
code–like 「agent harness」". Star counts are GitHub search values as returned on 2026-07-30
and are not independently verified.

---

## 3. The doctrine arc, and where it landed `[FIELD]`

This is the one part of the field where the argument actually progressed, so the chronology
is the content.

**2025-06-12 — Cognition, Walden Yan, "Don't Build Multi-Agents."** Two principles, verbatim:
(1) "Share context, and share full agent traces, not just individual messages";
(2) "Actions carry implicit decisions, and conflicting decisions carry bad results." The
worked example: a Flappy Bird clone split across two subagents produces a Super Mario
background and a stylistically inconsistent bird, and the coordinator cannot reconcile "these
two miscommunications." Diagnosis: "the decision-making ends up being too dispersed and
context isn't able to be shared thoroughly enough between the agents." Prescription:
single-threaded linear agent, and when it overflows, a dedicated compression model over the
history — not more agents.

**~2025-06-13 — Anthropic publishes its multi-agent research system**, arguing the opposite
case within roughly a day. `[UNVERIFIED]` on the exact interval — the "twenty-four hours
later" framing comes from secondary practitioner writing, not from either vendor.

**2026-01-23 — Anthropic, "When to use multi-agent systems (and when not to)"**
(Cara Phillips et al.). The pro-multi-agent vendor publishing the anti-pattern list is the
notable part:

- Use it for **context protection** ("when an agent's context accumulates information from
  one subtask that is irrelevant to subsequent subtasks, context pollution occurs"),
  **parallelization**, and **specialization**.
- Cost: multi-agent "typically use **3–10× more tokens** than single-agent approaches for
  equivalent tasks."
- Named failure modes: **context loss at handoffs**, the **telephone game** (compounding loss
  through sequential coordination), the **early-victory problem** (verifier agents passing
  work that wasn't thoroughly tested), and **problem-centric decomposition** (splitting by
  task type instead of by context boundary).
- And the sentence that concedes the other side's case: teams found that "improved prompting
  on a **single agent** achieved equivalent results" to elaborate multi-agent architectures.

**2026-04-22 — Cognition, Walden Yan, "Multi-Agents: What's Actually Working."** Ten months
on, the position is revised, not retracted: "Our original observations still hold today for
**parallel-writer swarms**." What now works is "setups where multiple agents contribute
intelligence to a task while **writes stay single-threaded**" — concretely, a "clean-context
reviewer catches bugs the coder can't see." What still doesn't: parallel-writer swarms and
"unstructured-swarm" agents negotiating with each other. Supporting figures, vendor-reported:
Devin Review catches "an average of 2 bugs per PR, of which roughly 58% are severe."

### 3.1 The synthesis: the two camps converged on one rule, and the harness encodes it

Neither post says this in one line, so state it plainly:

> **Fan out over reading and judging. Keep writing on one thread.**

The rule is not just rhetorical agreement — it is visible in the *mechanisms* three
independent vendors shipped:

- Claude Code subagents return a **summary** to the caller; the caller writes.
- Agent teams have **no worktree isolation**, and the doc's remedy is to partition file
  ownership — i.e. enforce single-writer-per-file by hand.
- Dynamic workflows have **no filesystem or shell access from the script itself**: "Agents
  read, write, and run commands. The script coordinates the agents."
- Claude Code's built-in `Explore` and `Plan` agents are **read-only, Write and Edit denied**
  — the two agents the vendor ships by default are exactly the read-side fan-out.
- opencode's built-ins split the same way: `plan`, `explore`, `scout`, `general`,
  `compaction`, `title`, `summary` are read/derive roles; `build` is the writer.

That convergence — two rival doctrines and five shipped primitives pointing at the same
rule — is the strongest design result in this pass. It is the one thing here I would build
on without further verification.

---

---

### 5.1 What *is* converging: distribution, not schema

The high-star collections have become **multi-harness plugin marketplaces**. Measured by
manifest files present in the clone:

| Repository | Harness targets shipped |
|---|---|
| `affaan-m/ECC` | `.claude/` + `.claude-plugin/marketplace.json`, `.cursor-plugin/`, `.gemini/`, `.opencode/`, `.codex/`, `AGENTS.md`, `CLAUDE.md` — **8** |
| `wshobson/agents` | `.claude-plugin/marketplace.json`, `.cursor-plugin/plugin.json` + `marketplace.json`, `gemini-extension.json` + `.gemini/settings.json`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` — **7** |
| `code-yeongyu/oh-my-openagent` | claude, cursor, opencode, codex, `AGENTS.md`, `CLAUDE.md` — **6** |
| `microsoft/skills` | claude + claude-marketplace + opencode |
| `github/awesome-copilot` | `agents/*.agent.md`, `skills/`, `hooks/`, `plugins/`, `workflows/`, `instructions/`, plus `.claude` and `AGENTS.md` |

This is D4's "Skills became a cross-vendor distribution channel" finding recurring for
agents, one release cycle later — and it explains the schema chaos. Authors are optimising
for *installability across four harnesses*, which no single vendor's schema describes.

`AGENTS.md` is present in **21 of 42** cloned repos. The sample is agent-topic repos sorted
by stars, so that number is an upper bound on ecosystem-wide adoption, not an estimate of it.
The spec repo (`agentsmd/agents.md`, 23.3k★) is a Next.js site plus a one-page format
description: sections are conventional (Dev environment tips / Testing instructions / PR
instructions), with **no schema, no required fields, and no validation** — which is the
reason it spread, and the reason it carries no guarantees.

`github/awesome-copilot`'s layout records a quiet but telling migration: there is no
`chatmodes/` directory any more. The 234 files are `agents/*.agent.md`. The Copilot
ecosystem renamed its custom-agent concept to match everyone else's.

---

## 6. One file, three semantics `[VENDOR]` + `[CORPUS]`

A single agent markdown file can be executed in three modes, and the vendor documents a
different contract for each:

| | As a subagent (default) | As main session (`--agent`) | As an agent-team teammate |
|---|---|---|---|
| Body | **is** the system prompt | **replaces** the Claude Code system prompt entirely | **appended** to the teammate prompt |
| Conversation history | never crosses — "the only content you pass from parent to subagent is the Agent tool's prompt string" | full session | never crosses; receives the lead's spawn prompt |
| CLAUDE.md + git status | **loaded by the harness** (not passed by the parent); only built-in `Explore`/`Plan` skip them | loaded | loaded |
| `AskUserQuestion` | **removed** | available | available |
| Background tool filter | applies (default) | n/a | n/a; in-process teammates cannot run background subagents at all |
| `skills:` / `mcpServers:` | applied | applied | **ignored** |
| `Agent(type1, type2)` allowlist | type list **ignored** | enforced | n/a |
| `permissionMode:` | honoured (unless parent overrides) | honoured | **ignored** — inherits the lead's |
| `memory` / `isolation` / `maxTurns` / `background` | honoured | honoured | **not documented either way** |

Two further variants exist: a **plugin-provided** subagent has `permissionMode`, `mcpServers`
and `hooks` ignored (stated explicitly in the frontmatter table), and a **CLI/SDK-defined**
agent passed through `--agents` JSON takes the same field set but supplies its system prompt
as a `prompt` key instead of a markdown body.

Not one definition in the 2,118 declares which mode it was written for. The 5.0% that ask the
user questions (§4.8b) and the 22.9% that describe inter-agent coordination (§4.8a) are both
symptoms of the same thing: **authors write for a mental model of "an AI assistant," not for
one of the three execution contracts the harness actually offers.**

---

## 7. Prompt size: specialists are small, harnesses are large `[EXTRACTED]` + `[CORPUS]`

`x1xhlol/system-prompts-and-models-of-ai-tools` (142.4k★) collects system prompts extracted
from 33 shipped agent products. **Provenance caveat: these are reverse-engineered artefacts,
not vendor publications.** They are used here only for size structure, and no doctrinal claim
rests on them.

74 prompt files across 31 vendors, same 4-chars/token ruler:

| | est. tokens | lines |
|---|---:|---:|
| p25 | 2,396 | — |
| **median** | **4,470** | **223** |
| p75 | 8,678 | — |
| max | 29,999 | 1,581 |

Largest: `Claude Fable 5` 30.0k tok · `Claude Sonnet 4.6` 24.7k · `Claude Code 2.0` 14.3k
(1,151 lines) · `Cline` 11.8k · `v0` 11.5k · `RooCode` 11.0k · `Cursor Agent 2.0` 9.7k.

Against the community corpus (median 1,477 tok / 154 lines), the production median is **3.0×**
and the top of the distribution is **10–20×**. The design rule this supports is not "prompts
should be long" — it is that **the two roles have different budgets**: a primary harness
agent carries the whole operating manual (tool semantics, safety, output contract, edge
cases), while a delegated specialist carries only what its one task needs, because the
harness's manual does not reach it (§1.2). A 400-line specialist is usually a primary-agent
prompt written in the wrong slot.

---

## 8. Security posture `[SEC]` + `[VENDOR]`

**The vendor now treats subagent output as untrusted input.** Since v2.1.210, Claude Code
scans every subagent's final report before the parent reads it, because "a subagent may have
read files, web pages, or command output you never reviewed, and text from those sources can
carry instructions aimed at the main conversation." Two visible effects: a backslash inserted
into text imitating harness output (`<system-reminder>`, `Human:`, `Assistant:`), and a
marker line prepended when a report imitates such a tag or mentions `bypassPermissions` /
`--dangerously-skip-permissions`. The doc is explicit about the limits: *"The scan doesn't
judge whether content is malicious… It isn't a substitute for restricting what a subagent can
reach."* **The delegation boundary is now an explicit trust boundary in the product.**

Agent teams add a matching rule at the peer boundary: a message arriving over `SendMessage`
"is told it came from another Claude session, not from you. A teammate cannot approve a
permission prompt or supply consent on your behalf, and a teammate that was denied an action
cannot relay it to another teammate to bypass the check." Auto mode "treats an approval claim
relayed from another agent as untrusted input." That is a confused-deputy defence, shipped.

**OWASP's Top 10 for Agentic Applications 2026** (announced at Black Hat Europe 2025) names
the multi-agent-specific classes: goal hijack rather than plain prompt injection, spoofed
identities and replayed/tampered inter-agent messages, compromised agents acting harmfully
while appearing legitimate by exploiting workflow trust, memory poisoning that persists
across sessions, and agentic tool extraction (multi-turn recon to recover full tool schemas).

**Where the corpus stands against this.** Nothing in it engages: `permissionMode` 0.0%,
`hooks` 0.0%, `mcpServers` 0.0%, `disallowedTools` 1.0%, while 43.4% inherit every available
tool and 63.9% of restricting agents grant `Bash`. The one collection in the corpus that
tries to build a safety gate — the pentest agents' "ask the user to declare the authorized
scope" — used prose, and prose is exactly what filter 1 disables (§4.8b). The available
mechanism for that gate is a `PreToolUse` hook in the agent's own frontmatter, which the
vendor documents with a worked example and which **zero** files in the corpus use.

---

## 9. What is *not* established — the honest gaps

1. **No A/B measurement of agent-definition efficacy was found.** For Skills, D6 could lean
   on SkillsBench (7,308 trajectories, compact-vs-comprehensive at +18.9pp vs +5.7pp).
   For agent definitions the equivalent does not appear to exist: my searches surfaced only
   model/harness leaderboards, not "same task, with and without this custom agent." Treat
   `[UNVERIFIED]`: absence of evidence found, not evidence of absence. **Consequence: every
   stylistic prescription about writing agent bodies — including the ones in this report's
   companion guide — is at best a mechanism-derived argument, not a measured result.**
2. **The 3–10× token figure is a vendor estimate** with no published method or workload.
3. **Whether Claude Code tolerates the invalid YAML in §4.8c is untested here.** I verified
   spec-YAML rejection and registry-toolchain rejection, not harness behaviour.
4. **Star counts are search-API values from a single day**, unverified against any second
   source, and several of the largest repos in the sample are recent and fast-moving.
5. **Sampling bias.** The corpus is "what the GitHub search API ranks highest for ten
   agent-related phrasings," which over-represents English-language, Claude-Code-targeted,
   marketing-forward collections. The single largest non-English collection
   (`agency-agents-zh`, 269 agents) proved structurally *more* varied than the English
   templated ones, which suggests the bias is real and worth a dedicated pass.

6. **File-weighted, not author-weighted.** SHA dedup removes byte-identical copies only, so
   template families survive intact and every corpus-wide percentage is a rate among *files*.
   Where a headline number is dominated by one family the report now says so — 99% of the
   dated model pins are one collection (§4.4); 97% of the coordination sections are three
   (§4.8a); 52% of the invalid-YAML files are one (§4.8c); 47% of the non-spec-field files are
   one (`agency-agents-zh`). An author-weighted corpus would need a near-duplicate clustering
   step this pass does not have, and would be the single highest-value methodological
   improvement for a follow-up.

7. **Static analysis only.** Every corpus finding describes what authors *wrote*. None of it
   observes a running agent. Statements about what the harness then does with those files come
   from the documentation (§1), not from execution traces — and the one place that distinction
   bites hardest is flagged in §4.8c.
6. **Agent view and routines were not investigated** beyond the comparison table; the
   background-session surface deserves its own pass.

---

## 10. Bottom line

The agent layer in mid-2026 looks exactly like the skills layer did in D4, one turn of the
crank later:

- **The vendors shipped mechanisms.** Four coordination primitives with real limits, a
  16-field configuration surface, two tool filters, hook gates, permission modes, memory
  scopes, worktree isolation, a script runtime with adversarial cross-checking, and an
  explicit trust boundary on delegated output.
- **The community shipped personas.** 2,118 definitions using 3.3 fields each, 43.4%
  unrestricted, three of the largest collections describing coordination their files cannot
  perform, 0% using any of the four per-agent governance fields, 10.7% naming tools that no
  longer exist, and a 138-file collection that is one template with the noun swapped.
- **The gap is not knowledge, it is that the doctrine was written before the mechanisms
  existed** — and nobody re-wrote it. Every defect measured in §4 has a field or a hook that
  fixes it, shipped, documented, and unused.

The design implication is the one the two rival doctrines already agreed on, and it costs
nothing to adopt: **fan out over reading and judging, keep writing single-threaded, and spend
your configuration budget on the four governance fields nobody is using rather than on
another 300 lines of persona.**

Actionable rules derived from this pass: `AGENT_DESIGN_GUIDE.md`.

---

---

# PART B — the live decision I want challenged

## The problem

A DOCX template automation pipeline, already built and working in this repository:

```
template.docx  --[skill 1: probe]-->  TEMPLATE_CONTRACT.md (+ template.map.json)
content.md + TEMPLATE_CONTRACT.md  --[skill 2: build]-->  output.docx
                                       └─ verify: re-probe output, diff against contract
```

Measured facts about this pipeline (all verified on this machine, not assumed):

- `pandoc 3.8` writes the document; `officecli` prepares the reference-doc and repairs the
  output afterwards. This ordering is forced by measurement: officecli's FormulaParser failed
  3 of 6 real display equations (wrote one equation empty, leaked literal `\big` twice),
  pandoc rendered 6 of 6 cleanly.
- The pipeline's core is a deterministic shell script, `build_and_gate.sh`: prep (officecli) →
  build (pandoc) → repair (two pandoc OMML schema bugs) → six assertion gates, any failure =
  REJECT.
- The operator is a single opencode agent (`mode: primary`) running a **local
  Qwen3.6-27B-GGUF** through a proxy, with `permission.task: deny` — i.e. it currently cannot
  spawn any sub-agent at all. Temperature 0.1.
- The model has **no vision**, and no headless browser is installed, so visual verification is
  structurally unavailable; outputs are flagged `visual_verification: none`.
- Two skills only, whitelisted; all 63 research skills in the same workspace are denied to it.

## My decision

**Single agent. Keep `task: deny`. Do not introduce sub-agents.**

## My reasoning

1. **The single-writer rule decides it.** There is exactly one write target, `output.docx`,
   produced by one script. Parallel writers on one artifact is the failure mode the whole D7
   report converges on, and there is no second artifact to parallelise over.
2. **Anthropic's three criteria for reaching for multi-agent are not met.** *Parallelisation*:
   the pipeline is strictly sequential — every stage consumes the previous stage's output, and
   the contract file exists precisely so that stage 2 does not re-infer stage 1. *Specialisation*:
   already expressed as two skills, which run in the main context and cost nothing extra.
   *Context protection*: the only genuine instance — see 3.
3. **The one real temptation is the probe stage, and a sub-agent is the wrong fix.** Probing a
   template emits large volumes of OOXML. That is the textbook "isolate a high-volume
   operation" case for a sub-agent. But the correct fix here is the one dynamic workflows
   embody: the probe script already writes its findings to a contract file on disk, so the
   verbose output never needs to enter any model's context. Moving the plan into code beats
   moving the noise into another context window — and it costs no extra tokens, which matters
   on a local model.
4. **Determinism is the product.** The gate's value is that it runs identically every time. A
   second agent adds a judgment boundary where the design deliberately has a script.

## What would change my mind

I would revisit if either of these became true: a batch mode over many templates at once
(that is genuine parallelisation over independent artifacts, one worktree each), or a second
reviewing agent with a clean context to catch what the builder cannot see about its own output
— which is precisely the one multi-agent pattern Cognition says does work. Note the second one
is blocked today by something non-architectural: no vision on this model and no headless
browser, so a reviewer agent would have nothing to look at that the gate does not already
check mechanically.

**Challenge this.** Is single-agent right? Is my reason 3 sound, or am I rationalising? Is
there a decomposition I am not seeing? And is "what would change my mind" drawing the line in
the right place?
