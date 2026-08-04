#!/usr/bin/env python3
"""Classify and measure every frontmatter-bearing markdown file in the cloned corpus.

Writes records.jsonl (one record per file) so later analysis is pure pandas.
No network. No guessing: every field measured off the file bytes.
"""
import json, os, re, sys, hashlib
import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records.jsonl")

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
             ".next", "target", "vendor", ".pytest_cache", "site-packages"}

FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)


def read(p):
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return None


def split_fm(text):
    m = FM_RE.match(text)
    if not m:
        return None, text
    raw = m.group(1)
    body = text[m.end():]
    try:
        fm = yaml.safe_load(raw)
    except Exception:
        # tolerate broken yaml: harvest top-level keys textually
        keys = re.findall(r"^([A-Za-z_][\w\-]*)\s*:", raw, re.M)
        return {"__yaml_error__": True, **{k: None for k in keys}}, body
    if not isinstance(fm, dict):
        return None, text
    return fm, body


def classify(relpath, fname, fm, body):
    p = relpath.replace("\\", "/").lower()
    keys = set(str(k).lower() for k in fm.keys())
    if fname.lower() == "skill.md" or "/skills/" in p or p.startswith("skills/"):
        return "skill"
    if fname.endswith(".chatmode.md"):
        return "chatmode"
    if fname.endswith(".agent.md"):
        return "agent"
    if fname.endswith(".instructions.md") or fname.endswith(".prompt.md"):
        return "copilot-instruction"
    if "/commands/" in p or p.startswith("commands/") or "argument-hint" in keys:
        return "command"
    if "/agents/" in p or p.startswith("agents/") or "/agent/" in p or \
       "/subagents/" in p or "/sub-agents/" in p or "/personas/" in p:
        return "agent"
    # content-based fallback: name+description+(tools|model|mode) and a "You are" body
    if {"name", "description"} <= keys and (keys & {"tools", "model", "mode", "color"}):
        if re.search(r"^\s*(you are|role:|## role)", body[:600], re.I | re.M):
            return "agent"
        return "agent-like"
    return "other"


def est_tokens(s):
    # crude but consistent: 4 chars/token, the same ruler used in the D4 skills pass
    return round(len(s) / 4)


TOOL_SPLIT = re.compile(r"[,\s]+")


def norm_tools(v):
    """Return (mode, list) where mode is 'list'|'map'|'string'|'none'|'wildcard'."""
    if v is None:
        return "none", []
    if isinstance(v, str):
        if v.strip() in ("*", "all"):
            return "wildcard", ["*"]
        return "string", [t for t in TOOL_SPLIT.split(v.strip()) if t]
    if isinstance(v, list):
        return "list", [str(t).strip() for t in v if str(t).strip()]
    if isinstance(v, dict):
        return "map", [f"{k}={v[k]}" for k in v]
    return "other", [str(v)]


PROACTIVE_RE = re.compile(r"proactiv", re.I)
MUSTUSE_RE = re.compile(r"must be used|use this agent when|use when|invoke when|trigger", re.I)
EXAMPLE_RE = re.compile(r"<example>|<commentary>", re.I)


def main():
    recs = []
    for repo in sorted(os.listdir(ROOT)):
        rdir = os.path.join(ROOT, repo)
        if not os.path.isdir(rdir):
            continue
        for dirpath, dirnames, filenames in os.walk(rdir):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if not fn.endswith(".md"):
                    continue
                full = os.path.join(dirpath, fn)
                try:
                    if os.path.getsize(full) > 2_000_000:
                        continue
                except OSError:
                    continue
                text = read(full)
                if text is None:
                    continue
                fm, body = split_fm(text)
                if fm is None:
                    continue
                rel = os.path.relpath(full, rdir)
                kind = classify(rel, fn, fm, body)
                tmode, tlist = norm_tools(fm.get("tools", fm.get("allowed-tools", fm.get("allowed_tools"))))
                desc = fm.get("description")
                desc = desc if isinstance(desc, str) else ("" if desc is None else str(desc))
                headings = re.findall(r"^(#{1,6})\s+(.+)$", body, re.M)
                recs.append({
                    "repo": repo, "path": rel, "file": fn, "kind": kind,
                    "fm_keys": sorted(str(k) for k in fm.keys()),
                    "n_fm_keys": len(fm),
                    "yaml_error": bool(fm.get("__yaml_error__")),
                    "name": fm.get("name") if isinstance(fm.get("name"), str) else None,
                    "desc_chars": len(desc),
                    "desc_words": len(desc.split()),
                    "desc_has_example_tag": bool(EXAMPLE_RE.search(desc)),
                    "desc_has_proactive": bool(PROACTIVE_RE.search(desc)),
                    "desc_has_usewhen": bool(MUSTUSE_RE.search(desc)),
                    "model": (str(fm.get("model")) if fm.get("model") is not None else None),
                    "color": (str(fm.get("color")) if fm.get("color") is not None else None),
                    "mode": (str(fm.get("mode")) if fm.get("mode") is not None else None),
                    "tools_mode": tmode, "n_tools": len(tlist), "tools": tlist,
                    "body_chars": len(body), "body_lines": body.count("\n") + 1,
                    "body_tokens_est": est_tokens(body),
                    "total_tokens_est": est_tokens(text),
                    "n_headings": len(headings),
                    "h2s": [h[1][:60] for h in headings if len(h[0]) == 2][:40],
                    "body_has_youare": bool(re.search(r"^\s*you are\b", body.strip()[:400], re.I)),
                    "body_has_code_fence": "```" in body,
                    "body_mentions_task_tool": bool(re.search(r"\bTask tool\b|\bTask\(", body)),
                    "body_mentions_subagent": bool(re.search(r"sub-?agent", body, re.I)),
                    "body_mentions_skill": bool(re.search(r"\bskill\b", body, re.I)),
                    "sha": hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:12],
                })
    with open(OUT, "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    from collections import Counter
    c = Counter(r["kind"] for r in recs)
    print(f"parsed {len(recs)} frontmatter files from {len(set(r['repo'] for r in recs))} repos")
    for k, v in c.most_common():
        print(f"  {k:22} {v}")


if __name__ == "__main__":
    main()
