#!/usr/bin/env python3
"""Extract a template's own content as reviewable Markdown plus an ordered body sequence.

Self-reconstruction must not re-use another manuscript's selectors, and it must not invent
formatting. This extractor walks the template body in order and emits, for every element, either
a content block, an explicitly structural element, or a preserved field region -- each carrying
the formatting measured from its own source paragraph and the evidence a reviewer needs.
Nothing here marks a binding verified.
"""

from __future__ import annotations

import argparse
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from common import FidelityError, load_json, normalize_color, officecli_json, sha256, write_json
from extract_profile_v2 import (ALIASES, PARAGRAPH_PROPERTIES, RUN_PROPERTIES,
                                normalized_format, unanimous)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
PACKAGE_RELS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EMU_PER_CM = 360000
PUNCTUATION = set("\\`*_{}[]()>#+-.!|~^$&<\"'@%:;,/?=")
TABLE_WRITE_KEYS = ("align", "indent", "cellSpacing", "layout", "tblLook", "rowBandSize",
                    "colBandSize", "width", "colWidths", "direction", "style")
CELL_WRITE_KEYS = ("width", "font", "size", "bold", "italic", "underline", "strike", "color",
                   "highlight", "fill", "align", "valign", "nowrap", "hideMark",
                   "padding.top", "padding.bottom", "padding.left", "padding.right")
BORDER_SIDES = ("top", "bottom", "left", "right")
EFFECTIVE_FALLBACK = {
    "font.latin": "effective.font.ascii", "font.ea": "effective.font.eastAsia",
    "font.cs": "effective.font.cs", "size": "effective.size", "color": "effective.color"
}
IGNORED_RUN_CHILDREN = {W + "rPr", W + "lastRenderedPageBreak", W + "noBreakHyphen",
                        W + "softHyphen", W + "annotationRef", W + "commentReference"}
IGNORED_PARAGRAPH_CHILDREN = {W + "pPr", W + "bookmarkStart", W + "bookmarkEnd", W + "proofErr",
                              W + "commentRangeStart", W + "commentRangeEnd"}
NAMESPACES = (
    ("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main"),
    ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"),
    ("m", "http://schemas.openxmlformats.org/officeDocument/2006/math"),
    ("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"),
    ("a", "http://schemas.openxmlformats.org/drawingml/2006/main"),
    ("pic", "http://schemas.openxmlformats.org/drawingml/2006/picture"),
    ("w14", "http://schemas.microsoft.com/office/word/2010/wordml")
)


def escape(text: str) -> str:
    """Escape every ASCII punctuation mark; Pandoc reads each one back as the literal character."""
    return "".join("\\" + char if char in PUNCTUATION else char for char in text)


def toggle(properties: ET.Element | None, tag: str) -> bool:
    if properties is None:
        return False
    node = properties.find(W + tag)
    return node is not None and node.get(W + "val", "true") not in {"false", "0"}


def relationship_targets(archive: zipfile.ZipFile) -> dict[str, str]:
    if "word/_rels/document.xml.rels" not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
    return {node.get("Id"): node.get("Target", "")
            for node in root.iter(PACKAGE_RELS + "Relationship")}


def picture_asset(drawing: ET.Element, targets: dict[str, str], media_dir: Path,
                  archive: zipfile.ZipFile) -> dict:
    blip = next(drawing.iter(A + "blip"), None)
    extent = next(drawing.iter(WP + "extent"), None)
    embed = blip.get(R + "embed") if blip is not None else None
    target = targets.get(embed, "")
    part = target if target.startswith("word/") else "word/" + target.lstrip("/")
    if not target or part not in archive.namelist():
        raise FidelityError(f"picture relationship {embed!r} has no package part", "UNSUPPORTED")
    media_dir.mkdir(parents=True, exist_ok=True)
    name = Path(part).name
    (media_dir / name).write_bytes(archive.read(part))
    docpr = next(drawing.iter(WP + "docPr"), None)
    return {
        "part": part, "file": name,
        # Alt text can carry newlines; inside a Markdown image they would split the paragraph.
        "alt": re.sub(r"\s+", " ", (docpr.get("descr") or "")).strip() if docpr is not None else "",
        "widthCm": round(int(extent.get("cx")) / EMU_PER_CM, 4) if extent is not None else None,
        "heightCm": round(int(extent.get("cy")) / EMU_PER_CM, 4) if extent is not None else None
    }


def segments(paragraph: ET.Element, targets: dict[str, str], media_dir: Path,
             archive: zipfile.ZipFile) -> tuple[list[dict], list[dict], list[dict], list[str]]:
    """Flatten a paragraph into ordered inline segments before any Markdown is written."""
    items: list[dict] = []
    assets: list[dict] = []
    links: list[dict] = []
    unsupported: list[str] = []

    def add_text(text: str, bold: bool, italic: bool, link: str | None) -> None:
        if text:
            items.append({"type": "text", "text": text, "bold": bold,
                          "italic": italic, "link": link})

    def walk_run(run: ET.Element, link: str | None) -> None:
        properties = run.find(W + "rPr")
        bold, italic = toggle(properties, "b"), toggle(properties, "i")
        for child in run:
            if child.tag == W + "t":
                add_text(child.text or "", bold, italic, link)
            elif child.tag == W + "tab":
                add_text("\t", bold, italic, link)
            elif child.tag == W + "br":
                # A page break is not a line break: it moves the following content to a new
                # page, so the reconstruction has to reproduce the type, not just the break.
                items.append({"type": "break",
                              "breakType": child.get(W + "type") or "textWrapping"})
            elif child.tag == W + "drawing":
                asset = picture_asset(child, targets, media_dir, archive)
                assets.append(asset)
                items.append({"type": "picture", "asset": asset})
            elif child.tag not in IGNORED_RUN_CHILDREN:
                unsupported.append("run-child:" + child.tag.replace(W, "w:"))

    for child in paragraph:
        if child.tag == W + "r":
            walk_run(child, None)
        elif child.tag == W + "hyperlink":
            anchor, rel = child.get(W + "anchor"), child.get(R + "id")
            destination = targets.get(rel, "") if rel else ("#" + anchor if anchor else "")
            if not destination:
                unsupported.append("hyperlink-without-target")
            runs = child.findall(W + "r")
            first = runs[0].find(W + "rPr") if runs else None
            # OfficeCLI always writes a direct colour and underline on a hyperlink run, so the
            # source run properties are carried for a recorded raw replacement.
            links.append({"target": destination,
                          "runProperties": ET.tostring(first, encoding="unicode")
                          if first is not None else None})
            for run in runs:
                walk_run(run, destination or None)
        elif child.tag not in IGNORED_PARAGRAPH_CHILDREN:
            unsupported.append("paragraph-child:" + child.tag.replace(W, "w:"))
    return items, assets, links, unsupported


def merge_text(items: list[dict]) -> list[dict]:
    """Word splits a sentence into runs freely; two emphasis spans in a row are not the same
    thing as one, so neighbours that share a format are joined before any mark is written."""
    merged: list[dict] = []
    for item in items:
        last = merged[-1] if merged else None
        if item["type"] == "text" and last is not None and last["type"] == "text" \
                and (last["bold"], last["italic"], last["link"]) \
                == (item["bold"], item["italic"], item["link"]):
            last["text"] += item["text"]
        else:
            merged.append(dict(item))
    return merged


def render(items: list[dict], media_prefix: str) -> str:
    """Markdown for one paragraph. Emphasis marks never straddle the spaces around them."""
    pieces: list[str] = []
    for item in merge_text(items):
        if item["type"] == "break":
            pieces.append("\\\n")
        elif item["type"] == "picture":
            pieces.append(f"![{escape(item['asset']['alt'])}]({media_prefix}{item['asset']['file']})")
            continue
        elif item["type"] == "text":
            text = item["text"]
            core = text.strip(" ")
            if not core:
                pieces.append(text)
                continue
            lead = text[:len(text) - len(text.lstrip(" "))]
            trail = text[len(text.rstrip(" ")):]
            marks = ("**" if item["bold"] else "") + ("*" if item["italic"] else "")
            body = marks + escape(core) + marks[::-1]
            if item["link"]:
                body = f"[{body}]({item['link']})"
            pieces.append(lead + body + trail)
    return "".join(pieces).strip()


def plain_of(items: list[dict]) -> str:
    """The text Pandoc will read back: segment text plus picture alt, no markup, no escapes."""
    pieces = []
    for item in items:
        if item["type"] == "text":
            pieces.append(item["text"])
        elif item["type"] == "break":
            pieces.append(" ")
        elif item["type"] == "picture":
            pieces.append(item["asset"]["alt"])
    return re.sub(r"\s+", " ", "".join(pieces)).strip()


def table_markdown(table: ET.Element) -> tuple[str, list[list[str]], list[str]]:
    rows: list[list[str]] = []
    unsupported: list[str] = []
    for row in table.findall(W + "tr"):
        cells: list[str] = []
        for cell in row.findall(W + "tc"):
            span = cell.find(W + "tcPr/" + W + "gridSpan")
            if span is not None and span.get(W + "val") not in {None, "1"}:
                unsupported.append("merged-cell")
            text = " ".join(
                "".join(node.text or "" for node in child.iter(W + "t")).strip()
                for child in cell.findall(W + "p"))
            cells.append(re.sub(r"\s+", " ", text).strip())
        if cells:
            rows.append(cells)
    if not rows:
        return "", [], ["empty-table"]
    if len({len(row) for row in rows}) != 1:
        unsupported.append("irregular-row-width")
    escaped = [[escape(cell) for cell in row] for row in rows]
    lines = ["| " + " | ".join(escaped[0]) + " |", "|" + "---|" * len(escaped[0])]
    lines += ["| " + " | ".join(row) + " |" for row in escaped[1:]]
    return "\n".join(lines), rows, unsupported


def measured_inline(measured: dict, assets: list[dict], media_prefix: str) -> list[dict]:
    """The paragraph's inline content exactly as measured.

    Markdown carries bold and italic and nothing else, so a paragraph whose label is bold and
    whose body is italic in a different colour cannot be rebuilt from the Markdown alone. For a
    self-reconstruction the measured run sequence is authoritative and the Markdown only has to
    agree about the text.
    """
    inline: list[dict] = []
    picture_index = 0
    for child in measured.get("children", []):
        kind = child.get("type")
        raw = child.get("format") or {}
        props = {key: value for key, value in normalized_format(raw).items()
                 if key in RUN_PROPERTIES}
        if kind == "run":
            text = child.get("text") or ""
            if not text:
                continue
            item = {"type": "run", "text": text, "props": props,
                    "effective": {key: normalize_color(value) for key, value in raw.items()
                                  if key.startswith("effective.") and not key.endswith(".src")}}
            if raw.get("isHyperlink"):
                item["type"] = "hyperlink"
                item["url"] = raw.get("url")
                item["anchor"] = raw.get("anchor")
            inline.append(item)
        elif kind == "picture":
            asset = assets[picture_index] if picture_index < len(assets) else None
            picture_index += 1
            if asset:
                inline.append({"type": "picture", "src": media_prefix + asset["file"],
                               "alt": asset["alt"], "widthCm": asset["widthCm"],
                               "heightCm": asset["heightCm"], "props": props})
        elif kind == "break":
            inline.append({"type": "break",
                           "breakType": raw.get("breakType", "textWrapping")})
    return inline


def measured_write(measured: dict) -> dict:
    """The direct formatting this very paragraph carries -- never a cluster majority."""
    raw = measured.get("format", {})
    fmt = normalized_format(raw)
    # OfficeCLI's paragraph-level rollup does not surface every run property it could -- caps
    # is one it drops -- so the run set is taken from the text runs themselves as well.
    run_formats = [normalized_format(child.get("format", {}))
                   for child in measured.get("children", [])
                   if child.get("type") == "run" and child.get("text", "")]
    run = {key: value for key, value in fmt.items() if key in RUN_PROPERTIES}
    run.update(unanimous(run_formats, RUN_PROPERTIES))
    return {
        "baseStyle": {"id": raw.get("styleId") or measured.get("style") or "Normal",
                      "name": raw.get("styleName") or measured.get("style") or "Normal"},
        "paragraph": {key: value for key, value in fmt.items() if key in PARAGRAPH_PROPERTIES},
        "run": run,
        # The resolved face the reconstruction has to land on, whether the source wrote it
        # directly or inherited it from the style chain.
        "effective": {key: normalize_color(value) for key, value in raw.items()
                      if key.startswith("effective.") and not key.endswith(".src")}
    }


def border_props(fmt: dict) -> dict:
    """OfficeCLI reads a border back as three keys and writes it as one STYLE;SIZE;COLOR value."""
    props = {}
    for side in BORDER_SIDES:
        value = fmt.get(f"border.{side}")
        if not value:
            continue
        size, color = fmt.get(f"border.{side}.sz"), fmt.get(f"border.{side}.color")
        space = fmt.get(f"border.{side}.space")
        if size is None:
            props[f"border.{side}"] = value
            continue
        compound = f"{value};{size};{str(color or 'auto').lstrip('#')}"
        # OfficeCLI accepts a fourth SPACE component but never reads it back, so it is only
        # written when it differs from the OOXML default of zero, where it would be a real loss.
        props[f"border.{side}"] = compound + (f";{space}" if space not in (None, 0, "0") else "")
    return props


def measured_cell_write(cell: dict) -> dict:
    """Cell-level properties plus the cell's own paragraph.

    The cell element carries geometry, borders and a coarse font summary, but not the
    complex-script font or the line spacing -- those live on the paragraph inside it, and
    dropping them makes a renderer fall back to the theme's complex-script face.
    """
    fmt = cell.get("format", {})
    props = {key: normalize_color(value) for key, value in fmt.items() if key in CELL_WRITE_KEYS}
    props.update(border_props(fmt))
    paragraph = next((child for child in cell.get("children", [])
                      if child.get("type") == "paragraph"), None)
    return {"cell": props, "paragraph": measured_write(paragraph) if paragraph else None}


def measured_table_write(table: dict, cells: list[dict]) -> dict:
    """Everything the reconstruction has to state explicitly; OfficeCLI's own `add table`
    defaults are not the template's."""
    fmt = table.get("format", {})
    props = {key: value for key, value in fmt.items() if key in TABLE_WRITE_KEYS}
    if table.get("style"):
        props["style"] = table["style"]
    padding = [fmt.get(f"padding.{side}") for side in BORDER_SIDES]
    if padding[0] is not None and len(set(padding)) == 1:
        props["padding"] = padding[0]
    props.update(border_props(fmt))
    positions = {}
    for cell in cells:
        found = re.search(r"/tr\[(\d+)\]/tc\[(\d+)\]", cell.get("path", ""))
        if found:
            positions[f"{found.group(1)},{found.group(2)}"] = measured_cell_write(cell)
    return {"table": props, "cells": positions}


def recipe_score(measured: dict, recipe: dict) -> dict:
    """Net score: credit for what the recipe reproduces, debt for what it gets wrong or misses."""
    fmt = normalized_format(measured.get("format", {}))
    effective = {key: value for key, value in measured.get("format", {}).items()
                 if key.startswith("effective.") and not key.endswith(".src")}
    wanted = {**recipe.get("write", {}).get("paragraph", {}),
              **recipe.get("write", {}).get("run", {})}
    matched, mismatches = 0, []
    for key, want in wanted.items():
        have = fmt.get(ALIASES.get(key, key))
        if have is None and key in EFFECTIVE_FALLBACK:
            have = effective.get(EFFECTIVE_FALLBACK[key])
        if str(have).casefold() == str(normalize_color(want)).casefold():
            matched += 1
        else:
            mismatches.append(f"{key}: want {want!r} have {have!r}")
    for key, have in fmt.items():
        if key in PARAGRAPH_PROPERTIES | RUN_PROPERTIES and key not in wanted:
            mismatches.append(f"{key}: recipe writes nothing, source has {have!r}")
    base = recipe.get("baseStyle", {})
    if measured.get("style") in {base.get("id"), base.get("name")}:
        matched += 3
    else:
        mismatches.append(f"baseStyle: want {base.get('id')!r} have {measured.get('style')!r}")
    return {"matched": matched, "compared": len(wanted) + 1,
            "score": matched - len(mismatches), "mismatches": mismatches}


def propose(measured: dict, profile: dict) -> dict:
    ranked = []
    for role_id, role in profile.get("roles", {}).items():
        recipe = profile.get("recipes", {}).get(role["recipe"])
        if not recipe or recipe.get("kind") == "table":
            continue
        ranked.append({"role": role_id, "recipe": role["recipe"], **recipe_score(measured, recipe)})
    ranked.sort(key=lambda item: (item["score"], item["matched"]), reverse=True)
    return {"proposed": ranked[0] if ranked else None,
            "alternatives": [{key: item[key] for key in ("role", "recipe", "score", "matched")}
                             for item in ranked[1:4]]}


def recipe_delta(write: dict, recipe: dict | None) -> list[str]:
    """Where this paragraph's own formatting departs from the role recipe it was proposed for."""
    if not recipe:
        return ["no recipe proposed"]
    delta = []
    for group in ("paragraph", "run"):
        want = recipe.get("write", {}).get(group, {})
        have = write.get(group, {})
        for key in sorted(set(want) | set(have)):
            if str(normalize_color(want.get(key))).casefold() != str(have.get(key)).casefold():
                delta.append(f"{group}.{key}: recipe {want.get(key)!r} source {have.get(key)!r}")
    return delta


def extract(template: Path, profile: dict, content_out: Path, media_dir: Path) -> dict:
    for prefix, uri in NAMESPACES:
        ET.register_namespace(prefix, uri)
    measured = officecli_json("query", str(template), "paragraph", timeout=900)
    measured_paragraphs = [item for item in measured.get("results", [])
                           if re.match(r"^/body/p(?:\[|$)", item.get("path", ""))]
    measured_tables = officecli_json("query", str(template), "table", timeout=900).get("results", [])
    measured_cells = officecli_json("query", str(template), "cell", timeout=900).get("results", [])
    starts = {region["startOrdinal"]: region for region in profile["inventory"]["preservedRegions"]}
    inside = {ordinal for region in profile["inventory"]["preservedRegions"]
              for ordinal in range(region["startOrdinal"], region["endOrdinal"] + 1)}
    media_prefix = media_dir.name + "/"
    sequence: list[dict] = []
    chunks: list[str] = []
    block_index = 0
    with zipfile.ZipFile(template) as archive:
        targets = relationship_targets(archive)
        body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")
        if body is None:
            raise FidelityError("template has no Word body", "UNSUPPORTED")
        paragraph_ordinal = table_ordinal = 0
        for ordinal, child in enumerate(body, 1):
            if child.tag == W + "p":
                paragraph_ordinal += 1
            elif child.tag == W + "tbl":
                table_ordinal += 1
            else:
                continue
            if ordinal in inside:
                region = starts.get(ordinal)
                if region:
                    sequence.append({
                        "kind": "preserved", "sourceOrdinal": ordinal,
                        "startOrdinal": region["startOrdinal"], "endOrdinal": region["endOrdinal"],
                        "elements": region["elements"], "instructions": region["instructions"][:4],
                        "bookmarkTargets": region["bookmarkTargets"], "reason": region["reason"]
                    })
                continue
            if child.tag == W + "tbl":
                markdown, rows, unsupported = table_markdown(child)
                block_index += 1
                chunks.append(markdown)
                table_record = (measured_tables[table_ordinal - 1]
                                if table_ordinal <= len(measured_tables) else {})
                own_cells = [cell for cell in measured_cells
                             if cell.get("path", "").startswith(f"/body/tbl[{table_ordinal}]/")]
                sequence.append({
                    "kind": "content", "blockIndex": block_index, "sourceOrdinal": ordinal,
                    "sourcePath": f"/body/tbl[{table_ordinal}]", "blockKind": "Table",
                    "proposal": {"proposed": {"role": f"table-{table_ordinal}",
                                              "recipe": f"structural:table:{table_ordinal}",
                                              "score": None, "matched": None, "mismatches": []},
                                 "alternatives": []},
                    "write": measured_table_write(table_record, own_cells),
                    "recipeDelta": [], "bookmarks": [], "assets": [],
                    "plainText": "".join(cell for row in rows for cell in row)[:240],
                    "unsupported": unsupported
                })
                continue
            record = measured_paragraphs[paragraph_ordinal - 1] \
                if paragraph_ordinal <= len(measured_paragraphs) else {}
            items, assets, links, unsupported = segments(child, targets, media_dir, archive)
            proposal = propose(record, profile)
            write = measured_write(record)
            write["inline"] = measured_inline(record, assets, media_prefix)
            recipe = profile.get("recipes", {}).get(
                (proposal.get("proposed") or {}).get("recipe", ""))
            entry = {
                "sourceOrdinal": ordinal, "sourcePath": f"/body/p[{paragraph_ordinal}]",
                "sourceStyle": record.get("style"),
                "bookmarks": [node.get(W + "name") for node in child.iter(W + "bookmarkStart")
                              if node.get(W + "name")],
                "proposal": proposal, "write": write,
                "recipeDelta": recipe_delta(write, recipe), "assets": assets,
                "links": links, "unsupported": unsupported
            }
            has_text = any(item["type"] == "text" and item["text"].strip() for item in items)
            if has_text or assets:
                # A structural paragraph reproduces its breaks with a typed operation. Inside a
                # text paragraph only a soft line break survives the Markdown round trip.
                unsupported.extend(
                    f"break-in-text-paragraph:{item.get('breakType')}" for item in items
                    if item["type"] == "break"
                    and item.get("breakType") not in {"textWrapping", "line"})
            if not has_text and not assets:
                sequence.append({**entry, "kind": "structural", "blockKind": "EmptyParagraph",
                                 "breaks": [item.get("breakType", "textWrapping")
                                            for item in items if item["type"] == "break"],
                                 "plainText": ""})
                continue
            markdown = render(items, media_prefix)
            block_index += 1
            chunks.append(markdown)
            sequence.append({**entry, "kind": "content", "blockIndex": block_index,
                             "blockKind": "Para", "plainText": plain_of(items)[:240]})
    content_out.parent.mkdir(parents=True, exist_ok=True)
    content_out.write_text("\n\n".join(chunks) + "\n", encoding="utf-8")
    divergent = [item for item in sequence if item.get("recipeDelta")]
    return {
        "schema": "template-self-sequence-v1",
        "template": {"path": str(template.resolve()), "sha256": sha256(template)},
        "content": {"path": str(content_out.resolve()), "sha256": sha256(content_out)},
        "mediaDir": str(media_dir.resolve()),
        "counts": {
            "sequence": len(sequence),
            "content": sum(item["kind"] == "content" for item in sequence),
            "structural": sum(item["kind"] == "structural" for item in sequence),
            "preserved": sum(item["kind"] == "preserved" for item in sequence),
            "unsupported": sum(bool(item.get("unsupported")) for item in sequence),
            "divergingFromRoleRecipe": len(divergent)
        },
        "sequence": sequence
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--out-content", required=True, type=Path)
    parser.add_argument("--out-sequence", required=True, type=Path)
    parser.add_argument("--media-dir", type=Path)
    args = parser.parse_args()
    media_dir = args.media_dir or args.out_content.parent / "media"
    try:
        result = extract(args.template, load_json(args.profile), args.out_content, media_dir)
        write_json(args.out_sequence, result)
        print(f"SELF CONTENT wrote {args.out_content} and {args.out_sequence}: {result['counts']}")
        for item in result["sequence"]:
            if item.get("unsupported"):
                print(f"  UNSUPPORTED {item.get('sourcePath')}: {item['unsupported']}")
        return 0 if not result["counts"]["unsupported"] else 1
    except FidelityError as exc:
        print(f"{exc.status}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
