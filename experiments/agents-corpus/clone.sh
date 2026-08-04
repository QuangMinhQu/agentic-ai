#!/usr/bin/env bash
cd "$(dirname "$0")/corpus" || exit 1
REPOS="
VoltAgent/awesome-claude-code-subagents
iannuttall/claude-agents
lst97/claude-code-sub-agents
0xfurai/claude-code-subagents
davepoon/buildwithclaude
wshobson/agents
contains-studio/agents
rahulvrane/awesome-claude-agents
centminmod/my-claude-code-setup
glittercowboy/taches-cc-resources
0xSteph/pentest-ai-agents
rshah515/claude-code-subagents
gensecaihq/Claude-Code-Subagents-Collection
ayush-that/sub-agents.directory
x1xhlol/system-prompts-and-models-of-ai-tools
hesreallyhim/awesome-claude-code
affaan-m/ECC
NousResearch/hermes-agent
ruvnet/ruflo
omnigent-ai/omnigent
humanlayer/12-factor-agents
openai/openai-agents-python
google/adk-python
microsoft/agent-framework
langchain-ai/deepagents
crewAIInc/crewAI
strands-agents/sdk-python
github/awesome-copilot
sst/opencode
anthropics/claude-cookbooks
"
for r in $REPOS; do
  d=$(echo "$r" | tr '/' '__')
  [ -d "$d" ] && { echo "SKIP $r"; continue; }
  if timeout 300 git clone --depth 1 --single-branch -q "https://github.com/$r.git" "$d" 2>/dev/null; then
    n=$(find "$d" -name '*.md' | wc -l); echo "OK   $r  ($n md files)"
  else
    echo "FAIL $r"
  fi
done
echo "=== CLONE DONE ==="
du -sh . 2>/dev/null
