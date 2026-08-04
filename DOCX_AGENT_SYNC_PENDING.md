# Pending edits to `.opencode/agent/docx.md`

> **STATUS: ALL FOUR APPLIED, 2026-08-03.** This file is now a record of why each edit was
> made, not a to-do list. The skills side settled the same day (see
> `OPEN_ITEM_2_DECISION.md` §7), which unblocked item 2b — and changed it, as anticipated
> below, from a carve-out into a *strengthening*: with PREP step 2 compiled rather than
> hand-authored, "paste the blocks whole" became true without exception. Item 4's retraction
> is marked in place. Verification of the applied file: YAML frontmatter parses, ten bash
> permission entries, agent file 81 → 106 lines.

*Drafted 2026-08-03. Re-check each "Evidence" line against the skill files before reusing
any of this; if a skill moved, the reasoning moves with it.*

Baseline: `.opencode/agent/docx.md` as of mtime `2026-08-03 12:05:34`, 81 lines. It was
written *after* every skill file (11:58–12:04), so this is drift introduced by the agent
file itself, not a stale copy.

---

## 1. Wrong measured number in must-rule 1 — `3 of 6` → `6 of 6`

**Where:** `docx.md:39-40`.

**Now:**

> 1. **pandoc writes the document; officecli prepares and repairs it.** Never build with
>    `officecli --type equation` — it was measured to fail 3 of 6 real formulas.

**Should be:** `6 of 6`.

**Evidence.** `references/invariants.md` §6 (lines 76-78) is the constitution both skills
point at, and it records:

> six real display equations were fed to `officecli add --type equation`. It wrote one
> **empty** equation (`\left[ … y_i … \right]`), leaked literal `\big` into body text twice,
> and produced literal-LaTeX in 6 of 6 files. pandoc produced 0.

`SKILLS_CONVERSION_PLAN.md:297` agrees ("officecli leaked literal LaTeX on 6 of 6 formulas").
The `3 of 6` wording traces to `SKILLS_CONVERSION_PLAN.md:131`, i.e. the agent file inherited
a stale figure from the plan document instead of from the invariant. Per invariant §9's own
precedence rule, the measured source wins and the derived text is what needs fixing.

**Edit:** replace `fail 3 of 6 real formulas` with `produce literal LaTeX in 6 of 6 files
(pandoc: 0)`.

---

## 2. The role map is invisible to the agent — and must-rule 3 currently forbids authoring it

This is the largest gap. Two linked changes.

### 2a. `<template>.map.json` is never named

**Where:** the "Which skill" table, `docx.md:56-64`.

**Now** the table's second row reads `a content .md + a template (± contract)`.

**Problem.** `analyzing-docx-template/SKILL.md:29-36` draws the distinction explicitly:
`TEMPLATE_CONTRACT.md` is "prose for a reader", while `<template>.map.json` is "a file the
build executes". `building-docx-from-template/SKILL.md:21-23` lists the map as an input and
line 43 auto-discovers it beside the template. The agent file mentions the contract and never
the map, so nothing tells the operator that the executable half of the handoff exists.

**Edit:** add the map to the table's inputs and to the hand-off sentence at `docx.md:62-64`,
naming the convention (`<template>.docx` → `<template>.map.json`, found with zero
configuration) and the consequence of its absence (zero roles → a build that flattens the
template's direct formatting while every structural gate still passes).

### 2b. Must-rule 3 has no carve-out for PREP step 2

**Where:** `docx.md:43-48`.

**Now:**

> 3. **Paste the skill's blocks verbatim; do not improvise the pipeline.**

**Problem.** PREP is now two steps. Step 2 (`building-docx-from-template/SKILL.md:171-176`)
opens with "This part is **not** mechanical, so it is not in the block. … Write the JSON
yourself". A model applying must-rule 3 literally has two bad options: skip step 2 (no role
styles → the flattened-but-passing build of 2026-07-31 returns), or refuse to hand-author
JSON. Neither is what the skill asks for.

**Edit:** keep must-rule 3 and append a sentence naming the one exception by name — PREP
step 2, the role-style batch, which is authored from `map.json` and is deliberately not a
pasteable block. State that everything *else* is paste-whole.

**Blocked on:** the Open Item #2 decision. If the chosen design removes the hand-authoring
step (see `SKILLS_CONVERSION_REPORT.md` §7.2 and the follow-up experiments), 2b becomes a
*deletion* rather than a carve-out — must-rule 3 would then be true without exception. **Do
not apply 2b until that is settled.**

---

## 3. The measured `officecli load_skill` collision still has no must-rule

**Where:** missing entirely; belongs in the must-rules block at `docx.md:38-54`.

**Evidence.** Measured twice on 2026-07-31: the agent said "this falls under the
analyzing-docx-template skill", then ran `officecli load_skill word` and never invoked the
project skill. No `TEMPLATE_CONTRACT.md` was produced, and the follow-up build skipped step 1
of its own checklist. `officecli load_skill` is officecli's **own** bundled skill registry
(pptx, word, excel, word-form, academic-paper), reachable because the officecli MCP server is
registered globally in `~/.config/opencode/opencode.jsonc` and wraps the whole CLI as one
tool. The `word` skill it loads teaches a delivery floor that is actively wrong for a journal
manuscript — "H1 ≥ 18pt", "TOC when 3+ headings", "cover page ≥ 60% filled" — so loading it
is worse than loading nothing.

**Why the permission block cannot fix it.** `permission.skill` in both `docx.md:29-32` and
`.opencode/opencode.json` is inert here: the model never calls the `skill` tool. It reaches
`load_skill` through bash, which `"officecli *": allow` permits unconditionally.

**Edit:** add a must-rule naming `officecli load_skill` as forbidden, saying what it actually
is (officecli's registry, not this project's skills), and naming the first command to run
instead. If that proves insufficient on the target model, the fallback is to remove the
officecli MCP server and call officecli through bash only — which deletes the `load_skill`
surface rather than asking the model to avoid it.

**Status:** untested on `Qwen3.6-27B-GGUF` as of 2026-07-31; still untested.

---

## 4. Permission allowlist has dead entries and misses what the pasted blocks actually run

**Where:** `docx.md:11-22`.

**Dead after the conversion:**

| Entry | Why it is dead |
|---|---|
| `"bash .opencode/skills/*": allow` | `scripts/` now holds three `.lua` files only. They run **inside** pandoc's process via `--lua-filter`; nothing under `skills/` is ever invoked as bash. |
| ~~`"python3 *": allow`~~ | **Retracted 2026-08-03.** This looked dead — 1,206 lines of Python/Bash were retired and the shipped pipeline calls no Python. But the Open Item #2 decision makes `python3 -c` the JSON parser inside PREP's pasted block, because `jq` is **not installed on this machine** and `sed`/`grep` was measured to mis-parse the documented map schema. The entry is load-bearing; keep it. |

**Missing.** The PREP block (`building-docx-from-template/SKILL.md:53-165`) and the gate block
(`references/gates.md`) — both of which the agent is told to paste whole — invoke `unzip`,
`awk`, `sed`, `mktemp`, `cp`, `sort`, `uniq`, `cut`, `paste`, `tr`, `diff`, `wc`, plus process
substitution. None are allowlisted, so under `"*": ask` every paste prompts.

**Why it matters beyond tidiness.** It is not a correctness bug. But it turns "paste the block
whole" into a friction wall on an unattended run, and shortening a block to get past friction
is precisely the failure must-rule 3 exists to prevent.

**Edit:** drop the two dead entries; decide whether to allowlist the read-only shell utilities
the two blocks use, or to leave `"*": ask` and accept the prompts. Note that `cp`, `mktemp`
and `sed` are writes, so a blanket allow is not obviously correct — this one is a judgement
call, not a mechanical fix.

---

## Application order

1 and 4 are independent and safe to apply at any time. 3 is independent but should be
validated against the target model afterwards. **2b must wait for the Open Item #2 decision**;
2a can go in with 1 regardless, since the map exists either way.
