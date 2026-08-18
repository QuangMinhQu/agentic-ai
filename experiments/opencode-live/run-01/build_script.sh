#!/usr/bin/env bash
# Build script for merging markdown content into a DOCX template

# Derive paths
MD=/home/minhquang/research/agentic-ai/experiments/opencode-live/run-01/noidung.md                     # content file
TPL=/home/minhquang/research/agentic-ai/experiments/opencode-live/run-01/template.docx                 # template file
OUT=ketqua.docx                   # output file
MAP=/home/minhquang/research/agentic-ai/experiments/opencode-live/run-01/template.map.json             # role map, if it exists
SK=/home/minhquang/research/agentic-ai/.opencode/skills/building-docx-from-template   # skill directory
W=${OUT%.docx}.build              # build directory

# Setup message
echo "SETUP ok  out=$OUT  map=${MAP:-none}  sk=$SK  w=$W"

# Verify script exists
[ -f "$SK/scripts/build_docx.py" ] \
  && echo "Script found at $SK/scripts/build_docx.py" \
  || { echo "SETUP STOP: cannot locate build_docx.py"; exit 1; }

# Run the build
python3 "$SK/scripts/build_docx.py" --md "$MD" --tpl "$TPL" --out "$OUT" \
  ${MAP:+--map "$MAP"} --allow-math-loss 2>&1 | tee "$W/build.log"