# The delivery gates — paste the block, then read every line

Ten assertions plus a visual pass. **Any FAIL means do not deliver.** Fix the cause, never
the gate (`invariants.md` §4). A gate you did not run is a gate that FAILed, so paste the
block whole rather than retyping the parts that look relevant.

Set the five variables first; `ROLELOG` is the file you captured pandoc's stderr into, and
`MAP` is the role map the build used — gates 9 and 10 both skip themselves when it is empty,
so an empty `MAP` here is a quietly weaker gate set, not a neutral default.

```bash
MD=content.md; TPL=template.docx; OUT=out.docx; ROLELOG=/tmp/roles.log
MAP="${TPL%.docx}.map.json"; [ -f "$MAP" ] || MAP=""
fail=0; g(){ if [ "$2" = 0 ]; then echo "  OK   $1"; else echo "  FAIL $1 -- $3"; fail=1; fi; }
echo "GATES for $OUT"

# 1. Schema. Necessary, nowhere near sufficient.
officecli validate "$OUT" 2>&1 | grep -q "no errors found"
g "schema validate" $? "$(officecli validate "$OUT" 2>&1 | head -2 | tail -1)"

# 2. Literal LaTeX leak. A formula that failed to parse still produces a schema-valid
#    file, so gate 1 cannot see this one.
LEAK=$(officecli view "$OUT" text 2>/dev/null | grep -coE '\\(big|Big|mathcal|mathbf|left|right|frac|sum|text|alpha|beta|lambda|sigma|tau)')
[ "$LEAK" -eq 0 ]; g "no literal LaTeX tokens" $? "$LEAK line(s) leaked"

# 3. Font provenance. Not a whitelist and not a threshold: officecli reports where every
#    effective value came from, so both conditions are facts.
#      (a) every font in the output occurs in the template's vocabulary (used OR declared),
#      (b) every font arrives via a style the TEMPLATE defined, or docDefaults -- never via
#          a style PREP created, because those are aliases that carry no formatting.
#    (a) alone misses the measured bug: Calibri leaked through eastAsia while ascii was clean.
officecli raw "$TPL" /styles > /tmp/g_tpl.xml
{ grep -oP '<w:rFonts[^>]*>' /tmp/g_tpl.xml | grep -oP 'w:(ascii|hAnsi|eastAsia|cs)="\K[^"]+'
  officecli query "$TPL" run --compact --fields effective.font.ascii,effective.font.hAnsi,effective.font.eastAsia,effective.font.cs 2>/dev/null \
    | grep -oP 'effective\.font\.[a-zA-Z]+=\K[^\t]+'
} | sort -u > /tmp/g_fonts.ok
{ grep -oP 'w:styleId="\K[^"]+' /tmp/g_tpl.xml | sed 's|^|/styles/|'; echo /docDefaults; } | sort -u > /tmp/g_srcs.ok
officecli query "$OUT" run --compact --fields effective.font.ascii,effective.font.ascii.src,effective.font.hAnsi,effective.font.hAnsi.src,effective.font.eastAsia,effective.font.eastAsia.src,effective.font.cs,effective.font.cs.src 2>/dev/null \
 | tr '\t' '\n' | grep -P '^effective\.font\.' \
 | awk -F= '{k=$1; sub(/^effective\.font\./,"",k); if (k ~ /\.src$/) print "SRC\t"$2; else print "FONT\t"$2}' \
 | sort -u > /tmp/g_seen.txt
: > /tmp/g_bad.txt
awk -F'\t' '$1=="FONT" && $2!=""{print $2}' /tmp/g_seen.txt | while read -r f; do
  grep -qxF "$f" /tmp/g_fonts.ok || echo "font not in template: $f" >> /tmp/g_bad.txt; done
awk -F'\t' '$1=="SRC" && $2!=""{print $2}' /tmp/g_seen.txt | while read -r s; do
  grep -qxF "$s" /tmp/g_srcs.ok || echo "font arrives via $s, which the template did not define" >> /tmp/g_bad.txt; done
[ ! -s /tmp/g_bad.txt ]; g "font provenance" $? "$(tr '\n' '; ' < /tmp/g_bad.txt)"

# 4. Placeholder / token leak.
TOK=$(officecli view "$OUT" text 2>/dev/null | grep -coE '(\{\{[^}]+\}\}|<TODO>|xxxx|lorem|\\[\$tn])')
[ "$TOK" -eq 0 ]; g "no placeholder tokens" $? "$TOK line(s)"

# 5. Display equations survived the conversion.
WANT=$(grep -cE '^\$\$' "$MD"); WANT=$((WANT/2))
GOT=$(officecli raw "$OUT" /document 2>/dev/null | grep -o '<m:oMathPara' | wc -l)
[ "$WANT" -eq 0 ] || [ "$GOT" -ge "$WANT" ]; g "display equations >= $WANT" $? "got $GOT"

# 6. Heading hierarchy present. A wall of unstyled Normal means the style map failed.
H=$(officecli view "$OUT" stats 2>/dev/null | grep -cE '^  heading [0-9]:')
[ "$H" -ge 1 ]; g "heading styles applied" $? "none found"

# 7. No dangling style references. pandoc injects styles that inherit from names its own
#    default reference-doc defines (VerbatimChar above all); if PREP missed them, Word
#    resolves the chain to nothing and the run silently loses its look.
DANG=$(officecli view "$OUT" issues 2>/dev/null | grep -c 'Dangling')
[ "$DANG" -eq 0 ]; g "no dangling style references" $? "$DANG dangling"

# 8. Every table's style must exist. pandoc hard-codes the style NAME `Table`; if the
#    reference-doc never defined it, tables render borderless and gates 1-7 all pass.
MISSING=""
for s in $(officecli raw "$OUT" /document 2>/dev/null | grep -oP '<w:tblStyle w:val="\K[^"]+' | sort -u); do
  officecli raw "$OUT" /styles 2>/dev/null | grep -q "w:styleId=\"$s\"" || MISSING="$MISSING $s"
done
[ -z "$MISSING" ]; g "table styles resolve" $? "missing:$MISSING"

# 9. Every required role matched at least one block. A role that matched nothing is a stale
#    map: the content reverts to body formatting and no other gate can see it.
#    A log with NO ROLE line at all is also a failure, not a pass. Measured 2026-08-03: an
#    empty log skipped this gate entirely, and a log holding only a pandoc error printed
#    "OK" -- so a build where apply_roles never ran was indistinguishable from one where
#    every role matched. Keyed on $MAP, because with no map there is nothing to match.
if [ -n "$MAP" ]; then
  if grep -q '^ROLE ' "$ROLELOG" 2>/dev/null; then
    DEAD=$(grep '^ROLE ' "$ROLELOG" | grep ': 0 block' | grep -v '(optional)' | sed 's/^ROLE \([^ ]*\).*/\1/' | tr '\n' ' ')
    # Name the step to go back to. Measured 2026-08-03: a model read the analysis skill's
    # equivalent message as an instruction to DELETE the style, and shipped a map with the
    # role removed -- the reject was treated as an obstacle to clear rather than a question
    # about the roles that produced it.
    [ -z "$DEAD" ]; g "role map fully matched" $? "no match for: $DEAD -- return to the analysis skill's step 5 (pick.json) and decide whether the ROLE list is wrong, or mark the role \"required\": false if this content type may legitimately lack it. Deleting the style is correct ONLY if it is a pandoc-native style the build already reaches."
  else
    false; g "role map fully matched" $? "no ROLE line in $ROLELOG -- apply_roles.lua did not run"
  fi
fi

# 10. Role styles match the map. PREP step 2 compiles $MAP into the reference-doc; this is
#     the gate that proves the compilation AND the application both landed, on the file
#     actually being delivered. Measured 2026-08-03: with one role style omitted, or given
#     10pt where the map said 8.5pt, gates 1-9 ALL passed while 8 runs of 8.5pt silently
#     rendered at body size and the typography WARN printed the identical line as the
#     clean build. Also enforces invariants §2 -- a role style declares geometry, never a
#     font -- which nothing else checks.
if [ -n "$MAP" ]; then
  RBAD=$(python3 - "$MAP" "$OUT" <<'PY'
import json, re, subprocess, sys, hashlib
mp, out = sys.argv[1], sys.argv[2]
doc = json.load(open(mp))
styles = doc.get("styles", [])
# map key -> readback key. Only keys the map actually declares are compared, so a map that
# says nothing about `align` is not asserted to have none.
# The property vocabulary is READ FROM THE MAP's own `compiled` stamp, not copied here:
# widen the analysis skill's compiler and this gate widens with it, so no property name is
# ever hard-coded in two places and drifts. RENAME is the only asymmetry -- `indent` is
# written as `indent` and reads back as `leftIndent`.
c = doc.get("compiled") or {}
RENAME = {"indent": "leftIndent"}
KEYS = {"name": "name", "type": "type", "basedOn": "basedOn"}
KEYS.update({k: RENAME.get(k, k) for k in c.get("geom", []) + c.get("bool", [])})
# The stamp is checked HERE and nowhere else, because this is where a map that skipped the
# compiler actually arrives. Measured 2026-08-03: 2 of 2 models hand-wrote the map instead
# of running the compiler, and both hand-written maps carried keys the compiler cannot
# express -- neither of which any check could see. An unstamped map is not a lesser map, it
# is an unknown one: nothing verified that its numbers came from a measurement.
if not c.get("body_sha"):
    print("map carries no `compiled` stamp -- it was hand-written, or the compiler was "
          "skipped. Re-run the analysis skill's step 6; do not build from this map.")
    sys.exit()
_body = {k: v for k, v in doc.items() if k != "compiled"}
_sha = hashlib.sha256(json.dumps(_body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
if _sha != c["body_sha"]:
    print("map was edited after compilation (body_sha %s != %s) -- the numbers in it are no "
          "longer the ones that were measured. Fix pick.json and re-run step 6."
          % (_sha, c["body_sha"]))
    sys.exit()
# And that the compiler which stamped it was the shipped one. Measured 2026-08-10: a model
# retyped the pasted compiler instead of running it and dropped four checks including every
# WARN, then reported MAP OK on a map that wrapped every heading in a body style. `paste the
# block whole` was already written down; it was advisory, so it did not land (invariants
# §11). A sha the paraphrase cannot reproduce is the enforcing version of the same sentence.
import os
if not c.get("tool_sha"):
    print("map carries a `compiled` stamp with no `tool_sha` -- it was produced by a "
          "hand-transcribed compiler, or by one older than v3. Re-run the analysis skill's "
          "step 6 with the shipped script.")
    sys.exit()
_cc = next((p for p in (os.environ.get("MAP_COMPILER"),
                        ".opencode/skills/analyzing-docx-template/scripts/compile_map.py",
                        os.path.expanduser("~/.config/opencode/skills/"
                                           "analyzing-docx-template/scripts/compile_map.py"))
            if p and os.path.exists(p)), None)
if _cc is None:
    print("WARN map stamped by map-compiler %s, which is not installed here, so the stamp "
          "could not be verified. Say so in the report." % c["tool_sha"])
elif hashlib.sha256(open(_cc, "rb").read()).hexdigest()[:16] != c["tool_sha"]:
    print("map was stamped by a compiler that is not the installed one (tool_sha %s). Either "
          "the compiler was transcribed rather than run, or the map predates the current "
          "script. Re-run step 6." % c["tool_sha"])
    sys.exit()
LENGTHS = {"size", "leftIndent", "spaceBefore", "spaceAfter",
           "hangingIndent", "firstLineIndent", "rightIndent"}
# officecli canonicalises the alignment enum to its OOXML spelling on the way in, so a map
# saying `justify` reads back as `both`. Measured: justify->both, start->left, end->right;
# left/right/center/distribute unchanged. Same trap as the twips one, different type.
ALIGN = {"justify": "both", "start": "left", "end": "right"}
UNITS = {"pt": 1.0, "cm": 72 / 2.54, "mm": 72 / 25.4, "in": 72.0,
         "twip": 0.05, "twips": 0.05}
def pt(v):
    """Lengths are stored as twips, so a map saying 0.5cm reads back as 14.15pt. Compare
    the measurement, not its spelling. Returns None for anything unparseable, which falls
    the caller back to a literal comparison."""
    m = re.fullmatch(r"\s*(-?[0-9.]+)\s*([a-z]*)\s*", str(v).lower()) if v is not None else None
    if not m:
        return None
    unit = m.group(2) or "pt"
    return float(m.group(1)) * UNITS[unit] if unit in UNITS else None
gets = [{"command": "get", "path": "/styles/" + s["id"]} for s in styles]
if not gets:
    sys.exit()
r = subprocess.run(["officecli", "batch", out, "--commands", json.dumps(gets), "--json"],
                   capture_output=True, text=True)
try:
    results = json.loads(r.stdout)["data"]["results"]
except Exception:
    print("cannot read the styles back from the document")
    sys.exit()
seen = set()
for item in results:
    s = styles[item["index"]]
    sid = s["id"]
    seen.add(item["index"])
    if not item.get("success"):
        print("MISSING /styles/%s" % sid)
        continue
    got = item["output"]["results"][0]["format"]
    for fk in sorted(k for k in got if k == "font" or k.startswith("font")):
        print("FONT %s carries %s=%s -- invariants 2" % (sid, fk, got[fk]))
    for mk, gk in KEYS.items():
        if mk not in s:
            continue
        want, have = s[mk], got.get(gk)
        if isinstance(want, bool):
            ok = bool(have) == want
        elif gk in LENGTHS:
            a, b = pt(want), pt(have)
            # 0.1pt is two twips -- under every rounding artefact, over no real error.
            ok = (a is not None and b is not None and abs(a - b) <= 0.1) or str(want) == str(have)
        elif gk == "align":
            ok = ALIGN.get(str(want), str(want)) == ALIGN.get(str(have), str(have))
        else:
            ok = str(want) == str(have)
        if not ok:
            print("%s %s declared=%s actual=%s" % (gk.upper(), sid, want, have))
for i, s in enumerate(styles):
    if i not in seen:
        print("NOT CHECKED /styles/%s -- the readback batch stopped early" % s["id"])
PY
)
  [ -n "$RBAD" ] && printf '%s\n' "$RBAD" | sed 's/^/         /'
  [ -z "$RBAD" ]; g "role styles match the map" $? "$(printf '%s\n' "$RBAD" | grep -c .) mismatch(es), listed above"
fi

# 11. Visual contact sheet -- every page in one PNG. Gates 1-10 are structural and cannot
#     see layout. READ THIS IMAGE if you can see images at all.
SHOT="${OUT%.docx}.contact.png"
if officecli view "$OUT" screenshot --grid auto -o "$SHOT" >/dev/null 2>&1 && [ -s "$SHOT" ]; then
  echo "  OK   visual contact sheet -> $SHOT"
else
  echo "  WARN visual pass unavailable -- report visual_verification: none"
fi

# WARN only, never rejects: typography coverage. A template whose look lives in direct run
# formatting cannot survive --reference-doc without a role map; a large drop means the front
# matter needs roles. The output may also legitimately be more uniform than its source.
sizes(){ officecli view "$1" stats 2>/dev/null | sed -n '/Font Size Usage/,/^$/p' | grep -cE '^  [0-9]'; }
TS=$(sizes "$TPL"); OS=$(sizes "$OUT")
[ "${TS:-0}" -gt 0 ] && [ "${OS:-0}" -lt "$TS" ] && echo "  WARN typography coverage: template $TS distinct sizes, output $OS"

# WARN only: bracketed figure/table placeholders that will print literally.
BR=$(officecli view "$OUT" text 2>/dev/null | grep -cE '\[(Hình|Hinh|Bảng|Bang|Figure|Table|Fig\.?) ')
[ "$BR" -gt 0 ] && echo "  WARN $BR bracketed figure/table placeholder(s) will print literally"

[ "$fail" = 0 ] && echo "GATE PASS" || echo "GATE REJECT"
```

---

## What each FAIL means, and where to look

| Gate | It is telling you | Look in | Do NOT |
|---|---|---|---|
| 1 schema validate | REPAIR did not cover an OOXML shape pandoc emitted | the reported XPath; extend the `raw-set` repair | ship it because it "opens fine" |
| 2 literal LaTeX | a formula failed to parse and leaked as text | the markdown's `$$` fencing; `\big` and `\left…\right` are the measured offenders | route math through officecli — see `invariants.md` §6 |
| 3 font provenance | either a font the template never had, or a template font arriving through a style PREP created | the named `src` in the message; go back to PREP's font audit | widen the allowed set to make it pass |
| 4 placeholder tokens | `{{key}}`, `<TODO>`, `lorem` reached the output | the content markdown | delete the gate for a "known" placeholder |
| 5 display equations | pandoc dropped math | `$$` fencing, and whether the block is inside a list or table | lower the expected count |
| 6 heading styles | the style map failed entirely — the output is unstyled body text | PREP: did the alias pass run at all? | |
| 7 dangling styles | PREP missed a style pandoc's injected styles inherit from | the pandoc style universe step; `VerbatimChar` is the usual one | |
| 8 table styles | no `Table` style exists in the reference-doc | PREP's table-border step. **If the template's tables genuinely have no borders, no `Table` style is created and this gate should not be firing** — check that first | invent borders the template never had |
| 9 role map | a role matched nothing: stale map, or content that legitimately lacks that section. `no ROLE line` instead means the filter never ran — check `--lua-filter` and `ROLE_MAP` on the pandoc call | the selector in `map.json` against the actual markdown | mark it `required: false` unless the section is *genuinely* optional for this content type |
| 10 role styles | `MISSING` = PREP step 2 did not run or its batch failed. A named property = the map and the document disagree on that value. `FONT` = the map declares a font on a role style, which `invariants.md` §2 forbids | PREP step 2's compiler output, then `$MAP` itself | edit the built file, or drop the key from the map to silence it — the map is the contract, so make the map right |

## The visual pass

First establish whether you can read images at all. If you cannot, that is not a build
failure: report `visual_verification: none`, say plainly that you did not look, and tell
the user to open the contact sheet. Gates 1–10 are then your ceiling.

If you can see it, look for what the structural gates cannot: table columns so narrow the
text breaks mid-word, orphan headings at a page foot, blank pages, a caption separated from
its figure, a thin cover page. Confirm a suspect page at full resolution before judging:

```bash
officecli view "$OUT" screenshot --page 5 -o /tmp/p5.png   # then read /tmp/p5.png
```
