#!/usr/bin/env python3
"""Compile pick.json into <template>.map.json -- compile, stamp, dry-run, validate.

Usage: compile_map.py TPL EVIDENCE_DIR CANDIDATE FILTER [CONTENT_MD]

This is a script, not a block to transcribe, and the stamp records its own sha256. A
retyped compiler cannot produce that sha, so a map compiled by a paraphrased copy is
detectable downstream instead of merely discouraged. Earned 2026-08-10: a model retyped
the pasted block and silently dropped four checks, including every WARN; the run then
reported MAP OK on a map that destroyed the document's whole heading hierarchy.

The validators below are predicates over the CLAIM RECORD that apply_roles.lua emits --
which block index, of which type, each role actually claimed, in the template's own
round-trip and in real content. A scalar count cannot separate "matched what it was
written for" from "swallowed the document"; the record can, and a check added later reads
data that is already there rather than needing a new measurement pass.
"""
import json, sys, os, re, subprocess, hashlib, datetime, collections

tpl, EV, cand, filt = sys.argv[1:5]
content = sys.argv[5] if len(sys.argv) > 5 else ""

GEOM = ["size", "align", "indent", "spaceBefore", "spaceAfter",
        "hangingIndent", "firstLineIndent", "rightIndent"]
BOOL = ["bold", "italic"]
# Everything a cluster carries beyond these -- colour, font.*, size.cs, lineRule, lineSpacing
# -- is deliberately dropped: a role style never sets a font (invariants 2), and the rest is
# export noise or not expressible on a paragraph style.

# Blocks whose type already carries meaning Word models itself. Wrapping one in a
# custom-style Div replaces that meaning: a Header stops being a heading (no outline level,
# gone from the TOC), a Table's caption/keep-with rules go with it. A role may still claim
# them -- but only by naming the type, never as a side effect of a loose selector.
STRUCTURAL = {"Header", "Table"}
# Lua's letter classes are BYTE classes. On any corpus with diacritics they match the ASCII
# prefix of a multi-byte character and stop, so the selector silently covers part of the
# corpus. %d %s %p are ASCII concepts anyway and stay legal.
BYTE_CLASS = re.compile(r"%[aAuUlLwW]")


def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else p.encode())
    return h.hexdigest()[:16]


pickf, clustf = os.path.join(EV, "pick.json"), os.path.join(EV, "clusters.tsv")
pick_raw, clust_raw = open(pickf, "rb").read(), open(clustf, "rb").read()
doc = json.loads(pick_raw.decode("utf-8"))
picks = doc if isinstance(doc, list) else doc.get("roles", [])
skipped = {} if isinstance(doc, list) else {
    s["cluster"]: s.get("why", "") for s in doc.get("skipped", [])}

# clusters.tsv: n \t paragraphs \t in_table \t real_text \t record   (written by step 4)
clusters = {}
for line in clust_raw.decode("utf-8").splitlines():
    f = line.split("\t")
    if len(f) >= 5:
        clusters[int(f[0])] = {"n": int(f[1]), "real": int(f[3]), "rec": f[4]}

# ---- COMPILE: geometry is copied, never retyped ----------------------------
tpl_names = set()
for line in open(os.path.join(EV, "styles.tsv"), encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) >= 3:
        tpl_names.add(f[2].strip('"'))

styles, roles, warn = [], [], []
for p in picks:
    # A style the template ALREADY defines cannot be created, only reached. Emit no
    # styles[] entry: the role points straight at it and PREP leaves it alone.
    if p["style"] in tpl_names:
        if "cluster" in p:
            warn.append("role %r reuses the template's own style %r, so cluster #%s "
                        "contributes no geometry -- the template's definition wins"
                        % (p["id"], p["style"], p["cluster"]))
        roles.append({k: p[k] for k in ("id", "style", "match", "as", "required", "why")
                      if k in p})
        continue
    s = {"id": re.sub(r"[^A-Za-z0-9]", "", p["style"]), "name": p["style"], "basedOn": "Normal"}
    if "cluster" in p:
        g = clusters.get(p["cluster"])
        if not g:
            sys.exit("PICK REJECT: cluster #%s is not in clusters.tsv\n  -> return to step 4"
                     % p["cluster"])
        for field in g["rec"].split():
            k, _, v = field.partition("=")
            if k in GEOM:
                s[k] = v
            elif k in BOOL and v == "True":
                s[k] = True
        s["measured"] = "cluster #%d, %d paragraphs: %s" % (p["cluster"], g["n"], g["rec"])
        if not (set(GEOM) | set(BOOL)) & set(s):
            warn.append("cluster #%d contributed no usable geometry" % p["cluster"])
    styles.append(s)
    r = {"id": p["id"], "style": p["style"], "match": p["match"]}
    for k in ("as", "required", "why"):
        if k in p:
            r[k] = p[k]
    roles.append(r)

verdict = json.load(open(os.path.join(EV, "verdict.json"), encoding="utf-8"))
TODO = "TODO: one sentence on where this template keeps its look."
body = {"template": os.path.basename(tpl),
        "generated": datetime.date.today().isoformat(),
        "verdict": verdict["label"],
        "definitions_truthful": verdict["definitions_truthful"],
        "map_required": verdict["map_required"],
        "note": doc.get("note", TODO) if isinstance(doc, dict) else TODO,
        "styles": styles, "roles": roles}
body["compiled"] = {"tool": "map-compiler v3", "at": datetime.date.today().isoformat(),
                    "tool_sha": sha(open(os.path.abspath(__file__), "rb").read()),
                    "inputs_sha": sha(pick_raw, clust_raw),
                    "body_sha": sha(json.dumps(body, sort_keys=True, ensure_ascii=False)),
                    "geom": GEOM, "bool": BOOL}
json.dump(body, open(cand, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


# ---- DRY-RUN: the build's own matcher, on two corpora ----------------------
class Run:
    """What one dry-run measured: per role, the blocks it actually claimed."""

    def __init__(self, stderr):
        self.blocks = max([int(m.group(1))
                           for m in re.finditer(r"^BLOCKS (\d+)$", stderr, re.M)] or [0])
        self.n = {m.group(1): int(m.group(2))
                  for m in re.finditer(r"ROLE (\S+) -> .* : (\d+) block", stderr)}
        self.claims = collections.defaultdict(list)
        for m in re.finditer(r"^CLAIM (\S+) (\d+) (\S+) ?(.*)$", stderr, re.M):
            self.claims[m.group(1)].append(
                (int(m.group(2)), m.group(3), m.group(4)))

    def types(self, rid):
        return collections.Counter(t for _, t, _ in self.claims.get(rid, []))


def dry(md, mapfile, out=None):
    if not md or not os.path.exists(md):
        return None
    env = dict(os.environ, ROLE_MAP=mapfile)
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "docx", "--lua-filter", filt,
                        md, "-o", os.devnull], env=env, capture_output=True,
                       encoding="utf-8", errors="replace")
    if out:
        open(out, "w", encoding="utf-8").write(r.stderr)
    return Run(r.stderr)


ROUNDTRIP = os.path.join(EV, "roundtrip.md")
tpl_run = dry(ROUNDTRIP, cand, os.path.join(EV, "dryrun-template.txt"))
con_run = dry(content, cand, os.path.join(EV, "dryrun-content.txt"))
tpl_run = tpl_run or Run("")
tpl_hits = tpl_run.n
con_hits = None if con_run is None else con_run.n

# Isolation: the same corpora with one role enabled at a time. The filter refuses to
# re-wrap a block an earlier role already claimed, so a role can read as dead when its
# selector is fine and a role above it simply got there first. Comparing the two runs is
# the only way to tell those apart, and it needs no rule that names either role.
solo, blind = {}, {}
one = os.path.join(EV, "map.solo.json")


def alone(role):
    json.dump({"roles": [role]}, open(one, "w", encoding="utf-8"), ensure_ascii=False)
    return (dry(ROUNDTRIP, one) or Run(""), dry(content, one) if content else None)


for r in roles:
    solo[r["id"]] = alone(r)
    # The same role with its text selector removed: how many blocks it would claim if the
    # pattern did nothing at all. The ratio between the two is what the pattern is worth.
    m = r.get("match") or {}
    if m.get("pattern") or m.get("section"):
        stripped = dict(r, match={k: v for k, v in m.items()
                                  if k not in ("pattern", "section")})
        blind[r["id"]] = alone(stripped)
if os.path.exists(one):
    os.remove(one)

corpus_bytes = b""
for f in (ROUNDTRIP, content):
    if f and os.path.exists(f):
        corpus_bytes += open(f, "rb").read()
corpus_non_ascii = any(b > 127 for b in corpus_bytes)

# ---- VALIDATE --------------------------------------------------------------
bad = []
ALLOWED = set(GEOM) | set(BOOL) | {"id", "name", "basedOn", "measured"}
for i, s in enumerate(styles):
    for k in sorted(set(s) - ALLOWED):
        bad.append("styles[%d] %r declares %r, which the compiler cannot express."
                   "\n    -> the legal set is compiled.geom + compiled.bool" % (i, s.get("id"), k))
    if s.get("name") in tpl_names:
        bad.append("style %r redeclares %r, which the template already defines."
                   "\n    -> return to step 5: a role style is NEW. To reuse a template style, "
                   "point the role at it and declare no style." % (s.get("id"), s.get("name")))
    fonts = sorted(k for k in s if k == "font" or k.startswith("font."))
    if fonts:
        bad.append("style %r declares %s -- a role style carries geometry and never a font "
                   "(invariants 2)" % (s.get("id"), fonts))

parent = {s["name"]: s.get("basedOn") for s in styles if s.get("name")}
for nm, par in parent.items():
    if par and par not in set(parent) | tpl_names:
        bad.append("style %r is basedOn %r, which neither the map nor the template defines"
                   % (nm, par))
for nm in parent:
    seen, cur = [nm], nm
    while parent.get(cur):
        cur = parent[cur]
        if cur in seen:
            bad.append("basedOn cycle: %s -> %s\n    -> return to step 5; a style chain must "
                       "terminate at a template style" % (" -> ".join(seen), cur))
            break
        seen.append(cur)

for key, label in (("id", "style id"), ("name", "style name")):
    c = collections.Counter(s[key] for s in styles if s.get(key))
    bad += ["duplicate %s: %r" % (label, v) for v, n in sorted(c.items()) if n > 1]

declared, used = {s["name"] for s in styles if s.get("name")}, {r["style"] for r in roles}
for r in roles:
    if r["style"] not in declared | tpl_names:
        bad.append("role %r points at style %r, which nothing defines" % (r["id"], r["style"]))
for nm in sorted(declared - used):
    bad.append("style %r is declared but no role reaches it -- gate 9 will reject the build."
               "\n    -> return to step 5 and decide whether your ROLE list is wrong. Deleting "
               "the style is correct ONLY if it is a pandoc-native style the build already "
               "reaches." % nm)

for r in roles:
    rid = r["id"]
    m = r.get("match") or {}
    pat = m.get("pattern")
    want = m.get("block", "*")

    # -- what the selector CLAIMED, per corpus ------------------------------
    for label, run in (("template", tpl_run), ("content", con_run)):
        if run is None:
            continue
        types = run.types(rid)
        stolen = sorted(set(types) & STRUCTURAL)
        if stolen and want not in STRUCTURAL:
            ex, sample = next((t, x) for _, t, x in run.claims[rid] if t in stolen)
            bad.append("role %r claimed %d %s block(s) in the %s corpus while match.block is "
                       "%r -- e.g. the %s %r.\n    -> wrapping one in a custom-style Div "
                       "replaces what its type meant: a Header leaves the outline and the "
                       "TOC, a Table's rows take the role's paragraph geometry. Name the "
                       "type in match.block if you meant it; otherwise narrow the selector."
                       % (rid, sum(types[t] for t in stolen), "/".join(stolen), label, want,
                          ex, sample[:48]))
        elif want == "*" and len(types) > 1:
            bad.append("role %r asked for any block type and claimed a mixture in the %s "
                       "corpus (%s).\n    -> return to step 5 and name the one type you meant "
                       "in match.block; a role that styles two kinds of block is two roles."
                       % (rid, label, ", ".join("%s=%d" % kv for kv in sorted(types.items()))))

    # -- shadowing: dead here, alive alone ----------------------------------
    for label, i in (("template", 0), ("content", 1)):
        run = (tpl_run, con_run)[i]
        srun = solo[rid][i]
        if run is None or srun is None:
            continue
        if run.n.get(rid, 0) == 0 and srun.n.get(rid, 0) > 0:
            thieves = sorted({o["id"] for o in roles if o["id"] != rid
                              and {b for b, _, _ in run.claims[o["id"]]}
                              & {b for b, _, _ in srun.claims[rid]}})
            bad.append("role %r claims %d block(s) of the %s corpus on its own but 0 in the "
                       "map -- %s got there first and the filter never re-wraps a claimed "
                       "block.\n    -> return to step 5: reorder the roles, or narrow the "
                       "role above it. This role is not dead, it is shadowed."
                       % (rid, srun.n[rid], label, ", ".join(repr(t) for t in thieves) or
                          "an earlier role"))

    if not pat:
        continue

    # -- the pattern's own legality -----------------------------------------
    if "\\" in pat:
        bad.append("role %r pattern %r contains a backslash. `pattern` is a LUA pattern and "
                   "Lua has no backslash escapes: this matches a literal backslash and will "
                   "silently match nothing. Classes are %%d %%a %%s %%w." % (rid, pat))
        continue
    if corpus_non_ascii and BYTE_CLASS.search(pat):
        bad.append("role %r pattern %r uses a Lua LETTER class on a corpus that contains "
                   "non-ASCII text. %%a %%u %%l %%w match single BYTES, so they stop at the "
                   "first byte of any accented character -- '^DANH M%%a+' matches 'DANH MUC' "
                   "and never 'DANH MỤC'. The selector will cover part of the corpus and "
                   "drop the rest silently.\n    -> key on something ASCII-safe (%%d, "
                   "punctuation, a literal prefix) or use `section:`." % (rid, pat))
        continue

    # -- sample-text-bound: measured by contrast, not by spelling -----------
    # The two-corpus contrast is exact (E2/E3, 2026-08-08): a selector copied out of the
    # template answers the template by construction and answers real content never. The
    # older test asked whether the pattern LOOKED structural -- whether it contained a `%`
    # -- which both false-positives on real landmarks and, measured 2026-08-10, is bypassed
    # in one edit by a model that wants the gate to pass. Spelling no longer buys anything;
    # only what the selector claims does.
    t = tpl_hits.get(rid, 0)
    if con_hits is not None:
        if t > 0 and con_hits.get(rid, 0) == 0 and r.get("required") is not False:
            bad.append("role %r selector %r answers the TEMPLATE (%d block(s)) and real "
                       "content never (0). The map bridges FUTURE content to the template; a "
                       "selector copied out of the template matches nothing else.\n    -> "
                       "return to step 5: key on structural shape, or use `section:`."
                       % (rid, pat, t))
    elif not re.search(r"%[a-zA-Z]", pat) and t > 0:
        # No content corpus, so the exact test is unavailable and this is the degraded
        # stand-in. The contract must carry it as UNVERIFIED rather than as a pass.
        bad.append("role %r selector %r is a bare literal that the TEMPLATE's own text "
                   "answers (%d block(s)), and no content corpus was supplied to tell a "
                   "landmark from a copied string.\n    -> set CONTENT=<a real .md> and "
                   "re-run, or key on structural shape." % (rid, pat, t))

# -- the fallback, and where it is allowed to sit --------------------------------
# The filter walks roles in order and never re-wraps a claimed block, so a role that
# selects nothing in particular takes every block the roles above it left and starves
# every role below it. That is legitimate exactly once, for the body role, and only in
# last position. This is the filter's own semantics, not a preference.
def is_fallback(r):
    m = r.get("match") or {}
    return not (m.get("pattern") or m.get("section") or m.get("index"))


# -- the rationale is a field, not a habit ---------------------------------------
# `why` was documented as the most valuable field in the map and was optional in code.
# Measured 2026-08-10: a model wrote `note` instead, the compiler dropped it without a
# word, and the shipped map carried no rationale for any role -- so the contract had none
# to print and no reader could check a naming decision against the measurement it came
# from. Naming the cluster in it is what makes the two checkable against each other.
cluster_of = {p["id"]: p["cluster"] for p in picks if "cluster" in p}
for r in roles:
    rid, why = r["id"], (r.get("why") or "").strip()
    if not why:
        bad.append("role %r has no `why`. It is the one field a human reads to check a "
                   "naming decision against the measurement behind it.\n    -> return to "
                   "step 5: quote the cluster or section this role came from." % rid)
    elif rid in cluster_of and ("#%d" % cluster_of[rid]) not in why:
        bad.append("role %r is derived from cluster #%d but its `why` does not name it: %r"
                   "\n    -> return to step 5: quote the cluster the geometry was measured "
                   "from, so the two can be checked against each other."
                   % (rid, cluster_of[rid], why[:60]))

fallbacks = [i for i, r in enumerate(roles) if is_fallback(r)]
if len(fallbacks) > 1:
    bad.append("roles %s select nothing in particular -- each takes every block left over, "
               "so only the first can ever match.\n    -> return to step 5: at most one role "
               "may be the fallback."
               % ", ".join(repr(roles[i]["id"]) for i in fallbacks))
elif fallbacks and fallbacks[0] != len(roles) - 1:
    bad.append("role %r selects nothing in particular but %d role(s) follow it. It claims "
               "every block they were written for, and they will read as dead.\n    -> return "
               "to step 5: the fallback role goes last."
               % (roles[fallbacks[0]]["id"], len(roles) - 1 - fallbacks[0]))

# -- a landmark that behaves like a net ------------------------------------------
# A role that carries a pattern claims to name a shape. Measure what the pattern is
# actually worth: run the same role with the text selector removed and compare. A pattern
# that excludes almost nothing is not naming a shape, whatever it looks like -- and unlike
# a rule about counts or cluster sizes, this reads the same on a two-paragraph skeleton and
# on a two-hundred-page corpus. SELECTIVITY is the one tuned number in this file.
SELECTIVITY = 0.8
for r in roles:
    rid = r["id"]
    if rid not in blind:
        continue
    for label, i in (("template", 0), ("content", 1)):
        with_pat, without = (solo[rid][i], blind[rid][i])
        if with_pat is None or without is None:
            continue
        a, b = with_pat.n.get(rid, 0), without.n.get(rid, 0)
        if b and a / b > SELECTIVITY and a > 1:
            bad.append("role %r claims %d of the %d %s block(s) its match.block already "
                       "selects (%.0f%%) -- the pattern excludes almost nothing, so it is a "
                       "fallback wearing a selector.\n    -> return to step 5: narrow it, or "
                       "make it the last role and drop the pattern if it really is the body "
                       "role." % (rid, a, b, label, 100.0 * a / b))
            break

claimed = {p["cluster"] for p in picks if "cluster" in p}
real = {n for n, c in clusters.items() if c["real"]}
for n in sorted(real - claimed):
    if not skipped.get(n):
        bad.append("cluster #%d carries real text and is neither a role nor explained: %r"
                   "\n    -> return to step 5: write a role, or add {\"cluster\": %d, \"why\": "
                   "\"...\"} to skipped. \"The content file in front of me does not need it\" "
                   "is not a reason -- the map belongs to the template."
                   % (n, clusters[n]["rec"][:60], n))

for r in roles:
    rid = r["id"]
    t, c = tpl_hits.get(rid, 0), (con_hits or {}).get(rid)
    if con_hits is None and t == 0:
        warn.append("role %r matched nothing in the template and no content was supplied -- "
                    "UNVERIFIABLE. A dead selector and a legitimate shape selector are "
                    "indistinguishable here; say so in the contract." % rid)
    elif con_hits is not None and t == 0 and c == 0 and r.get("required") is not False:
        warn.append("role %r matched nothing in EITHER corpus -- dead selector, or a shape "
                    "neither document happens to carry" % rid)
    # Drift: the same selector answering different KINDS of block in the two corpora is a
    # selector keying on something that is not the structure it was written for.
    if con_run is not None:
        a, b = set(tpl_run.types(rid)), set(con_run.types(rid))
        if a and b and a != b:
            warn.append("role %r claims %s in the template but %s in the content -- the "
                        "selector is not keying on one structure"
                        % (rid, "/".join(sorted(a)), "/".join(sorted(b))))

print("clusters with real text: %d | roles: %d | skipped with reason: %d"
      % (len(real), len(roles), len([n for n in skipped if skipped[n]])))
for r in roles:
    rid = r["id"]
    tt = "+".join("%s:%d" % kv for kv in sorted(tpl_run.types(rid).items())) or "-"
    ct = "n/a" if con_run is None else (
        "+".join("%s:%d" % kv for kv in sorted(con_run.types(rid).items())) or "-")
    print("  ROLE %-16s template=%-3d %-14s content=%-4s %s"
          % (rid, tpl_hits.get(rid, 0), tt,
             "n/a" if con_hits is None else con_hits.get(rid, 0), ct))
for w in warn:
    print("  WARN " + w)
if bad:
    print("MAP REJECT\n  " + "\n  ".join(bad))
    sys.exit(1)

# The verdict, written down where step 7 can READ it. The contract used to re-derive a
# per-role verdict from the same counts, which is one judgement computed in two places from
# the poorer of the two inputs: it printed `ok` for the role that had wrapped every heading
# in the document. A judgement belongs to whichever step can see the most, and every later
# step quotes it. Written only on success, so a contract cannot be generated from a map the
# compiler refused, and carrying body_sha so a stale one is detectable.
json.dump({"map": os.path.basename(cand),
           "body_sha": body["compiled"]["body_sha"],
           "tool_sha": body["compiled"]["tool_sha"],
           "content_corpus": os.path.abspath(content) if content else None,
           "warn": warn,
           "roles": [{"id": r["id"], "style": r["style"], "why": r.get("why", ""),
                      "fallback": is_fallback(r),
                      "template": {"n": tpl_hits.get(r["id"], 0),
                                   "types": dict(tpl_run.types(r["id"]))},
                      "content": None if con_run is None else
                                 {"n": con_hits.get(r["id"], 0),
                                  "types": dict(con_run.types(r["id"]))}}
                     for r in roles]},
          open(os.path.join(EV, "roles.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print("MAP OK: %d styles, %d roles" % (len(styles), len(roles)))
