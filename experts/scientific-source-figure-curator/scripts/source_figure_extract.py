#!/usr/bin/env python3
"""Inspect, render, crop, and extract images from scholarly PDFs.

This script uses PyMuPDF and does not perform OCR.
Pages are 1-indexed. Crop boxes use PDF points: x0,y0,x1,y1.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    import fitz  # PyMuPDF
except ImportError as exc:
    raise SystemExit(
        "PyMuPDF is required. Install in a project virtual environment: "
        "python -m pip install pymupdf"
    ) from exc


CAPTION_RE = re.compile(
    r"^\s*(Figure|Fig\.?|Hình)\s*([0-9]+(?:[.\-][0-9A-Za-z]+)?)\s*[:.\-]?\s*(.*)$",
    re.IGNORECASE,
)


def open_pdf(path: Path) -> fitz.Document:
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")
    doc = fitz.open(path)
    if doc.needs_pass:
        raise RuntimeError("The PDF is password protected.")
    return doc


def inspect_pdf(pdf: Path, out: Path | None) -> None:
    doc = open_pdf(pdf)
    result: dict[str, Any] = {
        "pdf": str(pdf.resolve()),
        "page_count": doc.page_count,
        "pages": [],
    }
    for index in range(doc.page_count):
        page = doc[index]
        text = page.get_text("text")
        captions = []
        for line in text.splitlines():
            match = CAPTION_RE.match(line)
            if match:
                captions.append(
                    {
                        "label": match.group(1),
                        "number": match.group(2),
                        "text": match.group(3).strip(),
                    }
                )
        images = []
        for image in page.get_images(full=True):
            xref = int(image[0])
            rects = [list(rect) for rect in page.get_image_rects(xref)]
            images.append(
                {
                    "xref": xref,
                    "width": int(image[2]),
                    "height": int(image[3]),
                    "bits": int(image[4]),
                    "colorspace": str(image[5]),
                    "rects": rects,
                }
            )
        result["pages"].append(
            {
                "page": index + 1,
                "width_pt": page.rect.width,
                "height_pt": page.rect.height,
                "captions": captions,
                "images": images,
            }
        )
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding="utf-8")
        print(out)
    else:
        print(payload)


def render_page(pdf: Path, page_no: int, dpi: int, out: Path) -> None:
    doc = open_pdf(pdf)
    if page_no < 1 or page_no > doc.page_count:
        raise ValueError(f"Page must be between 1 and {doc.page_count}.")
    page = doc[page_no - 1]
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(out)
    print(out)


def parse_bbox(value: str) -> fitz.Rect:
    parts = [float(v.strip()) for v in value.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("BBox must be x0,y0,x1,y1.")
    rect = fitz.Rect(*parts)
    if rect.is_empty or rect.is_infinite:
        raise argparse.ArgumentTypeError("BBox is invalid.")
    return rect


def crop_page(pdf: Path, page_no: int, bbox: fitz.Rect, dpi: int, out: Path) -> None:
    doc = open_pdf(pdf)
    if page_no < 1 or page_no > doc.page_count:
        raise ValueError(f"Page must be between 1 and {doc.page_count}.")
    page = doc[page_no - 1]
    if not page.rect.contains(bbox):
        raise ValueError(f"BBox {bbox} is outside page bounds {page.rect}.")
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=bbox, alpha=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(out)
    print(out)


def extract_image(pdf: Path, xref: int, out: Path | None, out_dir: Path | None) -> None:
    doc = open_pdf(pdf)
    image = doc.extract_image(xref)
    if not image:
        raise RuntimeError(f"No extractable image for xref {xref}.")
    ext = image.get("ext", "bin")
    if out is None:
        assert out_dir is not None
        out = out_dir / f"xref-{xref}.{ext}"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(image["image"])
    print(out)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect", help="List pages, caption-like lines, and image xrefs.")
    p_inspect.add_argument("pdf", type=Path)
    p_inspect.add_argument("--out", type=Path)

    p_render = sub.add_parser("render-page", help="Render one PDF page to PNG.")
    p_render.add_argument("pdf", type=Path)
    p_render.add_argument("--page", type=int, required=True)
    p_render.add_argument("--dpi", type=int, default=200)
    p_render.add_argument("--out", type=Path, required=True)

    p_crop = sub.add_parser("crop", help="Render a rectangular PDF region to PNG.")
    p_crop.add_argument("pdf", type=Path)
    p_crop.add_argument("--page", type=int, required=True)
    p_crop.add_argument("--bbox", type=parse_bbox, required=True)
    p_crop.add_argument("--dpi", type=int, default=300)
    p_crop.add_argument("--out", type=Path, required=True)

    p_extract = sub.add_parser("extract-image", help="Extract an image object by PDF xref.")
    p_extract.add_argument("pdf", type=Path)
    p_extract.add_argument("--xref", type=int, required=True)
    group = p_extract.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--out-dir", type=Path)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "inspect":
            inspect_pdf(args.pdf, args.out)
        elif args.command == "render-page":
            render_page(args.pdf, args.page, args.dpi, args.out)
        elif args.command == "crop":
            crop_page(args.pdf, args.page, args.bbox, args.dpi, args.out)
        elif args.command == "extract-image":
            extract_image(args.pdf, args.xref, args.out, args.out_dir)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
