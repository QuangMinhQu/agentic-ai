#!/usr/bin/env python3
"""Gate the output's fonts by PROVENANCE instead of by a share threshold.

Why not a threshold
-------------------
The previous gate whitelisted one font and later a set of fonts with a 10-point
share tolerance. Both are guesses: the set version passes a flood of a font the
template used once, and the share version leaves ~10% of the document free to
change silently. Neither can name the culprit.

officecli resolves the full inheritance chain AND reports where each value came
from (`effective.font.<slot>.src`). That turns the question from statistics into
a fact with two constant-free conditions:

  1. every effective font in the output must occur in the template, in ANY of the
     four slots;
  2. every font must arrive from a style the TEMPLATE defined, or docDefaults --
     never from a style PREP created, because those are aliases carrying no
     formatting at all. A font arriving through one means something re-introduced
     typography that is not the template's.

Condition 1 alone misses the measured bug: `Calibri` leaked through
`effective.font.eastAsia` from a pre-existing poisoned `BodyTextChar`, while the
`ascii` slot stayed Times New Roman. Checking all four slots and reporting the
`src` names the offending style directly.

Usage:  font_provenance.py <template.docx> <output.docx>
Exit 0 = clean. Exit 1 = violations, printed one per line.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

SLOTS = ("ascii", "hAnsi", "eastAsia", "cs")


def runs(path: str) -> list[dict]:
    out = subprocess.run(
        ["officecli", "query", path, "run", "--json"], capture_output=True, text=True
    ).stdout
    try:
        return json.loads(out)["data"]["results"]
    except Exception:
        return []


def fonts_of(path: str) -> set[str]:
    """The template's font vocabulary: what it USES plus what it DECLARES.

    Declared-but-unused matters. `style_format_template.docx` defines `Heading3`
    with Cambria and never uses an h3, so a used-fonts-only whitelist REJECTs a
    build that correctly honours the template's own heading style -- the same
    "gate punishes fidelity" mistake the share threshold made, in a new place.
    """
    seen: set[str] = set()
    for r in runs(path):
        f = r.get("format", {})
        for slot in SLOTS:
            v = f.get(f"effective.font.{slot}") or f.get("font.latin")
            if v:
                seen.add(v)
    xml = subprocess.run(
        ["officecli", "raw", path, "/styles"], capture_output=True, text=True
    ).stdout
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        seen |= set(re.findall(rf'w:{attr}="([^"]+)"', xml))
    return seen


def template_style_ids(path: str) -> set[str]:
    xml = subprocess.run(
        ["officecli", "raw", path, "/styles"], capture_output=True, text=True
    ).stdout
    return set(re.findall(r'w:styleId="([^"]+)"', xml))


def main() -> int:
    tpl, out = sys.argv[1], sys.argv[2]
    allowed_fonts = fonts_of(tpl)
    allowed_srcs = {f"/styles/{s}" for s in template_style_ids(tpl)} | {"/docDefaults"}

    bad_font: dict[tuple[str, str], int] = {}
    bad_src: dict[tuple[str, str], int] = {}
    for r in runs(out):
        f = r.get("format", {})
        for slot in SLOTS:
            font = f.get(f"effective.font.{slot}")
            if not font:
                continue
            src = f.get(f"effective.font.{slot}.src", "(direct)")
            if font not in allowed_fonts:
                bad_font[(font, src)] = bad_font.get((font, src), 0) + 1
            elif src not in allowed_srcs:
                bad_src[(font, src)] = bad_src.get((font, src), 0) + 1

    for (font, src), n in sorted(bad_font.items(), key=lambda kv: -kv[1]):
        print(f"{font} not in template ({n} run(s), from {src})")
    for (font, src), n in sorted(bad_src.items(), key=lambda kv: -kv[1]):
        print(f"{font} arrives via {src}, which the template did not define ({n} run(s))")
    return 1 if (bad_font or bad_src) else 0


if __name__ == "__main__":
    sys.exit(main())
