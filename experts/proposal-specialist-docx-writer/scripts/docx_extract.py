#!/usr/bin/env python3
"""Extract readable text and structural/format metadata from a DOCX file."""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
W = "{%s}" % NS["w"]


def attr(element: ET.Element | None, name: str, default: str = "") -> str:
    return default if element is None else element.get(W + name, default)


def paragraph_text(paragraph: ET.Element) -> str:
    pieces: list[str] = []
    for node in paragraph.iter():
        if node.tag == W + "t":
            pieces.append(node.text or "")
        elif node.tag == W + "tab":
            pieces.append("\t")
        elif node.tag == W + "br":
            pieces.append("\n")
    return "".join(pieces).strip()


def paragraph_record(paragraph: ET.Element, index: int) -> dict:
    ppr = paragraph.find("w:pPr", NS)
    style = ""
    alignment = ""
    section_break = False
    if ppr is not None:
        style = attr(ppr.find("w:pStyle", NS), "val")
        alignment = attr(ppr.find("w:jc", NS), "val")
        section_break = ppr.find("w:sectPr", NS) is not None
    fields = " ".join(
        (node.text or "").strip()
        for node in paragraph.findall(".//w:instrText", NS)
        if (node.text or "").strip()
    )
    return {
        "index": index,
        "type": "paragraph",
        "text": paragraph_text(paragraph),
        "style": style,
        "alignment": alignment,
        "field": fields,
        "section_break": section_break,
        "page_break": any(attr(node, "type") == "page" for node in paragraph.findall(".//w:br", NS)),
        "drawing_count": len(paragraph.findall(".//w:drawing", NS)),
    }


def table_record(table: ET.Element, index: int) -> dict:
    rows: list[list[str]] = []
    for row in table.findall("w:tr", NS):
        cells: list[str] = []
        for cell in row.findall("w:tc", NS):
            texts = [paragraph_text(p) for p in cell.findall(".//w:p", NS)]
            cells.append("\n".join(text for text in texts if text))
        rows.append(cells)
    return {"index": index, "type": "table", "rows": rows}


def section_record(section: ET.Element, index: int) -> dict:
    size = section.find("w:pgSz", NS)
    margins = section.find("w:pgMar", NS)
    return {
        "index": index,
        "orientation": attr(size, "orient", "portrait"),
        "page_width_twips": int(attr(size, "w", "0") or 0),
        "page_height_twips": int(attr(size, "h", "0") or 0),
        "margins_twips": {
            key: int(attr(margins, key, "0") or 0)
            for key in ("top", "right", "bottom", "left", "header", "footer", "gutter")
        },
        "page_number_start": attr(section.find("w:pgNumType", NS), "start"),
        "different_first_page": section.find("w:titlePg", NS) is not None,
    }


def format_statistics(root: ET.Element) -> dict:
    styles: collections.Counter[str] = collections.Counter()
    alignments: collections.Counter[str] = collections.Counter()
    fonts: collections.Counter[str] = collections.Counter()
    sizes: collections.Counter[str] = collections.Counter()
    spacing: collections.Counter[str] = collections.Counter()
    indents: collections.Counter[str] = collections.Counter()

    for paragraph in root.findall(".//w:p", NS):
        ppr = paragraph.find("w:pPr", NS)
        if ppr is not None:
            style = attr(ppr.find("w:pStyle", NS), "val")
            if style:
                styles[style] += 1
            alignment = attr(ppr.find("w:jc", NS), "val")
            if alignment:
                alignments[alignment] += 1
            spacing_node = ppr.find("w:spacing", NS)
            if spacing_node is not None:
                value = ", ".join(
                    f"{key.rsplit('}', 1)[-1]}={val}" for key, val in sorted(spacing_node.attrib.items())
                )
                spacing[value] += 1
            indent_node = ppr.find("w:ind", NS)
            if indent_node is not None:
                value = ", ".join(
                    f"{key.rsplit('}', 1)[-1]}={val}" for key, val in sorted(indent_node.attrib.items())
                )
                indents[value] += 1
        for rpr in paragraph.findall(".//w:rPr", NS):
            font = rpr.find("w:rFonts", NS)
            if font is not None:
                names = sorted(set(font.attrib.values()))
                if names:
                    fonts[" / ".join(names)] += 1
            size = attr(rpr.find("w:sz", NS), "val")
            if size:
                sizes[size] += 1

    def common(counter: collections.Counter[str], limit: int = 15) -> list[dict]:
        return [{"value": value, "count": count} for value, count in counter.most_common(limit)]

    return {
        "paragraph_styles": common(styles),
        "alignments": common(alignments),
        "fonts": common(fonts),
        "font_sizes_half_points": common(sizes),
        "paragraph_spacing_twips": common(spacing),
        "paragraph_indents_twips": common(indents),
    }


def related_part_text(archive: zipfile.ZipFile, prefix: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for name in sorted(n for n in archive.namelist() if n.startswith(prefix) and n.endswith(".xml")):
        try:
            root = ET.fromstring(archive.read(name))
        except ET.ParseError:
            continue
        paragraphs = [paragraph_text(p) for p in root.findall(".//w:p", NS)]
        result[name] = " | ".join(text for text in paragraphs if text)
    return result


def extract(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.name.startswith("~$"):
        raise ValueError("Refusing to read a temporary Word lock file whose name starts with '~$'.")

    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"Corrupt ZIP member: {bad_member}")
        if "word/document.xml" not in archive.namelist():
            raise ValueError("The file is not a valid Word DOCX package: word/document.xml is missing.")
        root = ET.fromstring(archive.read("word/document.xml"))
        body = root.find("w:body", NS)
        if body is None:
            raise ValueError("The DOCX document body is missing.")

        blocks: list[dict] = []
        paragraph_index = 0
        table_index = 0

        def walk(container: ET.Element) -> None:
            nonlocal paragraph_index, table_index
            for child in container:
                if child.tag == W + "p":
                    blocks.append(paragraph_record(child, paragraph_index))
                    paragraph_index += 1
                elif child.tag == W + "tbl":
                    blocks.append(table_record(child, table_index))
                    table_index += 1
                else:
                    walk(child)

        walk(body)

        headings = [
            {"index": block["index"], "level": int(block["style"][-1]), "text": block["text"]}
            for block in blocks
            if block["type"] == "paragraph"
            and block["style"].startswith("Heading")
            and block["style"][-1:].isdigit()
            and block["text"]
        ]
        fields = [
            {"index": block["index"], "instruction": block["field"], "text": block["text"]}
            for block in blocks
            if block["type"] == "paragraph" and block["field"]
        ]
        sections = [
            section_record(section, index + 1)
            for index, section in enumerate(root.findall(".//w:sectPr", NS))
        ]

        all_text = "\n".join(
            block["text"] if block["type"] == "paragraph" else "\n".join(" ".join(row) for row in block["rows"])
            for block in blocks
        )
        word_count = len(re.findall(r"\b[\wÀ-ỹĐđ]+(?:[-'][\wÀ-ỹĐđ]+)*\b", all_text, flags=re.UNICODE))
        content_start = next(
            (
                index
                for index, block in enumerate(blocks)
                if block["type"] == "paragraph"
                and block["style"] == "Heading1"
                and block["text"].strip().upper() == "MỞ ĐẦU"
            ),
            0,
        )
        content_text = "\n".join(
            block["text"] if block["type"] == "paragraph" else "\n".join(" ".join(row) for row in block["rows"])
            for block in blocks[content_start:]
        )
        content_word_count = len(
            re.findall(r"\b[\wÀ-ỹĐđ]+(?:[-'][\wÀ-ỹĐđ]+)*\b", content_text, flags=re.UNICODE)
        )
        return {
            "source": str(path.resolve()),
            "paragraph_count": paragraph_index,
            "table_count": table_index,
            "section_count": len(sections),
            "image_count": len([name for name in archive.namelist() if name.startswith("word/media/")]),
            "word_count": word_count,
            "content_word_count": content_word_count,
            "headings": headings,
            "fields": fields,
            "sections": sections,
            "headers": related_part_text(archive, "word/header"),
            "footers": related_part_text(archive, "word/footer"),
            "format_statistics": format_statistics(root),
            "blocks": blocks,
        }


def text_output(data: dict) -> str:
    lines: list[str] = []
    for block in data["blocks"]:
        if block["type"] == "paragraph":
            text = block["text"]
            if not text and not block["page_break"] and not block["section_break"]:
                continue
            annotations = []
            if block["style"]:
                annotations.append(f"style={block['style']}")
            if block["page_break"]:
                annotations.append("page-break")
            if block["section_break"]:
                annotations.append("section-break")
            prefix = f"[P{block['index']:04d}]"
            if annotations:
                prefix += "[" + "; ".join(annotations) + "]"
            lines.append(f"{prefix} {text}".rstrip())
        else:
            lines.append(f"[TABLE {block['index'] + 1}]")
            for row in block["rows"]:
                escaped = [cell.replace("|", "\\|").replace("\n", " / ") for cell in row]
                lines.append("| " + " | ".join(escaped) + " |")
            lines.append(f"[/TABLE {block['index'] + 1}]")
    return "\n".join(lines) + "\n"


def report_output(data: dict) -> str:
    lines = [
        "# Báo cáo cấu trúc và định dạng DOCX",
        "",
        f"- Nguồn: `{data['source']}`",
        f"- Đoạn: {data['paragraph_count']}",
        f"- Bảng: {data['table_count']}",
        f"- Hình/media: {data['image_count']}",
        f"- Số từ trích xuất: {data['word_count']}",
        f"- Số từ từ MỞ ĐẦU đến hết: {data['content_word_count']}",
        f"- Section: {data['section_count']}",
        "",
        "## Section",
        "",
        "| # | Hướng | Kích thước (twips) | Lề trên/phải/dưới/trái (twips) | Trang bắt đầu | Trang đầu riêng |",
        "|---:|---|---|---|---|---|",
    ]
    for section in data["sections"]:
        margins = section["margins_twips"]
        lines.append(
            f"| {section['index']} | {section['orientation']} | "
            f"{section['page_width_twips']} x {section['page_height_twips']} | "
            f"{margins['top']}/{margins['right']}/{margins['bottom']}/{margins['left']} | "
            f"{section['page_number_start'] or '-'} | "
            f"{'có' if section['different_first_page'] else 'không'} |"
        )
    lines.extend(["", "## Heading", ""])
    for heading in data["headings"]:
        lines.append(f"- H{heading['level']} [P{heading['index']:04d}]: {heading['text']}")

    labels = {
        "paragraph_styles": "Paragraph styles (thống kê trực tiếp; renderer giữ nguyên `styles.xml`)",
        "alignments": "Căn lề",
        "fonts": "Font trực tiếp",
        "font_sizes_half_points": "Cỡ chữ trực tiếp (half-points)",
        "paragraph_spacing_twips": "Giãn đoạn trực tiếp (twips)",
        "paragraph_indents_twips": "Thụt lề trực tiếp (twips)",
    }
    for key, label in labels.items():
        lines.extend(["", f"## {label}", "", "| Giá trị | Số lần |", "|---|---:|"])
        for item in data["format_statistics"][key]:
            escaped_value = item["value"].replace("|", "\\|")
            lines.append(f"| {escaped_value} | {item['count']} |")

    lines.extend(["", "## Header/Footer", ""])
    for group in ("headers", "footers"):
        for name, text in data[group].items():
            lines.append(f"- `{name}`: {text or '(không có văn bản tĩnh)' }")
    lines.append("")
    return "\n".join(lines)


def write(path: Path | None, content: str) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--text", type=Path, help="Write body text in document order.")
    parser.add_argument("--json", type=Path, help="Write detailed structure as JSON.")
    parser.add_argument("--report", type=Path, help="Write a Markdown format report.")
    args = parser.parse_args()
    if not any((args.text, args.json, args.report)):
        parser.error("at least one of --text, --json, or --report is required")

    try:
        data = extract(args.docx)
        write(args.text, text_output(data))
        if args.json:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            args.json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write(args.report, report_output(data))
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    print(
        f"Extracted {data['paragraph_count']} paragraphs, {data['table_count']} tables, "
        f"{data['section_count']} sections, and {data['image_count']} media files."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
