#!/usr/bin/env python3
"""Compare an original template with a V2 self-reconstruction and issue qualification."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import load_json, officecli_json, sha256, write_json
from verify_fidelity_v2 import package_readback


def scrub_format(value: dict) -> dict:
    return {key: item for key, item in value.items()
            if key != "paraId" and not key.endswith(".src") and not key.endswith(".xml")}


def fingerprint(node: Any) -> Any:
    if isinstance(node, dict):
        return {
            key: fingerprint(scrub_format(value) if key == "format" and isinstance(value, dict) else value)
            for key, value in node.items()
            if key not in {"path", "preview"}
        }
    if isinstance(node, list):
        return [fingerprint(item) for item in node]
    return node


def query(docx: Path, selector: str) -> list:
    data = officecli_json("query", str(docx), selector, timeout=900)
    return data.get("results", [])


def qualify(template: Path, reconstruction: Path, fidelity_report: Path,
            original_screenshot: Path | None, reconstruction_screenshot: Path | None,
            visual_review: str) -> dict:
    gates = []

    def add(name: str, ok: bool, evidence=None) -> None:
        gates.append({"name": name, "status": "PASS" if ok else "FAIL", "evidence": evidence})

    report = load_json(fidelity_report)
    add("reconstruction fidelity report passes", report.get("verdict") == "PASS", report.get("verdict"))
    for selector in ("paragraph", "table", "cell", "equation", "picture"):
        original, rebuilt = query(template, selector), query(reconstruction, selector)
        add(f"{selector} count", len(original) == len(rebuilt), {"original": len(original), "rebuilt": len(rebuilt)})
        add(f"{selector} content and full formatting fingerprint",
            fingerprint(original) == fingerprint(rebuilt), None)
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
