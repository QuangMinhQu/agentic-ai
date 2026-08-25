# inputs — every DOCX pipeline input, in one place

This directory holds the canonical bytes of every template and every content file
the DOCX pipeline has ever been run against. Nothing else in the repo stores an
input: the old locations under `../experiments/` are now symlinks pointing here,
so historical run records still resolve their relative paths while the files
themselves live in exactly one place.

Consolidated 2026-08-25. Verified: all 23 symlinks resolve, and every one is
byte-identical (md5) to the file it replaced.

## Provenance — three origins

**Yours.** Files that came into the repo as the working set, committed in
`ddcdc3c` *"checkpoint: preserve pre-fidelity-rewrite workspace"* (2026-08-19).
These sat loose in the repo root until the 2026-08-25 cleanup.

**Fixtures.** Real-world templates collected as pipeline fixtures, committed in
`d26e3f1` *"test(docx): add pipeline fixtures"* (2026-08-04), plus one added in
`f3e3ee6` (2026-08-19).

**Generated.** Built by `../experiments/vi-skills-testbed/build_templates.sh`
with OfficeCLI alone, committed in `ec068ea` (2026-08-25), to cover authority
paths no existing template exercised.

## Templates

| File | Bytes | md5 | Origin | What it is |
|---|---|---|---|---|
| `templates/format_template.docx` | 25,462 | `6405f03e` | **yours** | The template you were working against at the repo root |
| `templates/paper.docx` | 938,613 | `75451867` | **yours** | The holdout paper |
| `templates/style_format_template.docx` | 824,882 | `ab62b4f5` | fixture `d26e3f1` | Vietnamese AKI/AXKI student paper — carries its look in named styles |
| `templates/no_style_format_template.docx` | 431,404 | `8794924e` | fixture `d26e3f1` | Springer Nature Word template instructions |
| `templates/test_format_template.docx` | 175,594 | `c9f7cfbb` | fixture `d26e3f1`, extended 2026-08-25 | Two sections, `bookmarkEnd`, `widowControl`, equations — the capability-gap fixture. Re-serialized and extended with one sample table and one Office Math equation; see below |
| `templates/slot_report_template.docx` | 6,979 | `27721d8c` | generated `ec068ea` | An EMPTY strict-slot scaffold. Every other template is a populated manuscript, which forces `managed-manuscript`; this is the only fixture that exercises `strict-slot` |
| `templates/form_contract_template.docx` | 6,350 | `2f9a90f7` | generated `ec068ea` | Form and signature boundary |
| `templates/thesis_landscape_template.docx` | 7,091 | `53ddf493` | generated `ec068ea` | Multi-section landscape thesis |

## Content

| File | Bytes | md5 | Origin | Pairs with |
|---|---|---|---|---|
| `content/noidung.md` | 16,193 | `b94ef4dd` | **yours** | `format_template.docx` |
| `content/paper-template.md` | 8,872 | `3130b23b` | **yours** | `paper.docx` |
| `content/style_noidung.md` | 18,519 | `a1d949b8` | fixture `d26e3f1` | `style_format_template.docx` |
| `content/style_noidung.compat.md` | 17,482 | `c2f7d966` | fixture `f3e3ee6` | `style_format_template.docx`, strict-compatible variant |
| `content/no_style_noidung.md` | 18,483 | `14e15338` | fixture `d26e3f1` | `no_style_format_template.docx` |
| `content/test_noidung.md` | 67,569 | `4da9c0ae` | fixture `d26e3f1` | `test_format_template.docx` |
| `content/style_eseps_clean.md` | 17,036 | `32c9ef9e` | sanitized `255895a` | `style_format_template.docx`. `style_noidung.compat.md` minus four unbacked figure placeholders |
| `content/luan_van_thi_giac_may_tinh.md` | 64,378 | `5654cd4a` | sanitized `255895a` | `test_format_template.docx`. `test_noidung.md` minus one figure placeholder and all math |
| `content/bao_cao_quy.md` | 3,815 | `53b9fe05` | generated `ec068ea` | `slot_report_template.docx` |
| `content/tieu_luan_khong_khop.md` | 1,887 | `70e2b1ab` | generated `ec068ea` | `form_contract_template.docx` — deliberately mismatched content |
| `content/component_figure_caption.md` | generated | n/a | component fixture | `test_format_template.docx` — image, relative asset path, and visible caption |
| `content/component_footnotes_links.md` | generated | n/a | component fixture | `test_format_template.docx` — footnotes, external hyperlink, and internal link |
| `content/component_equation_modes.md` | generated | n/a | component fixture | `test_format_template.docx` — display equation plus intentionally unsupported inline math |
| `content/component_table_caption.md` | generated | n/a | component fixture | `test_format_template.docx` — rectangular table and visible caption |

## Pairs that have actually been run

Read out of each run's own `request.md` and, for the testbed, the md5 of the input
files it actually copied — not inferred from names.

| Template | Content | Runs |
|---|---|---|
| `format_template.docx` | `noidung.md` | `docx-fidelity-v3/blind-set5-terra/` |
| `style_format_template.docx` | `style_eseps_clean.md` | `docx-fidelity-v3/`: `blind-clean-terra/style-eseps/`, `blind-policy-style-terra/`, `blind-sonnet-repair-loop/`, `blind-terra-repair-loop/` · `vi-skills-testbed/runs/run-01-eseps-managed/` |
| `test_format_template.docx` | `luan_van_thi_giac_may_tinh.md` | `docx-fidelity-v3/`: `blind-clean-terra/test-computer-vision/`, `blind-terra-test-hybrid/`, `blind-sonnet-test-hybrid/`, `blind-manual-gpt-5.6-luna-.../` |
| `style_format_template.docx` | `style_noidung.compat.md` | `docx-fidelity-v3/style-compat/` |
| `slot_report_template.docx` | `bao_cao_quy.md` | `vi-skills-testbed/runs/run-02-slot-report/` |
| `form_contract_template.docx` | `tieu_luan_khong_khop.md` | `vi-skills-testbed/runs/run-03-form-contract/` |
| `thesis_landscape_template.docx` | `luan_van_thi_giac_may_tinh.md` | `vi-skills-testbed/runs/run-04-thesis-landscape/` |
| `paper.docx` | `paper-template.md` | the `holdout-paper` run, deleted 2026-08-25 (recover from `01b8332`) |

Never run under V3: `no_style_format_template.docx` + `no_style_noidung.md`, and
`style_noidung.md`. Both were script-era fixtures.

## Component fixtures

The four `content/component_*.md` files are small, independent acceptance fixtures for the native
component adapters. They are meant to be run with `templates/test_format_template.docx` under an
explicit `managed-manuscript` policy. The image fixture resolves
`assets/computer-vision-workflow.png` relative to its Markdown file; its SHA-256 is
`aeff29e604ce06cbba7018589e62547a384608534d35c5d15577d50d000eecda`.

| Fixture | Acceptance check |
|---|---|
| `component_figure_caption.md` | Exactly one embedded picture with the source asset, non-empty alt text, a visible caption directly below it, and no literal Markdown image syntax in the body. |
| `component_footnotes_links.md` | Two footnote references and their independently readable note bodies; external and internal links remain native relationships. |
| `component_equation_modes.md` | The display block is a native display equation at the correct boundary. Inline math must be `UNSUPPORTED` until an in-run placement recipe is rehearsed; it must not be silently left as literal math while claiming full QA. |
| `component_table_caption.md` | One rectangular table and one visible caption paragraph; accessibility metadata alone does not satisfy the caption check. |

## The one input that was edited in place

`templates/test_format_template.docx` was extended on 2026-08-25 with one sample
table and one Office Math equation, so the fixture exercises the native table and
equation adapters. `../tools/add_table_and_equation_to_template.py` produced it and
writes to `../outputs/`; the result was then moved over the input by hand. Re-running
that script against the pre-extension bytes reproduces this file's `word/document.xml`
byte-for-byte, so the extension is reproducible even though the zip container is not.

python-docx re-serialized every part in the process, so the file is smaller
(202,035 -> 175,594 bytes) and its md5 changed (`427afa2c` -> `c9f7cfbb`) even where
the content did not.

This breaks the immutability rule below, deliberately and once. The pre-extension
bytes are recoverable with `git show 42339c9:inputs/templates/test_format_template.docx`;
any run recorded against md5 `427afa2c` was run against those bytes and not these.
Every run under `../artifacts/` records SHA-256 `49a36b1d...` and therefore used the
extended file. A future extension gets a new filename instead.

## Two things worth knowing

`luan_van_thi_giac_may_tinh.md` and `../experiments/docx-fidelity-v3/clean-inputs/test-computer-vision/content.md`
were separate files with identical bytes — the testbed committed a copy of the
clean input under a Vietnamese name. They are one file now.

`format_template.docx` was also duplicated at `../experiments/test-haiku/set5/template.docx`.
The `.gitignore` comment claimed every `test-haiku/*/template.docx` was
byte-identical to something in `experiments/templates/`; that was false for
`set5`, whose bytes existed nowhere else in git except the root copy.

## Rules

- Treat everything here as immutable input. Runs write their outputs elsewhere.
- Adding an input: put the file here, then symlink it from wherever a run needs it —
  never the other way round.
- No `.gitignore` rule may exclude anything under `inputs/`.
