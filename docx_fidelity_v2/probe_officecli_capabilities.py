#!/usr/bin/env python3
"""Measure the installed OfficeCLI instead of trusting prose capability claims."""

from __future__ import annotations

import argparse
import base64
import json
import platform
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from common import command, json_envelope, officecli_json, write_json

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


ELEMENTS = ("paragraph", "run", "style", "table", "table-cell", "section", "picture", "equation",
            "field", "toc", "bookmark", "hyperlink", "instrtext", "fieldchar")


def schema_for(element: str) -> dict:
    proc = command(["officecli", "help", "docx", element, "--json"], check=False)
    if proc.returncode:
        return {"available": False, "error": (proc.stderr or proc.stdout).strip()[:500]}
    try:
        value = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"available": False, "error": f"invalid help JSON: {exc}"}
    properties = value.get("properties", {})
    return {
        "available": True,
        "properties": {
            key: {
                "add": bool(spec.get("add")),
                "set": bool(spec.get("set")),
                "get": bool(spec.get("get")),
                "enforcement": spec.get("enforcement"),
                "readback": spec.get("readback")
            }
            for key, spec in properties.items()
        }
    }


def run_probe() -> dict:
    checks: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="docx-fidelity-v2-") as folder:
        scratch = Path(folder) / "probe.docx"
        png = Path(folder) / "pixel.png"
        png.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9ZK1sAAAAASUVORK5CYII="))
        command(["officecli", "create", str(scratch)])
        operations = [
            {"command": "add", "parent": "/styles", "type": "style",
             "props": {"id": "ProbeStyle", "name": "Probe Style", "type": "paragraph", "basedOn": "Normal"}},
            {"command": "set", "path": "/styles/ProbeStyle",
             "props": {"align": "center", "spaceBefore": "12pt", "spaceAfter": "6pt",
                       "lineSpacing": "1.15x", "lineRule": "auto", "outlineLvl": "1"}},
            {"command": "add", "parent": "/body", "type": "paragraph",
             "props": {"style": "ProbeStyle", "align": "center", "spaceBefore": "12pt",
                       "spaceAfter": "6pt", "lineSpacing": "1.15x", "lineRule": "auto",
                       "keepNext": "true", "keepLines": "true"}},
            {"command": "add", "parent": "/body/p[1]", "type": "run",
             "props": {"text": "probe", "font.latin": "Arial", "font.ea": "Arial",
                       "font.cs": "Arial", "size": "13pt", "bold": "true",
                       "italic": "true", "underline": "single", "color": "#123456"}},
            {"command": "add", "parent": "/body", "type": "paragraph",
             "props": {"text": "list", "listStyle": "bullet", "numLevel": "0"}},
            {"command": "add", "parent": "/body", "type": "table",
             "props": {"rows": "1", "cols": "1", "align": "center", "layout": "fixed"}},
            {"command": "set", "path": "/body/tbl[1]/tr[1]/tc[1]", "props": {"text": "cell"}},
            {"command": "add", "parent": "/body", "type": "equation",
             "props": {"mode": "display", "formula": "x^2 + y^2"}},
            {"command": "add", "parent": "/body", "type": "paragraph", "props": {}},
            {"command": "add", "parent": "/body/p[3]", "type": "picture",
             "props": {"src": str(png), "width": "1cm", "alt": "probe"}}
        ]
        op_file = Path(folder) / "probe-ops.json"
        op_file.write_text(json.dumps(operations), encoding="utf-8")
        proc = command(["officecli", "batch", str(scratch), "--input", str(op_file), "--json"], check=False)
        checks.append({
            "name": "atomic-mixed-element-batch",
            "classification": "typed-roundtrip" if proc.returncode == 0 else "unsupported",
            "returnCode": proc.returncode,
            "evidence": (proc.stdout or proc.stderr).strip()[:1000]
        })
        command(["officecli", "close", str(scratch)], check=False)
        if proc.returncode == 0:
            targets = {
                "paragraph": ("/body/p[1]", {"style", "align", "spaceBefore", "spaceAfter", "lineSpacing", "lineRule", "keepNext", "keepLines"}),
                "run": ("/body/p[1]/r[1]", {"size", "bold", "italic", "underline", "color", "effective.font.ascii", "effective.font.hAnsi", "effective.font.eastAsia", "effective.font.cs"}),
                "style": ("/styles/ProbeStyle", {"align", "spaceBefore", "spaceAfter", "lineSpacing", "lineRule", "outlineLvl"}),
                "list": ("/body/p[2]", {"listStyle", "numLevel", "numId"}),
                "table": ("/body/tbl[1]", {"align", "layout"}),
                "table-cell": ("/body/tbl[1]/tr[1]/tc[1]", set()),
            }
            for name, (path, expected) in targets.items():
                try:
                    data = officecli_json("get", str(scratch), path)
                    item = ((data.get("results") or [{}])[0]
                            if isinstance(data, dict) and "results" in data else data)
                    fmt = item.get("format", {}) if isinstance(item, dict) else {}
                    present = sorted(key for key in expected if key in fmt or key in item)
                    classification = "typed-roundtrip" if expected.issubset(set(fmt) | set(item)) else "typed-lossy"
                    checks.append({"name": name, "path": path, "classification": classification,
                                   "expectedKeys": sorted(expected), "presentKeys": present,
                                   "readback": item})
                except Exception as exc:  # probe records a capability failure; it must not hide it
                    checks.append({"name": name, "path": path, "classification": "unsupported",
                                   "error": str(exc)})
            for name, selector in (("equation", "equation"), ("picture", "picture")):
                try:
                    data = officecli_json("query", str(scratch), selector)
                    matches = data.get("matches", 0) if isinstance(data, dict) else 0
                    checks.append({"name": name, "classification": "typed-roundtrip" if matches else "typed-lossy",
                                   "matches": matches})
                except Exception as exc:
                    checks.append({"name": name, "classification": "unsupported", "error": str(exc)})
    checks.extend(field_probe())
    checks.extend(placement_probe())
    return {"checks": checks}


def field_readback(scratch: Path) -> dict:
    """Field semantics as an independent reader sees them, without paths or ids."""
    fields = officecli_json("query", str(scratch), "field").get("results", [])
    return {
        "count": len(fields),
        "fields": [{"fieldType": item.get("format", {}).get("fieldType"),
                    "instruction": item.get("format", {}).get("instruction"),
                    "text": item.get("text")} for item in fields]
    }


def body_paragraph_xml(scratch: Path) -> tuple[str, int]:
    """Raw body paragraphs, the unit a multi-paragraph field region is replayed as."""
    for prefix, uri in (
            ("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main"),
            ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"),
            ("w14", "http://schemas.microsoft.com/office/word/2010/wordml")):
        ET.register_namespace(prefix, uri)
    document = command(["officecli", "raw", str(scratch), "/document"]).stdout
    body = ET.fromstring(document).find(W + "body")
    paragraphs = [child for child in (body if body is not None else [])
                  if child.tag == W + "p" and child.find(W + "pPr/" + W + "sectPr") is None]
    return "".join(ET.tostring(child, encoding="unicode") for child in paragraphs), len(paragraphs)


def field_probe() -> list[dict]:
    """Word field, TOC, bookmark and raw field-region capability, measured not assumed."""
    checks: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="docx-fidelity-v2-field-") as folder:
        scratch = Path(folder) / "field-probe.docx"
        command(["officecli", "create", str(scratch)])
        operations = [
            {"command": "add", "parent": "/body", "type": "paragraph",
             "props": {"text": "Alpha", "style": "Heading1", "outlineLvl": "0"}},
            {"command": "add", "parent": "/body/p[1]", "type": "bookmark",
             "props": {"name": "probeMark"}},
            {"command": "add", "parent": "/body", "type": "toc",
             "props": {"levels": "1-3", "hyperlinks": "true", "pagenumbers": "true"}},
            {"command": "add", "parent": "/body", "type": "paragraph", "props": {"text": "Beta"}},
            {"command": "add", "parent": "/body/p[3]", "type": "field",
             "props": {"fieldType": "pageref", "name": "probeMark"}},
            {"command": "set", "path": "/", "props": {"updateFields": "true"}}
        ]
        op_file = Path(folder) / "field-ops.json"
        op_file.write_text(json.dumps(operations), encoding="utf-8")
        proc = command(["officecli", "batch", str(scratch), "--input", str(op_file), "--json"],
                       check=False)
        checks.append({"name": "field-toc-bookmark-batch",
                       "classification": "typed-roundtrip" if proc.returncode == 0 else "unsupported",
                       "returnCode": proc.returncode,
                       "evidence": (proc.stdout or proc.stderr).strip()[:800]})
        command(["officecli", "close", str(scratch)], check=False)
        if proc.returncode:
            return checks
        for name, selector, expected in (("toc-element", "toc", {"levels", "hyperlinks"}),
                                         ("bookmark-element", "bookmark", {"name"})):
            try:
                results = officecli_json("query", str(scratch), selector).get("results", [])
                fmt = results[0].get("format", {}) if results else {}
                checks.append({"name": name, "matches": len(results),
                               "classification": "typed-roundtrip"
                               if results and expected.issubset(fmt) else "typed-lossy",
                               "readback": fmt})
            except Exception as exc:
                checks.append({"name": name, "classification": "unsupported", "error": str(exc)})
        before = field_readback(scratch)
        checks.append({"name": "field-element",
                       "classification": "typed-roundtrip" if before["count"] >= 2 else "typed-lossy",
                       "readback": before})
        try:
            document = officecli_json("get", str(scratch), "/")
            results = document.get("results", []) if isinstance(document, dict) else []
            update = results[0].get("format", {}).get("updateFields") if results else None
            checks.append({"name": "document-updateFields",
                           "classification": "typed-roundtrip"
                           if str(update).casefold() == "true" else "typed-lossy",
                           "readback": update})
        except Exception as exc:
            checks.append({"name": "document-updateFields", "classification": "unsupported",
                           "error": str(exc)})
        xml, paragraph_count = body_paragraph_xml(scratch)
        replay = [{"command": "remove", "path": f"/body/p[{index}]"}
                  for index in range(paragraph_count, 0, -1)]
        replay.append({"command": "raw-set", "part": "/document", "xpath": "//w:body",
                       "action": "prepend", "xml": xml})
        replay_file = Path(folder) / "replay-ops.json"
        replay_file.write_text(json.dumps(replay), encoding="utf-8")
        replay_proc = command(["officecli", "batch", str(scratch), "--input", str(replay_file), "--json"],
                              check=False)
        command(["officecli", "close", str(scratch)], check=False)
        after = field_readback(scratch) if replay_proc.returncode == 0 else {}
        checks.append({
            "name": "raw-field-region-replay",
            "classification": "raw-required" if replay_proc.returncode == 0 and after == before
            else "unsupported",
            "returnCode": replay_proc.returncode,
            "paragraphs": paragraph_count,
            "evidence": {"before": before, "after": after,
                         "batch": (replay_proc.stdout or replay_proc.stderr).strip()[:400]}
        })
    return checks


def placement_probe() -> list[dict]:
    """Ordered insertion, the primitive a preserved region needs to keep its place."""
    checks: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="docx-fidelity-v2-place-") as folder:
        scratch = Path(folder) / "placement-probe.docx"
        command(["officecli", "create", str(scratch)])
        operations = [
            {"command": "add", "parent": "/body", "type": "paragraph", "props": {"text": "A"}},
            {"command": "add", "parent": "/body", "type": "paragraph", "props": {"text": "C"}},
            {"command": "add", "parent": "/body", "type": "paragraph", "props": {"text": "B"},
             "index": 1}
        ]
        op_file = Path(folder) / "placement-ops.json"
        op_file.write_text(json.dumps(operations), encoding="utf-8")
        proc = command(["officecli", "batch", str(scratch), "--input", str(op_file), "--json"],
                       check=False)
        command(["officecli", "close", str(scratch)], check=False)
        order = []
        if proc.returncode == 0:
            order = [item.get("text") for item
                     in officecli_json("query", str(scratch), "paragraph").get("results", [])
                     if item.get("text")]
        checks.append({"name": "batch-positional-insert",
                       "classification": "typed-roundtrip" if order == ["A", "B", "C"] else "unsupported",
                       "returnCode": proc.returncode, "order": order})
    return checks


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("officecli-capabilities.json"))
    args = parser.parse_args()
    version = command(["officecli", "--version"]).stdout.strip()
    schema = {element: schema_for(element) for element in ELEMENTS}
    result = {
        "schema": "officecli-capabilities-v1",
        "measuredAt": datetime.now(timezone.utc).isoformat(),
        "runtime": {"officecli": version, "python": platform.python_version(), "platform": platform.platform()},
        "helpSchema": schema,
        "runtimeProbe": run_probe(),
        "classification": {
            "typed-roundtrip": "write/save/close/readback retained the asserted value",
            "typed-lossy": "typed write succeeded but required readback evidence was absent or changed",
            "raw-required": "typed API cannot represent the property; only a tested raw fallback may use it",
            "unsupported": "the runtime refused the operation or independent readback failed"
        }
    }
    write_json(args.out, result)
    bad = [x for x in result["runtimeProbe"]["checks"] if x["classification"] == "unsupported"]
    print(f"CAPABILITY PROBE wrote {args.out}: {len(result['runtimeProbe']['checks'])} checks, {len(bad)} unsupported")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
