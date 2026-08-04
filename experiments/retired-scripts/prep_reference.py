#!/usr/bin/env python3
"""Prepare a pandoc reference-doc from a .docx template.

Why this exists
---------------
pandoc's docx writer only ever emits style names from its OWN fixed vocabulary.
Any name the reference-doc does not define is silently replaced by pandoc's
Calibri default, and any style whose `basedOn` target is missing becomes a
dangling reference that Word resolves to nothing.

That list is not a constant to be maintained by hand. It is measured, from two
sources unioned: `pandoc --print-default-data-file reference.docx` (49 styles
pandoc ships) and a probe conversion that exercises every markdown construct
(which surfaces `SourceCode`, `FigureTable` and ~32 highlighting styles pandoc
INJECTS at write time and does not ship). This script copies every style the
template lacks, verbatim, so `basedOn` / `linked` / `uiPriority` chains stay
intact, then audits the font on every one the template already had -- paragraph
and character alike, because a character style cannot inherit from `Normal`.

Usage:
    prep_reference.py <reference.docx> [--roles <template.map.json>] [--report]

Mutates <reference.docx> in place. Prints a one-line summary, or a full report
with --report.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

# The style vocabulary is read off pandoc's own AST type system, not guessed from
# markdown syntax: ast_probe.lua emits one of every Block and Inline constructor
# (and self-reports any constructor it fails to cover). A markdown probe cannot
# reach Header levels 7-9 at all -- `######` stops at 6 -- so it only found those
# by luck, because they happen to be in the shipped reference.docx.
AST_PROBE = Path(__file__).with_name("ast_probe.lua")

STYLE_RE = re.compile(
    r'<w:style\b[^>]*w:type="(?P<type>[^"]+)"[^>]*w:styleId="(?P<id>[^"]+)"[^>]*>'
    r'(?P<body>.*?)</w:style>|'
    r'<w:style\b[^>]*w:styleId="(?P<id2>[^"]+)"[^>]*w:type="(?P<type2>[^"]+)"[^>]*>'
    r'(?P<body2>.*?)</w:style>',
    re.S,
)


def parse_styles(xml: str) -> dict[str, dict]:
    """Map styleId -> {type, name, basedOn, xml} for every <w:style> in styles.xml."""
    out: dict[str, dict] = {}
    for m in STYLE_RE.finditer(xml):
        sid = m.group("id") or m.group("id2")
        typ = m.group("type") or m.group("type2")
        body = m.group("body") if m.group("body") is not None else m.group("body2")
        name = re.search(r'<w:name w:val="([^"]*)"', body or "")
        based = re.search(r'<w:basedOn w:val="([^"]*)"', body or "")
        out[sid] = {
            "type": typ,
            "name": name.group(1) if name else sid,
            "basedOn": based.group(1) if based else None,
            "xml": m.group(0),
        }
    return out


def pandoc_style_universe() -> dict[str, dict]:
    """Every style name the installed pandoc can put in a .docx.

    Two sources, unioned, both measured:
      1. `--print-default-data-file reference.docx` -- the styles pandoc ships.
      2. A probe conversion of PROBE_MD -- the styles pandoc *injects* at write
         time, which the shipped file does not contain.
    """
    with tempfile.TemporaryDirectory() as td:
        ref = Path(td) / "reference.docx"
        subprocess.run(
            ["pandoc", "-o", str(ref), "--print-default-data-file", "reference.docx"],
            check=True, capture_output=True,
        )
        universe = parse_styles(zipfile.ZipFile(ref).read("word/styles.xml").decode("utf-8"))

        md, probe = Path(td) / "empty.md", Path(td) / "probe.docx"
        md.write_text("", encoding="utf-8")
        r = subprocess.run(
            ["pandoc", "-f", "markdown", "-t", "docx",
             "--lua-filter", str(AST_PROBE), str(md), "-o", str(probe)],
            capture_output=True,
        )
        for line in r.stderr.decode("utf-8", "replace").splitlines():
            if line.startswith("PROBE-UNCOVERED"):
                print(f"  WARN {line}")
        if r.returncode == 0:
            z = zipfile.ZipFile(probe)
            for sid, st in parse_styles(
                z.read("word/styles.xml").decode("utf-8")
            ).items():
                universe.setdefault(sid, st)

            # pandoc also REFERENCES styles it never defines -- `FigureTable`
            # on a captioned figure is the measured case. Those are invisible in
            # styles.xml, so read them off document.xml and stub them, or the
            # output carries a reference Word resolves to nothing.
            doc = z.read("word/document.xml").decode("utf-8")
            for tag, typ, based in (("pStyle", "paragraph", "Normal"),
                                    ("rStyle", "character", "DefaultParagraphFont"),
                                    ("tblStyle", "table", "TableNormal")):
                for sid in set(re.findall(rf'<w:{tag} w:val="([^"]+)"', doc)):
                    if sid in universe:
                        continue
                    universe[sid] = {
                        "type": typ, "name": sid, "basedOn": based,
                        "xml": (f'<w:style xmlns:w="{W}" w:type="{typ}" w:styleId="{sid}">'
                                f'<w:name w:val="{sid}"/>'
                                f'<w:basedOn w:val="{based}"/></w:style>'),
                    }
        return universe


def base_font(styles: dict[str, dict], xml: str) -> str:
    """Template's body font: Normal's rFonts, else docDefaults (font-silent template)."""
    normal = styles.get("Normal", {}).get("xml", "")
    m = re.search(r'<w:rFonts[^>]*w:ascii="([^"]+)"', normal)
    if m:
        return m.group(1)
    d = re.search(r"<w:rPrDefault>.*?</w:rPrDefault>", xml, re.S)
    if d:
        m = re.search(r'w:ascii="([^"]+)"', d.group(0))
        if m:
            return m.group(1)
    return ""


def table_border_xml(doc_xml: str, styles: dict[str, dict]) -> str | None:
    """Find borders for the synthesized `Table` style.

    pandoc hard-codes the table style NAME `Table` (jgm/pandoc#3546, #7549).
    Three places a template can hold its table look, in priority order:
      1. <w:tblBorders> on a table STYLE   -- clone it,
      2. <w:tcBorders> on the first table INSTANCE -- promote it to tblBorders,
      3. neither -- caller falls back to pandoc's own `Table` definition.
    Case 2 is the common one and was the cause of borderless output.
    """
    for sid, st in styles.items():
        if st["type"] == "table":
            b = re.search(r"<w:tblBorders>.*?</w:tblBorders>", st["xml"], re.S)
            if b:
                return b.group(0)
    tbl = re.search(r"<w:tbl>.*?</w:tbl>", doc_xml, re.S)
    if not tbl:
        return None
    tc = re.search(r"<w:tcBorders>.*?</w:tcBorders>", tbl.group(0), re.S)
    if not tc:
        return None
    inner = tc.group(0)[len("<w:tcBorders>"):-len("</w:tcBorders>")]
    keep = []
    for edge in ("top", "bottom", "left", "right"):
        e = re.search(rf"<w:{edge}\b[^>]*/>", inner)
        if e and 'w:val="nil"' not in e.group(0):
            keep.append(e.group(0))
    if not keep:
        return None
    # A cell's top/bottom rule read as a table rule also needs insideH, or only
    # the outer edges of the table get a line.
    inside = re.search(r'<w:top\b[^>]*/>', "".join(keep))
    if inside:
        keep.append(inside.group(0).replace("<w:top", "<w:insideH"))
    return "<w:tblBorders>" + "".join(keep) + "</w:tblBorders>"


def officecli(*args: str) -> int:
    return subprocess.run(["officecli", *args], capture_output=True, text=True).returncode


class Batch:
    """Queue officecli ops and flush them through `officecli batch`.

    PREP issues ~160 style operations. One process per operation costs about
    three minutes on this laptop; the same ops through `batch` take seconds.
    `batch` is ATOMIC -- one bad op rolls the whole array back -- so a failed
    flush falls back to replaying the ops one at a time, where individual
    failures are tolerated exactly as before.
    """

    def __init__(self, ref: str) -> None:
        self.ref, self.ops, self.solo = ref, [], []

    def raw_append(self, xml: str) -> None:
        self.ops.append({"command": "raw-set", "part": "/styles",
                         "xpath": "//w:styles", "action": "append", "xml": xml})
        self.solo.append(["raw-set", self.ref, "/styles", "--xpath", "//w:styles",
                          "--action", "append", "--xml", xml])

    def add_style(self, sid: str, name: str, typ: str, based: str) -> None:
        props = {"id": sid, "name": name, "type": typ, "basedOn": based}
        self.ops.append({"command": "add", "parent": "/styles", "type": "style", "props": props})
        self.solo.append(["add", self.ref, "/styles", "--type", "style"]
                         + [a for k, v in props.items() for a in ("--prop", f"{k}={v}")])

    def set_style(self, sid: str, props: dict) -> None:
        self.ops.append({"command": "set", "path": f"/styles/{sid}", "props": props})
        self.solo.append(["set", self.ref, f"/styles/{sid}"]
                         + [a for k, v in props.items() for a in ("--prop", f"{k}={v}")])

    def flush(self) -> int:
        """Returns how many ops landed."""
        if not self.ops:
            return 0
        import json as _json
        n = len(self.ops)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            _json.dump(self.ops, fh)
            path = fh.name
        rc = officecli("batch", self.ref, "--input", path)
        Path(path).unlink(missing_ok=True)
        if rc != 0:
            n = sum(1 for cmd in self.solo if officecli(*cmd) == 0)
        self.ops, self.solo = [], []
        return n


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ref = sys.argv[1]
    report = "--report" in sys.argv
    role_map = None
    if "--roles" in sys.argv:
        role_map = sys.argv[sys.argv.index("--roles") + 1]

    styles_xml = subprocess.run(
        ["officecli", "raw", ref, "/styles"], capture_output=True, text=True
    ).stdout
    doc_xml = subprocess.run(
        ["officecli", "raw", ref, "/document"], capture_output=True, text=True
    ).stdout

    have = parse_styles(styles_xml)
    want = pandoc_style_universe()
    font = base_font(have, styles_xml)
    template_fonts = set(re.findall(r'w:ascii="([^"]+)"', styles_xml)) | {font}

    added, audited, skipped = [], [], []
    batch = Batch(ref)
    # Only styles the TEMPLATE already carried may be font-audited. Aliases this
    # pass creates must stay empty: an alias that carries a font stops being an
    # alias, and the provenance gate can no longer tell "the template decided
    # this" from "PREP decided this".
    original = set(have)

    # Add in dependency order so no basedOn is ever dangling at insert time.
    def depth(sid: str) -> int:
        n, seen = 0, set()
        cur = want[sid].get("basedOn")
        while cur and cur in want and cur not in seen:
            seen.add(cur)
            n += 1
            cur = want[cur].get("basedOn")
        return n

    for sid in sorted(want, key=depth):
        if sid in have or sid == "Normal":
            continue
        st = want[sid]
        # ALIAS, DO NOT COPY. A copied definition drags pandoc's own typography
        # into the template -- measured: Title `jc=center`, AbstractTitle bold+
        # centred, Heading4/6/8 italic, BlockText a 480-twip indent, all of which
        # survive any property-stripping list you care to write. A style that
        # carries nothing but a name and a parent has nothing to impose: every
        # value resolves through the template's own chain.
        xml = (f'<w:style xmlns:w="{W}" w:type="{st["type"]}" w:styleId="{sid}">'
               f'<w:name w:val="{st["name"]}"/>'
               f'<w:basedOn w:val="{st["basedOn"] or "Normal"}"/></w:style>')
        # heading 3-9 are absent from most templates. Chaining them onto the
        # deepest heading the template DOES define inherits its real heading
        # look (font, weight, spacing) instead of pandoc's.
        m = re.fullmatch(r"Heading([3-9])", sid)
        if m:
            parent = next(
                (f"Heading{n}" for n in range(int(m.group(1)) - 1, 0, -1) if f"Heading{n}" in have),
                "Normal",
            )
            xml = re.sub(r'<w:basedOn w:val="[^"]*"/>', f'<w:basedOn w:val="{parent}"/>', xml)
        # Repoint a parent neither the template nor this pass will provide.
        else:
            parent = st["basedOn"]
            if not parent or (parent not in have and parent not in want):
                parent = {"character": "DefaultParagraphFont",
                          "table": "TableNormal"}.get(st["type"], "Normal")
                if parent not in have and parent not in want:
                    parent = None
            xml = (re.sub(r'<w:basedOn w:val="[^"]*"/>',
                          f'<w:basedOn w:val="{parent}"/>', xml)
                   if parent else re.sub(r'<w:basedOn w:val="[^"]*"/>', '', xml))
        batch.raw_append(xml)
        added.append(sid)
        have[sid] = st

    # Role styles declared by the contract (template.map.json). These are the
    # names the role filter will reach for with custom-style; they must exist
    # before pandoc runs or the div silently falls back to Normal.
    roles_added = 0
    if role_map:
        import json
        spec = json.loads(open(role_map, encoding="utf-8").read())
        for st in spec.get("styles", []):
            sid = st["id"]
            if sid not in have:
                batch.add_style(sid, st.get("name", sid), "paragraph",
                                st.get("basedOn", "Normal"))
            props = {}
            for key, prop in (("size", "size"), ("align", "align"),
                              ("spaceBefore", "spaceBefore"), ("spaceAfter", "spaceAfter"),
                              ("indent", "ind.left")):
                if st.get(key):
                    props[prop] = st[key]
            for flag in ("bold", "italic"):
                if st.get(flag):
                    props[flag] = "true"
            # No font here either. A role style declares the geometry the
            # template measured (size / weight / alignment) and inherits the
            # font from `Normal`, so it never becomes a font source of its own
            # and the provenance gate stays free of exceptions.
            if props:
                batch.set_style(sid, props)
            have[sid] = {"type": "paragraph", "name": st.get("name", sid),
                         "basedOn": st.get("basedOn", "Normal"), "xml": ""}
            roles_added += 1

    # Audit the font on EVERY style pandoc can emit that the template already had
    # -- paragraph and CHARACTER alike. A character style cannot inherit from
    # `Normal` (it hangs off DefaultParagraphFont), so a poisoned pre-existing
    # `BodyTextChar` with rFonts eastAsia="Calibri" from a legacy .doc propagates
    # to `VerbatimChar` and turns every code run Calibri. Measured on
    # test_format_template.docx; a hand-written list of paragraph styles missed it.
    #
    # A style whose ascii font is one the template genuinely uses elsewhere is a
    # deliberate choice (Arial headings on a Times body) and is left alone.
    if font:
        for sid in sorted(set(want) & original - {"Normal"}):
            declared = re.search(r'w:ascii="([^"]+)"', have[sid].get("xml", "") or "")
            if declared and declared.group(1) in template_fonts and declared.group(1) != font:
                props = {"font.ea": font, "font.cs": font}
            else:
                props = {"font.ascii": font, "font.hAnsi": font,
                         "font.ea": font, "font.cs": font}
            batch.set_style(sid, props)
            audited.append(sid)

    landed = batch.flush()
    if landed < len(added) + len(audited) + roles_added:
        skipped.append(f"{len(added) + len(audited) + roles_added - landed} op(s)")

    # Table style: template borders win; otherwise pandoc's own Table survives
    # from the copy above, so the reference is never dangling.
    borders = table_border_xml(doc_xml, have)
    table_note = "pandoc default Table style"
    if borders:
        officecli("remove", ref, "/styles/Table")
        officecli(
            "raw-set", ref, "/styles", "--xpath", "//w:styles",
            "--action", "append", "--xml",
            f'<w:style xmlns:w="{W}" w:type="table" w:styleId="Table">'
            f'<w:name w:val="Table"/><w:basedOn w:val="TableNormal"/>'
            f"<w:tblPr>{borders}</w:tblPr></w:style>",
        )
        table_note = "cloned from template"

    officecli("save", ref)
    officecli("close", ref)

    print(
        f"PREP base_font={font or '(none)'} added={len(added)} "
        f"audited={len(audited)} roles={roles_added} table={table_note}"
    )
    if report:
        print("  added   :", ", ".join(added) or "-")
        print("  audited :", ", ".join(audited) or "-")
        if skipped:
            print("  FAILED  :", ", ".join(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
