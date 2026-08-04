#!/usr/bin/env python3
"""Analysis over records.jsonl. Prints every number that goes into the report."""
import json, statistics as st
from collections import Counter, defaultdict

recs = [json.loads(l) for l in open("records.jsonl")]
agents = [r for r in recs if r["kind"] in ("agent", "agent-like")]
strict = [r for r in recs if r["kind"] == "agent"]
chat = [r for r in recs if r["kind"] == "chatmode"]
skills = [r for r in recs if r["kind"] == "skill"]


def pct(n, d):
    return f"{100.0*n/d:5.1f}%" if d else "  n/a"


def dist(vals, label):
    if not vals:
        print(f"{label}: none"); return
    vals = sorted(vals)
    q = lambda p: vals[min(len(vals)-1, int(p*len(vals)))]
    print(f"{label}: n={len(vals)} min={vals[0]} p10={q(.10)} p25={q(.25)} median={q(.50)} "
          f"p75={q(.75)} p90={q(.90)} p99={q(.99)} max={vals[-1]} mean={st.mean(vals):.0f}")


print("="*100)
print("1. CENSUS")
print("="*100)
print(f"frontmatter md files parsed : {len(recs)}")
for k, v in Counter(r['kind'] for r in recs).most_common():
    print(f"   {k:22} {v}")
print(f"\nagent files (strict+like)   : {len(agents)}")
uniq_sha = {r['sha'] for r in agents}
uniq_name = {(r['name'] or r['file']).lower() for r in agents}
print(f"unique by content sha       : {len(uniq_sha)}  (duplication rate {pct(len(agents)-len(uniq_sha), len(agents))})")
print(f"unique by agent name        : {len(uniq_name)}")
print("\nagents per repo (top 25):")
for repo, n in Counter(r['repo'] for r in agents).most_common(25):
    sub = [r for r in agents if r['repo'] == repo]
    print(f"   {repo:48} {n:5}   uniq_sha={len({r['sha'] for r in sub}):5}")

# dedup set used for all style stats: first occurrence of each sha
seen, dedup = set(), []
for r in agents:
    if r['sha'] not in seen:
        seen.add(r['sha']); dedup.append(r)
print(f"\nDEDUPED analysis set: {len(dedup)} agent definitions")

print("\n" + "="*100)
print("2. FRONTMATTER SCHEMA — what fields real agent files actually carry (deduped)")
print("="*100)
fk = Counter()
for r in dedup:
    for k in r['fm_keys']:
        fk[k.lower()] += 1
N = len(dedup)
for k, v in fk.most_common(32):
    print(f"   {k:28} {v:5}  {pct(v, N)}")
print(f"\n   yaml parse errors: {sum(1 for r in dedup if r['yaml_error'])}")
dist([r['n_fm_keys'] for r in dedup], "   n frontmatter keys")

print("\n" + "="*100)
print("3. TOOL SCOPING")
print("="*100)
tm = Counter(r['tools_mode'] for r in dedup)
for k, v in tm.most_common():
    print(f"   tools field {k:10} {v:5}  {pct(v, N)}")
withtools = [r for r in dedup if r['tools_mode'] not in ('none',)]
print(f"\n   agents that restrict tools at all : {len(withtools)}  {pct(len(withtools), N)}")
print(f"   agents that inherit all tools     : {tm.get('none',0)}  {pct(tm.get('none',0), N)}")
dist([r['n_tools'] for r in withtools], "   n tools when specified")
tc = Counter()
for r in withtools:
    for t in r['tools']:
        tc[t.split('=')[0].strip()] += 1
print("\n   most granted tools (of agents that list tools):")
for t, v in tc.most_common(28):
    print(f"      {t:34} {v:5}  {pct(v, len(withtools))}")
task_granted = [r for r in withtools if any(t.split('=')[0].strip().lower() in ('task','agent','subagent','spawn') for t in r['tools'])]
print(f"\n   grant Task/Agent (nested delegation): {len(task_granted)}  {pct(len(task_granted), len(withtools))} of tool-restricting agents")

print("\n" + "="*100)
print("4. MODEL SELECTION")
print("="*100)
mm = Counter((r['model'] or '<absent>') for r in dedup)
for k, v in mm.most_common(20):
    print(f"   {k:34} {v:5}  {pct(v, N)}")

print("\n" + "="*100)
print("5. BODY SIZE  (compare: D6 said 100-200 lines is the skills sweet spot)")
print("="*100)
dist([r['body_lines'] for r in dedup], "   body lines")
dist([r['body_tokens_est'] for r in dedup], "   body tokens (est, 4 ch/tok)")
buckets = Counter()
for r in dedup:
    L = r['body_lines']
    b = ('<50' if L < 50 else '50-99' if L < 100 else '100-199' if L < 200 else
         '200-299' if L < 300 else '300-499' if L < 500 else '500-999' if L < 1000 else '>=1000')
    buckets[b] += 1
for b in ['<50','50-99','100-199','200-299','300-499','500-999','>=1000']:
    print(f"   {b:9} {buckets.get(b,0):5}  {pct(buckets.get(b,0), N)}")
print("\n   skills in the same corpus, for comparison:")
dist([r['body_lines'] for r in skills], "   skill body lines")

print("\n" + "="*100
      )
print("6. DESCRIPTION — the always-resident field")
print("="*100)
dist([r['desc_chars'] for r in dedup], "   description chars")
dist([r['desc_words'] for r in dedup], "   description words")
for flag, lbl in [('desc_has_example_tag','<example>/<commentary> blocks'),
                  ('desc_has_proactive','contains "proactiv*"'),
                  ('desc_has_usewhen','contains use-when/trigger language')]:
    n = sum(1 for r in dedup if r[flag])
    print(f"   {lbl:38} {n:5}  {pct(n, N)}")
long_desc = [r for r in dedup if r['desc_chars'] > 1000]
print(f"   description >1000 chars              : {len(long_desc):5}  {pct(len(long_desc), N)}")

print("\n" + "="*100)
print("7. BODY STRUCTURE")
print("="*100)
dist([r['n_headings'] for r in dedup], "   n headings")
for flag, lbl in [('body_has_youare','opens with \"You are\"'),
                  ('body_has_code_fence','contains a code fence'),
                  ('body_mentions_task_tool','mentions the Task tool'),
                  ('body_mentions_subagent','mentions sub-agents'),
                  ('body_mentions_skill','mentions skills')]:
    n = sum(1 for r in dedup if r[flag])
    print(f"   {lbl:38} {n:5}  {pct(n, N)}")
h2 = Counter()
for r in dedup:
    for h in r['h2s']:
        h2[h.strip().lower()] += 1
print("\n   most common H2 section titles:")
for h, v in h2.most_common(30):
    print(f"      {h[:52]:54} {v:5}  {pct(v, N)}")

print("\n" + "="*100)
print("8. TEMPLATE UNIFORMITY — is a collection hand-written or bulk-generated?")
print("="*100)
print("   per repo (>=15 agents): unique H2-signature ratio, body-line CV, identical-length share")
rows = []
for repo, group in defaultdict(list, {k: [r for r in agents if r['repo'] == k]
                                      for k in {r['repo'] for r in agents}}).items():
    if len(group) < 15:
        continue
    sigs = Counter(tuple(r['h2s']) for r in group)
    lines = [r['body_lines'] for r in group]
    cv = (st.pstdev(lines)/st.mean(lines)) if st.mean(lines) else 0
    biggest_sig = sigs.most_common(1)[0][1]
    rows.append((repo, len(group), len(sigs)/len(group), cv, biggest_sig/len(group),
                 st.median(lines)))
rows.sort(key=lambda x: x[2])
print(f"   {'repo':46} {'n':>5} {'uniqH2sig':>10} {'lineCV':>8} {'topSig%':>8} {'medLines':>9}")
for repo, n, ur, cv, bs, ml in rows:
    print(f"   {repo:46} {n:5} {ur:10.2f} {cv:8.2f} {bs*100:7.0f}% {ml:9.0f}")

print("\n" + "="*100)
print("9. OTHER HARNESS FORMATS in the same corpus")
print("="*100)
print(f"   copilot .chatmode.md files: {len(chat)}")
ck = Counter()
for r in chat:
    for k in r['fm_keys']:
        ck[k.lower()] += 1
for k, v in ck.most_common(12):
    print(f"      {k:24} {v:5}  {pct(v, len(chat))}")
dist([r['body_lines'] for r in chat], "   chatmode body lines")
mm2 = Counter((r['model'] or '<absent>') for r in chat)
print("   chatmode model values:", dict(mm2.most_common(10)))
oc = [r for r in agents if r['mode']]
print(f"\n   files carrying an opencode-style `mode:` field: {len(oc)}  values={dict(Counter(r['mode'] for r in oc))}")
