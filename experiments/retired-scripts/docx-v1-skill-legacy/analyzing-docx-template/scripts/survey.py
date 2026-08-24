#!/usr/bin/env python3
"""Steps 1-4 of the analysis, as ONE command: measure the template into its evidence ledger.

    survey.py --tpl template.docx

Writes `<template>.evidence/` -- the ledger steps 5, 6 and 7 read -- and prints the ranked
cluster list step 5 has to read, the poisoned styles, the truthfulness verdict and the
round-trip census. Everything it prints is also kept in `<evidence>/survey.log`.

Why this is a script and not four pasted blocks. Measured 2026-08-13 on
`nemotron-3-nano-30b-a3b`, the first live drive of this skill: the model split step 1's block
across tool calls, opencode gives each bash call a FRESH shell, `$TPL` was empty from the
second command onward, and `officecli view "" outline` answered with its entire help page --
six times, ~1,500 tokens each. 44 bash calls later the run ended with no contract, no map, and
no message to the user. Nothing was wrong with the block. A block that must be pasted whole
and then survive in one shell is a script that has not been written yet (invariants 3, 11) --
the same conclusion `build_docx.py` reached for the build side, which on the same model that
same hour delivered a GATE PASS document in two bash calls.

The measurements are NOT reimplemented here. `vocabulary.py`, `verdict.py` and `cluster.py`
are the shipped scripts, called as subprocesses, and every file this leaves in the ledger is
the file the pasted blocks left. What is gone is the glue that carried `$TPL`, `$EV` and `$SK`
between tool calls.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent

# Every paragraph property officecli knows, minus the resolved values (effective.*) and the
# pilcrow's own formatting (markRPr.*, which styles the paragraph mark and not any text a
# reader sees). The list is READ from the schema, never typed: an earlier version clustered on
# a hand-picked (size, bold, italic) tuple and collapsed 39/27/11 distinct formats down to
# 6/7/4, merging exactly the axes that carried the meaning.
DROP_FIELDS = {"style", "paraId", "numId", "numLevel", "start", "listStyle", "numFmt",
               "text", "outlineLvl", "rStyle"}

failures: list[str] = []


class _Tee:
    """Everything the survey says, kept as well as printed.

    Same reason `build_docx.py` owns its log: a step the caller has to remember -- here,
    `| tee "$EV/…"` -- is a step that gets skipped.
    """

    def __init__(self, stream) -> None:
        self.stream = stream
        self.buf: list[str] = []

    def write(self, s: str) -> int:
        self.buf.append(s)
        return self.stream.write(s)

    def flush(self) -> None:
        self.stream.flush()

    def isatty(self) -> bool:
        return False


def say(fmt: str, *args) -> None:
    print(fmt % args if args else fmt, file=sys.stderr)


def run(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(args, capture_output=True, text=True)
    if check and proc.returncode != 0:
        sys.exit("STOP: %s failed (exit %d)\n%s"
                 % (args[0], proc.returncode, (proc.stderr or proc.stdout)[:2000]))
    return proc


def occ(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    """officecli, with the one retry its own error message asks for.

    officecli keeps a resident process per document. A survey that ran earlier leaves one
    holding the template, and the next run's first command dies with `Resident … is running
    but the command could not be delivered (main pipe busy…). Retry, or run 'officecli
    close'`. Measured 2026-08-13: that is exactly what the second hand-test of this script
    hit, on nothing worse than being run twice. The message names the fix, so do it here
    instead of leaving a re-run to fail in front of the operator.
    """
    proc = run("officecli", *args, check=False)
    if proc.returncode != 0 and "main pipe busy" in (proc.stdout + proc.stderr):
        if len(args) > 1 and Path(args[1]).is_file():
            run("officecli", "close", args[1], check=False)
        proc = run("officecli", *args, check=False)
    if check and proc.returncode != 0:
        sys.exit("STOP: officecli %s failed (exit %d)\n%s"
                 % (" ".join(args[:2]), proc.returncode,
                    (proc.stderr or proc.stdout)[:2000]))
    return proc


def script(name: str) -> Path | None:
    """A sibling script, or None with the reason said out loud."""
    path = HERE / name
    if path.is_file():
        return path
    say("FAIL cannot find %s beside this script, so its step did not run", name)
    failures.append(name)
    return None


def style_distribution(stats: str) -> dict[str, int]:
    """The `Style Distribution` block of `officecli view … stats`, as a dict."""
    out: dict[str, int] = {}
    inside = False
    for line in stats.splitlines():
        if line.startswith("Style Distribution"):
            inside = True
            continue
        if inside:
            if line.startswith("Font Usage") or (line.strip() and not line.startswith("  ")):
                break
            hit = re.match(r"^  (.+):\s+(\d+)\s*$", line)
            if hit:
                out[hit.group(1)] = int(hit.group(2))
    return out


def step_preflight(tpl: Path, ev: Path) -> bool:
    """Reject OOXML shapes known to make officecli's first read indeterminate.

    Word may open and later normalise these files, but the pipeline cannot measure a template
    whose numeric schema values are non-integral or whose style identities collide.  Detect
    them before the first resident process is started and leave a machine-readable class for
    the compiler, rather than dying halfway through step 1.
    """
    problems = []
    try:
        with zipfile.ZipFile(tpl) as archive:
            xml = {name: archive.read(name).decode("utf-8", "replace")
                   for name in archive.namelist()
                   if name in {"word/document.xml", "word/styles.xml",
                               "word/numbering.xml"}}
    except (OSError, zipfile.BadZipFile, KeyError) as exc:
        problems.append("cannot read the OOXML package: %s" % exc)
        xml = {}

    fractional_size = []
    for name, text in xml.items():
        fractional_size.extend(
            "%s:%s" % (name, value) for value in
            re.findall(r'<w:sz(?:Cs)?\b[^>]*\bw:val="([+-]?[0-9]+\.[0-9]+)"', text))
    if fractional_size:
        problems.append("fractional w:sz/w:szCs values (half-points must be integers): %s"
                        % ", ".join(fractional_size[:6]))

    styles = xml.get("word/styles.xml", "")
    ids = re.findall(r'<w:style\b[^>]*\bw:styleId="([^"]+)"', styles)
    duplicated = sorted(key for key, count in collections.Counter(ids).items() if count > 1)
    if duplicated:
        problems.append("duplicate w:styleId: %s" % ", ".join(duplicated[:12]))

    status = "malformed" if problems else "ok"
    (ev / "preflight.json").write_text(
        json.dumps({"status": status, "problems": problems}, indent=2, ensure_ascii=False),
        encoding="utf-8")
    if problems:
        say("PREFLIGHT MALFORMED -- %s", "; ".join(problems))
        failures.append("preflight-malformed")
        return False
    say("PREFLIGHT OK -- package has integral font sizes and unique styleIds")
    return True


def classify_clusters(ev: Path) -> None:
    """Name the failure mode where almost every real paragraph becomes its own role."""
    rows = []
    for line in (ev / "clusters.tsv").read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 4 and int(fields[3]) > 0:
            rows.append(fields)
    singletons = sum(int(row[1]) == 1 for row in rows)
    ratio = singletons / len(rows) if rows else 0.0
    # The 20-cluster floor keeps small, deliberately varied front matter out; the 85% line
    # separates the repo's difficult-but-usable direct-format fixture (54/70 = 77%) from the
    # measured degenerate Word-resaved template (37/41 = 90%).
    degenerate = len(rows) >= 20 and ratio >= 0.85
    preflight = ev / "preflight.json"
    state = json.loads(preflight.read_text(encoding="utf-8")) if preflight.is_file() else {}
    state["clustering"] = {"real_text_clusters": len(rows), "singletons": singletons,
                           "singleton_ratio": round(ratio, 4),
                           "status": "degenerate" if degenerate else "ok"}
    if degenerate:
        state["status"] = "degenerate-clustering"
        failures.append("preflight-degenerate-clustering")
        say("PREFLIGHT DEGENERATE-CLUSTERING -- %d/%d real-text clusters are singletons "
            "(%.0f%%). A role map would encode paragraph accidents instead of reusable "
            "typography; normalise/re-save the template or choose a different one.",
            singletons, len(rows), ratio * 100)
    else:
        say("PREFLIGHT clustering OK -- %d/%d real-text clusters are singletons (%.0f%%)",
            singletons, len(rows), ratio * 100 if rows else 0)
    preflight.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


# --------------------------------------------------------------------------- 1  SURVEY

def step_survey(tpl: Path, ev: Path) -> str:
    (ev / "declared").mkdir(parents=True, exist_ok=True)

    outline = occ("view", str(tpl), "outline").stdout
    (ev / "outline.txt").write_text(outline, encoding="utf-8")
    stats = occ("view", str(tpl), "stats").stdout
    (ev / "stats.txt").write_text(stats, encoding="utf-8")
    styles = occ("query", str(tpl), "style", "--compact").stdout
    (ev / "styles.tsv").write_text(styles, encoding="utf-8")

    used = sorted(style_distribution(stats))
    (ev / "used-styles.txt").write_text("\n".join(used) + "\n", encoding="utf-8")

    # name -> data path, first definition wins (the awk this replaces used `exit` after the
    # first match, and a template can define the same w:name twice).
    where: dict[str, str] = {}
    for line in styles.splitlines():
        cols = line.split("\t")
        if len(cols) >= 3:
            where.setdefault(cols[2].strip().strip('"'), cols[0].strip())

    wrote = 0
    for name in used:
        path = where.get(name)
        if not path:
            say("WARN the body uses %r but styles.tsv defines no such style -- the contract "
                "will have no `declared` record for it", name)
            continue
        got = occ("get", str(tpl), path, check=False)
        if got.returncode != 0:
            say("WARN officecli get %s failed, so %r has no declared record", path, name)
            continue
        target = ev / "declared" / (name.replace(" ", "_").replace("/", "_") + ".txt")
        target.write_text(got.stdout, encoding="utf-8")
        wrote += 1

    say("SURVEY defines %d style(s), body uses %d, declared/ holds %d",
        len(styles.splitlines()), len(used), wrote)
    if wrote < len(used):
        failures.append("survey: %d of %d used styles have no declared record"
                        % (len(used) - wrote, len(used)))

    head = outline.splitlines()
    say("OUTLINE %s", "\n".join(head[:40]) if head else "(empty)")
    if len(head) > 40:
        say("OUTLINE (%d more line(s) in %s)", len(head) - 40, ev / "outline.txt")
    return stats


# --------------------------------------------------------------------------- 1b VOCAB

def step_vocab(tpl: Path, ev: Path) -> None:
    tool = script("vocabulary.py")
    if not tool:
        return

    # pandoc's own reference-doc is still the widest candidate list, so it is measured here
    # rather than typed -- one input to the audit, not its definition.
    ref = ev / "pandoc-ref.docx"
    got = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                         capture_output=True)
    if got.returncode == 0 and got.stdout:
        ref.write_bytes(got.stdout)
        names = sorted({line.split("\t")[-1].strip().strip('"')
                        for line in occ("query", str(ref), "style",
                                        "--compact").stdout.splitlines() if line.strip()})
        (ev / "pandoc-vocab.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
    else:
        say("WARN pandoc could not supply its reference.docx, so the candidate list is the "
            "template's own styles plus the build's default map")

    cmd = ["python3", str(tool), "--tpl", str(tpl), "--evidence", str(ev)]
    if (ev / "pandoc-vocab.txt").is_file():
        cmd += ["--candidates", str(ev / "pandoc-vocab.txt")]
    default_map = SKILL.parent / "building-docx-from-template" / "references" / \
        "default-style-map.json"
    if default_map.is_file():
        cmd += ["--default-style-map", str(default_map)]
    else:
        say("WARN %s is missing, so the styles the build lands on by default were not "
            "audited", default_map)

    audit = subprocess.run(cmd, capture_output=True, text=True)
    (ev / "vocab-audit.txt").write_text(audit.stdout, encoding="utf-8")
    if audit.returncode != 0:
        say("FAIL vocabulary.py exited %d\n%s", audit.returncode,
            (audit.stderr or audit.stdout).strip()[:1000])
        failures.append("vocab")
        return

    # Step 7 pastes the whole table into the contract verbatim; what has to reach the analyst
    # NOW is which styles are unusable.
    for line in audit.stdout.splitlines():
        if line.startswith(("POISONED", "THEME-UNRESOLVED", "legal font vocabulary")):
            say("VOCAB  %s", line)
    say("VOCAB  full table -> %s (step 7 pastes it into the contract)", ev / "vocab-audit.txt")


# --------------------------------------------------------------------------- 2  VERDICT

def step_verdict(tpl: Path, ev: Path) -> None:
    tool = script("verdict.py")
    if not tool:
        return
    got = subprocess.run(["python3", str(tool), "--tpl", str(tpl), "--evidence", str(ev)],
                         capture_output=True, text=True)
    (ev / "verdict-report.txt").write_text(got.stdout, encoding="utf-8")
    if got.returncode != 0 or not (ev / "verdict.json").is_file():
        say("FAIL verdict.py exited %d\n%s", got.returncode,
            (got.stderr or got.stdout).strip()[:1000])
        failures.append("verdict")
        return
    tail = [ln for ln in got.stdout.splitlines() if ln.strip()]
    say("VERDICT %s", tail[-1].strip() if tail else "(no output)")
    say("VERDICT per-style report -> %s", ev / "verdict-report.txt")

    # The docDefaults fallback, which the contract needs and no other step reads.
    raw = occ("raw", str(tpl), "/styles", check=False).stdout
    # Non-greedy on purpose: `officecli raw` prints the whole part on ONE line, so a greedy
    # `.*` matches from the first opening tag to the last closing tag anywhere in the file.
    # That mistake once swallowed 17 whole <w:style> elements.
    hit = re.search(r"<w:rPrDefault>.*?</w:rPrDefault>", raw)
    if hit:
        (ev / "docdefaults.xml").write_text(hit.group(0), encoding="utf-8")


# --------------------------------------------------------------------------- 3  LENS B

def step_lens_b(tpl: Path, ev: Path, tpl_stats: str) -> None:
    native = run("pandoc", "-f", "docx+styles", "-t", "native", str(tpl), check=False)
    if native.returncode != 0:
        say("FAIL pandoc could not read the template, so lens B did not run\n%s",
            native.stderr.strip()[:1000])
        failures.append("lens-b")
        return
    custom = collections.Counter(re.findall(r'"custom-style"\s*,\s*"([^"]+)"', native.stdout))
    (ev / "custom-styles.txt").write_text(
        "".join("%6d  %s\n" % (n, name) for name, n in custom.most_common()), encoding="utf-8")

    media = tempfile.mkdtemp(prefix="survey-media-")
    rt_md, rt_docx = ev / "roundtrip.md", ev / "rt.docx"
    trip = subprocess.run(["pandoc", "-f", "docx+styles", "-t", "markdown",
                           "--extract-media", media, str(tpl), "-o", str(rt_md)],
                          capture_output=True, text=True)
    if trip.returncode != 0:
        say("FAIL the round trip failed, so step 6 has no template corpus to dry-run "
            "against\n%s", trip.stderr.strip()[:1000])
        failures.append("lens-b")
        return
    back = subprocess.run(["pandoc", "-f", "markdown", "-t", "docx",
                           "--reference-doc", str(tpl), str(rt_md), "-o", str(rt_docx)],
                          capture_output=True, text=True)
    if back.returncode != 0:
        say("FAIL pandoc could not write the round-trip document\n%s",
            back.stderr.strip()[:1000])
        failures.append("lens-b")
        return

    rt_stats = occ("view", str(rt_docx), "stats").stdout
    before, after = style_distribution(tpl_stats), style_distribution(rt_stats)

    # `census.diff` keeps the shape the pasted block gave it -- `diff` of the two Style
    # Distribution sections -- because step 7 pastes this file into the contract verbatim.
    # Changing an evidence file's format would silently change every contract generated
    # after it, which is not a change this refactor is entitled to make.
    def section(stats: str) -> str:
        keep, out = False, []
        for line in stats.splitlines():
            if line.startswith("Style Distribution"):
                keep = True
            elif line.startswith("Font Usage"):
                out.append(line)
                break
            if keep:
                out.append(line)
        return "\n".join(out) + "\n"

    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp) / "tpl.txt", Path(tmp) / "rt.txt"
        a.write_text(section(tpl_stats), encoding="utf-8")
        b.write_text(section(rt_stats), encoding="utf-8")
        (ev / "census.diff").write_text(run("diff", str(a), str(b), check=False).stdout,
                                        encoding="utf-8")

    say("LENSB  custom-style(s) pandoc can see: %s",
        ", ".join("%s×%d" % (k, v) for k, v in custom.most_common()) or "none")
    # A count change on a heading, a toc entry or a custom style is a FAILURE per SKILL.md
    # step 3, and an explanation is not a waiver -- both cold-start runs waved a 2 -> 1
    # custom-style drop through with a caption-wrapping story neither verified. The
    # difference is reported here; judging it is still the analyst's job.
    hard = [name for name in set(before) | set(after)
            if before.get(name, 0) != after.get(name, 0)
            and (name in custom or re.match(r"^(heading|toc)\b", name, re.I))]
    for name in sorted(hard):
        say("LENSB  DIFF %-32s %d -> %d   (SKILL.md step 3: a heading/toc/custom-style count "
            "change is a failure, not a waiver)", name, before.get(name, 0),
            after.get(name, 0))
    if not hard:
        say("LENSB  no heading/toc/custom-style count changed; the rest of %s is pandoc "
            "renaming body text and dropping empty paragraphs, which lens B always does",
            ev / "census.diff")


# --------------------------------------------------------------------------- 4  ROLES

def _schema_props(*what: str) -> dict[str, tuple[str, str]]:
    """`officecli help docx <element>` -> {property: (type, operations)}."""
    text = occ("help", *what).stdout
    return {m.group(1): (m.group(2), m.group(3)) for m in
            re.finditer(r"(?m)^  ([A-Za-z][A-Za-z0-9.]*)   ([a-z-]+)   \[([a-z/]+)\]", text)}


def _one_record_per_line(rows: str) -> str:
    """Re-join records that a `<w:br/>` split across two physical lines.

    `paragraphs.tsv` is consumed by `cluster.py` and by `compile_map.py`'s `cluster_texts()`,
    both of which do `splitlines()` then `split("\\t")`. A paragraph containing a line break
    puts a REAL newline inside the quoted text column, which makes one logical record into two
    physical lines: the first ends up with 3 fields and fails the `len(fields) < 4` test, the
    second starts with the text remnant so `fields[1]` is a property rather than `[Normal]`.
    Both halves are then `continue`d, and the paragraph vanishes from every cluster.

    Measured 2026-08-17 on `format_template.docx`: the template's own title paragraph
    ("BÀI THU HOẠCH" + a `<w:br/>` + the course line) appeared in `paragraphs.tsv` and in NO
    cluster -- 23 clustered paragraphs against 24 in the file. That paragraph is the front
    matter `references/role-map.md` says must never be left unconsidered, and step 5 could not
    consider it because it was never printed. Silent, and invisible to every gate: the map was
    complete with respect to the clusters it was shown.

    Fixed here rather than in the two readers because the writer is one place and a TSV whose
    records span lines is not a TSV. A continuation is a line that does not open a new record
    (records start with the officecli path, `/body/...`, `/footer[1]/...`) while the record so
    far has an unclosed quote. Both conditions together, so the trailing `total: N of M
    elements` summary -- no leading slash, no open quote -- stays on its own line.
    """
    out: list[str] = []
    for line in rows.splitlines():
        joinable = out and not line.startswith("/") and out[-1].count('"') % 2
        if joinable:
            out[-1] += "\\n" + line      # the break is kept, as an escape a reader can see
        else:
            out.append(line)
    return "\n".join(out) + ("\n" if out else "")


def _fill_from_runs(tpl: Path, fields: list[str], tsv: str) -> tuple[dict[str, int], str]:
    """Fill the paragraph columns officecli leaves blank because the value is on the RUNS.

    `officecli query paragraph` rolls a character property up to the paragraph for only some
    of the properties it will happily report on a run. Measured 2026-08-16 on
    style_format_template.docx (271 paragraphs): `size`, `bold`, `italic` and `color` roll up,
    but `caps` does not -- so the four title paragraphs, whose every run carries `caps=True`,
    reached `paragraphs.tsv` with `caps=` empty. Nothing downstream can recover a measurement
    that was never taken: the cluster did not carry `caps`, so the role style could not
    declare it, so the delivered title came out in mixed case against an ALL-CAPS template,
    and every gate passed because every gate compares the document to the map rather than to
    the template.

    A property is filled from the runs exactly when a PARAGRAPH STYLE can carry it -- both
    sides read out of officecli's own schema, so the set widens when officecli does and no
    name is typed here. That filter is what keeps the record from fragmenting: `lang.latin`
    (207 paragraphs), `bdr` (88) and `noproof` (26) are run properties too, and none of them
    is a role's typography, so none of them is a style property either and all three drop out
    on their own.

    A value is taken only when EVERY run in the paragraph agrees on it. Runs that disagree are
    a mixed paragraph -- one word italic in a sentence that is not -- and that is inline
    formatting the content carries, never the paragraph's role.
    """
    settable = {k.lower() for k, (_, ops) in _schema_props("docx", "style").items()
                if "set" in ops or "add" in ops}
    # `font*` is deliberately not excluded here: the paragraph query already reports the
    # font columns and the compiler already refuses to put one on a role style (invariants 2).
    # Excluding it in a second place would be a rule with two homes.
    wanted = [f for f in fields if f.lower() in settable]
    if not wanted:
        return {}, tsv
    got = occ("query", str(tpl), "run", "--compact", "--fields", ",".join(wanted),
              check=False)
    if got.returncode != 0:
        say("WARN  could not read the runs, so paragraph columns that are only set on the "
            "runs stay empty; a role's `caps`/`underline`/`strike` may be missing")
        return {}, tsv

    # `/body/p[@paraId=X]/r[1]` -> the paragraph is everything left of the last `/r[`.
    agreed: dict[str, dict[str, str | None]] = {}
    for line in got.stdout.splitlines():
        cell = line.split("\t")
        if len(cell) < 4:
            continue
        para = cell[0].rsplit("/r[", 1)[0]
        seen = agreed.setdefault(para, {})
        for item in cell[3:]:
            key, _, value = item.partition("=")
            if key not in seen:
                seen[key] = value
            elif seen[key] != value:
                seen[key] = None        # the runs disagree: inline formatting, not a role

    index = {name: 3 + n for n, name in enumerate(fields)}
    filled: collections.Counter[str] = collections.Counter()
    out: list[str] = []
    for line in tsv.splitlines():
        cell = line.split("\t")
        for key, value in agreed.get(cell[0] if cell else "", {}).items():
            at = index.get(key)
            if at is None or value in (None, "") or at >= len(cell):
                continue
            if cell[at] == key + "=":           # blank on the paragraph, decided on the runs
                cell[at] = key + "=" + value
                filled[key] += 1
        out.append("\t".join(cell))
    return dict(filled), "\n".join(out) + ("\n" if tsv.endswith("\n") else "")


def step_roles(tpl: Path, ev: Path) -> None:
    tool = script("cluster.py")
    if not tool:
        return
    schema = occ("help", "docx", "paragraph").stdout
    # Schema order, de-duplicated in place -- NOT sorted. cluster.py builds each cluster's
    # record from the TSV column order, so sorting the fields rewrites every record string
    # and can renumber two clusters that tie on paragraph count. `pick.json` refers to
    # clusters BY NUMBER, so that renumbering would silently repoint a role.
    fields = list(dict.fromkeys(
        f for f in re.findall(r"(?m)^  ([A-Za-z][A-Za-z0-9.]*)(?=\s{3})", schema)
        if not f.startswith(("effective.", "markRPr.")) and f not in DROP_FIELDS))
    if not fields:
        say("FAIL `officecli help docx paragraph` listed no paragraph properties, so the "
            "cluster feature set could not be measured")
        failures.append("roles")
        return
    got = occ("query", str(tpl), "paragraph", "--compact",
              "--fields", ",".join(fields), check=False)
    if got.returncode != 0:
        say("FAIL officecli could not query the paragraphs\n%s", got.stderr.strip()[:1000])
        failures.append("roles")
        return
    filled, rows = _fill_from_runs(tpl, fields, got.stdout)
    (ev / "paragraphs.tsv").write_text(_one_record_per_line(rows), encoding="utf-8")
    if filled:
        say("ROLLUP %s measured on the runs, not on the paragraph: %s",
            "%d propert(ies)" % len(filled),
            ", ".join("%s=%d para" % (k, n) for k, n in sorted(filled.items())))

    ranked = subprocess.run(["python3", str(tool), "--evidence", str(ev)],
                            capture_output=True, text=True)
    (ev / "clusters.txt").write_text(ranked.stdout, encoding="utf-8")
    if ranked.returncode != 0:
        say("FAIL cluster.py exited %d\n%s", ranked.returncode,
            (ranked.stderr or ranked.stdout).strip()[:1000])
        failures.append("roles")
        return
    say("ROLES  %d field(s) measured from the schema, %d paragraph(s)",
        len(fields), len(got.stdout.splitlines()))
    say("%s", ranked.stdout.rstrip())


# --------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tpl", required=True, type=Path)
    ap.add_argument("--evidence", type=Path,
                    help="default: <template>.evidence, which is where every later step "
                         "looks for it")
    args = ap.parse_args()

    if not args.tpl.is_file():
        sys.exit("STOP: %s does not exist. Pass the real template path to --tpl; there is no "
                 "placeholder to edit and nothing is read from the shell." % args.tpl)

    ev = args.evidence or args.tpl.with_suffix("").with_name(args.tpl.stem + ".evidence")
    ev.mkdir(parents=True, exist_ok=True)
    sys.stderr = _Tee(sys.stderr)

    try:
        say("SURVEY tpl=%s evidence=%s", args.tpl, ev)
        if not step_preflight(args.tpl, ev):
            say("SURVEY INCOMPLETE: %s. Repair or re-save the template in Word, then run "
                "this command again; no measurements were attempted.", "; ".join(failures))
            return 2
        stats = step_survey(args.tpl, ev)
        step_vocab(args.tpl, ev)
        step_verdict(args.tpl, ev)
        step_lens_b(args.tpl, ev, stats)
        step_roles(args.tpl, ev)
        if (ev / "clusters.tsv").is_file():
            classify_clusters(ev)

        if failures:
            say("SURVEY INCOMPLETE: %s. The ledger is missing what those steps write, and "
                "step 7 refuses to generate a contract from an incomplete ledger. Fix the "
                "cause and re-run this command; do not proceed to step 5.",
                "; ".join(failures))
        else:
            say("SURVEY OK steps 1, 1b, 2, 3 and 4 all measured into %s", ev)
            say("NEXT   step 5 is yours and it is the only file you write by hand: name the "
                "clusters above in %s. Read references/role-map.md first -- its three rules "
                "(never a font, never the template's own sample text, Lua patterns not "
                "regex) are enforced by step 6, which REJECTS rather than warns.",
                ev / "pick.json")
            # Measured 2026-08-13: a model wrote `^Nội dung` -- a string copied out of the
            # cluster sample above -- and step 6 rejected it four attempts running. The rule
            # was already in role-map.md and in this skill; what was missing was saying it at
            # the moment the selector gets written, with the reason attached.
            say("       Every cluster sample printed above is the TEMPLATE's own text. A "
                "selector copied from one is REJECTED at step 6 unless a content .md answers "
                "it too, because one corpus cannot tell a landmark from a copied string. "
                "With no content .md in the task, key on structural shape -- block type, "
                "level, index, section, after -- not on words.")
            # Measured twice, on two different models: after the survey they went back to the
            # ledger with awk/grep/officecli to re-derive what is already on screen. The
            # clusters above ARE the measurement -- there is nothing further to look up.
            say("       Everything step 5 needs is above: each cluster's number, its property "
                "record and its sample text. Do not re-derive it with awk, grep or officecli.")
            say("       Then run step 6 (add --content <content.md> if the task has one):")
            say("       python3 %s --tpl %s", HERE / "compile_map.py", args.tpl)
        return 2 if failures else 0
    finally:
        # Leave no resident holding a document: the next command in this skill -- or the next
        # run of this one -- otherwise meets `main pipe busy` through no fault of its own.
        for doc in (args.tpl, ev / "rt.docx", ev / "pandoc-ref.docx"):
            if doc.is_file():
                run("officecli", "close", str(doc), check=False)
        (ev / "survey.log").write_text("".join(getattr(sys.stderr, "buf", [])),
                                       encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
