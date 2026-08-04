import json, time, urllib.request, urllib.parse

QUERIES = [
  "AGENTS.md",
  "agent harness",
  "multi-agent coding agent",
  "deep agents subagent",
  "agent definition frontmatter",
]
out = {}
for q in QUERIES:
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": 25})
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"aris-research","Accept":"application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=40) as r:
            d = json.load(r)
        items = [{"full_name":i["full_name"],"stars":i["stargazers_count"],"desc":(i["description"] or "")[:140],
                  "pushed":i["pushed_at"],"lang":i["language"]} for i in d.get("items",[])]
        out[q] = items
        print(f"### {q}  ({d.get('total_count')} total)")
        for i in items[:16]:
            print(f"  {i['stars']:>8}  {i['full_name']:<50} {i['pushed'][:10]}  {i['desc'][:68]}")
    except Exception as e:
        print(f"!! {q}: {e}")
    time.sleep(7)
json.dump(out, open("discovery2.json","w"), indent=1)
