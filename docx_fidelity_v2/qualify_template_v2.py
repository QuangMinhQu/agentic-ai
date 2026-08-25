#!/usr/bin/env python3
"""Compare an original template with a V2 self-reconstruction and issue qualification."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import load_json, normalize_color, officecli_json, sha256, write_json
from verify_fidelity_v2 import package_readback

# The delivery-critical property scope of docx_fidelity_v2/docs/STRICT_FIDELITY_SPEC.md. Qualification compares these
# and nothing outside them; everything else is reported as an explicit divergence census rather
# than silently dropped or turned into a gate that no writer could ever pass.
CRITICAL_KEYS = {
    "style", "align", "spaceBefore", "spaceAfter", "spaceBeforeAuto", "spaceAfterAuto",
    "lineSpacing", "lineRule", "firstLineIndent", "indent", "leftIndent", "rightIndent",
    "hangingIndent", "keepNext", "keepLines", "pageBreakBefore", "numId", "numLevel",
    "outlineLvl", "bold", "italic", "underline", "strike", "dstrike", "caps", "smallcaps",
    "smallCaps", "color", "highlight", "size", "size.cs", "bold.cs", "italic.cs",
    "font", "font.latin", "font.ea", "font.cs", "shading", "shading.val", "shading.fill",
    "shading.color", "fill", "shd", "width", "colWidths", "layout", "valign", "cols", "rows",
    "breakType", "instruction", "fieldType", "formula", "levels", "hyperlinks", "alt"
}
INLINE_TYPES = {"run", "hyperlink", "break", "bookmark", "bookmarkEnd", "picture", "equation",
                "fieldChar", "instrText", "field", "tab"}
CRITICAL_PREFIXES = ("effective.", "border.", "padding.")
# Word revision ids, proofing language, paragraph-mark run properties and OfficeCLI's own
# provenance keys. None of them changes what a reader sees.
NON_VISUAL_SUFFIXES = (".src", ".xml", ".space")
NON_VISUAL_KEYS = {"paraId", "textId", "styleId", "styleName", "_spanOpen", "id"}
NON_VISUAL_PREFIXES = ("markRPr.", "lang", "rsid", "_")


def is_critical(key: str) -> bool:
    if key.endswith(NON_VISUAL_SUFFIXES) or key in NON_VISUAL_KEYS \
            or key.startswith(NON_VISUAL_PREFIXES):
        return False
    return key in CRITICAL_KEYS or key.startswith(CRITICAL_PREFIXES)


def canonical(value: Any) -> Any:
    value = normalize_color(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        low = value.casefold()
        if low in {"true", "false"}:
            return low
        if low in {"justify", "both"}:
            return "justify"
        return value
    if isinstance(value, (int, float)):
        return str(value)
    return value


def critical_format(value: dict) -> dict:
    # An absent property and one written as the empty string are the same document.
    result = {key: canonical(item) for key, item in value.items()
              if is_critical(key) and item not in (None, "")}
    # Alt text survives Markdown only with its whitespace collapsed; a screen reader hears
    # the same sentence either way.
    if isinstance(result.get("alt"), str):
        result["alt"] = " ".join(result["alt"].split())
    # An unstated paragraph style is Normal; stating it explicitly is the same document.
    result.setdefault("style", "Normal")
    return result


def divergences(original: Any, rebuilt: Any, found: dict[str, dict]) -> None:
    """Census of what differs outside the critical scope, so it is visible and not silent."""
    if isinstance(original, dict) and isinstance(rebuilt, dict):
        if isinstance(original.get("format"), dict) or isinstance(rebuilt.get("format"), dict):
            left = original.get("format") or {}
            right = rebuilt.get("format") or {}
            for key in set(left) | set(right):
                if is_critical(key) or key.endswith(NON_VISUAL_SUFFIXES) \
                        or key in NON_VISUAL_KEYS or key.startswith(NON_VISUAL_PREFIXES):
                    continue
                if canonical(left.get(key)) != canonical(right.get(key)):
                    entry = found.setdefault(key, {"count": 0, "sample": None})
                    entry["count"] += 1
                    if entry["sample"] is None:
                        entry["sample"] = {"original": left.get(key), "rebuilt": right.get(key)}
        for left_child, right_child in zip(original.get("children") or [],
                                           rebuilt.get("children") or []):
            divergences(left_child, right_child, found)
    elif isinstance(original, list) and isinstance(rebuilt, list):
        for left_child, right_child in zip(original, rebuilt):
            divergences(left_child, right_child, found)


def inline_signature(children: list) -> dict:
    """Compare which character carries which formatting, not how Word split its runs.

    A writer that emits one run where the source had three produces the same document; a
    writer that drops caps on the second of those runs does not. Run-length encoding over
    characters separates the two.
    """
    characters: list[tuple[str, dict]] = []
    marks: list[dict] = []
    for child in children:
        kind = child.get("type")
        fmt = child.get("format") or {}
        if kind in {"run", "hyperlink"}:
            characters.extend((character, critical_format(fmt))
                              for character in (child.get("text") or ""))
        elif kind == "bookmark":
            marks.append({"type": kind, "name": fmt.get("name")})
        elif kind == "bookmarkEnd":
            # Where a bookmark closes has no visual effect and no effect on PAGEREF, which
            # resolves to the start. The set of bookmark names is gated separately.
            continue
        elif kind in {"instrText", "field"}:
            marks.append({"type": kind, "instruction": (fmt.get("instruction") or "").strip()})
        elif kind == "fieldChar":
            marks.append({"type": kind, "fieldCharType": fmt.get("fieldCharType")})
        elif kind == "break":
            marks.append({"type": kind, "breakType": fmt.get("breakType", "textWrapping")})
        elif kind == "picture":
            # A picture's `text` is the Word object name, not content.
            marks.append({"type": kind, "format": critical_format(fmt)})
        else:
            marks.append({"type": kind, "format": critical_format(fmt),
                          "text": (child.get("text") or "").rstrip()})
    runs: list[list] = []
    for character, fmt in characters:
        if runs and runs[-1][0] == fmt:
            runs[-1][1] += 1
        else:
            runs.append([fmt, 1])
    # Markdown cannot carry a trailing space on a paragraph, and a trailing space changes
    # nothing a reader sees, so both sides are compared without it.
    text = "".join(character for character, _ in characters).rstrip()
    while runs and sum(count for _, count in runs) > len(text):
        runs[-1][1] -= 1
        if runs[-1][1] <= 0:
            runs.pop()
    return {"text": text, "runs": runs, "marks": marks}


def fingerprint(node: Any) -> Any:
    if isinstance(node, dict):
        children = node.get("children")
        # A picture's `text` is the Word object name ("Picture 1"), not content.
        drop = {"path", "preview", "childCount", "children"}
        if node.get("type") == "picture":
            drop.add("text")
        result = {
            key: (critical_format(value) if key == "format" and isinstance(value, dict)
                  else value.rstrip() if key == "text" and isinstance(value, str)
                  else fingerprint(value))
            for key, value in node.items() if key not in drop
        }
        if isinstance(children, list) and children:
            if all(child.get("type") in INLINE_TYPES for child in children):
                result["inline"] = inline_signature(children)
            else:
                result["children"] = [fingerprint(child) for child in children]
        return result
    if isinstance(node, list):
        return [fingerprint(item) for item in node]
    return node


def bookmark_names(paragraphs: list) -> list[str]:
    names: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("type") == "bookmark":
                names.append((node.get("format") or {}).get("name"))
            for child in node.get("children") or []:
                walk(child)

    for paragraph in paragraphs:
        walk(paragraph)
    return sorted(name for name in names if name)


def first_difference(original: Any, rebuilt: Any, trail: str = "") -> str | None:
    if isinstance(original, dict) and isinstance(rebuilt, dict):
        for key in sorted(set(original) | set(rebuilt)):
            found = first_difference(original.get(key), rebuilt.get(key), f"{trail}.{key}")
            if found:
                return found
        return None
    if isinstance(original, list) and isinstance(rebuilt, list):
        if len(original) != len(rebuilt):
            return f"{trail}: length {len(original)} vs {len(rebuilt)}"
        for index, (left, right) in enumerate(zip(original, rebuilt)):
            found = first_difference(left, right, f"{trail}[{index}]")
            if found:
                return found
        return None
    return None if original == rebuilt else f"{trail}: {original!r} vs {rebuilt!r}"


def query(docx: Path, selector: str) -> list:
    data = officecli_json("query", str(docx), selector, timeout=900)
    return data.get("results", [])


def qualify(template: Path, reconstruction: Path, fidelity_report: Path,
            original_screenshot: Path | None, reconstruction_screenshot: Path | None,
            visual_review: str) -> dict:
    gates = []
    census: dict[str, dict] = {}

    def add(name: str, ok: bool, evidence=None) -> None:
        gates.append({"name": name, "status": "PASS" if ok else "FAIL", "evidence": evidence})

    report = load_json(fidelity_report)
    add("reconstruction fidelity report passes", report.get("verdict") == "PASS", report.get("verdict"))
    for selector in ("paragraph", "table", "cell", "equation", "picture", "field", "toc"):
        original, rebuilt = query(template, selector), query(reconstruction, selector)
        add(f"{selector} count", len(original) == len(rebuilt),
            {"original": len(original), "rebuilt": len(rebuilt)})
        left, right = fingerprint(original), fingerprint(rebuilt)
        add(f"{selector} content and delivery-critical formatting", left == right,
            first_difference(left, right, selector))
        divergences(original, rebuilt, census)
    original_marks = bookmark_names(query(template, "paragraph"))
    rebuilt_marks = bookmark_names(query(reconstruction, "paragraph"))
    add("bookmark names", original_marks == rebuilt_marks,
        {"missing": sorted(set(original_marks) - set(rebuilt_marks))[:8],
         "unexpected": sorted(set(rebuilt_marks) - set(original_marks))[:8],
         "original": len(original_marks), "rebuilt": len(rebuilt_marks)})
    original_package, rebuilt_package = package_readback(template), package_readback(reconstruction)
    add("section placement and geometry",
        original_package["sectionCount"] == rebuilt_package["sectionCount"]
        and original_package["geometry"] == rebuilt_package["geometry"],
        {"original": original_package["geometry"], "rebuilt": rebuilt_package["geometry"]})
    visual_generated = bool(original_screenshot and reconstruction_screenshot
                            and original_screenshot.is_file() and reconstruction_screenshot.is_file())
    add("both visual renders generated", visual_generated)
    add("visual comparison accepted", visual_review == "accepted" and visual_generated,
        visual_review)
    qualified = all(item["status"] == "PASS" for item in gates)
    return {
        "schema": "template-qualification-v1", "qualified": qualified,
        "status": "PASS" if qualified else "REJECT",
        "qualifiedAt": datetime.now(timezone.utc).isoformat() if qualified else None,
        "template": {"path": str(template.resolve()), "sha256": sha256(template)},
        "reconstruction": {"path": str(reconstruction.resolve()), "sha256": sha256(reconstruction)},
        "visual": {"original": str(original_screenshot.resolve()) if original_screenshot else None,
                   "reconstruction": str(reconstruction_screenshot.resolve()) if reconstruction_screenshot else None,
                   "review": visual_review},
        "comparisonScope": {
            "criticalKeys": sorted(CRITICAL_KEYS),
            "criticalPrefixes": list(CRITICAL_PREFIXES),
            "excluded": "Word revision ids, proofing language, paragraph-mark run properties, "
                        "OfficeCLI provenance keys, border space, a picture's Word object "
                        "name, and a paragraph's trailing space, none of which changes what "
                        "a reader sees",
            "runSplitting": "compared per character, so a writer that merges runs is not "
                            "penalised and one that drops a property on part of a line is",
            "bookmarkSpans": "bookmark start names are gated in full; where a bookmark closes "
                             "is not compared, because V2 writes point bookmarks and PAGEREF "
                             "resolves to the start"
        },
        "nonCriticalDivergences": dict(sorted(census.items(),
                                              key=lambda item: -item[1]["count"])),
        "gates": gates
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--reconstruction", required=True, type=Path)
    parser.add_argument("--fidelity-report", required=True, type=Path)
    parser.add_argument("--original-screenshot", type=Path)
    parser.add_argument("--reconstruction-screenshot", type=Path)
    parser.add_argument("--visual-review", choices=("unreviewed", "accepted", "rejected"),
                        default="unreviewed")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = qualify(args.template, args.reconstruction, args.fidelity_report,
                     args.original_screenshot, args.reconstruction_screenshot, args.visual_review)
    write_json(args.out, result)
    print(f"QUALIFICATION {result['status']}: qualified={result['qualified']} -> {args.out}")
    for item in result["gates"]:
        if item["status"] != "PASS":
            print(f"  FAIL {item['name']}: {item.get('evidence')}")
    return 0 if result["qualified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
