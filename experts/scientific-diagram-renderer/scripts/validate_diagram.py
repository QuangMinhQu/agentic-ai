#!/usr/bin/env python3
"""Kiểm tra cấu trúc artifact của scientific-diagram-renderer.

Không thay thế kiểm tra trực quan. Script chỉ xác minh:
- manifest/source/output tồn tại;
- PNG hợp lệ và có kích thước đủ lớn;
- SVG có viewBox;
- node ID và cạnh trong manifest xuất hiện trong source;
- caption/source note không rỗng;
- không còn placeholder phổ biến.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
from pathlib import Path
from typing import Any


PLACEHOLDERS = (
    "TODO",
    "[REF]",
    "[CITATION]",
    "citation needed",
    "<placeholder>",
    "TBD",
)


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Không phải PNG hợp lệ: {path}")
    width, height = struct.unpack(">II", data[16:24])
    return int(width), int(height)


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Manifest phải là JSON object.")
    return value


def normalize_edge(edge: dict[str, Any]) -> tuple[str, str]:
    return str(edge.get("from", "")).strip(), str(edge.get("to", "")).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--svg", required=True)
    parser.add_argument("--png", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--min-long-side", type=int, default=1600)
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    source_path = Path(args.source)
    svg_path = Path(args.svg)
    png_path = Path(args.png)
    output_path = Path(args.output)

    issues: list[str] = []

    for path in (manifest_path, source_path, svg_path, png_path):
        if not path.exists():
            issues.append(f"Thiếu file: {path}")

    if issues:
        report = {"status": "FAIL", "issues": issues}
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return 1

    manifest = load_json(manifest_path)
    source_text = source_path.read_text(encoding="utf-8", errors="replace")
    svg_text = svg_path.read_text(encoding="utf-8", errors="replace")

    try:
        width, height = png_size(png_path)
    except ValueError as exc:
        issues.append(str(exc))
        width, height = 0, 0

    if max(width, height) < args.min_long_side:
        issues.append(
            f"PNG quá nhỏ: {width}x{height}; yêu cầu cạnh dài >= {args.min_long_side}px."
        )

    if "viewBox" not in svg_text:
        issues.append("SVG không có viewBox.")

    node_ids = [str(x) for x in manifest.get("node_ids", [])]
    for node_id in node_ids:
        if node_id and not re.search(rf"\b{re.escape(node_id)}\b", source_text):
            issues.append(f"Không tìm thấy node ID trong source: {node_id}")

    edges = manifest.get("edges", [])
    for edge in edges:
        if not isinstance(edge, dict):
            issues.append(f"Edge không hợp lệ trong manifest: {edge!r}")
            continue
        src, dst = normalize_edge(edge)
        if not src or not dst:
            issues.append(f"Edge thiếu from/to: {edge!r}")
            continue
        if source_path.suffix.lower() == ".dot":
            pattern = rf"\b{re.escape(src)}(?:\s*:[a-z]+)?\s*->\s*{re.escape(dst)}(?:\s*:[a-z]+)?\b"
        else:
            pattern = rf"\b{re.escape(src)}\b\s*->\s*\b{re.escape(dst)}\b"
        if not re.search(pattern, source_text):
            issues.append(f"Không tìm thấy edge trong source: {src} -> {dst}")

    caption = str(manifest.get("caption", "")).strip()
    source_note = str(manifest.get("source_note", "")).strip()
    if not caption:
        issues.append("Thiếu caption trong manifest.")
    if not source_note:
        issues.append("Thiếu source_note trong manifest.")

    combined = "\n".join((source_text, caption, source_note))
    found_placeholders = [p for p in PLACEHOLDERS if p.lower() in combined.lower()]
    if found_placeholders:
        issues.append("Còn placeholder: " + ", ".join(found_placeholders))

    status = "PASS" if not issues else "FAIL"
    report = {
        "figure_id": manifest.get("figure_id"),
        "status": status,
        "engine": manifest.get("engine"),
        "rendered_svg": svg_path.exists(),
        "rendered_png": png_path.exists(),
        "png_width_px": width,
        "png_height_px": height,
        "manifest_node_count": len(node_ids),
        "manifest_edge_count": len(edges),
        "source_node_check": "PASS"
        if not any("node ID" in issue for issue in issues)
        else "FAIL",
        "source_edge_check": "PASS"
        if not any("edge" in issue.lower() for issue in issues)
        else "FAIL",
        "caption_present": bool(caption),
        "source_note_present": bool(source_note),
        "placeholder_check": "PASS"
        if not found_placeholders
        else "FAIL",
        "visual_review": manifest.get("visual_review", "UNAVAILABLE"),
        "issues": issues,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
