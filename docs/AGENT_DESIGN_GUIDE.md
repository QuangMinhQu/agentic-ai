# Agent Design Guide

*Derived from D7 (`research-reports/agents-industry-report.md`), 2026-07-30. Every rule
carries its evidence basis. Read the honesty note before adopting anything.*

**Honesty note.** No industry A/B measurement of custom agent-definition efficacy was found
(D7 §9.1). So the rules below split into two kinds, and they are labelled:

- **`[MECH]`** — derived from a documented harness mechanism. If the mechanism exists, the
  rule holds by construction. These are safe.
- **`[MEASURED]`** — grounded in the D7 corpus measurement of 2,118 real definitions. Tells
  you what the field does, which is not the same as what works.
- **`[JUDGEMENT]`** — my inference. Weakest tier. Argue with it.

Executable companion: `experiments/lint_agents.py` checks a directory of agent files against
every `[MECH]` rule here and reports the D7 defect classes. Prose is not a gate; run the
linter.

---

## 0. The one rule that matters most

> **Fan out over reading and judging. Keep writing on one thread.** `[JUDGEMENT]`,
> on `[MECH]` + `[FIELD]` evidence

**Nothing in the harness enforces this. You have to.** That is why the label is
`[JUDGEMENT]`: the rule is an architectural discipline, and the only mechanism that makes it
structural for a *writing* agent is `isolation: worktree` (§3) or a `PreToolUse` hook that
rejects writes outside an owned path (§7). Agent teams in particular have **no** worktree
isolation between teammates, and the documented remedy is to "break the work so each teammate
owns a different set of files" — by hand.

What makes it the strongest rule available anyway is that two rival doctrines converged on it
independently, and three vendors then built *around* it:

- Cognition's "Don't Build Multi-Agents" (2025-06) and its "Multi-Agents: What's Actually
  Working" follow-up (2026-04, the "single writer" principle), against Anthropic's
  pro-multi-agent guidance (2026-01). `[FIELD]`
- Claude Code's built-in `Explore` and `Plan` agents are read-only, Write and Edit denied.
  `[MECH]`
- Dynamic workflow scripts have no filesystem or shell access at all: "Agents read, write,
  and run commands. The script coordinates the agents." `[MECH]`
- opencode's built-ins split the same way: `explore`/`scout`/`plan`/`summary` read, `build`
  writes. `[MECH]`

Practical form: any number of reviewers, researchers, verifiers, critics, planners in
parallel — **one writer per file at any instant, enforced by you.**

---

## 1. Choose the primitive before you write a word `[MECH]`

Most bad agent design is a good agent file in the wrong primitive. Decide with this, not with
"how parallel does this feel":

| Question | Answer → primitive |
|---|---|
| Would this side task flood my main context with output I'll never re-read? | **Subagent** |
| Do I want to hand off independent tasks and check back later? | **Background session** (`claude agents`) |
| Must the workers talk to *each other*, challenge findings, share a task list? | **Agent team** (experimental, off by default) |
| Is the job too big for turn-by-turn judgment, or does it need results cross-checked against each other? | **Dynamic workflow** (script holds the plan) |
| Do I just want a reusable procedure in the *current* context? | **Skill, not an agent** |
| Is it a quick question about what's already in context? | Neither — `/btw` |

The discriminator the vendor uses is **who holds the plan**: Claude turn-by-turn (subagents),
a lead agent turn-by-turn (teams), or a script (workflows). Intermediate results live in a
context window for the first two and in **script variables** for the third — which is why a
workflow is the only option whose cost doesn't grow with the number of agents in your main
context.

**Budget numbers to design against** (Claude Code, 2026-07): 200 subagents/session, 20
concurrent, nesting depth 3 (a number the vendor has changed twice: 5 → 1 → 3 — do not build
on deep trees). Teams: start at 3–5 teammates, 5–6 tasks each; "three focused teammates often
outperform five scattered ones." Workflows: 16 concurrent, 1,000 per run, advisory warning
above 25 agents or 1.5M projected tokens, default size guideline `medium` (<15 agents).

Cost: multi-agent runs "typically use 3–10× more tokens than single-agent approaches for
equivalent tasks" (Anthropic, vendor estimate, method unpublished). Anthropic also reports
teams finding "improved prompting on a single agent achieved equivalent results" to elaborate
multi-agent architectures. **Start single. Escalate on evidence, not on aesthetics.**

---

## 2. Declare which execution contract you wrote for `[MECH]`

The same file means different things depending on how it is run, and no definition in the
2,118-file corpus says which one it assumes:

| | Subagent (default) | Main session (`--agent`) | Team teammate |
|---|---|---|---|
| Body | *is* the system prompt | **replaces** the harness system prompt | **appended**, doesn't replace |
| Conversation history | never crosses; only the Agent tool's prompt string does | full session | never crosses; gets the lead's spawn prompt |
| CLAUDE.md hierarchy | **loaded** by the harness (not passed by the parent) | loaded | loaded |
| git-status snapshot | loaded (from the parent session's start) | loaded | loaded |
| `AskUserQuestion` | **removed** | available | available |
| Background tool filter | applies (background is the default since v2.1.198) | n/a | n/a; an in-process teammate's own subagents cannot run in the background at all |
| `skills:` / `mcpServers:` | applied | applied | **ignored** — teammates load skills and MCP servers from project/user settings |
| `permissionMode:` | honoured unless the parent is on `bypassPermissions`/`acceptEdits`/`auto` | honoured | **ignored** — all teammates start on the lead's mode |
| `Agent(a, b)` type allowlist | type list **ignored** | enforced | n/a |
| `memory:` / `isolation:` / `maxTurns:` / `background:` | honoured | honoured | **not documented either way** — do not rely on them |

Two further cases exist and are easy to miss: a **plugin-provided** subagent has
`permissionMode`, `mcpServers` and `hooks` **ignored** (documented explicitly), and a
**CLI/SDK-defined** agent passed via `--agents` JSON takes the same fields but supplies the
system prompt as a `prompt` key instead of a markdown body.

**Rule:** put one line at the top of the body — `Runs as: subagent` (or `main session`, or
`teammate`) — and design to that column only. If it must run in two, write two files. Where
the table says "not documented either way," that is a real gap in the vendor docs as of
2026-07-30, not a shorthand: treat those fields as unavailable in that mode until you have
tested it yourself.

---

## 3. Spend your budget on the four fields nobody uses

**The measurement `[MEASURED]`.** Corpus adoption: `permissionMode` **0.0%**, `hooks`
**0.0%**, `mcpServers` **0.0%**, `background` **0.0%**, `skills` 0.05%, `memory` 0.8%,
`disallowedTools` 1.0%. Mean fields per agent: 3.32 of 16. Meanwhile 43.4% grant every
available tool by omitting `tools`, and 63.9% of those that *do* restrict still grant `Bash`.

**The recommendation `[JUDGEMENT]`.** That is where I think the leverage is, because these
four fields are the entire governance surface and nothing else in the format can substitute
for them. The field descriptions below are `[MECH]`; the priority ordering is my argument.

- **`permissionMode`** — what the agent may do without asking. Use `plan` for anything that
  should never write. Note a parent on `bypassPermissions` or `acceptEdits` overrides you.
- **`hooks`** — the only *hard* gate. Prose cannot stop a tool call; a `PreToolUse` hook
  exiting 2 can. This is how you write a real safety gate (see §7).
- **`mcpServers`** — scope external reach to this agent instead of the whole session; inline
  definitions connect at start and disconnect at finish.
- **`background`** — set `true` when the agent should never block, or leave unset and *know*
  that background is the default and the tool filter shrinks accordingly.

Plus three high-value optional fields the corpus ignores:
- **`memory: project`** — a persistent directory, `MEMORY.md` auto-injected (first 200 lines
  or 25 KB), Read/Write/Edit auto-enabled. This is the shipped answer to "my agent should
  learn." `project` is the vendor-recommended scope. Note it depends on auto memory being on:
  with `autoMemoryEnabled` off or `CLAUDE_CODE_DISABLE_AUTO_MEMORY` set, the field has no
  effect at all.
- **`isolation: worktree`** — an isolated repo copy, branched from your default branch rather
  than the parent's `HEAD`, auto-cleaned if the agent changes nothing. **This is the only
  mechanism that makes §0's single-writer rule structural for a writing agent.**
- **`maxTurns`** — "maximum number of agentic turns before the subagent stops." The cheapest
  runaway cap there is, and the only bound you control per agent rather than per session; the
  session-wide caps (200 spawns, 20 concurrent, depth 3) do not limit how long one agent
  churns.

**Anti-rule `[MEASURED]`:** don't invent fields. 27.2% of the corpus carries at least one
field the harness never reads, across 44 invented names — `emoji` (12.7%), `category` (6.6%),
and `allowedTools` (1.6%), which is a real field name from the *slash-command* schema, so
those agents believe they are restricted and are not.

---

## 4. The `description` field is a router contract, not a bio `[MECH]` + `[MEASURED]`

It is the only part of the definition that is always resident, and its documented job is
"when Claude should delegate to this subagent." Corpus median is 178 chars / 23 words, and
**81.5% contain no trigger language at all** — they describe a role and leave selection to
inference.

- Write **when to fire**, not **who the agent is**. Conditions, inputs, and the boundary
  against neighbouring agents.
- The vendor's documented lever for eager delegation is literal: *"include phrases like 'use
  proactively'"*. Only 17.0% of the corpus does.
- Keep it one to three sentences. Do **not** embed multi-line `<example>` blocks: that
  pattern produced frontmatter a YAML parser rejects in 61 corpus files (32 of 32 in one
  well-known collection, PyYAML: `mapping values are not allowed here`), and it inflates the
  always-resident field to a measured 1.9× the corpus median. Both registries that index
  these files run `gray-matter`/js-yaml and reject the same construct.
- If you want examples, put them in the body, where they cost nothing until the agent fires.

---

## 5. Body budget: 100–200 lines for a specialist `[MEASURED]` + `[JUDGEMENT]`

Corpus agent bodies: median **154 lines** (~1,477 est. tokens), p25 66, p75 281; the modal
bucket is 100–199 (25.3%). Skill bodies in the same corpus have an **identical** median of
154 lines, and D6 independently argued 100–200 lines for methodology skills.

Extracted production *harness* prompts (33 shipped products, provenance-caveated) run a
median of 4,470 tokens / 223 lines, up to 30k tokens. So:

> **A primary agent carries the whole operating manual. A delegated specialist carries only
> its one task.** A 400-line specialist is usually a primary-agent prompt in the wrong slot.

The mechanical reason is §6: the harness's manual does not reach a subagent, but neither does
the conversation — so length spent re-explaining general competence is wasted, while length
spent on *this task's* contract is not.

What earns lines in a specialist body: the output contract, the stop condition, the
verification step, and the failure/escalation path. What does not: identity prose, generic
best-practice lists, and coordination narrative (§8).

---

## 6. Put the facts in the delegation prompt, not the definition `[MECH]`

> "The only content you pass from parent to subagent is the Agent tool's prompt string, so
> include any file paths, error messages, or decisions the subagent needs directly in that
> prompt."

A subagent sees: its own prompt + environment details, the delegation message, the CLAUDE.md
hierarchy, a git-status snapshot, preloaded `skills`, and a sibling roster (only if
`SendMessage` is in its tools). It does **not** see conversation history, output style, or the
main conversation's auto memory. Its context window is sized by **its own** model — delegating
to Haiku hands the task a smaller window.

Consequences worth designing for:
- Never write "as discussed above" or "the file we were editing" in an agent body.
- A definition cannot compensate for a thin delegation prompt. If the caller is you, name the
  paths, the error text, and the decision already made.
- The built-in `Explore` and `Plan` agents are the **only** subagents that skip CLAUDE.md and
  git status, and that cannot be changed. If a project rule must reach them, restate it in
  the delegation prompt.

---

## 7. Tool scoping, correctly `[MECH]` + `[MEASURED]`

**Verify every tool name against the current inventory.** 10.7% of corpus definitions with a
`tools:` line name at least one tool the harness cannot resolve — `LS` alone appears in 106
files; 198 name the tool the permissions doc now calls "the legacy `MultiEdit`"; one grants
`TeamCreate`/`TeamDelete`, which "no longer exist." A partially-stale list is **silently
narrowed**; only a fully-unresolvable list refuses to launch. So these agents run quieter and
weaker than their authors think, with no error.

**Know the two filters** (lists as of the 2026-07-30 contract; the linter holds the
machine-readable copy, so re-check it rather than trusting this prose after a harness update).
Removed from *every* subagent regardless of your list:
`AskUserQuestion`, `EndConversation`, `EnterPlanMode`, `ScheduleWakeup`, `TaskOutput`,
`WaitForMcpServers`, `Workflow`; `ExitPlanMode` unless `permissionMode: plan`; `Agent` at the
depth limit. And because **background is the default**, a background subagent keeps only these
19 built-ins (plus all MCP tools): `Read`, `Grep`, `Glob`, `Bash`, `PowerShell`, `Edit`,
`Write`, `NotebookEdit`, `WebFetch`, `WebSearch`, `TodoWrite`, `Skill`, `ToolSearch`,
`EnterWorktree`, `ExitWorktree`, `Monitor`, `TaskStop`, `SendMessage`, `Artifact`. The same
definition therefore resolves to different tools in foreground and background.

**Pick one of the two strategies deliberately; don't stack them.**

- **Allowlist (`tools:`)** — tightest. It also excludes every MCP tool and every tool added to
  the harness later, which is usually what you want for an agent with a narrow job.
- **Denylist (`disallowedTools:`)** — use when you mean "the whole pool except these."
  `disallowedTools: Write, Edit` keeps Bash, MCP tools and future tools.

If both are set, `disallowedTools` is applied first and `tools` is resolved against what
remains, so a tool named in both is simply gone. That means **adding `disallowedTools: Write,
Edit` on top of an allowlist that already omits Write and Edit does nothing** — it reads as
belt-and-braces and is in fact dead configuration. Choose the strategy that matches your
intent and write only that one.

**Write a real gate, not a prose gate.** 5.0% of the corpus instructs the agent to ask the
user something — including pentest agents whose entire authorization gate is *"Ask the user to
declare the authorized scope."* `AskUserQuestion` is removed from every subagent, so that gate
cannot fire. The mechanism that does:

```yaml
---
name: db-reader
description: Execute read-only database queries. Use when a task needs SQL SELECTs only.
tools: Bash
permissionMode: plan
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./scripts/validate-readonly-query.sh"   # exit 2 blocks the call
---
```

**This gate fails open, so treat `chmod +x` as part of the gate.** The vendor's own wording:
"On macOS and Linux, make the script executable, or the hook fails instead of blocking
anything." A hook script that cannot be executed does not block the tool call — it just
fails, and the command runs. Check the executable bit in CI alongside the agent files, and
prefer a script that exits 2 on anything it does not positively recognise, rather than one
that exits 2 only on a blocklist of patterns.

---

## 8. Don't claim coordination you didn't grant `[MEASURED]`

The most common H2 heading in the entire corpus is **"Communication Protocol" (13.0%)**, and
**"Integration with Other Agents"** appears in 10.4%. 22.9% of definitions carry a
coordination section — and **1.4% of those** contain any delegation mechanism. Corpus-wide,
0.7% of bodies mention the delegation tool; 9.6% of tool-restricting agents grant it.

- If an agent should delegate: put `Agent` in `tools` and say what it may spawn. Note that
  the `Agent(worker, researcher)` type allowlist is enforced **only** for an agent running as
  the main thread; inside a subagent definition the type list is ignored.
- If it should not: omit `Agent`, and **delete the coordination section**. Subagents report
  only to their caller and cannot message peers unless `SendMessage` is granted and a sibling
  roster exists.
- If workers genuinely must talk to each other, that is an agent team — a different
  primitive, with its own limits (no nested teams, fixed lead, no worktree isolation).

---

## 9. Model tiering `[MEASURED]` + `[MECH]`

Corpus: `model` absent 48.3% (⇒ `inherit`), `sonnet` 25.1%, `opus` 8.0%, **`haiku` 3.3%**, and
**6.5% pin the dated ID `claude-sonnet-4-20250514`** — a May-2025 pin still shipping in July
2026.

- Cost control by model routing is one of five reasons the vendor gives for subagents
  existing, and it is the least-used field value in the corpus. Read-heavy fan-out (search,
  triage, log-scraping) is where a cheap tier belongs.
- Use aliases (`haiku`, `sonnet`, `opus`, `fable` — all four are documented aliases) or
  `inherit`, **never a dated model ID**. A dated pin is a slow-acting bug: the file keeps
  working, on an increasingly old model, and nothing tells you.
- **Separately** — and this applies to *any* value, alias or ID — a `model` outside your
  organisation's `availableModels` allowlist is **silently skipped** and the agent runs on the
  inherited model instead. Aliases do not protect you from this. If your org restricts models,
  check every agent's `model` against that policy; a definition that names an excluded model is
  configuration that looks effective and isn't.
- Resolution order, so you know who wins: `CLAUDE_CODE_SUBAGENT_MODEL` env → per-invocation
  parameter → frontmatter → main conversation.
- Overriding a built-in: a user/project agent named `Explore` replaces the built-in and keeps
  its own `model`, which is the documented way to force exploration onto a cheaper tier.

---

## 10. Treat subagent output as untrusted `[MECH]` + `[SEC]`

The harness already does. Since v2.1.210 every subagent's final report is scanned before the
parent reads it, because the subagent may have read files, web pages, or command output
nobody reviewed. The scan inserts a backslash into text imitating harness output and prepends
a marker line when a report imitates `<system-reminder>` or mentions `bypassPermissions`. Its
documented limit: *"The scan doesn't judge whether content is malicious… It isn't a substitute
for restricting what a subagent can reach."*

- The trust boundary is the delegation boundary. Scope reach with `tools`, `disallowedTools`,
  `mcpServers`, `permissionMode` — not with instructions in the body.
- Peer messages are untrusted too: a teammate "cannot approve a permission prompt or supply
  consent on your behalf," and auto mode treats a relayed approval claim as untrusted input.
- An agent that reads the open web should not also hold write tools. That is the single
  cheapest structural mitigation available, and it is the same shape as §0.

---

## 11. Reference template

```markdown
---
name: schema-migration-reviewer
description: >-
  Use when a diff touches database migrations, schema files, or ORM models.
  Reviews migration safety (locks, backfills, rollback) and reports findings only.
  Use proactively before any migration merges.
tools: Read, Grep, Glob, Bash
model: sonnet
permissionMode: plan
memory: project
maxTurns: 25
color: yellow
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./scripts/allow-readonly-psql.sh"
---

Runs as: subagent. You review, you never write.

## Task contract
Input: a list of changed migration files, supplied in the delegation prompt.
Output: a findings list, most severe first. Each finding: file:line, the failure
scenario (concrete inputs → wrong outcome), and the smallest safe fix.
If nothing is wrong, say so in one line. Do not restate the diff.

## Method
1. Read each migration end to end before judging any of it.
2. For each: does it take a long lock? does it backfill in one statement?
   is it reversible? does it match the ORM model in the same change?
3. Check your agent memory for patterns already seen in this repo.

## Stop condition
Report after every changed file has been read. Never propose a fix you have not
traced to a specific line.

## Memory
Record recurring migration mistakes in this repo and the conventions the team
actually follows, so later reviews start from them.
```

Why each choice:

- **`tools:` allowlist, and no `disallowedTools`.** The allowlist already excludes Write and
  Edit, so a denylist on top would be dead configuration (§7). It also excludes MCP tools,
  which is correct here: this agent needs no external systems. If you wanted the whole pool
  minus writes — say, so the agent keeps your MCP tools — you would drop `tools:` entirely and
  write `disallowedTools: Write, Edit` instead. One or the other, never both.
- **`permissionMode: plan`** makes read-only structural rather than advisory. Note the parent
  can still override it, and it is ignored if this file runs as a team teammate (§2).
- **`memory: project`** makes the agent improve across sessions and is shareable via version
  control.
- **`maxTurns: 25`** caps a runaway; no session-wide limit does this.
- **`hooks.PreToolUse` on `Bash`** because `Bash` is granted: `permissionMode: plan` and a
  prose instruction are not enough to keep a shell read-only. The script must be executable or
  the gate fails open (§7).
- **The body** declares its execution contract, an output contract, and a stop condition
  instead of a persona.
- **No "Integration with Other Agents" section**, because `Agent` is not granted (§8).

---

## 12. Anti-patterns, with the rate at which the field actually commits them `[MEASURED]`

| Anti-pattern | Corpus rate | Fix |
|---|---:|---|
| No `tools` field → inherits everything | 43.4% | Allowlist, or `disallowedTools` |
| No governance field at all (`permissionMode`/`hooks`/`mcpServers`/`background`) | ~100% | §3 |
| Description with no trigger condition | 81.5% | §4 |
| Coordination section with no delegation mechanism | 22.9% carry one; 98.6% of those have none | §8 |
| Invented frontmatter field the harness ignores | 27.2% | §3 anti-rule |
| Unresolvable tool name (`LS`, `MultiEdit`, …) | 10.7% of files listing tools | §7, run the linter |
| Dated model pin | 6.5% | Alias or `inherit` |
| Prose safety gate that cannot fire (`AskUserQuestion`) | 5.0% | `hooks` + `permissionMode` |
| Frontmatter a YAML parser rejects | 2.9% | §4 |
| `haiku` for read-heavy fan-out | used by 3.3% | §9 |
| One template repeated N times and called "100+ agents" | one collection: 137 files, 99% share a single heading signature | Write fewer, differently |

---

## 13. Before you ship

```bash
python3 experiments/lint_agents.py .claude/agents          # or any directory
```

Then, manually, the three things a linter cannot check:

1. **Does the description say when to fire, in words distinct from every sibling agent?**
2. **Does the body have an output contract and a stop condition?**
3. **Is there exactly one writer for any file this agent's work touches?**

And the honest caveat, restated: nothing in this field has been A/B measured. Rules marked
`[MECH]` hold because the mechanism exists. Rules marked `[MEASURED]` describe practice.
Rules marked `[JUDGEMENT]` are arguments. Treat the third tier accordingly.
