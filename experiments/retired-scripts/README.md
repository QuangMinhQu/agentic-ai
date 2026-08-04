# Retired scripts — the reference implementation the skill text was derived from

Moved here 2026-08-03 when the pipeline was converted from scripts to skills. **Nothing
runs these.** They are kept because their comments record what was measured and rejected,
and because they are the ground truth the shell procedures in the two SKILL.md files were
verified against (identical role clusters, identical PREP effect, identical gate verdicts).

| File | Replaced by |
|---|---|
| `probe_template.py` | `analyzing-docx-template/SKILL.md` steps 1–3 |
| `promote_roles.py` | `analyzing-docx-template/SKILL.md` step 4 (the `--fields` + `uniq -c` pipeline) |
| `prep_reference.py` | `building-docx-from-template/SKILL.md` PREP block |
| `font_provenance.py` | `building-docx-from-template/references/gates.md` gate 3 |
| `build_and_gate_v2.sh` | the four phases in `building-docx-from-template/SKILL.md` + `gates.md` |
| `build_and_gate.sh` | superseded by v2 before retirement; never promoted |
| `build_and_gate.sh.duplicate` | a byte-identical stale copy that had lived in `experiments/` |

Still live, and deliberately: the three Lua filters in
`building-docx-from-template/scripts/`. They execute inside pandoc's process, so no
sequence of tool calls can replace them.
