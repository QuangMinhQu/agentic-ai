#!/usr/bin/env python3
"""Measure every template paragraph and compile reusable V2 formatting recipes."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import FidelityError, command, load_json, normalize_color, officecli_json, sha256, stable_hash, write_json

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

PARAGRAPH_PROPERTIES = {
    "align", "spaceBefore", "spaceAfter", "spaceBeforeAuto", "spaceAfterAuto",
    "lineSpacing", "lineRule", "firstLineIndent", "indent", "leftIndent", "rightIndent",
    "hangingIndent", "keepNext", "keepLines", "pageBreakBefore", "numId", "numLevel",
    "outlineLvl", "fill", "shd", "shading", "shading.val", "shading.fill", "shading.color"
}
RUN_PROPERTIES = {
    "bold", "italic", "underline", "underline.color", "strike", "dstrike", "caps",
    "smallcaps", "smallCaps", "color", "highlight", "size", "size.cs", "bold.cs",
    "italic.cs", "font", "font.latin", "font.ea", "font.cs"
}
EFFECTIVE_PROPERTIES = {
    "effective.size", "effective.font.ascii", "effective.font.hAnsi",
    "effective.font.eastAsia", "effective.font.cs", "effective.color",
    "effective.bold", "effective.italic", "effective.underline"
}
BOOKKEEPING = {"id", "name", "type", "basedOn", "measured", "exists"}
ALIASES = {"smallCaps": "smallcaps", "leftIndent": "indent"}


def styles_index(template: Path) -> tuple[dict[str, str], dict[str, str]]:
    with zipfile.ZipFile(template) as archive:
        root = ET.fromstring(archive.read("word/styles.xml"))
    by_id: dict[str, str] = {}
    by_name: dict[str, str] = {}
    for style in root.findall(W + "style"):
        style_id = style.get(W + "styleId")
        name = style.find(W + "name")
        if style_id:
            display = name.get(W + "val") if name is not None else style_id
            by_id[style_id] = display
            by_name[display.casefold()] = style_id
    return by_id, by_name


def body_elements(body: ET.Element) -> list[dict]:
    """One record per body-level element, so nothing in the template goes uncounted."""
    records: list[dict] = []
    p_index = t_index = 0
    for ordinal, child in enumerate(body, 1):
        if child.tag == W + "p":
            p_index += 1
            path = f"/body/p[{p_index}]"
            kind = "paragraph"
        elif child.tag == W + "tbl":
            t_index += 1
            path = f"/body/tbl[{t_index}]"
            kind = "table"
        elif child.tag == W + "sectPr":
            records.append({"ordinal": ordinal, "kind": "sectPr", "path": "/body/sectPr"})
            continue
        else:
            records.append({"ordinal": ordinal, "kind": child.tag.replace(W, "w:"), "path": None})
            continue
        style = child.find(W + "pPr/" + W + "pStyle") if kind == "paragraph" else None
        outline = child.find(W + "pPr/" + W + "outlineLvl") if kind == "paragraph" else None
        records.append({
            "ordinal": ordinal, "kind": kind, "path": path,
            "style": style.get(W + "val") if style is not None else None,
            "outlineLvl": outline.get(W + "val") if outline is not None else None,
            "text": "".join(node.text or "" for node in child.iter(W + "t"))[:160],
            "empty": not any((node.text or "").strip() for node in child.iter(W + "t"))
            and not list(child.iter(W + "drawing")),
            "fieldChars": [node.get(W + "fldCharType") for node in child.iter(W + "fldChar")],
            "instructions": [(node.text or "").strip() for node in child.iter(W + "instrText")],
            "bookmarks": [node.get(W + "name") for node in child.iter(W + "bookmarkStart")],
            "hyperlinks": len(list(child.iter(W + "hyperlink"))),
            "pictures": len(list(child.iter(W + "drawing"))),
            "equations": len(list(child.iter(M + "oMath"))),
            "carriesSection": kind == "paragraph"
            and child.find(W + "pPr/" + W + "sectPr") is not None
        })
    return records


def field_regions(records: list[dict]) -> list[dict]:
    """A complex field spanning more than one body element cannot be rebuilt element by element."""
    regions: list[dict] = []
    depth = 0
    start: dict | None = None
    for record in records:
        opened = record.get("fieldChars", []).count("begin")
        closed = record.get("fieldChars", []).count("end")
        if depth == 0 and opened:
            start = record
        depth += opened - closed
        if start is not None and depth <= 0:
            if record["ordinal"] > start["ordinal"]:
                span = [item for item in records
                        if start["ordinal"] <= item["ordinal"] <= record["ordinal"]]
                regions.append({
                    "startOrdinal": start["ordinal"], "endOrdinal": record["ordinal"],
                    "elements": len(span),
                    "paths": [item["path"] for item in span if item["path"]],
                    "instructions": [text for item in span for text in item.get("instructions", []) if text],
                    "bookmarkTargets": sorted({text.split()[1] for item in span
                                               for text in item.get("instructions", [])
                                               if text.startswith("PAGEREF ") and len(text.split()) > 1}),
                    "reason": "multi-element Word field region; replayed as recorded raw OOXML"
                })
            start, depth = None, 0
    return regions


def package_inventory(template: Path) -> dict:
    """Account for every body element, field, bookmark, picture and relationship."""
    with zipfile.ZipFile(template) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
        names = archive.namelist()
        relationships = []
        if "word/_rels/document.xml.rels" in names:
            rels = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
            relationships = sorted(
                {node.get("Type", "").rsplit("/", 1)[-1] for node in rels})
        media = sorted(name for name in names if name.startswith("word/media/"))
    body = root.find(W + "body")
    if body is None:
        raise FidelityError("template has no Word body", "UNSUPPORTED")
    records = body_elements(body)
    regions = field_regions(records)
    inside = {ordinal for region in regions
              for ordinal in range(region["startOrdinal"], region["endOrdinal"] + 1)}
    paragraphs = [item for item in records if item["kind"] == "paragraph"]
    tables = [item for item in records if item["kind"] == "table"]
    sections = list(root.iter(W + "sectPr"))
    geometry = []
    for index, section in enumerate(sections, 1):
        size, margins = section.find(W + "pgSz"), section.find(W + "pgMar")
        geometry.append({
            "index": index,
            "pageSize": dict(size.attrib) if size is not None else {},
            "pageMargins": dict(margins.attrib) if margins is not None else {}
        })
    instructions = [text for item in records for text in item.get("instructions", []) if text]
    return {
        "sections": {
            "count": len(sections),
            "carrierParagraphs": sum(1 for item in paragraphs if item["carriesSection"]),
            "topLevelParagraphs": len(paragraphs), "topLevelTables": len(tables),
            "geometry": geometry
        },
        "body": {
            "elements": len(records),
            "paragraphs": len(paragraphs), "tables": len(tables),
            "emptyParagraphs": sum(1 for item in paragraphs if item.get("empty")),
            "insidePreservedRegions": len(inside),
            "records": records
        },
        "fields": {
            "instructions": instructions,
            "kinds": dict(sorted(Counter(text.split()[0] for text in instructions
                                         if text.split()).items())),
            "fieldChars": sum(len(item.get("fieldChars", [])) for item in records)
        },
        "preservedRegions": regions,
        "bookmarks": sorted({name for item in records for name in item.get("bookmarks", []) if name}),
        "hyperlinks": sum(item.get("hyperlinks", 0) for item in records),
        "pictures": sum(item.get("pictures", 0) for item in records),
        "equations": sum(item.get("equations", 0) for item in records),
        "media": media,
        "relationshipTypes": relationships
    }


def unanimous(formats: list[dict], keys: set[str]) -> dict:
    result: dict[str, Any] = {}
    for key in sorted(keys):
        values = [fmt.get(key) for fmt in formats]
        if values and values[0] is not None and all(value == values[0] for value in values):
            result[key] = normalize_color(values[0])
    return result


def top_level_paragraphs(results: list[dict]) -> list[dict]:
    return [item for item in results if re.match(r"^/body/p(?:\[|$)", item.get("path", ""))]


def normalized_format(fmt: dict) -> dict:
    result = {}
    for key, value in fmt.items():
        if key.endswith(".src") or key == "paraId":
            continue
        result[ALIASES.get(key, key)] = normalize_color(value)
    return result


def resolved_run_format(fmt: dict) -> dict:
    """Make the full effective fingerprint explicit when direct formatting is the source."""
    value = normalized_format(fmt)
    result = {key: item for key, item in value.items() if key in EFFECTIVE_PROPERTIES}
    direct_fallbacks = {
        "effective.size": ("size",),
        "effective.font.ascii": ("font.latin", "font"),
        "effective.font.hAnsi": ("font.latin", "font"),
        "effective.font.eastAsia": ("font.ea", "font"),
        "effective.font.cs": ("font.cs", "font"),
        "effective.color": ("color",),
        "effective.bold": ("bold",),
        "effective.italic": ("italic",),
        "effective.underline": ("underline",)
    }
    for target, sources in direct_fallbacks.items():
        if target not in result:
            for source in sources:
                if source in value:
                    result[target] = value[source]
                    break
    return result


def desired_value(style: dict, key: str) -> Any:
    value = style.get(key)
    if key == "indent" and value is None:
        value = style.get("leftIndent")
    return normalize_color(value)


def exemplar_score(item: dict, style: dict, style_id: str | None, style_name: str | None) -> tuple[int, int]:
    fmt = normalized_format(item.get("format", {}))
    score = compared = 0
    if style.get("exists") and item.get("style") in {style_id, style_name}:
        score += 20
    for key in style:
        canonical = ALIASES.get(key, key)
        if key in BOOKKEEPING or canonical not in PARAGRAPH_PROPERTIES | RUN_PROPERTIES:
            continue
        compared += 1
        want = desired_value(style, key)
        have = fmt.get(canonical)
        if have == want or str(have).casefold() == str(want).casefold():
            score += 3
    return score, compared


def make_recipe(recipe_id: str, style: dict, paragraphs: list[dict], by_id: dict[str, str],
                by_name: dict[str, str]) -> dict:
    style_id = style.get("id")
    style_name = style.get("name") or by_id.get(style_id, style_id)
    if style.get("exists"):
        base_id = style_id
    else:
        based_on = style.get("basedOn", "Normal")
        base_id = by_name.get(str(based_on).casefold(), based_on)
    ranked = sorted(paragraphs,
                    key=lambda item: exemplar_score(item, style, style_id, style_name), reverse=True)
    exemplar = ranked[0] if ranked else None
    score, compared = exemplar_score(exemplar, style, style_id, style_name) if exemplar else (0, 0)
    paragraph_direct: dict[str, Any] = {}
    run_direct: dict[str, Any] = {}
    dropped = []
    for key, value in style.items():
        canonical = ALIASES.get(key, key)
        if key in BOOKKEEPING or value is None:
            continue
        if canonical in PARAGRAPH_PROPERTIES:
            paragraph_direct[canonical] = normalize_color(value)
        elif canonical in RUN_PROPERTIES:
            run_direct[canonical] = normalize_color(value)
        else:
            dropped.append(key)
    child_formats = [normalized_format(child.get("format", {}))
                     for child in (exemplar or {}).get("children", [])
                     if child.get("type") == "run" and child.get("text", "")]
    resolved_formats = [resolved_run_format(child.get("format", {}))
                        for child in (exemplar or {}).get("children", [])
                        if child.get("type") == "run" and child.get("text", "")]
    effective = unanimous(resolved_formats, EFFECTIVE_PROPERTIES)
    if not effective and exemplar:
        effective = {key: value for key, value in normalized_format(exemplar.get("format", {})).items()
                     if key in EFFECTIVE_PROPERTIES}
    if exemplar:
        fmt = normalized_format(exemplar.get("format", {}))
        for key in PARAGRAPH_PROPERTIES:
            if key in fmt and key not in paragraph_direct:
                paragraph_direct[key] = fmt[key]
    latin_ascii, latin_hansi = effective.get("effective.font.ascii"), effective.get("effective.font.hAnsi")
    write_run = dict(run_direct)
    if latin_ascii and latin_ascii == latin_hansi:
        write_run["font.latin"] = latin_ascii
    elif latin_ascii or latin_hansi:
        dropped.append("divergent-effective-font.ascii-hAnsi")
    if effective.get("effective.font.eastAsia"):
        write_run["font.ea"] = effective["effective.font.eastAsia"]
    if effective.get("effective.font.cs"):
        write_run["font.cs"] = effective["effective.font.cs"]
    if effective.get("effective.size"):
        write_run.setdefault("size", effective["effective.size"])
    if effective.get("effective.color"):
        write_run.setdefault("color", effective["effective.color"])
    if "effective.size" not in effective and run_direct.get("size"):
        effective["effective.size"] = run_direct["size"]
    for effective_key, direct_key in (("effective.font.cs", "font.cs"),
                                      ("effective.font.eastAsia", "font.ea")):
        if effective_key not in effective and run_direct.get(direct_key):
            effective[effective_key] = run_direct[direct_key]
    if "effective.color" not in effective and run_direct.get("color"):
        effective["effective.color"] = run_direct["color"]
    return {
        "id": recipe_id,
        "sourceStyle": style_id,
        "baseStyle": {"id": base_id, "name": by_id.get(base_id, base_id)},
        "paragraphDirect": paragraph_direct,
        "runDirect": run_direct,
        "effective": effective,
        "write": {"paragraph": paragraph_direct, "run": write_run},
        "exemplars": ([{"path": exemplar.get("path"), "text": exemplar.get("text", "")[:160],
                         "matchScore": score, "comparedProperties": compared}]
                      if exemplar else []),
        "unsupportedProperties": sorted(set(dropped)),
        "fingerprint": stable_hash({"base": base_id, "p": paragraph_direct,
                                    "r": run_direct, "effective": effective})
    }


def make_cell_recipe(cells: list[dict], by_id: dict[str, str], by_name: dict[str, str]) -> dict:
    paragraphs = [cell.get("children", [{}])[0] for cell in cells if cell.get("children")]
    formats = [normalized_format(item.get("format", {})) for item in paragraphs]
    resolved = [resolved_run_format(item.get("format", {})) for item in paragraphs]
    paragraph = unanimous(formats, PARAGRAPH_PROPERTIES)
    run = unanimous(formats, RUN_PROPERTIES)
    effective = unanimous(resolved, EFFECTIVE_PROPERTIES)
    styles = [item.get("style") for item in paragraphs if item.get("style")]
    style_name = Counter(styles).most_common(1)[0][0] if styles else "Normal"
    style_id = by_name.get(style_name.casefold(), style_name)
    write_run = dict(run)
    ascii_font, hansi_font = effective.get("effective.font.ascii"), effective.get("effective.font.hAnsi")
    unsupported = []
    if ascii_font and ascii_font == hansi_font:
        write_run["font.latin"] = ascii_font
    elif ascii_font or hansi_font:
        unsupported.append("divergent-effective-font.ascii-hAnsi")
    if effective.get("effective.font.eastAsia"):
        write_run["font.ea"] = effective["effective.font.eastAsia"]
    if effective.get("effective.font.cs"):
        write_run["font.cs"] = effective["effective.font.cs"]
    if effective.get("effective.size"):
        write_run.setdefault("size", effective["effective.size"])
    if effective.get("effective.color"):
        write_run.setdefault("color", effective["effective.color"])
    return {"baseStyle": {"id": style_id, "name": by_id.get(style_id, style_name)},
            "paragraphDirect": paragraph, "runDirect": run, "effective": effective,
            "write": {"paragraph": paragraph, "run": write_run},
            "unsupportedProperties": unsupported,
            "exemplars": [item.get("path") for item in paragraphs[:3]]}


def table_write_props(fmt: dict) -> dict:
    props = {key: value for key, value in fmt.items()
             if key in {"align", "indent", "cellSpacing", "layout", "caption", "description",
                        "rowBandSize", "colBandSize", "tblLook"}}
    widths = fmt.get("colWidths")
    if isinstance(widths, str):
        props["colWidths"] = ",".join(part.removesuffix("dxa") for part in widths.split(","))
    padding = [fmt.get(f"padding.{side}") for side in ("top", "right", "bottom", "left")]
    if padding[0] is not None and len(set(padding)) == 1:
        props["padding"] = padding[0]
    border_values = [fmt.get(f"border.{side}") for side in ("top", "right", "bottom", "left")]
    border_sizes = [fmt.get(f"border.{side}.sz") for side in ("top", "right", "bottom", "left")]
    border_colors = [fmt.get(f"border.{side}.color") for side in ("top", "right", "bottom", "left")]
    if border_values[0] and len(set(border_values)) == 1 and len(set(border_sizes)) == 1 \
            and len(set(border_colors)) == 1:
        props["border.all"] = f"{border_values[0]};{border_sizes[0]};{border_colors[0] or 'auto'}"
    return props


def merge_overlay(spec: dict, overlay: dict) -> dict:
    """Add V2-only roles without editing the V1 role map, which V1 gates still hash."""
    styles = list(spec.get("styles", []))
    known = {style["id"] for style in styles}
    for style in overlay.get("styles", []):
        if style["id"] in known:
            raise FidelityError(f"overlay redefines existing style {style['id']!r}")
        styles.append(style)
    roles = list(spec.get("roles", []))
    claimed = {role["id"] for role in roles}
    for role in overlay.get("roles", []):
        if role["id"] in claimed:
            raise FidelityError(f"overlay redefines existing role {role['id']!r}")
        roles.append({**role, "autoClaim": role.get("autoClaim", False)})
    return {**spec, "styles": styles, "roles": roles}


def extract(template: Path, role_map: Path | None, capabilities: Path | None,
            contact_sheet: Path | None, role_overlay: Path | None = None) -> dict:
    measured = officecli_json("query", str(template), "paragraph", timeout=600)
    results = measured.get("results", []) if isinstance(measured, dict) else []
    paragraphs = top_level_paragraphs(results)
    tables_data = officecli_json("query", str(template), "table", timeout=600)
    tables = tables_data.get("results", []) if isinstance(tables_data, dict) else []
    cells_data = officecli_json("query", str(template), "cell", timeout=600)
    cells = cells_data.get("results", []) if isinstance(cells_data, dict) else []
    by_id, by_name = styles_index(template)
    package = package_inventory(template)
    sections = package["sections"]
    spec = load_json(role_map) if role_map else {"styles": [], "roles": []}
    if role_overlay:
        spec = merge_overlay(spec, load_json(role_overlay))
    style_records = {style["id"]: style for style in spec.get("styles", [])}
    style_name_records = {style.get("name", style["id"]): style for style in spec.get("styles", [])}
    recipes: dict[str, dict] = {}
    style_to_recipe: dict[str, str] = {}
    for style in spec.get("styles", []):
        recipe_id = "style:" + style["id"]
        recipes[recipe_id] = make_recipe(recipe_id, style, paragraphs, by_id, by_name)
        style_to_recipe[style["id"]] = recipe_id
        style_to_recipe[style.get("name", style["id"])] = recipe_id
    roles: dict[str, dict] = {}
    for role in spec.get("roles", []):
        recipe = style_to_recipe.get(role.get("style"))
        if recipe:
            roles[role["id"]] = {"recipe": recipe, "required": role.get("required", True),
                                 "autoClaim": role.get("autoClaim", True),
                                 "source": "agent-role-overlay" if "autoClaim" in role
                                 else "agent-role-map"}
    body_candidates = [name for name in roles if "body" in name.casefold()]
    if body_candidates:
        roles["body"] = {"recipe": roles[body_candidates[0]]["recipe"], "required": True,
                         "source": f"dominant-body:{body_candidates[0]}"}
    for level in range(1, 10):
        style_id = f"Heading{level}"
        if style_id in style_records:
            roles[f"heading-{level}"] = {"recipe": style_to_recipe[style_id], "required": False,
                                          "source": "measured-heading-style"}
    list_style = next((style for style in spec.get("styles", [])
                       if style["id"].casefold() in {"listparagraph", "list"}), None)
    if list_style:
        roles["list"] = {"recipe": style_to_recipe[list_style["id"]], "required": False,
                         "source": "measured-list-style"}
    if tables:
        for table_index, table in enumerate(tables, 1):
            table_recipe_id = f"structural:table:{table_index}"
            table_cells = [cell for cell in cells
                           if cell.get("path", "").startswith(f"/body/tbl[{table_index}]/")]
            by_position: dict[tuple[int, int], dict] = {}
            for cell in table_cells:
                found = re.search(r"/tr\[(\d+)\]/tc\[(\d+)\]", cell.get("path", ""))
                if found:
                    by_position[(int(found.group(1)), int(found.group(2)))] = cell
            columns = int(table.get("format", {}).get("cols", 0) or 0)
            header = {str(column): make_cell_recipe(
                [by_position[(1, column)]] if (1, column) in by_position else [], by_id, by_name)
                for column in range(1, columns + 1)}
            body_cells = {str(column): make_cell_recipe(
                [cell for (row, col), cell in by_position.items() if row > 1 and col == column],
                by_id, by_name) for column in range(1, columns + 1)}
            direct = normalized_format(table.get("format", {}))
            recipes[table_recipe_id] = {
                "id": table_recipe_id, "kind": "table", "columns": columns,
                "baseStyle": {"id": table.get("style"), "name": table.get("style")},
                "tableDirect": direct, "tableWrite": table_write_props(direct),
                "cellRecipes": {"headerByColumn": header, "bodyByColumn": body_cells},
                "exemplars": [{"path": table.get("path"), "text": table.get("text", "")[:160]}],
                "unsupportedProperties": sorted({prop for recipe in list(header.values()) + list(body_cells.values())
                                                 for prop in recipe.get("unsupportedProperties", [])}),
                "fingerprint": stable_hash({"table": direct, "header": header, "body": body_cells})
            }
            roles[f"table-{table_index}"] = {"recipe": table_recipe_id, "required": False,
                                              "source": "measured-table-exemplar"}
        roles["table"] = {"recipe": "structural:table:1", "required": False,
                          "source": "default-table-exemplar; binding must confirm"}
    preserved_ordinals = {ordinal for region in package["preservedRegions"]
                          for ordinal in range(region["startOrdinal"], region["endOrdinal"] + 1)}
    exclusions = [
        {"ordinal": record["ordinal"], "path": record["path"], "kind": record["kind"],
         "reason": next(region["reason"] for region in package["preservedRegions"]
                        if region["startOrdinal"] <= record["ordinal"] <= region["endOrdinal"])}
        for record in package["body"]["records"] if record["ordinal"] in preserved_ordinals
    ]
    # OfficeCLI returns top-level paragraphs and tables in document order but addresses them by
    # paraId, so accounting pairs them with the OOXML body records positionally.
    body_paragraphs = [record for record in package["body"]["records"] if record["kind"] == "paragraph"]
    body_tables = [record for record in package["body"]["records"] if record["kind"] == "table"]
    unaccounted = [record["path"] for record in body_paragraphs[len(paragraphs):]]
    unaccounted += [record["path"] for record in body_tables[len(tables):]]
    unaccounted += [record["path"] or record["kind"] for record in package["body"]["records"]
                    if record["kind"] not in {"paragraph", "table", "sectPr"}]
    accounting = {
        "bodyElements": package["body"]["elements"],
        "addressable": len(body_paragraphs) + len(body_tables),
        "measuredParagraphs": len(paragraphs),
        "measuredTables": len(tables),
        "explicitlyExcluded": len(exclusions),
        "unaccounted": unaccounted,
        "complete": not unaccounted and len(paragraphs) == len(body_paragraphs)
        and len(tables) == len(body_tables)
    }
    unsupported = sorted({prop for recipe in recipes.values()
                          for prop in recipe.get("unsupportedProperties", [])})
    body_ok = "body" in roles
    single_flow = sections["count"] == 1
    accounted = accounting["complete"]
    status = "SUPPORTED" if body_ok and single_flow and accounted and not unsupported else "UNSUPPORTED"
    reasons = []
    if not body_ok:
        reasons.append("dominant body role is not assigned")
    if not single_flow:
        reasons.append(f"template has {sections['count']} sections and no insertion-slot model")
    if not accounted:
        reasons.append("body elements the analyzer cannot account for: "
                       + ", ".join(accounting["unaccounted"][:10]))
    if unsupported:
        reasons.append("visually relevant properties not writable without fallback: " + ", ".join(unsupported))
    contact = {"generated": False, "path": None, "reviewed": False, "accepted": False}
    if contact_sheet:
        contact_sheet.parent.mkdir(parents=True, exist_ok=True)
        proc = command(["officecli", "view", str(template), "screenshot", "--grid", "auto",
                        "--render", "html", "--out", str(contact_sheet)], check=False, timeout=600)
        contact = {"generated": proc.returncode == 0 and contact_sheet.is_file(),
                   "path": str(contact_sheet.resolve()), "reviewed": False, "accepted": False,
                   "evidence": (proc.stdout or proc.stderr).strip()[:500]}
    font_vocab = sorted({value for item in paragraphs for key, value in item.get("format", {}).items()
                         if key.startswith("effective.font.") and not key.endswith(".src") and value})
    capability_ref = None
    if capabilities:
        capability_ref = {"path": str(capabilities.resolve()), "sha256": sha256(capabilities)}
    return {
        "schema": "template-profile-v2",
        "template": {"path": str(template.resolve()), "sha256": sha256(template)},
        "support": {"status": status, "singleFlow": single_flow, "reasons": reasons,
                    "scope": "single-body-flow-v1"},
        "recipes": recipes,
        "roles": roles,
        "inventory": {
            "paragraphQueryMatches": measured.get("matches", len(results)),
            "topLevelContentParagraphs": len([item for item in paragraphs if item.get("text", "").strip()]),
            "topLevelParagraphs": len(paragraphs),
            "tables": len(tables), "sections": sections,
            "body": package["body"], "fields": package["fields"],
            "preservedRegions": package["preservedRegions"],
            "bookmarks": package["bookmarks"], "hyperlinks": package["hyperlinks"],
            "pictures": package["pictures"], "equations": package["equations"],
            "media": package["media"], "relationshipTypes": package["relationshipTypes"],
            "accounting": accounting, "explicitExclusions": exclusions
        },
        "fontVocabulary": font_vocab,
        "contactSheet": contact,
        "qualification": {"qualified": False, "status": "UNQUALIFIED",
                          "reason": "self-reconstruction has not been accepted"},
        "provenance": {
            "measuredAt": datetime.now(timezone.utc).isoformat(),
            "engine": "officecli query + OOXML package inventory",
            "roleMap": ({"path": str(role_map.resolve()), "sha256": sha256(role_map)} if role_map else None),
            "roleOverlay": ({"path": str(role_overlay.resolve()), "sha256": sha256(role_overlay)}
                            if role_overlay else None),
            "capabilities": capability_ref
        }
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--role-map", type=Path)
    parser.add_argument("--role-overlay", type=Path,
                        help="V2-only additional roles; never claimed by selector alone")
    parser.add_argument("--capabilities", type=Path)
    parser.add_argument("--contact-sheet", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = extract(args.template, args.role_map, args.capabilities, args.contact_sheet,
                         args.role_overlay)
        write_json(args.out, result)
        print(f"PROFILE wrote {args.out}: {len(result['recipes'])} recipes, "
              f"{len(result['roles'])} roles, support={result['support']['status']}")
        if result["support"]["reasons"]:
            for reason in result["support"]["reasons"]:
                print("  - " + reason)
        return 0
    except FidelityError as exc:
        print(f"{exc.status}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
