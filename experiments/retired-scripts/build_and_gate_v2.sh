#!/usr/bin/env bash
# Build a .docx from markdown + a .docx template, then gate it.  (v2)
#
# Same four phases as v1 -- officecli PREPARES the reference-doc, pandoc BUILDS,
# officecli REPAIRS pandoc's OOXML bugs, gates REJECT on failure -- with four
# measured corrections over v1:
#
#   1. PREP is derived from `pandoc --print-default-data-file reference.docx`
#      (49 styles) instead of a hand-written list of 13. v1 missed VerbatimChar
#      (33 dangling style references in the output), Title / Subtitle / Author /
#      Date / Abstract / AbstractTitle (front matter), Caption, Bibliography,
#      FootnoteText and heading 7-9.
#   2. The `Table` style falls back to the first table INSTANCE's tcBorders when
#      no table STYLE declares tblBorders. v1 looked only at styles, so a
#      template whose borders live on the cells produced a table pointing at a
#      style that does not exist -- borderless output, no gate fired.
#   3. Raw-HTML <sup>/<sub> in the markdown is converted to real superscript.
#      pandoc's docx writer drops raw html silently; affiliation markers
#      flattened to baseline digits.
#   4. Three gates added: no dangling style references, every referenced table
#      style resolves, and a typography-coverage WARN comparing the number of
#      distinct font sizes in the output against the template.
#
# Usage: build_and_gate_v2.sh <content.md> <template.docx> <output.docx>
set -uo pipefail

MD="$1"; TPL="$2"; OUT="$3"; MAP="${4:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mktemp -d)"; REF="$WORK/ref.docx"
trap 'rm -rf "$WORK"' EXIT
cp "$TPL" "$REF"

# The role map is the bridge from `analyzing-docx-template`. Default location is
# beside the template, so a caller that does not know about it still gets it.
[ -z "$MAP" ] && [ -f "${TPL%.docx}.map.json" ] && MAP="${TPL%.docx}.map.json"

# ---------------------------------------------------------------- PREP
if [ -n "$MAP" ]; then
  PREP_LINE=$(python3 "$HERE/prep_reference.py" "$REF" --roles "$MAP") || { echo "REJECT: prep failed"; exit 1; }
else
  PREP_LINE=$(python3 "$HERE/prep_reference.py" "$REF") || { echo "REJECT: prep failed"; exit 1; }
fi
echo "$PREP_LINE"
BASE_FONT=$(sed -n 's/.*base_font=\(.*\) added=.*/\1/p' <<<"$PREP_LINE")
[ "$BASE_FONT" = "(none)" ] && BASE_FONT=""

# ---------------------------------------------------------------- BUILD
# Filter order matters: sup_sub normalises inline markup first, then apply_roles
# matches on the resulting plain text.
ROLE_LOG="$WORK/roles.log"
ROLE_MAP="$MAP" pandoc -f markdown -t docx \
  --lua-filter="$HERE/sup_sub.lua" --lua-filter="$HERE/apply_roles.lua" \
  --reference-doc="$REF" "$MD" -o "$OUT" 2>"$ROLE_LOG" || {
    echo "REJECT: pandoc failed"; cat "$ROLE_LOG"; exit 1; }
grep '^ROLE ' "$ROLE_LOG" | sed 's/^/  /'

# ---------------------------------------------------------------- REPAIR
# pandoc 3.8 emits two schema-invalid OMML shapes. Both are mechanical.
#  1. m:rPr carrying BOTH m:nor and m:sty -- CT_MRPr offers a choice, not both.
#  2. m:mcPr children in the wrong order -- schema wants count before mcJc.
officecli raw-set "$OUT" /document --xpath '//m:rPr[m:nor]/m:sty' --action remove >/dev/null 2>&1
officecli raw-set "$OUT" /document --xpath '//m:mcPr' --action replace \
  --xml '<m:mcPr xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:count m:val="1"/><m:mcJc m:val="left"/></m:mcPr>' >/dev/null 2>&1
officecli save "$OUT" >/dev/null 2>&1; officecli close "$OUT" >/dev/null 2>&1

# ---------------------------------------------------------------- GATES
fail=0
g(){ if [ "$2" = 0 ]; then echo "  OK   $1"; else echo "  FAIL $1 -- $3"; fail=1; fi; }
echo "GATES for $OUT"

# 1. Schema.
officecli validate "$OUT" 2>&1 | grep -q "no errors found"; g "schema validate" $? "$(officecli validate "$OUT" 2>&1|head -2|tail -1)"

# 2. Literal LaTeX leak. NOT covered by validate: a failed formula parse still
#    produces a schema-valid file, so this gate is the only thing that catches it.
LEAK=$(officecli view "$OUT" text 2>/dev/null | grep -coE '\\(big|Big|mathcal|mathbf|left|right|frac|sum|text|alpha|beta|lambda|sigma|tau)')
[ "$LEAK" -eq 0 ]; g "no literal LaTeX tokens" $? "$LEAK line(s) leaked"

# 3. Font discipline. The whitelist is every font the TEMPLATE actually uses, not
#    just Normal's -- all three sample templates are multi-font (Times New Roman +
#    Arial + Cambria Math + Courier New). Whitelisting only the body font makes the
#    gate reward flattening: it passes precisely when the build has thrown the
#    template's other fonts away, and would REJECT a correct multi-font build.
#    No threshold and no whitelist: officecli reports where every effective font
#    value came from, so the rule is a fact, not a statistic -- every font must
#    occur in the template, and must arrive through a style the template defined.
#    See font_provenance.py. This also catches the eastAsia slot, where the one
#    measured leak actually lived while `ascii` looked clean.
FONTV=$(python3 "$HERE/font_provenance.py" "$TPL" "$OUT"); rc=$?
[ "$rc" = 0 ]; g "font provenance" $? "$(tr '\n' '; ' <<<"$FONTV")"

# 4. Placeholder / token leak (from officecli's own Delivery Gate).
TOK=$(officecli view "$OUT" text 2>/dev/null | grep -coE '(\{\{[^}]+\}\}|<TODO>|xxxx|lorem|\\[\$tn])')
[ "$TOK" -eq 0 ]; g "no placeholder tokens" $? "$TOK line(s)"

# 5. Equation count must match the markdown's display-math count.
WANT=$(grep -cE '^\$\$' "$MD"); WANT=$((WANT/2))
GOT=$(officecli raw "$OUT" /document 2>/dev/null | grep -o '<m:oMathPara' | wc -l)
[ "$WANT" -eq 0 ] || [ "$GOT" -ge "$WANT" ]; g "display equations >= $WANT" $? "got $GOT"

# 6. Heading hierarchy present (a wall of unstyled Normal means the map failed).
H=$(officecli view "$OUT" stats 2>/dev/null | grep -cE '^  heading [0-9]:')
[ "$H" -ge 1 ]; g "heading styles applied" $? "none found"

# 7. NEW -- no dangling style references. pandoc injects styles that inherit from
#    names its default reference-doc defines (VerbatimChar above all). If PREP
#    missed them Word resolves the chain to nothing and the run loses its look.
DANG=$(officecli view "$OUT" issues 2>/dev/null | grep -c 'Dangling')
[ "$DANG" -eq 0 ]; g "no dangling style references" $? "$DANG dangling"

# 8. NEW -- every table's style must exist. pandoc hard-codes the style NAME
#    `Table`; if the reference-doc never defined it, the table silently renders
#    with no borders at all and gates 1-6 all pass.
TBLREF=$(officecli raw "$OUT" /document 2>/dev/null | grep -o '<w:tblStyle w:val="[^"]*"' | sed 's/.*val="//;s/"//' | sort -u)
MISSING=""
for s in $TBLREF; do
  officecli raw "$OUT" /styles 2>/dev/null | grep -q "w:styleId=\"$s\"" || MISSING="$MISSING $s"
done
[ -z "$MISSING" ]; g "table styles resolve" $? "missing:$MISSING"

# 9. NEW -- every role in the map must have matched at least one block. A role
#    that matches nothing is a stale map: the content silently reverts to body
#    formatting, which is precisely the loss the map exists to prevent, and no
#    other gate can see it.
if [ -n "$MAP" ]; then
  DEAD=$(grep '^ROLE ' "$ROLE_LOG" | grep ': 0 block' | grep -v '(optional)' \
         | sed 's/^ROLE \([^ ]*\).*/\1/' | tr '\n' ' ')
  [ -z "$DEAD" ]; g "role map fully matched" $? "no match for: $DEAD"
fi

# 10. Visual contact sheet. Gates 1-8 are structural and cannot see layout: broken
#    table columns, orphan headings, blank pages, bracketed placeholders rendered as
#    body text. This renders EVERY page into one PNG for the agent to actually look at.
SHOT="${OUT%.docx}.contact.png"
if officecli view "$OUT" screenshot --grid auto -o "$SHOT" >/dev/null 2>&1 && [ -s "$SHOT" ]; then
  echo "  OK   visual contact sheet -> $SHOT"
  echo "       ^ READ THIS IMAGE. Structural gates cannot see layout."
else
  echo "  WARN visual pass unavailable (no headless browser) -- report visual_verification: none"
fi

# WARN-only: typography coverage. A template whose look lives in DIRECT run
# formatting (title 16pt, affiliations 8.5pt, captions 8.5pt) cannot survive
# --reference-doc: pandoc has no style name to attach those to, so every size
# collapses to the body size and all structural gates still pass. This does not
# REJECT -- the output may legitimately be more uniform than its source -- but a
# large drop means the front matter needs custom-style divs (see SKILL.md).
sizes(){ officecli view "$1" stats 2>/dev/null | sed -n '/Font Size Usage/,/^$/p' | grep -cE '^  [0-9]'; }
TS=$(sizes "$TPL"); OS=$(sizes "$OUT")
if [ "${TS:-0}" -gt 0 ] && [ "${OS:-0}" -lt "$TS" ]; then
  echo "  WARN typography coverage: template uses $TS distinct font sizes, output $OS"
  echo "       ^ direct-formatted roles (title/affiliation/caption) were flattened"
fi

# WARN-only: bracketed figure/table placeholders left as literal body text.
BR=$(officecli view "$OUT" text 2>/dev/null | grep -cE '\[(Hình|Hinh|Bảng|Bang|Figure|Table|Fig\.?) ')
[ "$BR" -gt 0 ] && echo "  WARN $BR bracketed figure/table placeholder(s) will print literally"

echo "--- structure: $(officecli view "$OUT" outline 2>/dev/null | head -1)"
[ "$fail" = 0 ] && echo "GATE PASS" || { echo "GATE REJECT"; exit 1; }
