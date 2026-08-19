#!/usr/bin/env python3
"""Independent OfficeCLI readback verifier for V2 operation plans."""

from __future__ import annotations

import argparse
import hashlib
import math
import re
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import (FidelityError, command, load_json, normalize_color, officecli_json,
                    sha256, write_json, xml_signature)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def normalize(value: Any) -> Any:
    value = normalize_color(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        low = value.casefold()
        if low in {"true", "false"}:
            return low
    return value


def point_value(value: Any) -> float | None:
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"(-?\d+(?:\.\d+)?)pt", value.strip())
    return float(match.group(1)) if match else None


def equivalent(want: Any, have: Any, key: str) -> bool:
    want, have = normalize(want), normalize(have)
    if key == "colWidths":
        clean = lambda value: str(value).replace("dxa", "").replace(" ", "")
        return clean(want) == clean(have)
    if key == "align" and {str(want).casefold(), str(have).casefold()} <= {"justify", "both"}:
        return True
    want_pt, have_pt = point_value(want), point_value(have)
    if want_pt is not None and have_pt is not None:
        return abs(want_pt - have_pt) <= 0.10 + 1e-9
    return str(want).casefold() == str(have).casefold()


def gate(gates: list[dict], name: str, ok: bool, evidence: Any = None,
         status: str = "REJECT") -> None:
    gates.append({"name": name, "status": "PASS" if ok else status, "evidence": evidence})


def text_runs(node: Any) -> list[dict]:
    found: list[dict] = []
    if isinstance(node, dict):
        if node.get("type") == "run" and node.get("text", ""):
            found.append(node)
        for child in node.get("children", []):
            found.extend(text_runs(child))
    elif isinstance(node, list):
        for child in node:
            found.extend(text_runs(child))
    return found


def resolved_actual(fmt: dict, key: str) -> Any:
    direct = {
        "effective.size": ("size",),
        "effective.font.ascii": ("font.latin", "font"),
        "effective.font.hAnsi": ("font.latin", "font"),
        "effective.font.eastAsia": ("font.ea", "font"),
        "effective.font.cs": ("font.cs", "font"),
        "effective.color": ("color",)
    }
    if key in fmt:
        return fmt[key]
    return next((fmt[source] for source in direct.get(key, ()) if source in fmt), None)


def top_level(results: list[dict], element: str) -> list[dict]:
    token = "p" if element == "paragraph" else "tbl"
    return [item for item in results if re.match(rf"^/body/{token}(?:\[|$)", item.get("path", ""))]


def compare_paragraph(gates: list[dict], expected: dict, actual: dict) -> None:
    prefix = f"{expected['blockId']} {expected['path']}"
    base = expected["baseStyle"]
    gate(gates, prefix + " base style",
         actual.get("style") in {base.get("id"), base.get("name")},
         {"want": base, "have": actual.get("style")})
    fmt = actual.get("format", {})
    aliases = {"indent": ("indent", "leftIndent"), "smallcaps": ("smallcaps", "smallCaps")}
    for key, want in expected.get("paragraph", {}).items():
        if key == "style":
            continue  # base style ID/name was checked above
        if key in {"listStyle", "start"}:
            have = fmt.get(key)
        else:
            have = next((fmt.get(alias) for alias in aliases.get(key, (key,)) if alias in fmt), None)
        gate(gates, prefix + f" paragraph.{key}", have is not None and equivalent(want, have, key),
             {"want": want, "have": have})
    actual_runs = text_runs(actual)
    expected_breaks = expected.get("breaks") or []
    if expected_breaks:
        have_breaks = [child.get("format", {}).get("breakType", "textWrapping")
                       for child in actual.get("children", []) if child.get("type") == "break"]
        gate(gates, prefix + " breaks", expected_breaks == have_breaks,
             {"want": expected_breaks, "have": have_breaks})
    expected_text = "".join(item.get("text", "") for item in expected.get("runs", [])
                            if item.get("type") in {"run", "hyperlink"})
    actual_text = "".join(item.get("text", "") for item in actual_runs)
    gate(gates, prefix + " text", expected_text == actual_text,
         {"want": expected_text[:300], "have": actual_text[:300]})
    if expected_text == actual_text:
        compare_run_formats(gates, prefix, expected.get("runs", []), actual_runs)
    raw_links = expected.get("rawRunProperties") or []
    effective = expected.get("effective", {})
    skip_characters = sum(len(item.get("text") or "") for item in expected.get("runs", [])
                          if item.get("rawRunProperties"))
    critical_map = {
        "effective.font.ascii": "effective.font.ascii",
        "effective.font.hAnsi": "effective.font.hAnsi",
        "effective.font.eastAsia": "effective.font.eastAsia",
        "effective.font.cs": "effective.font.cs",
        "effective.size": "effective.size",
        "effective.color": "effective.color"
    }
    per_run = [item for item in expected.get("runs", []) if item.get("type") == "run"]
    if per_run and all(item.get("effective") is not None for item in per_run):
        # Measured per-run faces are stricter than one paragraph-wide expectation: a run whose
        # complex-script font really is inherited is not forced to match its neighbours.
        wanted = by_character(per_run)
        have = by_character(actual_runs)
        if len(wanted) == len(have):
            for key in sorted({name for item in per_run for name in item["effective"]}):
                bad = []
                for index, (want_run, have_run) in enumerate(zip(wanted, have)):
                    want = (want_run.get("effective") or {}).get(key)
                    if want is None:
                        continue
                    actual = resolved_actual(have_run.get("format", {}), key)
                    if actual is None or not equivalent(want, actual, key):
                        bad.append({"character": index, "text": have_run.get("text", "")[:40],
                                    "want": want, "have": actual})
                gate(gates, prefix + " run " + key, not bad,
                     bad[:3] or {"characters": len(wanted)})
            return
    for key, actual_key in critical_map.items():
        if key not in effective:
            continue
        if not expected_text:
            # An empty or break-only paragraph carries its face on the paragraph mark, not on
            # a run. There is no run-level value to compare, and inventing one would be a
            # gate that always fails.
            gate(gates, prefix + " " + key, True, "paragraph has no text runs")
            continue
        bad = []
        raw_texts = {item.get("text") for item in expected.get("runs", [])
                     if item.get("rawRunProperties")}
        for index, run in enumerate(actual_runs, 1):
            if run.get("text") in raw_texts:
                continue  # asserted by the raw run-properties readback instead
            have = resolved_actual(run.get("format", {}), actual_key)
            if have is None or not equivalent(effective[key], have, key):
                bad.append({"run": index, "text": run.get("text", "")[:60],
                            "want": effective[key], "have": have})
        gate(gates, prefix + " " + key, bool(actual_runs) and not bad, bad or {"runs": len(actual_runs)})


def by_character(runs: list[dict], key: str = "text") -> list[dict]:
    """One entry per character, so a writer that splits or merges runs cannot hide a property."""
    spread: list[dict] = []
    for run in runs:
        spread.extend([run] * len(run.get(key, "") or ""))
    return spread


def compare_run_formats(gates: list[dict], prefix: str, expected_runs: list[dict],
                        actual_runs: list[dict]) -> None:
    """Direct run formatting is delivery-critical: caps, emphasis and colour live only here."""
    wanted = by_character([run for run in expected_runs
                           if run.get("type") in {"run", "hyperlink"}])
    have = by_character(actual_runs)
    keys = sorted({key for run in expected_runs for key in (run.get("format") or {})
                   if key != "text"})
    if not keys:
        return
    wanted = [run for run in wanted if not run.get("rawRunProperties")] \
        if any(run.get("rawRunProperties") for run in expected_runs) else wanted
    if any(run.get("rawRunProperties") for run in expected_runs):
        raw_texts = {run.get("text") for run in expected_runs if run.get("rawRunProperties")}
        have = [run for run in have if run.get("text") not in raw_texts]
    if len(wanted) != len(have):
        gate(gates, prefix + " run formatting", False,
             {"reason": "text length differs", "want": len(wanted), "have": len(have)})
        return
    for key in keys:
        bad = []
        for index, (want_run, have_run) in enumerate(zip(wanted, have)):
            want = (want_run.get("format") or {}).get(key)
            if want is None:
                continue
            actual = have_run.get("format", {}).get(key)
            if actual is None or not equivalent(want, actual, key):
                bad.append({"character": index, "text": have_run.get("text", "")[:40],
                            "want": want, "have": actual})
        gate(gates, prefix + f" run.{key}", not bad, bad[:3] or {"characters": len(wanted)})


def compare_preserved(gates: list[dict], expected: dict, actual: dict) -> None:
    """A preserved region is replayed verbatim, so its text is the assertion that it landed."""
    prefix = f"{expected['blockId']} {expected['path']}"
    have = "".join(item.get("text", "") for item in text_runs(actual)) or actual.get("text", "")
    gate(gates, prefix + " preserved text", expected.get("text", "") == have,
         {"want": expected.get("text", "")[:200], "have": have[:200],
          "sourceOrdinal": expected.get("sourceOrdinal")})


def border_matches(fmt: dict, key: str, want: Any) -> tuple[bool, list]:
    """A border is written as STYLE;SIZE;COLOR and read back as three separate keys."""
    style, size, color, space = (str(want).split(";") + ["", "", ""])[:4]
    have = [fmt.get(key), fmt.get(key + ".sz"), fmt.get(key + ".color"), fmt.get(key + ".space")]
    ok = equivalent(style, have[0], key) \
        and (not size or str(size) == str(have[1])) \
        and (not color or color.casefold() in {str(have[2] or "").lstrip("#").casefold(), "auto"}) \
        and (not space or str(space) == str(have[3]))
    return ok, have


def compare_measured_cell(gates: list[dict], block_id: str, expected: dict, actual: dict) -> None:
    """Every property measured on the source cell has to read back on the rebuilt cell."""
    prefix = f"{block_id} cell[{expected['row']},{expected['column']}]"
    gate(gates, prefix + " text", expected["text"] == actual.get("text", ""),
         {"want": expected["text"], "have": actual.get("text", "")})
    fmt = actual.get("format", {})
    for key, want in expected["measured"].items():
        if key.startswith("border."):
            ok, have = border_matches(fmt, key, want)
            gate(gates, prefix + " " + key, ok, {"want": want, "have": have})
            continue
        have = fmt.get(key)
        gate(gates, prefix + " " + key, have is not None and equivalent(want, have, key),
             {"want": want, "have": have})
    inner = expected.get("measuredParagraph")
    paragraphs = [child for child in actual.get("children", []) if child.get("type") == "paragraph"]
    if not inner:
        return
    if not paragraphs:
        gate(gates, prefix + " paragraph", False, "cell has no paragraph")
        return
    inner_fmt = paragraphs[0].get("format", {})
    base = inner.get("baseStyle", {})
    gate(gates, prefix + " paragraph base style",
         paragraphs[0].get("style") in {base.get("id"), base.get("name")},
         {"want": base, "have": paragraphs[0].get("style")})
    for key, want in {**inner.get("paragraph", {}), **inner.get("run", {})}.items():
        have = inner_fmt.get(key, inner_fmt.get("leftIndent") if key == "indent" else None)
        gate(gates, prefix + f" paragraph.{key}", have is not None and equivalent(want, have, key),
             {"want": want, "have": have})
    for key, want in inner.get("effective", {}).items():
        have = resolved_actual(inner_fmt, key)
        gate(gates, prefix + " " + key, have is not None and equivalent(want, have, key),
             {"want": want, "have": have})


def compare_cell(gates: list[dict], block_id: str, expected: dict, actual: dict) -> None:
    prefix = f"{block_id} cell[{expected['row']},{expected['column']}]"
    gate(gates, prefix + " text", expected["text"] == actual.get("text", ""),
         {"want": expected["text"], "have": actual.get("text", "")})
    paragraphs = [child for child in actual.get("children", []) if child.get("type") == "paragraph"]
    if not paragraphs:
        gate(gates, prefix + " paragraph", False, "cell has no paragraph")
        return
    paragraph = paragraphs[0]
    recipe = expected["recipe"]
    base = recipe["baseStyle"]
    gate(gates, prefix + " base style", paragraph.get("style") in {base.get("id"), base.get("name")},
         {"want": base, "have": paragraph.get("style")})
    fmt = paragraph.get("format", {})
    for key, want in recipe.get("paragraphDirect", {}).items():
        have = fmt.get(key, fmt.get("leftIndent") if key == "indent" else None)
        gate(gates, prefix + f" paragraph.{key}", have is not None and equivalent(want, have, key),
             {"want": want, "have": have})
    for key in ("effective.font.ascii", "effective.font.hAnsi", "effective.font.eastAsia",
                "effective.font.cs", "effective.size", "effective.color"):
        if key not in recipe.get("effective", {}):
            continue
        have = resolved_actual(fmt, key)
        gate(gates, prefix + " " + key,
             have is not None and equivalent(recipe["effective"][key], have, key),
             {"want": recipe["effective"][key], "have": have})


def validate_package(output: Path) -> tuple[bool | None, str]:
    proc = command(["officecli", "validate", str(output)], check=False, timeout=300)
    text = (proc.stdout + "\n" + proc.stderr).strip()
    if "no errors found" in text.casefold():
        return True, text[:500]
    if proc.returncode == 0 and not text:
        return None, "validator exited 0 without evidence"
    return False, text[:1000] or f"validator exit {proc.returncode}"


def package_readback(output: Path) -> dict:
    with zipfile.ZipFile(output) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
        sections = list(root.iter(W + "sectPr"))
        geometry = []
        for index, section in enumerate(sections, 1):
            size, margins = section.find(W + "pgSz"), section.find(W + "pgMar")
            geometry.append({"index": index,
                             "pageSize": dict(size.attrib) if size is not None else {},
                             "pageMargins": dict(margins.attrib) if margins is not None else {}})
        body = root.find(W + "body")
        text = "" if body is None else "".join(body.itertext()).strip()
        parts = {}
        for name in archive.namelist():
            payload = archive.read(name)
            if name.endswith(".xml"):
                try:
                    payload = ET.canonicalize(payload.decode("utf-8")).encode("utf-8")
                except (ET.ParseError, UnicodeDecodeError):
                    pass
            parts[name] = hashlib.sha256(payload).hexdigest()
        return {"sectionCount": len(sections), "geometry": geometry, "hasBodyText": bool(text),
                "parts": parts}


def verify(plan: dict, output: Path, report_path: Path, screenshot: Path | None,
           visual_review: str, use_existing_screenshot: bool = False) -> dict:
    gates: list[dict] = []
    gate(gates, "output exists", output.is_file(), str(output))
    if not output.is_file():
        return finish(gates, output, report_path, {"generated": False, "reviewed": False,
                                                    "accepted": False, "status": "UNREVIEWED"})
    gate(gates, "template self-reconstruction qualified",
         plan.get("qualification", {}).get("deliveryEligible") is True
         or plan.get("qualification", {}).get("purpose") == "self-reconstruction",
         plan.get("qualification"), "LIMITED")
    valid, evidence = validate_package(output)
    gate(gates, "OpenXML package validity", valid is True, evidence,
         "LIMITED" if valid is None else "REJECT")
    package = package_readback(output)
    expected_package = plan.get("expectedPackage", {})
    expected_sections = expected_package.get("sections", {})
    gate(gates, "section count and placement scope",
         package["sectionCount"] == expected_sections.get("count", package["sectionCount"]),
         {"want": expected_sections.get("count"), "have": package["sectionCount"]})
    gate(gates, "section page geometry",
         package["geometry"] == expected_sections.get("geometry", package["geometry"]),
         {"want": expected_sections.get("geometry"), "have": package["geometry"]})
    gate(gates, "main section is not blank", package["hasBodyText"], None)
    for part, want_hash in expected_package.get("preservedPartSha256", {}).items():
        have_hash = package["parts"].get(part)
        gate(gates, f"preserved package part {part}", have_hash == want_hash,
             {"want": want_hash, "have": have_hash})
    paragraphs_data = officecli_json("query", str(output), "paragraph", timeout=600)
    tables_data = officecli_json("query", str(output), "table", timeout=600)
    cells_data = officecli_json("query", str(output), "cell", timeout=600)
    equations_data = officecli_json("query", str(output), "equation", timeout=600)
    paragraphs = top_level(paragraphs_data.get("results", []), "paragraph")
    tables = top_level(tables_data.get("results", []), "table")
    expected_paragraphs = [item for item in plan["expectedReadback"]
                           if item["kind"] in {"paragraph", "preserved"}]
    expected_tables = [item for item in plan["expectedReadback"] if item["kind"] == "table"]
    expected_equations = [item for item in plan["expectedReadback"] if item["kind"] == "equation"]
    gate(gates, "generated paragraph count", len(paragraphs) == len(expected_paragraphs),
         {"want": len(expected_paragraphs), "have": len(paragraphs)})
    for expected, actual in zip(expected_paragraphs, paragraphs):
        if expected["kind"] == "preserved":
            compare_preserved(gates, expected, actual)
        else:
            compare_paragraph(gates, expected, actual)
    verify_fields(gates, plan, output, paragraphs)
    verify_raw_fallbacks(gates, plan, output)
    gate(gates, "generated table count", len(tables) == len(expected_tables),
         {"want": len(expected_tables), "have": len(tables)})
    all_cells = cells_data.get("results", [])
    for table_index, (expected, actual) in enumerate(zip(expected_tables, tables), 1):
        want_text = "".join("".join(row) for row in expected["rows"])
        table_cells = [cell for cell in all_cells
                       if cell.get("path", "").startswith(f"/body/tbl[{table_index}]/")]
        table_cells.sort(key=lambda cell: tuple(map(int, re.search(
            r"/tr\[(\d+)\]/tc\[(\d+)\]", cell["path"]).groups())))
        have_text = re.sub(r"\s+", "", "".join(cell.get("text", "") for cell in table_cells))
        gate(gates, f"{expected['blockId']} table text",
             re.sub(r"\s+", "", want_text) == have_text,
             {"want": want_text[:300], "have": "".join(cell.get("text", "") for cell in table_cells)[:300]})
        for key, want in expected.get("props", {}).items():
            if key in {"rows", "cols", "style", "padding", "border.all"}:
                continue
            fmt = actual.get("format", {})
            if key.startswith("border."):
                ok, have = border_matches(fmt, key, want)
            else:
                have = fmt.get(key)
                ok = have is not None and equivalent(want, have, key)
            gate(gates, f"{expected['blockId']} table.{key}", ok, {"want": want, "have": have})
        actual_by_position = {}
        for cell in table_cells:
            found = re.search(r"/tr\[(\d+)\]/tc\[(\d+)\]", cell["path"])
            if found:
                actual_by_position[(int(found.group(1)), int(found.group(2)))] = cell
        for expected_cell in expected.get("cells", []):
            actual_cell = actual_by_position.get((expected_cell["row"], expected_cell["column"]))
            if actual_cell and expected_cell.get("measured") is not None:
                compare_measured_cell(gates, expected["blockId"], expected_cell, actual_cell)
            elif actual_cell:
                compare_cell(gates, expected["blockId"], expected_cell, actual_cell)
            else:
                gate(gates, f"{expected['blockId']} cell[{expected_cell['row']},{expected_cell['column']}] exists",
                     False, "missing")
    expected_equation_count = len(expected_equations) + sum(
        item.get("type") == "equation" for paragraph in expected_paragraphs
        for item in paragraph.get("runs", []))
    have_equations = equations_data.get("matches", 0)
    gate(gates, "equation semantic count", have_equations == expected_equation_count,
         {"want": expected_equation_count, "have": have_equations})
    receipt_path = output.with_suffix(".execution.json")
    receipt = load_json(receipt_path) if receipt_path.is_file() else None
    gate(gates, "recorded atomic execution", bool(receipt) and receipt.get("status") == "PASS"
         and receipt.get("planSha256") == plan.get("planSha256"), receipt)
    visual = {"generated": False, "reviewed": visual_review != "unreviewed",
              "accepted": visual_review == "accepted", "status": visual_review.upper(),
              "path": None, "renderer": "html"}
    if screenshot:
        screenshot.parent.mkdir(parents=True, exist_ok=True)
        visual["path"] = str(screenshot.resolve())
        if use_existing_screenshot and screenshot.is_file():
            visual["generated"] = True
            visual["evidence"] = "existing OfficeCLI-rendered screenshot supplied for review"
        else:
            proc = command(["officecli", "view", str(output), "screenshot", "--grid", "auto",
                            "--render", "html", "--out", str(screenshot)], check=False, timeout=900)
            visual["generated"] = proc.returncode == 0 and screenshot.is_file()
            visual["evidence"] = (proc.stdout or proc.stderr).strip()[:500]
    if visual_review == "accepted" and not visual["generated"]:
        visual["accepted"] = False
        visual["status"] = "UNREVIEWED"
    gate(gates, "visual review accepted", visual["accepted"], visual,
         "REJECT" if visual_review == "rejected" else "LIMITED")
    return finish(gates, output, report_path, visual)


def bookmark_names(paragraphs: list[dict]) -> set[str]:
    """OfficeCLI surfaces bookmarks as paragraph children, not through a document selector."""
    names: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("type") == "bookmark":
                names.add(node.get("format", {}).get("name"))
            for child in node.get("children", []):
                walk(child)

    for paragraph in paragraphs:
        walk(paragraph)
    return names


def verify_raw_fallbacks(gates: list[dict], plan: dict, output: Path) -> None:
    """Every recorded raw operation needs its own readback test, or it is a silent edit."""
    entries = [(item, raw) for item in plan.get("expectedReadback", [])
               for raw in (item.get("rawRunProperties") or [])]
    if not entries:
        return
    with zipfile.ZipFile(output) as archive:
        document = archive.read("word/document.xml").decode("utf-8")
    root = ET.fromstring(document)
    body = root.find(W + "body")
    paragraphs = [child for child in (body if body is not None else []) if child.tag == W + "p"]
    for item, raw in entries:
        ordinal = item.get("paragraphOrdinal")
        node = None
        if ordinal and ordinal <= len(paragraphs):
            links = paragraphs[ordinal - 1].findall(W + "hyperlink")
            if raw["index"] <= len(links):
                run = links[raw["index"] - 1].find(W + "r")
                node = run.find(W + "rPr") if run is not None else None
        have = xml_signature(ET.tostring(node, encoding="unicode")) if node is not None else None
        gate(gates, f"{item['blockId']} raw hyperlink run properties[{raw['index']}]",
             have == raw["xmlSha256"], {"want": raw["xmlSha256"][:16],
                                        "have": (have or "missing")[:16]})


def verify_fields(gates: list[dict], plan: dict, output: Path, paragraphs: list[dict]) -> None:
    """Field semantics are only preserved if an independent readback finds the same
    instructions, and if the bookmarks the references point at still exist."""
    expected = plan.get("expectedPackage", {})
    want = expected.get("fieldInstructions")
    if want is None:
        return
    fields = officecli_json("query", str(output), "field", timeout=600).get("results", [])
    have = sorted((item.get("format", {}).get("instruction") or "").strip() for item in fields)
    gate(gates, "field instructions", sorted(want) == have,
         {"wantCount": len(want), "haveCount": len(have),
          "missing": sorted(set(want) - set(have))[:6],
          "unexpected": sorted(set(have) - set(want))[:6]})
    want_toc = expected.get("tocInstructions") or []
    toc = officecli_json("query", str(output), "toc", timeout=600).get("results", [])
    have_toc = sorted((item.get("text") or "").strip() for item in toc)
    gate(gates, "table of contents field", len(want_toc) == len(have_toc)
         and all(any(text.startswith(item.split(" \\")[0]) for text in have_toc)
                 for item in want_toc),
         {"want": want_toc, "have": have_toc})
    targets = sorted({text.split()[1] for text in want
                      if text.startswith("PAGEREF ") and len(text.split()) > 1})
    if not targets:
        return
    names = bookmark_names(paragraphs)
    missing = [name for name in targets if name not in names]
    gate(gates, "field bookmark targets", not missing,
         {"missing": missing[:10], "targets": len(targets), "bookmarks": len(names)})


def finish(gates: list[dict], output: Path, report_path: Path, visual: dict) -> dict:
    statuses = [item["status"] for item in gates]
    verdict = "REJECT" if "REJECT" in statuses else "UNSUPPORTED" if "UNSUPPORTED" in statuses \
        else "LIMITED" if "LIMITED" in statuses else "PASS"
    report = {
        "schema": "fidelity-report-v1", "verdict": verdict,
        "verifiedAt": datetime.now(timezone.utc).isoformat(),
        "output": {"path": str(output.resolve()), "sha256": sha256(output) if output.is_file() else None},
        "gates": gates, "visual": visual,
        "summary": {"pass": statuses.count("PASS"), "reject": statuses.count("REJECT"),
                    "unsupported": statuses.count("UNSUPPORTED"), "limited": statuses.count("LIMITED")}
    }
    write_json(report_path, report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--visual-review", choices=("unreviewed", "accepted", "rejected"),
                        default="unreviewed")
    parser.add_argument("--use-existing-screenshot", action="store_true",
                        help="use an already generated OfficeCLI screenshot instead of rendering again")
    args = parser.parse_args()
    try:
        report = verify(load_json(args.plan), args.output, args.report, args.screenshot,
                        args.visual_review, args.use_existing_screenshot)
        print(f"FIDELITY {report['verdict']}: {report['summary']} -> {args.report}")
        for item in report["gates"]:
            if item["status"] != "PASS":
                print(f"  {item['status']} {item['name']}: {item.get('evidence')}")
        return 0 if report["verdict"] == "PASS" else (1 if report["verdict"] == "REJECT" else 3)
    except FidelityError as exc:
        print(f"{exc.status}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
