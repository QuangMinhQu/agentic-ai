#!/usr/bin/env python3
"""Validate a generated Vietnamese scientific-specialist DOCX."""

from __future__ import annotations

import argparse
import collections
import io
import posixpath
import re
import sys
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
W = "{%s}" % NS["w"]
SPECIAL = {"MỞ ĐẦU", "KẾT LUẬN", "KIẾN NGHỊ", "TÀI LIỆU THAM KHẢO", "PHỤ LỤC"}
PLACEHOLDER = re.compile(
    r"(?i)(\bTBD\b|\bTODO\b|citation\s+needed|\[\s*nguồn\s*\??\s*\]|"
    r"\[\s*(?:CITATION|REF|REFERENCE)\s*\]|\[[^]]*(?:tên\s+chuyên\s+đề|tên\s+đề\s+tài)[^]]*\]|"
    r"\[[^]]*(?:nội dung|viết|trả lời|tài liệu|bổ sung|xóa|điền)[^]]*\]|"
    r"<{1,2}[^>]*(?:insert|điền|bổ sung|placeholder)[^>]*>{1,2}|"
    r"\bLorem\s+ipsum\b|tôi\s+là\s+(?:một\s+)?AI)"
)
META_COMMENTARY = (
    (r"Trạng thái bằng chứng", "nhãn trạng thái bằng chứng"),
    (r"Nhận diện sản phẩm", "nhãn nhận diện sản phẩm"),
    (r"trạng thái validator", "trạng thái validator"),
    (r"sẵn sàng nghiệm thu", "trạng thái nghiệm thu nội bộ"),
    (r"dự thảo chờ bằng chứng", "trạng thái biên soạn nội bộ"),
    (r"chưa được cung cấp", "mô tả thao tác thiếu đầu vào"),
    (r"Cập nhật trường trong Word để hiển thị nội dung", "hướng dẫn kỹ thuật của trường Word"),
    (r"Tài liệu nội bộ đã trích xuất", "ghi chú xử lý tài liệu đầu vào"),
    (r"(?:Nội dung|Công việc)\s+\d+(?:\.\d+)?", "số hiệu gói công việc"),
    (r"T0\+\d+", "mốc tiến độ nội bộ"),
)

# These terms have clear Vietnamese equivalents and should not be used as
# free-standing English vocabulary in a Vietnamese manuscript.
ENGLISH_TERMS = (
    (r"dashboards?", "bảng điều khiển"),
    (r"workflows?", "luồng công việc hoặc quy trình"),
    (r"pipelines?", "chuỗi xử lý hoặc quy trình xử lý"),
    (r"roadmaps?", "lộ trình"),
    (r"use[ -]cases?", "ca sử dụng hoặc tình huống sử dụng"),
    (r"datasets?", "tập dữ liệu"),
    (r"metadata", "siêu dữ liệu"),
    (r"full[ -]text(?:[ -]search)?", "tìm kiếm toàn văn hoặc toàn văn"),
    (r"enterprise[ -]search", "tìm kiếm trong tổ chức"),
    (r"knowledge[ -]graphs?", "đồ thị tri thức"),
    (r"search[ -]engines?", "công cụ tìm kiếm"),
    (r"repositor(?:y|ies)", "kho lưu trữ"),
    (r"object[ -]storage", "lưu trữ đối tượng"),
    (r"graph[ -](?:databases?|stores?)", "cơ sở dữ liệu đồ thị hoặc kho đồ thị"),
    (r"vector[ -](?:databases?|stores?)", "cơ sở dữ liệu vectơ hoặc kho vectơ"),
    (r"data[ -]warehouses?", "kho dữ liệu"),
    (r"data[ -]lakes?", "hồ dữ liệu"),
    (r"data[ -]stewards?", "cán bộ quản trị dữ liệu"),
    (r"policy[ -]engines?", "bộ máy thực thi chính sách"),
    (r"(?:event|audit)[ -]logs?", "nhật ký sự kiện hoặc nhật ký kiểm toán"),
    (r"access[ -]control", "kiểm soát truy cập"),
    (r"single[ -]sign[ -]on", "đăng nhập một lần"),
    (r"least[ -]privilege", "đặc quyền tối thiểu"),
    (r"proof[ -]of[ -]concept", "thử nghiệm chứng minh tính khả thi"),
    (r"benchmarks?", "đánh giá chuẩn"),
    (r"baselines?", "mức cơ sở hoặc phương án cơ sở"),
    (r"reranking", "tái xếp hạng"),
    (r"ranking", "xếp hạng"),
    (r"chunking", "phân đoạn"),
    (r"hybrid", "kết hợp hoặc lai"),
    (r"online", "trực tuyến"),
    (r"offline", "ngoại tuyến"),
    (r"clouds?", "đám mây hoặc điện toán đám mây"),
    (r"open[ -]source", "nguồn mở"),
    (r"front[ -]ends?", "lớp giao diện"),
    (r"back[ -]ends?", "lớp xử lý phía máy chủ"),
    (r"servers?", "máy chủ"),
    (r"clients?", "máy khách"),
)
ENGLISH_CONNECTORS = re.compile(
    r"\b(?:the|of|and|for|with|from|to|in|on|is|are|as|by|using|based|between|through)\b",
    flags=re.IGNORECASE,
)


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.findall(".//w:t", NS)).strip()


def style_id(paragraph: ET.Element) -> str:
    style = paragraph.find("w:pPr/w:pStyle", NS)
    return "" if style is None else style.get(W + "val", "")


def section_signature(section: ET.Element) -> bytes:
    section = ET.fromstring(ET.tostring(section, encoding="utf-8"))
    for node in section.iter():
        for key in list(node.attrib):
            if key.rsplit("}", 1)[-1].startswith("rsid"):
                del node.attrib[key]
    return ET.tostring(section, encoding="utf-8")


def printable_width(section: ET.Element) -> int | None:
    size = section.find("w:pgSz", NS)
    margins = section.find("w:pgMar", NS)
    if size is None or margins is None:
        return None
    page_width = int(size.get(W + "w", "0") or 0)
    left = int(margins.get(W + "left", "0") or 0)
    right = int(margins.get(W + "right", "0") or 0)
    gutter = int(margins.get(W + "gutter", "0") or 0)
    width = page_width - left - right - gutter
    return width * 635 if width > 0 else None


def namespace_map(xml: bytes) -> dict[str, str]:
    return {prefix or "": uri for _, (prefix, uri) in ET.iterparse(io.BytesIO(xml), events=("start-ns",))}


def relationship_source(rels_name: str) -> str:
    if rels_name == "_rels/.rels":
        return ""
    directory = posixpath.dirname(posixpath.dirname(rels_name))
    filename = posixpath.basename(rels_name)[: -len(".rels")]
    return posixpath.join(directory, filename)


def resolve_target(rels_name: str, target: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(relationship_source(rels_name)), target)).lstrip("/")


def language_violations(records: list[tuple[str, str, ET.Element]]) -> list[str]:
    """Find avoidable English in the manuscript body, excluding references."""
    violations: list[str] = []
    body_text = "\n".join(text for _, text, _ in records if text)
    searchable = re.sub(r"https?://\S+|doi:\s*\S+", " ", body_text, flags=re.IGNORECASE)
    for pattern, replacement in ENGLISH_TERMS:
        matches = re.findall(rf"(?<![A-Za-z])(?:{pattern})(?![A-Za-z])", searchable, flags=re.IGNORECASE)
        if matches:
            examples = sorted(set(matches), key=str.lower)
            displayed = ", ".join(f"'{item}'" for item in examples[:3])
            violations.append(f"{displayed} xuất hiện {len(matches)} lần; nên dùng '{replacement}'")

    for _, text, _ in records:
        if not text or re.match(r"^\s*(?:Nguồn|Source)\s*:", text, flags=re.IGNORECASE):
            continue
        plain = re.sub(r"https?://\S+|doi:\s*\S+|\([^()]*\)", " ", text, flags=re.IGNORECASE)
        connectors = ENGLISH_CONNECTORS.findall(plain)
        ascii_words = re.findall(r"\b[A-Za-z]{2,}\b", plain)
        if len(connectors) >= 3 and len(ascii_words) >= 8:
            excerpt = re.sub(r"\s+", " ", text).strip()
            if len(excerpt) > 120:
                excerpt = excerpt[:117].rstrip() + "..."
            violations.append(f"có cụm/câu tiếng Anh cần Việt hóa: '{excerpt}'")

    return violations


def publication_voice_violations(records: list[tuple[str, str, ET.Element]]) -> list[str]:
    """Find workflow language that should remain in internal project files."""
    text = "\n".join(value for _, value, _ in records if value)
    violations: list[str] = []
    for pattern, description in META_COMMENTARY:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            examples = sorted(set(matches), key=str.lower)
            displayed = ", ".join(f"'{item}'" for item in examples[:3])
            violations.append(f"{description}: {displayed} xuất hiện {len(matches)} lần")
    return violations


def package_errors(archive: zipfile.ZipFile) -> list[str]:
    errors: list[str] = []
    names = set(archive.namelist())
    parsed: dict[str, ET.Element] = {}
    referenced_parts: set[str] = set()
    for name in names:
        if not name.endswith((".xml", ".rels")):
            continue
        try:
            xml = archive.read(name)
            root = ET.fromstring(xml)
            parsed[name] = root
            namespaces = namespace_map(xml)
            qname_attributes = {"Ignorable", "ProcessContent", "PreserveElements", "PreserveAttributes"}
            referenced_prefixes: set[str] = set()
            for node in root.iter():
                for key, value in node.attrib.items():
                    if key.rsplit("}", 1)[-1] in qname_attributes:
                        referenced_prefixes.update(token.split(":", 1)[0] for token in value.split())
            missing_prefixes = sorted(prefix for prefix in referenced_prefixes if prefix not in namespaces)
            if missing_prefixes:
                errors.append(f"{name}: mc:Ignorable tham chiếu prefix chưa khai báo: {', '.join(missing_prefixes)}")
        except ET.ParseError as error:
            errors.append(f"{name}: XML không hợp lệ ({error}).")

    for rels_name, root in parsed.items():
        if not rels_name.endswith(".rels"):
            continue
        source = relationship_source(rels_name)
        if source and source not in names:
            errors.append(f"Relationship part mồ côi, source không tồn tại: {rels_name}")
        ids = [relation.get("Id", "") for relation in root]
        duplicate_ids = sorted(value for value, count in collections.Counter(ids).items() if value and count > 1)
        if duplicate_ids:
            errors.append(f"{rels_name}: relationship Id bị trùng: {', '.join(duplicate_ids)}")
        for relation in root:
            if relation.get("TargetMode") == "External":
                continue
            target = resolve_target(rels_name, relation.get("Target", ""))
            referenced_parts.add(target)
            if target not in names:
                errors.append(f"{rels_name}: relationship {relation.get('Id', '')} trỏ tới part thiếu: {target}")

        source_root = parsed.get(source) if source else None
        if source_root is not None:
            relation_ids = {relation.get("Id", "") for relation in root}
            for node in source_root.iter():
                for key, value in node.attrib.items():
                    if key.startswith("{" + NS["r"] + "}") and value not in relation_ids:
                        errors.append(f"{source} tham chiếu relationship không tồn tại: {value}")

    document = parsed.get("word/document.xml")
    if document is not None and "word/_rels/document.xml.rels" not in parsed:
        for node in document.iter():
            for key, value in node.attrib.items():
                if key.startswith("{" + NS["r"] + "}"):
                    errors.append(f"word/document.xml tham chiếu {value} nhưng thiếu relationship part.")

    content_types = parsed.get("[Content_Types].xml")
    if content_types is not None:
        defaults = {node.get("Extension", "").lower() for node in content_types.findall("ct:Default", NS)}
        overrides = {node.get("PartName", "").lstrip("/") for node in content_types.findall("ct:Override", NS)}
        for name in names:
            if name.endswith("/") or name == "[Content_Types].xml" or name.endswith(".rels"):
                continue
            extension = posixpath.splitext(name)[1].lstrip(".").lower()
            if name not in overrides and extension not in defaults:
                errors.append(f"[Content_Types].xml không khai báo part: {name}")
    orphan_media = sorted(name for name in names if name.startswith("word/media/") and name not in referenced_parts)
    if orphan_media:
        errors.append("Media mồ côi không được relationship nào sử dụng: " + ", ".join(orphan_media[:10]))
    return errors


def parsed_part(archive: zipfile.ZipFile, name: str) -> ET.Element | None:
    if name not in archive.namelist():
        return None
    try:
        return ET.fromstring(archive.read(name))
    except ET.ParseError:
        return None


def inspect_docx(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupt ZIP member: {bad}")
        required = {"word/document.xml", "word/styles.xml", "word/numbering.xml", "[Content_Types].xml"}
        missing = sorted(required.difference(archive.namelist()))
        if missing:
            raise ValueError("Missing required DOCX parts: " + ", ".join(missing))
        package_validation_errors = package_errors(archive)
        root = ET.fromstring(archive.read("word/document.xml"))
        styles_root = ET.fromstring(archive.read("word/styles.xml"))
        style_numbering: dict[str, str] = {}
        for style in styles_root.findall("w:style", NS):
            style_name = style.get(W + "styleId", "")
            num_id = style.find("w:pPr/w:numPr/w:numId", NS)
            style_numbering[style_name] = "" if num_id is None else num_id.get(W + "val", "")
        paragraphs = root.findall(".//w:p", NS)
        records = [(style_id(paragraph), paragraph_text(paragraph), paragraph) for paragraph in paragraphs]
        text = "\n".join(value for _, value, _ in records if value)
        content_start = next(
            (
                index
                for index, (style, value, _) in enumerate(records)
                if style == "Heading1" and value.strip().upper() == "MỞ ĐẦU"
            ),
            0,
        )
        content_text = "\n".join(value for _, value, _ in records[content_start:] if value)
        content_end = next(
            (
                index
                for index, (style, value, _) in enumerate(records[content_start:], start=content_start)
                if index > content_start
                and style == "Heading1"
                and value.strip().upper() == "TÀI LIỆU THAM KHẢO"
            ),
            len(records),
        )
        body_records = records[content_start:content_end]
        words = re.findall(r"\b[\wÀ-ỹĐđ]+(?:[-'][\wÀ-ỹĐđ]+)*\b", content_text, flags=re.UNICODE)
        headings = []
        for index, (style, value, paragraph) in enumerate(records):
            match = re.fullmatch(r"Heading([1-9])", style)
            if match and value:
                direct_num = paragraph.find("w:pPr/w:numPr/w:numId", NS)
                direct_value = "" if direct_num is None else direct_num.get(W + "val", "")
                inherited_value = style_numbering.get(style, "")
                starts_new_section = index > 0 and records[index - 1][2].find("w:pPr/w:sectPr", NS) is not None
                headings.append(
                    {
                        "level": int(match.group(1)),
                        "text": value,
                        "no_number": direct_value == "0",
                        "numbered": direct_value not in {"", "0"} or (not direct_value and inherited_value not in {"", "0"}),
                        "page_break_before": paragraph.find("w:pPr/w:pageBreakBefore", NS) is not None,
                        "starts_new_section": starts_new_section,
                    }
                )
        fields = " ".join(node.text or "" for node in root.findall(".//w:instrText", NS))
        sections = root.findall(".//w:sectPr", NS)
        drawings = root.findall(".//w:drawing", NS)
        drawing_extents = [
            (int(node.get("cx", "0") or 0), int(node.get("cy", "0") or 0))
            for node in root.findall(".//wp:inline/wp:extent", NS)
        ]
        tables = root.findall(".//w:tbl", NS)
        metadata_values: list[str] = []
        for metadata_part in ("docProps/core.xml", "docProps/app.xml"):
            if metadata_part not in archive.namelist():
                continue
            metadata_root = ET.fromstring(archive.read(metadata_part))
            metadata_values.extend(
                (node.text or "").strip()
                for node in metadata_root.iter()
                if (node.text or "").strip()
                and node.tag.rsplit("}", 1)[-1] not in {"Application", "AppVersion"}
            )
        hidden_parts = sorted(
            name
            for name in archive.namelist()
            if name.startswith(
                (
                    "customXml/",
                    "word/comments",
                    "word/charts/",
                    "word/diagrams/",
                    "word/embeddings/",
                    "word/glossary/",
                    "word/activeX/",
                )
            )
                or name
                in {
                    "word/footnotes.xml",
                    "word/endnotes.xml",
                    "word/people.xml",
                    "docProps/thumbnail.jpeg",
                    "docProps/custom.xml",
                }
            or "afchunk" in name.lower()
            or "mailmerge" in name.lower()
        )
        if "word/settings.xml" in archive.namelist():
            settings_root = ET.fromstring(archive.read("word/settings.xml"))
            for node in settings_root:
                if node.tag.rsplit("}", 1)[-1] in {"docVars", "mailMerge", "attachedTemplate"}:
                    hidden_parts.append("word/settings.xml:" + node.tag.rsplit("}", 1)[-1])

        # OfficeCLI preserves safe package scaffolding that carries no document content.
        # Do not treat empty bibliography stores, separator-only note parts, or its own
        # version stamps as leaked template data.
        bibliography = parsed_part(archive, "customXml/item1.xml")
        if bibliography is not None and bibliography.tag.rsplit("}", 1)[-1] == "Sources" and not list(bibliography):
            hidden_parts = [name for name in hidden_parts if not name.startswith("customXml/")]
        for note_part, element_name in (("word/footnotes.xml", "footnote"), ("word/endnotes.xml", "endnote")):
            note_root = parsed_part(archive, note_part)
            if note_root is not None:
                note_ids = {
                    node.get(W + "id", "")
                    for node in note_root
                    if node.tag.rsplit("}", 1)[-1] == element_name
                }
                if note_ids.issubset({"-1", "0"}):
                    hidden_parts = [name for name in hidden_parts if name != note_part]
        custom_props = parsed_part(archive, "docProps/custom.xml")
        if custom_props is not None and all(
            node.get("name", "").startswith("OfficeCLI.") for node in custom_props
        ):
            hidden_parts = [name for name in hidden_parts if name != "docProps/custom.xml"]

        return {
            "root": root,
            "records": records,
            "body_records": body_records,
            "text": text,
            "word_count": len(words),
            "headings": headings,
            "fields": fields,
            "sections": sections,
            "section_signatures": [section_signature(section) for section in sections],
            "media_count": len(drawings),
            "drawing_extents": drawing_extents,
            "cropped_image_count": len(root.findall(".//a:srcRect", NS)),
            "table_count": len(tables),
            "styles_xml": archive.read("word/styles.xml"),
            "numbering_xml": archive.read("word/numbering.xml"),
            "package_errors": package_validation_errors,
            "update_fields": "word/settings.xml" in archive.namelist()
            and (
                lambda node: node is not None and node.get(W + "val", "true").lower() not in {"false", "0", "off"}
            )(ET.fromstring(archive.read("word/settings.xml")).find("w:updateFields", NS)),
            "hidden_parts": hidden_parts,
            "core_metadata": metadata_values,
            "paragraph_fields": [
                " ".join(node.text or "" for node in paragraph.findall(".//w:instrText", NS))
                for paragraph in paragraphs
            ],
        }


def normalized_xml(xml: bytes) -> bytes:
    # XML attribute and namespace declaration order is not semantically relevant.
    # OfficeCLI may also express physical paragraph indents as their equivalent
    # logical start/end attributes while preserving the rendered numbering.
    root = ET.fromstring(xml)
    for indent in root.findall(".//w:ind", NS):
        for logical, physical in ((W + "start", W + "left"), (W + "end", W + "right")):
            if logical in indent.attrib and physical not in indent.attrib:
                indent.set(physical, indent.attrib.pop(logical))
    return ET.canonicalize(xml_data=ET.tostring(root, encoding="utf-8")).encode("utf-8")


def validate(path: Path, template: Path | None, target_words: int | None) -> dict:
    data = inspect_docx(path)
    errors: list[str] = []
    warnings: list[str] = []
    passed: list[str] = []

    errors.extend(data["package_errors"])
    if not data["package_errors"]:
        passed.append("Mọi XML part và OPC relationship đều hợp lệ.")
    if data["hidden_parts"]:
        errors.append("Còn part ẩn từ file mẫu: " + ", ".join(data["hidden_parts"][:10]))
    else:
        passed.append("Không còn comments, notes, custom XML, embedded object/chart hoặc thumbnail ẩn từ mẫu.")
    if data["core_metadata"]:
        errors.append("Core properties còn metadata của file mẫu: " + ", ".join(data["core_metadata"][:5]))
    else:
        passed.append("Đã xóa metadata tác giả/tiêu đề của file mẫu.")
    if not data["update_fields"]:
        errors.append("word/settings.xml chưa bật updateFields.")
    else:
        passed.append("Đã bật cập nhật field khi mở Word.")

    if "TOC" not in data["fields"]:
        errors.append("Không tìm thấy field mục lục Word (TOC).")
    else:
        passed.append("Có field mục lục Word.")
    if not any('\\c "Hình"' in item or "\\c Hình" in item for item in [data["fields"]]):
        warnings.append("Không nhận diện được field danh mục hình với nhãn Hình.")
    else:
        passed.append("Có field danh mục hình.")

    heading_names = {heading["text"].strip().upper() for heading in data["headings"]}
    for required in ("MỞ ĐẦU", "KẾT LUẬN", "TÀI LIỆU THAM KHẢO"):
        if required not in heading_names:
            errors.append(f"Thiếu heading bắt buộc: {required}.")
    incorrectly_numbered = [
        heading["text"]
        for heading in data["headings"]
        if heading["level"] == 1
        and heading["text"].strip().upper() in SPECIAL
        and not heading["no_number"]
    ]
    if incorrectly_numbered:
        errors.append("Heading đặc biệt chưa tắt đánh số chương: " + ", ".join(incorrectly_numbered))
    chapter_headings = [
        heading
        for heading in data["headings"]
        if heading["level"] == 1 and heading["text"].strip().upper() not in SPECIAL
    ]
    if len(chapter_headings) < 2:
        errors.append("Chuyên đề phải có ít nhất 2 chương nội dung (Heading1 có đánh số).")
    else:
        passed.append(f"Có {len(chapter_headings)} chương nội dung.")
    unnumbered_chapters = [heading["text"] for heading in chapter_headings if not heading["numbered"]]
    if unnumbered_chapters:
        errors.append("Chương nội dung không kế thừa đánh số hợp lệ: " + ", ".join(unnumbered_chapters))
    chapters_without_break = [
        heading["text"]
        for heading in chapter_headings
        if not heading["page_break_before"] and not heading["starts_new_section"]
    ]
    if chapters_without_break:
        errors.append("Chương không bắt đầu ở trang/section mới: " + ", ".join(chapters_without_break))

    previous = 0
    for heading in data["headings"]:
        level = heading["level"]
        if previous and level > previous + 1:
            errors.append(f"Heading nhảy cấp từ H{previous} sang H{level}: {heading['text']}")
        previous = level

    placeholders = sorted(set(match.group(0) for match in PLACEHOLDER.finditer(data["text"])))
    if placeholders:
        errors.append("Còn placeholder/ghi chú nội bộ: " + ", ".join(placeholders[:10]))
    else:
        passed.append("Không phát hiện placeholder phổ biến.")

    language_errors = language_violations(data["body_records"])
    if language_errors:
        errors.extend("Lẫn tiếng Anh trong nội dung: " + item for item in language_errors[:20])
        if len(language_errors) > 20:
            errors.append(f"Lẫn tiếng Anh trong nội dung: còn {len(language_errors) - 20} phát hiện khác.")
    else:
        passed.append("Không phát hiện từ/cụm tiếng Anh thông dụng cần Việt hóa trong nội dung chính.")

    voice_errors = publication_voice_violations(data["records"])
    if voice_errors:
        errors.extend("Giọng văn còn lẫn ghi chú điều phối: " + item for item in voice_errors)
    else:
        passed.append("Không phát hiện meta-commentary hoặc số hiệu gói công việc trong nội dung chính.")

    long_paragraphs = [
        re.sub(r"\s+", " ", text).strip().lower()
        for style, text, _ in data["records"]
        if not style.startswith("TOC") and len(re.findall(r"\w+", text, flags=re.UNICODE)) >= 25
    ]
    duplicate_counts = collections.Counter(long_paragraphs)
    duplicates = [text for text, count in duplicate_counts.items() if count > 1]
    if duplicates:
        warnings.append(f"Phát hiện {len(duplicates)} đoạn dài bị lặp nguyên văn.")

    if target_words:
        lower = int(target_words * 0.85)
        upper = int(target_words * 1.15)
        if data["word_count"] < lower:
            errors.append(f"Số từ {data['word_count']} thấp hơn ngưỡng 85% mục tiêu ({lower}).")
        elif data["word_count"] > upper:
            warnings.append(f"Số từ {data['word_count']} vượt ngưỡng 115% mục tiêu ({upper}).")
        else:
            passed.append(f"Số từ nằm trong khoảng ±15% mục tiêu {target_words}.")

    if not data["sections"]:
        errors.append("Không có section properties trong DOCX.")
    if template:
        template_data = inspect_docx(template)
        if normalized_xml(data["styles_xml"]) != normalized_xml(template_data["styles_xml"]):
            errors.append("styles.xml không còn giống file mẫu.")
        else:
            passed.append("Giữ nguyên styles.xml của file mẫu.")
        if normalized_xml(data["numbering_xml"]) != normalized_xml(template_data["numbering_xml"]):
            errors.append("numbering.xml không còn giống file mẫu.")
        else:
            passed.append("Giữ nguyên numbering.xml của file mẫu.")
        if data["section_signatures"] != template_data["section_signatures"]:
            errors.append("Số lượng, thứ tự hoặc thuộc tính section không khớp file mẫu.")
        else:
            passed.append("Số lượng, thứ tự và thuộc tính section khớp file mẫu.")

    figure_caption_fields = [
        field for field in data["paragraph_fields"] if re.search(r"SEQ\s+Hình\b", field, flags=re.IGNORECASE)
    ]
    table_caption_fields = [
        field for field in data["paragraph_fields"] if re.search(r"SEQ\s+Bảng\b", field, flags=re.IGNORECASE)
    ]
    if data["media_count"] != len(figure_caption_fields):
        errors.append(
            f"Số hình ({data['media_count']}) không khớp số field chú thích Hình ({len(figure_caption_fields)})."
        )
    if any(not re.search(r"STYLEREF\s+1\s+\\s", field, flags=re.IGNORECASE) for field in figure_caption_fields):
        errors.append("Có chú thích hình thiếu field STYLEREF để ghép số chương.")
    if data["table_count"] != len(table_caption_fields):
        errors.append(
            f"Số bảng ({data['table_count']}) không khớp số field chú thích Bảng ({len(table_caption_fields)})."
        )
    if any(not re.search(r"STYLEREF\s+1\s+\\s", field, flags=re.IGNORECASE) for field in table_caption_fields):
        errors.append("Có chú thích bảng thiếu field STYLEREF để ghép số chương.")
    if data["table_count"] and not ('\\c "Bảng"' in data["fields"] or "\\c Bảng" in data["fields"]):
        errors.append("Có bảng nhưng thiếu field danh mục bảng.")

    printable_widths = [width for section in data["sections"] if (width := printable_width(section))]
    if printable_widths:
        limit = min(printable_widths)
        oversized = [index for index, (width, _) in enumerate(data["drawing_extents"], start=1) if width > limit]
        if oversized:
            errors.append("Hình vượt chiều rộng vùng in của section: " + ", ".join(map(str, oversized)))
        elif data["media_count"]:
            passed.append("Mọi hình đều nằm trong chiều rộng vùng in của section.")
    if data["cropped_image_count"]:
        errors.append(f"Có {data['cropped_image_count']} hình dùng vùng cắt OOXML (a:srcRect).")
    elif data["media_count"]:
        passed.append("Không có hình nào dùng vùng cắt OOXML.")

    return {
        "file": str(path.resolve()),
        "template": str(template.resolve()) if template else "",
        "word_count": data["word_count"],
        "chapter_count": len(chapter_headings),
        "heading_count": len(data["headings"]),
        "table_count": data["table_count"],
        "media_count": data["media_count"],
        "errors": errors,
        "warnings": warnings,
        "passed": passed,
    }


def markdown_report(result: dict) -> str:
    status = "PASS" if not result["errors"] else "ERROR"
    lines = [
        "# Báo cáo kiểm định DOCX",
        "",
        f"- Trạng thái: **{status}**",
        f"- File: `{result['file']}`",
        f"- File mẫu: `{result['template'] or 'không đối chiếu'}`",
        f"- Số từ: {result['word_count']}",
        f"- Số chương: {result['chapter_count']}",
        f"- Số heading: {result['heading_count']}",
        f"- Số bảng: {result['table_count']}",
        f"- Số media: {result['media_count']}",
        "",
        "## Lỗi",
        "",
    ]
    lines.extend(f"- {item}" for item in result["errors"])
    if not result["errors"]:
        lines.append("- Không có.")
    lines.extend(["", "## Cảnh báo", ""])
    lines.extend(f"- {item}" for item in result["warnings"])
    if not result["warnings"]:
        lines.append("- Không có.")
    lines.extend(["", "## Kiểm tra đạt", ""])
    lines.extend(f"- {item}" for item in result["passed"])
    lines.extend(
        [
            "",
            "## Thao tác sau khi mở Word",
            "",
            "- Chọn toàn bộ tài liệu và cập nhật field để Word tính lại mục lục, danh mục hình và số trang.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--target-words", type=int)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        result = validate(args.docx, args.template, args.target_words)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    report = markdown_report(result)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report, encoding="utf-8")
    else:
        print(report)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
