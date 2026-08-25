# Documentation map

The current pipeline is **DOCX Fidelity V3**: two Markdown-only skills that drive OfficeCLI
directly. No skill ships scripts any more, and no build step goes through pandoc. Anything
describing a `build_docx.py` / `compile_map.py` / `map.json` / `pick.json` pipeline predates
that and has been removed — see *Removed* below.

## Live documents

| Path | What it is |
|---|---|
| `../CLAUDE.md` | Project contract: run defaults, reviewer routing, language rule, machine facts |
| `docx-fidelity-v3/IMPLEMENTATION_PLAN.md` | The V3 design: workflow, gates, authority modes |
| `docx-fidelity-v3/IMPLEMENTATION_REPORT.md` | What V3 actually delivered, and which gates stayed open |
| `docx-fidelity-v3/MUTATION_AUTHORITY_PLAN.md` | Where the builder may mutate, and the repair loop |
| `SKILLS_VI_GLOSSARY.md` | The binding Vietnamese term table for the DOCX/PowerPoint skills. `../tools/check_skill_translation.py` fails the build when a translation drops a frozen token |
| `AGENT_DESIGN_GUIDE.md` | Agent-definition rules derived from the D7 corpus pass (2,118 real definitions). Start agent work here, with `../experiments/lint_agents.py` |

## Where the rest lives

- `../.claude/skills/analyzing-docx-template/`, `../.claude/skills/building-docx-from-template/`
  — the two production skills. Their `RULE.md` outranks any document here.
- `../skills/powerpoint/` — the PowerPoint skill.
- `../docx_fidelity_v2/` — the frozen V2 package, kept as the rollback and formal-comparison
  bridge only. Its spec and support matrix are in `../docx_fidelity_v2/docs/`, its measured
  OfficeCLI capability record in `../docx_fidelity_v2/officecli-capabilities.json`.
- `../research-reports/` — the D1–D7 research passes. Read these before claiming an earlier
  pass was wrong.
- `../inputs/` — **every pipeline input, templates and content, in one place.** Old
  locations under `../experiments/` are symlinks into it. `../inputs/README.md` is the
  manifest: md5, byte count, origin commit, and which runs consumed each pair.
- `../experiments/` — see the run inventory below.
- `../experts/` — a fourth-party expert skill set. Reference material; nothing on the build
  path calls it, and it has never been run here.

## Removed 2026-08-25

Seventeen documents describing superseded architectures were deleted in the workspace cleanup.
They are recoverable from git — the last commit that contains them is `01b8332`:

```
git show 01b8332:DOCX_SKILLS_ARCHITECTURE.md
```

| Group | Files | Superseded by |
|---|---|---|
| Script-era DOCX pipeline | `DOCX_SKILLS_SCRIPTS.md`, `DOCX_SKILLS_ARCHITECTURE.md`, `DOCX_OFFICECLI_MIGRATION.md`, `DOCX_BRIDGE_DESIGN.md`, `KIEN_TRUC_2_SKILLS_DOCX.md`, `TIEN_DO_SUA_2_BO_SKILLS_DOCX.md`, `analysis.txt` | `docx-fidelity-v3/` and the two skills |
| "Skills v2" era (2026-08-08/09) | `SKILLS_V2_ARCHITECTURE.md`, `SKILLS_V2_VERIFICATION.md`, `SKILLS_V2_PRIOR_ART.md`, `SKILLS_IMPROVEMENT_BACKLOG.md` | same |
| pandoc-era research | `CAPABILITY_MATRIX.md`, `SKILL_RESEARCH_FINDINGS.md`, `research_for_improvement.md`, `haiku_log.md` | `../docx_fidelity_v2/officecli-capabilities.json`, `../research-reports/` |
| Analyses of `../experts/` | `KIEN_TRUC_SKILLS_CHUYEN_GIA.md`, `PHAN_TICH_SKILL_CHUYEN_GIA_DOCX.md` | nothing — the set was never adopted |

Recorded experiment logs under `../experiments/` still name some of these files. Those logs are
records of what existed when a run happened and were deliberately left unedited.

## Experiment runs kept, 2026-08-25

Everything pre-V3 was deleted in the same cleanup. What is left:

| Path | Why it stays |
|---|---|
| `../experiments/vi-skills-testbed/` | The most recent run: four blind runs of the Vietnamese V3 skills, 2026-08-25 |
| `../experiments/docx-fidelity-v3/` | V3 qualification evidence. `docx-fidelity-v3/IMPLEMENTATION_PLAN.md` and `SKILLS_VI_GLOSSARY.md` both cite it |
| `../experiments/docx-fidelity-v2/` | The three committed V2 reports and the baseline manifest, cited by the V2 plan. Its `runs/` tree was gitignored benchmark output and is regenerable from `../docx_fidelity_v2/README.md` |
| `../experiments/templates/`, `../experiments/content/` | Symlinks into `../inputs/`, plus the script-era derivatives (`.map.json`, `.pick.json`, `.contract.md`, `.evidence/`) that the V2 plan still cites |
| `../experiments/test-haiku/` | Reduced to `set5/`, now two symlinks into `../inputs/` that keep `blind-set5-terra`'s relative paths resolving. See its README |
| `../experiments/agents-corpus/`, `../experiments/lint_agents.py` | The D7 corpus and linter behind `AGENT_DESIGN_GUIDE.md` |
| `../experiments/retired-scripts/` | The archived V1 skill scripts, where the V3 plan says they were put |
| `../experiments/skill-eval/` | Harness, eval definitions and skill snapshot. **Note: it no longer runs.** It is hard-wired to script-era files (`survey.py`, `build_docx.py`, `.../references/invariants.md`) that commit `255895a` removed when V3 landed; that break predates this cleanup |
| `../experiments/root-scratch-2026-08/` | The loose build artifacts that used to sit in the repo root |

Deleted runs — all recoverable from commit `01b8332`: `claude-live/`, `opencode-live/`,
`claude-sonnet/`, `codex-blind-review-2026-08-18/`, `holdout-paper/`, `test-haiku/` (except
`set5/`), `skill-eval/iteration-1/`, `skill-eval/iteration-2/`. Also removed, and *not* in git
because they were ignored by design as regenerable: `output/`, `scratch/`,
`docx-fidelity-v2/runs/`, `skill-eval/.work/`.
