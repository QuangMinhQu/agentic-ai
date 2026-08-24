#!/usr/bin/env python3
"""The delivery gates for a document built by build_docx.py.

Every gate is a command or a count, never a judgement, so two runs on the same file give the
same verdict. Any FAIL means do not deliver; fix the cause, never the gate (invariants 4).

This is a file rather than a block pasted into SKILL.md for the reason invariants 3 gives:
measured three times on 2026-08-10, a model asked to paste a long block retyped it and lost
parts of it silently -- one dropped four checks including every WARN and then reported OK.

    gates.py --tpl template.docx --out out.docx --md content.md [--map m.json]
             [--build-log out.build/build.log] [--no-screenshot]

Exit 0 = GATE PASS, 1 = GATE REJECT, 2 = the gate runner itself could not run.
"""

from __future__ import annotations

import collections
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

FAILURES: list[str] = []
# Counted here rather than left for the reader to count. Measured twice on Haiku 4.5,
# 2026-08-16: one run summarised a 21-line sheet as "15 checks", the next as "23 gates" — both
# while the sheet was on screen. A number nobody printed is a number that gets estimated, and
# an estimated gate count is the part of a delivery report a reader is least able to check.
TALLY: dict[str, int] = {"OK": 0, "WARN": 0, "SKIP": 0, "FAIL": 0}


def cli(*args: str, check: bool = False) -> str:
    proc = subprocess.run(["officecli", *args], capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError("officecli %s failed: %s" % (" ".join(args), proc.stderr[:400]))
    return proc.stdout


def part(docx: Path, name: str) -> str | None:
    try:
        with zipfile.ZipFile(docx) as archive:
            return archive.read(name).decode("utf-8", "replace")
    except (KeyError, OSError, zipfile.BadZipFile):
        return None


def gate(name: str, ok: bool, evidence: str = "") -> bool:
    if ok:
        print("  OK   %s" % name)
        TALLY["OK"] += 1
    else:
        print("  FAIL %s -- %s" % (name, evidence))
        TALLY["FAIL"] += 1
        FAILURES.append(name)
    return ok


def warn(name: str, evidence: str = "") -> None:
    print("  WARN %s%s" % (name, (" -- " + evidence) if evidence else ""))
    TALLY["WARN"] += 1


def skip(name: str, evidence: str = "") -> None:
    """An assertion whose tool returned no determinate result.

    SKIP is not PASS and not FAIL.  Collapsing it to either loses information: a silent
    validator cannot prove validity, but it also supplied no error that the document can fix.
    """
    print("  SKIP %s%s" % (name, (" -- " + evidence) if evidence else ""))
    TALLY["SKIP"] += 1


# --------------------------------------------------------------------------- structure

def gate_schema(out: Path) -> None:
    proc = subprocess.run(["officecli", "validate", str(out)], capture_output=True, text=True)
    text = (proc.stdout + "\n" + proc.stderr).strip()
    if "no errors found" in text.lower():
        gate("schema validate", True)
    elif proc.returncode == 0 and not text:
        skip("schema validate", "validator exited 0 but produced no output; schema validity "
             "is undetermined, so this result is LIMITED rather than a delivery failure")
    else:
        gate("schema validate", False,
             " ".join(text.split())[:300] or
             "validator exited %d and produced no output" % proc.returncode)


def gate_sections(tpl: Path, out: Path) -> None:
    """The reason this pipeline exists.

    pandoc's docx writer collapsed a multi-section template to one section unconditionally,
    and the whole gate set of the day passed anyway (measured 2026-08-10). Nothing else here
    looks at sections, so without this gate the regression that motivated the migration is
    invisible again.
    """
    def signature(path: Path) -> list[tuple[str, ...]]:
        body = part(path, "word/document.xml") or ""
        out_sig = []
        for block in re.findall(r"<w:sectPr\b.*?</w:sectPr>", body, re.S):
            size = re.search(r'<w:pgSz\b([^>]*)/>', block)
            marg = re.search(r'<w:pgMar\b([^>]*)/>', block)
            # rsid attributes are edit-session noise and differ on every save.
            keep = lambda m: tuple(sorted(  # noqa: E731
                a for a in re.findall(r'w:[a-zA-Z]+="[^"]*"', m.group(1) if m else "")
                if not a.startswith("w:rsid")))
            out_sig.append(keep(size) + keep(marg))
        return out_sig

    want, have = signature(tpl), signature(out)
    if not gate("section count matches the template (%d)" % len(want), len(want) == len(have),
                "template has %d section(s), the output has %d -- a lost section takes its "
                "page size, margins, headers and footers with it" % (len(want), len(have))):
        return
    bad = [i for i, (a, b) in enumerate(zip(want, have)) if a != b]
    gate("page geometry matches per section", not bad,
         "section(s) %s differ in pgSz/pgMar" % ", ".join(str(i + 1) for i in bad))


def gate_empty_sections(out: Path) -> None:
    """Sections that received no content, and therefore render as blank pages.

    Keeping every section of the template is an invariant -- a merged section takes its page
    size, margins, headers and footers with it, and pandoc collapsing a multi-section template
    is the defect this whole pipeline was built to stop. But a template can have more sections
    than the content has places to go, and then faithfulness produces something nobody wants.

    Measured 2026-08-17 on a 30-section legal template: the delivered file opened with ~28
    blank pages before any text, and every gate passed.

    The cause is not that template: **the build appends every block to the end of the body, so
    all content lands in the FINAL section and every earlier one is left empty.** Checked
    across the corpus the same day -- `test_format_template` has 2 sections and its first ends
    with 0 characters, the 30-section template leaves 29 empty. This is an architectural limit
    of the writer, not a property of any one file, and it had no name until this gate counted
    it. There is no way to address a section from `pick.json` today.

    A WARN and not a FAIL: the sections themselves are correct -- preserved byte-for-byte, which
    is the invariant this pipeline exists to keep -- and on a single-section template, which is
    most of them, nothing is lost. It matters when the template carries front matter or a form
    library in earlier sections, and then the honest report is that this pair does not fit.
    """
    try:
        root = ET.fromstring(part(out, "word/document.xml") or "")
    except ET.ParseError:
        return
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    body = root.find(W + "body")
    if body is None:
        return
    empty, index, seen_text = 0, 0, False
    for child in body:
        if child.tag == W + "tbl":
            seen_text = True
        elif child.tag == W + "p":
            if "".join(child.itertext()).strip():
                seen_text = True
            if child.find(W + "pPr/" + W + "sectPr") is not None:
                index += 1
                empty += 0 if seen_text else 1
                seen_text = False
    index += 1                                   # the final section, closed by body/sectPr
    empty += 0 if seen_text else 1
    if empty:
        warn("%d of %d section(s) received no content and will render as blank page(s). The "
             "build appends every block to the END of the body, so all content lands in the "
             "final section -- there is no way to place a block in an earlier one. The "
             "sections themselves are preserved correctly; if this template carries front "
             "matter or a form library in those %d, it does not fit this content."
             % (empty, index, empty))


def gate_opc(out: Path) -> None:
    """Parts declared but absent, or present but undeclared.

    Both directions matter: the build drops parts (customXml) and adds them (media), and a
    package that disagrees with its own content types opens in Word as a repair prompt while
    `validate` still reports no errors.
    """
    types = part(out, "[Content_Types].xml") or ""
    try:
        with zipfile.ZipFile(out) as archive:
            names = set(archive.namelist())
    except (OSError, zipfile.BadZipFile):
        gate("OPC content types agree with the package", False, "cannot read the package")
        return
    declared = {p.lstrip("/") for p in re.findall(r'PartName="([^"]+)"', types)}
    extensions = {e.lower() for e in re.findall(r'Extension="([^"]+)"', types)}
    ghost = sorted(p for p in declared if p not in names)
    undeclared = sorted(
        n for n in names
        if not n.endswith("/") and n != "[Content_Types].xml" and n not in declared
        and n.rsplit(".", 1)[-1].lower() not in extensions)
    gate("OPC content types agree with the package",
         not ghost and not undeclared,
         "declared but missing: %s; present but undeclared: %s"
         % (ghost or "none", undeclared or "none"))


def gate_metadata(tpl: Path, out: Path) -> None:
    """No trace of whoever wrote the template.

    Not cosmetic: a delivered manuscript carrying the template author's name in
    `dc:creator` is a real disclosure, and nothing on screen shows it.
    """
    core = part(out, "docProps/core.xml") or ""
    leaked = []
    for field in ("dc:creator", "cp:lastModifiedBy", "dc:title", "cp:lastPrinted"):
        found = re.search(r"<%s[^>]*>([^<]+)</%s>" % (field, field), core)
        if found and found.group(1).strip():
            leaked.append("%s=%s" % (field, found.group(1).strip()[:60]))
    gate("no template metadata reached the output", not leaked, "; ".join(leaked))


def gate_update_fields(out: Path) -> None:
    """Without it the TOC and every PAGE field render as the template's stale numbers."""
    settings = part(out, "word/settings.xml") or ""
    found = re.search(r'<w:updateFields\s+w:val="([^"]*)"', settings)
    gate("updateFields is on (Word refreshes TOC/PAGE on open)",
         bool(found) and found.group(1) in {"true", "1", "on"},
         "settings.xml has %s" % (found.group(0) if found else "no <w:updateFields>"))


# --------------------------------------------------------------------------- styles

def gate_headings(out: Path, log: str) -> None:
    """The document's headings landed on SOME named style, not on the body style.

    This used to require a style literally named `heading N`, on the reasoning that a document
    with none is a wall of body text. That reasoning fails on the templates this pipeline
    exists for. Measured 2026-08-17 on a 3302-paragraph legal template: 3293 of its paragraphs
    are on `Normal` and it uses no heading style anywhere -- its `Heading2`/`Heading3` are
    untouched Word defaults, Times 18pt, against a document set in Arial 10pt. The map did the
    right thing and gave the content nine role styles measured from the template's own
    headings; all 99 Header blocks landed on them, none fell back to body -- and this gate
    FAILED the build for not using a style the template itself never uses. The only way to
    satisfy it was to put every heading on a style with the wrong face.

    So ask what the gate was always for: did a Header block end up looking like body text?
    A built-in `heading N` still answers yes; so does a role style, which is what a
    direct-formatted template requires. The build already reports any block kind that fell
    through -- that WARN is the failure condition, and it names the kind.
    """
    stats = cli("view", str(out), "stats")
    builtin = len(re.findall(r"^\s+heading \d:", stats, re.M))
    claimed = len(re.findall(r"^CLAIM \S+ \d+ Header", log, re.M))
    fell_back = re.findall(r"unrecognised block kind (Header\S*)", log)
    # Check partial failure first. A document with Heading1/Heading2 plus an unmapped Header3
    # is still losing part of its hierarchy; the old `if builtin` branch let that document
    # pass merely because at least one other heading used a built-in style.
    if fell_back:
        gate("headings are on a named style, not body text", False,
             "%s fell back to the body style, so those headings render as ordinary "
             "paragraphs. Give them a role in pick.json, or a `blockStyles` entry if the "
             "template defines a style for them." % ", ".join(sorted(set(fell_back))))
    elif builtin:
        gate("headings are on a named style, not body text", True)
    elif claimed:
        gate("headings are on a named style, not body text", True)
        print("         no built-in `heading N` is used; %d Header block(s) carry role styles "
              "instead, which is what a direct-formatted template needs" % claimed)
    else:
        gate("headings are on a named style, not body text", False,
             "no heading style is used and no role claimed a Header block -- if the content "
             "has headings at all, every one of them is rendering as body text")


def gate_block_kind_coverage(log: str) -> None:
    """Surface non-heading body-style fallbacks on the gate sheet.

    build_docx.py has always named these losses, but only in build.log. A report that quotes
    the gate TALLY could therefore say 0 WARN while code blocks or lists had silently lost
    their intended look. Header fallbacks are handled as FAIL by gate_headings; the remaining
    kinds stay WARN because a body-style list can be a legitimate template convention.
    """
    losses = sorted(set(re.findall(r"unrecognised block kind (\S+)", log))
                    - set(re.findall(r"unrecognised block kind (Header\S*)", log)))
    if losses:
        warn("block kind formatting fallback: %s fell back to the body style; add a role or "
             "blockStyles entry if the distinction matters" % ", ".join(losses))


def gate_double_numbered_headings(out: Path) -> None:
    """A typed outline prefix plus style-borne numPr renders the number twice in Word."""
    text = cli("query", str(out), "paragraph", "--compact", "--fields", "style,numId,numLevel")
    style_num: dict[str, str | None] = {}
    bad = []
    typed = re.compile(r"^\s*(?:\d+[.)]|\d+(?:\.\d+)+[.)]?)\s+\S")
    for line in text.splitlines():
        cell = line.split("\t")
        if len(cell) < 4:
            continue
        here = {k: v for k, _, v in (x.partition("=") for x in cell[3:])}
        sid = here.get("style", "")
        name = cell[1].strip("[]")
        if not (re.match(r"^Heading[1-9]$", sid, re.I)
                or re.match(r"^heading\s+[1-9]$", name, re.I)):
            continue
        if sid not in style_num:
            raw = cli("get", str(out), "/styles/" + sid)
            found = re.search(r"(?:^|\s)numId=(\S+)", raw)
            style_num[sid] = found.group(1) if found else None
        num = here.get("numId") or style_num[sid]
        label = cell[2].strip('"')
        if num not in (None, "", "0") and typed.match(label):
            bad.append("%s numId=%s text=%r" % (sid, num, label[:80]))
    for line in bad[:8]:
        print("         DOUBLE NUMBER %s" % line)
    gate("headings are not numbered twice", not bad,
         "%d heading(s) carry both a typed outline prefix and Word numPr; strip one source "
         "of numbering in the content/map, never ship `1. 1. Heading`" % len(bad))


def gate_dangling(out: Path) -> None:
    """A `w:pStyle` naming a style that does not exist.

    Word resolves the chain to nothing and the paragraph silently renders as body text --
    the exact shape of flattening this project exists to catch. Measured 2026-08-10 on the
    officecli writer: the planner wrote the style NAME where a styleId was required, so
    every role paragraph was dangling while 271 of 271 operations reported success.
    """
    body = part(out, "word/document.xml") or ""
    styles = part(out, "word/styles.xml") or ""
    have = set(re.findall(r'w:styleId="([^"]+)"', styles))
    used = set(re.findall(r'<w:(?:pStyle|rStyle|tblStyle) w:val="([^"]+)"', body))
    # styles.xml refers to styles too, and a break in THAT chain is quieter than a broken
    # `w:pStyle`: the paragraph keeps its style, the style keeps its own properties, and only
    # the inherited half vanishes. Measured 2026-08-17 on a template whose default paragraph
    # style is `Standard` rather than `Normal` -- every role style was created with a
    # hard-coded `basedOn=Normal`, officecli accepted it, and each role silently stopped
    # inheriting the template's face and fell through to docDefaults (Calibri). This gate read
    # only document.xml, so nothing saw it. `next` and `link` dangle less harmfully but cost
    # nothing to include.
    used |= set(re.findall(r'<w:(?:basedOn|next|link) w:val="([^"]+)"', styles))
    missing = sorted(used - have)
    gate("no dangling style references", not missing,
         "%d style(s) referenced but never defined: %s -- a dangling `basedOn` is the quiet "
         "one: the style keeps its own properties and silently loses everything it should "
         "have inherited." % (len(missing), ", ".join(missing)))


def gate_fonts(tpl: Path, out: Path, spec: dict) -> None:
    """Two conditions, both facts rather than thresholds.

    (a) every font in the output occurs in the template's font vocabulary, used or declared;
    (b) every font arrives via a style the template defined, via docDefaults, or via a role
        style the map declares -- never from somewhere the template never sanctioned.

    (a) alone misses the measured bug: Calibri leaked through `eastAsia` while `ascii` was
    clean, so the document looked right in Latin text and wrong everywhere else.
    """
    tpl_styles = cli("raw", str(tpl), "/styles")
    vocabulary = set(re.findall(r'w:(?:ascii|hAnsi|eastAsia|cs)="([^"]+)"', tpl_styles))
    fields = ",".join("effective.font." + slot for slot in ("ascii", "hAnsi", "eastAsia", "cs"))
    vocabulary |= set(re.findall(r"effective\.font\.[a-zA-Z]+=([^\t\n]+)",
                                 cli("query", str(tpl), "run", "--compact", "--fields", fields)))
    sources = {"/styles/" + s for s in re.findall(r'w:styleId="([^"]+)"', tpl_styles)}
    sources |= {"/styles/" + s["id"] for s in spec.get("styles", [])}
    sources.add("/docDefaults")

    detailed = ",".join("effective.font.%s%s" % (slot, suffix)
                        for slot in ("ascii", "hAnsi", "eastAsia", "cs")
                        for suffix in ("", ".src"))
    seen = cli("query", str(out), "run", "--compact", "--fields", detailed)
    bad = []
    for key, value in re.findall(r"(effective\.font\.[a-zA-Z.]+)=([^\t\n]+)", seen):
        value = value.strip()
        if not value:
            continue
        if key.endswith(".src"):
            if value not in sources:
                bad.append("a font arrives via %s, which the template never defined" % value)
        elif value not in vocabulary:
            bad.append("font %r is not in the template's vocabulary" % value)
    gate("font vocabulary and provenance", not bad, "; ".join(sorted(set(bad))[:6]))


# --------------------------------------------------------------------------- content

def gate_placeholders(out: Path) -> None:
    """Fill-me-in markers that reached the delivered document.

    Two halves, and they are not the same kind of check:

    SHAPE -- a moustache `{{…}}`, or an ALL-CAPS token in angle or square brackets (`<TODO>`,
    `<INSERT NAME>`, `[TÊN ĐỀ TÀI]`). Placeholders are written that way in every language,
    so this half names no words. It replaces `<TODO>` alone, which caught the English
    convention and nothing else; measured 2026-08-17 against all three content corpora it
    fires zero times, and against a probe line it catches the Vietnamese form the old pattern
    could not see. Case matters here -- `re.I` would make `[A-Z]` match `<sup>`.

    VOCABULARY -- `lorem ipsum` and a run of four or more x's. These are genuinely words, and
    saying so is better than pretending otherwise: this half is closed, it only catches what
    it lists, and it is kept because the two entries are near-universal filler and the cost of
    a miss is one unreviewed paragraph. `lorem` alone was too eager -- it is a real Latin word
    -- so the pair is required.
    """
    text = cli("view", str(out), "text")
    shape = re.findall(r"\{\{[^}]+\}\}|<[A-Z][A-Z0-9 _/-]{2,}>|\[[A-Z][A-Z0-9 _/-]{2,}\]", text)
    filler = re.findall(r"\blorem ipsum\b|x{4,}", text, re.I)
    hits = shape + filler
    gate("no placeholder tokens", not hits,
         "%d hit(s): %s" % (len(hits), ", ".join(sorted(set(hits))[:6])))


def gate_latex(out: Path, log: str) -> None:
    """Literal LaTeX in the body text.

    The writer emits real OMML (`add --type equation`), so literal TeX in the text is a LEAK
    by default -- a formula that failed to parse and fell back to characters. The one case
    where it is expected is `--allow-math-loss`, which degrades every formula to literal text
    ON PURPOSE; failing that would be failing a documented choice. So: expected when the build
    said it was dropping maths, a FAIL when it did not.

    The logic below was already right when the docstring above it was wrong -- until
    2026-08-17 it opened "This pipeline cannot write OMML", six days after the writer started
    doing exactly that. The predicate never depended on the claim, which is why the desync was
    invisible.
    """
    text = cli("view", str(out), "text")
    # Any backslash-command, plus surviving `$`/`$$` delimiters -- not a list of command names.
    #
    # The list this replaces held 18 names and was missing at least 12 that the very corpus it
    # was written against uses: `\Delta \Omega \begin \cup \ell \end \geq \hat \int \log \phi
    # \quad`. On the raw markdown it matched 48 tokens where the structural rule matches 103.
    # A leak is "a TeX control sequence reached the text", which is a shape, not a vocabulary.
    #
    # The line here used to end "and on all four correctly-built documents both match ZERO, so
    # the widening costs no false positive". Re-measured 2026-08-17 across the three fixtures:
    # `no_style` matches TWO, both `\tag` from `\tag{1}` / `\tag{2}`, and the name list misses
    # them. That is not a false positive -- the macro really does reach the body as four
    # characters, because officecli's parser does not know it and `normalise_tex` strips only
    # TeX that means nothing (see COSMETIC_TEX in build_docx.py). So the widening did not cost
    # a false positive; it bought a true one, and `no_style` is recorded as GATE REJECT in
    # `experiments/skill-eval/evals/build-baseline.json` for exactly this reason.
    #
    # Do not narrow this rule to make that build green. The two ways to do it are to add
    # `\tag` to the cosmetic list, which throws equation numbers away silently, and to weaken
    # this gate, which is how a gate stops being one.
    tokens = re.findall(r"\\[A-Za-z]{2,}|\$\$|(?<!\w)\$[^$\n]{1,80}\$(?!\w)", text)
    declared = re.search(r"WARN (\d+) math node\(s\) written as literal text", log)
    if declared:
        warn("%d literal LaTeX token(s) in the body -- expected: the build reported %s math "
             "node(s) written as text. Say so in the report, and never call the document "
             "maths-complete" % (len(tokens), declared.group(1)))
        return
    gate("no literal LaTeX leaked into the text", not tokens,
         "%d token(s): %s" % (len(tokens), ", ".join(sorted(set(tokens))[:6])))


def gate_images(tpl: Path, out: Path, log: str) -> None:
    """Every image the build said it embedded is really in the package.

    Measured 2026-08-10: pandoc 3.x wraps images in a Figure block, the planner had no
    branch for it, and six images vanished with nothing printed -- the media folder was
    simply empty and every other gate passed.

    Counting media parts is the wrong measure, twice over: the build strips the template's
    body, so the template's own figures SHOULD disappear, and a part can survive with
    nothing pointing at it. Measured 2026-08-10 on the Springer template -- 13 media parts
    in, 1 out, and that one had zero `r:embed` referring to it. So check the two things that
    actually matter: no reference dangles, and every image the build announced is in the body.
    """
    announced = len(re.findall(r"^IMAGE ", log, re.M))
    body = part(out, "word/document.xml") or ""
    rels_xml = part(out, "word/_rels/document.xml.rels") or ""
    targets = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels_xml))
    try:
        with zipfile.ZipFile(out) as archive:
            names = set(archive.namelist())
    except (OSError, zipfile.BadZipFile):
        names = set()

    embeds = re.findall(r'r:(?:embed|link)="([^"]+)"', body)
    dangling = []
    for rid in embeds:
        target = targets.get(rid)
        if target is None:
            dangling.append("%s has no relationship" % rid)
        elif not target.startswith(("http:", "https:")) \
                and ("word/" + target.lstrip("/")) not in names:
            dangling.append("%s -> %s, which is not in the package" % (rid, target))
    gate("every image reference resolves to a part that exists", not dangling,
         "; ".join(dangling[:5]))
    gate("every image the build embedded is in the body (%d)" % announced,
         len(embeds) == announced,
         "the build reported %d image(s) and the body holds %d drawing reference(s)"
         % (announced, len(embeds)))

    referenced = set()
    for name in names:
        if name.endswith(".rels"):
            folder = name.rsplit("_rels/", 1)[0]
            for target in re.findall(r'Target="([^"]+)"', part(out, name) or ""):
                referenced.add(os.path.normpath(folder + target).replace(os.sep, "/"))
    orphans = sorted(n for n in names if n.startswith("word/media/") and n not in referenced)
    if orphans:
        warn("%d media part(s) survive with nothing referencing them: %s. Dead weight "
             "inherited from the template, not a delivery failure."
             % (len(orphans), ", ".join(orphans[:4])))


def _count_ooxml_on(xml: str, local_name: str) -> int:
    """Count enabled OOXML on/off elements; `<w:x w:val="0"/>` is explicitly OFF.

    Presence-only regexes misread all six legal false spellings (`0`, `false`, `off`, ...)
    as true.  Word writes `w:val="0"` routinely, so boolean gates must parse the value.
    """
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return 0
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    false = {"0", "false", "off", "no"}
    return sum(1 for node in root.iter(W + local_name)
               if str(node.get(W + "val", "true")).strip().lower() not in false)


def gate_inline(out: Path, log: str) -> None:
    """Run-level formatting the build planned is in the delivered file.

    Every other gate here works on paragraphs and styles, and inline formatting slipped
    between them. Measured 2026-08-10 by finally reading the contact sheet: pandoc parses
    `<sup>1</sup>` into RawInline siblings rather than a Superscript node, the writer
    dropped them, and 13 superscript affiliation markers rendered as inline digits --
    `Nguyen Thi Lan1` -- with GATE otherwise clean. A count the build already knows,
    compared against the file, closes the whole class rather than that one tag.
    """
    found = re.search(r"^INLINE (.+)$", log, re.M)
    if not found:
        return                      # nothing inline was planned; nothing to assert
    body = part(out, "word/document.xml") or ""
    # property=value:count -> the OOXML element that carries it
    probes = {"vertAlign=superscript": r'<w:vertAlign w:val="superscript"',
              "vertAlign=subscript": r'<w:vertAlign w:val="subscript"',
              "bold=true": ("bool", "b"),
              "italic=true": ("bool", "i"),
              "strike=true": ("bool", "strike"),
              "underline=single": r'<w:u w:val="single"'}
    problems = []
    for item in found.group(1).split():
        key, _, count = item.rpartition(":")
        if key not in probes or not count.isdigit():
            continue
        probe = probes[key]
        seen = (_count_ooxml_on(body, probe[1]) if isinstance(probe, tuple)
                else len(re.findall(probe, body)))
        if seen < int(count):
            problems.append("%s: planned %s, found %d" % (key, count, seen))
    gate("inline formatting reached the document", not problems, "; ".join(problems))


def gate_roles(log: str, spec: dict) -> None:
    """Every required role matched at least one block.

    A role that matched nothing is a stale map: the content reverts to body formatting and
    no other gate can see it. A log with NO `ROLE` line at all is a failure too, not a pass
    -- measured 2026-08-03, an empty log skipped this gate entirely, so a build where the
    roles never ran was indistinguishable from one where every role matched.
    """
    if not spec.get("roles"):
        return
    lines = re.findall(r"^ROLE (\S+) -> .* : (\d+) block\(s\)(.*)$", log, re.M)
    if not lines:
        gate("role map fully matched", False,
             "no ROLE line in the build log -- the roles never ran, or the wrong log was "
             "passed. Re-run the build and capture its stderr.")
        return
    dead = [rid for rid, count, tail in lines if count == "0" and "(optional)" not in tail]
    optional_dead = [rid for rid, count, tail in lines
                     if count == "0" and "(optional)" in tail]
    gate("role map fully matched", not dead,
         "no match for: %s -- return to the analysis skill's step 5 (pick.json) and decide "
         "whether the ROLE list is wrong, or mark the role \"required\": false if this "
         "content type may legitimately lack it. Deleting the style is not the fix."
         % ", ".join(dead))
    if optional_dead:
        warn("optional template fields omitted",
             "%s matched no content and were intentionally not inserted. The DOCX remains "
             "deliverable; name these omissions in the user report."
             % ", ".join(optional_dead))


def gate_first_content(log: str, spec: dict) -> None:
    """When the map has never met real content, THIS build is the first time — so show it.

    The analysis skill can be run with no content corpus at all, and then every selector it
    wrote is `UNVERIFIED` by its own contract: with one corpus, a selector that keys on the
    template's structure and one that keys on the template's accidents answer identically.
    The compiler says so. Nothing then acts on it — the map travels to a build that DOES have
    content, and the build consumes it without ever asking the question the analysis could not.

    Measured 2026-08-16, Opus 5 analysing a direct-formatted template with no corpus. It wrote
    `title` as `{"block":"Para","index":1}`. In the template's round-trip the title is a Para,
    because the template keeps it in direct formatting and it was never a heading; in markdown
    content the title arrives as `# …`, a Header. So the role skipped the title and claimed the
    first paragraph — an author line — and the delivered page set
    `TRẦN HOÀNG LONG: 11247401@ST.NEU.EDU.VN` in centred bold ALL CAPS while the real title
    rendered as unstyled body. `TALLY 19 OK, 1 WARN, 0 SKIP, 0 FAIL`.

    This does not judge whether a claim is right; nothing mechanical can. It prints what each
    role claimed, in words, at the one moment the information exists — and FAILs a required
    role that claimed nothing, which is the half that IS mechanical.
    """
    stamp = spec.get("compiled") or {}
    if not spec.get("roles") or stamp.get("verified_against_content") is not False:
        return
    claims: dict[str, list[tuple[str, str, str]]] = {}
    for rid, block, kind, text in re.findall(r"^CLAIM (\S+) (\d+) (\S+) ?(.*)$", log, re.M):
        claims.setdefault(rid, []).append((block, kind, text))
    if not claims and not re.search(r"^ROLE ", log, re.M):
        return
    print("       this map was compiled with NO content corpus, so every selector in it was "
          "UNVERIFIED until now. What each role claimed here:")
    silent = []
    for role in spec["roles"]:
        rid = role["id"]
        got = claims.get(rid) or []
        if got:
            block, kind, text = got[0]
            print("         %-16s #%-3s %-6s %s%s"
                  % (rid, block, kind, (text or "(empty)")[:58],
                     "  (+%d)" % (len(got) - 1) if len(got) > 1 else ""))
        else:
            print("         %-16s claimed NOTHING%s"
                  % (rid, " (optional)" if role.get("required") is False else ""))
            if role.get("required") is not False:
                silent.append(rid)
    gate("every role in an unverified map claimed something here", not silent,
         "%s claimed nothing on the first real content this map has seen. Read the lines "
         "above: a role claiming the wrong block is not a FAIL and only you can see it."
         % ", ".join(silent))


def gate_map_used(tpl: Path, map_path: Path | None) -> None:
    """A map sitting beside the template that this build did not use.

    Every other map check returns early when there is no map: `gate_roles` stops on an empty
    `spec`, `gate_role_styles` stops on `map_path is None`. So a build that simply omits
    `--map` produces zero role styles, a document that is structurally perfect and
    typographically flattened -- and a clean sheet, because the two gates that would have seen
    it did not run. The absence of a map is therefore checked against the template's own
    neighbourhood rather than trusted. `build_docx.py` now finds the map itself, so this gate
    exists for the standalone path: gates re-run by hand, or a document built elsewhere.
    """
    beside = tpl.with_name(tpl.stem + ".map.json")
    if map_path is not None:
        gate("the build used the template's map", True)
    elif beside.is_file():
        gate("the build used the template's map", False,
             "%s exists but this run had no map: zero role styles were created and the two "
             "gates that check them could not run. Re-run the build with --map %s."
             % (beside, beside))
    else:
        warn("no role map anywhere: `role map fully matched` and `role styles match the map` "
             "did not run, so nothing here has looked at typography. If the analysis said "
             "DIRECT-FORMATTED, that is a missing input, not a green light")


# A map key spelled one way and read back another. `indent` is set as `indent` and reads back
# as `leftIndent`; everything else is symmetric, which is what lets these gates compare a
# declared value against a delivered one without a translation table per property.
_READBACK = {"indent": "leftIndent"}
_LENGTHS = {"size", "leftIndent", "indent", "spaceBefore", "spaceAfter", "hangingIndent",
            "firstLineIndent", "rightIndent", "charSpacing"}
# officecli canonicalises the alignment enum on the way in, so a map saying `justify` reads
# back as `both`. Measured: justify->both, start->left, end->right.
_ALIGN = {"justify": "both", "start": "left", "end": "right"}
_UNITS = {"pt": 1.0, "cm": 72 / 2.54, "mm": 72 / 25.4, "in": 72.0, "twip": .05, "twips": .05}
# A cluster record is `k=v` pairs joined by single spaces, and a value may contain spaces
# (`font.cs=Times New Roman`). Split on the ` key=` boundary, never on whitespace.
_RECORD_ITEM = re.compile(r"(?:^|\s)([A-Za-z][A-Za-z0-9.]*)=")


def _record_items(record: str) -> list[tuple[str, str]]:
    found = list(_RECORD_ITEM.finditer(record))
    return [(m.group(1),
             record[m.end():(found[i + 1].start() if i + 1 < len(found) else len(record))]
             .strip())
            for i, m in enumerate(found)]


def _points(value) -> float | None:
    """Lengths are stored as twips, so a map saying 0.5cm reads back as 14.15pt. Compare the
    measurement, not its spelling."""
    found = re.fullmatch(r"\s*(-?[0-9.]+)\s*([a-z]*)\s*", str(value).lower()) \
        if value is not None else None
    if not found:
        return None
    unit = found.group(2) or "pt"
    return float(found.group(1)) * _UNITS[unit] if unit in _UNITS else None


def _same(want, have, key: str = "") -> bool:
    def boolean(value):
        if isinstance(value, bool):
            return value
        word = str(value).strip().lower()
        if word in {"true", "1", "on", "yes"}:
            return True
        if word in {"false", "0", "off", "no", "none", ""}:
            return False
        return None

    expected_bool = boolean(want)
    if isinstance(want, bool) or str(want).strip().lower() in {
            "true", "false", "1", "0", "on", "off", "yes", "no"}:
        return boolean(have) == expected_bool
    if key in _LENGTHS or (_points(want) is not None and _points(have) is not None):
        a, b = _points(want), _points(have)
        # 0.1pt is two twips: under every rounding artefact, over any real error.
        if a is not None and b is not None:
            return abs(a - b) <= 0.1
    if _ALIGN.get(str(want), str(want)) == _ALIGN.get(str(have), str(have)):
        return True
    return str(want).lower() == str(have).lower()


def _readback_value(got: dict, key: str):
    """Canonical map key -> officecli Style Get value."""
    if key == "font.latin":
        # Style Set accepts the combined slot but Get expands it to the two OOXML slots.
        ascii_font, hansi_font = got.get("font.ascii"), got.get("font.hAnsi")
        return ascii_font if ascii_font and ascii_font == hansi_font else None
    return got.get(_READBACK.get(key, key))


def gate_map_template(tpl: Path, spec: dict, map_path: Path | None) -> None:
    """The map was compiled from THIS template.

    `body_sha` proves the map is unedited and `tool_sha` proves which compiler produced it.
    Neither says which .docx was measured -- and the build finds its map BY NAME, beside the
    template. So editing `template.docx` while keeping the filename left the old map valid by
    every check here: the geometry in it, and therefore every role style the build creates,
    was a specification of a file that no longer existed. Nothing failed; the output was
    quietly formatted to the previous version of the template.

    Added 2026-08-17 with map-compiler v4, which stamps `template_sha`. A map without one is a
    WARN and not a FAIL: it predates the field, and refusing every map compiled before today
    would be failing a document for its age rather than for a defect.
    """
    if map_path is None or not spec:
        return
    stamp = spec.get("compiled") or {}
    want = stamp.get("template_sha")
    if not want:
        warn("the map carries no `template_sha` (compiled by %s, before v4), so nothing here "
             "can prove it was measured from %s. Re-run step 6 to bind them."
             % (stamp.get("tool") or "an unknown compiler", tpl.name))
        return
    have = hashlib.sha256(tpl.read_bytes()).hexdigest()[:16]
    gate("the map was compiled from this template", want == have,
         "the map was compiled from a different file (template_sha %s, %s hashes to %s), so "
         "every geometry in it was measured from a document this is not. Re-run the analysis "
         "skill against the current template." % (want, tpl.name, have))


def gate_role_styles(out: Path, spec: dict, map_path: Path | None) -> None:
    """The delivered styles carry the values the map declares.

    Measured 2026-08-03: with one role style omitted, or given 10pt where the map said
    8.5pt, every other gate passed while 8 runs silently rendered at body size. This is also
    the only check that enforces invariants 2 -- a role style declares geometry, never a font.
    """
    styles = spec.get("styles", [])
    if not styles or map_path is None:
        return
    stamp = spec.get("compiled") or {}
    body = {k: v for k, v in spec.items() if k != "compiled"}
    sha = hashlib.sha256(json.dumps(body, sort_keys=True,
                                    ensure_ascii=False).encode()).hexdigest()[:16]
    # The stamp is checked HERE because this is where a map that skipped the compiler
    # actually arrives. Measured 2026-08-03: 2 of 2 models hand-wrote the map instead of
    # running the compiler, and both carried keys the compiler cannot express.
    if not stamp.get("body_sha"):
        gate("the map was produced by the compiler", False,
             "no `compiled` stamp -- the map was hand-written, or the compiler was skipped. "
             "Re-run the analysis skill's step 6; do not build from this map.")
        return
    if stamp["body_sha"] != sha:
        gate("the map was produced by the compiler", False,
             "edited after compilation (body_sha %s != %s) -- the numbers in it are no "
             "longer the ones that were measured." % (sha, stamp["body_sha"]))
        return
    if not stamp.get("tool_sha"):
        gate("the map was produced by the compiler", False,
             "the stamp carries no `tool_sha`: a hand-transcribed compiler, or one older "
             "than v3. Re-run step 6 with the shipped script.")
        return
    # Look beside this skill FIRST. The two skills are installed as siblings, so that path
    # holds wherever the pair lives and whatever the current working directory is -- the
    # relative path below only resolves when the gates happen to be run from the project
    # root, and when it missed, the gate downgraded a perfectly verifiable stamp to
    # "could not be verified" (measured 2026-08-11, running the gates from a build dir).
    sibling = (Path(__file__).resolve().parents[2]
               / "analyzing-docx-template" / "scripts" / "compile_map.py")
    compiler = next((p for p in (
        os.environ.get("MAP_COMPILER"),
        str(sibling),
        ".claude/skills/analyzing-docx-template/scripts/compile_map.py",
        os.path.expanduser("~/.config/opencode/skills/analyzing-docx-template/scripts/"
                           "compile_map.py")) if p and os.path.exists(p)), None)
    if compiler is None:
        warn("the map is stamped by compiler %s, which is not installed here, so the stamp "
             "could not be verified. Say so in the report." % stamp["tool_sha"])
    elif hashlib.sha256(Path(compiler).read_bytes()).hexdigest()[:16] != stamp["tool_sha"]:
        gate("the map was produced by the compiler", False,
             "stamped by a compiler that is not the installed one (tool_sha %s): it was "
             "transcribed rather than run, or the map predates the current script."
             % stamp["tool_sha"])
        return
    gate("the map was produced by the compiler", True)

    # Read the property vocabulary FROM the map's own stamp, so widening the analysis
    # skill's compiler widens this gate with it and no name is hard-coded in two places.
    # The value comparison itself lives at module level (`_same`), shared with
    # `gate_fidelity`: two gates that both ask "does the delivered style carry this value"
    # must not each keep a copy of what "carry" means.
    keys = {"name": "name", "type": "type", "basedOn": "basedOn"}
    keys.update({k: _READBACK.get(k, k) for k in stamp.get("geom", []) + stamp.get("bool", [])})

    gets = [{"command": "get", "path": "/styles/" + s["id"]} for s in styles]
    proc = subprocess.run(["officecli", "batch", str(out), "--commands", json.dumps(gets),
                           "--json"], capture_output=True, text=True)
    try:
        results = json.loads(proc.stdout)["data"]["results"]
    except (ValueError, KeyError, TypeError):
        gate("role styles match the map", False, "cannot read the styles back from the document")
        return

    problems: list[str] = []
    checked = set()
    for item in results:
        style = styles[item["index"]]
        checked.add(item["index"])
        if not item.get("success"):
            problems.append("MISSING /styles/%s" % style["id"])
            continue
        got = item["output"]["results"][0]["format"]
        # A RESTYLED style is the TEMPLATE's own style, so a font on it is the template
        # author's font and not one this pipeline introduced. invariants 2 forbids putting a
        # typeface on a style the pipeline CREATES; it does not require deleting one the
        # template already had. `style_props` never emits a font either way.
        if not style.get("exists"):
            for key in sorted(k for k in got if k == "font" or k.startswith("font")):
                problems.append("FONT %s carries %s=%s -- invariants 2 forbids a font on a "
                                "role style" % (style["id"], key, got[key]))
        for want_key, got_key in keys.items():
            if want_key not in style:
                continue
            want = style[want_key]
            have = _readback_value(got, want_key)
            if not _same(want, have, got_key):
                problems.append("%s %s declared=%s actual=%s"
                                % (got_key.upper(), style["id"], want, have))
    for index, style in enumerate(styles):
        if index not in checked:
            problems.append("NOT CHECKED /styles/%s -- the readback stopped early" % style["id"])
    for line in problems:
        print("         %s" % line)
    gate("role styles match the map", not problems, "%d mismatch(es), listed above" % len(problems))


def gate_fidelity(out: Path, spec: dict) -> None:
    """The delivered role styles carry what the TEMPLATE was measured to have.

    Every other gate in this file is self-referential. `gate_role_styles` asks whether the
    document matches the map; `the map was produced by the compiler` asks whether the map
    matches the compiler. Nothing asked whether either matches the template -- so a property
    the survey never measured, or the compiler dropped, was invisible from end to end: absent
    from the template's cluster record, absent from the map, absent from the document, and
    three green gates on top of it.

    Measured 2026-08-16 on style_format_template.docx. The template sets its title in ALL CAPS
    (`w:caps` on every run) with `lineSpacing=1.3pt lineRule=atLeast` on every cluster. The
    delivered document had neither: mixed-case title, default leading, visibly looser author
    and affiliation blocks -- and GATE PASS, 18 of 18. Two independent causes, one symptom:
    `officecli query paragraph` does not roll `caps` up from the runs, and the compiler's
    hand-typed vocabulary dropped `lineSpacing` under the belief it was "not expressible on a
    paragraph style", which officecli's own schema contradicts.

    The map's `measured` field is the template's cluster record, verbatim -- so this gate
    needs the measurement, not the template, and stays exact when the template is long gone.
    A property in that record must be carried by the delivered style unless it is WAIVED with
    a reason the map itself declares.
    """
    styles = [s for s in spec.get("styles", []) if s.get("measured")]
    if not styles:
        return
    stamp = spec.get("compiled") or {}
    vocab = set(stamp.get("geom", [])) | set(stamp.get("bool", []))
    alias = stamp.get("cluster_alias") or {}
    waived = stamp.get("waived") or {}
    if not vocab:
        warn("role styles carry what the template was measured to have",
             "this map predates the stamped vocabulary, so the check cannot run; recompile "
             "it with the current compiler to enable it")
        return

    gets = [{"command": "get", "path": "/styles/" + s["id"]} for s in styles]
    proc = subprocess.run(["officecli", "batch", str(out), "--commands", json.dumps(gets),
                           "--json"], capture_output=True, text=True)
    try:
        results = {r["index"]: r for r in json.loads(proc.stdout)["data"]["results"]}
    except (ValueError, KeyError, TypeError):
        gate("role styles carry what the template was measured to have", False,
             "cannot read the styles back from the document")
        return

    lost: list[str] = []
    skipped: list[str] = []
    for index, style in enumerate(styles):
        item = results.get(index)
        got = (item["output"]["results"][0]["format"]
               if item and item.get("success") else {})
        for key, value in _record_items(style["measured"].split(": ", 1)[-1]):
            key = alias.get(key, key)
            if key.startswith("font") and not style.get("exists"):
                skipped.append("%s %s=%s (invariants 2 -- a new role style inherits the "
                               "template font; only restyle[] may retain a measured font)"
                               % (style["id"], key, value))
                continue
            if key not in vocab:
                # Not a defect: officecli will not set it on a paragraph style at all, or it
                # is a font, which invariants 2 forbids here. Named anyway -- a silent
                # omission is the thing this gate exists to end.
                skipped.append("%s %s=%s (%s)" % (style["id"], key, value,
                                                  waived.get(key) or
                                                  "officecli cannot set it on a style"))
                continue
            if key not in style:
                lost.append("%s does not declare %s=%s, which its cluster measured"
                            % (style["id"], key, value))
            elif not _same(style[key], _readback_value(got, key), key):
                lost.append("%s declares %s=%s but the document reads back %s"
                            % (style["id"], key, style[key],
                               _readback_value(got, key)))
    for line in skipped:
        print("         not carried: %s" % line)
    for line in lost:
        print("         %s" % line)
    gate("role styles carry what the template was measured to have", not lost,
         "%d measured propert(y/ies) did not survive into the document" % len(lost))


def gate_shared_styles(tpl: Path, out: Path) -> None:
    """Compare the *effective* shared-style face, with headings as a delivery assertion.

    A named style is only a mechanism.  A template may put its real heading spacing,
    hanging indent and numbering directly on each paragraph while the style supplies only
    size/weight.  The old gate compared size/bold/italic and returned OK for a delivered
    heading that was blue, differently spaced and no longer numbered.  Coalesce paragraph
    direct values -> inheritance-resolved run values -> the style declaration for every
    property the analysis verdict judges.

    Drift on an actual HeadingN style is a FAIL: this is the output-versus-template result the
    gate exists to protect.  Other shared styles remain WARN because content can legitimately
    use a subset of a template's body variants.
    """
    props = (
        "lineRule", "align", "spaceBefore", "spaceAfter", "lineSpacing",
        "contextualSpacing", "indent", "firstLineIndent", "rightIndent",
        "hangingIndent", "keepNext", "keepLines", "pageBreakBefore", "numId",
        "numLevel", "size", "bold", "italic", "color", "font.ascii", "font.hAnsi",
        "font.eastAsia", "font.cs",
    )
    effective_key = {
        "size": "effective.size", "bold": "effective.bold",
        "italic": "effective.italic", "color": "effective.color",
        "font.ascii": "effective.font.ascii", "font.hAnsi": "effective.font.hAnsi",
        "font.eastAsia": "effective.font.eastAsia", "font.cs": "effective.font.cs",
    }
    style_key = {"indent": "leftIndent", "numLevel": "ilvl"}

    def items(text: str) -> dict[str, str]:
        matches = list(re.finditer(r"(?:^|\s)([A-Za-z][A-Za-z0-9.]*)=", text))
        return {m.group(1): text[m.end():(matches[i + 1].start()
                                          if i + 1 < len(matches) else len(text))].strip()
                for i, m in enumerate(matches)}

    def measured(path: Path) -> tuple[dict, str]:
        fields = list(props) + list(effective_key.values()) + ["style"]
        proc = subprocess.run(
            ["officecli", "query", str(path), "paragraph", "--compact", "--fields",
             ",".join(dict.fromkeys(fields))], capture_output=True, text=True)
        if proc.returncode != 0:
            return {}, (proc.stderr or proc.stdout).strip()[:300]

        rows = []
        style_ids = set()
        for line in proc.stdout.splitlines():
            cell = line.split("\t")
            if len(cell) < 4:
                continue
            here = {k: v for k, _, v in (x.partition("=") for x in cell[3:])}
            sid = here.get("style")
            if not sid:
                continue
            style_ids.add(sid)
            rows.append((sid, cell[1].strip("[]"), here))

        fallbacks = {}
        for sid in style_ids:
            raw = subprocess.run(["officecli", "get", str(path), "/styles/" + sid],
                                 capture_output=True, text=True)
            got = items(raw.stdout) if raw.returncode == 0 else {}
            canon = {key: got.get(style_key.get(key, key)) for key in props}
            # Style Get exposes resolved paragraph values for the properties below.
            canon["align"] = canon.get("align") or got.get("effective.alignment")
            for key in ("spaceBefore", "spaceAfter", "lineSpacing"):
                canon[key] = canon.get(key) or got.get("effective." + key)
            fallbacks[sid] = canon

        seen: dict = {}
        names: dict[str, str] = {}
        for sid, name, here in rows:
            names[sid] = name
            for key in props:
                value = (here.get(key) or here.get(effective_key.get(key, ""))
                         or fallbacks.get(sid, {}).get(key) or None)
                seen.setdefault(sid, {}).setdefault(key, []).append(value)
        return {sid: {"name": names.get(sid, sid), "props": values}
                for sid, values in seen.items()}, ""

    template, err_a = measured(tpl)
    output, err_b = measured(out)
    if err_a or err_b:
        skip("heading formatting matches the template",
             "effective-format query could not run: %s" % (err_a or err_b))
        return

    heading_notes, other_notes = [], []
    heading_styles = set()
    for sid in sorted(set(template) & set(output)):
        name = template[sid]["name"]
        if name.lower() in ("normal", ""):
            continue
        is_heading = bool(re.match(r"^Heading[1-9]$", sid, re.I)
                          or re.match(r"^heading\s+[1-9]$", name, re.I))
        if is_heading:
            heading_styles.add(sid)
        for key, values in template[sid]["props"].items():
            common, count = collections.Counter(values).most_common(1)[0]
            if common is None or count * 2 <= len(values):
                continue
            mine = output[sid]["props"].get(key, [])
            got = collections.Counter(mine).most_common(1)[0][0] if mine else None
            defaults = {"lineRule": "auto", "align": "left", "lineSpacing": "1x",
                        "spaceBefore": "0pt", "spaceAfter": "0pt", "indent": "0pt",
                        "firstLineIndent": "0pt", "rightIndent": "0pt",
                        "hangingIndent": "0pt", "contextualSpacing": "False",
                        "keepNext": "False", "keepLines": "False",
                        "pageBreakBefore": "False"}
            got = defaults.get(key) if got is None and key in defaults else got
            if _same(common, got, key):
                continue
            note = "%s (%s): template %s=%s on %d/%d; output %s=%s" % (
                name, sid, key, common, count, len(values), key, got)
            (heading_notes if is_heading else other_notes).append(note)

    for line in heading_notes[:16]:
        print("         HEADING DRIFT %s" % line)
    if heading_styles:
        gate("heading formatting matches the template", not heading_notes,
             "%d effective formatting difference(s), listed above; a named heading style "
             "is not evidence that it looks like the template" % len(heading_notes))
    for line in other_notes[:12]:
        warn("shared style drift -- %s" % line)
    if len(other_notes) > 12:
        warn("shared style drift -- %d more, same shape" % (len(other_notes) - 12))


def gate_provenance(log: str, skill_dir: Path) -> None:
    """The document was built by the shipped script, not by an improvised sequence.

    invariants 3 asks for this in prose; prose does not land (invariants 11). A sha a
    retyped copy cannot reproduce is the enforcing version of the same sentence.
    """
    found = re.search(r"^BUILD tool=build_docx\.py tool_sha=([0-9a-f]+)", log, re.M)
    if not found:
        gate("built by the shipped build script", False,
             "the log carries no `BUILD tool=build_docx.py` line -- the document was built "
             "some other way, so none of the guarantees below it were checked")
        return
    script = skill_dir / "scripts" / "build_docx.py"
    if not script.is_file():
        warn("cannot verify the build tool_sha: %s is not installed here" % script)
        return
    actual = hashlib.sha256(script.read_bytes()).hexdigest()[:16]
    gate("built by the shipped build script", actual == found.group(1),
         "the log says tool_sha=%s, the installed script is %s -- a different version built "
         "this file" % (found.group(1), actual))


# --------------------------------------------------------------------------- visual

def gate_screenshot(out: Path) -> None:
    shot = out.with_suffix("").with_suffix(".contact.png") \
        if out.suffix else out.with_name(out.name + ".contact.png")
    shot = out.with_name(out.stem + ".contact.png")
    proc = subprocess.run(["officecli", "view", str(out), "screenshot", "--grid", "auto",
                           "-o", str(shot)], capture_output=True, text=True)
    if proc.returncode == 0 and shot.is_file() and shot.stat().st_size > 0:
        # Through gate(), not a bare print: this line used to be printed by hand and so was
        # absent from TALLY, which then reported 20 for a 21-line sheet -- the counter added
        # to stop the count being estimated, quietly off by one.
        gate("visual contact sheet -> %s" % shot, True)
        print("       READ THIS IMAGE if you can see images at all. If you cannot, that is "
              "not a build failure: report visual_verification: none and say you did not look.")
    else:
        warn("visual pass unavailable -- report visual_verification: none")


def soft_checks(tpl: Path, out: Path) -> None:
    """WARN only. These can be legitimately true of a correct document."""
    def sizes(path: Path) -> int:
        stats = cli("view", str(path), "stats")
        block = re.search(r"Font Size Usage(.*?)(\n\s*\n|$)", stats, re.S)
        return len(re.findall(r"^\s+[0-9]", block.group(1), re.M)) if block else 0

    a, b = sizes(tpl), sizes(out)
    if a and b < a:
        warn("typography coverage: the template uses %d distinct sizes, the output %d. A "
             "large drop means the front matter needs roles; the output may also legitimately "
             "be more uniform than the template." % (a, b))
    # A paragraph whose ENTIRE text is one bracketed span -- `[Hình 1. …]`, `[Figure 2 …]`,
    # `[Abbildung 3 …]`. Content files write captions that way when there is no image file to
    # embed, and the brackets then print literally.
    #
    # This used to be a word list: `Hình|Hinh|Bảng|Bang|Figure|Table|Fig\.?`. Two languages,
    # closed, and silent on everything else -- the same tier-3 shape this project criticised in
    # the expert skill's 38-entry `ENGLISH_TERMS` table. Measured 2026-08-17 across the three
    # built corpora, the structural rule finds MORE and misses nothing: 7 vs 5 and 10 vs 1,
    # while correctly skipping all 18 reference entries, which open with `[` and then continue
    # (`[1] Singer M., …`) rather than closing at the end of the paragraph. No language is
    # named, so a German or Japanese template is covered by the same line.
    lead = re.compile(r"^\[/[^\]]*\]\]?\s*")          # officecli's `[/body/p[@paraId=X]] `
    whole = re.compile(r"^\[[^\[\]]+\]$")
    # ...minus officecli's own synthetic element markers in the text view, `[Table: 4 rows]`,
    # which are the viewer describing the document rather than anything the document contains.
    synthetic = re.compile(r"^\[[A-Za-z]+: \d+ \w+\]$")
    brackets = [line for line in
                (lead.sub("", raw).strip() for raw in cli("view", str(out), "text").splitlines())
                if whole.match(line) and not synthetic.match(line)]
    if brackets:
        warn("%d bracketed placeholder(s) will print literally, e.g. %r -- a whole paragraph "
             "in brackets is how a content file writes a caption it has no image for"
             % (len(brackets), brackets[0][:60]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tpl", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--md", type=Path)
    parser.add_argument("--map", dest="mapping", type=Path)
    parser.add_argument("--build-log", type=Path)
    parser.add_argument("--no-screenshot", action="store_true")
    args = parser.parse_args()

    if not args.out.is_file():
        print("GATE REJECT: %s does not exist" % args.out)
        return 2
    log_path = args.build_log or args.out.with_suffix("").with_name(
        args.out.stem + ".build") / "build.log"
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
    if not log:
        print("  WARN no build log at %s -- the gates that read it will report that, not "
              "pass silently" % log_path)
    spec = json.loads(args.mapping.read_text(encoding="utf-8")) if args.mapping \
        and args.mapping.is_file() else {}
    skill_dir = Path(__file__).resolve().parent.parent

    print("GATES for %s" % args.out)
    gate_provenance(log, skill_dir)
    gate_schema(args.out)
    gate_sections(args.tpl, args.out)
    gate_opc(args.out)
    gate_empty_sections(args.out)
    gate_metadata(args.tpl, args.out)
    gate_update_fields(args.out)
    gate_headings(args.out, log)
    gate_block_kind_coverage(log)
    gate_double_numbered_headings(args.out)
    gate_dangling(args.out)
    gate_fonts(args.tpl, args.out, spec)
    gate_placeholders(args.out)
    gate_latex(args.out, log)
    gate_images(args.tpl, args.out, log)
    gate_inline(args.out, log)
    gate_map_used(args.tpl, args.mapping)
    gate_map_template(args.tpl, spec, args.mapping)
    gate_roles(log, spec)
    gate_first_content(log, spec)
    gate_role_styles(args.out, spec, args.mapping)
    gate_fidelity(args.out, spec)
    gate_shared_styles(args.tpl, args.out)
    soft_checks(args.tpl, args.out)
    if not args.no_screenshot:
        gate_screenshot(args.out)

    total = sum(TALLY.values())
    print("TALLY %d OK, %d WARN, %d SKIP, %d FAIL -- %d line(s) on this sheet. Quote "
          "these numbers; do not count the sheet by eye."
          % (TALLY["OK"], TALLY["WARN"], TALLY["SKIP"], TALLY["FAIL"], total))
    print("GATE %s" % ("PASS" if not FAILURES else "REJECT"))
    if FAILURES:
        print("failed: %s" % ", ".join(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
