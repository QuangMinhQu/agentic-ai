# The bridge between `analyzing-docx-template` and `building-docx-from-template`

*Designed and measured 2026-08-02, on top of `DOCX_BUILD_AUDIT_20260731.md`.
Everything below is implemented and running; the numbers are from four real
content×template builds, not estimates.*

---

## 1. What the bridge has to carry, and why it cannot be prose

The audit's headline defect (D1) was that a template carrying its look in **direct
run formatting** flattens completely, and every structural gate still passes.
`--reference-doc` transfers *styles*; pandoc emits only *its own* style names; so a
role like "affiliation, 8.5pt" has nowhere to live.

The fix needs three things to survive the hand-off from analysis to build:

1. **Style definitions** — synthesized names for roles the template never named.
2. **A selector per role** — which markdown blocks become that style.
3. **A liveness signal** — proof at build time that each role actually matched,
   because a role that matches nothing fails *silently* in exactly the way the
   whole mechanism exists to prevent.

A markdown contract cannot carry (2) or (3): a human-readable sentence like
"affiliations are 8.5pt" forces the build skill to re-infer the mapping, which is
the determinism failure the original design note already warned about.

So the bridge is a **file the build skill executes**, not a file it reads for
context: `<template>.map.json`.

---

## 2. Design decisions, and what was rejected

### D1. A selector map, not annotated markdown — *content stays clean*

The first working prototype (audit §5 step C) hand-wrapped the markdown:

```markdown
::: {custom-style="Tpl Affiliation"}
<sup>1</sup>Department of Computer Science, …
:::
```

That works, and it is what pandoc ultimately needs — but it welds the content to
one template. Rejected. The map declares *rules*; a Lua filter applies them at
build time; the author's `.md` never mentions a style name.

**Measured payoff:** `no_style_noidung.md` builds unmodified against the Springer
template (4 roles) *and* against `test_format_template.docx` (3 different roles,
different names, different sizes). Only the JSON changes.

### D2. JSON beside the template, not inside the .md or the .docx

* Inside the `.md` (YAML header): couples content to template again.
* Inside the `.docx` (a customXml part): invisible to diff, invisible to review,
  and officecli would have to round-trip it.
* Beside the template (`no_style_format_template.map.json`): diffable, reviewable,
  and the build script finds it with zero configuration. Chosen.

### D3. Block-level roles only

pandoc's `custom-style` is reliable on a fenced Div and **unreliable on a span**
([jgm/pandoc#8149](https://github.com/jgm/pandoc/issues/8149),
[#3290](https://github.com/jgm/pandoc/issues/3290)): inline custom styles are
ignored or duplicated. So the schema has no inline role. Sub-paragraph fixes
(a run-in label at a different size) stay an officecli post-pass, which is
reachable — `officecli set "$OUT" '/body/p[N]/r[M]' --prop …` is a supported path.

### D4. `"as": "para"` — demoting a header

The single most damaging structural defect (D4 in the audit) was the chapter title
becoming numbered section 1, because in this template `Heading1` carries `numId=7`.
The role needs to both restyle *and* change the block type. Hence:

```json
{ "id": "title", "style": "Tpl Title", "as": "para",
  "match": { "block": "Header", "level": 1, "index": 1 } }
```

Wrapping alone would not have worked — pandoc documents that custom-style is
ignored for elements whose function depends on their style, headings included.

### D5. Roles are required by default, `"required": false` opts out

Discovered by the gate firing on a real case: the map written for
`test_format_template.docx` declares a `reference` role, and `test_noidung.md` has
no References section, so the build **REJECTed**. That is the right default —
silence is the failure mode being defended against — but a template reused across
report types legitimately has optional sections. So the flag exists, it must be
written deliberately, and it shows in the log:

```
ROLE reference -> Tpl Ref Entry : 0 block(s) (optional)
```

---

## 3. Schema

```json
{
  "template": "no_style_format_template.docx",
  "verdict":  "STYLE-POOR",

  "styles": [
    { "id": "TplAffiliation", "name": "Tpl Affiliation", "size": "8.5pt",
      "basedOn": "Normal", "measured": "38 paragraphs, 8.5pt" }
  ],

  "roles": [
    { "id": "affiliation", "style": "Tpl Affiliation", "required": true,
      "match": { "block": "Para", "pattern": "^%d+%u" },
      "why": "affiliation lines open with a superscript index then an uppercase word" }
  ]
}
```

`styles[]` — what PREP creates in the reference-doc. Keys: `id`, `name`, `basedOn`,
`size`, `bold`, `italic`, `align`, `indent`, `spaceBefore`, `spaceAfter`.
The `name` is what pandoc matches on (`custom-style` resolves by `w:name`, never by
`styleId` — the trap the analysis SKILL.md already documents).

`roles[]` — what the filter applies. `match` keys:

| key | meaning |
|---|---|
| `block` | `Header` / `Para` / `BlockQuote` / `CodeBlock` / `Table` / `*` |
| `level` | header level |
| `index` | only the Nth otherwise-matching block |
| `pattern` | Lua pattern against the block's plain text |
| `section` | only blocks under the header matching this pattern |
| `after` | role id; only match blocks after that role's last match |

`as`: `div` (default) or `para` (replace a Header with a styled paragraph).

Selectors are deliberately few. They must be writable by a 27B model and executable
deterministically; a general query language would be neither.

---

## 4. Who writes it, who reads it

```
template.docx
   │
   ├─ probe_template.py      → TEMPLATE_CONTRACT.md   (human-readable verdict)
   ├─ promote_roles.py       → measured direct-format clusters
   │        │
   │        └─ the AGENT names the clusters and writes the selectors
   │                                     ↓
   │                            <template>.map.json      ◄── THE BRIDGE
   │                                     │
content.md ──────────────────────────────┤
                                         ↓
                        build_and_gate_v2.sh
                          PREP   prep_reference.py --roles map.json
                          BUILD  pandoc --lua-filter sup_sub --lua-filter apply_roles
                          GATE   "role map fully matched"
```

The split is deliberate: **scripts measure, the agent names, gates verify.**
`promote_roles.py` reports that 17 paragraphs share
`hangingIndent=17.65pt, indent=16.95pt, size=8.5pt` and 11 others share `size=8.5pt`
alone — it cannot know the first cluster is a *reference list* and the second is
*affiliations*. That is a semantic judgement, which is what the agent is for.
Making the agent's judgement land in a machine-checkable file is what stops it
from being re-invented, differently, on the next run.

---

## 5. Measured

Four builds, all through `build_and_gate_v2.sh`, 2026-08-02:

| content | template | roles applied | gates | time |
|---|---|---|---|---|
| `no_style_noidung.md` | Springer | 4 (title, authors, affiliation×4, reference×13) | 9 PASS + 1 WARN | 20s |
| `test_noidung.md` | `test_format_template` | 3 (one optional, 0 matches) | 9 PASS + 2 WARN | 33s |
| `style_noidung.md` | `style_format_template` | 0 (no map) | 8 PASS + 1 WARN | 23s |
| **`no_style_noidung.md`** | **`test_format_template`** | **3 (different vocabulary)** | **9 PASS** | 29s |

The last row is the portability claim: the same unmodified content, a different
template, a different role vocabulary, only the JSON changed.

Against the shipped build of 2026-07-31, on the Springer pair:

| | shipped | with bridge |
|---|---|---|
| Distinct font sizes (template has 5) | 2 | **4** |
| Dangling style references | 31 | **0** |
| `view issues` | 66 | **19** |
| Superscript runs | 0 | **9** |
| Table style resolves | no (borderless) | **yes, borders cloned** |
| Title numbered as §1 | yes | **no** |

---

## 6. Problems that are NOT the bridge

Found while building it. Ordered by how much they cost.

### P1 — The font gate rewarded flattening *(fixed, then replaced entirely in §7)*

The original gate whitelisted exactly one font: `Normal`'s. **All three sample
templates are multi-font** (Springer: Times New Roman + Arial + Cambria Math +
Courier New + Segoe UI Symbol). So the gate passed only because the build had
thrown the other fonts away, and a *correct* multi-font build would have been
REJECTed. The gate was measuring the wrong thing in the wrong direction.

Replaced by a two-part rule: a font absent from the template fails outright; a font
present in it fails if its share of runs grows by more than 10 points. That still
catches the original disaster (Calibri 49 → 832 runs) without punishing fidelity.

### P2 — Character styles were never audited *(fixed)*

`test_format_template.docx` defines `BodyTextChar` carrying
`rFonts eastAsia="Calibri"` — the legacy-`.doc` poison the SKILL.md warns about.
pandoc's `VerbatimChar` is `basedOn="BodyTextChar"`, so every code run came out
Calibri and the build REJECTed. The font-audit list was a hand-written set of
**paragraph** style ids; character styles were structurally invisible to it. A
character style also cannot inherit from `Normal` — it hangs off
`DefaultParagraphFont` — so "strip the font and let it inherit" does not work there.

### P3 — PREP was ~160 process spawns *(fixed)*

A full build took **3m15s**, nearly all of it in PREP: one `officecli` process per
style operation. Batched through `officecli batch` (which is atomic, with a
per-op replay fallback), PREP dropped from ~150s to **6s** and the whole build to
20–33s. For an unattended agent loop this is the difference between usable and not.

### P4 — Role clustering ignored alignment *(fixed 2026-08-02, see §7)*

`promote_roles.py` clustered on a chosen `(size, bold, italic)` tuple and merged
the axes that actually carry meaning. Replaced by clustering on the **direct
property record** officecli reports, so the feature set is whatever the template
overrode. `test_format_template`'s centred cover lines and the Springer reference
list's hanging indent are now distinct clusters.

### P5 — Pagination artefacts are invisible to every gate *(open)*

Orphan headings at page feet, pages ending 25% empty, table columns breaking
mid-word (`Attention U-/Net`). All of these pass every structural check. They are
visible in the contact sheet — which the target model **cannot read**. This is the
one limit the toolchain does not remove; it can only be narrowed by inventing more
structural proxies.

### P6 — Author-side markdown conventions *(open, cheap)*

`---` thematic breaks render as grey rules; `(→ Table 1)` prints literally;
`<sup>` is a worse choice than `^…^` even though the filter now rescues it. These
belong in a short "writing for this pipeline" note, not in more code.

---

## 7. Is it still hardcoded?

*Revised 2026-08-02 after a second pass whose whole purpose was to delete the
remaining constants rather than widen them. Widening a hand-written list is not a
fix — it is the same guess with more entries.*

### What industry does with this problem

Nobody solves "infer a template's roles" in the Word world; the closest prior art is
in the PDF world, and it is instructive.

* **[GROBID](https://grobid.readthedocs.io/en/latest/Principles/)** assigns 68
  structural labels (title, author, affiliation, section head, reference…) from
  *layout tokens* that carry the full feature record — font size and name, bold,
  italic, superscript, bounding box — fed to a sequence model. It does **not**
  pick three features. Its usable lesson without a trained model: use the whole
  record, and prefer **relative** features (larger than the median) to absolute
  thresholds.
* **[Docling](https://arxiv.org/html/2408.09869v4)** and Marker reach the same
  structures with task-specific layout models; again, no hand-picked tuple.
* **[mammoth](https://github.com/mwilliamson/mammoth.js)** — the closest thing to a
  bridge in the docx world — makes the map **declarative and human-written**, and
  can embed it in the docx. It never tries to infer roles. That is the same
  division of labour this design already chose: measure mechanically, name
  editorially.

### The enabling discovery: officecli reports provenance

`officecli query <file> <selector> --json` returns, for every property, both the
resolved value and **where in the inheritance chain it came from**:

```
effective.font.eastAsia      = Calibri
effective.font.eastAsia.src  = /styles/BodyTextChar
```

and a property set **directly** on the run or paragraph has *no* `.src` at all.
That single fact converts three of the four constants from guesses into
measurements — and it is exactly the "use officecli where pandoc is opaque" move:
pandoc can neither tell you which style supplied a value nor which values a
template set by hand.

### The four constants, replaced

| Constant | Was | Now | Verified by |
|---|---|---|---|
| `PROBE_MD` | a markdown document I wrote, hoping it exercised every construct | `ast_probe.lua` emits one of **every pandoc Block and Inline constructor**, and self-reports any it fails to cover (`PROBE-UNCOVERED`) | finds `Heading7/8/9`, which markdown **cannot express** — `######` stops at 6, so the old probe found them only by luck |
| `FOREIGN_RPR` | strip `sz`/`szCs`/`color`/`rFonts` from copied pandoc styles, keep the rest | **alias, don't copy**: create `{name, basedOn}` and nothing else | `Title`, `AbstractTitle`, `Heading4`, `Caption`, `BlockText`, `SourceCode`, `VerbatimChar` now report **zero** align/italic/bold/size/spacing/indent in the prepared reference-doc |
| 10-point font share | a tolerance band | **provenance**: every font must occur in the template's vocabulary, and must arrive through a style the *template* defined — never through one PREP created, because aliases carry no formatting | catches the real leak and *names it*: `Calibri not in template (5 runs, from /styles/BodyTextChar)` — a leak that lived in `eastAsia` while `ascii` looked clean |
| `(size, bold, italic)` | a chosen feature tuple | **the direct-property record itself**: a role is a maximal set of paragraphs whose non-inherited properties are identical | Springer now separates references (`hangingIndent=17.65pt, size=8.5pt`, 17 paras) from affiliations (`size=8.5pt`, 11 paras) and figure captions (`bold, size=8.5pt`, 6 paras) — distinctions the tuple provably could not make |

Two of these are structural rather than parametric, which is why they are worth
more than a wider list:

* **Alias-don't-copy** does not *reduce* pandoc's typographic leakage, it makes it
  impossible: a style with no properties has nothing to impose.
* That in turn makes the font gate a checkable invariant instead of a statistic —
  *no PREP-created style may be the source of any value* — with no number in it.
  The two changes are one idea seen from both ends.

### Cost

Nothing regressed. All four content×template builds pass; a build is ~21s.
The Springer output still carries the template's full size palette (16 / 12 / 10 /
8.5pt) and `view issues` stays at 19, down from the shipped build's 66.

### What is honestly left

* `NON_VISUAL = ("markRPr.",)` — the paragraph-*mark* run properties are excluded
  from the role record. Justified rather than assumed: `markRPr` styles the pilcrow,
  not any text a reader sees, so it cannot be a typographic role. Everything that
  does affect rendering, including `widowControl`, is kept.
* `--max-roles` (default 12) truncates the ranked cluster list. It is a **display**
  cutoff, not a decision about what a role is: the full inventory is always
  computed and `--json` emits it. On the Springer template the 8 largest clusters
  cover 71 of 170 direct-formatted paragraphs; the tail is genuinely one-off
  formatting.
* The role *names* and the *selectors* remain the agent's judgement, by design.
  That is not a hardcode — it is the one editorial decision in the pipeline, and
  the map file exists precisely to make it explicit and checkable.

So the answer to "is it still hardcoded" is now narrower than last time: nothing in
the pipeline names a font, a size, a style id, a document structure, a property
list, or a tolerance. What remains is one justified exclusion, one display cutoff,
and the naming decision the whole design is built around.

---

## 8. Known limits

* **Verified on three templates**, all A4 single-section Latin-script documents with
  one main body font. Templates with text boxes, floating anchored figures, multiple
  `sectPr`, or chapter-restarting numbering are untested and are where the
  architecture would likely have to invert (keep the template's `document.xml` and
  replace only the body, the way Anthropic's docx skill edits existing files).
* **Every render is officecli's Chromium**, not Word. `officecli refresh` still needs
  Word + Windows, so TOC and PAGE fields stay unresolved until the user opens it.
* **`build_and_gate.sh` (v1) is still the default.** v2 now passes on all three
  templates and on a cross-combination, so promoting it is a decision, not a risk —
  but it is still your decision.
* The role map for `test_format_template.docx` was written as a portability probe.
  Its style values are measured, but the role *names* are provisional.
