# Skill-Writing Research for the DOCX Template Problem — Sources Read, Tried, and Measured

*2026-07-30. Task: find out how the industry actually writes skills for pandoc/officecli
work, then test everything found. Every claim below was either read in a primary source
or executed on this machine. Companion files: `DOCX_BRIDGE_DESIGN.md` (design; supersedes the 2026-07-30 design note, deleted),
`CAPABILITY_MATRIX.md` (measurements), `experiments/build_and_gate.sh` (the result).*

---

## 1. Sources read

**Vendor skills for the exact tools in play** — these are the highest-value sources found,
and they were already on this machine:

| Source | Size | Where |
|---|---|---|
| `officecli-docx` SKILL.md | **562 lines / 42.8 KB (~11k tokens)** | `~/.opencode/skills/officecli-docx/SKILL.md` |
| `officecli-academic-paper` SKILL.md | **507 lines** | installed via `officecli skills install academic-paper opencode` |
| officecli skill catalogue | 10 skills: `pptx, word, excel, word-form, morph-ppt, morph-ppt-3d, pitch-deck, academic-paper, data-dashboard, financial-model` | `officecli skills list` |

**pandoc issue tracker** — the table-style question turns out to be a long-standing,
well-documented limitation: [#3546](https://github.com/jgm/pandoc/issues/3546) (table
style other than TableNormal), [#7549](https://github.com/jgm/pandoc/issues/7549)
(changeable table style, not hard-coded),
[#7746](https://github.com/jgm/pandoc/issues/7746),
[#3275](https://github.com/jgm/pandoc/issues/3275),
[#5460](https://github.com/jgm/pandoc/issues/5460) (hard-coded row border overrides
table style), [#6496](https://github.com/jgm/pandoc/issues/6496) (custom-style for a
table), [#8149](https://github.com/jgm/pandoc/issues/8149) (custom styles ignored for
inline elements), [#10646](https://github.com/jgm/pandoc/issues/10646) (`Source Code`
style missing from `--reference-doc` output).

Also read: [pandoc MANUAL](https://pandoc.org/MANUAL.html) custom-style/`docx+styles`
sections, [pandoc Lua filters](https://pandoc.org/lua-filters.html),
[Quarto Word templates](https://quarto.org/docs/output-formats/ms-word-templates.html),
[jgm/pandoc discussion #10045](https://github.com/jgm/pandoc/discussions/10045).
[Johnathan Ortiz-Sonnen's table-style post](https://johnathandos.com/posts/2025-11-24-custom-tables-with-pandoc/)
returned HTTP 403 to the fetcher; its central claim was recovered from search extracts
and then **verified independently by experiment** (§3.1).

## 2. What the vendor skills contribute — and the one place they are wrong

### 2.1 The single most transferable idea: the **Help-First Rule**

Verbatim from `officecli-docx`:

> **This skill teaches what good docx looks like, not every command flag. When a property
> name, enum value, or alias is uncertain, consult help BEFORE guessing.**
> … Help is pinned to the installed CLI version. When this skill and help disagree,
> **help is authoritative**.

This resolves the tension that `skills-report` (D6) leaves open. D6 measures that compact
skills beat comprehensive ones (+18.9pp vs +5.7pp), yet a docx skill plainly needs a large
reference surface. The vendor answer is not to compress the reference — it is to **not ship
it at all** and point at a runtime oracle (`officecli help docx <element> [--json]`) that is
version-pinned and cannot drift. That is `references/` replaced by a live query.

Direct consequence for our two skills: **do not tabulate pandoc's style vocabulary or
officecli's property names in SKILL.md.** Point at `officecli help docx <element>` and
`pandoc --print-default-data-file reference.docx`. The skill then carries only what no
oracle can supply — the measured facts in `CAPABILITY_MATRIX.md`.

### 2.2 Patterns worth copying wholesale

- **Executable Delivery Gate, "any failure = REJECT, do NOT deliver."** Copy-paste bash, numbered gates, each printing OK or REJECT. Adopted in `experiments/build_and_gate.sh`.
- **"QA is a bug hunt, not a confirmation step."** Verbatim: *"Your first document is almost never correct; zero issues on first inspection means you weren't looking hard enough."*
- **Honest limit, stated in the skill itself:** *"`validate` catches schema errors, not design errors — a document can pass it with wrong heading hierarchy, fake-Heading-1 sizes, placeholder tokens as body text."* Our own measurements confirmed this twice over (§3.2).
- **`grep -c` never false-PASSes** — count, don't match, so an empty result can't read as success.
- **L1/L2/L3 escape hatch**: high-level props → dotted-attr (`pbdr.top=`, `ind.left=`, `shd.fill=`) → `raw-set` raw XML. We had been jumping L1→L3 and missing L2 entirely.
- **Attribution triage for "looks broken"**: `[AGENT-ERROR]` (fix it) · `[RENDERER-BUG]` (don't chase) · `[SKILL gap]` (file it). Cheap, and prevents chasing viewer quirks.
- **"Preserve existing templates. When editing a file that already has a look, match it — existing conventions override these guidelines."** Exactly our problem statement.
- **Empty paragraphs are a defect, not spacing** — *"Rows of empty paragraphs break pagination and are flagged by `view issues`"*; use `spaceBefore`/`spaceAfter`. This **reframes** an earlier finding: pandoc dropping the templates' 10–18 empty paragraphs is correct behaviour, not loss.
- **Explicit heading sizes** because *"Word default style sizes drift between templates"* — the vendor independently names the exact failure we measured (`Heading1` declared 18pt, rendered 13pt).

### 2.3 Where `officecli-docx` is wrong, with evidence

`officecli-docx` §Advanced claims:

> `--type equation` takes LaTeX — `\frac`, `\sum`, Greek, `\mathit`, `\mathcal` all render.

**Measured false.** Six display equations taken verbatim from `experiments/content/style_noidung.md`
were fed to `officecli add --type equation`:

| # | Formula feature | officecli | pandoc |
|---|---|---|---|
| 1 | `\mathcal{L}` + `\left[ … y_i … \right]` (script inside delimiters) | ❌ **parse error, equation written EMPTY** | ✅ renders |
| 2 | `\phi_j`, `\setminus`, nested `\frac` | ✅ | ✅ |
| 3 | `\mathbf{w}^\top`, nested exponent | ✅ | ✅ |
| 4 | `\text{Obj}`, `\Omega`, `\|w\|^2` | ✅ | ✅ |
| 5 | `\big( … \big)` + `\mathcal` | ❌ **literal `\big` leaked into body text** | ✅ clean |
| 6 | `d\big( … \big)` | ❌ **literal `\big` leaked** | ✅ clean |

Literal-LaTeX leak count across the six: **officecli 6, pandoc 0.** Both files
`validate` clean.

The sibling `officecli-academic-paper` skill is more honest — it documents the
`\left(…\right)` pitfall as *"non-negotiable"* — but neither skill warns about `\big`.

**This independently re-confirms office-auto's P1 finding** (`FormulaParser` leaks `\big`,
drops `\mathcal`) on a current binary, and it is the decisive evidence for the
architecture decision: **pandoc writes the math, officecli never does.**

### 2.4 A data point that cuts against D6's length doctrine

D6 concludes 100–200 lines is the sweet spot. The vendor skill for the tool we actually
use is **562 lines**, and its sibling 507. Both are tool-wrapper/reference skills for a
large CLI, not methodology skills — which is exactly the category D6's compactness
measurement did *not* cover. The honest reading: **the compact-beats-comprehensive result
applies to methodology skills; a CLI-wrapper skill trades length for recipes and gates,
and mitigates the cost with the Help-First Rule instead of compression.** Our two skills
are methodology-plus-recipe hybrids, so the target stays 150–250 lines with the reference
surface delegated to `help`.

## 3. Everything tested

### 3.1 Table style — the last big gap, now CLOSED

pandoc hard-codes the table style **name `"Table"`** for every table it writes. Word ships
no built-in style by that name, so unless the reference-doc defines one, pandoc invents a
bare style and all borders are lost — which is exactly the `TableGridLight → Table`
regression measured earlier.

Fix, verified: define a table style named `Table` in the reference-doc, cloning the
borders of whatever table style the template actually uses. `officecli style` exposes no
`tblBorders` property, so this is an L3 `raw-set`:

```bash
officecli raw-set ref.docx /styles --xpath '//w:styles' --action append \
  --xml '<w:style xmlns:w="…main" w:type="table" w:styleId="Table"><w:name w:val="Table"/>
         <w:basedOn w:val="TableNormal"/><w:tblPr><w:tblBorders>…</w:tblBorders></w:tblPr></w:style>'
```

Verification through `view html`: the output now carries `border-bottom:0.5pt solid #BFBFBF`
(the template's `BFBFBF`, `sz=4`); the pre-fix build has no such declaration. Note this is
the **same mechanism** as the `BodyText` shim — one rule covers both: *pandoc emits fixed
style names; give those names real definitions or accept pandoc's defaults.*

Correct negative result: the Springer template's `TableGrid` defines only `tblCellMar` and
**no borders at all**, so the script creates no `Table` style there — borderless tables are
that template's intent, and inventing borders would be wrong.

### 3.2 `validate` is not enough — proven twice

1. All three first-build outputs were **schema-invalid** (pandoc's OMML bugs) while every other probe looked clean.
2. The officecli equation test produced an **empty equation and two `\big` leaks** in a file that `validate` passed.

So the gate needs both a schema check *and* content assertions. Implemented as gate 2
(literal LaTeX tokens), gate 3 (font whitelist), gate 4 (placeholder tokens), gate 5
(equation count vs markdown), gate 6 (heading styles present).

### 3.3 Visual gate — NOT available on this machine

The vendor skill's mandatory visual pass (`view screenshot --grid auto`, then read the PNG)
fails here:

```
No headless browser available. Install Chrome/Edge/Chromium or Firefox,
or `pip install playwright && playwright install chromium`.
```

With no Word either, `officecli refresh` (TOC page numbers) is also unavailable. Per the
skill's own fallback rule, the ceiling is `view html` + structural probes, and outputs must
be flagged **"not visually verified."** Installing Chromium via playwright would lift this —
a ~150 MB environment change, so it is the user's call.

### 3.4 The pipeline, now one script

`experiments/build_and_gate.sh <content.md> <template.docx> <out.docx>` automates
everything previously done by hand:

**PREP** (officecli) — probe each pandoc style name; `add` if missing, **audit and force the
four font slots if present** (defeats an inherited `eastAsia="Calibri"`); shim
`heading 3–6`; clone the template's table borders into a `Table` style; fall back to
`docDefaults` when the template is font-silent.
**BUILD** (pandoc) — `--reference-doc`.
**REPAIR** (officecli `raw-set`) — the two pandoc 3.8 OMML schema bugs.
**GATE** — six assertions, any failure = REJECT.

Result on all three template/content pairs:

| | style_noidung | no_style_noidung | test_noidung |
|---|---|---|---|
| schema validate | OK | OK | OK |
| no literal LaTeX | OK | OK | OK |
| font whitelist | OK (TNR) | OK (TNR) | OK (TNR, via docDefaults fallback) |
| no placeholder tokens | OK | OK | OK |
| display equations | OK (8) | OK (2) | OK (10) |
| heading styles applied | OK | OK | OK |
| tables | 2, bordered | 1, borderless *(correct)* | 9, bordered |
| **verdict** | **GATE PASS** | **GATE PASS** | **GATE PASS** |

### 3.5 Tried and rejected

- **Lua filters for table styles** — the pandoc community's own conclusion is that Lua filters cannot set a table style; post-processing the docx is the recommended route. Our officecli `raw-set` approach *is* that route, done through a typed CLI instead of raw zip surgery.
- **`officecli merge` with `{{key}}` placeholders** — a real third path, but it presumes a template built around merge fields. None of the three samples has any, and the content arrives as prose markdown, so it does not fit this problem.
- **`officecli add --type equation`** — rejected on the §2.3 evidence.

## 4. What this changes in the skill design

1. **Two skills, unchanged.** Skill 1 = probe → contract; Skill 2 = prep → build → repair → gate.
2. **Skill 2's body is now mostly a gate**, not prose — `build_and_gate.sh` is its executable core. This makes the markdown-only constraint (if it still applies) the live question: the gate is 90 lines of bash whose value is that it runs *identically every time*. Regenerating it from prose per session is exactly office-auto's P5 risk.
3. **No reference tables in SKILL.md.** Delegate to `officecli help docx <element>` per the Help-First Rule; keep only measured facts that no oracle knows (pandoc's fixed style vocabulary, the two OMML bugs, the `Table` style trick, the styleId/w:name split).
4. **Adopt the vendor's honest-limit section verbatim in spirit**: state that `validate` passes do not mean the document is right, and that on this machine nothing is visually verified.
5. **New contract field required**: `visual_verification: none | html | screenshot` — so a downstream reader knows which gates actually ran.
