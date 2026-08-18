---
name: building-docx-from-template
description: >
  Builds a .docx from a Markdown content file plus a .docx template, so the output carries
  the content in the template's formatting. Prepares a reference-doc with officecli,
  converts with pandoc, repairs pandoc's two known OOXML bugs, then runs ten delivery
  gates that REJECT on failure. Use when the user has content in .md and a template .docx
  and wants them combined, says "ghép nội dung vào template", "build docx from markdown",
  "áp template", or supplies TEMPLATE_CONTRACT.md / <template>.map.json. NOT for analysing
  a template on its own — that is `analyzing-docx-template`.
---

# Building a DOCX from Markdown + Template

pandoc **writes** the document; officecli **prepares and repairs** it. Never the other way
round — see `references/invariants.md` §6 for the measurement that settles it.

**Read first:** `references/invariants.md`. Eleven rules, each with the incident that earned
it. Everything below is an application of them.

**Tools:** `officecli`, `pandoc`, standard shell. **Inputs:** `content.md`,
`template.docx`, optionally `<template>.map.json` (the role map — the bridge from
`analyzing-docx-template`) and `TEMPLATE_CONTRACT.md`.

**Ask the tool, don't guess a flag:** `officecli help docx <element>` is pinned to the
installed binary and outranks this file.

## The four phases

```
PREP    officecli   template.docx ─copy→ ref.docx, given every style pandoc can emit
BUILD   pandoc      content.md + ref.docx + 2 lua filters → out.docx
REPAIR  officecli   two schema-invalid OMML shapes pandoc 3.8 writes
GATE    both        10 assertions + contact sheet; any FAIL = do not deliver
```

A REJECT always points at one of those four. Work out which before changing anything.

## Setup

```bash
MD=content.md; TPL=template.docx; OUT=out.docx
MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""     # the role map, if one exists
SK=.opencode/skills/building-docx-from-template          # this skill's directory
W=$(mktemp -d); REF=$W/ref.docx; cp "$TPL" "$REF"        # never touch the template itself
```

## PREP — step 1 of 2: aliases, font audit, table borders

Paste this block whole. It is mechanical: nothing in it is a judgement call, and every
line implements an invariant named in the comment above it.

```bash
# The style vocabulary is MEASURED, never typed from memory (invariants §9): pandoc's
# shipped reference-doc, plus the styles pandoc INJECTS at write time (found by driving one
# of every AST constructor through ast_probe.lua), plus styles it merely REFERENCES and
# never defines (FigureTable is the measured case -- a reference Word resolves to nothing).
pandoc -o "$W/pref.docx" --print-default-data-file reference.docx
pandoc -f markdown -t docx --lua-filter "$SK/scripts/ast_probe.lua" /dev/null -o "$W/probe.docx" 2>"$W/probe.err"
grep '^PROBE-UNCOVERED' "$W/probe.err" && echo "  WARN the AST probe reports its own gap above"
unzip -p "$W/pref.docx"  word/styles.xml   > "$W/u.xml"
unzip -p "$W/probe.docx" word/styles.xml  >> "$W/u.xml"
unzip -p "$W/probe.docx" word/document.xml > "$W/pdoc.xml"

awk 'BEGIN{RS="<w:style "} NR>1{
  t="";id="";nm="";bo="";
  if (match($0,/w:type="[^"]*"/))           t =substr($0,RSTART+8, RLENGTH-9);
  if (match($0,/w:styleId="[^"]*"/))        id=substr($0,RSTART+11,RLENGTH-12);
  if (match($0,/<w:name w:val="[^"]*"/))    nm=substr($0,RSTART+15,RLENGTH-16);
  if (match($0,/<w:basedOn w:val="[^"]*"/)) bo=substr($0,RSTART+18,RLENGTH-19);
  if (id!="") printf "%s|%s|%s|%s\n", id, nm, t, bo
}' "$W/u.xml" | sort -u -t'|' -k1,1 > "$W/universe.txt"
for spec in "pStyle paragraph Normal" "rStyle character DefaultParagraphFont" "tblStyle table TableNormal"; do
  set -- $spec
  grep -oP "<w:$1 w:val=\"\K[^\"]+" "$W/pdoc.xml" | sort -u | while read -r sid; do
    grep -q "^$sid|" "$W/universe.txt" || echo "$sid|$sid|$2|$3" >> "$W/universe.txt"
  done
done

# What the template already has, its body font, and its deepest real heading.
officecli raw "$REF" /styles > "$W/tpl.xml"
grep -oP 'w:styleId="\K[^"]+' "$W/tpl.xml" | sort -u > "$W/have.txt"
BASE=$(awk 'BEGIN{RS="<w:style "} /w:styleId="Normal"/{if(match($0,/<w:rFonts[^>]*w:ascii="[^"]*"/)){s=substr($0,RSTART,RLENGTH); sub(/.*w:ascii="/,"",s); sub(/".*/,"",s); print s; exit}}' "$W/tpl.xml")
# A "font-silent" template declares a size but no font, leaving it to docDefaults.
[ -z "$BASE" ] && BASE=$(awk 'BEGIN{RS="<w:rPrDefault>"} NR==2{if(match($0,/w:ascii="[^"]*"/)){s=substr($0,RSTART,RLENGTH); sub(/w:ascii="/,"",s); sub(/"/,"",s); print s}}' "$W/tpl.xml")
DEEP=$(for n in 6 5 4 3 2 1; do grep -qx "Heading$n" "$W/have.txt" && { echo "Heading$n"; break; }; done)
echo "PREP base_font=${BASE:-(none)} deepest_heading=${DEEP:-none} template_styles=$(wc -l < "$W/have.txt")"

echo "[" > "$W/ops.json"; first=1
emit(){ [ $first = 0 ] && echo "," >> "$W/ops.json"; first=0; printf '%s' "$1" >> "$W/ops.json"; }

# ALIAS, DO NOT COPY (invariants §2): {name, basedOn} and nothing else. Heading 3-9 are
# absent from most templates -- chaining them onto the deepest heading the template DOES
# define inherits its real look instead of pandoc's.
while IFS='|' read -r id nm typ bo; do
  [ -z "$id" ] || [ "$id" = Normal ] && continue
  grep -qx "$id" "$W/have.txt" && continue
  case "$id" in
    Heading[3-9]) bo="${DEEP:-Normal}" ;;
    *) if [ -z "$bo" ] || { ! grep -qx "$bo" "$W/have.txt" && ! grep -q "^$bo|" "$W/universe.txt"; }; then
         case "$typ" in character) bo=DefaultParagraphFont ;; table) bo=TableNormal ;; *) bo=Normal ;; esac
       fi ;;
  esac
  grep -qx "$bo" "$W/have.txt" || grep -q "^$bo|" "$W/universe.txt" || bo=""
  [ -z "$nm" ] && nm="$id"
  if [ -n "$bo" ]; then
    emit "{\"command\":\"add\",\"parent\":\"/styles\",\"type\":\"style\",\"props\":{\"id\":\"$id\",\"name\":\"$nm\",\"type\":\"$typ\",\"basedOn\":\"$bo\"}}"
  else
    emit "{\"command\":\"add\",\"parent\":\"/styles\",\"type\":\"style\",\"props\":{\"id\":\"$id\",\"name\":\"$nm\",\"type\":\"$typ\"}}"
  fi
done < "$W/universe.txt"

# FONT AUDIT -- only on styles the TEMPLATE already carried, paragraph and CHARACTER alike.
# A character style cannot inherit from Normal (it hangs off DefaultParagraphFont), which is
# how a poisoned pre-existing BodyTextChar with rFonts eastAsia="Calibri" reached VerbatimChar
# and turned every code run Calibri. A style whose ascii font is one the template genuinely
# uses elsewhere (Arial headings on a Times body) is a deliberate choice -- leave it, and
# normalise only its ea/cs slots.
if [ -n "$BASE" ]; then
  TPLFONTS=$(grep -oP '<w:rFonts[^>]*>' "$W/tpl.xml" | grep -oP 'w:(ascii|hAnsi|eastAsia|cs)="\K[^"]+' | sort -u)
  cut -d'|' -f1 "$W/universe.txt" | sort -u | grep -vx Normal | grep -Fxf "$W/have.txt" > "$W/audit.txt"
  while read -r id; do
    DECL=$(awk -v id="$id" 'BEGIN{RS="<w:style "} index($0,"w:styleId=\""id"\"")>0{if(match($0,/w:ascii="[^"]*"/)){s=substr($0,RSTART,RLENGTH); sub(/w:ascii="/,"",s); sub(/"/,"",s); print s; exit}}' "$W/tpl.xml")
    if [ -n "$DECL" ] && [ "$DECL" != "$BASE" ] && grep -qxF "$DECL" <<<"$TPLFONTS"; then
      emit "{\"command\":\"set\",\"path\":\"/styles/$id\",\"props\":{\"font.ea\":\"$BASE\",\"font.cs\":\"$BASE\"}}"
    else
      emit "{\"command\":\"set\",\"path\":\"/styles/$id\",\"props\":{\"font.ascii\":\"$BASE\",\"font.hAnsi\":\"$BASE\",\"font.ea\":\"$BASE\",\"font.cs\":\"$BASE\"}}"
    fi
  done < "$W/audit.txt"
fi
echo "]" >> "$W/ops.json"
# One batch, not one process per op: atomic, and ~25x faster than looping officecli.
officecli batch "$REF" --input "$W/ops.json" 2>&1 | tail -1

# TABLE BORDERS. pandoc hard-codes the style NAME `Table` for every table it writes and Word
# ships no built-in by that name, so without this every border is lost. Three places a
# template can hold its table look, in priority order: tblBorders on a table STYLE; tcBorders
# on the first table INSTANCE (the common case, and the one that produced borderless output);
# neither -- in which case pandoc's own Table survives from the alias pass and inventing
# borders would be wrong. NOTE `officecli raw` prints one long line: a greedy `.*` here once
# swallowed 17 whole <w:style> elements into the new style. Always `-oP` with `.*?`.
BORD=$(grep -oP '<w:tblBorders>.*?</w:tblBorders>' "$W/tpl.xml" | head -1)
if [ -z "$BORD" ]; then
  TC=$(officecli raw "$REF" /document 2>/dev/null | grep -oP '<w:tcBorders>.*?</w:tcBorders>' | head -1)
  if [ -n "$TC" ]; then
    INNER=$(sed -e 's|<w:tcBorders>||' -e 's|</w:tcBorders>||' <<<"$TC"); KEEP=""
    for e in top bottom left right; do
      seg=$(grep -oP "<w:$e[^>]*/>" <<<"$INNER" | head -1)
      [ -n "$seg" ] && ! grep -q 'w:val="nil"' <<<"$seg" && KEEP="$KEEP$seg"
    done
    TOP=$(grep -oP '<w:top[^>]*/>' <<<"$KEEP" | head -1)
    # A cell's top rule read as a table rule also needs insideH, or only the outer edges rule.
    [ -n "$TOP" ] && KEEP="$KEEP$(sed 's|<w:top|<w:insideH|' <<<"$TOP")"
    [ -n "$KEEP" ] && BORD="<w:tblBorders>$KEEP</w:tblBorders>"
  fi
fi
if [ -n "$BORD" ]; then
  officecli remove "$REF" /styles/Table >/dev/null 2>&1
  officecli raw-set "$REF" /styles --xpath '//w:styles' --action append --xml \
    "<w:style xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\" w:type=\"table\" w:styleId=\"Table\"><w:name w:val=\"Table\"/><w:basedOn w:val=\"TableNormal\"/><w:tblPr>$BORD</w:tblPr></w:style>"
  echo "PREP table=cloned from template"
else
  echo "PREP table=pandoc default (template declares no borders -- correct, do not invent any)"
fi
```

`raw-set` reports `VALIDATION: N new error(s) introduced` when an append breaks the schema.
That message is the gate for this step — if you see it, the XML you built is wrong; stop
and fix it, do not carry on to BUILD.

## PREP — step 2 of 2: the role styles (only if a map exists)

Paste this block whole as well. It **compiles** `$MAP` into the batch; you author nothing
here. The naming judgement already happened in `analyzing-docx-template` and is recorded in
the map — this step only executes it (`invariants.md` §3).

*Why it is compiled and not transcribed:* on 2026-08-03 the hand-written version was
fault-injected five ways. Dropping one entry, or writing `10pt` where the map said `8.5pt`,
produced a document where **every delivery gate passed** while 8 runs silently rendered at
body size. `sed`/`grep` is not an option either — on the two-line entry shape `role-map.md`
documents, it drops `size` and `basedOn` without erroring. Hence a real JSON parser.

```bash
if [ -n "$MAP" ] && python3 -c 'import json,sys;sys.exit(0 if json.load(open(sys.argv[1])).get("styles") else 1)' "$MAP"; then
python3 - "$MAP" > "$W/roles.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
# Map key -> officecli prop. `indent` is written AND read back as `leftIndent`; the other
# names are identical on both sides, which is what lets gate 10 compare them directly.
GEO = {"size": "size", "align": "align", "indent": "leftIndent",
       "spaceBefore": "spaceBefore", "spaceAfter": "spaceAfter",
       "hangingIndent": "hangingIndent", "firstLineIndent": "firstLineIndent",
       "rightIndent": "rightIndent"}
ops = []
for s in m.get("styles", []):
    # invariants §2: a role style carries geometry and NEVER a font. Structural, not a
    # convention -- there is no branch below that can emit one, and a map that declares
    # one stops the build here rather than poisoning the font-provenance gate.
    bad = [k for k in s if k == "font" or k.startswith("font.")]
    if bad:
        sys.exit("REJECT: style %s declares %s -- invariants 2 forbids a font on a role style"
                 % (s.get("id"), bad))
    ops.append({"command": "add", "parent": "/styles", "type": "style",
                "props": {"id": s["id"], "name": s["name"],
                          "type": s.get("type", "paragraph"),
                          "basedOn": s.get("basedOn", "Normal")}})
    props = {GEO[k]: str(s[k]) for k in GEO if s.get(k) is not None}
    props.update({k: "true" for k in ("bold", "italic") if s.get(k)})
    if props:
        ops.append({"command": "set", "path": "/styles/" + s["id"], "props": props})
json.dump(ops, sys.stdout)
PY
officecli batch "$REF" --input "$W/roles.json" 2>&1 | tail -1

# PREFLIGHT -- diagnostic only, and deliberately weaker than the gate. Every style the map
# declares must now exist in the reference-doc; `batch` exits 1 when any `get` misses, so
# this costs one call and no parsing. Gate 10 is what compares the VALUES, on the delivered
# file, where it also catches damage done after PREP.
GETS=$(python3 -c 'import json,sys;m=json.load(open(sys.argv[1]));print(json.dumps([{"command":"get","path":"/styles/"+s["id"]} for s in m.get("styles",[])]))' "$MAP")
officecli batch "$REF" --commands "$GETS" >/dev/null 2>&1 \
  || echo "  PREFLIGHT REJECT: a style the map declares is missing from ref.docx -- stop, do not build"
fi
```

A `REJECT:` line from the compiler means the **map** is wrong, not this block. Fix
`$MAP` and re-run; never edit the generated `roles.json` by hand, because the next run
regenerates it and your edit disappears without a trace.

Then flush, because pandoc is about to read the file from disk:

```bash
officecli save "$REF"; officecli close "$REF"
```

## BUILD

```bash
ROLE_MAP="$MAP" pandoc -f markdown -t docx \
  --lua-filter="$SK/scripts/sup_sub.lua" --lua-filter="$SK/scripts/apply_roles.lua" \
  --reference-doc="$REF" "$MD" -o "$OUT" 2>"$W/roles.log" || { echo "REJECT: pandoc failed"; cat "$W/roles.log"; }
grep '^ROLE ' "$W/roles.log"
```

Filter order matters: `sup_sub` normalises inline markup first (pandoc's docx writer drops
raw-HTML `<sup>` silently, flattening affiliation markers), then `apply_roles` matches on
the resulting plain text. Both run **inside** pandoc — they are the only part of this
pipeline an agent cannot replace with tool calls, which is why they remain scripts.

Read the `ROLE` lines now, not later. Gate 9 will reject on a zero, but you want to know
*which* selector went stale while the map is still in front of you.

## REPAIR

pandoc 3.8 emits two schema-invalid OMML shapes. Both are mechanical and unconditional:
`m:rPr` carrying both `m:nor` and `m:sty` (the schema offers a choice, not both), and
`m:mcPr` children in the wrong order (count must precede mcJc).

```bash
officecli raw-set "$OUT" /document --xpath '//m:rPr[m:nor]/m:sty' --action remove
officecli raw-set "$OUT" /document --xpath '//m:mcPr' --action replace \
  --xml '<m:mcPr xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:count m:val="1"/><m:mcJc m:val="left"/></m:mcPr>'
officecli save "$OUT"; officecli close "$OUT"
```

`raw-set: XPath matched no elements` on either line is **normal** — it means this document
has no such shape (most documents have no multi-column equation). Both repairs are
unconditional precisely so you never have to decide whether they apply. Gate 1 is what
tells you whether a repair was actually needed and missed.

## GATE

Open `references/gates.md`, set `MD` / `TPL` / `OUT` / `MAP` / `ROLELOG=$W/roles.log`, and
paste the block whole. Then read every line it printed. `MAP` matters: gates 9 and 10 are
the two that check the role map, and both skip themselves when it is empty — so passing the
wrong `MAP` silently buys you a weaker gate set.

On any FAIL, that file's second table tells you which phase to look in. Fix the cause; a
weakened gate is a deleted gate (`invariants.md` §4).

## Report

Give the output path, the gate lines verbatim, then the limits — honestly:

```
visual_verification: screenshot   # you read the contact sheet
visual_verification: html         # screenshot failed, you read `view html` instead
visual_verification: none         # you looked at nothing -- say so plainly
```

Also state, every time: TOC and PAGE fields stay unresolved until the user opens the file in
Word (`officecli refresh` needs Word + Windows), and `validate` passing does not mean the
document looks right.

## When something is stranger than a gate message

`references/pandoc-officecli-gotchas.md` — the measured bug catalogue for pandoc 3.8 +
officecli. Load it when a gate fails in a way this file does not explain, or when a repair
needs extending. Not before; it is a lookup table, not a chapter.

**Escape hatches, lowest first:** L1 typed props (`--prop style=Heading1`) → L2 dotted attrs
(`ind.left=`, `pbdr.top=`, `font.ea=`) → L3 `raw-set` with raw XML. L3 has no schema
protection; always `validate` after.
