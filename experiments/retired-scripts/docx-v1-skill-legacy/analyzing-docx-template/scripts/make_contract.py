#!/usr/bin/env python3
"""Step 7: generate TEMPLATE_CONTRACT.md from the evidence ledger.

Nothing on the page is typed by hand -- every value is a slice of a command's output. The
reason is measured: both cold-start runs printed their measurements to the terminal and then
retyped them into the contract, and that transcription is where the damage happened. One
model dropped a poisoned style it had measured and reasoned about; the other filled a
`declared` column with values it had never read. Remove the retyping and both become
impossible rather than merely visible.

    make_contract.py --tpl template.docx
    make_contract.py --evidence template.evidence --map template.map.json
                     [--out TEMPLATE_CONTRACT.md]

Exit 0 = written, 1 = CONTRACT REFUSED (the ledger has holes), 2 = bad invocation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# Files that must exist because a contract silently missing their row reads as though the
# row was checked and found clean. Injection-tested 2026-08-08: three holes punched into a
# complete ledger one at a time, all three refused and named the missing thing.
REQUIRED = [
    ("vocab-audit.txt", "the font audit (step 1b)"),
    ("verdict.json", "the truthfulness verdict (step 2)"),
    ("census.diff", "the round-trip gate (step 3)"),
    ("roles.json", "step 6, or it REJECTED the map"),
]


def declared_path(evidence: Path, name: str) -> Path:
    return evidence / "declared" / (name.replace(" ", "_").replace("/", "_") + ".txt")


def shape(data: dict | None) -> str:
    if data is None:
        return "n/a"
    types = ", ".join("%s×%d" % kv for kv in sorted(data["types"].items())) or "nothing"
    return "%d (%s)" % (data["n"], types)


def coverage(evidence: Path, spec: dict) -> list[str]:
    """How much of the template's own typography this map actually carries.

    The compiler prints this and the contract used to swallow it, so a map that left the whole
    front matter to one fallback role read exactly like a map that covered it. Measured
    2026-08-16 on Haiku 4.5 analysing style_format_template with no content corpus: 1 role, 1
    style, 20 of the template's 21 real-text clusters deferred -- and the contract's roles
    table showed a single tidy row claiming 97 paragraphs. The count is not a verdict on the
    judgement, which no script can grade; it is the number a reader needs to see before
    trusting the map, and the one a report is most tempted to leave out.
    """
    source = evidence / "clusters.tsv"
    if not source.is_file():
        return []
    rich = [line.split("\t") for line in
            source.read_text(encoding="utf-8").splitlines() if line.strip()]
    total = sum(1 for f in rich if len(f) >= 4 and f[3].isdigit() and int(f[3]) > 0)
    if not total:
        return []
    measured = sum(1 for s in spec.get("styles", []) if s.get("measured"))
    if measured >= total:
        return []
    return ["", "### Coverage", "",
            "The template carries **%d** clusters of direct formatting that hold real text. "
            "This map measures **%d** of them into a role style; the remaining **%d** were "
            "deferred, and every paragraph they cover will be built in whatever role claims "
            "it instead — for a fallback role, that is the body look. The reasons are in "
            "`%s`; they are one person's judgement and nothing downstream re-checks them, so "
            "read them before trusting the map. A thin map is not a failed build: it is a "
            "document whose deferred parts arrive flattened."
            % (total, measured, total - measured, evidence / "pick.json")]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    # --tpl derives the other three, so this step needs nothing carried over from an earlier
    # tool call. The block it replaces read `$TPL` and `$SK` out of a shell that opencode had
    # already thrown away (measured 2026-08-13).
    parser.add_argument("--tpl", type=Path,
                        help="the template; --evidence, --map and --out are derived from it")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--map", dest="mapping", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.tpl:
        stem = args.tpl.with_suffix("")
        args.evidence = args.evidence or Path(str(stem) + ".evidence")
        args.mapping = args.mapping or Path(str(stem) + ".map.json")
        args.out = args.out or Path(str(stem) + ".contract.md")
    if not (args.evidence and args.mapping):
        parser.error("pass --tpl, or both --evidence and --map")
    args.out = args.out or Path("TEMPLATE_CONTRACT.md")
    evidence = args.evidence

    used_file = evidence / "used-styles.txt"
    if not used_file.is_file():
        print("STOP: %s does not exist -- run `survey.py --tpl <template.docx>` first; it\n       performs step 1 (SURVEY) and writes this file." % used_file,
              file=sys.stderr)
        return 2
    used = [l.strip() for l in used_file.read_text(encoding="utf-8").splitlines() if l.strip()]
    spec = json.loads(args.mapping.read_text(encoding="utf-8")) if args.mapping.is_file() \
        else {"roles": [], "styles": []}

    # The compiler's own verdict, READ not recomputed. It exists only if step 6 accepted the
    # map, and it carries the body_sha of the map it judged -- so a contract can never
    # describe a map the compiler refused, an older map left beside the template, or a map
    # edited since.
    roles_file = evidence / "roles.json"
    verdict = json.loads(roles_file.read_text(encoding="utf-8")) if roles_file.is_file() else None

    missing = ["style %r is in used-styles.txt but was never measured into declared/" % name
               for name in used if not declared_path(evidence, name).is_file()]
    missing += ["%s never ran" % what for name, what in REQUIRED
                if not (evidence / name).is_file()]
    if verdict:
        stamp = spec.get("compiled") or {}
        body = {k: v for k, v in spec.items() if k != "compiled"}
        sha = hashlib.sha256(json.dumps(body, sort_keys=True,
                                        ensure_ascii=False).encode()).hexdigest()[:16]
        if sha != stamp.get("body_sha"):
            missing.append("%s was edited after compilation (body_sha %s != %s) -- every "
                           "number on this page would be describing the map that was "
                           "measured, not the one on disk"
                           % (args.mapping.name, sha, stamp.get("body_sha")))
        if verdict["body_sha"] != stamp.get("body_sha"):
            missing.append("roles.json judged a different map than %s (body_sha %s != %s) -- "
                           "the verdict on this page would not be about this map"
                           % (args.mapping.name, verdict["body_sha"], stamp.get("body_sha")))
        judged = {r["id"] for r in verdict["roles"]}
        missing += ["role %r is in the map but carries no verdict from step 6" % role["id"]
                    for role in spec.get("roles", []) if role["id"] not in judged]
    if missing:
        print("CONTRACT REFUSED -- the ledger has holes:")
        for item in missing:
            print("  %s\n    -> re-run the step that writes it; do not hand-write the row."
                  % item)
        return 1

    truth = json.loads((evidence / "verdict.json").read_text(encoding="utf-8"))
    lines = [
        "# Template contract — %s" % spec.get("template", args.mapping.name), "",
        "Generated from `%s`. Every value below is a slice of a command's output; no field "
        "on this page was typed by hand." % evidence.name, "",
        "## Verdict — computed, not chosen", "",
        "| question | answer | from |", "|---|---|---|",
        "| definitions truthful? | **%s** | %d of %d used styles contradicted by their own "
        "paragraphs |" % (truth["definitions_truthful"], len(truth["contradicted"]), len(used)),
        "| map required? | **%s** | %d paragraph(s) on `Normal` carrying real body text |"
        % (truth["map_required"], truth["normal_real_text"]),
        "| font-silent? | **%s** | %s |" % (truth["font_silent"], truth["font_note"]), "",
        "→ `%s`" % truth["label"], "",
        "## Styles the body uses", "",
        "The third column is step 2's per-style verdict, beside the declaration rather than "
        "only in the summary above. Measured 2026-08-16: this table showed `heading 1` as "
        "`size=18pt` while the ledger recorded *18pt but 9/11 paragraphs say otherwise*, and "
        "the run that read it built a document whose headings are 38% larger than the "
        "template's. A declaration a reader cannot tell is fiction is worse than no "
        "declaration.", "",
        "| style | declared (verbatim `officecli get`) | do its own paragraphs agree? |",
        "|---|---|---|",
    ]
    # `verdict-report.txt` is three space-padded columns: name, declared, finding. Split on
    # runs of 2+ spaces so a style whose name contains one ("List Paragraph", "heading 1")
    # stays intact.
    says = {}
    report = evidence / "verdict-report.txt"
    if report.is_file():
        for line in report.read_text(encoding="utf-8").splitlines():
            cell = re.split(r"\s{2,}", line.strip())
            if len(cell) >= 3:
                says[cell[0]] = cell[-1]
    for name in used:
        text = declared_path(evidence, name).read_text(encoding="utf-8").strip().replace("|", r"\|")
        props = " ".join(re.findall(r"\b(?:size|bold|italic|align|basedOn|font[^\s=]*)=\S+", text))
        note = says.get(name, "not in the step-2 report").replace("|", r"\|")
        lines.append("| `%s` | %s | %s |"
                     % (name, props or "(declares none of size/bold/italic/align/font)",
                        ("**%s**" % note) if "otherwise" in note else note))

    lines += ["", "## Roles, and what they claimed", "",
              "Counts and block types are the claim record step 6 measured; this page does "
              "not re-judge them. A role reached this table only because the compiler "
              "accepted it — what it flagged is quoted verbatim below.", "",
              "| role | style | in the template | in real content | why |",
              "|---|---|---|---|---|"]
    for role in verdict["roles"]:
        why = (role["why"] or "").replace("|", r"\|") + (" *(fallback)*" if role["fallback"] else "")
        lines.append("| `%s` | `%s` | %s | %s | %s |"
                     % (role["id"], role["style"], shape(role["template"]),
                        shape(role["content"]), why))
    if verdict["content_corpus"] is None:
        lines += ["", "No content corpus was supplied, so the `in real content` column is "
                  "`n/a` and every selector here is **UNVERIFIED**: a dead selector and a "
                  "legitimate shape selector are indistinguishable from the template alone."]
    # Which roles the TEMPLATE column cannot speak for, named rather than lumped into the
    # blanket UNVERIFIED above. A role whose selector does not reach the cluster its own
    # geometry was measured from is answering the template by accident: on a direct-formatted
    # template `title` keyed on `Header` claims the table-of-contents heading, because the
    # real title is a `Normal` paragraph and the round-trip has no heading to offer.
    blind = [r["id"] for r in verdict["roles"] if r.get("selects_own_cluster") is False]
    if blind:
        lines += ["", "**The `in the template` column does not judge %s.** %s selector does "
                  "not reach the cluster its own geometry was measured from, so whatever it "
                  "claimed in the round-trip is a coincidence of the template's own "
                  "structure. %s"
                  % (", ".join("`%s`" % r for r in blind),
                     "Their" if len(blind) > 1 else "Its",
                     "The `in real content` column is the only judge of %s."
                     % ("them" if len(blind) > 1 else "it")
                     if verdict["content_corpus"] else
                     "With no content corpus, nothing here judges %s at all — the build will "
                     "print what %s claimed on the first real content it meets."
                     % (("them", "they") if len(blind) > 1 else ("it", "it")))]
    lines += coverage(evidence, spec)
    if verdict["warn"]:
        lines += ["", "### What step 6 flagged but did not reject", "", "```",
                  "\n".join(verdict["warn"]), "```"]

    lines += ["", "## Font audit (step 1b)", "", "```",
              (evidence / "vocab-audit.txt").read_text(encoding="utf-8").strip(), "```", "",
              "## Round-trip census (step 3)", "", "```",
              (evidence / "census.diff").read_text(encoding="utf-8").strip() or "(no difference)",
              "```", "",
              "## Not verified by anything above", "",
              "- layout: the delivery gates are structural. Nothing here has seen a rendered page.",
              "- anything quoted under *What step 6 flagged*, and every role at all if there "
              "was no content corpus.",
              "- TOC page numbers: require Word on Windows; out of scope for this pipeline.",
              "- mathematical formulas: the build writes real OMML, but officecli's TeX "
              "parser is not LaTeX -- it names each construct it drops in the build log, and "
              "nothing here has checked those lines for you."]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("CONTRACT OK: %d styles, %d roles -> %s"
          % (len(used), len(spec.get("roles", [])), args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
