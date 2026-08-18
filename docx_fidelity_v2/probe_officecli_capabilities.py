#!/usr/bin/env python3
"""Measure the installed OfficeCLI instead of trusting prose capability claims."""

from __future__ import annotations

import argparse
import base64
import json
import platform
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from common import command, json_envelope, officecli_json, write_json


ELEMENTS = ("paragraph", "run", "style", "table", "table-cell", "section", "picture", "equation")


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
    return {"checks": checks}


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
