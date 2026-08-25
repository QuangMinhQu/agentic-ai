# test-haiku — reduced to a fixture, 2026-08-25

The Haiku 4.5 run series that lived here tested the script-era DOCX skills
(`map.json` / `pick.json` / `build_docx.py`) and was deleted in the workspace
cleanup. Recover any of it from git: the last commit that contains the full
series is `01b8332`.

What survives is `set5/template.docx` and `set5/noidung.md`, and only because the
V3 run `../docx-fidelity-v3/blind-set5-terra/` reads them by relative path. They
are not a run; they are that run's inputs.

`set5/template.docx` is byte-identical (md5 `6405f03e358742d005af07d319c73658`) to
`../root-scratch-2026-08/format_template.docx`, which is tracked. `set5/noidung.md`
is likewise identical to `../root-scratch-2026-08/noidung.md`.
