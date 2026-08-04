---
name: analyzing-docx-template
description: >
  Analyses a .docx TEMPLATE and writes TEMPLATE_CONTRACT.md plus <template>.map.json — the
  build plan `building-docx-from-template` consumes. Probes the file through two lenses
  (officecli = what it contains, pandoc = what it can reproduce), reports the style
  inventory with BOTH styleId and w:name, the measured effective formatting, whether the
  style definitions can be trusted, and which typographic roles live in direct formatting
  that no style name can hold. Use when the user supplies a template .docx and wants its
  structure/format analysed, says "phân tích template", "bóc format", "template contract",
  or before any markdown-into-template build. NOT for building the output document — that
  is `building-docx-from-template`.
---

# Analysing a DOCX Template

You **MEASURE** the template; you never describe it from memory. The output is a contract
another skill executes, so every line must be a fact a command produced.

**Read first:**
`../building-docx-from-template/references/invariants.md` — the nine rules both docx skills
obey. §3 is this skill's whole job: *scripts measure, the agent names, gates verify.*

**Tools:** `officecli`, `pandoc`, standard shell. **Ask the tool, don't guess:**
`officecli help docx <element>` is pinned to the installed binary and outranks this file.

## What you produce

| Artefact | Who writes it | Consumed by |
|---|---|---|
| `TEMPLATE_CONTRACT.md` | you, from measurements | a human, and you at build time |
| `<template>.map.json` | **you** — the one editorial decision in the pipeline | `building-docx-from-template`, executed |

The contract is prose for a reader. **The map is a file the build executes.** Prose cannot
carry a selector, and a role that matches nothing has to be catchable by a gate — which is
why the naming decision has to land in JSON, not in a sentence.

## Workflow

```
- [ ] 1 SURVEY   what the template contains, and what it actually uses
- [ ] 2 VERDICT  do the style definitions tell the truth? decide, then verify by hand
- [ ] 3 LENS B   what pandoc can see, therefore reproduce
- [ ] 4 ROLES    cluster the direct formatting no style name can hold
- [ ] 5 MAP      name those clusters and write the selectors  ← the judgement call
- [ ] 6 GATE     round-trip the template through itself
- [ ] 7 REPORT   contract path, verdict, and what is NOT verified
```

One step at a time; do not start N+1 before N printed output.

## 1 — Survey

```bash
TPL=template.docx
officecli view "$TPL" outline
officecli view "$TPL" stats          # Style Distribution = what the body actually uses
officecli raw "$TPL" /styles | grep -oP 'w:styleId="\K[^"]+' | sort -u | wc -l   # what it defines
```

Expect those two numbers to disagree violently: one real Word template **defines 680 styles
and uses 13**. List the defined ones only when you need them — dumping all 680 into the
contract destroys its usefulness and burns your context. Keep three groups:

* styles the body uses (from `view stats`),
* the styles pandoc will emit (`Body Text`, `First Paragraph`, `Compact`, `Block Text`,
  `Source Code`, `Image Caption`, `Table Caption`, `Captioned Figure`, `Figure`,
  `heading 1…9`, `Title`, `Subtitle`, `Author`, `Date`, `Abstract`, `Bibliography`,
  `TOC Heading`, `Hyperlink`, `Verbatim Char`, `Footnote Reference`, `Table` — the build
  skill measures this list rather than trusting it, and so should you if it matters),
* every table style.

For each kept style the contract needs **both identifiers**:

```bash
officecli get "$TPL" /styles/Heading1        # declared: size, font, bold, basedOn
officecli query "$TPL" style --compact       # styleId + name for everything at once
```

`styleId` ≠ `w:name`. Word derives the id by stripping non-ASCII and spaces:
`w:name="Bảng biểu - title"` → `styleId="Bngbiu-title"`, `"Grid Table Light"` →
`TableGridLight`. pandoc matches paragraph and character styles by **`w:name`** but table
styles by **`styleId`**. Carry both, always.

## 2 — Truthfulness verdict

A template can *have* styles whose definitions are fiction. Compare declared against
measured, and where they disagree **measured wins**:

```bash
officecli view "$TPL" annotated --start 40 --end 46   # what a real paragraph renders as
officecli get  "$TPL" /styles/Heading1                 # what the style claims
```

* **STYLE-TRUTHFUL** — definitions match what the document renders. A build can rely on
  style names alone.
* **DIRECT-FORMATTED** — some definitions lie. The build must flatten the measured values
  in: `officecli set REF /styles/Heading1 --prop size=13pt --prop bold=true`. This is real:
  a sample template declares `Heading1` at 18pt while every heading renders 13pt bold.
* **font-silent** — no style declares a font at all; it falls through to `docDefaults`.
  Gates must then use the docDefaults value, not the style's.

```bash
officecli raw "$TPL" /styles | grep -oP '<w:rPrDefault>.*?</w:rPrDefault>'   # the fallback
```

Note the `.*?`: `officecli raw` prints the whole part on **one line**, so a greedy `.*`
matches from the first opening tag to the last closing tag anywhere in the file. That
mistake once swallowed 17 whole `<w:style>` elements. Always `-oP` with a lazy quantifier.

## 3 — Lens B: what pandoc can see

```bash
pandoc -f docx+styles -t native "$TPL" | grep -oP '"custom-style" *, *"\K[^"]+' | sort | uniq -c | sort -rn
```

Anything that survives here is round-trip safe. Anything the template renders that does
*not* appear is carried by direct formatting — which is step 4's subject.

## 4 — Roles: the formatting no style name can hold

`--reference-doc` transfers **styles**. It transfers nothing that lives in direct run
formatting. A template can keep 170 of its 179 paragraphs on `Normal` and carry its entire
typographic identity in per-run overrides — title 16pt bold, affiliations 8.5pt, references
8.5pt with a hanging indent. pandoc has no style name to attach any of that to, so the
build collapses all of it to the body size, and **every structural gate still passes**,
because nothing is broken, only flattened.

A role is defined with nothing to choose:

> a **role** is a maximal set of paragraphs whose **direct** (non-inherited) property
> record is identical.

officecli makes that exact: it reports `effective.<prop>` plus `effective.<prop>.src` for an
inherited value, and the **bare** property for one set locally. So "the bare properties" is
precisely the set of local overrides, and the feature set is whatever the template itself
chose to override — data, not a decision. (An earlier version clustered on a hand-picked
`(size, bold, italic)` tuple; on three templates it collapsed 39/27/11 distinct formats down
to 6/7/4, merging exactly the axes that carried the meaning.)

```bash
# The field list comes from the schema, not from taste: every paragraph property officecli
# knows, minus the resolved values (effective.*) and the pilcrow's own formatting (markRPr.*,
# which styles the paragraph mark, not any text a reader sees).
FIELDS=$(officecli help docx paragraph | grep -oP '^  \K[a-zA-Z][a-zA-Z0-9.]*(?=\s{3})' \
         | grep -vE '^(effective|markRPr)\.' | grep -vE '^(style|paraId|numId|numLevel|start|listStyle|numFmt|text|outlineLvl|rStyle)$' \
         | paste -sd, -)

# Cluster the paragraphs still on Normal by their exact direct-property record, ranked by
# size, and print THREE REAL LINES OF TEXT from each. The text is the whole point: the
# property record tells you a cluster exists, only the text tells you what it is.
P=$(mktemp)
officecli query "$TPL" paragraph --compact --fields "$FIELDS" > "$P"
python3 - "$P" <<'PY'
import sys, collections
groups = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip("\n").split("\t")
    if len(f) < 4 or f[1] != "[Normal]":
        continue                      # already on a named style -- reachable without a role
    rec = " ".join(x for x in f[3:] if not x.endswith("="))
    if rec:
        groups[rec].append((f[0], f[2].strip('"')))
for n, (rec, items) in enumerate(sorted(groups.items(), key=lambda kv: -len(kv[1]))[:12], 1):
    # A cluster living entirely inside table cells is data, not typography. Naming it as a
    # role restyles somebody's results table -- measured on a real template, where a red
    # cluster that looked like template instructions was one highlighted row of numbers.
    tbl = sum(1 for p, _ in items if "/tbl" in p)
    where = ("body" if tbl == 0 else
             "ALL IN TABLE CELLS -- data, not a role" if tbl == len(items) else
             "%d of %d in table cells" % (tbl, len(items)))
    print("#%-2d  %3d paragraphs  [%s]\n     %s" % (n, len(items), where, rec))
    body = [t for p, t in items if "/tbl" not in p] or [t for _, t in items]
    for t in body[:3]:
        print("       | %s" % (t[:86] if t else "(empty paragraph)"))
    print()
PY
```

Paragraphs already on a real named style are skipped — they are reachable without a role.

Read the ranked list **with its sample text**. It will tell you that 17 paragraphs share
`hangingIndent=17.65pt, indent=16.95pt, size=8.5pt` and open with `[1] Kidney Disease:
Improving Global Outcomes…`, and that 11 others share `size=8.5pt` and read `Department of
Computer Science, …`. The property record proves a cluster exists; **only the text tells
you the first is a reference list and the second is affiliations.** That is the judgement,
and it is yours — but you now make it by reading, not by guessing.

Three things the output flags because each has produced a wrong role on a real template:

* **`ALL IN TABLE CELLS`** — that is somebody's data, not the template's typography.
* **Colour-only differences.** Records identical except `color=#444746` / `#1F1F1F` /
  `#000000` are Google-Docs export noise, not three roles. Merge them.
* **`(empty paragraph)` clusters.** Spacing belongs in `spaceBefore`/`spaceAfter`; an empty
  paragraph carries no role.

## 5 — Write the map

`references/role-map.md` has the schema, the selector semantics and worked examples. Write
`<template>.map.json` next to the template — the build finds it there with no configuration.

The map is now **executed literally**: the build compiles `styles[]` into its officecli
batch rather than retyping it, and gate 10 compares the delivered document back against
every value you wrote here. So a wrong number in this file is a wrong number in the output,
and nothing downstream will second-guess it. Copy from the cluster table, not from what the
template "should" be.

Two things to get right, both of which the build will check:

* **Every style you declare must have a role that reaches it**, or gate 9 rejects the build.
* **`required` defaults to true.** Set `"required": false` only when the section is
  genuinely optional for this *content type*, never to silence a selector you got wrong.

### Write the judgement, not the geometry

You author **one thing**: which numbered cluster from step 4 is which role, what to call it,
and which blocks of a document should get it. The geometry is copied out of the cluster you
point at — you never retype a measured number, so it cannot drift between step 4 and the map.
`id` is derived from the style name the way Word derives it, by stripping non-alphanumerics.

```bash
[ -s "$P" ] || { P=$(mktemp); officecli query "$TPL" paragraph --compact --fields "$FIELDS" > "$P"; }
PICK=$(mktemp); MAP="${TPL%.docx}.map.json"

# EDIT THIS. One entry per role. `cluster` is the #N from step 4; omit it for a role whose
# style needs no measured geometry. `match` semantics: references/role-map.md.
cat > "$PICK" <<'JSON'
[
  { "cluster": 6, "id": "affiliation", "style": "Tpl Affiliation",
    "match": { "block": "Para", "pattern": "^Khoa " },
    "why": "centred italic lines naming the department, one under each author" },

  { "cluster": 5, "id": "reference", "style": "Tpl Reference",
    "match": { "block": "Para", "section": "^(References|Tài liệu tham khảo)" },
    "why": "every paragraph under the references heading; the 28.1pt hanging indent is what makes them read as a list" }
]
JSON

python3 - "$P" "$PICK" "$TPL" "$MAP" <<'PY'
import json, sys, re, collections, datetime, os
paras, pickf, tpl, out = sys.argv[1:5]
groups = {}
for line in open(paras):
    f = line.rstrip("\n").split("\t")
    if len(f) < 4 or f[1] != "[Normal]":
        continue
    kept = [x for x in f[3:] if not x.endswith("=")]
    rec = " ".join(kept)
    if rec:
        groups.setdefault(rec, {"fields": kept, "n": 0})["n"] += 1
ranked = sorted(groups.values(), key=lambda g: -g["n"])
# Only these reach a style. Everything else the cluster carries -- colour, font.*, size.cs,
# lineRule, lineSpacing -- is deliberately dropped: a role style never sets a font
# (invariants 2), and the rest is export noise or not expressible on a paragraph style.
GEOM = {"size", "align", "indent", "spaceBefore", "spaceAfter",
        "hangingIndent", "firstLineIndent", "rightIndent"}
BOOL = {"bold", "italic"}
styles, roles, warn = [], [], []
for p in json.load(open(pickf)):
    s = {"id": re.sub(r"[^A-Za-z0-9]", "", p["style"]), "name": p["style"],
         "basedOn": "Normal"}
    if "cluster" in p:
        g = ranked[p["cluster"] - 1]
        for field in g["fields"]:
            k, _, v = field.partition("=")
            if k in GEOM:
                s[k] = v
            elif k in BOOL and v == "True":
                s[k] = True
        s["measured"] = "cluster #%d, %d paragraphs: %s" % (
            p["cluster"], g["n"], " ".join(g["fields"]))
        if not (GEOM | BOOL) & set(s):
            warn.append("cluster #%d contributed no usable geometry" % p["cluster"])
    styles.append(s)
    r = {"id": p["id"], "style": p["style"], "match": p["match"]}
    for k in ("as", "required", "why"):
        if k in p:
            r[k] = p[k]
    roles.append(r)
json.dump({"template": os.path.basename(tpl),
           "generated": datetime.date.today().isoformat(),
           "verdict": "DIRECT-FORMATTED",
           "note": "TODO: one sentence on where this template keeps its look.",
           "styles": styles, "roles": roles},
          open(out, "w"), indent=2, ensure_ascii=False)
print("wrote %s -- %d styles, %d roles" % (out, len(styles), len(roles)))
for w in warn:
    print("  WARN " + w)
PY
```

Then open `$MAP`, fix the `verdict` and `note`, and read the `measured` lines: they carry the
full cluster record, so you can see at a glance what was dropped and whether that was right.

Then run this integrity check before you hand the map over. It catches the four ways a map
can be internally inconsistent — all of which produce a build that fails confusingly, or
worse, silently:

```bash
MAP="${TPL%.docx}.map.json"
python3 - "$MAP" <<'PY'
import json, sys, collections, os
path = sys.argv[1]
if not os.path.exists(path):
    sys.exit("MAP ABSENT: %s\n  Fine only if the template is STYLE-TRUTHFUL. Otherwise the "
             "build runs with zero roles and flattens the template's direct formatting "
             "while every structural gate still passes." % path)
try:
    m = json.load(open(path))
except json.JSONDecodeError as e:
    sys.exit("MAP UNPARSEABLE: %s" % e)
styles, roles = m.get("styles", []), m.get("roles", [])
bad = []
for i, s in enumerate(styles):
    for k in ("id", "name"):
        if not s.get(k):
            bad.append("styles[%d] has no %r" % (i, k))
    fonts = sorted(k for k in s if k == "font" or k.startswith("font."))
    if fonts:
        bad.append("style %r declares %s -- a role style carries geometry and never a font "
                   "(invariants 2)" % (s.get("id"), fonts))
for key, label in (("id", "style id"), ("name", "style name")):
    counts = collections.Counter(s[key] for s in styles if s.get(key))
    bad += ["duplicate %s: %r" % (label, v) for v, n in sorted(counts.items()) if n > 1]
names = {s["name"] for s in styles if s.get("name")}
used = {r["style"] for r in roles if r.get("style")}
for r in roles:
    if r.get("style") not in names:
        bad.append("role %r points at style %r, which styles[] does not define"
                   % (r.get("id"), r.get("style")))
bad += ["style %r is declared but no role reaches it -- gate 9 will reject the build" % n
        for n in sorted(names - used)]
print("MAP OK: %d styles, %d roles" % (len(styles), len(roles)) if not bad
      else "MAP REJECT\n  " + "\n  ".join(bad))
PY
```

`MAP REJECT` means fix the map before writing the contract. Do not hand a rejected map to
the build; the failures it lists are exactly the ones the build reports late and obscurely.

## 6 — The free gate: the template is its own known-answer test

The template already contains valid content, so round-tripping it through the pipeline
tests the contract at zero cost:

```bash
pandoc -f docx+styles -t markdown --extract-media=/tmp/m "$TPL" -o /tmp/rt.md
pandoc -f markdown -t docx --reference-doc="$TPL" /tmp/rt.md -o /tmp/rt.docx
diff <(officecli view "$TPL"     stats | sed -n '/Style Distribution/,/Font Usage/p') \
     <(officecli view /tmp/rt.docx stats | sed -n '/Style Distribution/,/Font Usage/p')
```

Expected and **not** failures: `Normal` becomes `Body Text` + `First Paragraph` (pandoc
always renames body text); empty paragraphs disappear (officecli's own `view issues` calls
rows of them a defect); fonts drift to Calibri if the reference-doc lacks pandoc's style
names — that last one is precisely what the build's PREP exists to fix, so it is a finding,
not a bug.

A mismatch in `heading N` / `toc N` / custom-style **counts** IS a failure: the contract
missed something. Fix it and re-run.

## 7 — Report

Write `TEMPLATE_CONTRACT.md` with: the outline; the filtered style inventory carrying both
identifiers and declared-vs-measured; the verdict; the roles you named and why; the table
situation; and the gate contract (`font_whitelist`, `expected_tables`, accepted
non-defects). Then hand over:

```
contract: TEMPLATE_CONTRACT.md
map:      <template>.map.json   | none (template is STYLE-TRUTHFUL)
verdict:  STYLE-TRUTHFUL | DIRECT-FORMATTED | font-silent
font_whitelist: <font>
visual_verification: screenshot | html | none
```

`officecli view "$TPL" screenshot --grid auto -o /tmp/t.png` renders the template's real
page rhythm. Claim `screenshot` **only if you actually read the PNG** (`invariants.md` §8);
otherwise say `none` plainly. `officecli refresh` needs Word + Windows, so TOC page numbers
stay unresolved either way.

Then stop. Building the document is `building-docx-from-template`'s job.

## Traps that are real (all measured, none hypothetical)

* **`officecli add` on an existing style no-ops silently.** No error, no warning. Probe
  before proposing an `add`.
* **A style that exists may be poisoned.** A pre-existing `BodyText` carrying
  `<w:rFonts w:eastAsia="Calibri"/>` from a legacy `.doc` beats `docDefaults` and turns the
  output Calibri. Presence is not correctness — report the `rPr`, not just the name.
* **`validate` passing means nothing about design.** It catches schema errors only.
* **`grep -c` on `officecli raw` output counts lines, not matches** — and the raw part is
  one line, so it always answers 1. Use `grep -o … | wc -l`.
