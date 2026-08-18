# The evidence ledger, and the contract that is generated from it

Every measuring block writes a file; later steps read those files. Nothing is carried in your
head from one step to the next, and `TEMPLATE_CONTRACT.md` is **generated**, not written.

The reason is measured. Both cold-start runs printed their measurements to the terminal and
then retyped them into the contract, and that transcription is where the damage happened:
one model dropped a poisoned style it had measured and reasoned about; the other filled a
`declared` column with values it had never read, and shipped a provenance line that did not
originate in its own session. Neither is a knowledge failure. Remove the retyping and both
become impossible rather than merely visible.

## Layout

`EV="${TPL%.docx}.evidence"` — beside the template, found with no configuration, safe to
delete and regenerate.

| File | Written by | Read by |
|---|---|---|
| `styles.tsv` | 1 · `officecli query style --compact` | contract, compiler (collisions) |
| `used-styles.txt` | 1 · `view stats` Style Distribution | contract |
| `declared/<style>.txt` | 1 · one verbatim `officecli get` per used style | contract's `declared` column |
| `pandoc-vocab.txt` · `vocab-audit.txt` | 1b · `style-vocabulary.md` | contract |
| `measured.tsv` · `verdict.json` | 2 · declared-vs-measured | contract, compiler |
| `roundtrip.md` · `census.diff` | 3 · the free gate | dry-run, contract |
| `paragraphs.tsv` · `clusters.tsv` · `clusters.txt` | 4 · clustering | compiler, coverage |
| `pick.json` | **5 · you** | compiler |
| `map.candidate.json` · `dryrun-template.txt` · `dryrun-content.txt` | 6 · `compile_map.py` | contract |
| `roles.json` — **step 6's verdict per role**, written only if it accepted the map | 6 · `compile_map.py` | contract |
| `MANIFEST.txt` | every block appends | contract footer |

Deliverables leave the ledger: `<template>.map.json` next to the template,
`TEMPLATE_CONTRACT.md` where the task wants it.

## Step 7 — generate the contract

```bash
EV="${TPL%.docx}.evidence"; MAP="${TPL%.docx}.map.json"; OUT=TEMPLATE_CONTRACT.md
python3 - "$EV" "$MAP" "$OUT" <<'PY'
import json, os, re, sys, hashlib
EV, mapf, out = sys.argv[1:4]
P = lambda *a: os.path.join(EV, *a)
used = [l.strip() for l in open(P("used-styles.txt"), encoding="utf-8") if l.strip()]
m = json.load(open(mapf, encoding="utf-8")) if os.path.exists(mapf) else {"roles": [], "styles": []}

dpath = lambda n: P("declared", n.replace(" ", "_").replace("/", "_") + ".txt")
# The compiler's own verdict, READ not recomputed. It exists only if step 6 accepted the
# map, and it carries the body_sha of the map it judged, so a contract can never describe a
# map the compiler refused, an older map left beside the template, or a map edited since.
R = json.load(open(P("roles.json"), encoding="utf-8")) if os.path.exists(P("roles.json")) else None

# ---- COMPLETENESS. A contract with a missing row is worse than no contract: -----
# it reads as authoritative. So a ledger with a hole REFUSES rather than shortening.
missing  = ["style %r is in used-styles.txt but was never measured into declared/" % n
            for n in used if not os.path.exists(dpath(n))]
missing += ["%s never ran" % s for f, s in (("vocab-audit.txt", "the pandoc-vocabulary audit (step 1b)"),
                                            ("verdict.json", "the truthfulness verdict (step 2)"),
                                            ("census.diff", "the round-trip gate (step 3)"),
                                            ("roles.json", "step 6, or it REJECTED the map"))
            if not os.path.exists(P(f))]
if R:
    stamp = (m.get("compiled") or {})
    _body = {k: v for k, v in m.items() if k != "compiled"}
    _sha = hashlib.sha256(json.dumps(_body, sort_keys=True,
                                     ensure_ascii=False).encode()).hexdigest()[:16]
    if _sha != stamp.get("body_sha"):
        missing.append("%s was edited after compilation (body_sha %s != %s) -- every number "
                       "on this page would be describing the map that was measured, not the "
                       "one on disk" % (os.path.basename(mapf), _sha, stamp.get("body_sha")))
    if R["body_sha"] != stamp.get("body_sha"):
        missing.append("roles.json judged a different map than %s (body_sha %s != %s) -- the "
                       "verdict on this page would not be about this map"
                       % (os.path.basename(mapf), R["body_sha"], stamp.get("body_sha")))
    missing += ["role %r is in the map but carries no verdict from step 6" % r["id"]
                for r in m.get("roles", []) if r["id"] not in {x["id"] for x in R["roles"]}]
if missing:
    print("CONTRACT REFUSED -- the ledger has holes:")
    for x in missing:
        print("  " + x + "\n    -> re-run the step that writes it; do not hand-write the row.")
    sys.exit(1)

v = json.load(open(P("verdict.json"), encoding="utf-8"))
L = ["# Template contract — %s" % m.get("template", os.path.basename(mapf)), "",
     "Generated from `%s`. Every value below is a slice of a command's output; no field on "
     "this page was typed by hand." % os.path.basename(EV), "",
     "## Verdict — computed, not chosen", "",
     "| question | answer | from |", "|---|---|---|",
     "| definitions truthful? | **%s** | %d of %d used styles contradicted by their own paragraphs |"
     % (v["definitions_truthful"], len(v["contradicted"]), len(used)),
     "| map required? | **%s** | %d paragraph(s) on `Normal` carrying real body text |"
     % (v["map_required"], v["normal_real_text"]),
     "| font-silent? | **%s** | %s |" % (v["font_silent"], v["font_note"]), "",
     "→ `%s`" % v["label"], "",
     "## Styles the body uses", "",
     "| style | declared (verbatim `officecli get`) |", "|---|---|"]
for n in used:
    txt = open(dpath(n), encoding="utf-8").read().strip().replace("|", r"\|")
    props = " ".join(re.findall(r"\b(?:size|bold|italic|align|basedOn|font[^\s=]*)=\S+", txt))
    L.append("| `%s` | %s |" % (n, props or "(declares none of size/bold/italic/align/font)"))

L += ["", "## Roles, and what they claimed", "",
      "Counts and block types are the claim record step 6 measured; this page does not "
      "re-judge them. A role reached this table only because the compiler accepted it — "
      "what it flagged is quoted verbatim below.", "",
      "| role | style | in the template | in real content | why |", "|---|---|---|---|---|"]
shape = lambda d: ("n/a" if d is None else
                   "%d (%s)" % (d["n"], ", ".join("%s×%d" % kv for kv in sorted(d["types"].items()))
                                or "nothing"))
for r in R["roles"]:
    L.append("| `%s` | `%s` | %s | %s | %s |"
             % (r["id"], r["style"], shape(r["template"]), shape(r["content"]),
                (r["why"] or "").replace("|", r"\|") + (" *(fallback)*" if r["fallback"] else "")))
if R["content_corpus"] is None:
    L += ["", "No content corpus was supplied, so the `in real content` column is `n/a` and "
          "every selector here is **UNVERIFIED**: a dead selector and a legitimate shape "
          "selector are indistinguishable from the template alone."]
if R["warn"]:
    L += ["", "### What step 6 flagged but did not reject", "", "```", "\n".join(R["warn"]), "```"]

L += ["", "## pandoc-emitted styles (step 1b)", "", "```",
      open(P("vocab-audit.txt"), encoding="utf-8").read().strip(), "```", "",
      "## Round-trip census (step 3)", "", "```",
      open(P("census.diff"), encoding="utf-8").read().strip() or "(no difference)", "```", "",
      "## Not verified by anything above", "",
      "- layout: gates 1-10 are structural. Nothing here has seen a rendered page.",
      "- anything quoted under *What step 6 flagged*, and every role at all if there was no "
      "content corpus.",
      "- TOC page numbers: require Word on Windows; out of scope for this pipeline."]
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("CONTRACT OK: %d styles, %d roles -> %s" % (len(used), len(m.get("roles", [])), out))
PY
```

## Why the refusal matters more than the generation

Injection-tested 2026-08-08, three holes punched into a complete ledger one at a time — a
missing `declared/` measurement, a role absent from the dry-run, a step-1b that never ran.
All three refused and named the missing thing. The failure mode this closes is not a wrong
number: it is a contract that is silently **shorter** than the evidence, and therefore reads
as though the missing row was checked and found clean.

## Why the contract no longer holds an opinion

It used to compute its own per-role verdict from the two match counts. Measured 2026-08-10:
that verdict printed `ok` for a role that had wrapped every heading in the document in a body
style, because 79 blocks is 79 blocks whatever they were. The same judgement was being made
twice, and the second copy ran on the poorer input — step 6 can see block types, shadowing
and selectivity; step 7 could see two integers.

So step 7 reads `roles.json` and quotes it. A judgement belongs to whichever step can see the
most, and lands in a file every later step reads rather than being re-derived — the same rule
as invariants §3, applied to the pipeline's own steps instead of to the agent. The refusals
above are what make quoting safe: no `roles.json` means step 6 refused the map or never ran,
and a `body_sha` that does not match means the page would be describing a different map.
