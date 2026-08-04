# OpenCode setup for this workspace

This workspace is used by two agents with **deliberately separate skill sets**:

| Harness | Skills | Where |
|---|---|---|
| **VS Code / Claude Code** | the ARIS research skills (63 installed, 62 with a `SKILL.md`) | `.claude/skills/` |
| **OpenCode** | exactly 2 docx skills | `.opencode/skills/` |

They must not bleed into each other. OpenCode discovers `.claude/skills/` on its own and
that cannot be turned off, so the separation rests entirely on `permission.skill` — set in
two places, and **order-sensitive**. See "How ARIS skills are kept out" below before
touching either file.

## Files

```
.opencode/
  opencode.json      project config: default_agent, model, skill whitelist
  agent/docx.md      the operator agent (model, permissions, must-rules)
  skills/
    analyzing-docx-template/     SKILL.md + scripts/probe_template.py
    building-docx-from-template/ SKILL.md + scripts/build_and_gate.sh + references/
```

## How ARIS skills are kept out

**Discovery cannot be restricted; only permission can.** `skills.paths` in the config
schema is *"Additional paths to skill folders"* — it adds, it cannot subtract, and there
is no option to drop a search path. OpenCode auto-loads `.opencode/skills/`,
`.claude/skills/` and `.agents/skills/` from the cwd up to the git worktree root, plus
`~/.config/opencode/skills/`, `~/.claude/skills/` and `~/.agents/skills/`.

Measured 2026-08-03 with `opencode debug skill` — **67 skills are discovered** in this
project:

| Source | Count | |
|---|---|---|
| `.claude/skills/` | 62 | ARIS — must stay out |
| `.opencode/skills/` | 2 | the docx pair |
| `<built-in>` | 1 | `customize-opencode` |
| `~/.opencode/skills/` | 2 | `officecli-docx`, `officecli-academic-paper` — see below |

So `permission.skill` is the only lever. It is set **twice** on purpose — in
`opencode.json` (any agent in this project) and in `agent/docx.md` (survives a config
override).

### Rule order is load-bearing — get it wrong and the tool disappears

Wildcard **first**, specific **last**, matching the shape in opencode's own docs
(`{"*": "allow", "internal-*": "deny"}`). Both files must read:

```json
"skill": { "*": "deny",
           "analyzing-docx-template": "allow",
           "building-docx-from-template": "allow" }
```

Until 2026-08-03 both files had `"*": "deny"` **last**. It overrode the two allows,
every skill resolved to `deny`, and opencode responded by dropping the `skill` tool
altogether — `opencode debug agent docx` reported `"skill": false`. The agent could not
invoke its *own* two skills, which is the likely root cause of the 2026-07-31 runs where
it announced `analyzing-docx-template` and then improvised `officecli` instead. The
symptom is silent: nothing errors, the tool is simply absent.

**Verify after any change to either file:**

```bash
opencode debug agent docx | python3 -c 'import json,sys; print(json.load(sys.stdin)["tools"]["skill"])'   # must print True
opencode run --agent docx "Do NOT run any tool. List the exact names of every skill available to your 'skill' tool, then the total count."
```

Measured after the fix: `"skill": true`, and the live run returns exactly
`analyzing-docx-template`, `building-docx-from-template`, `Total count: 2`. The 62 ARIS
names appear nowhere in the resolved system prompt — they survive only inside the
`external_directory` allow rules opencode auto-generates at discovery, which are never
sent to the model.

### The officecli collision came back by a different door

Disabling the officecli **MCP server** in `~/.config/opencode/opencode.jsonc` (2026-08-03)
removed `officecli load_skill`, but officecli also installs **global opencode skills** at
`~/.opencode/skills/officecli-docx/` and `~/.opencode/skills/officecli-academic-paper/`.
That second one is the same `academic-paper` registry must-rule 0 forbids, reachable
without the MCP server. The `"*": "deny"` rule covers them — which is another reason the
rule order above must not regress. Re-check with `opencode debug skill` after any
officecli upgrade.

Note the remaining gap — `deny` stops a skill being **invoked or listed**, but it does
not stop the model from `ls`-ing `.claude/skills/` and reading names off disk if it
decides to. The must-rules in `agent/docx.md` tell it not to.

## Model

`sglang/Qwen3.6-27B-GGUF` via the Bifrost proxy. Configured in the **global**
`~/.config/opencode/opencode.jsonc` (provider + apiKey), selected here.

Verified working: `/v1/models`, chat completion, **tool-calling**, `opencode run`.

Two quirks of the endpoint:

- The real model id upstream is `vllm/Qwen3.6-27B-GGUF`; the proxy accepts the short
  form too, so the config's `Qwen3.6-27B-GGUF` is fine.
- `/v1/models` reports at least one dead backend key
  (`dial tcp 127.0.0.1:85: connection refused`). Another key currently serves the
  traffic. If requests start failing intermittently, look there before the config.

## Running it

```bash
cd /home/minhquang/research/agentic-ai
opencode                     # interactive, agent `docx` is the default
opencode run "Build a .docx from experiments/content/test_noidung.md using the template experiments/templates/test_format_template.docx. Output it to experiments/output/out.docx."
```

## Environment facts the skills depend on

- `pandoc 3.8`, `officecli` on PATH, `python3` 3.13.
- **Chromium installed** (`playwright 1.61.0`, `chromium-1228`, `~/.cache/ms-playwright/`)
  so `officecli view … screenshot --grid auto` works — this is gate 7, the only check
  that sees layout.
- **No Word**, so `officecli refresh` cannot resolve TOC/PAGE fields. Word fills them
  when the user opens the file. Expected, not a defect.
- **`Qwen3.6-27B-GGUF` has no vision.** Gate 7 still renders the contact sheet, but the
  agent cannot read it and must report `visual_verification: none`. The sheet is
  produced for *you* to open. Verified: on a real run the agent tried, failed, and
  reported it honestly rather than claiming the layout was checked.

## First real run on the target model (2026-07-30)

`opencode run "Build a .docx from experiments/content/test_noidung.md using the
template experiments/templates/test_format_template.docx …"` — unattended, one prompt.

Qwen 27B: ran `probe_template.py` first (producing a contract nobody asked for), then
called `build_and_gate.sh` with three correct absolute paths, read the gate output, and
reported. Result was **identical to the hand-run build**: 96 paragraphs, 9 tables, 10
equations, Times New Roman 242 / 14pt 242, `validate` clean, all six gates OK. It
surfaced both warnings (bracketed placeholder, TOC needing Word) and admitted it could
not see the PNG.
