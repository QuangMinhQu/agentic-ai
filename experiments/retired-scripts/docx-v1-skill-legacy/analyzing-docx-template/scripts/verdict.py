#!/usr/bin/env python3
"""Step 2: compute whether a template's style definitions tell the truth.

A template can *have* styles whose definitions are fiction. That is a counting question, not
a judgement: for each style the body uses, how many of its own paragraphs locally override a
property that style declares, with a different value?

Three models -- including a frontier one -- produced three different answers when this was an
enum they chose from. It is derived now (invariants 10), and it is a file rather than a
pasted block because a block that must survive verbatim transcription does not (invariants 3).

    verdict.py --tpl template.docx --evidence template.evidence

Reads  `<evidence>/styles.tsv` (written by step 1).
Writes `<evidence>/measured.tsv`, `<evidence>/verdict.json`; prints the per-style report.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

# The verdict is upstream of every restyle decision, so its vocabulary cannot be the four
# properties that happened to expose the first bad template.  These are the paragraph/style
# properties that change what a heading looks like or paginates like and that officecli can
# read on both sides.  `compile_map.py` probes the writer before carrying any of them, so a
# newly measured property is either reproduced or named as WAIVED; it is never silently lost.
#
# `indent`/`numLevel` are the paragraph spellings; Style Get calls the same values
# `leftIndent`/`ilvl`.  Fonts are queried through the paragraph schema's combined Latin slot
# and normalised from the style's ascii+hAnsi slots below.
PROPS = (
    "lineRule", "align", "spaceBefore", "spaceAfter", "spaceBeforeAuto",
    "spaceAfterAuto", "lineSpacing", "contextualSpacing", "indent",
    "firstLineIndent", "rightIndent", "hangingIndent", "keepNext", "keepLines",
    "pageBreakBefore", "widowControl", "numId", "numLevel", "font.latin", "font.ea",
    "font.cs", "size", "size.cs", "bold", "bold.cs", "italic", "italic.cs", "color",
    "underline", "strike", "caps", "smallcaps",
)
EFFECTIVE = (
    "effective.size", "effective.bold", "effective.italic", "effective.color",
    "effective.font.ascii", "effective.font.hAnsi", "effective.font.eastAsia",
    "effective.font.cs",
)
FIELDS = ",".join(("style",) + PROPS + EFFECTIVE)

STYLE_ALIASES = {"indent": "leftIndent", "numLevel": "ilvl", "smallcaps": "smallCaps"}


def _items(text: str) -> dict[str, str]:
    """Parse officecli's one-line `get` format without splitting font names on spaces."""
    matches = list(re.finditer(r"(?:^|\s)([A-Za-z][A-Za-z0-9.]*)=", text))
    return {
        match.group(1): text[match.end():(matches[index + 1].start()
                                         if index + 1 < len(matches) else len(text))].strip()
        for index, match in enumerate(matches)
    }


def _declared(raw: str) -> dict[str, str]:
    """Canonical paragraph-property spelling -> value declared by a style."""
    found = _items(raw)
    out = {prop: found[STYLE_ALIASES.get(prop, prop)]
           for prop in PROPS if STYLE_ALIASES.get(prop, prop) in found}
    latin = found.get("font")
    if not latin and found.get("font.ascii") == found.get("font.hAnsi"):
        latin = found.get("font.ascii")
    if latin:
        out["font.latin"] = latin
    return out


def _same(left: object, right: object) -> bool:
    return str(left).strip().lower() == str(right).strip().lower()


def cli(*args: str) -> str:
    return subprocess.run(["officecli", *args], capture_output=True, text=True).stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tpl", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    args = parser.parse_args()

    styles_tsv = args.evidence / "styles.tsv"
    if not styles_tsv.is_file():
        print("STOP: %s does not exist -- run `survey.py --tpl <template.docx>` first; it\n       performs step 1 (SURVEY) and writes this file." % styles_tsv,
              file=sys.stderr)
        return 2

    measured = cli("query", str(args.tpl), "paragraph", "--compact", "--fields", FIELDS)
    (args.evidence / "measured.tsv").write_text(measured, encoding="utf-8")

    by_style: dict[str, list[dict]] = collections.defaultdict(list)
    normal_real = 0
    for line in measured.splitlines():
        fields = line.split("\t")
        if len(fields) < 4:
            continue
        name, text = fields[1].strip("[]"), fields[2].strip('"')
        props = {k: v for k, _, v in (x.partition("=") for x in fields[3:]) if v}
        if name == "Normal":
            # A paragraph on Normal carrying real body text is what makes a role map
            # necessary: it is content the template styles by direct formatting alone.
            if text and text != "(empty)" and "/tbl" not in fields[0]:
                normal_real += 1
        else:
            by_style[name].append(props)

    paths = {}
    for line in styles_tsv.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            paths[parts[2].strip('"')] = parts[0]

    # What the paragraphs on each style ACTUALLY carry, not just that they disagree.
    #
    # `contradicted` below records which definitions are fiction; this records what the truth
    # is, which is the only thing that can repair one. Measured 2026-08-16 on
    # style_format_template: `heading 1` declares 18pt and 9 of its 11 paragraphs set 13pt,
    # 9 set bold and 8 set justify -- so the delivered headings came out 38% larger than the
    # template's and lost bold across the hierarchy. `cluster.py` cannot supply this: it skips
    # every paragraph that is NOT on `Normal`, which is every heading.
    #
    # Only a value the MAJORITY of the style's own paragraphs agree on is recorded. A style
    # whose paragraphs disagree with each other has no single truth to restore, and guessing
    # one would be worse than leaving the declaration alone.
    overrides = {}
    for name, paragraphs in sorted(by_style.items()):
        found = {}
        for prop in PROPS:
            said = [p[prop] for p in paragraphs if p.get(prop)]
            if not said:
                continue
            value, count = collections.Counter(said).most_common(1)[0]
            if count * 2 > len(paragraphs):
                found[prop] = {"value": value, "n": count}
        if found:
            overrides[name] = {"paragraphs": len(paragraphs), "props": found}
    (args.evidence / "style-overrides.json").write_text(
        json.dumps(overrides, indent=2, ensure_ascii=False), encoding="utf-8")

    contradicted, any_font = [], []
    for name, paragraphs in sorted(by_style.items()):
        raw = cli("get", str(args.tpl), paths[name]) if name in paths else ""
        if re.search(r"\bfont(\.\w+)?=", raw):
            any_font.append(name)
        declared = _declared(raw)
        contra = ["%s=%s but %d/%d paragraphs say otherwise"
                  % (prop, want,
                     sum(1 for p in paragraphs if prop in p and not _same(p[prop], want)),
                     len(paragraphs))
                  for prop, want in declared.items()
                  if any(prop in p and not _same(p[prop], want) for p in paragraphs)]
        print("%-24s %-30s %s"
              % (name[:24],
                 " ".join("%s=%s" % kv for kv in declared.items())[:30] or "-",
                 "; ".join(contra) or "truthful"))
        if contra:
            contradicted.append(name)

    # The four labels are a 2x2, not a list to choose from. TRUTHFUL+ROLES is the state that
    # had no name and caught every model that met it: honest definitions AND a role still
    # living in direct formatting, so the map is not optional.
    truthful, required = not contradicted, normal_real > 0
    label = {(True, False): "STYLE-TRUTHFUL", (True, True): "TRUTHFUL+ROLES",
             (False, True): "DIRECT-FORMATTED", (False, False): "DEFINITIONS-LIE"}[
        (truthful, required)]
    (args.evidence / "verdict.json").write_text(json.dumps(
        {"definitions_truthful": truthful, "map_required": required, "label": label,
         "contradicted": contradicted, "normal_real_text": normal_real,
         "comparison_fields": list(PROPS),
         "font_silent": not any_font,
         "font_note": ("no used style declares a font; it falls through to docDefaults"
                       if not any_font else "declared by: " + ", ".join(any_font))},
        indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n%s   truthful=%s  map_required=%s (%d paragraphs on Normal carry real text)"
          % (label, truthful, required, normal_real))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
