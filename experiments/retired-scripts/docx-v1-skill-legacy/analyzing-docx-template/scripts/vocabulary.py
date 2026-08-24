#!/usr/bin/env python3
"""Step 1b: which of the styles a build may land on has the template already poisoned?

A "poisoned" style is one whose own definition names a font the template never uses
anywhere. Any content the build puts on that style silently picks the font up. The legal
font set is the template's OWN usage -- measured, not a whitelist anyone chose.

    vocabulary.py --tpl template.docx --evidence template.evidence
                  [--candidates file] [--default-style-map file]

Reads  `<evidence>/styles.tsv` (step 1) and, if given, a candidate style-name list.
Writes nothing; prints the audit table. Step 7 pastes that table into the contract
verbatim and refuses to generate a contract without it.

Candidate set, largest first, all optional and all measured rather than typed:
  * the names in `--candidates` (pandoc's own reference-doc vocabulary, if supplied)
  * every name in the build skill's `default-style-map.json`
  * every style the template defines that the body actually uses
The union is filtered down to what the template really defines, so a name that is only a
guess costs nothing.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def cli(*args: str) -> str:
    return subprocess.run(["officecli", *args], capture_output=True, text=True).stdout


def theme_fonts(tpl: Path) -> dict[str, str]:
    """A theme reference IS a font, one indirection away.

    Measured 2026-08-08: `TOC Heading` declares no literal font at all -- only
    `font.asciiTheme=majorHAnsi` -- and that template's theme resolves majorHAnsi to
    Cambria, which the template never uses. Skip this and the leak is invisible in every
    `font.*` slot you can see.

    NOTE the lazy quantifier throughout: `officecli raw` prints the whole part on one line,
    and a greedy `.*` here once swallowed 17 whole <w:style> elements.
    """
    raw = cli("raw", str(tpl), "/theme")
    resolved: dict[str, str] = {}
    for kind, tag in (("major", "majorFont"), ("minor", "minorFont")):
        block = re.search(r"<a:%s>(.*?)</a:%s>" % (tag, tag), raw, re.S)
        if not block:
            continue
        for element, key in (("latin", "HAnsi"), ("ea", "EastAsia"), ("cs", "Bidi")):
            face = re.search(r'<a:%s typeface="([^"]*)"' % element, block.group(1))
            if face and face.group(1):
                resolved[kind + key] = face.group(1)
    return resolved


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tpl", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--candidates", type=Path)
    parser.add_argument("--default-style-map", type=Path)
    args = parser.parse_args()

    styles_tsv = args.evidence / "styles.tsv"
    if not styles_tsv.is_file():
        print("STOP: %s does not exist -- run `survey.py --tpl <template.docx>` first; it\n       performs step 1 (SURVEY) and writes this file." % styles_tsv,
              file=sys.stderr)
        return 2

    stats = cli("view", str(args.tpl), "stats")
    block = re.search(r"Font Usage:(.*?)(\n\n|\Z)", stats, re.S)
    # `^ {2}` and NOT `^\s{2}`: the block starts with a newline, and with re.M the `^` also
    # matches at position 0 -- so `\s{2}` eats "\n" plus one space and the FIRST font comes
    # back as " Times New Roman", with a leading space that can never match a declared font
    # string. Measured 2026-08-11: that made the template's own most-used font unmatchable
    # and reported three styles POISONED for declaring it. The same hazard bit the ledger
    # rebuilder; it is a trap of porting a line-oriented `grep` to a multiline Python regex.
    fonts = {f.strip() for f in
             re.findall(r"^ {2}(.+?):\s+\d+$", block.group(1), re.M)} if block else set()
    fonts.discard("")
    if not fonts:
        print("STOP: the template reports no font usage at all, so there is no legal set to "
              "audit against. Check that %s is a real .docx." % args.tpl, file=sys.stderr)
        return 2

    theme = theme_fonts(args.tpl)
    paths, names = {}, []
    for line in styles_tsv.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 3:
            paths[fields[2].strip('"')] = fields[0]
            names.append(fields[2].strip('"'))

    candidates: list[str] = []
    if args.candidates and args.candidates.is_file():
        candidates += [l.strip() for l in
                       args.candidates.read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.default_style_map and args.default_style_map.is_file():
        data = json.loads(args.default_style_map.read_text(encoding="utf-8"))
        for key, value in data.items():
            if not key.startswith("_") and isinstance(value, list):
                candidates += value
    used = args.evidence / "used-styles.txt"
    if used.is_file():
        candidates += [l.strip() for l in used.read_text(encoding="utf-8").splitlines()
                       if l.strip()]

    # Only names the template really defines can be poisoned; the rest cost nothing.
    audited = [n for n in dict.fromkeys(candidates) if n in paths]

    print("legal font vocabulary, measured from the template: %s" % ", ".join(sorted(fonts)))
    print("%-24s %-9s %-40s %s" % ("style", "present?", "declared fonts", "verdict"))
    poisoned, unresolved = [], []
    for name in audited:
        slots, shown, bad = [], [], []
        for slot, value in re.findall(r"\bfont(?:\.(\w+))?=(\S+)", cli("get", str(args.tpl),
                                                                      paths[name])):
            if slot and slot.endswith("Theme"):
                resolved = theme.get(value)
                slots.append(("%s->%s" % (slot, resolved or "?"), resolved or None))
            else:
                slots.append((slot or "ascii", value))
        for slot, value in slots:
            # A theme slot already reads `asciiTheme->Cambria`; appending `=Cambria` to that
            # says the same thing twice and eats the column's 40 characters.
            shown.append(slot if "->" in slot and value else
                         "%s=%s" % (slot, value or "UNRESOLVED"))
            if value is None:
                unresolved.append("%s %s" % (name, slot))
            elif value not in fonts:
                bad.append("%s=%s" % (slot, value))
        if bad:
            poisoned.append((name, bad))
        print("%-24s %-9s %-40s %s" % (name[:24], "yes", " ".join(shown)[:40] or "-",
                                       ("POISONED " + " ".join(bad)) if bad else "clean"))

    print()
    print("POISONED: %d style(s)%s" % (len(poisoned), "".join(
        "\n  %s [%s] -- any content the build puts on this style picks the font up, and the "
        "delivery gate will reject it as a font outside the template's vocabulary"
        % (name, " ".join(slots)) for name, slots in poisoned)))
    if unresolved:
        print("THEME-UNRESOLVED: %s\n  the theme part declares no typeface for these slots; "
              "Word falls back at render time and this audit cannot see where."
              % ", ".join(unresolved))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
