#!/usr/bin/env python3
"""Measure the community agent corpus against the authoritative Claude Code contract
(code.claude.com/docs/en/sub-agents.md + tools-reference.md, fetched 2026-07-30).
"""
import json, re
from collections import Counter

recs = [json.loads(l) for l in open("records.jsonl")]
agents = [r for r in recs if r["kind"] in ("agent", "agent-like")]
seen, dedup = set(), []
for r in agents:
    if r["sha"] not in seen:
        seen.add(r["sha"]); dedup.append(r)

# ---- authoritative contract, transcribed from the docs ----
OFFICIAL_FIELDS = {  # sub-agents.md "Supported frontmatter fields"
 "name","description","tools","disallowedTools","model","permissionMode","maxTurns",
 "skills","mcpServers","hooks","memory","background","effort","isolation","color","initialPrompt"}
REQUIRED = {"name","description"}
OFFICIAL_TOOLS = set(open("official_tools.txt").read().split()) - {"protocols","url"}
ALIASES = {"Task": "Agent"}                      # renamed in v2.1.63, alias still honoured
LEGACY = {"MultiEdit"}                           # permissions.md calls it "the legacy MultiEdit tool"
# background subagents (THE DEFAULT since v2.1.198) keep only these built-ins + all MCP tools
BG_SURVIVORS = {"Read","Grep","Glob","Bash","PowerShell","Edit","Write","NotebookEdit",
 "WebFetch","WebSearch","TodoWrite","Skill","ToolSearch","EnterWorktree","ExitWorktree",
 "Monitor","TaskStop","SendMessage","Artifact"}
FILTER1_ALWAYS_REMOVED = {"AskUserQuestion","EndConversation","EnterPlanMode","ScheduleWakeup",
 "TaskOutput","WaitForMcpServers","Workflow"}    # + Agent at depth limit, ExitPlanMode unless plan mode
COPILOT_REPOS = {"github_awesome-copilot"}

N = len(dedup)
def pct(n, d=None):
    d = N if d is None else d
    return f"{100.0*n/d:5.1f}%" if d else "  n/a"

print("="*100); print(f"A. FIELD-LEVEL CONFORMANCE  (n={N} deduped agent definitions)"); print("="*100)
used = Counter()
for r in dedup:
    for k in r["fm_keys"]:
        used[k] += 1
official_used = {k: v for k, v in used.items() if k in OFFICIAL_FIELDS}
print(f"official fields in the spec        : {len(OFFICIAL_FIELDS)}")
print(f"official fields seen in the corpus : {len(official_used)}  -> {sorted(official_used)}")
print(f"official fields NEVER seen         : {sorted(OFFICIAL_FIELDS - set(official_used))}")
print("\nper-field adoption:")
for k in sorted(OFFICIAL_FIELDS, key=lambda x: -used.get(x, 0)):
    print(f"   {k:16} {used.get(k,0):5}  {pct(used.get(k,0))}")
n_off = [len([k for k in r['fm_keys'] if k in OFFICIAL_FIELDS]) for r in dedup]
print(f"\nofficial fields per agent: mean={sum(n_off)/len(n_off):.2f}  median={sorted(n_off)[len(n_off)//2]}")
missing_req = [r for r in dedup if not (REQUIRED <= set(r['fm_keys']))]
print(f"missing a REQUIRED field (name/description): {len(missing_req)}  {pct(len(missing_req))}")
nonoff = Counter()
for r in dedup:
    for k in r["fm_keys"]:
        if k not in OFFICIAL_FIELDS and k != "__yaml_error__":
            nonoff[k] += 1
print(f"\nnon-spec fields invented by authors ({len(nonoff)} distinct), top 18:")
for k, v in nonoff.most_common(18):
    print(f"   {k:26} {v:5}  {pct(v)}")
inv = [r for r in dedup if any(k not in OFFICIAL_FIELDS and k != '__yaml_error__' for k in r['fm_keys'])]
print(f"agents carrying >=1 non-spec field: {len(inv)}  {pct(len(inv))}")

print("\n" + "="*100)
print("B. YAML VALIDITY")
print("="*100)
bad = [r for r in dedup if r["yaml_error"]]
print(f"frontmatter that a spec-compliant YAML parser rejects: {len(bad)}  {pct(len(bad))}")
print("   by repo:", dict(Counter(r['repo'] for r in bad).most_common(8)))

print("\n" + "="*100)
print("C. TOOL-NAME RESOLUTION  (Claude-Code-targeted definitions only)")
print("="*100)
cc = [r for r in dedup if r["repo"] not in COPILOT_REPOS and r["tools_mode"] in ("string", "list")
      and r["n_tools"] > 0]
# keep only files whose tool tokens look like the CamelCase Claude vocabulary
def toks(r):
    return [t.split("=")[0].strip() for t in r["tools"]]
cc = [r for r in cc if sum(1 for t in toks(r) if re.match(r"^[A-Z]", t) or t.startswith("mcp__"))
      >= max(1, len(toks(r)) // 2)]
print(f"Claude-Code-targeted agents with an explicit tools list: {len(cc)}")
unknown_ctr, stripped_ctr = Counter(), Counter()
n_any_unknown = n_all_unknown = n_any_stripped = n_legacy = 0
for r in cc:
    ts = toks(r)
    unk, strip = [], []
    for t in ts:
        if t.startswith("mcp__"):
            continue
        base = ALIASES.get(t, t)
        if base in LEGACY:
            n_legacy += 1; continue
        if base not in OFFICIAL_TOOLS:
            unk.append(t); unknown_ctr[t] += 1
        elif base in FILTER1_ALWAYS_REMOVED or (base not in BG_SURVIVORS and base != "Agent"
                                               and base != "ExitPlanMode"):
            strip.append(base); stripped_ctr[base] += 1
    if unk:
        n_any_unknown += 1
        if len([t for t in ts if not t.startswith("mcp__")]) == len(unk):
            n_all_unknown += 1
    if strip:
        n_any_stripped += 1
M = len(cc)
print(f"\n   >=1 tool name the current harness cannot resolve : {n_any_unknown:5} {pct(n_any_unknown,M)}")
print(f"   EVERY listed tool unresolvable (agent refuses to launch): {n_all_unknown:5} {pct(n_all_unknown,M)}")
print(f"   >=1 tool silently stripped when run in the BACKGROUND (the default): {n_any_stripped:5} {pct(n_any_stripped,M)}")
print(f"   files mentioning the legacy MultiEdit tool: {n_legacy}")
print("\n   unresolvable tool names, most frequent:")
for t, v in unknown_ctr.most_common(20):
    print(f"      {t:34} {v:5}")
print("\n   tools that a background subagent loses, most frequent:")
for t, v in stripped_ctr.most_common(12):
    print(f"      {t:34} {v:5}")

print("\n" + "="*100)
print("D. THE ASK-THE-USER CONTRADICTION")
print("   AskUserQuestion is removed from EVERY subagent by filter 1. How many agent bodies")
print("   nonetheless instruct the agent to ask the user / request clarification?")
print("="*100)
ASK = re.compile(r"ask (the )?(user|human)|request clarification|clarifying question|"
                 r"ask for (approval|confirmation|clarification)|confirm with (the )?user", re.I)
# need bodies: re-read the files
import os
ROOT = "corpus"
hits = 0; checked = 0
examples = []
for r in dedup:
    p = os.path.join(ROOT, r["repo"], r["path"])
    try:
        t = open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    checked += 1
    if ASK.search(t):
        hits += 1
        if len(examples) < 6:
            m = ASK.search(t)
            examples.append((r["repo"] + "/" + r["path"], t[max(0,m.start()-90):m.end()+90].replace("\n"," ")))
print(f"   agent files read: {checked}")
print(f"   instruct the agent to ask the user something: {hits}  {pct(hits, checked)}")
for f, e in examples:
    print(f"      {f}\n         ...{e}...")

print("\n" + "="*100)
print("E. COORDINATION PROSE vs COORDINATION MECHANISM")
print("="*100)
coord_prose = [r for r in dedup if any("integration with other agents" in h or "communication protocol" in h
                                       or "coordination" in h for h in [x.lower() for x in r["h2s"]])]
print(f"   agents with an inter-agent coordination SECTION : {len(coord_prose)}  {pct(len(coord_prose))}")
has_mech = [r for r in coord_prose if r["body_mentions_task_tool"] or
            any(t.split('=')[0].strip() in ("Task","Agent") for t in r["tools"])]
print(f"   ...of those, any actual delegation mechanism   : {len(has_mech)}  {pct(len(has_mech), max(1,len(coord_prose)))}")
