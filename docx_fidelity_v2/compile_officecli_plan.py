#!/usr/bin/env python3
"""Compile measured recipes and verified bindings into a deterministic OfficeCLI batch."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from common import (FidelityError, as_bool_string, load_json, sha256, stable_hash,
                    write_json, xml_signature)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
RAW_TOGGLE = {
    "<sup>": ("vertAlign", "superscript"), "<sub>": ("vertAlign", "subscript"),
    "<b>": ("bold", "true"), "<strong>": ("bold", "true"),
    "<i>": ("italic", "true"), "<em>": ("italic", "true"),
    "<u>": ("underline", "single")
}
RAW_CLOSE = {key.replace("<", "</"): value[0] for key, value in RAW_TOGGLE.items()}
TABLE_WRITE = {"align", "indent", "cellSpacing", "layout", "caption", "description",
               "rowBandSize", "colBandSize", "tblLook", "colWidths"}


def wire_props(values: dict) -> dict:
    """Preserve OfficeCLI's required paired-property wire order."""
    props = {key: as_bool_string(value) for key, value in values.items()}
    if "lineSpacing" in props or "lineRule" in props:
        spacing = props.pop("lineSpacing", None)
        rule = props.pop("lineRule", None)
        if spacing is not None:
            props["lineSpacing"] = spacing
        if rule is not None:
            props["lineRule"] = rule
    return props


def body_paths(template: Path) -> tuple[list[str], int, int]:
    with zipfile.ZipFile(template) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")
    doomed: list[str] = []
    p_index = t_index = carriers = 0
    if body is None:
        raise FidelityError("template has no Word body", "UNSUPPORTED")
    for child in body:
        if child.tag == W + "p":
            p_index += 1
            if child.find(W + "pPr/" + W + "sectPr") is not None:
                carriers += 1
            else:
                doomed.append(f"/body/p[{p_index}]")
        elif child.tag == W + "tbl":
            t_index += 1
            doomed.append(f"/body/tbl[{t_index}]")
    return list(reversed(doomed)), carriers, 0


NAMESPACES = (
    ("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main"),
    ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"),
    ("m", "http://schemas.openxmlformats.org/officeDocument/2006/math"),
    ("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"),
    ("a", "http://schemas.openxmlformats.org/drawingml/2006/main"),
    ("pic", "http://schemas.openxmlformats.org/drawingml/2006/picture"),
    ("w14", "http://schemas.microsoft.com/office/word/2010/wordml")
)
EFFECTIVE_FROM_DIRECT = {
    "effective.size": "size", "effective.color": "color", "effective.font.cs": "font.cs",
    "effective.font.eastAsia": "font.ea", "effective.font.ascii": "font.latin",
    "effective.font.hAnsi": "font.latin"
}


def body_anchor(template: Path) -> dict:
    """Where a raw region is inserted so it lands at the end of the content region."""
    with zipfile.ZipFile(template) as archive:
        body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")
    if body is not None and any(child.tag == W + "sectPr" for child in body):
        return {"xpath": "//w:body/w:sectPr", "action": "insertbefore"}
    return {"xpath": "//w:body", "action": "append"}


def preserved_region(template: Path, start: int, end: int) -> dict:
    """Capture a body element range verbatim; a multi-paragraph field has no typed writer."""
    for prefix, uri in NAMESPACES:
        ET.register_namespace(prefix, uri)
    with zipfile.ZipFile(template) as archive:
        body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")
    if body is None:
        raise FidelityError("template has no Word body", "UNSUPPORTED")
    children = list(body)
    if not 1 <= start <= end <= len(children):
        raise FidelityError(f"preserved region {start}-{end} is outside the body", "UNSUPPORTED")
    span = children[start - 1:end]
    if any(child.tag != W + "p" for child in span):
        raise FidelityError("only paragraph runs of a field region are preserved in V2",
                            "UNSUPPORTED")
    xml = "".join(ET.tostring(child, encoding="unicode") for child in span)
    texts = ["".join(node.text or "" for node in child.iter(W + "t")) for child in span]
    instructions = [(node.text or "").strip() for child in span
                    for node in child.iter(W + "instrText") if (node.text or "").strip()]
    return {"startOrdinal": start, "endOrdinal": end, "paragraphs": len(span),
            "xml": xml, "xmlSha256": hashlib.sha256(xml.encode("utf-8")).hexdigest(),
            "texts": texts, "instructions": instructions}


def expected_fields(template: Path, regions: list[dict]) -> dict:
    """What an independent field readback of the output must find: the fields in the parts V2
    never touches, plus the fields inside the regions it replays verbatim."""
    untouched: list[str] = []
    with zipfile.ZipFile(template) as archive:
        for name in sorted(archive.namelist()):
            if not name.startswith("word/") or not name.endswith(".xml") \
                    or name == "word/document.xml":
                continue
            try:
                root = ET.fromstring(archive.read(name))
            except ET.ParseError:
                continue
            untouched += [(node.text or "").strip() for node in root.iter(W + "instrText")
                          if (node.text or "").strip()]
    preserved = [text for region in regions for text in region.get("instructions", [])]
    every = untouched + preserved
    return {
        # OfficeCLI surfaces a table of contents through the `toc` selector, not `field`.
        "fieldInstructions": sorted(text for text in every if not text.startswith("TOC ")),
        "tocInstructions": sorted(text for text in every if text.startswith("TOC "))
    }


def table_property_xml(template: Path, ordinal: int) -> dict | None:
    """The source table's own tblPr and tblGrid.

    OfficeCLI's `add table` always writes its own tblBorders grid and can only write w:val on
    tblLook, so firstRow/firstCol/bandedRows never survive a typed rebuild. Replacing the two
    property elements verbatim is the recorded raw fallback for that gap.
    """
    for prefix, uri in NAMESPACES:
        ET.register_namespace(prefix, uri)
    with zipfile.ZipFile(template) as archive:
        body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")
    tables = [child for child in (body if body is not None else []) if child.tag == W + "tbl"]
    if not 1 <= ordinal <= len(tables):
        return None
    parts = {}
    for name in ("tblPr", "tblGrid"):
        node = tables[ordinal - 1].find(W + name)
        if node is not None:
            parts[name] = ET.tostring(node, encoding="unicode")
    if not parts:
        return None
    payload = "".join(parts[name] for name in ("tblPr", "tblGrid") if name in parts)
    return {"sourceOrdinal": ordinal, "elements": sorted(parts),
            "xml": parts, "xmlSha256": hashlib.sha256(payload.encode("utf-8")).hexdigest()}


def preserved_part_hashes(template: Path) -> dict[str, str]:
    with zipfile.ZipFile(template) as archive:
        names = [name for name in archive.namelist()
                 if name in {"word/styles.xml", "word/numbering.xml", "word/theme/theme1.xml"}
                 or name.startswith("word/header") or name.startswith("word/footer")]
        result = {}
        for name in sorted(names):
            payload = archive.read(name)
            if name.endswith(".xml"):
                payload = ET.canonicalize(payload.decode("utf-8")).encode("utf-8")
            result[name] = hashlib.sha256(payload).hexdigest()
        return result


def push(items: list[dict], text: str, props: dict) -> None:
    if not text:
        return
    if items and items[-1].get("type") == "run" and items[-1]["props"] == props:
        items[-1]["text"] += text
    else:
        items.append({"type": "run", "text": text, "props": dict(props)})


def inline_items(inlines: list, fmt: dict | None = None) -> tuple[list[dict], list[str]]:
    fmt = dict(fmt or {})
    items: list[dict] = []
    unsupported: list[str] = []
    active = dict(fmt)
    for node in inlines:
        kind, content = node.get("t"), node.get("c")
        if kind == "Str":
            push(items, content, active)
        elif kind in {"Space", "SoftBreak"}:
            push(items, " ", active)
        elif kind == "LineBreak":
            push(items, "\v", active)
        elif kind in {"Strong", "Emph", "Underline", "Strikeout", "Superscript", "Subscript"}:
            prop = {"Strong": ("bold", "true"), "Emph": ("italic", "true"),
                    "Underline": ("underline", "single"), "Strikeout": ("strike", "true"),
                    "Superscript": ("vertAlign", "superscript"),
                    "Subscript": ("vertAlign", "subscript")}[kind]
            nested, bad = inline_items(content, {**active, prop[0]: prop[1]})
            items.extend(nested); unsupported.extend(bad)
        elif kind == "Code":
            push(items, content[1], active)
        elif kind == "Quoted":
            quote = ('“', '”') if content[0].get("t") == "DoubleQuote" else ("‘", "’")
            push(items, quote[0], active)
            nested, bad = inline_items(content[1], active)
            items.extend(nested); unsupported.extend(bad); push(items, quote[1], active)
        elif kind in {"Span", "Cite"}:
            nested_content = content[1] if isinstance(content, list) and len(content) > 1 else []
            nested, bad = inline_items(nested_content, active)
            items.extend(nested); unsupported.extend(bad)
        elif kind == "Link":
            attr, label, target = content
            text_items, bad = inline_items(label, active)
            text = "".join(item.get("text", "") for item in text_items)
            link = {"type": "hyperlink", "text": text, "props": dict(active)}
            if target[0].startswith("#"):
                link["anchor"] = target[0][1:]
            else:
                link["url"] = target[0]
            if target[1]:
                link["tooltip"] = target[1]
            items.append(link); unsupported.extend(bad)
        elif kind == "Math":
            mode = content[0].get("t") if isinstance(content[0], dict) else str(content[0])
            tex = content[1].strip()
            if re.search(r"\\tag\s*\{", tex):
                unsupported.append("equation-number-tag")
            items.append({"type": "equation", "mode": "display" if mode == "DisplayMath" else "inline",
                          "formula": tex})
        elif kind == "Image":
            target = content[2]
            items.append({"type": "picture", "src": target[0], "alt": "".join(
                item.get("text", "") for item in inline_items(content[1], active)[0])})
        elif kind == "RawInline":
            raw = str(content[1]).strip().lower()
            if raw in RAW_TOGGLE:
                key, value = RAW_TOGGLE[raw]
                active[key] = value
            elif raw in RAW_CLOSE:
                active.pop(RAW_CLOSE[raw], None)
            elif raw not in {"<br>", "<br/>", "<br />"}:
                unsupported.append(f"raw-inline:{content[0]}:{raw[:40]}")
        else:
            unsupported.append(f"inline:{kind}")
    return items, unsupported


def table_rows(block: dict) -> list[list[str]]:
    content = block["c"]
    head, bodies, foot = content[3], content[4], content[5]
    raw_rows = list(head[1])
    for section in bodies:
        raw_rows += list(section[2]) + list(section[3])
    raw_rows += list(foot[1])
    rows: list[list[str]] = []
    for row in raw_rows:
        cells = []
        for cell in row[1]:
            pieces = []
            for sub in cell[4]:
                if sub.get("t") in {"Para", "Plain"}:
                    values, bad = inline_items(sub["c"])
                    if bad or any(item["type"] != "run" for item in values):
                        raise FidelityError("table cell contains unsupported inline structure", "UNSUPPORTED")
                    pieces.append("".join(item["text"] for item in values))
                else:
                    raise FidelityError(f"table cell contains unsupported block {sub.get('t')}", "UNSUPPORTED")
            cells.append("\n".join(pieces))
        if cells:
            rows.append(cells)
    if rows and len({len(row) for row in rows}) != 1:
        raise FidelityError("merged/irregular tables are outside strict V2 scope", "UNSUPPORTED")
    return rows


class Builder:
    def __init__(self, p_base: int, t_base: int, content_dir: Path,
                 anchor: dict | None = None, template: Path | None = None) -> None:
        self.p = p_base
        self.t = t_base
        self.content_dir = content_dir
        self.template = template
        self.anchor = anchor or {"xpath": "//w:body", "action": "append"}
        self.operations: list[dict] = []
        self.expected: list[dict] = []
        self.unsupported: list[str] = []

    def preserved(self, region: dict) -> None:
        """Replay a captured field region as one recorded raw operation."""
        self.operations.append({"command": "raw-set", "part": "/document",
                                "xpath": self.anchor["xpath"], "action": self.anchor["action"],
                                "xml": region["xml"],
                                "provenance": {
                                    "sourceOrdinals": [region["startOrdinal"], region["endOrdinal"]],
                                    "xmlSha256": region["xmlSha256"],
                                    "reason": "multi-element Word field region has no typed writer"}})
        for offset, text in enumerate(region["texts"], 1):
            self.p += 1
            self.expected.append({
                "kind": "preserved", "blockId": f"preserved-{region['startOrdinal']}"
                f"-{region['endOrdinal']}#{offset}",
                "path": f"/body/p[{self.p}]", "paragraphOrdinal": self.p,
                "sourceOrdinal": region["startOrdinal"] + offset - 1, "text": text})

    def structural(self, source_path: str, write: dict, breaks: list[str]) -> None:
        """An empty or break-only template paragraph is furniture, not content."""
        props = wire_props(write.get("paragraph", {}))
        props["style"] = write.get("baseStyle", {}).get("id") or "Normal"
        self.operations.append({"command": "add", "parent": "/body", "type": "paragraph",
                                "props": props})
        self.p += 1
        path = f"/body/p[{self.p}]"
        mark = wire_props(write.get("run", {}))
        if mark:
            # An empty paragraph carries its face on the paragraph mark, and that mark decides
            # how tall the blank line is. Setting run properties on a run-less paragraph is how
            # OfficeCLI writes w:pPr/w:rPr.
            self.operations.append({"command": "set", "path": path, "props": mark})
        for break_type in breaks:
            self.operations.append({"command": "add", "parent": path, "type": "pagebreak",
                                    "props": {"type": break_type}})
        self.expected.append({
            "kind": "paragraph", "blockId": f"structural:{source_path}", "path": path,
            "paragraphOrdinal": self.p, "recipe": None,
            "baseStyle": write.get("baseStyle", {"id": "Normal", "name": "Normal"}),
            "paragraph": {**props, **mark}, "effective": expected_effective(write), "runs": [],
            "breaks": list(breaks)})

    def bookmarks(self, path: str, names: list[str]) -> None:
        for name in names:
            self.operations.append({"command": "add", "parent": path, "type": "bookmark",
                                    "props": {"name": name}})

    def paragraph(self, block_id: str, recipe: dict, items: list[dict], extra: dict | None = None,
                  write: dict | None = None, assets: list[dict] | None = None,
                  bookmarks: list[str] | None = None, links: list[dict] | None = None) -> None:
        source = write or recipe["write"]
        props = wire_props(source["paragraph"])
        props.update(extra or {})
        base = (write or recipe).get("baseStyle", {})
        base_style = base.get("id")
        if not base_style:
            raise FidelityError(f"recipe {recipe['id']} has no base style", "UNSUPPORTED")
        props["style"] = base_style
        self.operations.append({"command": "add", "parent": "/body", "type": "paragraph", "props": props})
        self.p += 1
        path = f"/body/p[{self.p}]"
        expected_runs = []
        hyperlink_index = 0
        run_index = 0
        widths = {asset["file"]: asset for asset in (assets or []) if asset.get("widthCm")}
        for item in items:
            if item["type"] == "break":
                self.operations.append({"command": "add", "parent": path, "type": "pagebreak",
                                        "props": {"type": item.get("breakType", "textWrapping")}})
                run_index += 1
                expected_runs.append({"type": "break",
                                      "breakType": item.get("breakType", "textWrapping")})
            elif item["type"] == "run":
                run_props = (wire_props(item["props"]) if item.get("authoritative")
                             else wire_props(source["run"]))
                if not item.get("authoritative"):
                    run_props.update(item.get("props", {}))
                run_props["text"] = item["text"]
                self.operations.append({"command": "add", "parent": path, "type": "run", "props": run_props})
                run_index += 1
                expected_runs.append({"type": "run", "text": item["text"],
                                      "format": {key: value for key, value in run_props.items()
                                                 if key != "text"},
                                      "effective": item.get("effective")})
            elif item["type"] == "equation":
                self.operations.append({"command": "add", "parent": path, "type": "equation",
                                        "props": {"mode": "inline", "formula": item["formula"]}})
                run_index += 1
                expected_runs.append({"type": "equation", "formula": item["formula"]})
            elif item["type"] == "hyperlink":
                hyperlink_index += 1
                link_props = {key: item[key] for key in ("url", "anchor", "tooltip") if item.get(key)}
                link_props["text"] = item["text"]
                self.operations.append({"command": "add", "parent": path, "type": "hyperlink", "props": link_props})
                run_props = (wire_props(item["props"]) if item.get("authoritative")
                             else wire_props(source["run"]))
                if not item.get("authoritative"):
                    run_props.update(item.get("props", {}))
                self.operations.append({"command": "set", "path": f"{path}/hyperlink[{hyperlink_index}]/r[1]",
                                        "props": run_props})
                expected_runs.append({"type": "hyperlink", "text": item["text"], "target": link_props,
                                      "format": run_props})
            elif item["type"] == "picture":
                asset_path = (self.content_dir / item["src"]).resolve()
                if not asset_path.is_file():
                    raise FidelityError(f"image does not exist: {asset_path}", "UNSUPPORTED")
                asset = widths.get(Path(item["src"]).name)
                if not asset:
                    raise FidelityError(
                        f"no measured display size for {item['src']}; strict mode refuses to guess",
                        "UNSUPPORTED")
                picture_props = {"src": str(asset_path), "alt": item.get("alt", ""),
                                 "width": f"{asset['widthCm']}cm"}
                if asset.get("heightCm"):
                    picture_props["height"] = f"{asset['heightCm']}cm"
                self.operations.append({"command": "add", "parent": path, "type": "picture",
                                        "props": picture_props})
                run_index += 1
                measured_props = wire_props(item.get("props") or {})
                if measured_props:
                    # `add picture` cannot carry run formatting, and the run a picture sits in
                    # still has a measured face in the template.
                    self.operations.append({"command": "set", "path": f"{path}/r[{run_index}]",
                                            "props": measured_props})
                expected_runs.append({"type": "picture", "src": str(asset_path),
                                      "width": picture_props["width"],
                                      "runFormat": measured_props})
        raw_links = []
        for index, link in enumerate(links or [], 1):
            if index > hyperlink_index or not link.get("runProperties"):
                continue
            xpath = f"//w:body/w:p[{self.p}]/w:hyperlink[{index}]/w:r/w:rPr"
            self.operations.append({
                "command": "raw-set", "part": "/document", "xpath": xpath,
                "action": "replace", "xml": link["runProperties"],
                "provenance": {"reason": "officecli writes a direct colour and underline on a "
                                         "hyperlink run; the template inherits them from the "
                                         "Hyperlink character style",
                               "target": link.get("target")}})
            raw_links.append({"index": index, "xpath": xpath,
                              "xmlSha256": xml_signature(link["runProperties"])})
        if raw_links:
            # The typed expectation no longer describes these runs, so the readback test for the
            # fallback is an XML comparison instead of a per-character property comparison.
            link_ordinal = 0
            for item in expected_runs:
                if item.get("type") != "hyperlink":
                    continue
                link_ordinal += 1
                if any(entry["index"] == link_ordinal for entry in raw_links):
                    item["format"] = {}
                    item["rawRunProperties"] = next(entry for entry in raw_links
                                                    if entry["index"] == link_ordinal)
        if bookmarks:
            self.bookmarks(path, bookmarks)
        self.expected.append({
            "kind": "paragraph", "blockId": block_id, "path": path,
            "paragraphOrdinal": self.p, "recipe": recipe["id"],
            "baseStyle": base, "paragraph": props,
            "effective": expected_effective(write) if write else recipe.get("effective", {}),
            "runs": expected_runs,
            "rawRunProperties": raw_links
        })

    def display_equation(self, block_id: str, formula: str) -> None:
        self.operations.append({"command": "add", "parent": "/body", "type": "equation",
                                "props": {"mode": "display", "formula": formula}})
        self.expected.append({"kind": "equation", "blockId": block_id, "formula": formula})

    def table(self, block_id: str, recipe: dict, rows: list[list[str]],
              write: dict | None = None) -> None:
        if not rows:
            raise FidelityError("empty table is outside strict V2 scope", "UNSUPPORTED")
        measured_cells = (write or {}).get("cells") or {}
        props = wire_props((write or {}).get("table") or recipe.get("tableWrite", {}))
        props.update({"rows": str(len(rows)), "cols": str(len(rows[0]))})
        if not write and recipe.get("baseStyle", {}).get("id"):
            props["style"] = recipe["baseStyle"]["id"]
        self.operations.append({"command": "add", "parent": "/body", "type": "table", "props": props})
        self.t += 1
        path = f"/body/tbl[{self.t}]"
        expected_cells = []
        for row_index, row in enumerate(rows, 1):
            for col_index, text in enumerate(row, 1):
                cell_path = f"{path}/tr[{row_index}]/tc[{col_index}]"
                measured = measured_cells.get(f"{row_index},{col_index}")
                if measured is not None:
                    # Column-majority recipes cannot express a single highlighted row, so a
                    # self-reconstruction writes each cell from its own measurement.
                    cell_props = wire_props(measured.get("cell", {}))
                    cell_props["text"] = text
                    self.operations.append({"command": "set", "path": cell_path,
                                            "props": cell_props})
                    inner = measured.get("paragraph")
                    if inner:
                        inner_props = wire_props({**inner.get("paragraph", {}),
                                                  **inner.get("run", {})})
                        inner_props["style"] = inner.get("baseStyle", {}).get("id") or "Normal"
                        self.operations.append({"command": "set", "path": cell_path + "/p[1]",
                                                "props": inner_props})
                    expected_cells.append({"path": cell_path, "row": row_index,
                                           "column": col_index, "text": text,
                                           "measured": measured.get("cell", {}),
                                           "measuredParagraph": inner})
                    continue
                self.operations.append({"command": "set", "path": cell_path,
                                        "props": {"text": text}})
                group = "headerByColumn" if row_index == 1 else "bodyByColumn"
                cell_recipe = recipe.get("cellRecipes", {}).get(group, {}).get(str(col_index))
                if not cell_recipe:
                    raise FidelityError(f"table recipe {recipe['id']} has no {group} column {col_index}",
                                        "UNSUPPORTED")
                cell_props = wire_props({**cell_recipe["write"]["paragraph"],
                                         **cell_recipe["write"]["run"]})
                cell_props["style"] = cell_recipe["baseStyle"]["id"]
                self.operations.append({"command": "set", "path": cell_path + "/p[1]",
                                        "props": cell_props})
                expected_cells.append({"path": cell_path, "row": row_index, "column": col_index,
                                       "text": text, "recipe": cell_recipe})
        properties = (write or {}).get("properties")
        if properties:
            for name in ("tblPr", "tblGrid"):
                fragment = properties["xml"].get(name)
                if not fragment:
                    continue
                self.operations.append({
                    "command": "raw-set", "part": "/document",
                    "xpath": f"//w:body/w:tbl[{self.t}]/w:{name}", "action": "replace",
                    "xml": fragment,
                    "provenance": {"sourceTable": properties["sourceOrdinal"],
                                   "xmlSha256": properties["xmlSha256"],
                                   "reason": "officecli add table forces its own tblBorders and "
                                             "writes only w:val on tblLook"}})
        self.expected.append({"kind": "table", "blockId": block_id, "path": path,
                              "recipe": recipe["id"], "props": props, "rows": rows,
                              "tableExpected": (write or {}).get("table")
                              or recipe.get("tableDirect", {}),
                              "tableProperties": properties, "cells": expected_cells})


def expected_effective(write: dict) -> dict:
    """What the reconstruction must resolve to: the measured effective face, plus every
    effective value the direct properties themselves establish."""
    effective = dict(write.get("effective", {}))
    run = write.get("run", {})
    for key, direct in EFFECTIVE_FROM_DIRECT.items():
        if key not in effective and run.get(direct) is not None:
            effective[key] = run[direct]
    return effective


def list_items(block: dict, depth: int = 0) -> list[tuple[list, str, int, int | None]]:
    kind = block["t"]
    raw_items = block["c"] if kind == "BulletList" else block["c"][1]
    start = None if kind == "BulletList" else int(block["c"][0][0])
    output = []
    for item in raw_items:
        inlines: list = []
        nested: list[dict] = []
        for sub in item:
            if sub.get("t") in {"Para", "Plain"}:
                inlines.extend(sub["c"])
            elif sub.get("t") in {"BulletList", "OrderedList"}:
                nested.append(sub)
            else:
                raise FidelityError(f"list item contains unsupported block {sub.get('t')}", "UNSUPPORTED")
        output.append((inlines, "bullet" if kind == "BulletList" else "ordered", depth, start))
        start = None
        for child in nested:
            output.extend(list_items(child, depth + 1))
    return output


def compile_plan(template: Path, content: Path, profile: dict, blocks_doc: dict,
                 binding_doc: dict, mode: str, qualification: dict | None = None,
                 allow_unqualified: bool = False, self_reconstruction: bool = False) -> dict:
    issues: list[dict] = []
    if profile["template"]["sha256"] != sha256(template):
        issues.append({"type": "template-sha-mismatch"})
    if blocks_doc["content"]["sha256"] != sha256(content):
        issues.append({"type": "content-sha-mismatch"})
    if binding_doc["contentSha256"] != blocks_doc["content"]["sha256"]:
        issues.append({"type": "binding-content-mismatch"})
    if profile["support"]["status"] != "SUPPORTED":
        issues.extend({"type": "unsupported-template", "reason": reason}
                      for reason in profile["support"].get("reasons", []))
    qualified = bool(qualification and qualification.get("qualified")
                     and qualification.get("template", {}).get("sha256") == sha256(template))
    if mode == "strict-fidelity" and not qualified and not allow_unqualified and not self_reconstruction:
        issues.append({"type": "unqualified-template",
                       "reason": "strict delivery requires accepted self-reconstruction"})
    binding_issues = binding_contract_issues(profile, blocks_doc, binding_doc)
    if allow_unqualified:
        # The experimental benchmark path is capped at LIMITED, so a blanket confirmation is
        # recorded rather than fatal. Strict delivery still requires a per-block review.
        binding_issues = [issue for issue in binding_issues
                          if issue["type"] != "blanket-confirmed-binding"]
    issues.extend(binding_issues)
    by_binding = {item["blockId"]: item for item in binding_doc["bindings"]}
    for block in blocks_doc["blocks"]:
        binding = by_binding.get(block["id"])
        if not binding:
            continue  # Reported by binding_contract_issues with duplicate-safe accounting.
        elif binding["state"] == "unsupported":
            issues.append({"type": "unsupported-block", "blockId": block["id"], "reason": binding.get("reason")})
    status = "UNSUPPORTED" if any(item["type"].startswith("unsupported") for item in issues) else "REJECT"
    if issues:
        return make_plan_shell(template, content, profile, blocks_doc, binding_doc, mode,
                               status, issues, [], [], qualified, allow_unqualified, self_reconstruction)
    doomed, p_base, t_base = body_paths(template)
    builder = Builder(p_base, t_base, content.parent, body_anchor(template), template)
    builder.operations.extend({"command": "remove", "path": path} for path in doomed)
    regions: list[dict] = []
    sequence = binding_doc.get("sequence")
    if sequence:
        by_id = {block["id"]: block for block in blocks_doc["blocks"]}
        for item in sequence:
            if item["kind"] == "preserved":
                region = preserved_region(template, item["startOrdinal"], item["endOrdinal"])
                regions.append({key: region[key] for key in
                                ("startOrdinal", "endOrdinal", "paragraphs", "xmlSha256",
                                 "instructions")})
                builder.preserved(region)
            elif item["kind"] == "structural":
                builder.structural(item.get("sourcePath", "?"), item.get("write") or {},
                                   list(item.get("breaks") or []))
            else:
                block = by_id.get(item["blockId"])
                if block is None:
                    issues.append({"type": "sequence-block-missing", "blockId": item["blockId"]})
                    continue
                emit_block(builder, block, by_binding[block["id"]], profile, issues)
    else:
        for block in blocks_doc["blocks"]:
            emit_block(builder, block, by_binding[block["id"]], profile, issues)
    if issues:
        return make_plan_shell(template, content, profile, blocks_doc, binding_doc, mode,
                               "UNSUPPORTED", issues, [], [], qualified, allow_unqualified,
                               self_reconstruction)
    return make_plan_shell(template, content, profile, blocks_doc, binding_doc, mode,
                           "READY", [], builder.operations, builder.expected, qualified,
                           allow_unqualified, self_reconstruction, regions)


def measured_inline_items(inline: list[dict]) -> list[dict]:
    """Builder items whose formatting is the measurement, not the Markdown."""
    items: list[dict] = []
    for item in inline:
        kind = item["type"]
        if kind == "run":
            items.append({"type": "run", "text": item["text"], "props": item["props"],
                          "effective": item.get("effective"), "authoritative": True})
        elif kind == "hyperlink":
            link = {"type": "hyperlink", "text": item["text"], "props": item["props"],
                    "authoritative": True}
            if item.get("url"):
                link["url"] = item["url"]
            elif item.get("anchor"):
                link["anchor"] = item["anchor"]
            items.append(link)
        elif kind == "picture":
            items.append({"type": "picture", "src": item["src"], "alt": item.get("alt", ""),
                          "props": item.get("props") or {}})
        elif kind == "break":
            items.append({"type": "break", "breakType": item.get("breakType", "textWrapping")})
    return items


def emit_block(builder: Builder, block: dict, binding: dict, profile: dict,
               issues: list[dict]) -> None:
    """Turn one bound content block into operations, using the block's measured formatting
    when the binding carries it and the reusable recipe otherwise."""
    if binding["state"] == "ignored":
        return
    recipe = profile["recipes"][binding["recipe"]]
    write = binding.get("write")
    assets, bookmarks = binding.get("assets") or [], binding.get("bookmarks") or []
    links = binding.get("links") or []
    kind, ast = block["kind"], block["ast"]
    if kind in {"Para", "Plain", "Header"}:
        inlines = ast["c"][2] if kind == "Header" else ast["c"]
        if (write or {}).get("inline") is not None:
            items, bad = measured_inline_items(write["inline"]), []
        else:
            items, bad = inline_items(inlines)
        if any(item["type"] == "equation" for item in items) \
                and not profile.get("inventory", {}).get("equations"):
            # Strict mode copies typography, it does not invent it. A template with no equation
            # of its own offers nothing to measure, so the writer default would be a guess.
            issues.append({"type": "unsupported-equation", "blockId": block["id"],
                           "reason": "the template has no equation exemplar to measure"})
            return
        if bad:
            issues.extend({"type": "unsupported-inline", "blockId": block["id"], "reason": reason}
                          for reason in bad)
            return
        if len(items) == 1 and items[0]["type"] == "equation" and items[0]["mode"] == "display":
            builder.display_equation(block["id"], items[0]["formula"])
        else:
            builder.paragraph(block["id"], recipe, items, None, write, assets, bookmarks, links)
    elif kind in {"BulletList", "OrderedList"}:
        for inlines, list_style, depth, start in list_items(ast):
            items, bad = inline_items(inlines)
            if bad:
                issues.extend({"type": "unsupported-inline", "blockId": block["id"],
                               "reason": reason} for reason in bad)
                continue
            extra = {"listStyle": list_style, "numLevel": str(depth)}
            source = write or recipe.get("write", {})
            if source.get("paragraph", {}).get("numId") is not None:
                # Reuse the template's measured numbering. listStyle would create
                # a fresh numId and discard the exemplar geometry.
                extra.pop("listStyle", None)
            if start is not None:
                extra["start"] = str(start)
            builder.paragraph(block["id"], recipe, items, extra, write, assets, bookmarks, links)
    elif kind == "Table":
        if write is not None and binding.get("sourcePath"):
            found = re.search(r"/tbl\[(\d+)\]", binding["sourcePath"])
            if found:
                write = {**write,
                         "properties": table_property_xml(builder.template, int(found.group(1)))}
        builder.table(block["id"], recipe, table_rows(ast), write)
    else:
        issues.append({"type": "unsupported-block", "blockId": block["id"], "reason": kind})


def binding_contract_issues(profile: dict, blocks_doc: dict, binding_doc: dict) -> list[dict]:
    """Reject structural and semantic binding defects before any write operation."""
    issues: list[dict] = []
    block_ids = [item["id"] for item in blocks_doc.get("blocks", [])]
    bindings = binding_doc.get("bindings", [])
    bound_ids = [item.get("blockId") for item in bindings]
    for block_id in block_ids:
        count = bound_ids.count(block_id)
        if count == 0:
            issues.append({"type": "missing-binding", "blockId": block_id})
        elif count > 1:
            issues.append({"type": "duplicate-binding", "blockId": block_id, "count": count})
    for binding in bindings:
        block_id = binding.get("blockId")
        if block_id not in block_ids:
            issues.append({"type": "orphan-binding", "blockId": block_id})
        if binding.get("state") != "bound":
            continue
        if not binding.get("verified"):
            issues.append({"type": "unverified-binding", "blockId": block_id})
        elif binding.get("verification") != "reviewed":
            issues.append({"type": "blanket-confirmed-binding", "blockId": block_id,
                           "verification": binding.get("verification")})
        recipe_id = binding.get("recipe")
        role_id = binding.get("role")
        if recipe_id not in profile.get("recipes", {}):
            issues.append({"type": "missing-recipe", "blockId": block_id, "recipe": recipe_id})
            continue
        role = profile.get("roles", {}).get(role_id)
        if not role:
            issues.append({"type": "unknown-semantic-role", "blockId": block_id, "role": role_id})
        elif role.get("recipe") != recipe_id:
            issues.append({"type": "semantic-recipe-mismatch", "blockId": block_id,
                           "role": role_id, "want": role.get("recipe"), "have": recipe_id})
    blocking_binding_types = {"required-role-unclaimed", "missing-profile-role", "duplicate-binding"}
    for issue in binding_doc.get("issues", []):
        if issue.get("type") in blocking_binding_types:
            issues.append({"type": "binding-artifact-issue", "issue": issue})
    return issues


def make_plan_shell(template: Path, content: Path, profile: dict, blocks_doc: dict,
                    binding_doc: dict, mode: str, status: str, issues: list,
                    operations: list, expected: list, qualified: bool,
                    allow_unqualified: bool, self_reconstruction: bool,
                    regions: list | None = None) -> dict:
    value = {
        "schema": "officecli-plan-v1", "mode": mode, "compileStatus": status,
        "inputs": {
            "template": {"path": str(template.resolve()), "sha256": sha256(template)},
            "content": {"path": str(content.resolve()), "sha256": sha256(content)},
            "profileSha256": stable_hash(profile, 64), "bindingSha256": stable_hash(binding_doc, 64),
            "blocksSha256": stable_hash(blocks_doc, 64)
        },
        "execution": {"engine": "officecli batch", "atomic": True,
                      "packageStrategy": "copy-template-then-replay"},
        "qualification": {"qualified": qualified,
                          "experimentalOverride": bool(allow_unqualified and not qualified),
                          "purpose": "self-reconstruction" if self_reconstruction else "content-build",
                          "deliveryEligible": bool(qualified or mode != "strict-fidelity")},
        "expectedPackage": {
            "sections": profile.get("inventory", {}).get("sections", {}),
            "preservedPartSha256": preserved_part_hashes(template),
            "preservedRegions": regions or [],
            **expected_fields(template, regions or [])
        },
        "operations": operations, "expectedReadback": expected, "issues": issues
    }
    value["planSha256"] = stable_hash(value, 64)
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--content", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--blocks", required=True, type=Path)
    parser.add_argument("--binding", required=True, type=Path)
    parser.add_argument("--mode", choices=("strict-fidelity", "normalized-styles"),
                        default="strict-fidelity")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--qualification", type=Path,
                        help="accepted template-qualification-v1 artifact")
    parser.add_argument("--allow-unqualified", action="store_true",
                        help="experimental performance run; output is never delivery-eligible")
    parser.add_argument("--self-reconstruction", action="store_true",
                        help="qualification candidate; verifier may PASS but output is not deliverable content")
    args = parser.parse_args()
    plan = compile_plan(args.template, args.content, load_json(args.profile),
                        load_json(args.blocks), load_json(args.binding), args.mode,
                        load_json(args.qualification) if args.qualification else None,
                        args.allow_unqualified, args.self_reconstruction)
    write_json(args.out, plan)
    print(f"PLAN wrote {args.out}: status={plan['compileStatus']} operations={len(plan['operations'])} "
          f"expected={len(plan['expectedReadback'])} sha={plan['planSha256'][:16]}")
    for issue in plan["issues"]:
        print("  ISSUE " + str(issue))
    return 0 if plan["compileStatus"] == "READY" else (3 if plan["compileStatus"] == "UNSUPPORTED" else 2)


if __name__ == "__main__":
    raise SystemExit(main())
