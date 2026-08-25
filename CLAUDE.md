# agentic-ai

ARIS research project. Created 2026-07-27.

## Run Defaults

Apply these unless the invocation overrides them:

```
effort: balanced          # lite | balanced | max | beast
assurance: draft          # raise to submission only right before a real deadline
AUTO_PROCEED: true        # do not stop at gates; keep going unattended
human checkpoint: false
language: en              # ALL artifacts (reports, wiki, LaTeX, JSON) in English
                          # EXCEPT the DOCX/PowerPoint skill families — see below
reviewer: codex           # default gate = codex; Perplexity = human gate; Gemini = fallback
```

`reviewer: codex` is compatible with `AUTO_PROCEED: true`: codex runs
non-interactively and never blocks on a human. Perplexity does block, so it is
now reserved for judgements that need a view from outside this repo.

Conversational explanation to the user is in **Vietnamese**; every file written to
disk is in **English**. Never mix the two inside an artifact.

### Exception — the office-document skill families are Vietnamese

Written 2026-08-25. `skills/powerpoint/`, `.claude/skills/analyzing-docx-template/`,
`.claude/skills/building-docx-from-template/`, their agent files
(`.claude/agents/docx.md`, `.opencode/agent/docx.md`), `.opencode/README.md`, and
**every artifact those skills produce** are written in **Vietnamese**. Do not
"fix" them back to English.

The frozen tokens inside them stay ASCII English because they have consumers
outside the prose: skill ids and directory names, artifact filenames, verdict
tokens (`QUALIFIED`, `UNSUPPORTED`, `QA VERIFIED`, `NOT RUN`, …), authority modes
(`strict-slot`, `hybrid-scaffold`, `managed-manuscript`), policy YAML keys and
enums, gate numbers, and the OfficeCLI/OOXML surface. The full table is
`docs/SKILLS_VI_GLOSSARY.md`; `tools/check_skill_translation.py` fails the build when
a translation drops one.

The rest of the repo — research reports, plans, experiment logs, LaTeX — is
unaffected and stays English.

## Reviewer Routing — CODEX IS INSTALLED (supersedes the ARIS block below)

Written 2026-08-18, deliberately **outside** the `ARIS:REVIEWER-ROUTING` markers
so `install_aris.sh` cannot overwrite it. Where this section and the block below
disagree, **this section wins**.

**`codex` is installed and is the default reviewer.** It arrived with the
`openai.chatgpt` VS Code extension; the binary lives inside the extension
directory, so `~/.local/bin/codex` is a shim that resolves it by glob (extension
updates change the version suffix). Verified working 2026-08-18: resolved model
`gpt-5.6-terra`, `model_reasoning_effort = high`, and it read this file's own
contents back correctly.

Two entry points, both real:

| Entry point | When |
|---|---|
| `mcp__codex__*` — registered at user scope (`claude mcp add codex -- codex mcp-server`) | Preferred, whenever the tools are present in the session. Skill instructions naming `mcp__codex__codex` / `codex-reply` now resolve for real — do **not** redirect them. |
| `codex-advise new \| reply \| review` via Bash | When the MCP tools are not loaded. MCP tools only appear at session start, so a codex registered mid-session is Bash-only until restart. |

`codex-advise` keeps one thread per working directory under
`~/.local/state/codex-advise/`. `new` opens a thread, `reply` continues it,
`review` wraps `codex review` (`--uncommitted`, `--base <branch>`). Pass `-` as
the prompt to read from stdin — the safe way to send anything with quotes or
newlines. Underneath it is `codex exec` / `codex exec resume <session-id>`;
note that flags go **before** the `resume` subcommand, or as `-c key=value`.

### Which lane

| Situation | Lane |
|---|---|
| **Any review of things in this repo** — code, plans, experiment logs, build outputs, a one-off gate | **codex** — the default. It reads the tree itself. |
| Judgement needing a view from **outside** the repo — literature, venue, novelty, prior art — or a second opinion on a codex verdict | **Perplexity** (`mcp__manual_review__review`); warn the user it blocks |
| User passes `— reviewer: gemini`, or asks for speed over rigour | Gemini |
| codex unavailable (extension removed, auth expired, call fails) | Gemini, and say so out loud |
| `difficulty: nightmare` | Now **available** on the codex lane — it can browse the repo. Do not downgrade automatically. |

### Passing artifacts to the reviewer

**codex opens files itself.** Give it absolute paths and a review objective;
inlining whole files at it is wasted context. Sandbox defaults to `read-only`,
so it cannot modify the working tree.

**Perplexity and Gemini cannot.** For those two lanes only, the inline-verbatim
rule in the ARIS block below still applies in full.

### What did NOT change

Reviewer independence, tracing to `.aris/traces/`, reporting the reviewer that
**actually** judged with its resolved model id, never substituting a Claude
subagent for a reviewer, and **verifying findings before applying them** — all
still binding, on every lane including codex. Codex reads real code so it
fabricates less about this repo, but it fabricates citations and venues like any
other model.

<!-- ARIS:REVIEWER-ROUTING:BEGIN -->
## Reviewer Routing — BINDING OVERRIDE

> **STALE as of 2026-08-18.** This block was generated when codex was absent. Its
> claim that codex "is NOT installed and never will be" is false — see the
> section immediately above, which supersedes it. Everything here about Perplexity
> and Gemini mechanics, tracing, and finding-verification still governs those two
> lanes.

**Default reviewer = Perplexity Pro via `manual_review`.** Gemini is the
unattended lane and the fallback, not the default. Executor = Claude (this
session); the reviewer is always a different model family, so either lane is a
valid `review_independence: cross-model`.

### Unattended lane

A manual review blocks until a human pastes an answer. That is incompatible with
`AUTO_PROCEED: true` running unwatched, so:

- **Multi-round loops that cannot use codex go to Gemini.** Before starting one,
  state in a single sentence which lane this run is on and why.
- If the user is present and explicitly wants Perplexity for every round, honour
  it — but tell them each round will stop for them.
- **Never let the lane silently differ from what is reported.** The report body
  and the run JSON must name the reviewer that actually judged, plus its resolved
  model id. Writing "Perplexity" for a run Gemini graded is a fabricated gate.

### Passing artifacts to the Perplexity and Gemini lanes

**Neither of those two can open files on disk** — the Gemini bridge is API-based
and Perplexity is a browser on another machine. Reviewer independence
(`skills/shared-references/reviewer-independence.md`) holds in full for both, so:

- Inline the **complete, verbatim** text of every artifact the reviewer must
  judge, inside a fenced block headed by its absolute path.
- **Never** summarize, paraphrase, excerpt "the important parts", pre-diagnose,
  or state what changed since the last round. Those are the exact failures the
  protocol forbids — being unable to hand over a path is not a licence to hand
  over your own reading of the file.
- Too large for one call? Split across sequential calls by whole files or whole
  sections, or ask for a scoped review of named files. Never compress by
  summarizing. On the Perplexity lane, past ~18,000 characters use
  `aris-manual-review save` and have the user attach the file instead of pasting.
- Still pass role, review objective, venue constraints and structural metadata
  as usual.
- `model_reasoning_effort` / `config` are Codex-only knobs — drop them on these
  two lanes; neither honours them. On the codex lane they are real: pass them
  with `-c`, and do not report a reasoning tier you did not actually set.

### Failure handling

- **codex lane** — auth expired → `codex login`; installation looks broken →
  `codex doctor`; shim reports no extension found → the `openai.chatgpt`
  extension was removed or renamed. Fall back to Gemini and say so.
- **Perplexity lane** — no response, user says skip, or the call times out →
  fall back to Gemini, announce the switch, and record the real reviewer. Do not
  re-fire the manual call in a loop.
- **Gemini lane** — `429` / quota exhausted → retry once after a pause, then
  offer the Perplexity lane. Bridge down or key missing → tell the user to run
  `aris-reviewer-key`. Emit `BLOCKED` / `ERROR` per
  `shared-references/assurance-contract.md`.
- All three lanes down → stop and report `REVIEW_UNAVAILABLE`. Do not proceed as
  if a gate had passed.
- **Never substitute a Claude subagent for the reviewer and call it review.**
  Claude judging Claude is same-family: if it is the only option left, label the
  run `review_independence: same-family` + `acceptance_status: provisional` and
  say so in the report body, not just in JSON.
- Trace every reviewer call to `.aris/traces/<skill>/<date>_run<NN>/` per
  `shared-references/review-tracing.md`, recording the resolved model id.

### Verify findings before applying them

Reviewers hallucinate, and a confident bibliographic correction is the easiest
thing to get wrong. Before acting on any reviewer finding that asserts a fact —
a venue, an author order, a date, or a counter-citation that supposedly refutes
the artifact — **check it against a primary source**. Record accepted vs.
rejected findings in the artifact's review log with the reason. Observed rate on
2026-07-27: three of twelve findings were wrong, one of them a fully fabricated
arXiv ID offered as a refutation.
<!-- ARIS:REVIEWER-ROUTING:END -->

<!-- ARIS:MANUAL-REVIEW:BEGIN -->
## Manual Review — Perplexity Pro (the human gate, no longer the default)

> **Header stale as of 2026-08-18:** codex is the default reviewer now. Reach
> this lane by asking for it, or when the judgement needs a view from outside
> the repo. The mechanics below are all still correct.

The `manual_review` MCP is registered on this machine (browser mode, port 17900).

Call `mcp__manual_review__review` (new thread) / `mcp__manual_review__review_reply`
(same `threadId`). **The call blocks until the human pastes the answer back —
that is the design, not a hang.** Do not abandon it, do not substitute a Claude
subagent, do not guess what the reviewer would have said. Wired skills:
`/research-review`, `/auto-review-loop`, `/experiment-audit`, `/proof-checker`,
`/rebuttal`, `/idea-creator`.

**Before firing the call, tell the user it is about to block** and what they will
need to do, so a long Perplexity round-trip is not mistaken for a stall.

**The prompt must be self-contained.** Perplexity cannot read this filesystem, so
inline every artifact **verbatim** under its absolute path — the same rule as the
Gemini bridge above. `/experiment-audit`'s stock prompt only lists file *paths*:
inline the contents of those files too, or the audit is theatre.

**Say this to the user each time before the call blocks:** pin a **non-Claude**
model — GPT-5.6 for audits; **never Sonnet 5** (Claude judging Claude voids the
gate); Gemini 3.1 Pro adds nothing the bridge does not already give. Web/globe
toggle OFF at thread start. `Best` / `Research` auto-modes are forbidden — they
can route to Claude silently.

Mechanics are handled by the `aris-manual-review` helper, run from the project
root: bare (status + a warning when the prompt is too long to paste safely),
`copy`, `save` (write the prompt to a file to ATTACH — use this once it is
large), `submit <file>`, `open` (reopen a closed tab).

Record `review_independence: cross-model` **and** the model named in the
`Reviewed by:` line of the answer. A manual verdict with no named model is
`acceptance_status: provisional`, per `shared-references/acceptance-gate.md`.
<!-- ARIS:MANUAL-REVIEW:END -->

<!-- ARIS:COMPUTE:BEGIN -->
## Compute Environment — NO GPU

```
gpu: none
compute: local CPU only (WSL2 on Windows)
remote server: none
```

- There is **no CUDA device, no remote GPU box, no cloud GPU account.**
  `nvidia-smi` does not exist. `torch.cuda.is_available()` is `False`.
- `/vast-gpu`, `/serverless-modal`, `/qzcli`, `/experiment-queue`,
  `/system-profile` are **not installed** — do not propose them.
- When planning experiments (`/experiment-plan`, `/experiment-bridge`,
  `/run-experiment`): every experiment must be **CPU-feasible on one laptop** —
  small models, subsampled datasets, few seeds, short runs. Prefer analytical or
  synthetic-data experiments, published-checkpoint inference, and re-analysis of
  released results over anything that needs training from scratch.
- If a plan genuinely cannot be validated on CPU, **say so explicitly and
  propose a scaled-down proxy**. Do not silently write a plan that assumes GPUs,
  and do not report a result that was never run.
- Long jobs: run in the background and poll; there is no `screen`/`tmux` remote
  session to attach to.
<!-- ARIS:COMPUTE:END -->

## Machine Facts

- Python: `python3` = 3.13.12 (conda base at `~/miniconda3`); `requests`, `bs4`, `yaml`, `numpy`, `pandas`, `matplotlib` available
- LaTeX: not installed — run 'aris-latex' before /paper-writing
- ARIS repo: `/home/minhquang/auto-claude-code-research-in-sleep` (skills under `.claude/skills/` are symlinks into it — never edit them)
- Helper scripts: `.aris/tools/` → `/home/minhquang/auto-claude-code-research-in-sleep/tools/`
- Update skills: `cd /home/minhquang/auto-claude-code-research-in-sleep && git pull && cd <this project> && bash /home/minhquang/auto-claude-code-research-in-sleep/tools/install_aris.sh`

## Where Things Go

`IDEA_REPORT.md` · `EXPERIMENT_PLAN.md` · `EXPERIMENT_LOG.md` · `NARRATIVE_REPORT.md`
at project root; `paper/` for LaTeX; `research-wiki/` for accumulated knowledge;
`.aris/traces/` for reviewer transcripts. Full contract: `/home/minhquang/auto-claude-code-research-in-sleep/AGENT_GUIDE.md`.
## ARIS Skill Scope — UNINSTALLED

**As of 2026-08-17 no ARIS skill is installed in this project.** All 63 symlinks
under `.claude/skills/` were removed at the user's request. The only skills left
there are this project's own: `analyzing-docx-template` and
`building-docx-from-template`.

So: do not invoke `/research-review`, `/experiment-audit`, `/idea-creator`,
`/research-wiki`, `/paper-writing`, or any other ARIS slash command — they no
longer resolve. If a task genuinely needs one, say it is uninstalled and ask
before reinstalling; do not silently substitute built-in tools and report the
result as if a skill had run.

Nothing in the ARIS repo was deleted — only the links into it. The manifest of
what used to be installed is still at `.aris/installed-skills.txt`, and the whole
set can be restored with:

```
cd /home/minhquang/auto-claude-code-research-in-sleep && git pull
cd /home/minhquang/research/agentic-ai
bash /home/minhquang/auto-claude-code-research-in-sleep/tools/install_aris.sh
```

That installer rewrites this section, so re-running it undoes this note too.

The reviewer routing above still applies — `codex`, `manual_review` and
`gemini_review` are MCP servers, independent of the skills, and remain available.
`codex` is additionally reachable as a plain CLI via `codex-advise`, which needs
no skill and no MCP.
