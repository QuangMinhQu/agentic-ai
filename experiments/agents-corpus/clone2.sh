#!/usr/bin/env bash
cd /tmp/claude-1000/-home-minhquang-research-agentic-ai/2dc44342-5dc6-44af-b61e-7c509975b565/scratchpad/agents-research/corpus || exit 1
REPOS="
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
Yeachan-Heo/oh-my-claudecode
Hmbown/CodeWhale
code-yeongyu/oh-my-openagent
can1357/oh-my-pi
xai-org/grok-build
jnMetaCode/agency-agents-zh
agentsmd/agents.md
microsoft/skills
Untrivial-ai/agent-orchestrator
MervinPraison/PraisonAI
tintinweb/pi-subagents
bytedance/deer-flow
Piebald-AI/tweakcc
anthropics/claude-cookbooks
"
for r in $REPOS; do
  d=$(echo "$r" | tr '/' '__')
  [ -d "$d" ] && { echo "SKIP $r"; continue; }
  if timeout 420 git clone --depth 1 --single-branch -q "https://github.com/$r.git" "$d" 2>/dev/null; then
    n=$(find "$d" -name '*.md' | wc -l); echo "OK   $r  ($n md files)"
  else
    echo "FAIL $r"
  fi
done
echo "=== CLONE2 DONE ==="
du -sh .
