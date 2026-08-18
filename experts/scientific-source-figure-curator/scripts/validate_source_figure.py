#!/usr/bin/env python3
"""Validate source-figure artifacts and rights metadata."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError as exc:
    raise SystemExit(
        "Pillow is required. Install in a project virtual environment: "
        "python -m pip install pillow"
    ) from exc


AUTO_PASS_RIGHTS = {
    "ALLOWED_REPRODUCE",
    "ALLOWED_ADAPT",
    "PERMISSION_DOCUMENTED",
}

PLACEHOLDERS = {
    "",
    "TODO",
    "TBD",
    "[REF]",
    "[CITATION]",
    "citation needed",
    "Nguồn: Internet",
    "Nguồn: Google",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def nested(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
    cur: Any = data
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


def add_issue(issues: list[str], condition: bool, message: str) -> None:
    if condition:
        issues.append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--min-width", type=int, default=1200)
    parser.add_argument("--require-mentioned-in-text", action="store_true")
    args = parser.parse_args()

    issues: list[str] = []
    manifest = load_json(args.manifest)
    root = args.root.resolve()

    figure_id = manifest.get("figure_id", "")
    source_key = manifest.get("source_reference_key", "")
    reuse_mode = nested(manifest, "reuse", "mode", default="")
    intended_use = nested(manifest, "reuse", "intended_use", default="")
    changes = nested(manifest, "reuse", "changes_made", default=[])
    derivative_license = nested(manifest, "reuse", "derivative_license", default="")
    rights_status = nested(manifest, "rights", "status", default="")
    license_name = nested(manifest, "rights", "license_name", default="")
    figure_credit_checked = nested(
        manifest, "rights", "figure_specific_credit_checked", default=False
    )
    third_party = nested(manifest, "rights", "third_party_exclusion", default=False)
    evidence_rel = nested(
        manifest, "rights", "permission_evidence_path", default="license_evidence.md"
    )
    final_rel = nested(manifest, "files", "final_figure", default="figure.png")
    original_number = nested(manifest, "original_figure", "number", default="")
    original_caption = nested(manifest, "original_figure", "caption", default="")
    caption_vi = manifest.get("caption_vi", "")
    attribution = manifest.get("attribution_note_vi", "")
    mentioned = bool(manifest.get("mentioned_in_text", False))

    add_issue(issues, figure_id in PLACEHOLDERS, "Missing figure_id.")
    add_issue(issues, source_key in PLACEHOLDERS, "Missing source_reference_key.")
    add_issue(
        issues,
        nested(manifest, "source", "title", default="") in PLACEHOLDERS,
        "Missing source title.",
    )
    add_issue(
        issues,
        not nested(manifest, "source", "authors", default=[]),
        "Missing source authors.",
    )
    add_issue(
        issues,
        not nested(manifest, "source", "year", default=0),
        "Missing source year.",
    )
    add_issue(
        issues,
        not (
            nested(manifest, "source", "doi", default="")
            or nested(manifest, "source", "url", default="")
        ),
        "Missing DOI or source URL.",
    )
    add_issue(issues, original_number in PLACEHOLDERS, "Missing original figure number.")
    add_issue(issues, original_caption in PLACEHOLDERS, "Missing original caption.")
    add_issue(
        issues,
        reuse_mode not in {"reproduced", "adapted"},
        "reuse.mode must be reproduced or adapted.",
    )
    add_issue(
        issues,
        rights_status not in AUTO_PASS_RIGHTS,
        f"Rights status is not auto-pass: {rights_status!r}.",
    )
    add_issue(issues, not figure_credit_checked, "Figure-specific credit was not checked.")
    add_issue(issues, third_party, "Figure is marked as third-party/excluded.")
    add_issue(issues, license_name in PLACEHOLDERS, "Missing license or permission label.")
    add_issue(issues, caption_vi in PLACEHOLDERS, "Missing Vietnamese caption.")
    add_issue(issues, attribution in PLACEHOLDERS, "Missing attribution note.")
    add_issue(
        issues,
        source_key.lower() not in attribution.lower()
        and nested(manifest, "source", "title", default="").lower()
        not in attribution.lower(),
        "Attribution note does not identify the source title/key.",
    )

    evidence = root / evidence_rel
    final_image = root / final_rel
    add_issue(issues, not evidence.is_file(), f"License evidence not found: {evidence}")
    add_issue(issues, not final_image.is_file(), f"Final figure not found: {final_image}")

    upper_license = license_name.upper()
    if reuse_mode == "adapted":
        add_issue(
            issues,
            rights_status == "ALLOWED_REPRODUCE",
            "Adaptation cannot use ALLOWED_REPRODUCE rights.",
        )
        add_issue(issues, not changes, "Adaptation must list changes_made.")
        add_issue(
            issues,
            "-ND" in upper_license or "NO DERIVATIVES" in upper_license,
            "No-Derivatives license cannot be adapted.",
        )
        if "-SA" in upper_license or "SHAREALIKE" in upper_license:
            add_issue(
                issues,
                derivative_license in PLACEHOLDERS,
                "ShareAlike adaptation requires derivative_license.",
            )
    else:
        add_issue(
            issues,
            bool(changes),
            "Reproduced figure should not list substantive changes.",
        )

    if "-NC" in upper_license or "NONCOMMERCIAL" in upper_license:
        add_issue(
            issues,
            intended_use != "noncommercial-academic",
            "NonCommercial license requires intended_use=noncommercial-academic.",
        )

    if args.require_mentioned_in_text:
        add_issue(issues, not mentioned, "Figure is not marked as mentioned in text.")

    width = height = 0
    if final_image.is_file():
        try:
            with Image.open(final_image) as img:
                width, height = img.size
            add_issue(
                issues,
                width < args.min_width,
                f"Image width {width}px is below minimum {args.min_width}px.",
            )
        except Exception as exc:
            issues.append(f"Cannot inspect final image: {exc}")

    placeholder_hits = []
    for field_name, value in {
        "figure_id": figure_id,
        "source_reference_key": source_key,
        "caption_vi": caption_vi,
        "attribution_note_vi": attribution,
        "license_name": license_name,
    }.items():
        lowered = str(value).lower()
        for token in ("todo", "tbd", "[ref]", "[citation]", "citation needed"):
            if token in lowered:
                placeholder_hits.append(f"{field_name}:{token}")

    if placeholder_hits:
        issues.append("Placeholder tokens found: " + ", ".join(placeholder_hits))

    result = {
        "figure_id": figure_id,
        "status": "PASS" if not issues else "FAIL",
        "rights_status": rights_status,
        "reuse_mode": reuse_mode,
        "license_name": license_name,
        "figure_specific_credit_checked": figure_credit_checked,
        "final_image": str(final_image),
        "image_width_px": width,
        "image_height_px": height,
        "license_evidence": str(evidence),
        "issues": issues,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not issues else 2


if __name__ == "__main__":
    raise SystemExit(main())
