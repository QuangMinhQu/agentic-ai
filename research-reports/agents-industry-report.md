# D7 — Agents: What Industry and GitHub Actually Ship

*Companion pass to D1–D6. Written 2026-07-30. Scope inherited from D4: **industry sources**
— vendor documentation, high-star GitHub repositories, framework source code, practitioner
writing, security-vendor output. Academic papers are out of scope and are named only where
an industry source forces the reference.*

*Every claim carries an evidence label and an epistemic verdict:*

| Label | Meaning |
|---|---|
| `[CORPUS]` | **First-hand measurement performed for this report** on 42 repositories cloned to this machine on 2026-07-30. Reproduction commands in Appendix B. |
| `[VENDOR]` | Primary vendor documentation or first-party source code, read directly. |
| `[FIELD]` | Practitioner / company engineering writing. |
| `[SEC]` | Security-vendor or security-body output. |
| `[EXTRACTED]` | Reverse-engineered artefacts of unverified provenance. Used for structure only, never for authority. |
| `[UNVERIFIED]` | Asserted somewhere, not confirmed against a primary source. |

---

## TL;DR — the six findings that should change how you design agents

1. **"Agent" is no longer one thing. One vendor now ships four different coordination
   primitives with different owners of the plan.** Claude Code exposes subagents (delegated
   worker inside one session), agent view (background sessions), agent teams (peer sessions
   with a shared task list, *experimental and off by default*), and dynamic workflows (a
   JavaScript script that orchestrates up to 1,000 agents per run). The vendor's own
   discriminator is not "how parallel" but **who holds the plan** — Claude turn-by-turn, a
   lead agent turn-by-turn, or a script. `[VENDOR]`

2. **The single-vs-multi-agent war ended in a specific, implementable rule: parallelize
   reading and judging; serialize writing.** Cognition's 2025 "Don't Build Multi-Agents"
   and Anthropic's pro-multi-agent position both converged, independently, on this. Yan's
   April 2026 follow-up names it: multi-agent works "where writes stay single-threaded and
   the additional agents contribute intelligence rather than actions," while
   "parallel-writer swarms" still fail. `[FIELD]`

3. **The community's agent definitions use 3.3 of the 16 configuration fields the vendor
   ships, and four fields have never been used once.** Across 2,118 unique agent
   definitions: `description` 99.9%, `name` 98.7%, `tools` 59.2%, `model` 51.7% — and
   `permissionMode`, `hooks`, `mcpServers`, `background` **0.0%**, `skills` 0.05%,
   `memory` 0.8%. Nobody scopes governance at the agent-definition layer. That does *not*
   mean these agents run ungoverned — session-level hooks, permission rules and MCP config
   are invisible in these files — but it does mean **a shared agent file cannot carry its own
   guarantees**: copy it elsewhere and whatever protected it stays behind. `[CORPUS]`

4. **Three of the largest collections ship an inter-agent coordination section in
   essentially every file, and 1.4% of those files can coordinate.** "Communication
   Protocol" is the most common H2 heading in the whole corpus (13.0%), ahead of
   "Development Workflow" (11.8%) and "Integration with Other Agents" (10.4%); 22.9% of
   definitions carry such a section, and measured per heading the mechanism rate is 1.4%
   either way. Only 0.7% of bodies mention the delegation tool and only 9.6% of
   tool-restricting agents grant it. (469 of the 484 come from three collections, so read
   23% as an upper bound on authors and the per-collection systematicity as the real
   result.) This is D1's central finding reproduced one layer up: **the industry ships
   coordination prose where the mechanism should be.** `[CORPUS]`

5. **The vendor format and the largest registry's schema have drifted so far apart that no
   file can satisfy both while using the vendor's own fields.**
   `davepoon/buildwithclaude` (3.2k★) validates submissions against a JSON Schema whose
   `additionalProperties: false` forbids all twelve optional vendor fields — including
   `model`, used by 53.8% of the Claude-targeted subset — and whose
   `tools: ^[A-Za-z, ]+$` pattern structurally cannot express an MCP tool name. It rejects
   **92.9%** of the wild corpus and **41.2% of the registry's own agent files**. Part of
   that gap is house rules a directory is entitled to (a required `category`), so §5
   separates those from the genuine incompatibilities. `[CORPUS]`

6. **The same agent file means three different things depending on how it is run, and the
   differences are undocumented in every community collection I measured.** As a subagent:
   fresh context, `AskUserQuestion` removed, background tool filter applies. As a main
   session (`--agent`): its prompt *replaces* the Claude Code system prompt. As an agent-team
   teammate: the body is *appended* rather than replacing, and `skills`/`mcpServers` are
   silently ignored. 5.0% of corpus agents instruct themselves to ask the user a question
   they cannot ask when run the default way. `[VENDOR]` + `[CORPUS]`

---

## Evidence and verdict table

| # | Claim | Label | Verdict |
|---|-------|-------|---------|
| 1 | Four distinct coordination primitives, differentiated by who holds the plan | `[VENDOR]` | **Established** (primary docs, quoted) |
| 2 | Concrete numeric limits exist for every primitive (200/session, 20 concurrent, depth 3, 16 workflow-concurrent, 1,000/run) | `[VENDOR]` | **Established** |
| 3 | Cross-vendor convergence on two delegation semantics (isolated call vs context-inheriting transfer) | `[VENDOR]` ×4 | **Established** (Anthropic, OpenAI, Google, opencode source read) |
| 4 | "Single writer" is the converged multi-agent rule | `[FIELD]` | **Reported** (two vendors, independently; no third-party replication) |
| 5 | Multi-agent costs 3–10× the tokens | `[FIELD]` Anthropic | **Reported** (vendor estimate, no method published) |
| 6 | Community definitions use ~20% of the config surface *at the file layer* | `[CORPUS]` | **Established** (n=2,118, reproducible). Says nothing about session-level governance, which these files cannot show |
| 7 | Coordination prose without coordination mechanism (1.4% per heading, measured) | `[CORPUS]` | **Established** as a per-collection practice in three large collections; the 22.9% corpus rate is **file-weighted and an upper bound** on how many authors do it |
| 8 | 2.9% of definitions have frontmatter a YAML parser rejects; one 32-file collection is 100% invalid | `[CORPUS]` | **Established** for spec-YAML and for the registry toolchain; **Untested** whether Claude Code's own parser tolerates it, so this is a portability finding, not "these agents are broken" |
| 9 | 10.7% grant at least one tool name the current harness cannot resolve | `[CORPUS]` | **Established** |
| 10 | Registry schema and vendor format have diverged; schema rejects 92.9% of the corpus and 41.2% of its own contents | `[CORPUS]` | **Established** as arithmetic. **Partly house rules**: 92.6pp of the failures are a required `category` a directory is entitled to demand; the genuine incompatibilities are `additionalProperties: false` (75.3%) and the `tools` pattern |
| 11 | 100+ agent "collections" are bulk-generated from one template | `[CORPUS]` | **Established** (uniformity index; 0xfurai 137 agents share one heading signature at 99%) |
| 12 | Delegated specialist prompts are short; primary harness prompts are long | `[CORPUS]` + `[EXTRACTED]` | **Reported** (production side has provenance caveats) |
| 13 | No industry A/B measurement of custom agent-definition efficacy exists | `[UNVERIFIED]` | **Not found** — see §10; treat as an open gap, not a proven absence |

---

## 1. The vendor surface: one product, four primitives `[VENDOR]`

Read directly from `code.claude.com/docs` on 2026-07-30.

**Where every version number in this section comes from.** Two reviewers have now queried
version-pinned claims here as author-interpolated. They are not. The Claude Code docs are
published with inline `{/* min-version: X.Y.ZZZ */}` annotations and explicit
"earlier versions used different defaults" notes, so statements like "background is the default
as of v2.1.198" or the depth-limit history "5 → 1 → 3" are read straight off the page rather
than assembled from a changelog. Three examples, re-verified against a fresh fetch on
2026-07-31: `sub-agents.md` line 770 "As of v2.1.198, subagents run in the background by
default"; line 324 "Forks … skip both filters and receive the main conversation's exact tool
pool"; lines 885–886 giving the nesting history (v2.1.172–2.1.216 five layers, v2.1.217–2.1.218
one, v2.1.219 three). This report quotes; it does not reconstruct. The doc that matters most is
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
(27.1k★) "the batteries-included agent harness", `affaan-m/ECC` (236.3k★) "the agent harness
performance optimization system", `ruvnet/ruflo` (66.5k★) "the leading agent meta-harness",
`Hmbown/CodeWhale` (40.2k★) "community-driven agent harness", `xai-org/grok-build` (23.5k★)
"coding agent harness and TUI", `shareAI-lab/learn-claude-code` (72.7k★) "a nano claude
code–like 「agent harness」".

**On the star counts, after a reviewer challenged them as implausible.** They were re-checked
individually against the GitHub **repos** API (not the search index) on 2026-07-31:
`affaan-m/ECC` **236,300**, `x1xhlol/system-prompts-and-models-of-ai-tools` **142,473**,
`wshobson/agents` **38,389**, `langchain-ai/deepagents` **27,110**,
`VoltAgent/awesome-claude-code-subagents` **23,889**. So the figures are what the API returns,
not a search artefact.

They should still be read with suspicion, and the reviewer was right to flag it. `affaan-m/ECC`
was **created 2026-01-18** — roughly six months before this measurement — which would put a
top-25-all-time star count on a half-year-old repository. That is either extraordinary organic
growth or inauthentic activity, and **I cannot distinguish the two from the API**. Nothing in
this report's argument depends on these counts: they are used only to show which vocabulary
high-visibility repositories adopted. Treat every star figure here as directional, and the
>100k ones as unexplained.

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

**Mid-2025 — Anthropic publishes its multi-agent research system**, arguing the opposite case.
Practitioner writing likes the detail that this landed "twenty-four hours later," and an
earlier draft repeated it; I could not verify the interval from either vendor, so it is dropped
rather than hedged. **Nothing in the argument needs it.** The two positions are
contemporaneous and opposed; whether one was a same-week rebuttal of the other changes
nothing about what each says.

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

### 3.1 The synthesis — and a correction to how I first framed it

Neither post says this in one line, so state it plainly:

> **Fan out over reading and judging. Keep writing on one thread.**

**First, what the three posts do and do not show.** An earlier draft of this section called
this a *convergence of two rival doctrines*. A cross-model reviewer broke that framing, and it
deserved to be broken. The actual structure is asymmetric:

- Camp A (Cognition, 2025-06) said: single-threaded, essentially always.
- Camp B (Anthropic) said: multi-agent, and here is when.
- Camp A, ten months later (2026-04), said: multi-agent for reviewers, not for parallel
  writers.
- Camp B, in between (2026-01), published failure modes for its *own* architecture without
  moving toward Camp A's prescription.

That is Camp A moving partway onto Camp B's ground while Camp B stayed coherent and added
nuance. It is **compatibility at one point, not mutual convergence**: both now warn against
parallel writers and both endorse a clean-context reviewer. The weaker claim is the true one,
and it is still useful — two teams with opposite priors and different production systems agree
about exactly this much.

**Second, and more importantly: the mechanism evidence does not depend on the doctrine story
at all.** Five shipped primitives from three independent vendors enforce the same shape,
whatever their authors believe:

- Claude Code subagents return a **summary** to the caller; the caller writes.
- Agent teams have **no worktree isolation**, and the doc's remedy is to partition file
  ownership — i.e. enforce single-writer-per-file by hand.
- Dynamic workflows have **no filesystem or shell access from the script itself**: "Agents
  read, write, and run commands. The script coordinates the agents."
- Claude Code's built-in `Explore` and `Plan` agents are **read-only, Write and Edit denied**
  — the two agents the vendor ships by default are exactly the read-side fan-out.
- opencode's built-ins split the same way: `plan`, `explore`, `scout`, `general`,
  `compaction`, `title`, `summary` are read/derive roles; `build` is the writer.

**Five shipped primitives pointing at the same rule** is the strongest design result in this
pass, and it is the one thing here I would build on without further verification. Note the
ordering: the mechanisms are the evidence, the doctrine posts are corroboration. If both
Cognition and Anthropic reversed themselves tomorrow, `Explore` would still be read-only and
workflow scripts would still have no filesystem access.

The honest limit on all of it: **nobody has published an experiment.** No vendor compared a
single-writer architecture against a parallel-writer one on the same workload. This is the
best-supported design heuristic available in the field, not a measured result, and §9 keeps
it in that column.

---

## 4. First-hand corpus measurement `[CORPUS]`

**Method.** GitHub's repository search API was queried for ten phrasings of the agent topic,
sorted by stars, on 2026-07-30 (no repository was chosen from memory). 42 repositories were
cloned at depth 1. Every `.md` file with YAML frontmatter was parsed (6,688 files) and
classified by path, filename and frontmatter shape into `skill` (2,484), `agent` (1,969),
`command` (922), `agent-like` (266), `copilot-instruction` (197), `other` (850). Agent files
were deduplicated by content SHA — **2,235 → 2,118 unique definitions** (5.2% cross-repo
duplication; 1,522 distinct names). Unless stated otherwise, percentages below are over the
2,118. Token estimates use 4 chars/token, the same ruler as D4/D6.

**Three method limitations that materially affect how these numbers should be read**, stated
here rather than buried in §9:

1. **SHA dedup removes byte-identical copies, not template families.** A collection of 137
   files generated from one template with the domain noun substituted survives as 137
   records. So a corpus-wide percentage is *not* a rate among independent authors; it is a
   rate among files. Where a headline number is dominated by one template family, §4.8 and
   §4.9 now say so explicitly, with the concentration measured. Read the per-repo
   concentration figures as the primary result and the corpus-wide percentage as an upper
   bound.
2. **The 2,118 mix three harness vocabularies.** 234 are GitHub Copilot `.agent.md`
   definitions (lowercase tool names, GPT model IDs) and 18 carry an opencode-style `mode:`
   field. Scoring those against Claude Code's 16-field contract is apples-to-oranges, so
   every field figure below is given for both the full set and the **Claude-targeted subset
   (n=1,884, the corpus minus the Copilot files)**. The two differ by **at most 2.3
   percentage points on any field**, which is why the full-set numbers are used in the
   narrative — but §5's comparison is computed on the subset, and is labelled as such.
3. **`agent-like` (266 of the 2,235) is a heuristic class**: frontmatter carrying `name` +
   `description` plus at least one of `tools`/`model`/`mode`/`color`, but without an agent
   directory path and without a "You are"-style body opener. It is included because excluding
   it would drop real agent files that happen to live in flat repositories; it is a source of
   classification error in both directions.

### 4.1 Census

| Repository | ★ (search value) | agent files | unique |
|---|---:|---:|---:|
| `davepoon/buildwithclaude` | 3.2k | 343 | 226 |
| `affaan-m/ECC` | 235.9k | 299 | 299 |
| `jnMetaCode/agency-agents-zh` | 18.5k | 269 | 269 |
| `github/awesome-copilot` | — | 234 | 234 |
| `wshobson/agents` | 38.4k | 204 | 204 |
| `rshah515/claude-code-subagents` | 98 | 165 | 165 |
| `VoltAgent/awesome-claude-code-subagents` | 23.9k | 154 | 154 |
| `ayush-that/sub-agents.directory` | 138 | 154 | 154 |
| `0xfurai/claude-code-subagents` | 968 | 137 | 137 |
| `gensecaihq/Claude-Code-Subagents-Collection` | 28 | 65 | 65 |
| 12 further repos | | ≤50 each | |

### 4.2 The frontmatter reality vs the 16-field spec

| Field | Spec | Corpus adoption |
|---|---|---:|
| `description` | **required** | 99.9% |
| `name` | **required** | 98.7% |
| `tools` | optional | 59.2% |
| `model` | optional | 51.7% |
| `color` | optional | 19.1% |
| `disallowedTools` | optional | 1.0% |
| `memory` | optional | 0.8% |
| `maxTurns` | optional | 0.7% |
| `effort` | optional | 0.7% |
| `initialPrompt` | optional | 0.2% |
| `isolation` | optional | 0.1% |
| `skills` | optional | **0.05%** (1 file) |
| `permissionMode` | optional | **0.0%** |
| `hooks` | optional | **0.0%** |
| `mcpServers` | optional | **0.0%** |
| `background` | optional | **0.0%** |

Mean official fields per agent: **3.32**. Median: **3**. Missing a required field: 1.4%.

Meanwhile **27.2% carry at least one field the harness does not read**, drawn from 44
distinct invented names — `emoji` (12.7%), `category` (6.6%), `allowedTools` (1.6% — a real
field name, but the slash-command one, so those agents do not restrict tools at all),
`user-invocable`, `level`, `hidden`, `mcp-servers` (hyphenated, ignored), `expect_tools_present`.

Claude-targeted subset (n=1,884): `description` 100.0%, `name` 98.6%, `tools` 57.5%, `model`
53.8%, `color` 21.4%, and the four governance fields still **0.0%**. No field moves by more
than 2.3pp between the two denominators.

**The interpretation, correctly bounded.** The four unused fields are not obscure
conveniences; they are the entire *per-agent* safety and integration surface: `permissionMode`
(what this agent may do without asking), `hooks` (deterministic gates on its tool calls),
`mcpServers` (what external systems it can reach), `background` (whether it blocks).

What this measurement shows is that **nobody scopes governance at the agent-definition layer**.
What it explicitly does **not** show is that these agents run ungoverned. Session-level
governance exists and is not visible in these files: `hooks` in `settings.json` fire inside
subagents too, permission rules and modes can come from settings or the CLI, and MCP servers
can be configured project-wide in `.mcp.json`. A team could be governing everything centrally
and shipping bare agent files on purpose.

The claim that survives that caveat is still substantial: **a shared agent definition cannot
carry its own guarantees.** A file that needs a read-only shell, or must never reach the
GitHub MCP server, or must never block, has nowhere to say so except these fields — so when it
is copied into another repository, whatever session-level configuration protected it stays
behind. Every prose "Safety" section in the corpus is a substitute for a field that would have
travelled with the file.

### 4.3 Tool scoping

- **43.4% specify no `tools` field at all** → inherit every tool available to subagents.
- 56.6% restrict; median **6** tools, p90 11, max 32.
- Most granted, of those that list: `Read` 82.4%, `Grep` 77.8%, `Glob` 67.1%, `Bash` 63.9%,
  `Write` 61.6%, `Edit` 48.5%, `WebSearch` 30.1%, `WebFetch` 23.0%, `TodoWrite` 17.3%,
  `MultiEdit` 14.1%.
- **The delegation tool (`Task`/`Agent`) is granted by only 9.6%** of tool-restricting agents.
  Nested delegation is, in practice, not something the community builds.
- `Bash` is granted by 63.9% and `Write` by 61.6% — i.e. the *majority* of agents that
  bother to restrict tools still grant arbitrary command execution and file writing, and none
  of them pair it with the `hooks` field that could gate it (§4.2).

### 4.4 Model selection and definition rot

| `model` value | Share |
|---|---:|
| absent (⇒ `inherit`) | 48.3% |
| `sonnet` | 25.1% |
| `opus` | 8.0% |
| `claude-sonnet-4-20250514` (dated pin) | 6.5% |
| `inherit` (explicit) | 3.7% |
| `haiku` | 3.3% |
| GPT-4.1 / GPT-5 / other | ~2.5% |

Two things follow. First, **the cheap-model tier that vendor guidance names as the main cost
lever is used by 3.3% of the corpus** — Claude Code's own doc lists "Control costs by routing
tasks to faster, cheaper models like Haiku" as one of five reasons subagents exist. Second,
**6.5% pin a dated model ID from May 2025**, still shipped in July 2026 — but this is the
sharpest example of the template-family distortion warned about in §4: **137 of the 139 dated
pins (99%) are a single collection**, `0xfurai/claude-code-subagents`, which sets
`model: claude-sonnet-4-20250514` in all 138 of its files. The corpus-wide 6.5% is one
author's default replicated 137 times, not a widespread habit. It remains the right example of
definition rot, and the wrong basis for a rate. Alongside them:
`LS` — a tool that no longer exists in the 43-tool reference — is granted by **106** agents;
**198** files name the tool the permissions doc now calls "the legacy `MultiEdit` tool"; and
one file grants `TeamCreate`/`TeamDelete`, tools the agent-teams doc states "no longer
exist." **10.7%** of the 1,049 Claude-vocabulary definitions with a `tools` line name at
least one unresolvable tool. None names *only* unresolvable tools, so none hard-fails: they
launch quietly narrower than their author intended.

### 4.5 Body size — and the surprise

| | Agent bodies (n=2,118) | Skill bodies, same corpus (n=2,484) |
|---|---:|---:|
| p25 | 66 lines | 73 |
| **median** | **154 lines** (~1,477 tok) | **154 lines** |
| p75 | 281 | 290 |
| p90 | 345 | 467 |
| max | 1,441 | 3,106 |

Distribution: <50 lines 15.9% · 50–99 19.5% · **100–199 25.3%** · 200–299 20.0% ·
300–499 15.8% · 500–999 3.4% · ≥1000 0.1%.

The medians are **identical to the line**. D6 concluded that 100–200 lines is the defensible
sweet spot for a methodology skill; the wild agent corpus lands in the same place without
anybody arguing about it. Two readings are consistent with the data: authors have found a
real ergonomic optimum, or they are copying each other. §4.7 says it is substantially the
second.

### 4.6 The description field, which is the part that is always resident

Median **178 chars / 23 words**; p90 311; max 671 among parseable files. 17.0% contain
"proactiv*" (the vendor's documented trigger phrase: *"To encourage proactive delegation,
include phrases like 'use proactively' in your subagent's description field"*). 18.5% use
explicit use-when/trigger language. **81.5% do not tell the router when to fire** — they
describe a *role* ("You are a senior backend engineer…") and leave selection to inference,
which is the one job the field exists to do.

### 4.7 Template uniformity: measuring whether a "100+ agents" collection was written or generated

For each repo with ≥15 agents: the ratio of distinct H2-heading signatures to files, the
coefficient of variation of body length, and the share of files sharing the single most
common signature.

| Repository | n | distinct H2 sigs / n | body-line CV | share on top signature | median lines |
|---|---:|---:|---:|---:|---:|
| `0xfurai/claude-code-subagents` | 137 | **0.01** | **0.08** | **99%** | 52 |
| `tintinweb/pi-subagents` | 25 | 0.04 | 0.32 | 100% | 3 |
| `Yeachan-Heo/oh-my-claudecode` | 23 | 0.04 | 0.40 | 100% | 114 |
| `ayush-that/sub-agents.directory` | 154 | 0.16 | 0.31 | 78% | 306 |
| `VoltAgent/awesome-claude-code-subagents` | 154 | 0.16 | 0.32 | 78% | 281 |
| `davepoon/buildwithclaude` | 343 | 0.21 | 1.93 | 59% | 32 |
| `contains-studio/agents` | 32 | 0.31 | 0.41 | 72% | 148 |
| `wshobson/agents` | 204 | 0.39 | 0.56 | 33% | 152 |
| `lst97/claude-code-sub-agents` | 37 | 0.59 | 0.58 | 32% | 93 |
| `jnMetaCode/agency-agents-zh` | 269 | 0.78 | 0.48 | 4% | 245 |
| `github/awesome-copilot` | 234 | 0.83 | 0.92 | 7% | 131 |
| `0xSteph/pentest-ai-agents` | 50 | 0.90 | 0.70 | 10% | 196 |
| `affaan-m/ECC` | 299 | 0.92 | 0.70 | 1% | 102 |
| `rshah515/claude-code-subagents` | 165 | **1.00** | 0.36 | 1% | 266 |

`0xfurai/claude-code-subagents` advertises "100+ production-ready development subagents":
137 files, one heading signature across 99% of them, body lengths within 8% of each other.
That is one template with the domain noun substituted. `VoltAgent`
(23.9k★, the most-starred subagent collection on GitHub) and `sub-agents.directory` sit at
78% on a single signature. At the other end, `rshah515` (1.00) and `ECC` (0.92) are
structurally distinct file by file.

**Consequence for anyone shopping for agents:** star count does not predict independence of
content. The most-starred collection measured is among the most templated, and one 137-agent
collection is closer to a single agent with 137 name substitutions.

### 4.8 The three headline defects, quantified

**(a) Coordination prose without coordination mechanism.** The most common H2 heading in the
entire corpus is **"Communication Protocol" (13.0%)**, followed by "Development Workflow"
(11.8%) and **"Integration with Other Agents" (10.4%)**. 484 definitions (**22.9%**) carry a
coordination section. Of those, **7 (1.4%)** contain any delegation mechanism — the tool in
their `tools` list or a reference to it in the body. Corpus-wide, 0.7% of bodies mention the
delegation tool at all and 2.2% mention subagents.

Measured per heading rather than inferred from their union:

| Heading | files carrying it | with a delegation mechanism | `tools` omitted (would inherit the tool) |
|---|---:|---:|---:|
| "Integration with Other Agents" | 212 | **3 (1.4%)** | 19 (9%) |
| "Communication Protocol" | 276 | **4 (1.4%)** | 0 (0%) |

The 1.4% holds for each heading independently, not only for the union — and among the 276
files with a "Communication Protocol" section, not one even leaves `tools` unset, which would
at least have inherited the delegation tool by accident.

**Concentration caveat, and it matters.** 469 of the 484 coordination sections come from three
collections — `rshah515/claude-code-subagents` (165), `VoltAgent/awesome-claude-code-subagents`
(152), `ayush-that/sub-agents.directory` (152) — each applying the pattern across its whole
catalogue. The honest statement is therefore **not** "23% of agent authors do this." It is:
**three of the largest public collections do this in essentially every file they ship, and
between them they supply a large share of the agent definitions a newcomer will meet.** That
the pattern recurs across three independent authors is what makes it a doctrine problem rather
than one repository's quirk; the corpus-wide percentage is inflated by within-repository
templating and should be read as an upper bound.

**(b) The ask-the-user contradiction.** `AskUserQuestion` is removed from **every** subagent
by filter 1 (§1.3). **106 definitions (5.0%)** instruct the agent to ask the user something —
including a set of penetration-testing agents whose *safety gate* is
`"Before executing ANY command against a target: 1. Ask the user to declare the authorized
scope"`. Run as a subagent, that gate cannot fire. (Run as a main session via `--agent`, it
can — which is precisely the "one file, three semantics" problem of §6, and none of these
files says which mode it assumes.)

**(c) Frontmatter that a YAML parser rejects.** 61 definitions (**2.9%**), concentrated in
`contains-studio/agents` — where **32 of 32 files fail**, PyYAML reporting
`mapping values are not allowed here`. The cause is a documented-looking pattern: a long
`description` containing literal `\n` escapes and `<example>` blocks with `user:` /
`assistant:` lines, unquoted, which YAML reads as nested mapping keys. These descriptions are
also **1.9× the corpus median length** (median 339 chars, max 2,739) in the field that is
always resident in context. 32 of the 61 come from that one collection; the rest are 8 each in
`VoltAgent` and `sub-agents.directory`, 7 in `iannuttall/claude-agents`, and a handful
elsewhere.

**What this does and does not establish.** It establishes that the frontmatter violates the
YAML spec — PyYAML and js-yaml both reject it — and that the practical cost is real: both
registries that index these files depend on `gray-matter@^4.0.3`, i.e. js-yaml, so the same
construct breaks the tooling that catalogues them. It does **not** establish that these agents
fail to load in Claude Code: **whether the harness's own parser tolerates the construct was not
tested here**, and a lenient or pre-cleaning loader would accept it. So the defect to report is
*non-portability and spec violation*, not "these agents are broken." If a maintainer
demonstrates the files load and run in Claude Code, that is compatible with everything measured
above, and the finding narrows to third-party tooling.

### 4.9 Second-code-path check, and one defect the first pass could not see `[CORPUS]`

The contract was re-implemented independently as a linter (`experiments/lint_agents.py`:
different parser entry point, different tool tokenizer, different file classification) and run
over the agent directories of the three largest Claude-targeted collections — 496 files from
`wshobson/agents`, `VoltAgent/awesome-claude-code-subagents`, `0xfurai/claude-code-subagents`:

| Finding | Rate in this 496-file slice |
|---|---:|
| No governance field (`permissionMode`/`hooks`/`mcpServers`/`background`) | **98.2%** |
| No declared execution contract (subagent / main / teammate) | 98.2% |
| No `tools` field → inherits everything | 65.5% |
| Coordination section with no delegation mechanism | 29.0% |
| Dated model pin | 27.6% |
| Description with no trigger condition | 23.8% |
| Tool stripped when run in the background | 2.6% |
| Unresolvable tool name | 2.0% |
| Unparseable YAML | 1.6% |

This is a **code-path check, not independent evidence** — the same contract judges both times.
Rates differ from the corpus-wide figures in §4.2–§4.8 because this is a three-collection
slice, not the 2,118-file corpus. What it establishes is that the measurement is reproducible
and the defect classes are mechanically detectable, which is the point of shipping the linter
alongside the report.

**A concrete illustration of definition rot.** All **138** files in
`0xfurai/claude-code-subagents/agents/` — the collection advertised as "100+ production-ready
development subagents", and the most templated in §4.7 — pin `model:
claude-sonnet-4-20250514`. Each file carries exactly three frontmatter keys (`name`,
`description`, `model`), no `tools`, and a ~52-line body under the same three headings. One
template, 138 substitutions, and a dated model pin from May 2025 replicated 138 times.

**The defect the SHA-deduplicated pass structurally could not see:** files in agent
directories with *no frontmatter at all*, which cannot register as agents because `name` and
`description` are required. `parse_corpus.py` only records frontmatter-bearing files, so it
missed them by construction. Counting separately: 46 of 1,501 markdown files (3.1%) in
directories named `agents/`, `subagents/` or `personas/` have no frontmatter. Most of that is
benign — the framework repos (`openai-agents-python`, `deepagents`, `adk-python`,
`deer-flow`) keep documentation in such directories, and all of their hits are docs. The real
instance is `contains-studio/agents`, where the category folders mix registrable agents with
plain markdown: in `marketing/`, **5 of 7 files start with `# Content Creator`-style headings
and no frontmatter at all**, so they are not agents in any sense the harness recognises. That
collection therefore fails twice over: the files that do have frontmatter have invalid YAML
(§4.8c), and several of the rest have no frontmatter to invalidate.

---

## 5. There is no shared contract: the registry-vs-vendor schema divergence `[CORPUS]`

**First, the distinction this section turns on.** A *harness execution contract* says what a
file must contain to run. A *registry indexing schema* says what a submission must contain to
be catalogued and rendered. They are different jobs, and a registry is entitled to demand
metadata the harness never reads. Two of the four constraints below are plainly of the second
kind — `category`'s own schema description is "Category for organizing the subagent," and the
500-char `description` cap is the sort of bound a directory card needs. Those are not
incompatibilities; they are house rules, and it would be unfair to score them as protocol
failures. **The other two are genuine incompatibilities**, and they are the finding.

`davepoon/buildwithclaude` validates submissions with AJV against
`scripts/subagent-schema.json`. Read verbatim, that schema:

- requires `["name", "description", "category"]` — a directory-organisation field, *house
  rule*;
- caps `description` at 500 chars — *house rule*, though it does exclude the `<example>`-block
  style entirely;
- sets **`additionalProperties: false`**, which rejects all twelve remaining vendor fields,
  including `model` (used by 53.8% of the Claude-targeted subset, n=1,884; 51.7% of the full
  2,118) and `color` (21.4% / 19.1%) — **genuine incompatibility**: a conforming submission
  cannot express model routing, permission mode, hooks, memory, MCP scoping or worktree
  isolation;
- constrains `tools` to a **string** matching `^[A-Za-z, ]+$` — **genuine incompatibility**:
  structurally unable to express an MCP tool name (`mcp__server__tool`), the YAML-list form
  (20.7% of the corpus), or the `Agent(worker)` allowlist syntax the vendor documents.

Validating the corpus against it (Claude-targeted subset, n=1,884):

| Outcome | Share of 1,884 Claude-targeted definitions |
|---|---:|
| **Would fail the registry schema** | **92.9%** |
| …missing required `category` | 92.6% |
| …rejected by `additionalProperties: false` | 75.3% |
| …`tools` as a YAML list | 14.9% |
| …`name` pattern | 14.8% |
| …MCP tool name in `tools` | 8.9% |
| …unparseable YAML | 3.2% |

**The control is what makes this more than a gotcha.** Restricted to the registry's *own*
repository: **58.8%** conform (226 agents; 52 of its own files carry the `model` field its
schema forbids). Every other major collection scores **0%** — `wshobson/agents` 0/204,
`VoltAgent` 0/154, `sub-agents.directory` 0/154, `ECC` 0/299. Note that the 92.9% headline is
mostly the `category` house rule (92.6% of failures) and would be far lower against the two
genuine incompatibilities alone: `additionalProperties: false` rejects 75.3%, the `tools`
pattern 8.9% on MCP names plus 14.9% on the list form.

So the conclusion, stated without the gotcha: **the vendor format and the largest directory's
schema have drifted far enough apart that a file cannot satisfy both while using the vendor's
own configuration fields, and the directory does not fully satisfy itself (41.2% of its own
files fail its own gate).** That is a real interoperability problem for anyone who wants one
agent file to be simultaneously runnable, publishable, and reviewable — but it is a statement
about *this registry's schema*, not proof that no portable agent format could exist. Nothing
here bears on whether the vendor's own format is portable across harnesses; §5.1 is the
evidence on that, and it says authors solve portability by shipping four manifests, not by
converging on one schema.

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

`AGENTS.md` is present in **21 of 42** cloned repos. Read the direction of that bias
explicitly: this sample is agent-topic repositories sorted by stars, i.e. **maximally enriched
for exactly the projects most likely to adopt an agent-instruction convention**. The
ecosystem-wide rate is therefore likely to be *substantially below* 50%, and 50% should be
treated as a ceiling rather than a central estimate.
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
| `memory` / `isolation` / `maxTurns` / `background` | honoured | honoured | **not documented either way** — and for `memory` this is a live tension, not a neutral gap: the same page states there is no session resumption for in-process teammates, so whether cross-session memory can function in this mode is unclear. Untested here |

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
and the top of the distribution is **10–20×**.

**No design prescription rests on these figures**, and an earlier draft of this section broke
that rule — it stated the caveat and then derived a rule from the data anyway, which a
cross-model reviewer correctly flagged. The numbers are reported for orientation only. Two
specific reasons to hold them loosely: extracted system prompts circulate widely in fabricated
and stale versions, and this corpus is a snapshot of one collector's repository, so both the
median and the maximum could move a long way under a different extraction.

**The design rule stands on the mechanism instead, and needs none of this data.** From §1.2:
a subagent receives its own prompt, the delegation string, CLAUDE.md, git status and preloaded
skills — and *not* the harness's system prompt, the conversation, or the parent's memory. So a
primary agent must carry the whole operating manual because it *is* the manual's only home,
while a delegated specialist must carry only its task, because general competence it tries to
re-explain is competence the model already has and context the harness will not read back to
it. That is why a 400-line specialist is usually a primary-agent prompt in the wrong slot —
an argument from context isolation, not from a size distribution.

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

**OWASP's Top 10 for Agentic Applications 2026.** *Sourcing caveat, added after review: the
primary OWASP document was **not** read for this pass. What follows is reconstructed from
security-vendor summaries, so the class names may not match the published wording, and I
cannot tell you whether this reflects the announcement draft or a finalised release. The
announcement is attributed to Black Hat Europe 2025. Anyone building a control set against this
must read the OWASP publication itself rather than this paragraph.* With that caveat, the
multi-agent-specific classes named are: goal hijack rather than plain prompt injection, spoofed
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

8. **The interpretive frame may not be the authors' frame.** Every corpus figure is scored
   against Claude Code's documented semantics, because that is the contract I read. But §5.1
   shows the high-star collections target six to eight harnesses at once, so an unknown share
   of these files were authored and tested against Cursor, Codex, Gemini or opencode
   semantics instead. A field this report counts as "non-spec" may be a valid field somewhere
   else; a tool name it counts as unresolvable may resolve on another harness. **The rate at
   which Claude Code is actually the operative contract for these files is unknown**, and
   measuring it would require per-file provenance the repositories do not record.

9. **This limitation propagates to the design guide.** Because no A/B measurement was found
   (gap 1), every stylistic prescription in `AGENT_DESIGN_GUIDE.md` is mechanism-derived or a
   judgement, never empirically validated. The guide labels each rule accordingly, and its
   opening note says so — but it is worth stating here too, since the report is what gives the
   guide its authority.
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
- **The gap is adoption, not chronology.** An earlier draft said the doctrine "was written
  before the mechanisms existed." That is weaker than the evidence and probably wrong: the
  governance fields have been shipped and documented for at least a release cycle, and the
  corpus shows *zero* uptake of them. So this is not doctrine lagging a moving target — it is
  a documented configuration surface that authors appear not to know exists. Every defect
  measured in §4 has a field or a hook that fixes it, shipped, documented, and unused.

The design implication is the one the two rival doctrines already agreed on, and it costs
nothing to adopt: **fan out over reading and judging, keep writing single-threaded, and spend
your configuration budget on the four governance fields nobody is using rather than on
another 300 lines of persona.**

Actionable rules derived from this pass: `AGENT_DESIGN_GUIDE.md`.

---

## Appendix A — sources

**Vendor documentation** (fetched as markdown 2026-07-30):
`code.claude.com/docs/en/` → `agents.md`, `sub-agents.md`, `agent-teams.md`, `agent-view.md`,
`workflows.md`, `features-overview.md`, `glossary.md`, `advisor.md`, `claude-directory.md`,
`context-window.md`, `tools-reference.md`, `plugins-reference.md`, `skills.md`, `memory.md`,
`permissions.md`, `sandboxing.md`, `agent-sdk/{subagents,agent-loop,overview,modifying-system-prompts,tool-search}.md`.

**First-party source code** (cloned): `openai/openai-agents-python`, `google/adk-python`,
`microsoft/agent-framework`, `langchain-ai/deepagents`, `crewAIInc/crewAI`,
`strands-agents/sdk-python`, `sst/opencode`, `MervinPraison/PraisonAI`, `bytedance/deer-flow`.

**Practitioner / company writing:** cognition.com/blog/dont-build-multi-agents (2025-06-12,
Walden Yan); cognition.com/blog/multi-agents-working (2026-04-22, Walden Yan);
claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them (2026-01-23,
Cara Phillips et al.); `humanlayer/12-factor-agents` (24.9k★).

**Security:** OWASP Top 10 for Agentic Applications 2026 (via security-vendor summaries —
the primary document was not read for this pass, so treat the class list as `[SEC]` secondary);
Claude Code subagent output scanning and agent-team permission relay rules (`[VENDOR]`, primary).

**Corpus** (42 repos, depth-1 clones, 2026-07-30): the agent collections and harnesses listed
in §4.1 and §5.1, plus `x1xhlol/system-prompts-and-models-of-ai-tools` `[EXTRACTED]`.

## Appendix B — reproducing the measurements

Everything needed is checked in under **`experiments/agents-corpus/`** (Python 3.13, PyYAML
only, no network except the two discovery scripts):

```bash
cd experiments/agents-corpus
python3 discover.py && python3 discover2.py   # repo selection, GitHub search API
./clone.sh && ./clone2.sh                     # 42 depth-1 clones into corpus/  (~3.2 GB)
python3 parse_corpus.py                       # -> records.jsonl
python3 analyze.py                             # §4.1–§4.7
python3 conformance.py                         # §4.2, §4.8
```

`records.jsonl.gz` ships the exact per-file records this report was computed from, so every
number is checkable without re-cloning 3.2 GB. `analysis.txt` and `conformance.txt` are the
raw outputs as produced on 2026-07-30. `official_tools.txt` is the 43-tool inventory as
extracted that day.

| Script | Produces |
|---|---|
| `discover.py`, `discover2.py` | GitHub search results → `discovery*.json` (repo selection, no hand-picking) |
| `clone.sh`, `clone2.sh` | depth-1 clones into `corpus/` |
| `parse_corpus.py` | `records.jsonl` — one record per frontmatter markdown file, with classification and per-file measurements |
| `analyze.py` | §4.1–§4.7 (census, schema, tools, models, sizes, descriptions, structure, uniformity) |
| `conformance.py` | §4.2, §4.8 (field conformance, YAML validity, tool resolution, ask-the-user, coordination-prose) |

Authoritative contract transcribed into `conformance.py` from `sub-agents.md` and
`tools-reference.md`: the 16 frontmatter fields, the 43-tool inventory, the `Task`→`Agent`
alias (renamed v2.1.63), filter-1's always-removed list, and filter-2's 19 background
survivors. Re-run against a fresh docs fetch to detect drift.

## Appendix C — review log

**Reviewer:** `gemini-3.6-flash`, via the `gemini-review` bridge (backend `api`), two rounds,
2026-07-30. `review_independence: cross-model` — the executor is Claude, the judge is not.

**Lane.** This project's default reviewer is Perplexity Pro through `manual_review`, which
blocks until a human pastes the answer back. This run was unattended by request, and the
project contract routes multi-round unattended reviews to the Gemini bridge. Recorded here
because the report must name the reviewer that actually judged.

**A caution about the reviewer itself.** In both rounds the response text opened with
`Reviewed by: Anthropic Claude 3.7 Sonnet`. The bridge's resolved model id is
`gemini-3.6-flash`, and that is what is recorded. A reviewer that fabricates its own identity
is a reminder to verify its factual claims rather than its confidence — which is why every
finding below was checked against the primary docs before being applied.

**Round 1 — `AGENT_DESIGN_GUIDE.md`, complete and verbatim.** 10 findings (3 critical, 4 major,
3 minor): 7 upheld and applied, 2 partially accepted, 1 rejected.

| # | Finding | Disposition |
|---|---|---|
| 1 | Rule 0 ("fan out reading, serialize writing") labelled `[MECH]` although the harness does not enforce it | **Upheld.** Relabelled `[JUDGEMENT]` on `[MECH]`+`[FIELD]` evidence; states plainly that only `isolation: worktree` or a `PreToolUse` hook makes it structural |
| 2 | §7 advises a denylist; the §11 template stacks `tools` **and** `disallowedTools`, and its rationale was false | **Upheld.** Template now uses an allowlist only; §7 rewritten to present the two strategies as a deliberate choice and to state that stacking them is dead configuration |
| 3 | §2 said a subagent gets "only the delegation prompt" while §6 lists CLAUDE.md + git status | **Upheld.** Split into separate rows for conversation history vs harness-loaded context, in both artifacts |
| 4 | "the hook fails instead of blocking" left fail-open vs fail-closed ambiguous | **Upheld.** Now states explicitly that a non-executable hook script **fails open** |
| 5 | §2 matrix omits `memory`/`isolation`/`maxTurns`/`background` across execution modes | **Partially upheld.** Added, but marked "not documented either way" rather than guessed; added the plugin-subagent and `--agents` JSON cases, which are documented |
| 6 | `maxTurns` appears in the template but is never explained | **Upheld.** Documented in §3 |
| 7 | The `availableModels` silent-fallback hazard applies to any non-allowlisted value, not just dated IDs | **Upheld.** Split into two separate claims |
| 8 | "`fable` is not a recognised alias — remove it" (marked `VERIFY:` by the reviewer) | **REJECTED.** `sub-agents.md` lists `fable` as a documented alias twice, at the `model` field row and under "Model alias" |
| 9 | Hardcoding "19 built-ins" invites drift; make it vague | **Partially upheld.** Kept the exact list (its precision is the point), date-stamped it, and pointed at the linter as the machine-readable copy |
| 10 | §3 blends a `[MEASURED]` statistic with a `[JUDGEMENT]` recommendation under one label | **Upheld.** Split |

**Round 2 — this report's TL;DR, §4 method, §4.2, §4.8, §5, complete and verbatim.** 7 findings
(3 critical, 3 major, 1 minor): 6 upheld, 1 resolved in the report's favour by direct
measurement.

| # | Finding | Disposition |
|---|---|---|
| 1 | `model` reported as 51.7% in §4.2 and 53.8% in §5 — an unlabelled denominator shift | **Upheld.** Both figures were correct for their own denominator; §5 now labels the subset (n=1,884) explicitly, as does §4.2 |
| 2 | "0.0% governance fields" over-claims that these agents run ungoverned; hooks/permissions/MCP can be session-level | **Upheld, and the most valuable finding of the review.** §4.2 and TL;DR#3 now bound the claim to the file layer, and restate what survives: a shared agent file cannot carry its own guarantees |
| 3 | Scoring agent files against a web directory's submission schema and concluding "no portable contract exists" is unfair; `category` and the length cap are indexing artifacts | **Upheld.** §5 now separates house rules from genuine incompatibilities, notes that 92.6pp of the 92.9% is the `category` rule, and drops the "portable agent claims are unfounded" conclusion |
| 4 | The 98.6% no-mechanism rate was computed over all coordination headings, then applied to one specific heading | **Upheld as a method objection; the number survives.** Recomputed per heading: "Integration with Other Agents" 3/212 (1.4%), "Communication Protocol" 4/276 (1.4%). The report now gives the measured per-heading table instead of the inferred complement |
| 5 | Calling `contains-studio/agents` invalid on PyYAML alone, while admitting the harness parser is unverified, invites easy refutation | **Upheld.** §4.8c reframed as a spec-violation and portability finding, with an explicit statement of what a maintainer demonstration would and would not overturn |
| 6 | Exact-SHA dedup retains near-identical template families, so field percentages are weighted toward cloned boilerplate | **Upheld, and acted on.** Concentration measured for every headline defect and reported inline (99% of dated pins = one repo; 97% of coordination sections = three repos; 52% of invalid YAML = one repo). Added as method limitation 1 in §4 and gap 6 in §9 |
| 7 | `agent-like` is undefined, and non-Claude schemas may be scored against the Claude contract | **Upheld.** `agent-like` is now defined in §4; every field figure is given for both the full corpus and the Claude-targeted subset, with the note that no field moves by more than 2.3pp |

Full reviewer transcripts: `.aris/traces/research-review/2026-07-30_run05/`.

---

### Round 3 — manual cross-model review, Perplexity Pro, 2026-07-31

**Reviewer:** self-identified as *"Perplexity, powered by GPT 5.6 Terra Thinking."*
`review_independence: cross-model`. Scope: the sections rounds 1–2 never saw (§1, §2, §3, §5.1,
§6–§10) plus a live architecture decision. 12 findings: **8 upheld and applied, 4 rejected
after primary-source verification.**

This was the strongest of the three rounds, and it broke a claim the report had been leaning
on.

| # | Finding | Disposition |
|---|---|---|
| C-1 | "since v2.1.198" is an unverifiable author-interpolated version pin | **REJECTED (factual), UPHELD (presentation).** `sub-agents.md` line 770 reads "As of v2.1.198, subagents run in the background by default" verbatim; the docs carry inline `{/* min-version */}` annotations. §1 now states this explicitly so no reader has to wonder where version claims come from |
| C-2 | The "two rival camps converged" synthesis is a forced narrative — Camp A moved toward Camp B, Camp B stayed coherent and added nuance | **UPHELD, the most valuable finding of all three rounds.** §3.1 rewritten: compatibility at one point, not mutual convergence; the five shipped mechanisms promoted to primary evidence with the doctrine posts demoted to corroboration; and the "nobody ran an experiment" limit stated inline |
| C-3 | §7 states a provenance caveat and then derives a design rule from the caveated data anyway | **UPHELD.** The size figures are now explicitly orientation-only, and the 400-line rule is re-grounded on the context-isolation mechanism from §1.2, which needs none of the extracted data |
| C-3b | "Claude Fable 5" may be a fabricated extraction — `VERIFY:` | **REJECTED.** `fable` is a documented model alias in `sub-agents.md`, and Fable 5 is a real model in this environment |
| M-1 | 236k★ on `affaan-m/ECC` is anomalous and needs active qualification, not a footnote | **UPHELD.** Re-checked every count against the **repos** API rather than search: the figures are real. But the repo was created 2026-01-18, so §2 now flags a top-25-all-time star count on a six-month-old repository as unexplained, and states I cannot distinguish organic growth from inauthentic activity |
| M-2 | "Forks are the only shape that escapes both tool filters" is unproven | **REJECTED.** `sub-agents.md` line 324: "Forks … skip both filters and receive the main conversation's exact tool pool" |
| M-3 | The OWASP citation has no URL or version | **UPHELD.** §8 now says plainly that the primary OWASP document was not read and the class list is reconstructed from security-vendor summaries |
| M-4a | No gap covering multi-harness fidelity: every figure is scored with Claude Code semantics, but the files target 6–8 harnesses | **UPHELD.** Added as gap 8 — the rate at which Claude Code is the operative contract for these files is unknown |
| M-4b | The "no A/B measurement" consequence should propagate to the guide, not sit only in the gap list | **UPHELD.** Added as gap 9 |
| M-5 | "Not documented either way" for teammate `memory` understates a conflict with the documented "no session resumption for teammates" | **UPHELD as a flag, not an assertion.** §6 now marks it a live tension and says it is untested here, rather than asserting the inference |
| m-1 | The 5 → 1 → 3 depth history needs changelog sourcing | **REJECTED.** `sub-agents.md` lines 885–886 give the history verbatim |
| m-2 | The unverified "~24 hours later" timing carries too much narrative weight | **UPHELD.** Dropped rather than hedged; the argument never needed it |
| m-3 | "The doctrine was written before the mechanisms existed" claims a temporal gap the evidence does not show; an adoption gap is both more accurate and more damning | **UPHELD.** §10 rewritten accordingly |
| m-4 | The AGENTS.md "upper bound" framing does not make the direction of bias explicit | **UPHELD.** §5.1 now states the sample is maximally enriched for adoption and the true rate is likely well below 50% |

**Pattern worth recording across all three rounds:** every reviewer produced at least one
confidently-stated false counter-claim about vendor behaviour — `fable` in round 1, and three
version/mechanism claims in round 3 — while also producing findings that materially improved
the report. Four of round 3's twelve findings were wrong on the facts and eight were right,
which is close to the 3-in-12 rate this project recorded on 2026-07-27. Verifying every factual
counter-claim against the primary source before acting is not optional overhead; it is what
separates the two groups.
