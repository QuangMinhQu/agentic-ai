#!/usr/bin/env python3
"""Render constrained Markdown into a DOCX while preserving a DOCX template package."""

from __future__ import annotations

import argparse
import copy
import io
import mimetypes
import posixpath
import re
import struct
import sys
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}
for prefix in ("w", "r", "wp", "a", "pic"):
    ET.register_namespace(prefix, NS[prefix])
ET.register_namespace("", NS["pr"])


def q(prefix: str, name: str) -> str:
    return "{%s}%s" % (NS[prefix], name)


W = "{%s}" % NS["w"]
SPECIAL_HEADINGS = {
    "MỞ ĐẦU",
    "KẾT LUẬN",
    "KIẾN NGHỊ",
    "TÀI LIỆU THAM KHẢO",
    "PHỤ LỤC",
}


def namespace_map(xml: bytes) -> dict[str, str]:
    namespaces: dict[str, str] = {}
    for _, value in ET.iterparse(io.BytesIO(xml), events=("start-ns",)):
        prefix, uri = value
        namespaces[prefix or ""] = uri
    return namespaces


def register_namespaces(xml: bytes) -> dict[str, str]:
    namespaces = namespace_map(xml)
    for prefix, uri in namespaces.items():
        if prefix and prefix != "xml":
            if re.fullmatch(r"ns\d+", prefix):
                raise ValueError(f"Unsupported reserved namespace prefix in template: {prefix}")
            ET.register_namespace(prefix, uri)
    return namespaces


def serialize_preserving_namespaces(root: ET.Element, original_xml: bytes) -> bytes:
    namespaces = register_namespaces(original_xml)
    serialized = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    qname_attributes = {"Ignorable", "ProcessContent", "PreserveElements", "PreserveAttributes"}
    required_prefixes: set[str] = set()
    for node in root.iter():
        for key, value in node.attrib.items():
            if key.rsplit("}", 1)[-1] not in qname_attributes:
                continue
            for token in value.split():
                required_prefixes.add(token.split(":", 1)[0])
    missing = []
    for prefix in sorted(required_prefixes):
        uri = namespaces.get(prefix)
        declaration = f"xmlns:{prefix}=".encode()
        if uri and declaration not in serialized:
            missing.append(f' xmlns:{prefix}="{uri}"')
    if missing:
        root_name = serialized.find(b"<w:")
        end = serialized.find(b">", root_name)
        serialized = serialized[:end] + "".join(missing).encode() + serialized[end:]
    return serialized


def parse_markdown(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    blocks: list[dict] = []
    paragraph: list[str] = []

    def flush() -> None:
        if paragraph:
            blocks.append({"type": "paragraph", "text": " ".join(part.strip() for part in paragraph)})
            paragraph.clear()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            flush()
            i += 1
            continue
        if stripped == "<!-- PAGE BREAK -->":
            flush()
            blocks.append({"type": "page_break"})
            i += 1
            continue
        heading = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if heading:
            flush()
            blocks.append({"type": "heading", "level": len(heading.group(1)), "text": heading.group(2).strip()})
            i += 1
            continue
        image = re.match(r"^!\[(.*?)\]\((.+?)\)\s*$", stripped)
        if image:
            flush()
            blocks.append({"type": "image", "caption": image.group(1).strip(), "path": image.group(2).strip()})
            i += 1
            continue
        table_caption = re.match(r"^(?:Bảng|BẢNG|Table)\s*:\s*(.+)$", stripped)
        if table_caption:
            flush()
            blocks.append({"type": "table_caption", "caption": table_caption.group(1).strip()})
            i += 1
            continue
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            flush()
            table_lines = [line, lines[i + 1]]
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                table_lines.append(lines[i])
                i += 1
            rows = [split_table_row(row) for number, row in enumerate(table_lines) if number != 1]
            blocks.append({"type": "table", "rows": rows})
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        numbered = re.match(r"^\s*(\d+)[.)]\s+(.+)$", line)
        if bullet or numbered:
            flush()
            if bullet:
                blocks.append({"type": "list", "marker": "•", "text": bullet.group(1).strip()})
            else:
                blocks.append({"type": "list", "marker": numbered.group(1) + ".", "text": numbered.group(2).strip()})
            i += 1
            continue
        paragraph.append(stripped)
        i += 1
    flush()
    return blocks


def split_table_row(line: str) -> list[str]:
    value = line.strip().strip("|")
    cells = re.split(r"(?<!\\)\|", value)
    return [cell.replace("\\|", "|").strip() for cell in cells]


def add_ppr(
    paragraph: ET.Element,
    style: str = "",
    alignment: str = "",
    no_number: bool = False,
    page_break_before: bool = False,
    keep_next: bool = False,
) -> ET.Element:
    ppr = ET.SubElement(paragraph, W + "pPr")
    if style:
        ET.SubElement(ppr, W + "pStyle", {W + "val": style})
    if keep_next:
        ET.SubElement(ppr, W + "keepNext")
    if no_number:
        numpr = ET.SubElement(ppr, W + "numPr")
        ET.SubElement(numpr, W + "ilvl", {W + "val": "0"})
        ET.SubElement(numpr, W + "numId", {W + "val": "0"})
    if alignment:
        ET.SubElement(ppr, W + "jc", {W + "val": alignment})
    if page_break_before:
        ET.SubElement(ppr, W + "pageBreakBefore")
    return ppr


def add_run(paragraph: ET.Element, text: str, bold: bool = False, italic: bool = False, code: bool = False) -> None:
    run = ET.SubElement(paragraph, W + "r")
    if bold or italic or code:
        rpr = ET.SubElement(run, W + "rPr")
        if bold:
            ET.SubElement(rpr, W + "b")
        if italic:
            ET.SubElement(rpr, W + "i")
        if code:
            ET.SubElement(
                rpr,
                W + "rFonts",
                {W + "ascii": "Courier New", W + "hAnsi": "Courier New", W + "eastAsia": "Courier New"},
            )
    node = ET.SubElement(run, W + "t")
    if text[:1].isspace() or text[-1:].isspace():
        node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    node.text = text


def add_inline(paragraph: ET.Element, text: str) -> None:
    token = re.compile(r"(\*\*.+?\*\*|(?<!\*)\*[^*]+?\*|`[^`]+?`)")
    position = 0
    for match in token.finditer(text):
        if match.start() > position:
            add_run(paragraph, text[position : match.start()])
        value = match.group(0)
        if value.startswith("**"):
            add_run(paragraph, value[2:-2], bold=True)
        elif value.startswith("*"):
            add_run(paragraph, value[1:-1], italic=True)
        else:
            add_run(paragraph, value[1:-1], code=True)
        position = match.end()
    if position < len(text):
        add_run(paragraph, text[position:])


def add_complex_field(paragraph: ET.Element, instruction: str, placeholder: str) -> None:
    begin = ET.SubElement(paragraph, W + "r")
    ET.SubElement(begin, W + "fldChar", {W + "fldCharType": "begin", W + "dirty": "true"})
    instruction_run = ET.SubElement(paragraph, W + "r")
    instruction_text = ET.SubElement(instruction_run, W + "instrText")
    instruction_text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instruction_text.text = " " + instruction + " "
    separate = ET.SubElement(paragraph, W + "r")
    ET.SubElement(separate, W + "fldChar", {W + "fldCharType": "separate"})
    add_run(paragraph, placeholder)
    end = ET.SubElement(paragraph, W + "r")
    ET.SubElement(end, W + "fldChar", {W + "fldCharType": "end"})


def title_paragraph(text: str) -> ET.Element:
    paragraph = ET.Element(W + "p")
    ppr = add_ppr(paragraph, alignment="center")
    rpr = ET.SubElement(ppr, W + "rPr")
    ET.SubElement(rpr, W + "b")
    add_run(paragraph, text, bold=True)
    return paragraph


def field_paragraph(instruction: str) -> ET.Element:
    paragraph = ET.Element(W + "p")
    add_complex_field(paragraph, instruction, "")
    return paragraph


def page_break_paragraph() -> ET.Element:
    paragraph = ET.Element(W + "p")
    run = ET.SubElement(paragraph, W + "r")
    ET.SubElement(run, W + "br", {W + "type": "page"})
    return paragraph


def section_break_paragraph(section: ET.Element) -> ET.Element:
    paragraph = ET.Element(W + "p")
    ppr = ET.SubElement(paragraph, W + "pPr")
    ppr.append(copy.deepcopy(section))
    return paragraph


def normalize_heading(text: str, level: int) -> str:
    value = text.strip()
    if level == 1:
        value = re.sub(r"^(?:CHƯƠNG|Chương)\s+[IVXLCDM\d]+\s*[.:\-]?\s*", "", value)
    else:
        value = re.sub(r"^\d+(?:\.\d+){1,3}\s*[.:\-]?\s*", "", value)
    return value.strip()


def xml_paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.findall(".//w:t", {"w": NS["w"]})).strip()


def xml_paragraph_style(paragraph: ET.Element) -> str:
    style = paragraph.find("w:pPr/w:pStyle", {"w": NS["w"]})
    return "" if style is None else style.get(W + "val", "")


def validate_supported_template_layout(body: ET.Element, section_count: int) -> None:
    children = list(body)
    first_text = next(
        (xml_paragraph_text(child).upper() for child in children if child.tag == W + "p" and xml_paragraph_text(child)),
        "",
    )
    if first_text != "MỤC LỤC":
        raise ValueError(
            "The automatic renderer requires MỤC LỤC to be the first non-empty body paragraph. "
            "This template has a cover or unsupported front matter and needs a template-specific renderer."
        )
    boundary_targets: list[tuple[str, str]] = []
    for index, child in enumerate(children):
        if child.tag != W + "p" or child.find("w:pPr/w:sectPr", {"w": NS["w"]}) is None:
            continue
        for following in children[index + 1 :]:
            if following.tag != W + "p":
                continue
            text = xml_paragraph_text(following)
            if text:
                boundary_targets.append((xml_paragraph_style(following), text.upper()))
                break
    if section_count >= 2 and (not boundary_targets or boundary_targets[0][1] != "MỞ ĐẦU"):
        raise ValueError("The first template section boundary must precede MỞ ĐẦU.")
    if section_count == 3:
        if len(boundary_targets) < 2:
            raise ValueError("The three-section template is missing the boundary before its first chapter.")
        style, text = boundary_targets[1]
        if style != "Heading1" or text in SPECIAL_HEADINGS:
            raise ValueError("The second template section boundary must precede the first numbered chapter.")


def heading_paragraph(text: str, level: int, page_break_before: bool = False) -> tuple[ET.Element, bool]:
    normalized = normalize_heading(text, level)
    special = level == 1 and normalized.upper() in SPECIAL_HEADINGS
    paragraph = ET.Element(W + "p")
    add_ppr(
        paragraph,
        style=f"Heading{level}",
        no_number=special,
        page_break_before=page_break_before,
    )
    add_inline(paragraph, normalized.upper() if level == 1 else normalized)
    return paragraph, special


def body_paragraph(text: str) -> ET.Element:
    paragraph = ET.Element(W + "p")
    add_inline(paragraph, text)
    return paragraph


def list_paragraph(marker: str, text: str) -> ET.Element:
    paragraph = ET.Element(W + "p")
    ppr = add_ppr(paragraph)
    ET.SubElement(ppr, W + "ind", {W + "left": "720", W + "hanging": "360", W + "firstLine": "0"})
    add_run(paragraph, marker + "\t")
    add_inline(paragraph, text)
    return paragraph


def table_element(rows: list[list[str]]) -> ET.Element:
    table = ET.Element(W + "tbl")
    tblpr = ET.SubElement(table, W + "tblPr")
    ET.SubElement(tblpr, W + "tblStyle", {W + "val": "TableGrid"})
    ET.SubElement(tblpr, W + "tblW", {W + "w": "0", W + "type": "auto"})
    ET.SubElement(tblpr, W + "tblLayout", {W + "type": "autofit"})
    column_count = max((len(row) for row in rows), default=1)
    for row_index, row in enumerate(rows):
        tr = ET.SubElement(table, W + "tr")
        for column_index in range(column_count):
            tc = ET.SubElement(tr, W + "tc")
            tcpr = ET.SubElement(tc, W + "tcPr")
            ET.SubElement(tcpr, W + "tcW", {W + "w": str(9000 // column_count), W + "type": "dxa"})
            paragraph = ET.SubElement(tc, W + "p")
            ppr = ET.SubElement(paragraph, W + "pPr")
            ET.SubElement(ppr, W + "ind", {W + "left": "0", W + "right": "0", W + "firstLine": "0"})
            if row_index == 0:
                ET.SubElement(ppr, W + "jc", {W + "val": "center"})
            add_inline(paragraph, row[column_index] if column_index < len(row) else "")
            if row_index == 0:
                for run in paragraph.findall(W + "r"):
                    rpr = run.find(W + "rPr")
                    if rpr is None:
                        rpr = ET.Element(W + "rPr")
                        run.insert(0, rpr)
                    ET.SubElement(rpr, W + "b")
    return table


def image_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        position = 2
        while position + 9 < len(data):
            if data[position] != 0xFF:
                position += 1
                continue
            marker = data[position + 1]
            if marker in range(0xC0, 0xC4):
                height, width = struct.unpack(">HH", data[position + 5 : position + 9])
                return width, height
            if position + 4 > len(data):
                break
            length = struct.unpack(">H", data[position + 2 : position + 4])[0]
            position += 2 + max(length, 2)
    return 1200, 800


def image_bounds(sections: list[ET.Element]) -> tuple[int, int]:
    """Return conservative image bounds from the narrowest template section."""
    widths: list[int] = []
    heights: list[int] = []
    for section in sections:
        size = section.find("w:pgSz", {"w": NS["w"]})
        margins = section.find("w:pgMar", {"w": NS["w"]})
        if size is None or margins is None:
            continue
        page_width = int(size.get(W + "w", "0") or 0)
        page_height = int(size.get(W + "h", "0") or 0)
        left = int(margins.get(W + "left", "0") or 0)
        right = int(margins.get(W + "right", "0") or 0)
        top = int(margins.get(W + "top", "0") or 0)
        bottom = int(margins.get(W + "bottom", "0") or 0)
        gutter = int(margins.get(W + "gutter", "0") or 0)
        if page_width > left + right + gutter and page_height > top + bottom:
            widths.append(page_width - left - right - gutter)
            heights.append(page_height - top - bottom)

    # Twips convert to EMU at 635 EMU per twip. Keep a small horizontal
    # safety margin and reserve vertical space for the figure caption.
    max_width = min(widths, default=8640) * 635 - int(0.15 * 914400)
    max_height = min(heights, default=11520) * 635 - int(1.0 * 914400)
    return max(max_width, 914400), max(max_height, 914400)


def image_paragraph(
    rel_id: str,
    filename: str,
    width_px: int,
    height_px: int,
    doc_pr_id: int,
    max_width: int,
    max_height: int,
) -> ET.Element:
    width = int(width_px / 96 * 914400)
    height = int(height_px / 96 * 914400)
    scale = min(1.0, max_width / max(width, 1), max_height / max(height, 1))
    cx, cy = int(width * scale), int(height * scale)

    paragraph = ET.Element(W + "p")
    add_ppr(paragraph, alignment="center", keep_next=True)
    run = ET.SubElement(paragraph, W + "r")
    drawing = ET.SubElement(run, W + "drawing")
    inline = ET.SubElement(drawing, q("wp", "inline"), {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
    ET.SubElement(inline, q("wp", "extent"), {"cx": str(cx), "cy": str(cy)})
    ET.SubElement(inline, q("wp", "effectExtent"), {"l": "0", "t": "0", "r": "0", "b": "0"})
    ET.SubElement(inline, q("wp", "docPr"), {"id": str(doc_pr_id), "name": f"Picture {doc_pr_id}"})
    frame = ET.SubElement(inline, q("wp", "cNvGraphicFramePr"))
    ET.SubElement(frame, q("a", "graphicFrameLocks"), {"noChangeAspect": "1"})
    graphic = ET.SubElement(inline, q("a", "graphic"))
    graphic_data = ET.SubElement(graphic, q("a", "graphicData"), {"uri": NS["pic"]})
    picture = ET.SubElement(graphic_data, q("pic", "pic"))
    nv = ET.SubElement(picture, q("pic", "nvPicPr"))
    ET.SubElement(nv, q("pic", "cNvPr"), {"id": "0", "name": filename})
    ET.SubElement(nv, q("pic", "cNvPicPr"))
    fill = ET.SubElement(picture, q("pic", "blipFill"))
    ET.SubElement(fill, q("a", "blip"), {q("r", "embed"): rel_id})
    stretch = ET.SubElement(fill, q("a", "stretch"))
    ET.SubElement(stretch, q("a", "fillRect"))
    shape = ET.SubElement(picture, q("pic", "spPr"))
    transform = ET.SubElement(shape, q("a", "xfrm"))
    ET.SubElement(transform, q("a", "off"), {"x": "0", "y": "0"})
    ET.SubElement(transform, q("a", "ext"), {"cx": str(cx), "cy": str(cy)})
    geometry = ET.SubElement(shape, q("a", "prstGeom"), {"prst": "rect"})
    ET.SubElement(geometry, q("a", "avLst"))
    return paragraph


def caption_paragraph(label: str, caption: str, chapter_number: int, sequence_number: int) -> ET.Element:
    cleaned = re.sub(rf"^(?:{label})\s+[\d.]+\s*[.:\-]?\s*", "", caption, flags=re.IGNORECASE).strip()
    paragraph = ET.Element(W + "p")
    add_ppr(paragraph, alignment="center")
    add_run(paragraph, label + " ")
    add_complex_field(paragraph, r"STYLEREF 1 \s", str(chapter_number))
    add_run(paragraph, ".")
    add_complex_field(paragraph, rf"SEQ {label} \* ARABIC \s 1", str(sequence_number))
    add_run(paragraph, ". " + cleaned)
    return paragraph


def next_relationship_id(root: ET.Element) -> str:
    values = []
    for relation in root:
        match = re.fullmatch(r"rId(\d+)", relation.get("Id", ""))
        if match:
            values.append(int(match.group(1)))
    return "rId" + str(max(values, default=0) + 1)


def add_content_type_default(root: ET.Element, extension: str, content_type: str) -> None:
    for node in root.findall(q("ct", "Default")):
        if node.get("Extension", "").lower() == extension.lower():
            return
    ET.SubElement(root, q("ct", "Default"), {"Extension": extension, "ContentType": content_type})


def add_content_type_override(root: ET.Element, part_name: str, content_type: str) -> None:
    for node in root.findall(q("ct", "Override")):
        if node.get("PartName") == part_name:
            return
    ET.SubElement(root, q("ct", "Override"), {"PartName": part_name, "ContentType": content_type})


def enable_field_updates(settings_xml: bytes) -> bytes:
    register_namespaces(settings_xml)
    root = ET.fromstring(settings_xml)
    update = root.find("w:updateFields", {"w": NS["w"]})
    if update is None:
        update = ET.SubElement(root, W + "updateFields")
    update.set(W + "val", "true")
    for child in list(root):
        if child.tag.rsplit("}", 1)[-1] in {"docVars", "mailMerge", "attachedTemplate"}:
            root.remove(child)
    return serialize_preserving_namespaces(root, settings_xml)


def sanitize_core_properties(entries: dict[str, bytes]) -> None:
    name = "docProps/core.xml"
    if name in entries:
        root = ET.fromstring(entries[name])
        for node in list(root):
            root.remove(node)
        entries[name] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    app_name = "docProps/app.xml"
    if app_name in entries:
        app = ET.fromstring(entries[app_name])
        for node in app.iter():
            local = node.tag.rsplit("}", 1)[-1]
            if local not in {"Application", "AppVersion"} and node.text:
                node.text = ""
        entries[app_name] = ET.tostring(app, encoding="utf-8", xml_declaration=True)


def resolve_relationship_target(rels_name: str, target: str) -> str:
    if rels_name == "_rels/.rels":
        base = ""
    else:
        source_dir = posixpath.dirname(posixpath.dirname(rels_name))
        base = source_dir
    return posixpath.normpath(posixpath.join(base, target)).lstrip("/")


def sanitize_package(
    entries: dict[str, bytes],
    document: ET.Element,
    relations: ET.Element,
    content_types: ET.Element,
) -> None:
    referenced_ids = {
        value
        for node in document.iter()
        for key, value in node.attrib.items()
        if key.startswith("{" + NS["r"] + "}")
    }
    removable_types = ("/image", "/hyperlink", "/footnotes", "/endnotes", "/people")
    blocked_type_tokens = ("/chart", "/diagram", "/oleObject", "/package", "/aFChunk", "/glossaryDocument")
    for relation in list(relations):
        rel_type = relation.get("Type", "")
        target = relation.get("Target", "")
        if (
            rel_type.endswith(removable_types)
            or "/comments" in rel_type
            or "customXml" in rel_type
            or "customXml" in target
            or any(token in rel_type for token in blocked_type_tokens)
        ) and relation.get("Id") not in referenced_ids:
            relations.remove(relation)

    removed_prefixes = (
        "customXml/",
        "word/comments",
        "word/charts/",
        "word/diagrams/",
        "word/embeddings/",
        "word/glossary/",
        "word/activeX/",
    )
    removed_parts = {
        "word/footnotes.xml",
        "word/endnotes.xml",
        "word/people.xml",
        "docProps/thumbnail.jpeg",
        "docProps/custom.xml",
        "word/_rels/settings.xml.rels",
    }
    for name in list(entries):
        if (
            name.startswith(removed_prefixes)
            or name in removed_parts
            or "afchunk" in name.lower()
            or "mailmerge" in name.lower()
        ):
            del entries[name]

    if "_rels/.rels" in entries:
        package_rels = ET.fromstring(entries["_rels/.rels"])
        for relation in list(package_rels):
            rel_type = relation.get("Type", "")
            target = relation.get("Target", "")
            if (
                "customXml" in rel_type
                or target.startswith("customXml/")
                or rel_type.endswith("/thumbnail")
                or target == "docProps/thumbnail.jpeg"
                or rel_type.endswith("/custom-properties")
                or target == "docProps/custom.xml"
            ):
                package_rels.remove(relation)
        entries["_rels/.rels"] = ET.tostring(package_rels, encoding="utf-8", xml_declaration=True)

    for name in list(entries):
        if not name.endswith(".rels") or name == "_rels/.rels":
            continue
        source = relationship_source_from_name(name)
        if source not in entries:
            del entries[name]

    used_media: set[str] = set()
    relation_parts = dict(entries)
    relation_parts["word/_rels/document.xml.rels"] = ET.tostring(relations, encoding="utf-8")
    for rels_name, xml in relation_parts.items():
        if not rels_name.endswith(".rels"):
            continue
        try:
            rels_root = ET.fromstring(xml)
        except ET.ParseError:
            continue
        for relation in rels_root:
            if relation.get("TargetMode") == "External":
                continue
            target = resolve_relationship_target(rels_name, relation.get("Target", ""))
            if target.startswith("word/media/"):
                used_media.add(target)
    for name in list(entries):
        if name.startswith("word/media/") and name not in used_media:
            del entries[name]

    existing_parts = {"/" + name for name in entries}
    for override in list(content_types.findall(q("ct", "Override"))):
        if override.get("PartName", "") not in existing_parts:
            content_types.remove(override)
    sanitize_core_properties(entries)


def relationship_source_from_name(rels_name: str) -> str:
    directory = posixpath.dirname(posixpath.dirname(rels_name))
    filename = posixpath.basename(rels_name)[: -len(".rels")]
    return posixpath.join(directory, filename)


def render(template: Path, manuscript: Path, output: Path) -> dict:
    blocks = parse_markdown(manuscript)
    if not blocks:
        raise ValueError("The manuscript is empty.")
    with zipfile.ZipFile(template) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"The template contains a corrupt member: {bad_member}")
        entries = {name: archive.read(name) for name in archive.namelist()}
        infos = {info.filename: info for info in archive.infolist()}

    required = ["word/document.xml", "word/styles.xml", "word/numbering.xml", "word/_rels/document.xml.rels"]
    missing = [name for name in required if name not in entries]
    if missing:
        raise ValueError("Template is missing required parts: " + ", ".join(missing))

    register_namespaces(entries["word/document.xml"])
    document = ET.fromstring(entries["word/document.xml"])
    body = document.find("w:body", {"w": NS["w"]})
    if body is None:
        raise ValueError("The template document body is missing.")
    sections = [copy.deepcopy(section) for section in document.findall(".//w:sectPr", {"w": NS["w"]})]
    if not sections:
        raise ValueError("The template has no section properties to preserve.")
    if len(sections) > 3:
        raise ValueError(
            "The automatic renderer supports templates with 1-3 sections. "
            "Adapt the template or assemble this document manually."
        )
    validate_supported_template_layout(body, len(sections))
    max_image_width, max_image_height = image_bounds(sections)
    for child in list(body):
        body.remove(child)

    body.append(title_paragraph("MỤC LỤC"))
    body.append(field_paragraph(r'TOC \o "1-3" \h \z \u'))
    body.append(page_break_paragraph())
    body.append(title_paragraph("DANH MỤC CÁC HÌNH VẼ"))
    body.append(field_paragraph(r'TOC \h \z \c "Hình"'))
    has_table_captions = any(block["type"] == "table_caption" for block in blocks)
    if has_table_captions:
        body.append(page_break_paragraph())
        body.append(title_paragraph("DANH MỤC CÁC BẢNG"))
        body.append(field_paragraph(r'TOC \h \z \c "Bảng"'))
    if len(sections) >= 2:
        body.append(section_break_paragraph(sections[0]))
    else:
        body.append(page_break_paragraph())

    relations = ET.fromstring(entries["word/_rels/document.xml.rels"])
    content_types = ET.fromstring(entries["[Content_Types].xml"])
    media_counter = 1
    image_count = 0
    table_count = 0
    chapter_count = 0
    chapter_image_count = 0
    chapter_table_count = 0
    in_opening = False
    opening_closed = False
    pending_table_caption = False

    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            level = min(max(int(block["level"]), 1), 4)
            normalized = normalize_heading(block["text"], level)
            special_name = normalized.upper()
            if level == 1 and special_name == "MỞ ĐẦU":
                in_opening = True
            elif level == 1 and special_name not in SPECIAL_HEADINGS:
                chapter_count += 1
                chapter_image_count = 0
                chapter_table_count = 0
                if in_opening and not opening_closed and len(sections) >= 3:
                    body.append(section_break_paragraph(sections[1]))
                    opening_closed = True
                    in_opening = False
            page_break_before = level == 1 and special_name != "MỞ ĐẦU"
            if level == 1 and chapter_count == 1 and opening_closed:
                page_break_before = False
            paragraph, _ = heading_paragraph(block["text"], level, page_break_before=page_break_before)
            body.append(paragraph)
        elif kind == "paragraph":
            body.append(body_paragraph(block["text"]))
        elif kind == "list":
            body.append(list_paragraph(block["marker"], block["text"]))
        elif kind == "page_break":
            body.append(page_break_paragraph())
        elif kind == "table_caption":
            chapter_table_count += 1
            body.append(caption_paragraph("Bảng", block["caption"], chapter_count, chapter_table_count))
            pending_table_caption = True
        elif kind == "table":
            if not pending_table_caption:
                raise ValueError("Every Markdown table must be preceded by a 'Bảng: <caption>' line.")
            body.append(table_element(block["rows"]))
            table_count += 1
            pending_table_caption = False
        elif kind == "image":
            image_path = Path(block["path"])
            if not image_path.is_absolute():
                image_path = manuscript.parent / image_path
            if not image_path.is_file():
                raise FileNotFoundError(f"Image not found: {image_path}")
            extension = image_path.suffix.lower().lstrip(".")
            if extension == "jpeg":
                extension = "jpg"
            if extension not in {"png", "jpg"}:
                raise ValueError(f"Only PNG and JPEG images are supported: {image_path}")
            target_name = f"generated{media_counter}.{extension}"
            while "word/media/" + target_name in entries:
                media_counter += 1
                target_name = f"generated{media_counter}.{extension}"
            media_counter += 1
            rel_id = next_relationship_id(relations)
            ET.SubElement(
                relations,
                q("pr", "Relationship"),
                {
                    "Id": rel_id,
                    "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
                    "Target": "media/" + target_name,
                },
            )
            content_type = mimetypes.types_map.get("." + extension, "image/png" if extension == "png" else "image/jpeg")
            add_content_type_default(content_types, extension, content_type)
            entries["word/media/" + target_name] = image_path.read_bytes()
            width, height = image_dimensions(image_path)
            image_count += 1
            chapter_image_count += 1
            body.append(
                image_paragraph(
                    rel_id,
                    target_name,
                    width,
                    height,
                    image_count + 1000,
                    max_image_width,
                    max_image_height,
                )
            )
            body.append(caption_paragraph("Hình", block["caption"], chapter_count, chapter_image_count))

    body.append(copy.deepcopy(sections[-1]))
    if pending_table_caption:
        raise ValueError("A table caption is not followed by a Markdown table.")

    settings_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings"
    if "word/settings.xml" not in entries:
        settings = ET.Element(W + "settings")
        ET.SubElement(settings, W + "updateFields", {W + "val": "true"})
        entries["word/settings.xml"] = ET.tostring(settings, encoding="utf-8", xml_declaration=True)
        ET.SubElement(
            relations,
            q("pr", "Relationship"),
            {"Id": next_relationship_id(relations), "Type": settings_type, "Target": "settings.xml"},
        )
        add_content_type_override(
            content_types,
            "/word/settings.xml",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml",
        )
    else:
        entries["word/settings.xml"] = enable_field_updates(entries["word/settings.xml"])

    sanitize_package(entries, document, relations, content_types)
    entries["word/document.xml"] = serialize_preserving_namespaces(document, entries["word/document.xml"])
    entries["word/_rels/document.xml.rels"] = ET.tostring(relations, encoding="utf-8", xml_declaration=True)
    entries["[Content_Types].xml"] = ET.tostring(content_types, encoding="utf-8", xml_declaration=True)

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries.items():
            if name in infos:
                info = copy.copy(infos[name])
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, content)
            else:
                archive.writestr(name, content)
    return {"chapters": chapter_count, "tables": table_count, "images": image_count, "blocks": len(blocks)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--manuscript", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        stats = render(args.template, args.manuscript, args.output)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(
        f"Created {args.output} from {stats['blocks']} blocks: {stats['chapters']} chapters, "
        f"{stats['tables']} tables, {stats['images']} images."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
