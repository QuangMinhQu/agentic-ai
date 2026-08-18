#!/usr/bin/env bash
# Script to analyze a DOCX template using analyzing-docx-template workflow

# Set variables
SK=/home/minhquang/research/agentic-ai/.opencode/skills/analyzing-docx-template
TPL=template.docx
echo "SK=$SK"
echo "TPL=$TPL"

# Check if template file exists
[ -f "$TPL" ] && echo "File exists" || echo "File not found"

# Create evidence directory
EV="${TPL%.docx}.evidence"
echo "EV=$EV"
mkdir -p "$EV/declared"
echo "Created $EV/declared"