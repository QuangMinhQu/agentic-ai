# Verification run — 2026-08-08

Fault-injection and dry-run measurements against the claims in `SKILLS_V2_ARCHITECTURE.md`
and `SKILLS_IMPROVEMENT_BACKLOG.md`. Nothing here is inference: every line is the output of
a command, on this machine, against the real artifacts of the two cold-start runs.

**Environment.** pandoc 3.8 (Lua 5.4 embedded), officecli 1.0.143, python3 3.13.12. No
model was involved — every check runs offline on files already in the repo.

**Inputs.**

| Name | Path |
|---|---|
| Template | `experiments/templates/test_format_template.docx` |
| MiMo map (run 2, as shipped) | `experiments/templates/test_format_template.map.json` |
| Qwen map (run 1, as shipped) | `.docx-coldstart-stash/qwen3.6_27b_gguf_artifacts/test_format_template.map.json` |
| Gold map (script era) | `.docx-coldstart-stash/test_format_template.map.json` |
| Real content | `experiments/content/test_noidung.md` |
| Check under test (v1) | extracted verbatim from `analyzing-docx-template/SKILL.md` |

Working files: scratchpad `fi/` — `roundtrip.md`, `probe.lua`, `integrity_v1.py`,
`integrity_v2.py`, `styles.tsv`.

---

## E1 — Lua pattern semantics: is "any backslash is foreign" correct?

```
%d  matches digits in "Hình 3"        -> 1, 7      (match)
\d  matches digits in "Hình 3"        -> nil       (NO match)
\d  matches the literal "Hình \d"     -> 1, 8      (matches a literal backslash)
pcall(string.find, "abc", "\w")       -> true, nil (no error raised)
```

**Confirmed, and stronger than stated.** A backslash in a Lua pattern is not an error — it
is a *silent* mis-match that can only ever hit a literal `\` character, which does not occur
in document prose. So the rule is not "reject `\d`/`\w`/`\s`" (a blacklist of what MiMo
happened to type) but: **any `\` in a `pattern` field is a foreign-language import that will
silently match nothing**, whatever letter follows. This is an invariants §5 defect ("silence
is the enemy"), not a typo.

The blacklist form written in the backlog (C1c) was a patch. This is its closed-world
replacement.

---

## E2 / E3 — Dry-run against the template, and against real content

`apply_roles.lua` run over the template's own round-trip markdown, then over real content.
**No modification to the filter was needed** — it already prints `ROLE <id> -> <style> : N
block(s)` and exits 0.

| Map | role | vs TEMPLATE | vs CONTENT |
|---|---|---|---|
| MiMo | `title-main` `^BÁO CÁO CHUYÊN ĐỀ` | **1** | **0** |
| MiMo | `title-subtitle` `^NGHIÊN CỨU VÀ ĐÁNH GIÁ` | **1** | **0** |
| MiMo | `section-header` `^DANH MỤC CÁC` | **2** | **0** |
| MiMo | `body-text` `^Nội dung` | **1** | **0** |
| MiMo | `caption` `^Hình \d` | 0 | 0 |
| MiMo | `reference` `section: ^TÀI LIỆU THAM KHẢO` | 0 | **13** |
| Qwen | `title` (Header/level/index) | 1 | — |
| Gold | `title` (Header/level/index) | 1 | **1** |
| Gold | `byline` (Para/after/index) | 1 | **1** |
| Gold | `reference` (`section: ^References`, optional) | 0 | 0 |

### The backlog's B1 claim is refuted on its specific prediction

The analysis report §15.3, carried into the backlog as B1, states that a line reading
`ROLE title-main : 0 block(s)` at analysis time would have exposed MiMo's map instantly.

**Measured: `ROLE title-main -> Normal : 1 block(s)`.** It matched. Of course it did — the
selector was copied out of the template, and the corpus *is* the template. Three of the four
sample-text selectors match 1–2 blocks; none reports zero. A dry-run against the template
alone does **not** expose M1.

What the template-side dry-run does catch, measured: the broken-language `caption` role
(0 blocks) and the mis-keyed `reference` role (0 blocks) — i.e. M3 and stale selectors.

### The contrast column is the discriminator, and it is exact

`template > 0 AND content = 0` flags **4 of 4** sample-text-bound roles and **0** of gold's
structural roles. The signature table, fully measured:

| template | content | meaning | observed on |
|---|---|---|---|
| >0 | 0 | **sample-text-bound** → REJECT | MiMo ×4 |
| >0 | >0 | structural landmark → fine | Gold `title`, `byline` |
| 0 | >0 | structural, content-bound → fine | MiMo `reference` (13) |
| 0 | 0 | **ambiguous** → WARN, see E5 | MiMo `caption`, Gold `reference` |

---

## E4 — Fault injection against the CURRENT integrity check

The v1 block extracted verbatim out of `SKILL.md`, run on the two shipped maps and on four
faults **never observed in either run**, each injected into the *gold* map so nothing else
is wrong:

| Case | v1 verdict |
|---|---|
| MiMo map as shipped (`size.cs`, self-`basedOn`, `\d`, 4 sample-text selectors) | `MAP OK: 4 styles, 6 roles` |
| Qwen map as shipped (`lineSpacing`) | `MAP OK: 1 styles, 1 roles` |
| foreign key `size.rtl` | `MAP OK` |
| `basedOn` cycle of length 3 | `MAP OK` |
| `basedOn` self-reference | `MAP OK` |
| valid-Lua selector bound to template text | `MAP OK` |

**6 of 6 pass.** The gap the backlog asserts is real and is now measured, not argued. Note
what this means for run 2: MiMo's map was not merely un-caught by luck — there is no
configuration of the current check that would have rejected it.

---

## E5 — The v2 check set against the same injections

`integrity_v2.py` implements the architecture as revised: stamp required, key set read from
`compiled.geom`/`compiled.bool`, template-collision, `basedOn` resolvability + acyclicity,
backslash rule, and the refined sample-text detector (pure-literal pattern × template
dry-run hits). Reject messages name the step to return to.

| Case | v1 | v2 |
|---|---|---|
| gold + stamp (control — must pass) | OK | **OK** |
| MiMo as shipped | OK | **REJECT** — no `compiled` stamp; `Normal` and `Normal_style` redeclare template styles |
| Qwen as shipped | OK | **REJECT** — no `compiled` stamp |
| foreign key `size.rtl` | OK | **REJECT** — "declares `size.rtl`, which the compiler cannot express" |
| `basedOn` cycle length 3 | OK | **REJECT** — prints the full cycle |
| `basedOn` self-reference | OK | **REJECT** — same rule, length-1 case |
| collides with a template style | REJECT *(for the wrong reason — dangling role reference)* | **REJECT** — names the collision |
| shape selector `^Chương %d` (must pass) | OK | **OK** |
| **dead literal `^Trưởng`** | OK | **OK — see below** |

Every injection that v1 missed, v2 rejects, with one exception that fault injection found
and that no amount of re-reading would have.

### The gap injection found: the ambiguous quadrant

A pure-literal selector that matches **nothing** in the template passes v2 silently. It is
not sample-text-bound (it does not match the template), so B2 correctly declines to flag it —
but nothing else flags it either. Measured:

```
dead literal   ^Trưởng      template n=0   content n=0
shape selector ^Chương %d   template n=0   content n=0
```

At analysis time, **a dead selector and a legitimate shape selector are indistinguishable**
when the template answers neither. Only the content column separates them, and content may
not exist when the template is analysed.

Consequence for the design: the template-side dry-run yields a three-way verdict, not a
binary one — REJECT (literal, template answers it), OK (template answers it, with a class),
and **WARN: unverifiable without content**. The WARN must be carried into
`TEMPLATE_CONTRACT.md` as an explicit unverified claim rather than silently omitted, and the
analysis step must run the content column whenever any content markdown is available.

---

## E6 — The gate-9 claim, promoted from paper reasoning to measurement

Backlog D1 flagged "MiMo's map would be blocked by gate 9 on ~5/6 roles" as unrun inference.
Run against real content:

```
roles=6  zero-match-and-required=5  ->  gate 9 REJECT
```

**Confirmed exactly.** The role-matching half of the build would have rejected MiMo's map.
This does not clear the rest of the build skill, which remains cold-start untested (D1 stands
for everything else).

---

## E7 — A false positive in the B2 detector *as originally specified*

The architecture specified B2 as: strip Lua anchors/classes from the pattern, then test
whether the remaining literal "appears verbatim in the template's text". Implemented
literally, that is a substring test, and it **flagged MiMo's `caption` role** — literal
`Hình`, present in the template's figure list. But measured with Lua semantics, no block
matches `^Hình %d` at all:

```
template contains a line starting "Hình <digit>"  ->  0
template caption text, after round-trip           ->  "Hình .. Các bước xây dựng mô hình học máy"
```

Two things follow. First, **B2 must be evaluated with the selector's own semantics
(anchored, Lua, per block) — not as a substring over the corpus.** In the fixed form it
reads the dry-run hit count that already exists, which is both simpler and correct: caption
scores 0 and is not flagged.

Second, a gotcha worth its own line in `pandoc-officecli-gotchas.md`: **Word caption numbers
live in `SEQ` fields, and round-trip to `..`** — so a `%d` selector can never match a
template's own captions, no matter how correctly it is written. Any caption role is
permanently in the ambiguous quadrant of E5.

---

## E8 — Is the verdict actually computable? (A1)

Both sides are machine-readable: `officecli get /styles/<id>` gives the declared properties,
`officecli query paragraph --compact --fields …` gives each paragraph's local overrides and
its `effective.*` inherited values. Truthfulness is then a count, not a judgement: **for each
style the body uses, how many of its own paragraphs locally override a property that style
declares, with a different value.**

Run on `test_format_template.docx`, all 11 styles the body uses:

```
Bảng biểu - title   declares italic=true align=center   none — truthful
heading 1           declares bold=true align=center     none — truthful
heading 2, 3 · toc 1 · List Paragraph · Normal_style    none — truthful
header · toc 2/3 · table of figures                     declare none of size/bold/italic/align

definitions_truthful = True   (styles contradicted by their own paragraphs: 0)
map_required         = True   (paragraphs on Normal carrying real body text: 8)
```

**Confirmed, and it lands exactly on the hole.** `truthful=True` **and** `map_required=True`
is the state that fits neither `STYLE-TRUTHFUL` nor `DIRECT-FORMATTED` — the state where
three models produced three different answers. Computed, it is one line with no room to
wobble. A1 is feasible with the tools already in the skill; the enum is replaced by two
booleans plus a derived label.

## E9 — The pandoc-vocabulary poison table (A4)

Vocabulary measured from `pandoc --print-default-data-file reference.docx` (50 styles, never
typed); legal font set measured from the template's own `view stats` usage
(`Times New Roman`, `Arial`). A style is POISONED when it declares a font, in any slot, that
the template does not itself use. No style is named in the rule.

**Control on the unmodified template — the check re-derives D1 independently, and finds two
more nobody reported:**

```
Body Text        ea=Calibri                               POISONED
Body Text Char   ea=Calibri                               POISONED   <- never reported
TOC Heading      asciiTheme->Cambria, hAnsiTheme->Cambria POISONED   <- never reported
```

`Body Text Char` matters because it is the exact mechanism `gates.md` already documents: a
poisoned character style cannot inherit from `Normal`, reaches `VerbatimChar`, and turns
every code run Calibri. `TOC Heading` is a **new leak class**: it declares no literal font at
all, only `font.asciiTheme=majorHAnsi`, and the template's theme resolves `majorHAnsi` to
**Cambria** — a font outside its own vocabulary. A font can therefore leak one indirection
away, invisible in every literal `font.*` slot. The first version of this check printed
`majorHAnsi` and left the reader unable to tell; it now resolves the token against
`officecli raw /theme` before comparing.

**Injection — a style nobody has ever looked at, a font never seen in this project:**

| Case | Result |
|---|---|
| `Block Text` given `font.cs=Garamond` | **POISONED cs=Garamond** — fires |
| `Block Text` given `font.ascii=Arial` (a font the template legitimately uses) | **clean** — no false positive |

## E10 — Coverage accounting (C3), and a defect the control found

Rule: every cluster carrying real body text must become a role or carry a one-line reason.
No role name appears in it.

**The control failed, and the failure was real.** Coverage counted 7 real-text clusters while
step 4's block prints only the top 12 of 14 — and **cluster #13 carries real text**
(`Trang`). On this very template, the shipped block hides a cluster the agent is then
expected to account for. That is the flattening class again, one level up: what nobody is
shown, nobody maps.

Fix, and it makes the output *shorter*: cap only clusters with no real text; always print
every cluster carrying real body text (7 rows here instead of 12).

With the universe corrected:

| Case | Result |
|---|---|
| all 7 real-text clusters covered (control) | **COVERAGE OK** |
| cluster #13 dropped silently — the one step 4 hides | **REJECT**, names the cluster and its text |
| cluster #13 dropped **with a reason** | **COVERAGE OK** — the escape hatch works |
| Qwen's actual coverage, 1 of 7 | **REJECT**, lists all six unexplained |

## E11 — Contract generation and its completeness assertion (C4, step 7)

Ledger built for real: `used-styles.txt` (11 styles), `declared/*.txt` (one verbatim
`officecli get` per style), `vocab-audit.txt`, `dryrun-template.txt`, `dryrun-content.txt`.

| Case | Result |
|---|---|
| complete ledger (control) | **CONTRACT OK: 11 styles, 6 roles** |
| one `declared/` measurement never ran | **CONTRACT REFUSED** — names `heading 2` |
| a role missing from the dry-run (step 6 half-ran) | **CONTRACT REFUSED** — names `caption` |
| step 1b never ran | **CONTRACT REFUSED** — names the audit |

The generated contract, from MiMo's map, with no field authored by anyone:

```
| role             | style               | vs template | vs content | verdict                       |
| title-main       | Normal              | 1           | 0          | REJECT — sample-text-bound    |
| title-subtitle   | Normal              | 1           | 0          | REJECT — sample-text-bound    |
| section-header   | Normal              | 2           | 0          | REJECT — sample-text-bound    |
| body-text        | Normal_style        | 1           | 0          | REJECT — sample-text-bound    |
| caption          | Bảng biểu - title   | 0           | 0          | WARN — dead or shape-only     |
| reference        | List Paragraph      | 0           | 13         | ok                            |
```

The run-2 artifact that passed every check it was given now fails on its own contract page,
with the evidence beside each verdict.

## What this run changes in the design

| Claim | Status | Action |
|---|---|---|
| "any `\` in a Lua pattern field is foreign" | **Confirmed** (E1), and the failure is silent | Keep; cite the silence, not the three escapes |
| "`apply_roles.lua` needs a DRY_RUN mode (~13 lines)" | **Refuted** (E2) — it already prints counts and exits 0 | Drop the change; v2 touches **no** script |
| "dry-run against the template exposes M1" (backlog B1, report §15.3) | **Refuted** (E2) — measured 1 block, not 0 | Correct both documents; the contrast column is what reaches M1 |
| "contrast template vs content is the strongest signal" | **Confirmed** (E3) — 4/4 caught, 0 false positives | Promote from optional to the primary B1 output |
| "the current integrity check misses these" | **Confirmed** (E4) — 6/6 MAP OK | — |
| "v2 catches never-observed instances" | **Confirmed** (E5) — every injection rejects, control passes | — |
| B2 as specified (substring over corpus) | **Refuted** (E7) — false-positives a legitimate caption role | Re-specify against dry-run hits |
| "the `section:` exemption is the hole" | **Wrong hole.** The real hole is the 0/0 quadrant (E5) | Add the WARN state and the content column |
| "MiMo's map would fail gate 9 on ~5/6" | **Confirmed** (E6), measured | Promote out of the evidence-gap list |
| A1: the verdict is computable | **Confirmed** (E8) — and lands on the enum's hole | Lock it |
| A4 poison table generalises past `Body Text` | **Confirmed** (E9) — fires on an unseen style + unseen font, clean on a legal font | Lock it |
| A font can only leak through a literal `font.*` slot | **Refuted** (E9) — `TOC Heading` leaks Cambria via a theme token | Resolve theme references before comparing |
| Step 4 shows the agent every cluster it must account for | **Refuted** (E10) — 14 clusters, 12 shown, #13 carries real text | Cap only the no-real-text clusters |
| C3 coverage / C4 completeness fire on holes | **Confirmed** (E10, E11) — 3/3 ledger holes refused, controls pass | Lock them |

## Reproduction

Working directory `/home/minhquang/research/agentic-ai`, scratchpad `fi/`:

```bash
pandoc -f docx+styles -t markdown --extract-media=/tmp/m \
  experiments/templates/test_format_template.docx -o fi/roundtrip.md

ROLE_MAP=experiments/templates/test_format_template.map.json \
  pandoc -f markdown -t docx \
  --lua-filter=.opencode/skills/building-docx-from-template/scripts/apply_roles.lua \
  fi/roundtrip.md -o /dev/null            # template column

ROLE_MAP=experiments/templates/test_format_template.map.json \
  pandoc -f markdown -t docx \
  --lua-filter=.opencode/skills/building-docx-from-template/scripts/apply_roles.lua \
  experiments/content/test_noidung.md -o /dev/null    # content column

python3 fi/integrity_v1.py <map>                        # current check
python3 fi/integrity_v2.py <map> fi/styles.tsv fi/dry.txt   # proposed check
```
