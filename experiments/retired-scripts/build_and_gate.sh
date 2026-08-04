#!/usr/bin/env bash
# Build a .docx from markdown + a .docx template, then gate it.
# Measured pipeline (see CAPABILITY_MATRIX.md): officecli PREPARES the reference-doc,
# pandoc BUILDS, officecli REPAIRS pandoc's OOXML bugs, gates REJECT on failure.
#
# Usage: build_and_gate.sh <content.md> <template.docx> <output.docx>
set -uo pipefail

MD="$1"; TPL="$2"; OUT="$3"
WORK="$(mktemp -d)"; REF="$WORK/ref.docx"
trap 'rm -rf "$WORK"' EXIT
cp "$TPL" "$REF"

# ---------------------------------------------------------------- PREP
# pandoc only ever emits ITS OWN style vocabulary. Any name the reference-doc
# does not define is silently replaced by pandoc's Calibri default. So every
# name pandoc can emit must exist here — probe first, because `add` no-ops
# silently on a style that already exists (and a pre-existing style may carry
# junk such as rFonts eastAsia="Calibri" inherited from a legacy .doc).
PANDOC_PARA_STYLES=(
  "BodyText:Body Text" "FirstParagraph:First Paragraph" "Compact:Compact"
  "BlockText:Block Text" "SourceCode:Source Code" "ImageCaption:Image Caption"
  "TableCaption:Table Caption" "CaptionedFigure:Captioned Figure" "Figure:Figure"
  "Heading3:heading 3" "Heading4:heading 4" "Heading5:heading 5" "Heading6:heading 6"
)
XML=$(officecli raw "$REF" /styles 2>/dev/null)
# A template may be "font-silent": Normal declares a size but no font, leaving the
# font to docDefaults (test_format_template.docx is exactly this). Fall back there,
# or the font gate below silently skips itself.
BASE_FONT=$(officecli get "$REF" /styles/Normal --json 2>/dev/null \
  | python3 -c "import json,sys;print(json.load(sys.stdin)['data']['results'][0]['format'].get('font.ascii',''))" 2>/dev/null)
if [ -z "$BASE_FONT" ]; then
  BASE_FONT=$(python3 -c "
import re,sys
x=sys.stdin.read()
m=re.search(r'<w:rPrDefault>.*?</w:rPrDefault>', x, re.S)
if m:
    f=re.search(r'w:ascii=\"([^\"]+)\"', m.group(0))
    print(f.group(1) if f else '')
" <<<"$XML")
fi

for pair in "${PANDOC_PARA_STYLES[@]}"; do
  id="${pair%%:*}"; nm="${pair#*:}"
  if grep -q "w:styleId=\"$id\"" <<<"$XML"; then
    # PRESENT -> audit. Force the four font slots onto the base font so an
    # inherited eastAsia="Calibri" cannot win over docDefaults.
    [ -n "$BASE_FONT" ] && officecli set "$REF" "/styles/$id" \
      --prop font.ascii="$BASE_FONT" --prop font.hAnsi="$BASE_FONT" \
      --prop font.ea="$BASE_FONT" --prop font.cs="$BASE_FONT" >/dev/null 2>&1
  else
    officecli add "$REF" /styles --type style --prop id="$id" --prop name="$nm" \
      --prop type=paragraph --prop basedOn=Normal >/dev/null 2>&1
  fi
done

# Table style: pandoc hard-codes the table style name "Table" (jgm/pandoc#3546,
# #7549). It is not a Word built-in, so it must be defined here or tables come
# out borderless. Clone the borders of whatever table style the template uses.
if ! grep -q 'w:styleId="Table"' <<<"$XML"; then
  TBLPR=$(python3 - "$REF" <<'PY'
import re,subprocess,sys
x=subprocess.run(['officecli','raw',sys.argv[1],'/styles'],capture_output=True,text=True).stdout
# pick the first table style that actually defines borders
for m in re.finditer(r'<w:style [^>]*w:type="table"[^>]*>(.*?)</w:style>', x, re.S):
    b=re.search(r'<w:tblBorders>.*?</w:tblBorders>', m.group(1), re.S)
    if b: print(b.group(0)); break
PY
)
  [ -n "$TBLPR" ] && officecli raw-set "$REF" /styles --xpath '//w:styles' --action append \
    --xml "<w:style xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\" w:type=\"table\" w:styleId=\"Table\"><w:name w:val=\"Table\"/><w:basedOn w:val=\"TableNormal\"/><w:tblPr>$TBLPR</w:tblPr></w:style>" >/dev/null 2>&1
fi
officecli save "$REF" >/dev/null 2>&1; officecli close "$REF" >/dev/null 2>&1

# ---------------------------------------------------------------- BUILD
pandoc -f markdown -t docx --reference-doc="$REF" "$MD" -o "$OUT" || { echo "REJECT: pandoc failed"; exit 1; }

# ---------------------------------------------------------------- REPAIR
# pandoc 3.8 emits two schema-invalid OMML shapes. Both are mechanical.
#  1. m:rPr carrying BOTH m:nor and m:sty — CT_MRPr offers a choice, not both.
#  2. m:mcPr children in the wrong order — schema wants count before mcJc.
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

# 3. Font discipline: no style outside the template's font may appear.
if [ -n "$BASE_FONT" ]; then
  STRAY=$(officecli view "$OUT" stats 2>/dev/null | sed -n '/Font Usage/,/Font Size/p' \
    | grep -oE '^  [A-Za-z][A-Za-z ]*:' | tr -d ' :' | grep -v "^$(tr -d ' ' <<<"$BASE_FONT")$" | tr '\n' ',')
  [ -z "$STRAY" ]; g "font whitelist ($BASE_FONT)" $? "stray: $STRAY"
fi

# 4. Placeholder / token leak (from officecli's own Delivery Gate).
TOK=$(officecli view "$OUT" text 2>/dev/null | grep -coE '(\{\{[^}]+\}\}|<TODO>|xxxx|lorem|\\[\$tn])')
[ "$TOK" -eq 0 ]; g "no placeholder tokens" $? "$TOK line(s)"

# 5. Equation count must match the markdown's display-math count.
WANT=$(grep -cE '^\$\$|^\$\$$' "$MD"); WANT=$((WANT/2))
GOT=$(officecli raw "$OUT" /document 2>/dev/null | grep -o '<m:oMathPara' | wc -l)
[ "$WANT" -eq 0 ] || [ "$GOT" -ge "$WANT" ]; g "display equations >= $WANT" $? "got $GOT"

# 6. Heading hierarchy present (a wall of unstyled Normal means the map failed).
H=$(officecli view "$OUT" stats 2>/dev/null | grep -cE '^  heading [0-9]:')
[ "$H" -ge 1 ]; g "heading styles applied" $? "none found"

# 7. Visual contact sheet. Gates 1-6 are structural and cannot see layout: broken
#    table columns, orphan headings, blank pages, bracketed placeholders rendered as
#    body text. This renders EVERY page into one PNG for the agent to actually look at.
SHOT="${OUT%.docx}.contact.png"
if officecli view "$OUT" screenshot --grid auto -o "$SHOT" >/dev/null 2>&1 && [ -s "$SHOT" ]; then
  echo "  OK   visual contact sheet -> $SHOT"
  echo "       ^ READ THIS IMAGE. Structural gates cannot see layout."
else
  echo "  WARN visual pass unavailable (no headless browser) -- report visual_verification: none"
fi

# WARN-only: bracketed figure/table placeholders left as literal body text. These are
# usually the author's intent in the markdown, so this never REJECTs -- but the user
# should be told they will print as "[Hinh 1. ...]".
BR=$(officecli view "$OUT" text 2>/dev/null | grep -cE '\[(Hình|Hinh|Bảng|Bang|Figure|Table|Fig\.?) ')
[ "$BR" -gt 0 ] && echo "  WARN $BR bracketed figure/table placeholder(s) will print literally"

echo "--- structure: $(officecli view "$OUT" outline 2>/dev/null | head -1)"
[ "$fail" = 0 ] && echo "GATE PASS" || { echo "GATE REJECT"; exit 1; }
