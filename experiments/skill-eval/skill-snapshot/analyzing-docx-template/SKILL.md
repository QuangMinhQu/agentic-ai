---
name: analyzing-docx-template
description: >
  Analyses a .docx TEMPLATE and writes TEMPLATE_CONTRACT.md plus <template>.map.json — the
  build plan `building-docx-from-template` consumes. Probes the file through two lenses
  (officecli = what it contains, pandoc = what it can reproduce), leaves every measurement in
  a <template>.evidence/ ledger, computes whether the style definitions can be trusted, and
  compiles the typographic roles that live in direct formatting into a stamped, validated
  map. Use when the user supplies a template .docx and wants its structure/format analysed,
  says "phân tích template", "bóc format", "template contract", or before any
  markdown-into-template build. NOT for building the output document — that is
  `building-docx-from-template`.
---

# Analysing a DOCX Template

You **MEASURE** the template; you never describe it from memory. Every block writes its
output to a file, and the two deliverables are generated from those files — so a value no
command produced cannot appear in either one.

**Read first:**
`../building-docx-from-template/references/invariants.md` — the eleven rules both docx skills
obey. §3 is this skill's whole job: *scripts measure, the agent names, gates verify.*

**Tools:** `officecli`, `pandoc`, standard shell. **Ask the tool, don't guess:**
`officecli help docx <element>` is pinned to the installed binary and outranks this file.

## What you produce

| Artefact | Who writes it | Consumed by |
|---|---|---|
| `<template>.evidence/` | the blocks | steps 6 and 7 |
| `<template>.map.json` | the compiler, from **your** `pick.json` | `building-docx-from-template`, executed |
| `TEMPLATE_CONTRACT.md` | generated from the ledger | a human, and you at build time |

You hand-author exactly **one file** in this entire skill: `pick.json` at step 5 — which
numbered cluster is which role, what to call it, and what shape its selector keys on. Step 5
calls itself the one editorial decision in the pipeline because it is the only one left.

## Workflow

```
- [ ] 1  SURVEY    what the template contains, and what it actually uses
- [ ] 1b VOCAB     which pandoc-emitted styles the template has already poisoned
- [ ] 2  VERDICT   compute whether the definitions tell the truth
- [ ] 3  LENS B    what pandoc can see, and the free round-trip gate
- [ ] 4  ROLES     cluster the direct formatting no style name can hold
- [ ] 5  PICK      name those clusters and write the selectors   ← the judgement call
- [ ] 6  COMPILE   compile, stamp, dry-run, validate             ← one block
- [ ] 7  REPORT    generate the contract from the ledger
```

One step at a time; do not start N+1 before N printed output. Paste every block whole. The
only file you write by hand is `pick.json`.

## 1 — Survey

```bash
TPL=template.docx                 # <-- EDIT THIS, then paste the rest unchanged
[ -f "$TPL" ] || { echo "TPL is still the placeholder -- point it at the real .docx"; exit 1; }
EV="${TPL%.docx}.evidence"; mkdir -p "$EV/declared"
officecli view "$TPL" outline
officecli view "$TPL" stats | tee "$EV/stats.txt"
officecli query "$TPL" style --compact > "$EV/styles.tsv"
sed -n '/Style Distribution/,/Font Usage/p' "$EV/stats.txt" \
  | grep -oP '^\s{2}\K[^:]+(?=:\s+\d+)' | sort -u > "$EV/used-styles.txt"
printf 'defines %s styles, uses %s\n' "$(wc -l < "$EV/styles.tsv")" "$(wc -l < "$EV/used-styles.txt")"

# One verbatim `officecli get` per style the body uses. The contract's `declared` column is
# a slice of these files -- which is why a fabricated property has nowhere to live.
while read -r nm; do
  p=$(awk -F'\t' -v n="\"$nm\"" '$3==n{print $1; exit}' "$EV/styles.tsv")
  [ -n "$p" ] && officecli get "$TPL" "$p" > "$EV/declared/$(echo "$nm" | tr ' /' '__').txt"
done < "$EV/used-styles.txt"
```

Expect the two numbers to disagree violently: one real Word template **defines 680 styles and
uses 13**. Only the used ones are measured into `declared/` — dumping all 680 into the
contract destroys its usefulness and burns your context.

`styleId` ≠ `w:name`. Word derives the id by stripping non-ASCII and spaces:
`w:name="Bảng biểu - title"` → `styleId="Bngbiu-title"`, `"Grid Table Light"` →
`TableGridLight`. pandoc matches paragraph and character styles by **`w:name`** but table
styles by **`styleId`**. `styles.tsv` carries both; never carry only one.

## 1b — The pandoc vocabulary, and what the template has poisoned

Paste the block in `references/style-vocabulary.md`. It measures pandoc's own emitted-style
list from pandoc's reference-doc, measures the legal font set from the template's own usage,
resolves theme font references, and prints one row per style with a `POISONED` verdict.

Step 7 pastes that table into the contract verbatim and **refuses to generate a contract if
this step never ran**. Do not summarise it here.

## 2 — Truthfulness verdict, computed

A template can *have* styles whose definitions are fiction. That is a counting question, not
a judgement: for each style the body uses, how many of its own paragraphs locally override a
property that style declares, with a different value?

Three models — including a frontier one — produced three different answers when this was an
enum they chose from. It is now derived (invariants §10).

```bash
python3 - "$TPL" "$EV" <<'PY' | tee "$EV/verdict-report.txt"
import subprocess, sys, json, os, re, collections
tpl, EV = sys.argv[1:3]
cli = lambda *a: subprocess.run(["officecli", *a], capture_output=True, text=True).stdout
F = "style,size,bold,italic,align,effective.size,effective.bold,effective.align"
open(os.path.join(EV, "measured.tsv"), "w").write(cli("query", tpl, "paragraph", "--compact", "--fields", F))

by_style, normal_real = collections.defaultdict(list), 0
for line in open(os.path.join(EV, "measured.tsv"), encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) < 4: continue
    name, text = f[1].strip("[]"), f[2].strip('"')
    props = {k: v for k, _, v in (x.partition("=") for x in f[3:]) if v}
    if name == "Normal":
        if text and text != "(empty)" and "/tbl" not in f[0]: normal_real += 1
    else:
        by_style[name].append(props)

paths = {}
for line in open(os.path.join(EV, "styles.tsv"), encoding="utf-8"):
    g = line.rstrip("\n").split("\t")
    if len(g) >= 3: paths[g[2].strip('"')] = g[0]

contradicted, any_font = [], []
for nm, paras in sorted(by_style.items()):
    raw = cli("get", tpl, paths[nm]) if nm in paths else ""
    if re.search(r"\bfont(\.\w+)?=", raw): any_font.append(nm)
    declared = dict(re.findall(r"\b(size|bold|italic|align)=(\S+)", raw))
    contra = ["%s=%s but %d/%d paragraphs say otherwise" % (p, want,
              sum(1 for pr in paras if p in pr and pr[p] != want), len(paras))
              for p, want in declared.items()
              if any(p in pr and pr[p] != want for pr in paras)]
    print("%-24s %-30s %s" % (nm[:24], " ".join("%s=%s" % kv for kv in declared.items())[:30] or "-",
                              "; ".join(contra) or "truthful"))
    if contra: contradicted.append(nm)

truthful, required = not contradicted, normal_real > 0
label = {(True, False): "STYLE-TRUTHFUL", (True, True): "TRUTHFUL+ROLES",
         (False, True): "DIRECT-FORMATTED", (False, False): "DEFINITIONS-LIE"}[(truthful, required)]
json.dump({"definitions_truthful": truthful, "map_required": required, "label": label,
           "contradicted": contradicted, "normal_real_text": normal_real,
           "font_silent": not any_font,
           "font_note": ("no used style declares a font; it falls through to docDefaults"
                         if not any_font else "declared by: " + ", ".join(any_font))},
          open(os.path.join(EV, "verdict.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("\n%s   truthful=%s  map_required=%s (%d paragraphs on Normal carry real text)"
      % (label, truthful, required, normal_real))
PY
officecli raw "$TPL" /styles | grep -oP '<w:rPrDefault>.*?</w:rPrDefault>'   # the docDefaults fallback
```

Note the `.*?`: `officecli raw` prints the whole part on **one line**, so a greedy `.*`
matches from the first opening tag to the last closing tag anywhere in the file. That mistake
once swallowed 17 whole `<w:style>` elements.

The four labels are a 2×2, not a list to choose from. `TRUTHFUL+ROLES` is the state that had
no name and caught every model that met it: the definitions are honest **and** the template
still keeps a role in direct formatting, so the map is not optional.

## 3 — Lens B, and the free gate

The template already contains valid content, so round-tripping it through the pipeline tests
the contract at zero cost — and produces the corpus step 6's dry-run runs against.

```bash
pandoc -f docx+styles -t native "$TPL" | grep -oP '"custom-style" *, *"\K[^"]+' | sort | uniq -c | sort -rn
pandoc -f docx+styles -t markdown --extract-media=/tmp/m "$TPL" -o "$EV/roundtrip.md"
pandoc -f markdown -t docx --reference-doc="$TPL" "$EV/roundtrip.md" -o "$EV/rt.docx"
diff <(officecli view "$TPL"       stats | sed -n '/Style Distribution/,/Font Usage/p') \
     <(officecli view "$EV/rt.docx" stats | sed -n '/Style Distribution/,/Font Usage/p') \
     | tee "$EV/census.diff"
```

Anything that survives lens B is round-trip safe; anything the template renders that does not
appear is carried by direct formatting — step 4's subject.

Expected and **not** failures: `Normal` becomes `Body Text` + `First Paragraph` (pandoc always
renames body text); empty paragraphs disappear; fonts drift to Calibri if the reference-doc
lacks pandoc's style names — that last one is what the build's PREP exists to fix, so it is a
finding, not a bug.

A mismatch in `heading N` / `toc N` / **custom-style counts IS a failure**, and an
explanation is not a waiver. Both cold-start runs waved through a `2 → 1` custom-style drop
with a plausible caption-wrapping story that neither verified. If you believe two paragraphs
merged, name them and show it in the contract; otherwise the census difference stands as a
failure.

## 4 — Roles: the formatting no style name can hold

`--reference-doc` transfers **styles**. It transfers nothing that lives in direct run
formatting. A template can keep 170 of its 179 paragraphs on `Normal` and carry its entire
typographic identity in per-run overrides — title 16pt bold, affiliations 8.5pt, references
8.5pt with a hanging indent. pandoc has no style name to attach any of that to, so the build
collapses all of it to the body size, and **every structural gate still passes**, because
nothing is broken, only flattened.

A role is defined with nothing to choose:

> a **role** is a maximal set of paragraphs whose **direct** (non-inherited) property record
> is identical.

officecli makes that exact: it reports `effective.<prop>` plus `effective.<prop>.src` for an
inherited value, and the **bare** property for one set locally. So the feature set is whatever
the template itself chose to override — data, not a decision. (An earlier version clustered on
a hand-picked `(size, bold, italic)` tuple; on three templates it collapsed 39/27/11 distinct
formats down to 6/7/4, merging exactly the axes that carried the meaning.)

```bash
# The field list comes from the schema, not from taste: every paragraph property officecli
# knows, minus the resolved values (effective.*) and the pilcrow's own formatting (markRPr.*,
# which styles the paragraph mark, not any text a reader sees).
FIELDS=$(officecli help docx paragraph | grep -oP '^  \K[a-zA-Z][a-zA-Z0-9.]*(?=\s{3})' \
         | grep -vE '^(effective|markRPr)\.' | grep -vE '^(style|paraId|numId|numLevel|start|listStyle|numFmt|text|outlineLvl|rStyle)$' \
         | paste -sd, -)
officecli query "$TPL" paragraph --compact --fields "$FIELDS" > "$EV/paragraphs.tsv"

python3 - "$EV" <<'PY' | tee "$EV/clusters.txt"
import sys, os, collections
EV = sys.argv[1]
groups = collections.defaultdict(list)
for line in open(os.path.join(EV, "paragraphs.tsv"), encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) < 4 or f[1] != "[Normal]":
        continue                      # already on a named style -- reachable without a role
    rec = " ".join(x for x in f[3:] if not x.endswith("="))
    if rec: groups[rec].append((f[0], f[2].strip('"')))

ranked = sorted(groups.items(), key=lambda kv: -len(kv[1]))
out = open(os.path.join(EV, "clusters.tsv"), "w", encoding="utf-8")
shown = 0
for n, (rec, items) in enumerate(ranked, 1):
    tbl  = sum(1 for p, _ in items if "/tbl" in p)
    body = [t for p, t in items if "/tbl" not in p and t and t != "(empty)"]
    out.write("%d\t%d\t%d\t%d\t%s\n" % (n, len(items), tbl, len(body), rec))
    # EVERY cluster carrying real text is printed, however far down the ranking. Measured
    # 2026-08-08: this template has 14 clusters, the old block printed the top 12, and #13
    # carried real text. A cluster nobody is shown cannot become a role -- which is the
    # flattening finding one level up. Clusters with no real text are capped at 12.
    if not body and shown >= 12:
        continue
    shown += 1
    where = ("body" if tbl == 0 else
             "ALL IN TABLE CELLS -- data, not a role" if tbl == len(items) else
             "%d of %d in table cells" % (tbl, len(items)))
    print("#%-2d  %3d paragraphs  [%s]\n     %s" % (n, len(items), where, rec))
    for t in (body or [t for _, t in items])[:3]:
        print("       | %s" % (t[:86] if t else "(empty paragraph)"))
    print()
out.close()
PY
```

Read the ranked list **with its sample text**. It will tell you that 17 paragraphs share
`hangingIndent=17.65pt, indent=16.95pt, size=8.5pt` and open with `[1] Kidney Disease:
Improving Global Outcomes…`, and that 11 others share `size=8.5pt` and read `Department of
Computer Science, …`. The property record proves a cluster exists; **only the text tells you
the first is a reference list and the second is affiliations.** That is the judgement, and it
is yours — but you now make it by reading, not by guessing.

Three things the output flags because each has produced a wrong role on a real template:

* **`ALL IN TABLE CELLS`** — that is somebody's data, not the template's typography.
* **Colour-only differences.** Records identical except `color=#444746` / `#1F1F1F` /
  `#000000` are Google-Docs export noise, not three roles. Merge them.
* **`(empty paragraph)` clusters.** Spacing belongs in `spaceBefore`/`spaceAfter`; an empty
  paragraph carries no role.

## 5 — PICK: the one file you write

Write `$EV/pick.json` — the schema and worked examples are in `references/map-compiler.md`,
the selector semantics in `references/role-map.md`. Read `role-map.md` before writing a
selector; the three non-negotiable rules there (never a font, never the template's own sample
text, Lua patterns and not regex) are enforced by step 6 and will reject the map rather than
warn you.

**The map serves the template, not the document in front of you.** Write a role for every
cluster carrying real text and every section the template has. A cluster you do not turn into
a role needs a one-line reason in `skipped`. A role a content type may legitimately lack is
`"required": false` — *"this particular content file does not need it"* is never a reason to
omit a role, and step 6 counts what you covered against what step 4 found. Run 1 wrote 1 role
of 7 for exactly that reason, and its own trace records the moment: *"so the real content .md
needs no role from the template!"*

Copy geometry from nothing. You name clusters; the compiler copies their measured record, so
a number cannot drift between step 4 and the map.

## 6 — Compile, stamp, dry-run, validate

Paste the block in `references/map-compiler.md`. It compiles `pick.json` into
`<template>.map.json`, stamps it, runs the build's own role filter against the template's
round-trip markdown and — if the task supplied a content `.md` — against that too, then
validates and only then promotes the candidate to the real map path.

Set `CONTENT=path/to/content.md` before pasting if you have one. Without it, every selector
that the template does not answer is reported `UNVERIFIED`, because a dead selector and a
legitimate shape selector are indistinguishable with one corpus.

`MAP REJECT` means fix `pick.json` and re-run the whole block. Never edit the generated map:
the stamp records a hash of its own body, so a hand edit is rejected on the next read.

The validation lives in `scripts/compile_map.py` and the stamp records that script's own
sha. **Do not retype it, shorten it, or work around a rejection by rewriting the selector
until the message stops** — every rejection names the measurement that produced it, and a
map stamped by anything but the shipped script is refused by gate 10.

## 7 — Report

Paste the block in `references/evidence.md`. It generates `TEMPLATE_CONTRACT.md` from the
ledger, and refuses to generate anything if a step never ran. You supply two things and
nothing else: the role names already in `pick.json`, and one sentence for `note` on where
this template keeps its look.

Then state what remains unverified, which the generated contract already lists: layout (gates
1-10 are structural and nothing has seen a rendered page), every role marked `UNVERIFIED` or
`DEAD`, and TOC page numbers, which need Word on Windows.
