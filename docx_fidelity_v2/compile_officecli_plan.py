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

from common import FidelityError, as_bool_string, load_json, sha256, stable_hash, write_json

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
    def __init__(self, p_base: int, t_base: int, content_dir: Path) -> None:
        self.p = p_base
        self.t = t_base
        self.content_dir = content_dir
        self.operations: list[dict] = []
        self.expected: list[dict] = []
        self.unsupported: list[str] = []

    def paragraph(self, block_id: str, recipe: dict, items: list[dict], extra: dict | None = None) -> None:
        props = wire_props(recipe["write"]["paragraph"])
        props.update(extra or {})
        base_style = recipe["baseStyle"].get("id")
        if not base_style:
            raise FidelityError(f"recipe {recipe['id']} has no base style", "UNSUPPORTED")
        props["style"] = base_style
        self.operations.append({"command": "add", "parent": "/body", "type": "paragraph", "props": props})
        self.p += 1
        path = f"/body/p[{self.p}]"
        expected_runs = []
        hyperlink_index = 0
        for item in items:
            if item["type"] == "run":
                run_props = wire_props(recipe["write"]["run"])
                run_props.update(item.get("props", {})); run_props["text"] = item["text"]
                self.operations.append({"command": "add", "parent": path, "type": "run", "props": run_props})
                expected_runs.append({"type": "run", "text": item["text"],
                                      "format": {key: value for key, value in run_props.items() if key != "text"}})
            elif item["type"] == "equation":
                self.operations.append({"command": "add", "parent": path, "type": "equation",
                                        "props": {"mode": "inline", "formula": item["formula"]}})
                expected_runs.append({"type": "equation", "formula": item["formula"]})
            elif item["type"] == "hyperlink":
                hyperlink_index += 1
                link_props = {key: item[key] for key in ("url", "anchor", "tooltip") if item.get(key)}
                link_props["text"] = item["text"]
                self.operations.append({"command": "add", "parent": path, "type": "hyperlink", "props": link_props})
                run_props = wire_props(recipe["write"]["run"])
                run_props.update(item.get("props", {}))
                self.operations.append({"command": "set", "path": f"{path}/hyperlink[{hyperlink_index}]/r[1]",
                                        "props": run_props})
                expected_runs.append({"type": "hyperlink", "text": item["text"], "target": link_props,
                                      "format": run_props})
            elif item["type"] == "picture":
                source = (self.content_dir / item["src"]).resolve()
                if not source.is_file():
                    raise FidelityError(f"image does not exist: {source}", "UNSUPPORTED")
                self.operations.append({"command": "add", "parent": path, "type": "picture",
                                        "props": {"src": str(source), "alt": item.get("alt", ""), "width": "14cm"}})
                expected_runs.append({"type": "picture", "src": str(source)})
        self.expected.append({
            "kind": "paragraph", "blockId": block_id, "path": path,
            "paragraphOrdinal": self.p, "recipe": recipe["id"],
            "baseStyle": recipe["baseStyle"], "paragraph": props,
            "effective": recipe.get("effective", {}), "runs": expected_runs
        })

    def display_equation(self, block_id: str, formula: str) -> None:
        self.operations.append({"command": "add", "parent": "/body", "type": "equation",
                                "props": {"mode": "display", "formula": formula}})
        self.expected.append({"kind": "equation", "blockId": block_id, "formula": formula})

    def table(self, block_id: str, recipe: dict, rows: list[list[str]]) -> None:
        if not rows:
            raise FidelityError("empty table is outside strict V2 scope", "UNSUPPORTED")
        props = wire_props(recipe.get("tableWrite", {}))
        props.update({"rows": str(len(rows)), "cols": str(len(rows[0]))})
        if recipe.get("baseStyle", {}).get("id"):
            props["style"] = recipe["baseStyle"]["id"]
        self.operations.append({"command": "add", "parent": "/body", "type": "table", "props": props})
        self.t += 1
        path = f"/body/tbl[{self.t}]"
        expected_cells = []
        for row_index, row in enumerate(rows, 1):
            for col_index, text in enumerate(row, 1):
                cell_path = f"{path}/tr[{row_index}]/tc[{col_index}]"
                self.operations.append({"command": "set",
                                        "path": cell_path,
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
        self.expected.append({"kind": "table", "blockId": block_id, "path": path,
                              "recipe": recipe["id"], "props": props, "rows": rows,
                              "tableExpected": recipe.get("tableDirect", {}),
                              "cells": expected_cells})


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
    issues.extend(binding_contract_issues(profile, blocks_doc, binding_doc))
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
    builder = Builder(p_base, t_base, content.parent)
    builder.operations.extend({"command": "remove", "path": path} for path in doomed)
    for block in blocks_doc["blocks"]:
        binding = by_binding[block["id"]]
        if binding["state"] == "ignored":
            continue
        recipe = profile["recipes"][binding["recipe"]]
        kind, ast = block["kind"], block["ast"]
        if kind in {"Para", "Plain", "Header"}:
            inlines = ast["c"][2] if kind == "Header" else ast["c"]
            items, bad = inline_items(inlines)
            if bad:
                issues.extend({"type": "unsupported-inline", "blockId": block["id"], "reason": reason}
                              for reason in bad)
                continue
            if len(items) == 1 and items[0]["type"] == "equation" and items[0]["mode"] == "display":
                builder.display_equation(block["id"], items[0]["formula"])
            else:
                builder.paragraph(block["id"], recipe, items)
        elif kind in {"BulletList", "OrderedList"}:
            for inlines, list_style, depth, start in list_items(ast):
                items, bad = inline_items(inlines)
                if bad:
                    issues.extend({"type": "unsupported-inline", "blockId": block["id"], "reason": reason}
                                  for reason in bad)
                    continue
                extra = {"listStyle": list_style, "numLevel": str(depth)}
                if recipe.get("write", {}).get("paragraph", {}).get("numId") is not None:
                    # Reuse the template's measured numbering instance. listStyle would create
                    # a fresh numId and discard the exemplar geometry.
                    extra.pop("listStyle", None)
                if start is not None:
                    extra["start"] = str(start)
                builder.paragraph(block["id"], recipe, items, extra)
        elif kind == "Table":
            builder.table(block["id"], recipe, table_rows(ast))
        else:
            issues.append({"type": "unsupported-block", "blockId": block["id"], "reason": kind})
    if issues:
        return make_plan_shell(template, content, profile, blocks_doc, binding_doc, mode,
                               "UNSUPPORTED", issues, [], [], qualified, allow_unqualified,
                               self_reconstruction)
    return make_plan_shell(template, content, profile, blocks_doc, binding_doc, mode,
                           "READY", [], builder.operations, builder.expected, qualified,
                           allow_unqualified, self_reconstruction)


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
                    allow_unqualified: bool, self_reconstruction: bool) -> dict:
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
            "preservedPartSha256": preserved_part_hashes(template)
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
