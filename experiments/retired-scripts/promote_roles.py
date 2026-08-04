#!/usr/bin/env python3
"""Promote a template's DIRECT formatting into named styles pandoc can target.

The problem
-----------
`--reference-doc` gives pandoc a styles.xml to look names up in. It transfers
nothing that lives in direct run formatting. A template like
`no_style_format_template.docx` keeps 170 of its 179 paragraphs on `Normal` and
carries its entire typographic identity in per-run overrides: title 16pt bold,
affiliations 8.5pt, references 8.5pt. pandoc has no style name to attach any of
that to, so the build collapses every one of them to the body size -- and every
structural gate still passes, because nothing is broken, only flattened.

How a role is defined here -- no feature list
---------------------------------------------
An earlier version clustered on a hand-picked `(size, bold, italic)` tuple. That
is a guess about what matters, and it was measurably wrong: on the three sample
templates it collapsed 39/27/11 distinct paragraph formats down to 6/7/4, merging
exactly the axes that carry meaning here (centred cover lines vs left-aligned
headings; hanging-indent references vs affiliations).

officecli resolves the whole inheritance chain and reports, per property, where
the value came from (`effective.<prop>.src`). A property set DIRECTLY on the run
or paragraph has no `.src` at all. That gives an exact definition with nothing to
choose:

    a ROLE is a maximal set of paragraphs whose DIRECT (non-inherited)
    property record is identical.

The feature set is therefore whatever the template itself overrode -- data, not a
decision. Clusters are ranked by how many paragraphs carry them, which is the
only ordering that matters when a human or agent has to name them.

Usage:
    promote_roles.py <template.docx> [--apply <reference.docx>] [--min-count N]
                                     [--json] [--max-roles N]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict

# Keys that identify an element rather than describe its look.
IDENTITY = {
    "paraId", "style", "styleId", "styleName", "id", "name", "relId",
    "numId", "numInherited", "numLevel", "numFmt", "start", "listStyle",
    "width", "height", "wrap", "noproof",
}

# `markRPr.*` describes the formatting of the paragraph MARK (the pilcrow), not
# of any text the reader sees, so it is excluded on the same grounds as identity
# keys: it cannot be a typographic role. Everything that does affect rendering --
# including pagination properties such as widowControl -- is kept.
NON_VISUAL = ("markRPr.",)

PARA_OF = re.compile(r"^(/body/p\[[^\]]*\])")


def query(path: str, selector: str) -> list[dict]:
    out = subprocess.run(
        ["officecli", "query", path, selector, "--json"],
        capture_output=True, text=True,
    ).stdout
    try:
        return json.loads(out)["data"]["results"]
    except Exception:
        return []


def direct(fmt: dict) -> dict:
    """Only the properties this element sets itself.

    officecli emits `effective.<p>` + `effective.<p>.src` for an inherited value
    and the bare `<p>` for a directly-set one, so "no effective.*, not identity"
    is exactly the set of local overrides.
    """
    return {
        k: v for k, v in fmt.items()
        if not k.startswith("effective.") and k not in IDENTITY
        and not k.startswith(NON_VISUAL)
    }


def collect(tpl: str) -> tuple[dict[str, dict], dict[str, str]]:
    """paragraph path -> merged direct record, and paragraph path -> sample text."""
    records: dict[str, dict] = {}
    styles: dict[str, str] = {}
    for p in query(tpl, "paragraph"):
        path = p.get("path", "")
        if not PARA_OF.match(path) or path.count("/") != 2:
            continue
        records[path] = dict(direct(p.get("format", {})))
        styles[path] = p.get("format", {}).get("style") or "Normal"

    # Fold in the run-level overrides: the dominant direct record among the
    # paragraph's runs. Front-matter roles (16pt bold title, 8.5pt affiliation)
    # live here, not on the paragraph.
    per_para: dict[str, Counter] = defaultdict(Counter)
    for r in query(tpl, "run"):
        m = PARA_OF.match(r.get("path", ""))
        if not m or m.group(1) not in records:
            continue
        d = direct(r.get("format", {}))
        per_para[m.group(1)][tuple(sorted(d.items()))] += 1
    for path, c in per_para.items():
        if c:
            records[path].update(dict(c.most_common(1)[0][0]))
    return records, styles


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    tpl = sys.argv[1]
    apply_to = sys.argv[sys.argv.index("--apply") + 1] if "--apply" in sys.argv else None
    min_count = int(sys.argv[sys.argv.index("--min-count") + 1]) if "--min-count" in sys.argv else 1
    max_roles = int(sys.argv[sys.argv.index("--max-roles") + 1]) if "--max-roles" in sys.argv else 12
    as_json = "--json" in sys.argv

    records, styles = collect(tpl)
    if not records:
        print("no paragraphs read -- is officecli on PATH?")
        return 1

    texts = {}
    for p in query(tpl, "paragraph"):
        path = p.get("path", "")
        if path in records and path not in texts:
            texts[path] = (p.get("text") or "").strip()

    clusters: dict[tuple, list[str]] = defaultdict(list)
    for path, rec in records.items():
        if styles.get(path) not in (None, "", "Normal"):
            continue          # already reachable by a real style name
        if not rec:
            continue          # pure body text: BodyText/FirstParagraph covers it
        clusters[tuple(sorted(rec.items()))].append(path)

    ranked = [c for c in sorted(clusters.items(), key=lambda kv: -len(kv[1]))
              if len(c[1]) >= min_count][:max_roles]

    if as_json:
        print(json.dumps({
            "template": tpl,
            "direct_formatted_paragraphs": sum(len(v) for v in clusters.values()),
            "distinct_records": len(clusters),
            "roles": [
                {"id": f"TplRole{i}", "name": f"Tpl Role {i}",
                 "paragraphs": len(paths), "properties": dict(rec),
                 "example": texts.get(paths[0], "")[:60]}
                for i, (rec, paths) in enumerate(ranked, 1)
            ],
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"# Direct-formatted roles in {tpl}\n")
    total = sum(len(v) for v in clusters.values())
    covered = sum(len(paths) for _, paths in ranked)
    print(f"{total} paragraphs on `Normal` carry formatting no style name can hold, "
          f"in **{len(clusters)} distinct records**. The {len(ranked)} largest cover "
          f"{covered}/{total} of them ({100 * covered // max(total, 1)}%):\n")
    print("| # | paras | direct properties (measured, not selected) | example |")
    print("|---|---|---|---|")
    emitted = []
    for i, (rec, paths) in enumerate(ranked, 1):
        props = ", ".join(f"{k}={v}" for k, v in rec)
        ex = texts.get(paths[0], "")[:38].replace("|", "/")
        print(f"| {i} | {len(paths)} | `{props}` | {ex} |")
        emitted.append((f"TplRole{i}", f"Tpl Role {i}", dict(rec)))

    if apply_to:
        for sid, name, rec in emitted:
            subprocess.run(
                ["officecli", "add", apply_to, "/styles", "--type", "style",
                 "--prop", f"id={sid}", "--prop", f"name={name}",
                 "--prop", "type=paragraph", "--prop", "basedOn=Normal"],
                capture_output=True)
            props = [a for k, v in rec.items()
                     if k in {"size", "bold", "italic", "align", "indent",
                              "firstLineIndent", "hangingIndent", "rightIndent",
                              "spaceAfter", "lineSpacing"}
                     for a in ("--prop", f"{k}={v}")]
            if props:
                subprocess.run(["officecli", "set", apply_to, f"/styles/{sid}", *props],
                               capture_output=True)
        subprocess.run(["officecli", "save", apply_to], capture_output=True)
        print(f"\napplied {len(emitted)} role styles to {apply_to}")

    print("\nName these, then write them into `<template>.map.json` with a selector each.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
