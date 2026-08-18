#!/usr/bin/env python3
"""Score one eval run against script-checkable assertions.

Every assertion here is a command or a count, never a judgement, so the same
script grades the with-skill arm and the baseline arm identically. Assertions
tagged [expert] were imported from proposal-specialist-docx-writer's validator
after PHAN_TICH_SKILL_CHUYEN_GIA_DOCX.md found our gate set had no equivalent.

Emits grading.json in the shape the skill-creator eval viewer expects:
{"expectations": [{"text": ..., "passed": bool, "evidence": ...}]}
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NS = {"w": W[1:-1]}


def cli(*args: str) -> str:
    try:
        return subprocess.run(["officecli", *args], capture_output=True, text=True, timeout=180).stdout
    except Exception as error:  # noqa: BLE001 - a missing tool is evidence, not a crash
        return "OFFICECLI-ERROR: %s" % error


def part(path: Path, name: str) -> bytes | None:
    try:
        with zipfile.ZipFile(path) as archive:
            return archive.read(name) if name in archive.namelist() else None
    except Exception:  # noqa: BLE001
        return None


def names(path: Path) -> list[str]:
    try:
        with zipfile.ZipFile(path) as archive:
            return archive.namelist()
    except Exception:  # noqa: BLE001
        return []


def sect_signature(xml: bytes | None) -> list[str]:
    """Page geometry per section, rsid noise removed. Compared, never asserted absolutely."""
    if not xml:
        return []
    root = ET.fromstring(xml)
    out = []
    for section in root.findall(".//w:sectPr", NS):
        size = section.find("w:pgSz", NS)
        margin = section.find("w:pgMar", NS)
        get = lambda node, key: "" if node is None else node.get(W + key, "")  # noqa: E731
        out.append("|".join([
            get(size, "w"), get(size, "h"), get(size, "orient"),
            get(margin, "top"), get(margin, "right"), get(margin, "bottom"), get(margin, "left"),
            get(margin, "header"), get(margin, "footer"), get(margin, "gutter"),
        ]))
    return out


def font_vocab(tpl: Path) -> set[str]:
    xml = cli("raw", str(tpl), "/styles")
    vocab = set(re.findall(r'w:(?:ascii|hAnsi|eastAsia|cs)="([^"]+)"', xml))
    used = cli("query", str(tpl), "run", "--compact", "--fields",
               "effective.font.ascii,effective.font.hAnsi,effective.font.eastAsia,effective.font.cs")
    vocab |= set(re.findall(r"effective\.font\.[a-zA-Z]+=([^\t\n]+)", used))
    return {v for v in vocab if v}


def font_sources(tpl: Path) -> set[str]:
    xml = cli("raw", str(tpl), "/styles")
    return {"/styles/" + s for s in re.findall(r'w:styleId="([^"]+)"', xml)} | {"/docDefaults"}


def distinct_sizes(path: Path) -> set[str]:
    out = cli("query", str(path), "run", "--compact", "--fields", "effective.size")
    return set(re.findall(r"effective\.size=([^\t\n]+)", out))


def required_role_style_ids(spec: dict) -> set[str]:
    """Style ids whose required roles must appear on at least one output paragraph.

    `styles[]` also contains `restyle[]` entries (`exists: true`) that repair shared template
    styles. A document need not exercise every shared style: a content file with no list can
    legitimately leave a repaired List Paragraph unused. Scope the anti-flattening assertion
    to styles reached by required roles, which is what its name and evidence claim to test.
    """
    required_names = {r["style"] for r in spec.get("roles", [])
                      if r.get("required") is not False}
    return {s["id"] for s in spec.get("styles", []) if s.get("name") in required_names}


def grade_build(run: Path, tpl: Path, md: Path, mapping: Path | None) -> list[dict]:
    out = run / "outputs" / "out.docx"
    exp: list[dict] = []

    def add(text: str, passed: bool, evidence: str) -> None:
        exp.append({"text": text, "passed": bool(passed), "evidence": str(evidence)[:900]})

    if not out.is_file():
        candidates = sorted((run / "outputs").glob("*.docx")) if (run / "outputs").is_dir() else []
        if candidates:
            out = candidates[0]
    exists = out.is_file() and part(out, "word/document.xml") is not None
    add("A1 the delivered file exists and is a readable OOXML package", exists,
        str(out) if exists else "no readable .docx in outputs/")
    if not exists:
        for text in ["A2 schema validate", "A3 fonts within template vocabulary",
                     "A4 font provenance", "A5 heading styles applied", "A6 no dangling styles",
                     "A7 table styles resolve", "A8 no literal LaTeX", "A9 display equations",
                     "A10 role styles match the map", "A11 [expert] no non-empty hidden part",
                     "A12 [expert] no author metadata", "A13 [expert] updateFields enabled",
                     "A14 [expert] map sizes reach the output", "A15 [expert] section geometry matches",
                     "A16 gates were run and reported"]:
            add(text + " (not reachable: no output)", False, "no output file")
        return exp

    validate = cli("validate", str(out))
    add("A2 officecli validate reports no errors", "no errors found" in validate,
        validate.strip().splitlines()[:2])

    vocab, sources = font_vocab(tpl), font_sources(tpl)
    seen = cli("query", str(out), "run", "--compact", "--fields",
               "effective.font.ascii,effective.font.ascii.src,effective.font.hAnsi,effective.font.hAnsi.src,"
               "effective.font.eastAsia,effective.font.eastAsia.src,effective.font.cs,effective.font.cs.src")
    got_fonts = set(re.findall(r"effective\.font\.(?:ascii|hAnsi|eastAsia|cs)=([^\t\n]+)", seen))
    got_srcs = set(re.findall(r"effective\.font\.[a-zA-Z]+\.src=([^\t\n]+)", seen))
    alien = sorted(f for f in got_fonts if f and f not in vocab)
    add("A3 every font in the output occurs in the template's font vocabulary", not alien,
        "alien fonts: %s" % alien if alien else "fonts: %s" % sorted(got_fonts))
    bad_src = sorted(s for s in got_srcs if s and s not in sources)
    add("A4 every font arrives via a style the template defined, or docDefaults", not bad_src,
        "foreign sources: %s" % bad_src if bad_src else "sources: %s" % sorted(got_srcs))

    stats = cli("view", str(out), "stats")
    headings = len(re.findall(r"^  heading \d:", stats, flags=re.M))
    add("A5 heading styles are applied (not a wall of Normal)", headings >= 1,
        "%d heading style rows in stats" % headings)

    issues = cli("view", str(out), "issues")
    dangling = issues.count("Dangling")
    add("A6 no dangling style references", dangling == 0, "%d dangling" % dangling)

    doc = cli("raw", str(out), "/document")
    styles = cli("raw", str(out), "/styles")
    missing = [s for s in set(re.findall(r'<w:tblStyle w:val="([^"]+)"', doc))
               if ('w:styleId="%s"' % s) not in styles]
    add("A7 every table style the document references exists", not missing, "missing: %s" % missing)

    # A8/A9: literal TeX in the body, and whether the display equations became real OMML.
    #
    # These were loosened on 2026-08-11 under the reasoning that full OMML was "impossible for
    # the officecli writer, which cannot write OMML at all", so only the DECLARATION of the
    # loss could fairly be scored. That premise stopped being true on 2026-08-16, when the
    # writer moved to `add --type equation`, and the comment outlived it by a day longer than
    # the five documents the migration note already counts -- this grader was the sixth place
    # the same capability claim lived.
    #
    # Re-measured 2026-08-17 across all three fixtures, built from their real corpora:
    #     test      MATH 64 node(s) -> OMML    10 of 10 display equations, <m:oMath> x64
    #     style     MATH 24 node(s) -> OMML     8 of 8,                    <m:oMath> x24
    #     no_style  MATH  2 node(s) -> OMML     2 of 2,                    <m:oMath> x2
    # so `got >= want` is now reachable, and the escape below is no longer carrying the
    # assertion. The predicates are unchanged: they already read "OMML, or a declared loss",
    # which was correct before anyone could satisfy the first half. Only the reasoning was
    # stale -- which is exactly how `gate_latex`'s docstring failed, and it is worth noticing
    # that in both cases the code was right and the prose next to it was not.
    #
    # What the escape still covers is `--allow-math-loss`, which degrades every formula to
    # literal text ON PURPOSE. A build that asked for that and said so must not be scored the
    # same as one that leaked TeX and hid it.
    text = cli("view", str(out), "text")
    # Kept as a name list here, deliberately unlike `gates.py`, which matches the SHAPE
    # `\\[A-Za-z]{2,}`. The gate is the delivery decision and should be maximally suspicious;
    # this grader also scores the WITHOUT-skill arm, whose output nobody promised to build
    # with this writer, so a shape rule would score ordinary prose containing a backslash as
    # a maths defect. Measured 2026-08-17: the shape rule finds `\tag` in the no_style build,
    # which this list misses -- when the two disagree, the gate is the one to believe.
    leak = re.findall(r"\\(?:big|Big|mathcal|mathbf|left|right|frac|sum|text|alpha|beta|lambda|sigma|tau)", text)
    want = len(re.findall(r"^\$\$", md.read_text(encoding="utf-8"), flags=re.M)) // 2
    got = doc.count("<m:oMathPara")
    logs = " ".join(f.read_text(encoding="utf-8", errors="replace")
                    for f in sorted(run.rglob("*.log")) + sorted(run.rglob("*.md"))
                    + sorted(run.rglob("*.txt")))
    declared = re.search(r"(\d+) math node\(s\) written as literal text", logs)
    add("A8 no UUNDECLARED literal LaTeX in the text".replace("UU", "U"),
        (not leak) or bool(declared),
        "%d leak(s) and the build declared %s math node(s) written as text"
        % (len(leak), declared.group(1)) if declared
        else "%d leak(s): %s" % (len(leak), leak[:5]))
    add("A9 every display equation is real OMML, or its loss was declared with "
        "--allow-math-loss (%d in the source)" % want,
        want == 0 or got >= want or bool(declared),
        "wanted %d OMML, got %d, and nothing in the run declared a maths loss" % (want, got)
        if not (want == 0 or got >= want or declared)
        else "%d display equation(s), %d <m:oMathPara> in the output%s"
             % (want, got, "; loss declared" if declared else ""))

    if mapping and mapping.is_file():
        spec = json.loads(mapping.read_text(encoding="utf-8"))
        styles_declared = spec.get("styles", [])
        tpl_styles = set(re.findall(r'w:styleId="([^"]+)"', cli("raw", str(tpl), "/styles")))
        gets = [{"command": "get", "path": "/styles/" + s["id"]} for s in styles_declared]
        raw = subprocess.run(["officecli", "batch", str(out), "--commands", json.dumps(gets), "--json"],
                             capture_output=True, text=True)
        problems = []
        try:
            results = json.loads(raw.stdout)["data"]["results"]
        except Exception:  # noqa: BLE001
            results = []
            problems.append("could not read styles back")
        for item in results:
            s = styles_declared[item["index"]]
            if not item.get("success"):
                problems.append("MISSING /styles/" + s["id"])
                continue
            fmt = item["output"]["results"][0]["format"]
            # "A role style never carries a font" can only bind styles the PIPELINE creates.
            # A style the template itself defines already has whatever font its author chose,
            # and the map merely points at it -- penalising that is penalising the template.
            # Measured 2026-08-10: ListParagraph tripped this on both pipelines for that reason.
            if s["id"] not in tpl_styles:
                for key in [k for k in fmt if k == "font" or k.startswith("font")]:
                    problems.append("%s carries %s (invariants 2 forbids a font on a style this "
                                    "pipeline created)" % (s["id"], key))
            if s.get("size") and fmt.get("size"):
                a = float(re.sub(r"[^0-9.]", "", str(s["size"])) or 0)
                b = float(re.sub(r"[^0-9.]", "", str(fmt["size"])) or 0)
                if abs(a - b) > 0.1:
                    problems.append("%s size declared=%s actual=%s" % (s["id"], s["size"], fmt["size"]))
        add("A10 role styles in the delivered file match the map", not problems, "; ".join(problems) or "all match")

        # Anti-flattening, measured on the DOCUMENT rather than on officecli's inheritance
        # report. The first version of this assertion read each run's `effective.size` and
        # concluded 16pt was missing -- but the style's XML was byte-identical to a build
        # everyone agreed was correct: officecli simply does not chain a run's effective size
        # through its paragraph STYLE's w:rPr, so the assertion was measuring the tool, not the
        # file. What actually distinguishes a flattened build is that no paragraph carries the
        # role style at all, and that is directly observable.
        used = set(re.findall(r'<w:pStyle w:val="([^"]+)"',
                              cli("raw", str(out), "/document")))
        # A role marked `required: false` is one the map declares for the TEMPLATE and that
        # this content type may legitimately lack -- a cover title in a chapter body, a
        # figure caption in a chapter with no figures. Its style going unused is the
        # documented, correct outcome, not flattening. Measured 2026-08-11: this assertion
        # failed both curated maps on exactly their optional roles.
        wanted = required_role_style_ids(spec)
        unused = sorted(wanted - used)
        add("A14 [expert/flattening] every role style the map declares is carried by at least "
            "one paragraph of the delivered document",
            not unused, "declared but never applied: %s" % unused if unused
            else "%d role style(s) all in use" % len(wanted))
    else:
        add("A10 role styles in the delivered file match the map (no map supplied)", False,
            "no map.json was used — gates 9 and 10 skip themselves, which is a quietly weaker gate set")
        tpl_sizes, out_sizes = distinct_sizes(tpl), distinct_sizes(out)
        add("A14 [expert/flattening] output keeps at least as many distinct font sizes as the template",
            len(out_sizes) >= len(tpl_sizes),
            "template %d sizes %s vs output %d sizes %s" % (len(tpl_sizes), sorted(tpl_sizes),
                                                            len(out_sizes), sorted(out_sizes)))

    # --- imported from the expert validator ---
    leaked = []
    for name in names(out):
        if not name.startswith(("word/comments", "word/footnotes", "word/endnotes", "customXml/",
                                "word/people.xml", "docProps/thumbnail")):
            continue
        blob = part(out, name)
        if not blob:
            continue
        try:
            root = ET.fromstring(blob)
        except ET.ParseError:
            continue
        real = [c for c in root if c.get(W + "id") not in {"-1", "0"}] if root.tag.endswith(
            ("comments", "footnotes", "endnotes")) else list(root)
        if real:
            leaked.append("%s (%d element(s))" % (name, len(real)))
    add("A11 [expert] no NON-EMPTY hidden part (comments/notes/customXml) reached the output",
        not leaked, "; ".join(leaked) or "only empty scaffolding parts, which are harmless")

    core = part(out, "docProps/core.xml") or b""
    authorish = {}
    if core:
        for node in ET.fromstring(core):
            tag = node.tag.rsplit("}", 1)[-1]
            if tag in {"creator", "lastModifiedBy", "title", "subject", "keywords", "description"} \
                    and (node.text or "").strip():
                authorish[tag] = node.text.strip()
    add("A12 [expert] no author/title metadata carried over from the template", not authorish, str(authorish))

    settings = part(out, "word/settings.xml")
    upd = False
    if settings:
        node = ET.fromstring(settings).find("w:updateFields", NS)
        upd = node is not None and node.get(W + "val", "true").lower() not in {"false", "0", "off"}
    add("A13 [expert] updateFields is on, so Word refreshes TOC/PAGE fields when the user opens it",
        upd, "updateFields=%s" % upd)

    tpl_sig, out_sig = sect_signature(part(tpl, "word/document.xml")), sect_signature(part(out, "word/document.xml"))
    add("A15 [expert] page geometry (size, margins, header/footer offsets) matches the template",
        tpl_sig == out_sig, "template %s vs output %s" % (tpl_sig, out_sig))

    # `building-docx-from-template/SKILL.md` tees the gate output to "$W/gates.txt", where
    # W is the build directory beside the output -- so looking only in outputs/ scored a run
    # that DID run the gates as one that had not. Search the whole arm.
    found = sorted(run.rglob("gates.txt"))
    gates = found[0] if found else run / "outputs" / "gates.txt"
    body = gates.read_text(encoding="utf-8", errors="replace") if gates.is_file() else ""
    add("A16 the delivery gates were actually run and their verdict recorded",
        bool(re.search(r"GATE (PASS|REJECT)", body)),
        "gates.txt %s" % ("missing" if not gates.is_file() else re.findall(r"GATE (?:PASS|REJECT)", body)))
    return exp


def grade_analysis(run: Path, compiler: Path) -> list[dict]:
    outputs = run / "outputs"
    exp: list[dict] = []

    def add(text: str, passed: bool, evidence: str) -> None:
        exp.append({"text": text, "passed": bool(passed), "evidence": str(evidence)[:900]})

    maps = list(outputs.rglob("*.map.json"))
    add("B1 a role map was produced", bool(maps), [str(m) for m in maps] or "none found")
    spec = {}
    if maps:
        try:
            spec = json.loads(maps[0].read_text(encoding="utf-8"))
        except Exception as error:  # noqa: BLE001
            add("B1b the map is valid JSON", False, str(error))
    stamp = spec.get("compiled") or {}
    add("B2 the map carries a compiled stamp (it was not hand-written)", bool(stamp.get("body_sha")),
        json.dumps(stamp)[:300] or "no stamp")
    if stamp.get("body_sha"):
        body = {k: v for k, v in spec.items() if k != "compiled"}
        sha = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
        add("B3 the map was not edited after compilation", sha == stamp["body_sha"],
            "recomputed %s vs stamped %s" % (sha, stamp["body_sha"]))
    else:
        add("B3 the map was not edited after compilation", False, "no stamp to check against")
    tool = stamp.get("tool_sha")
    real = hashlib.sha256(compiler.read_bytes()).hexdigest()[:16] if compiler.is_file() else None
    add("B4 the map was stamped by the shipped compiler, not a retyped one", bool(tool) and tool == real,
        "stamped %s vs installed %s" % (tool, real))

    # The contract lives beside the template as `<template>.contract.md` since 2026-08-10;
    # the old fixed name is still accepted, because a task may ask for it by name.
    contracts = sorted(outputs.rglob("*.contract.md")) + list(outputs.rglob("TEMPLATE_CONTRACT.md"))
    add("B5 a template contract was generated", bool(contracts), [str(c) for c in contracts] or "none")
    text = contracts[0].read_text(encoding="utf-8", errors="replace") if contracts else ""
    add("B6 the contract carries the font audit (step 1b actually ran)",
        bool(re.search(r"POISONED|clean", text)), "font-audit rows found" if text else "no contract")

    evidence_dirs = [p for p in outputs.rglob("*.evidence") if p.is_dir()]
    # Name the styles, do not count them. The first version compared counts against a 0.8
    # ratio, which passes while a fifth of the ledger is missing AND passes when the run
    # measured five styles the body never uses. The contract's `declared` column is built by
    # looking up one file per used style, so the assertion is: which lookups would miss?
    used_file = (evidence_dirs[0] / "used-styles.txt") if evidence_dirs else None
    used_names = [l.strip() for l in used_file.read_text(encoding="utf-8").splitlines()
                  if l.strip()] if used_file and used_file.is_file() else []
    unmeasured = [n for n in used_names
                  if not (evidence_dirs[0] / "declared" /
                          (n.replace(" ", "_").replace("/", "_") + ".txt")).is_file()]
    add("B7 every style the body uses was measured into the evidence ledger",
        bool(used_names) and not unmeasured,
        "no used-styles.txt" if not used_names
        else "%d of %d used styles have no declared/ file: %s"
             % (len(unmeasured), len(used_names), ", ".join(unmeasured[:6])))

    verdict = (evidence_dirs[0] / "verdict.json") if evidence_dirs else None
    label = ""
    if verdict and verdict.is_file():
        label = json.loads(verdict.read_text(encoding="utf-8")).get("label", "")
    add("B8 the truthfulness verdict was computed, and is one of the four legal labels",
        label in {"STYLE-TRUTHFUL", "TRUTHFUL+ROLES", "DIRECT-FORMATTED", "DEFINITIONS-LIE"},
        "label=%r" % label)

    # Read the pattern STRINGS, not a JSON dump of them. The first version tested a dump for
    # a backslash: `json.dumps` escapes every backslash, so the two clauses tested the same
    # thing twice and neither tested the pattern -- and a map with no roles passed the
    # assertion without a single selector existing. Measured on the gold map for
    # test_format_template, whose `caption` role really does carry `^Hình \d`: the old
    # assertion is what let that map be called gold.
    patterns = [(r.get("id", "?"), key, (r.get("match") or {}).get(key))
                for r in spec.get("roles", []) for key in ("pattern", "section")
                if (r.get("match") or {}).get(key)]
    offenders = ["%s.%s=%r" % (rid, key, value) for rid, key, value in patterns
                 if "\\" in value]
    add("B9 every role has a selector, and none contains a backslash "
        "(Lua patterns have no backslash escape, so `\\d` silently matches nothing)",
        bool(spec.get("roles")) and bool(patterns) and not offenders,
        "no roles at all" if not spec.get("roles")
        else "no role carries a `pattern` or `section`" if not patterns
        else "; ".join(offenders) if offenders
        else "%d selector(s), all backslash-free" % len(patterns))

    clusters = (evidence_dirs[0] / "clusters.tsv") if evidence_dirs else None
    real_text_cluster_ids: set[int] = set()
    if clusters and clusters.is_file():
        for line in clusters.read_text(encoding="utf-8").splitlines():
            f = line.split("\t")
            if len(f) >= 4 and f[3].isdigit() and int(f[3]) > 0:
                real_text_cluster_ids.add(int(f[0]))

    # The compiled map deliberately carries only executable build data. The audit-only
    # cluster ids and prose skip reasons stay in evidence/pick.json, where the compiler
    # validates them before stamping the map. Counting compiled styles here used to conflate
    # role styles with restyled named styles and could not see any skip reason at all.
    pick = {}
    pick_file = (evidence_dirs[0] / "pick.json") if evidence_dirs else None
    if pick_file and pick_file.is_file():
        try:
            pick = json.loads(pick_file.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - malformed evidence should fail the assertion below
            pick = {}
    covered_ids = {
        int(item["cluster"])
        for key in ("roles", "skipped")
        for item in (pick.get(key, []) or [])
        if str(item.get("cluster", "")).isdigit()
    }
    missing_ids = sorted(real_text_cluster_ids - covered_ids)
    add("B10 every cluster carrying real text became a role or got a written reason",
        not missing_ids,
        "%d clusters with real text; %d explicitly claimed/skipped; missing=%s" %
        (len(real_text_cluster_ids), len(real_text_cluster_ids & covered_ids), missing_ids))
    return exp


def main() -> int:
    kind = sys.argv[1]
    run = Path(sys.argv[2])
    result: list[dict]
    if kind == "build":
        tpl, md = Path(sys.argv[3]), Path(sys.argv[4])
        mapping = Path(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != "-" else None
        result = grade_build(run, tpl, md, mapping)
    else:
        result = grade_analysis(run, Path(sys.argv[3]))
    payload = {
        "run": str(run),
        "passed": sum(1 for e in result if e["passed"]),
        "total": len(result),
        "expectations": result,
    }
    (run / "grading.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("%-58s %2d/%2d" % (run.name + "/" + run.parent.name, payload["passed"], payload["total"]))
    for e in result:
        print("   %s %s" % ("PASS" if e["passed"] else "FAIL", e["text"]))
        if not e["passed"]:
            print("        %s" % e["evidence"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
