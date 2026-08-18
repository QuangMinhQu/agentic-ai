# The pandoc style vocabulary, and the font audit over it

Both docx skills need the same two facts: **which styles pandoc will emit**, and **which of
them the template has already poisoned**. Neither may be typed from memory (invariants §9) —
pandoc ships the list inside its own reference-doc, and the template states its own font
vocabulary. This file holds the one block that measures both. The analysis skill pastes it
at step 1b; the build skill's PREP pastes the same block to decide what to alias.

## Why this exists as a numbered step and not as a warning

Measured across two cold-start runs on two different models: the poisoned-style warning,
written as prose in a "traps" section, had **0/2 compliance**. One model measured
`Body Text font.ea=Calibri`, reasoned in its trace that Calibri might leak, and shipped an
80-line contract that never mentioned it. The other never measured it. Nothing is wrong with
the sentence; a sentence is the wrong enforcement level.

## The block

```bash
EV="${TPL%.docx}.evidence"; mkdir -p "$EV"
pandoc --print-default-data-file reference.docx > "$EV/pandoc-ref.docx"
officecli query "$EV/pandoc-ref.docx" style --compact | sed 's/.*\t"\(.*\)"$/\1/' | sort -u > "$EV/pandoc-vocab.txt"
officecli query "$TPL" style --compact > "$EV/styles.tsv"

python3 - "$TPL" "$EV/pandoc-vocab.txt" "$EV/styles.tsv" <<'PY' | tee "$EV/vocab-audit.txt"
import subprocess, sys, re
tpl, vocabf, stylef = sys.argv[1:4]
def cli(*a): return subprocess.run(["officecli", *a], capture_output=True, text=True).stdout

# The legal font set is the template's own usage -- not a whitelist anyone chose.
stats = cli("view", tpl, "stats")
fonts = set(re.findall(r"^\s{2}(.+?):\s+\d+$",
            re.search(r"Font Usage:(.*?)(\n\n|\Z)", stats, re.S).group(1), re.M))

# A theme reference IS a font, one indirection away. Measured 2026-08-08: `TOC Heading`
# declares no literal font at all -- only font.asciiTheme=majorHAnsi -- and this template's
# theme resolves majorHAnsi to Cambria, which the template never uses. Skip this and the
# leak is invisible in every font.* slot you can see. NOTE the lazy quantifier: `raw` prints
# the whole part on one line and a greedy .* once swallowed 17 <w:style> elements.
raw, theme = cli("raw", tpl, "/theme"), {}
for kind, tag in (("major", "majorFont"), ("minor", "minorFont")):
    m = re.search(r"<a:%s>(.*?)</a:%s>" % (tag, tag), raw, re.S)
    if m:
        for el, key in (("latin", "HAnsi"), ("ea", "EastAsia"), ("cs", "Bidi")):
            t = re.search(r'<a:%s typeface="([^"]*)"' % el, m.group(1))
            if t and t.group(1):
                theme[kind + key] = t.group(1)

paths = {}
for line in open(stylef, encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) >= 3: paths[f[2].strip('"')] = f[0]

print("legal font vocabulary, measured from the template: %s" % ", ".join(sorted(fonts)))
print("%-24s %-9s %-40s %s" % ("pandoc emits", "present?", "declared fonts", "verdict"))
poisoned, unresolved = [], []
for name in [l.strip() for l in open(vocabf, encoding="utf-8") if l.strip()]:
    p = paths.get(name)
    if not p:
        continue                       # pandoc will create it; nothing declared yet
    slots, shown, bad = [], [], []
    for slot, val in re.findall(r"\bfont(?:\.(\w+))?=(\S+)", cli("get", tpl, p)):
        if slot and slot.endswith("Theme"):
            r = theme.get(val)
            slots.append(("%s->%s" % (slot, r or "?"), r or None))
        else:
            slots.append((slot or "ascii", val))
    for slot, val in slots:
        shown.append("%s=%s" % (slot, val or "UNRESOLVED"))
        if val is None: unresolved.append("%s %s" % (name, slot))
        elif val not in fonts: bad.append("%s=%s" % (slot, val))
    if bad: poisoned.append((name, bad))
    print("%-24s %-9s %-40s %s" % (name[:24], "yes", " ".join(shown)[:40] or "-",
          ("POISONED " + " ".join(bad)) if bad else "clean"))

print()
print("POISONED: %d style(s)%s" % (len(poisoned),
      "".join("\n  %s [%s] -- PREP must normalise these slots, or the font reaches every "
              "block pandoc puts on that style" % (n, " ".join(b)) for n, b in poisoned)))
if unresolved:
    print("THEME-UNRESOLVED: %s\n  the theme part declares no typeface for these slots; "
          "Word falls back at render time and this audit cannot see where." % ", ".join(unresolved))
PY
```

## Reading the output

The table is not for you to summarise — **step 7 pastes it into the contract verbatim**, and
the contract generator refuses to run if this file is missing. Two lines matter to the build:

* **`POISONED`** — every slot listed must be normalised by PREP's font audit. A character
  style cannot inherit from `Normal` (it hangs off `DefaultParagraphFont`), which is how a
  poisoned `Body Text Char` reaches `VerbatimChar` and turns every code run Calibri.
* **`THEME-UNRESOLVED`** — the theme declares no typeface for that slot. Nothing here can
  tell you what Word will render; say so in the contract rather than guessing.

## What this block found the first time it was run

On `test_format_template.docx`, unmodified, in a project where the whole evaluation had
reported **zero** poisoned styles:

```
Body Text        ea=Calibri                                POISONED
Body Text Char   ea=Calibri                                POISONED
TOC Heading      asciiTheme->Cambria hAnsiTheme->Cambria   POISONED
```

Injection-tested the same day: it fires on `Block Text` given `font.cs=Garamond` — a style
nobody had looked at, a font never seen in this project — and stays clean when the same style
is given `font.ascii=Arial`, a font the template genuinely uses.
