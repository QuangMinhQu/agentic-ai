#!/usr/bin/env python3
"""Build a .docx from Markdown + a template, on the template's OWN OOXML package.

pandoc READS the markdown; officecli WRITES the document. That split is the whole design:
pandoc has the best markdown parser available and officecli is the only writer that leaves
the template's styles.xml, numbering.xml, theme, headers/footers and section properties
exactly as it found them.

Measured 2026-08-10 on a two-section template, replacing the pandoc-writer pipeline:
  sectPr        2 -> 1 (lost)          becomes  2 -> 2
  styles.xml    ~50 alias styles added becomes  canonically identical
  numbering.xml rewritten by pandoc    becomes  canonically identical
  table borders cloned into a fake `Table` style   becomes  the template's own table style
  OMML repair   two mandatory raw-set fixes       becomes  unnecessary

Math is written as real OMML, via `add --type equation`. This reverses the claim this file
carried until 2026-08-16 -- "officecli cannot write OMML from TeX (measured: 6 of 6 display
equations came out as literal LaTeX)". That measurement was of the wrong mechanism: it wrote
the TeX through the *paragraph* path, where it is text by definition, and never tried
`--type equation`. Re-measured 2026-08-16 on the ESEP manuscript: 23 of 24 math nodes parse
into structured `<m:oMath>` (fractions, sums with limits, accents, bold vectors), and the
24th loses only the `\big` sizing hint. The cost of that error was a document whose 24
equations shipped as literal LaTeX behind an `--allow-math-loss` flag nobody needed.

That ESEP run is the historical account and cannot be re-run here -- the manuscript is not in
this repo. **The evidence to cite is the 2026-08-17 measurement over the three repo fixtures**,
which anyone can reproduce with `run_evals.py --stage build`: 64, 24 and 2 nodes to OMML, every
display equation an `<m:oMathPara>`. "6 of 6 came out as literal LaTeX" does not reproduce
through `--type equation` on any corpus this repo has.

`--allow-math-loss` still exists, but it is now the opt-OUT: it asks for the old literal-text
rendering. Nothing refuses a maths-bearing document for HAVING maths.

The one construct with no path through is `\tag{1}`. `normalise_tex` strips only TeX that means
nothing (see COSMETIC_TEX below); an equation number means something, so it reaches the body as
characters and `gate_latex` REJECTs. Deliberate, and there is no flag: the alternative is a
document whose equation numbers vanished without a line of output saying so.

This is a shipped script, not a block to paste. Measured on two cold-start runs: a pasted
block lost a shell function across a tool-call boundary and silently dropped 34 operations,
and a pasted gate block was mangled by backtick escaping. A file cannot be mis-transcribed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Lua pattern -> Python regex. The map's `pattern` is a Lua pattern because the old build
# applied it from a Lua filter; maps in the wild use that syntax, so it stays the contract.
# Anything not translatable is REJECTED by name rather than silently mismatched.
# Lua's character classes, as regex. The NEGATED forms are derived rather than listed: in a
# Lua pattern an upper-case class letter is the complement of the lower-case one, so leaving
# them out rejects a valid pattern. Measured 2026-08-10: the gold map for
# style_format_template selects authors with `:%s*%S+@%S+`, which is ordinary Lua, and the
# first version of this table had no `%S`. The build STOPped -- correctly, since a pattern
# it cannot honour must never silently match nothing -- but the pattern was fine and the
# port was not.
LUA_POSITIVE = {"d": r"\d", "a": "[A-Za-z]", "s": r"\s", "u": "[A-Z]", "l": "[a-z]",
                "w": "[A-Za-z0-9]", "p": r"[^\w\s]", "c": r"[\x00-\x1f]", "x": "[0-9A-Fa-f]",
                "g": r"[^\s\x00-\x1f\x7f]"}
LUA_NEGATED = {
    "D": r"\D", "S": r"\S",
    "A": "[^A-Za-z]", "U": "[^A-Z]", "L": "[^a-z]", "W": "[^A-Za-z0-9]",
    "P": r"[\w\s]", "C": r"[^\x00-\x1f]", "X": "[^0-9A-Fa-f]",
    "G": r"[\s\x00-\x1f\x7f]",
}
LUA_CLASS = {**LUA_POSITIVE, **LUA_NEGATED,
             "%": "%", ".": r"\.", "(": r"\(", ")": r"\)", "[": r"\[", "]": r"\]",
             "+": r"\+", "-": "-", "*": r"\*", "?": r"\?", "^": r"\^", "$": r"\$"}


def lua_to_regex(pattern: str) -> str:
    out, i = [], 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "%":
            if i + 1 >= len(pattern):
                raise ValueError("pattern ends with a bare %%")
            nxt = pattern[i + 1]
            if nxt not in LUA_CLASS:
                raise ValueError("unsupported Lua class %%%s" % nxt)
            out.append(LUA_CLASS[nxt])
            i += 2
            continue
        if ch == "-" and out and out[-1] in {"*", "+", "?", ".", ")", "]"}:
            out.append("?")          # Lua's lazy quantifier
        elif ch == "|":
            raise ValueError("Lua patterns have no alternation; `|` is a literal in Lua "
                             "and would silently never match what you meant")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def nfc(text: str) -> str:
    """Both sides of every text comparison are normalised.

    Measured 2026-08-10: officecli reports NFC while pandoc's markdown is inconsistently
    normalised, so a hand-typed Vietnamese pattern could match nothing at all and the only
    symptom was a role reporting 0 blocks."""
    return unicodedata.normalize("NFC", text)


class _Tee:
    """Everything the build says, kept as well as printed.

    The build used to rely on the operator piping its stderr to a file and then passing that
    path to the gates. Measured 2026-08-11 on nemotron-3-nano-30b-a3b: the agent wrote its
    own wrapper script, teed the log correctly -- and then never ran the gates at all. A
    step the caller has to remember is a step that gets skipped, so the build writes its own
    log and runs its own gates.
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


def run(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(args, capture_output=True, text=True)
    if check and proc.returncode != 0:
        sys.exit("STOP: %s failed (exit %d)\n%s" % (args[0], proc.returncode,
                                                    (proc.stderr or proc.stdout)[:2000]))
    return proc


# --------------------------------------------------------------------------- inlines

# Raw-HTML inline tags this writer honours, and what they toggle. pandoc parses
# `<sup>1</sup>` in markdown into three RawInline/Str siblings, NOT into a Superscript node,
# so a writer that only handles Superscript loses every affiliation marker. Measured
# 2026-08-10 on the Springer front matter: 13 superscript runs in the template, 0 in the
# output, and every structural gate passed -- the numbers rendered inline as "Lan1". The
# pandoc-writer path had `sup_sub.lua` for exactly this; removing that writer removed the
# filter with it, and nothing replaced it until the contact sheet was finally read.
RAW_TOGGLE = {"<sup>": ("vertAlign", "superscript"), "<sub>": ("vertAlign", "subscript"),
              "<b>": ("bold", "true"), "<strong>": ("bold", "true"),
              "<i>": ("italic", "true"), "<em>": ("italic", "true"),
              "<u>": ("underline", "single")}
RAW_IGNORE = {"<br>", "<br/>", "<br />"}
_raw_warned: set[str] = set()

# The monospace face for inline `code`, resolved from the TEMPLATE's own font vocabulary --
# never a name this script chose. None means the template has no monospace face, in which
# case inline code keeps the body font: losing the distinction is a smaller error than
# introducing a typeface the document never had (invariants 1).
MONO: str | None = None
MONO_CANDIDATES = ("Courier New", "Consolas", "Menlo", "Monaco", "DejaVu Sans Mono",
                   "Liberation Mono", "Lucida Console", "Andale Mono", "Source Code Pro")

# True only under --allow-math-loss, where math is deliberately degraded to italic literal
# text. The default is real OMML; see the module docstring for why this used to be inverted.
MATH_AS_TEXT = False

# TeX that officecli's formula parser does not know AND that carries no meaning -- delimiter
# sizing and layout hints. Stripping them changes how a formula looks, never what it says.
# Measured 2026-08-16 on the ESEP manuscript: `\big` was the single command in 24 formulas
# the parser rejected, and it emitted the four characters `\big` into the document as text,
# which the literal-LaTeX gate then REJECTED. Anything NOT on this list is left alone: an
# unknown command that might mean something must reach the gate, not be quietly deleted.
COSMETIC_TEX = re.compile(r"\\(?:[Bb]ig{1,2}[lrm]?|displaystyle|textstyle|limits|nolimits)\b")
_tex_warned: set[str] = set()


def normalise_tex(tex: str) -> str:
    """Drop cosmetic TeX officecli cannot parse, naming each removal once."""
    def drop(m: re.Match) -> str:
        token = m.group(0)
        if token not in _tex_warned:
            _tex_warned.add(token)
            print("MATH dropped %s -- a sizing/layout hint officecli's parser does not know; "
                  "it changes how the formula looks, not what it says." % token,
                  file=sys.stderr)
        return ""
    return COSMETIC_TEX.sub(drop, tex)


def resolve_mono(tpl: Path) -> str | None:
    """The first monospace candidate the template already declares or uses."""
    have = set(re.findall(r'w:(?:ascii|hAnsi|eastAsia|cs)="([^"]+)"',
                          run("officecli", "raw", str(tpl), "/styles", check=False).stdout))
    have |= set(re.findall(r"effective\.font\.[a-zA-Z]+=([^\t\n]+)",
                           run("officecli", "query", str(tpl), "run", "--compact", "--fields",
                               "effective.font.ascii,effective.font.hAnsi",
                               check=False).stdout))
    return next((name for name in MONO_CANDIDATES if name in have), None)


def inline_runs(inlines: list, fmt: dict | None = None) -> list[dict]:
    """Flatten a pandoc inline list into {text, props} runs, merging adjacent plain text."""
    fmt = dict(fmt or {})
    out: list[dict] = []

    def push(text: str, props: dict) -> None:
        if not text:
            return
        # `.get` rather than `[...]`: the list may now end in a math item, which has no props.
        if out and out[-1].get("props") == props:
            out[-1]["text"] += text
        else:
            out.append({"text": text, "props": dict(props)})

    for node in inlines:
        kind = node.get("t")
        if kind == "Str":
            push(node["c"], fmt)
        elif kind in {"Space", "SoftBreak"}:
            push(" ", fmt)
        elif kind == "LineBreak":
            push("\v", fmt)                       # officecli: \v is a line break in a paragraph
        elif kind == "Strong":
            out.extend(inline_runs(node["c"], {**fmt, "bold": "true"}))
        elif kind == "Emph":
            out.extend(inline_runs(node["c"], {**fmt, "italic": "true"}))
        elif kind == "Underline":
            out.extend(inline_runs(node["c"], {**fmt, "underline": "single"}))
        elif kind == "Strikeout":
            out.extend(inline_runs(node["c"], {**fmt, "strike": "true"}))
        elif kind == "Superscript":
            out.extend(inline_runs(node["c"], {**fmt, "vertAlign": "superscript"}))
        elif kind == "Subscript":
            out.extend(inline_runs(node["c"], {**fmt, "vertAlign": "subscript"}))
        elif kind == "Code":
            # `font.latin: "Courier New"` used to be hard-coded here, which introduces a font
            # the template may never have had -- exactly what invariants 1 forbids, and the
            # font-provenance gate caught it on style_format_template (measured 2026-08-11).
            # MONO is resolved once from the template's own vocabulary; when the template has
            # no monospace face, inline code keeps the body font and says so.
            push(node["c"][1], {**fmt, **({"font.latin": MONO} if MONO else {})})
        elif kind in {"Quoted"}:
            out.extend(inline_runs(node["c"][1], fmt))
        elif kind in {"Link", "Span", "Cite"}:
            out.extend(inline_runs(node["c"][1], fmt))
        elif kind == "Math":
            if MATH_AS_TEXT:
                push(node["c"][1], {**fmt, "italic": "true"})
            else:
                # A math item is NOT a run: `Plan.paragraph` turns it into an
                # `add --type equation` op. Measured 2026-08-16: officecli appends each child
                # in op order, so interleaving run/equation/run puts an inline formula in the
                # middle of its sentence rather than at the end of the paragraph.
                out.append({"math": node["c"][1], "display": node["c"][0]["t"] == "DisplayMath"})
        elif kind == "RawInline":
            # `fmt` is mutated rather than recursed into, because an opening tag and its
            # closing tag are SIBLINGS in the inline list, not a parent and its children.
            tag = node["c"][1].strip().lower()
            if tag in RAW_TOGGLE:
                key, value = RAW_TOGGLE[tag]
                fmt[key] = value
            elif tag.startswith("</") and ("<" + tag[2:]) in RAW_TOGGLE:
                fmt.pop(RAW_TOGGLE["<" + tag[2:]][0], None)
            elif tag in RAW_IGNORE:
                push("\v", fmt)
            elif tag not in _raw_warned:
                _raw_warned.add(tag)
                print("WARN raw inline %r dropped: this writer honours %s and nothing else, "
                      "so whatever it was marking up renders as plain text."
                      % (node["c"][1][:40], " ".join(sorted(RAW_TOGGLE))), file=sys.stderr)
        elif kind == "Note":
            continue
        elif "c" in node and isinstance(node["c"], list):
            out.extend(inline_runs([n for n in node["c"] if isinstance(n, dict)], fmt))
    return out


def block_text(block: dict) -> str:
    """Plain text of a block, for pattern matching. Same view the selector author reads."""
    parts: list[str] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            if node.get("t") == "Str":
                parts.append(node["c"])
            elif node.get("t") in {"Space", "SoftBreak", "LineBreak"}:
                parts.append(" ")
            else:
                walk(node.get("c"))
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(block.get("c"))
    return nfc("".join(parts)).strip()


# --------------------------------------------------------------------------- roles

# Every selector key role-map.md documents. An unknown key is a STOP, not a shrug: the two
# keys BELOW that were missing from the first port -- `section` and `after` -- were dropped
# silently, and a role reading `{block: Para, section: "^References"}` degenerated to "every
# paragraph". Measured 2026-08-10 on the Springer template: it claimed 54 blocks including
# the abstract and the whole introduction, exit code 0, every gate green. A selector this
# build cannot honour must stop the build, because there is no output that shows the
# difference between "restricted and matched a lot" and "the restriction was ignored".
KNOWN_MATCH = {"block", "level", "index", "pattern", "section", "after"}


def flatten(blocks: list, start: int = 0) -> list[tuple[int, dict]]:
    """The block sequence the planner walks, in its order, with its indices.

    Must stay in step with `plan_blocks`: a Div contributes no index of its own (it is
    transparent), a HorizontalRule none, everything else one -- and a BlockQuote takes an
    index AND then contributes its children. `Roles.report` asserts the two agree rather
    than trusting this comment.
    """
    out: list[tuple[int, dict]] = []
    index = start
    for block in blocks:
        kind = block.get("t")
        if kind == "Div":
            nested = flatten(block["c"][1], index)
            out.extend(nested)
            index = nested[-1][0] if nested else index
            continue
        if kind == "HorizontalRule":
            continue
        index += 1
        out.append((index, block))
        if kind == "BlockQuote":
            nested = flatten(block["c"], index)
            out.extend(nested)
            index = nested[-1][0] if nested else index
    return out


def section_of(items: list[tuple[int, dict]]) -> dict[int, str | None]:
    """For each block, the text of the header that governs it.

    A header at a level at or above the current owner takes over; a deeper one does not, so
    an H3 inside `## References` leaves the section as References. Straight port of
    `section_of` in apply_roles.lua.
    """
    owner: dict[int, str | None] = {}
    current: str | None = None
    current_level = 99
    for index, block in items:
        if block.get("t") == "Header":
            level = block["c"][0]
            if current is None or level <= current_level:
                current, current_level = block_text(block), level
        owner[index] = current
    return owner


class Roles:
    """Port of apply_roles.lua onto the pandoc JSON AST.

    Role-major, exactly like the Lua: each role scans the whole document in file order and
    claims what no earlier role took. That ordering is not cosmetic -- `after` needs an
    earlier role's LAST claim, which a block-major loop cannot know when it reaches the
    block.

    `index` counts the Nth block among those this role would otherwise match AND that no
    earlier role has already claimed -- not the Nth block of the document. That semantics
    was undocumented and cost a cold-start run a wrong claim on 2026-08-10; it is written
    down here and in role-map.md now.
    """

    def __init__(self, spec: dict):
        self.roles = spec.get("roles", [])
        self.style_by_name = {s["name"]: s for s in spec.get("styles", [])}
        self.claims: dict[str, list[str]] = {r["id"]: [] for r in self.roles}
        self.by_index: dict[int, dict] = {}
        self.seen_by_planner: set[int] = set()
        ids = {r["id"] for r in self.roles}
        for position, role in enumerate(self.roles):
            match = role.get("match") or {}
            unknown = sorted(set(match) - KNOWN_MATCH)
            if unknown:
                sys.exit("STOP: role %r declares selector key(s) %s that this build does not "
                         "implement.\n  -> known keys are %s. Silently ignoring one turns a "
                         "restricted selector into a greedy one, which no gate can see."
                         % (role["id"], ", ".join(unknown), ", ".join(sorted(KNOWN_MATCH))))
            after = match.get("after")
            if after is not None and after not in ids:
                sys.exit("STOP: role %r says `after: %s`, and no role has that id."
                         % (role["id"], after))
            if after is not None and after not in {r["id"] for r in self.roles[:position]}:
                sys.exit("STOP: role %r says `after: %s`, but %s is declared later. `after` "
                         "reads an earlier role's last match, so the order in the file is "
                         "the order of evaluation." % (role["id"], after, after))
            if role.get("as") == "div":
                print("WARN role %s says `as: div`. On the officecli writer every claimed "
                      "block becomes one paragraph carrying the role style, so `div` and "
                      "`para` are the same thing here; the key is accepted and ignored."
                      % role["id"], file=sys.stderr)
            pattern = match.get("pattern")
            if pattern:
                try:
                    role["_rx"] = re.compile(lua_to_regex(nfc(pattern)))
                except (ValueError, re.error) as error:
                    sys.exit("STOP: role %r has an unusable pattern %r -- %s\n"
                             "  -> return to the analysis skill's step 5 and fix pick.json"
                             % (role["id"], pattern, error))
            section = match.get("section")
            if section:
                try:
                    # Section names are semantic landmarks, not case-sensitive prose. Word
                    # templates commonly store them in title case while real Markdown uses
                    # ALL CAPS (or the reverse). Treating those as different made a present
                    # References section look absent, so an optional role could be omitted
                    # while its hanging indent was lost. Patterns over the block's own text
                    # stay case-sensitive; only `section` gets this semantic comparison.
                    role["_section_rx"] = re.compile(lua_to_regex(nfc(section)), re.IGNORECASE)
                except (ValueError, re.error) as error:
                    sys.exit("STOP: role %r has an unusable `section` pattern %r -- %s"
                             % (role["id"], section, error))

    def assign(self, blocks: list) -> None:
        """Resolve every role against the document, once, before anything is planned."""
        items = flatten(blocks)
        owner = section_of(items)
        last_index: dict[str, int] = {}
        for role in self.roles:
            match = role.get("match") or {}
            floor = last_index.get(match["after"], 0) if match.get("after") else 0
            seen = 0
            for index, block in items:
                if index <= floor or index in self.by_index:
                    continue
                kind = block.get("t")
                want = match.get("block", "*")
                if want != "*" and want != kind:
                    continue
                level = block["c"][0] if kind == "Header" else None
                if match.get("level") is not None and match["level"] != level:
                    continue
                text = block_text(block)
                if role.get("_rx") is not None and not role["_rx"].search(text):
                    continue
                if role.get("_section_rx") is not None:
                    # A header is not part of the section it opens -- otherwise
                    # `section: "^References"` restyles the References heading itself.
                    if kind == "Header":
                        continue
                    here = owner.get(index)
                    if here is None or not role["_section_rx"].search(here):
                        continue
                seen += 1
                if match.get("index") is not None and match["index"] != seen:
                    continue
                self.by_index[index] = role
                self.claims[role["id"]].append("%d %s %s" % (index, kind, text[:60]))
                last_index[role["id"]] = index

    def claim(self, index: int, kind: str, text: str, level: int | None) -> dict | None:
        self.seen_by_planner.add(index)
        return self.by_index.get(index)

    def report(self) -> bool:
        # The pre-pass indexes blocks with `flatten`; the planner indexes them again as it
        # walks. If those two ever drift, roles land on the wrong blocks -- so say so
        # loudly instead of delivering a plausible-looking document.
        stray = sorted(set(self.by_index) - self.seen_by_planner)
        if stray:
            sys.exit("STOP: the role pre-pass claimed block(s) %s that the planner never "
                     "reached, so `flatten` and `plan_blocks` disagree about block order. "
                     "Fix them together." % ", ".join(str(i) for i in stray[:10]))
        ok = True
        for role in self.roles:
            hits = self.claims[role["id"]]
            for line in hits:
                print("CLAIM %s %s" % (role["id"], line), file=sys.stderr)
            optional = role.get("required") is False
            print("ROLE %s -> %s : %d block(s)%s"
                  % (role["id"], role["style"], len(hits), " (optional)" if optional else ""),
                  file=sys.stderr)
            if not hits and not optional:
                ok = False
        return ok


# --------------------------------------------------------------------------- planning

class Plan:
    """Collects officecli operations with deterministic index paths.

    `to_id` exists because `w:pStyle` takes a styleId while a role map names styles by
    `w:name` (pandoc matched on the name, so the map was written that way). officecli's
    generic `style` property targets the styleId and falls back to writing whatever it was
    given, verbatim. Measured 2026-08-10: passing the name wrote
    `w:pStyle w:val="Tpl Title"` against a style whose id is `TplTitle`, so every role
    paragraph pointed at a style that does not exist -- Word resolves that to nothing and
    renders body text. A dangling reference IS the flattening this pipeline exists to stop,
    and no gate below the role-style check could see it.
    """

    def __init__(self, p_base: int, t_base: int, to_id=None):
        self.ops: list[dict] = []
        self.p = p_base
        self.t = t_base
        self.to_id = to_id or (lambda s: s)

    def paragraph(self, style: str | None, runs: list[dict], extra: dict | None = None) -> None:
        props = dict(extra or {})
        if style:
            props["style"] = self.to_id(style)
        self.ops.append({"command": "add", "parent": "/body", "type": "paragraph", "props": props})
        self.p += 1
        path = "/body/p[%d]" % self.p
        for item in runs:
            if "math" in item:
                self.math(item["math"], display=False, parent=path)
            else:
                self.ops.append({"command": "add", "parent": path, "type": "run",
                                 "props": {**item["props"], "text": item["text"]}})

    def math(self, tex: str, display: bool, parent: str = "/body") -> None:
        """One `<m:oMath>`.

        The counter is deliberately NOT advanced for a display equation. officecli wraps one
        in a `<w:p>` of its own in the XML, but addresses it as `/body/oMathPara[N]` and
        leaves it out of the `/body/p[N]` sequence. Measured 2026-08-16: advancing the
        counter put every later paragraph path one too high and officecli rejected 75 of 273
        operations with `Path not found: /body/p[38]. Available at /body: p[1]..p[37]` --
        atomically, so the build wrote nothing at all.
        """
        self.ops.append({"command": "add", "parent": parent, "type": "equation",
                         "props": {"mode": "display" if display else "inline",
                                   "formula": normalise_tex(tex).strip()}})

    def picture(self, src: Path, alt: str, style: str | None, width: str | None) -> None:
        """A picture is a run inside a paragraph, so it needs its own paragraph first."""
        props = {"style": self.to_id(style)} if style else {}
        self.ops.append({"command": "add", "parent": "/body", "type": "paragraph", "props": props})
        self.p += 1
        pic = {"src": str(src)}
        if alt:
            pic["alt"] = alt
        # A bare number is read as EMU, which renders an invisible image; always a unit.
        pic["width"] = width or "14cm"
        self.ops.append({"command": "add", "parent": "/body/p[%d]" % self.p,
                         "type": "picture", "props": pic})

    def table(self, rows: list[list[list[dict]]], style: str | None) -> None:
        props = {"rows": str(len(rows)), "cols": str(max(len(r) for r in rows))}
        if style:
            props["style"] = self.to_id(style)
        self.ops.append({"command": "add", "parent": "/body", "type": "table", "props": props})
        self.t += 1
        for r, row in enumerate(rows, 1):
            for c, cell_runs in enumerate(row, 1):
                cell = "/body/tbl[%d]/tr[%d]/tc[%d]" % (self.t, r, c)
                # A cell is written as one text property, so a formula inside one cannot be
                # OMML here; it keeps its TeX source rather than disappearing.
                text = "".join(item.get("text", item.get("math", "")) for item in cell_runs)
                self.ops.append({"command": "set", "path": cell, "props": {"text": text}})


class StyleResolver:
    """Resolve a block kind to a style id, and say so out loud when it cannot.

    Three sources, in order, and the order is the whole point:

      1. the template's map (`blockStyles`)  -- this template's author decided
      2. a candidate list from `references/default-style-map.json` -- a DATA file, editable
         without touching code, filtered by what the template actually defines
      3. nothing, and a WARN naming the kind and what the template does have

    Modelled on mammoth's style map, which is the adopted solution for this exact problem:
    the mapping lives outside the converter, the shipped defaults are overridable, and every
    style the map does not cover produces an `Unrecognised paragraph style` message instead
    of silently rendering as body text. Step 3 is that message. Before this, the candidate
    names were an `if/else` chain inside the code: a template calling its quote style
    `Trich dan` fell through to None and lost its formatting with nothing printed.
    """

    def __init__(self, have: set[str], spec: dict, defaults: dict):
        self.have = have
        self.declared = spec.get("blockStyles") or {}
        self.defaults = defaults
        self.body = spec.get("bodyStyle") or self.declared.get("Para")
        self.unresolved: dict[str, int] = {}

    def style_for(self, kind: str, level: int | None) -> str | None:
        key = "Header%d" % level if kind == "Header" and level else kind
        declared = self.declared.get(key) or self.declared.get(kind)
        if declared:
            if declared not in self.have:
                sys.exit("STOP: the map's blockStyles says %s -> %r, which this template does "
                         "not define.\n  -> fix blockStyles in the map, or add the style to "
                         "the template." % (key, declared))
            return declared
        for candidate in self.defaults.get(key, []) + self.defaults.get(kind, []):
            if candidate in self.have:
                return candidate
        if kind in {"Para", "Plain"}:
            return self.body
        self.unresolved[key] = self.unresolved.get(key, 0) + 1
        return self.body

    def report(self) -> None:
        for key, count in sorted(self.unresolved.items()):
            # Naming `blockStyles` alone is only half the advice, and on this branch it is the
            # wrong half: every candidate has just been tested against the template and none
            # exists, so `blockStyles` -- which REACHES a style and cannot create one -- has
            # nothing to point at. Measured 2026-08-17 on no_style_format_template: a run
            # followed this WARN for `CodeBlock` and `ListItem`, found no style to name, and
            # left both falling back to body. A role is the answer when the template has no
            # style; `blockStyles` is the answer when it has one under an unexpected name.
            print("WARN unrecognised block kind %s (%d block(s)): no style in `blockStyles`, "
                  "and none of %s is defined by this template. Those blocks fall back to the "
                  "body style, which is a formatting loss. This template defines NONE of "
                  "those, so `blockStyles` has nothing to point at: write a ROLE for this "
                  "block kind in pick.json (it creates the style), or add `blockStyles` if "
                  "the template does carry a suitable style under a name not listed above."
                  % (key, count, self.defaults.get(key) or "[]"), file=sys.stderr)


# Kinds the planner lays out structurally. They never ask the resolver for a paragraph
# style, because they do not become one paragraph -- asking would emit a WARN about a
# formatting loss that is not happening (measured: BulletList and Figure both did).
STRUCTURAL = {"BulletList", "OrderedList", "Table", "Figure", "Div", "BlockQuote",
              "DefinitionList", "LineBlock"}


def images_in(blocks: list) -> list[tuple[str, str]]:
    """Every (src, alt) an AST fragment carries, at any depth."""
    found: list[tuple[str, str]] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            if node.get("t") == "Image":
                attr, alt, target = node["c"]
                found.append((target[0], "".join(
                    part.get("c", " ") if isinstance(part.get("c"), str) else " "
                    for part in alt)))
            else:
                walk(node.get("c"))
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(blocks)
    return found


def plan_blocks(blocks: list, plan: Plan, roles: Roles, resolver: StyleResolver,
                counter: list[int], allow_math: bool, base: Path, depth: int = 0,
                inherit: str | None = None) -> None:
    for block in blocks:
        kind = block.get("t")
        if kind == "Div":
            plan_blocks(block["c"][1], plan, roles, resolver, counter, allow_math, base,
                        depth, inherit)
            continue
        if kind == "HorizontalRule":
            continue
        counter[0] += 1
        index = counter[0]
        level = block["c"][0] if kind == "Header" else None
        text = block_text(block)
        role = roles.claim(index, kind, text, level)
        style = role["style"] if role else (
            inherit or (None if kind in STRUCTURAL else resolver.style_for(kind, level)))

        # pandoc 3.x wraps every standalone image in a Figure, and a Para may hold one inline.
        # Measured 2026-08-10: with no branch for either, six images vanished from the output
        # and NOTHING said so -- the media folder was simply empty.
        pictures = images_in([block]) if kind in {"Figure", "Para", "Plain"} else []
        if pictures:
            for src, alt in pictures:
                path = (base / src).resolve()
                if not path.is_file():
                    print("WARN image not found, skipped: %s" % path, file=sys.stderr)
                    continue
                plan.picture(path, alt, None, None)
                print("IMAGE %s" % path.name, file=sys.stderr)
            # Figure is [attr, caption, blocks] and caption is [shortCaption, blocks]. Taking
            # block_text of the whole Figure concatenates the image's alt text with the
            # caption, which printed every caption twice (measured 2026-08-10).
            caption = (block_text({"c": block["c"][1][1]}) if kind == "Figure" else "")
            if caption:
                plan.paragraph(resolver.style_for("Caption", None) or style,
                               [{"text": caption, "props": {}}])
            continue

        if kind == "BlockQuote":
            # `base` was being passed `depth` here, so an image inside a blockquote resolved
            # its path against an int. And a role that claimed the blockquote had its style
            # dropped on the floor while ROLE still reported the claim -- pass it down, so
            # the CLAIM line and the document agree.
            plan_blocks(block["c"], plan, roles, resolver, counter, allow_math, base, depth,
                        style or inherit)
            continue
        if kind in {"Para", "Plain", "Header"}:
            # Header is [level, attr, inlines]; Para/Plain are the inline list itself.
            inlines = block["c"][2] if kind == "Header" else block["c"]
            items = inline_runs(inlines)
            # `$$...$$` reaches pandoc as a Para holding one DisplayMath and nothing else.
            # Emitting it through `paragraph` would nest a display equation inside a body
            # paragraph, which Word centres badly; officecli's display mode already supplies
            # the `<w:p>` wrapper, so hand it the equation directly.
            if len(items) == 1 and items[0].get("display"):
                plan.math(items[0]["math"], display=True)
            else:
                plan.paragraph(style, items)
        elif kind == "CodeBlock":
            plan.paragraph(style, [{"text": block["c"][1], "props": {}}])
        elif kind in {"BulletList", "OrderedList"}:
            # Word's own numbering, never a typed "• " or "1. ". officecli's `listStyle`
            # creates a real numbering instance, so the list indents, renumbers and inherits
            # the template's numbering.xml. Typing the marker into the text (the first
            # version of this script) produced characters that look right and behave like
            # nothing: no indent level, no renumbering, no continuation.
            items = block["c"] if kind == "BulletList" else block["c"][1]
            list_style = "bullet" if kind == "BulletList" else "ordered"
            item_style = resolver.style_for("ListItem", None)
            for item in items:
                flat: list[dict] = []
                # A list item can itself hold a nested BulletList/OrderedList (markdown's own
                # sub-bullets). That sub-block is [attr-or-start, items-or-...], never an
                # inline list, so feeding it to `inline_runs` -- which expects each element to
                # be one Inline node with a "t" -- crashed on the first nested item with
                # `AttributeError: 'list' object has no attribute 'get'` (measured on a content
                # file whose appendix nests two sub-bullets under an ordered item). Recurse
                # through `plan_blocks` instead, one level deeper, exactly as BlockQuote already
                # does for its own children.
                nested: list[dict] = []
                for sub in item:
                    if sub.get("t") in {"Para", "Plain"}:
                        flat.extend(inline_runs(sub["c"]))
                    elif sub.get("t") in {"BulletList", "OrderedList"}:
                        nested.append(sub)
                    else:
                        flat.extend(inline_runs(sub.get("c") or []))
                plan.paragraph(item_style, flat,
                               {"listStyle": list_style, "numLevel": str(depth)})
                if nested:
                    plan_blocks(nested, plan, roles, resolver, counter, allow_math, base,
                                depth + 1, inherit)
        elif kind == "Table":
            # Table is [attr, caption, colspecs, head, bodies, foot].
            # head  = [attr, rows];  body = [attr, rowHeadColumns, headRows, bodyRows];
            # row   = [attr, cells]; cell = [attr, align, rowspan, colspan, blocks].
            head, bodies, foot = block["c"][3], block["c"][4], block["c"][5]
            raw_rows = list(head[1])
            for section in bodies:
                raw_rows += list(section[2]) + list(section[3])
            raw_rows += list(foot[1])
            rows: list[list[list[dict]]] = []
            for row in raw_rows:
                cells = []
                for cell in row[1]:
                    inlines: list = []
                    for sub in cell[4]:
                        if sub.get("t") in {"Para", "Plain"}:
                            inlines += sub["c"]
                    cells.append(inline_runs(inlines))
                if cells:
                    rows.append(cells)
            if rows:
                plan.table(rows, resolver.style_for("Table", None))
        elif kind == "RawBlock":
            print("WARN raw block skipped (%s)" % block["c"][0], file=sys.stderr)


# --------------------------------------------------------------------------- package

def body_children(path: Path) -> tuple[int, int, list[int]]:
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    body = root.find(W + "body")
    paragraphs = tables = 0
    carriers: list[int] = []
    for i, child in enumerate(body):
        if child.tag == W + "p":
            paragraphs += 1
            if child.find(W + "pPr/" + W + "sectPr") is not None:
                carriers.append(i)
        elif child.tag == W + "tbl":
            tables += 1
    return paragraphs, tables, carriers


def strip_body(out: Path) -> None:
    """Remove the template's own content, keeping every paragraph that carries a section
    break. Those paragraphs ARE the section boundaries -- deleting one silently merges two
    sections, which is exactly the defect this pipeline exists to avoid.

    Paths are reconstructed directly from `document.xml`, in the same `/body/p[N]` /
    `/body/tbl[N]` addressing `body_children` uses below (a paragraph-only counter and a
    table-only counter, both 1-based, in document order).

    They used to be round-tripped through `officecli query ... --compact` and kept by testing
    whether a carrier's `w:paraId` appeared in its own path. That worked -- officecli's compact
    paths are literally `/body/p[@paraId=6C31C263]`, so the substring test was sound whenever
    the attribute existed. **It is the paragraphs with no `w:paraId` that it could not see.**
    Word does not give one to every paragraph, and the customary section carrier is an empty
    paragraph that often has none: measured 2026-08-17, `test_format_template` has 1 carrier
    and it does carry a paraId (so this went unnoticed for months), while a 30-section legal
    template has 29 carriers of which **0** do. For that file `keep_ids` was a set of `None`,
    nothing matched, `strip_body` deleted every section break along with the body, and 30
    sections collapsed to 1 -- under `STRIP ... 0 failed`, printing as though nothing had gone
    wrong. Reconstructing the paths removes the dependency on an optional attribute
    altogether."""
    root = ET.fromstring(zipfile.ZipFile(out).read("word/document.xml"))
    body = root.find(W + "body")
    doomed: list[str] = []
    p_idx = t_idx = 0
    for child in body:
        if child.tag == W + "p":
            p_idx += 1
            if child.find(W + "pPr/" + W + "sectPr") is None:
                doomed.append("/body/p[%d]" % p_idx)
        elif child.tag == W + "tbl":
            t_idx += 1
            doomed.append("/body/tbl[%d]" % t_idx)
    doomed.reverse()
    if doomed:
        ops = [{"command": "remove", "path": p} for p in doomed]
        # `--commands` puts the whole JSON array on the argv, which the main plan write
        # (below) already avoids via `--input <file>` for exactly this reason -- and a
        # template large enough (3300+ paragraphs, 100+ tables) turns `doomed` into a payload
        # past the shell's ARG_MAX, so `subprocess.run` raises `OSError: Argument list too
        # long` before officecli ever starts. Same idiom as the later write: spill to a temp
        # file and pass `--input`, which has no size limit tied to argv.
        ops_file = out.with_suffix(".strip-ops.json")
        ops_file.write_text(json.dumps(ops, ensure_ascii=False), encoding="utf-8")
        result = run("officecli", "batch", str(out), "--input", str(ops_file))
        print("STRIP %s" % result.stdout.strip().splitlines()[-1], file=sys.stderr)


SCRUB = {"creator", "lastModifiedBy", "title", "subject", "keywords", "description",
         "category", "contentStatus", "lastPrinted", "revision"}

# `indent` is written as `indent` and reads back as `leftIndent`; every other name is
# identical on both sides, which is what lets a gate compare the delivered document against
# the map directly.
RENAME = {"indent": "leftIndent"}
# Which map keys are styling and not bookkeeping. This used to be a second hand-typed
# whitelist -- eight geometry names and `bold`/`italic` -- sitting a repository apart from the
# compiler's own list of the same thing. Measured 2026-08-16: the compiler had already dropped
# `lineSpacing`, so the writer's narrower copy cost nothing and the disagreement stayed
# invisible; widen the compiler alone and it would have gone on costing everything silently.
# The vocabulary now travels IN the map, stamped by the compiler that produced it, and both
# the writer here and `gate_role_styles` read that one copy.
BOOKKEEPING = {"id", "name", "type", "basedOn", "measured", "exists"}

# Properties officecli only gets right when they are written together, in this order, in ONE
# call. Measured 2026-08-16: `officecli set /styles/X --prop lineSpacing=1.3pt` rewrites the
# rule to `w:lineRule="exact"` whenever the rule is not supplied after it in the same call --
# so a style told `lineRule=atLeast lineSpacing=1.3pt` (the order the cluster record happens to
# use) lands as `exact` at 1.3pt, which clamps every line in the paragraph to 1.3 points and
# would have delivered a document with the text piled on itself. The map is written in the
# order the template was measured in; the wire order is this pipeline's business, so it is
# fixed here rather than by asking the compiler to reorder a measurement.
PAIRED = [("lineSpacing", "lineRule")]


def style_props(style: dict, spec: dict) -> dict:
    """The officecli props for one map style, per the vocabulary its own stamp declares."""
    stamp = spec.get("compiled") or {}
    known = stamp.get("geom", []) + stamp.get("bool", [])
    props = {}
    for key, value in style.items():
        if key in BOOKKEEPING or value is None or value is False:
            continue
        # A map compiled before the stamp carried a vocabulary still has to build; fall back
        # to "everything that is not bookkeeping" rather than silently writing nothing.
        if known and key not in known:
            continue
        props[RENAME.get(key, key)] = "true" if value is True else str(value)
    for group in PAIRED:
        if any(k in props for k in group):
            for key in group:                 # re-insert in order, at the end
                if key in props:
                    props[key] = props.pop(key)
    return props


def create_role_styles(out: Path, spec: dict, have: set[str]) -> list[str]:
    """Create the map's role styles in the output, before any content references them.

    Without this the planner happily writes `style=Tpl Title` on a paragraph whose style
    does not exist, Word resolves it to nothing, and the document renders at body size --
    structurally perfect and typographically flattened, which is the exact defect the role
    map exists to prevent. Measured 2026-08-10 on the Springer template: 4 roles matched,
    271 operations succeeded, and 16pt/8.5pt were both absent from the delivered file.

    A style the TEMPLATE already defines is left alone: re-adding it makes officecli fail
    the whole batch as `already exists`, and its own definition is the one the template's
    author chose. Never a font on a style created here -- invariants 2.
    """
    notes: list[str] = []
    ops: list[dict] = []
    for style in spec.get("styles", []):
        # `exists: true` is a RESTYLE: the template defines this style and its own paragraphs
        # contradict the definition, so the map carries what they measure and the build SETS
        # it in the output's copy. Never `add` -- officecli fails the whole batch as "already
        # exists", which is the failure the leave-it-alone rule was built around. `set` updates
        # in place, keeps `outlineLvl` so a heading stays in the outline and the TOC, and
        # leaves numbering alone.
        if style.get("exists"):
            props = style_props(style, spec)
            if props:
                ops.append({"command": "set", "path": "/styles/" + style["id"],
                            "props": props})
                notes.append("%s RESTYLED to the template's own measured values (%s)"
                             % (style["id"],
                                " ".join("%s=%s" % kv for kv in sorted(props.items()))))
            continue
        if style["id"] in have:
            notes.append("%s already defined by the template, left as the template has it"
                         % style["id"])
            continue
        bad = [k for k in style if k == "font" or k.startswith("font")]
        if bad:
            sys.exit("STOP: map style %s declares %s -- invariants 2 forbids a font on a "
                     "style this pipeline creates." % (style["id"], bad))
        ops.append({"command": "add", "parent": "/styles", "type": "style",
                    "props": {"id": style["id"], "name": style["name"],
                              "type": style.get("type", "paragraph"),
                              "basedOn": style.get("basedOn", "Normal")}})
        props = style_props(style, spec)
        if props:
            ops.append({"command": "set", "path": "/styles/" + style["id"], "props": props})
    if ops:
        result = run("officecli", "batch", str(out), "--commands", json.dumps(ops),
                     check=False)
        tail = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
        if result.returncode != 0 or ("failed" in tail and not re.search(r"\b0 failed", tail)):
            notes += retry_one_by_one(out, spec, have, result)
        else:
            notes.append("created %d role style(s): %s" % (len(spec.get("styles", [])) -
                                                           len(notes), tail))
    return notes


def retry_one_by_one(out: Path, spec: dict, have: set[str], failed) -> list[str]:
    """One refused property must not cost the document all of its role styles.

    officecli's `batch` is atomic, so a single value it will not write -- a negative length, a
    unit it does not parse, a property this build's officecli is older than -- rolls the whole
    style creation back and the build then delivers a structurally perfect, typographically
    flat document. That was tolerable while the vocabulary was eight names hand-picked for
    being writable; now that it is read from the schema, the writer has to survive the schema
    being wider than the writer.

    So: create the styles bare, then set each property on its own, and NAME every refusal.
    A property dropped here is still a fidelity loss -- `role styles carry what the template
    was measured to have` is the gate that fails on it -- but it fails with the property named
    instead of the build dying at the first one.
    """
    why = ((failed.stderr or failed.stdout or "").strip().splitlines() or [""])[-1]
    notes = ["the one-batch style write was refused (%s), retried property by property" % why]
    refused: list[str] = []
    for style in spec.get("styles", []):
        if style["id"] in have and not style.get("exists"):
            continue
        # A restyle must never be `add`ed -- the style is already there by definition, and
        # adding it is the "already exists" failure this retry path exists to survive.
        if not style.get("exists"):
            run("officecli", "batch", str(out), "--commands", json.dumps(
                [{"command": "add", "parent": "/styles", "type": "style",
                  "props": {"id": style["id"], "name": style["name"],
                            "type": style.get("type", "paragraph"),
                            "basedOn": style.get("basedOn", "Normal")}}]), check=False)
        props = style_props(style, spec)
        # A PAIRED group has to stay one call even here, or splitting it reintroduces exactly
        # the `lineRule` corruption the pairing exists to prevent.
        groups = [[k for k in g if k in props] for g in PAIRED]
        single = [[k] for k in props if not any(k in g for g in groups)]
        for keys in [g for g in groups if g] + single:
            flags = []
            for key in keys:
                flags += ["--prop", "%s=%s" % (key, props[key])]
            one = run("officecli", "set", str(out), "/styles/" + style["id"], *flags,
                      check=False)
            if one.returncode != 0:
                refused.append("%s %s (%s)"
                               % (style["id"], " ".join("%s=%s" % (k, props[k]) for k in keys),
                                  (one.stderr or one.stdout).strip()[:80]))
    for line in refused:
        print("STYLEPROP refused %s" % line, file=sys.stderr)
    if refused:
        notes.append("officecli refused %d propert(y/ies); they are named above and the "
                     "role-style gate will fail on each" % len(refused))
    return notes


def sanitise(out: Path) -> list[str]:
    """Package hygiene, and the price of building on the template's own package.

    Keeping the template's OOXML is what preserves its sections and styles -- but it also
    keeps things pandoc used to discard for free. Measured 2026-08-10 on the first officecli
    build: the delivered file carried `creator: nddinh` and `lastModifiedBy: Minh Dang` from
    the template, plus its customXml store. That is a privacy leak, not an aesthetic one.

    Deterministic and reproducible from the inputs, so it is a build phase, not a hand-edit
    (invariants 7): same template + same content always yields the same scrubbed package.
    """
    notes: list[str] = []
    with zipfile.ZipFile(out) as archive:
        items = {name: archive.read(name) for name in archive.namelist()}

    dropped = sorted(n for n in items
                     if n.startswith("customXml/") or n in {"docProps/thumbnail.jpeg",
                                                            "word/people.xml"}
                     or n.startswith("word/comments"))
    for name in dropped:
        items.pop(name, None)
    if dropped:
        notes.append("dropped %d template part(s): %s" % (len(dropped), ", ".join(dropped)))

    # Surgical byte edits, never an ElementTree round-trip. Measured 2026-08-10: re-serialising
    # an OOXML part with ET rewrites every namespace prefix to `ns0:` and the package stops
    # being readable -- officecli reported 0 headings and could not read a style back, while
    # the file still opened as a zip. Editing the bytes leaves every other byte untouched.
    core = items.get("docProps/core.xml")
    if core:
        text = core.decode("utf-8")
        wiped = []
        for field in sorted(SCRUB):
            pattern = re.compile(r"<((?:\w+:)?%s)\b([^>]*)>(.*?)</\1>" % field, re.S)
            for match in pattern.finditer(text):
                if match.group(3).strip():
                    wiped.append("%s=%s" % (field, match.group(3).strip()[:40]))
            text = pattern.sub(lambda m: "<%s%s></%s>" % (m.group(1), m.group(2), m.group(1)), text)
        if wiped:
            items["docProps/core.xml"] = text.encode("utf-8")
            notes.append("scrubbed author metadata: " + "; ".join(wiped))

    settings = items.get("word/settings.xml")
    if settings:
        text = settings.decode("utf-8")
        if re.search(r"<w:updateFields\b", text):
            text = re.sub(r"<w:updateFields\b[^>]*/>", '<w:updateFields w:val="true"/>', text)
        else:
            # CT_Settings is a strict sequence: appending before </w:settings> is schema-invalid
            # (measured 2026-08-10 -- officecli validate: "unexpected child element
            # updateFields"). It must land ahead of the first element that follows it.
            after = ("<w:hdrShapeDefaults", "<w:footnotePr", "<w:endnotePr", "<w:compat",
                     "<w:docVars", "<w:rsids", "<m:mathPr", "<w:themeFontLang",
                     "<w:clrSchemeMapping", "<w:shapeDefaults", "<w:decimalSymbol",
                     "<w:listSeparator")
            spots = [text.index(tag) for tag in after if tag in text]
            cut = min(spots) if spots else text.index("</w:settings>")
            text = text[:cut] + '<w:updateFields w:val="true"/>' + text[cut:]
        for junk in ("docVars", "mailMerge", "attachedTemplate"):
            new = re.sub(r"<w:%s\b.*?(?:/>|</w:%s>)" % (junk, junk), "", text, flags=re.S)
            if new != text:
                notes.append("removed settings/" + junk)
                text = new
        items["word/settings.xml"] = text.encode("utf-8")
        notes.append("updateFields=true (Word refreshes TOC/PAGE on open)")

    # A dropped part must vanish from [Content_Types].xml and from every .rels that names it,
    # or the package advertises something that is not there -- which officecli validate misses
    # entirely (measured: 0 of 3 injected OPC faults) and Word reports as a repair prompt.
    for name in list(items):
        if name != "[Content_Types].xml" and not name.endswith(".rels"):
            continue
        text = items[name].decode("utf-8")
        before = text
        for gone in dropped:
            leaf = gone.split("/")[-1]
            text = re.sub(r"<Override[^>]*PartName=\"/%s\"[^>]*/>" % re.escape(gone), "", text)
            text = re.sub(r"<Relationship[^>]*Target=\"[^\"]*%s\"[^>]*/>" % re.escape(leaf), "", text)
        if text != before:
            items[name] = text.encode("utf-8")

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, blob in items.items():
            archive.writestr(name, blob)
    return notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--md", required=True, type=Path)
    ap.add_argument("--tpl", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--map", dest="mapping", type=Path)
    ap.add_argument("--allow-unmapped-template", action="store_true",
                    help="build with NO role map. Creates zero role styles, disables the two "
                         "map gates, and delivers the content in the body face throughout. "
                         "Refused by default because it cannot be told from success.")
    ap.add_argument("--allow-math-loss", action="store_true",
                    help="DEGRADE math to italic literal text. The default is real OMML; "
                         "this flag is the opt-out, not a permission slip.")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--no-gates", action="store_true",
                    help="do NOT run the delivery gates after building. The gates run by "
                         "default because a separate step is a step that gets skipped.")
    ap.add_argument("--roles-only", action="store_true",
                    help="resolve the role map against --md and report what each role "
                         "claimed, touching no document. This is the analysis skill's "
                         "dry-run: it MUST be this build's own matcher, not a second "
                         "implementation of it.")
    args = ap.parse_args()
    if not args.roles_only and not (args.tpl and args.out):
        ap.error("--tpl and --out are required unless --roles-only is given")

    if not args.roles_only:
        sys.stderr = _Tee(sys.stderr)

    ast = json.loads(run("pandoc", "-f", "markdown", "-t", "json", str(args.md)).stdout)

    # The dry-run the analysis skill's compiler validates a candidate map with. It shares
    # every line of the matcher with the real build by construction -- when the two were
    # separate implementations (a Lua filter here, Python there), the Python port silently
    # dropped the `section` and `after` selectors and a restricted role became a greedy one.
    if args.roles_only:
        spec = json.loads(args.mapping.read_text(encoding="utf-8")) if args.mapping else {}
        roles = Roles(spec)
        roles.assign(ast["blocks"])
        items = flatten(ast["blocks"])
        print("BLOCKS %d" % len(items), file=sys.stderr)
        # The planner never runs here, so its agreement cannot be asserted; tell report()
        # that rather than letting the drift check fire on an absence.
        roles.seen_by_planner |= set(roles.by_index)
        roles.report()
        return 0

    global MATH_AS_TEXT
    MATH_AS_TEXT = args.allow_math_loss
    maths = len(re.findall(r'"t"\s*:\s*"Math"', json.dumps(ast)))
    if maths and MATH_AS_TEXT:
        print("WARN %d math node(s) written as literal text, not OMML -- you asked for that "
              "with --allow-math-loss. Drop the flag and they become real equations."
              % maths, file=sys.stderr)
    elif maths:
        print("MATH %d node(s) -> OMML" % maths, file=sys.stderr)

    # The map is FOUND, not configured. SKILL.md derived it in shell
    # (`MAP="${TPL%.docx}.map.json"`), which only holds if the caller pastes the Setup block
    # into the same call -- measured 2026-08-13, a model skipped it and invoked this script
    # with neither --md nor --map. A build with no map creates zero role styles, delivers a
    # document that is structurally perfect and typographically flattened, and switches OFF
    # the only two gates that would have noticed. That is the worst outcome this pipeline
    # has, and it must not be reachable by forgetting a flag.
    if args.mapping is None:
        beside = args.tpl.with_name(args.tpl.stem + ".map.json")
        if beside.is_file():
            args.mapping = beside
            print("MAP auto %s -- found beside the template; pass --map to override"
                  % beside, file=sys.stderr)
        elif not args.allow_unmapped_template:
            # Was a WARN until 2026-08-17, three lines under a comment calling it "the worst
            # outcome this pipeline has". A warning does not stop anything: the build went on
            # to deliver a flattened document, and because the two map gates cannot run
            # without a map, the sheet came back green. The comment named the failure and the
            # code permitted it. Now the default refuses and the escape has to be typed.
            sys.exit("STOP: no role map. None was passed and %s does not exist, so this build "
                     "would create zero role styles and deliver the content in the body face "
                     "throughout -- structurally perfect, typographically flattened. The two "
                     "gates that would notice cannot run without a map, so the sheet would "
                     "come back green.\n"
                     "  -> run the analysis skill (survey.py, then compile_map.py --tpl) to "
                     "produce it.\n"
                     "  -> or pass --allow-unmapped-template if a map really is not wanted "
                     "here, and say in the report that the output carries no role styles."
                     % beside)
        else:
            print("WARN no role map, and --allow-unmapped-template was passed. Zero role "
                  "styles will be created and the two map gates cannot run. This output is "
                  "not a format-preserving build; say so.", file=sys.stderr)

    spec = json.loads(args.mapping.read_text(encoding="utf-8")) if args.mapping else {}
    if spec:
        stamp = spec.get("compiled") or {}
        body = {k: v for k, v in spec.items() if k != "compiled"}
        sha = hashlib.sha256(json.dumps(body, sort_keys=True,
                                        ensure_ascii=False).encode()).hexdigest()[:16]
        if not stamp.get("body_sha"):
            print("WARN the map carries no `compiled` stamp -- its numbers were never "
                  "verified against a measurement. Re-run the analysis skill's step 6.",
                  file=sys.stderr)
        elif stamp["body_sha"] != sha:
            sys.exit("STOP: the map was edited after compilation (body_sha %s != %s)."
                     % (sha, stamp["body_sha"]))
        # Does this map describe THIS template? `body_sha` proves the map is intact and
        # `tool_sha` proves which compiler made it; neither says which .docx was measured, and
        # the map is found BY NAME. Added with map-compiler v4 on 2026-08-17.
        tpl_sha = hashlib.sha256(args.tpl.read_bytes()).hexdigest()[:16]
        if not stamp.get("template_sha"):
            print("WARN this map predates map-compiler v4, so it carries no `template_sha` "
                  "and nothing here can prove it was measured from %s. Re-run step 6 to bind "
                  "them." % args.tpl.name, file=sys.stderr)
        elif stamp["template_sha"] != tpl_sha:
            sys.exit("STOP: this map was compiled from a different template (template_sha %s, "
                     "%s hashes to %s). Every geometry in it was measured from a file this is "
                     "not, so the role styles it creates specify the wrong document.\n"
                     "  -> re-run the analysis skill against the current template: survey.py "
                     "--tpl, then compile_map.py --tpl."
                     % (stamp["template_sha"], args.tpl.name, tpl_sha))

    have = set(re.findall(r'w:styleId="([^"]+)"',
                          run("officecli", "raw", str(args.tpl), "/styles").stdout))
    global MONO
    MONO = resolve_mono(args.tpl)
    if MONO is None:
        print("WARN this template declares no monospace font, so inline `code` keeps the "
              "body face. Introducing one would put a typeface in the document that the "
              "template never had (invariants 1).", file=sys.stderr)
    roles = Roles(spec)
    defaults_path = Path(__file__).resolve().parent.parent / "references" / "default-style-map.json"
    defaults = {k: v for k, v in json.loads(defaults_path.read_text(encoding="utf-8")).items()
                if not k.startswith("_")} if defaults_path.is_file() else {}
    resolver = StyleResolver(have, spec, defaults)
    # The stamp a gate can check. Measured three times on 2026-08-10 that a block an agent
    # retypes loses parts of itself silently; a file cannot be retyped without this changing.
    print("BUILD tool=build_docx.py tool_sha=%s defaults=%d kind(s)"
          % (hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16], len(defaults)),
          file=sys.stderr)

    if args.out.exists():
        args.out.unlink()
    run("officecli", "merge", str(args.tpl), str(args.out), "--data", "{}", "--force")
    run("officecli", "save", str(args.out), check=False)
    run("officecli", "close", str(args.out), check=False)
    strip_body(args.out)
    run("officecli", "save", str(args.out), check=False)
    run("officecli", "close", str(args.out), check=False)

    for note in create_role_styles(args.out, spec, have):
        print("STYLES %s" % note, file=sys.stderr)
    run("officecli", "save", str(args.out), check=False)
    run("officecli", "close", str(args.out), check=False)

    p_base, t_base, carriers = body_children(args.out)
    print("PACKAGE paragraphs_kept=%d tables_kept=%d section_break_carriers=%d"
          % (p_base, t_base, len(carriers)), file=sys.stderr)

    # w:name -> w:styleId, from the template and from the map, so a role naming a style by
    # its display name still writes a resolvable id.
    styles_xml = run("officecli", "raw", str(args.out), "/styles").stdout
    name_to_id = {name: sid for sid, name in re.findall(
        r'<w:style\b[^>]*w:styleId="([^"]+)"[^>]*>\s*<w:name w:val="([^"]+)"', styles_xml)}
    name_to_id.update({s["name"]: s["id"] for s in spec.get("styles", []) if s.get("name")})
    ids = set(re.findall(r'w:styleId="([^"]+)"', styles_xml))

    def to_id(value: str) -> str:
        if value in ids:
            return value
        resolved = name_to_id.get(value)
        if resolved:
            return resolved
        sys.exit("STOP: style %r is neither a styleId nor a style name in this document. "
                 "Writing it verbatim would leave a dangling w:pStyle, which renders as body "
                 "text with nothing reporting it." % value)

    # Roles resolve against the whole document BEFORE planning: `after` needs an earlier
    # role's last match, which a single forward pass cannot know when it reaches the block.
    roles.assign(ast["blocks"])
    plan = Plan(p_base, t_base, to_id)
    plan_blocks(ast["blocks"], plan, roles, resolver, [0], args.allow_math_loss,
                args.md.resolve().parent)
    # Count the run-level formatting the plan carries, so a gate can compare it against the
    # delivered file. Inline formatting is the one thing every structural check was blind to
    # (measured 2026-08-10: 13 superscripts in, 0 out, GATE otherwise clean).
    inline: dict[str, int] = {}
    for op in plan.ops:
        if op.get("type") != "run":
            continue
        for key, value in (op.get("props") or {}).items():
            if key == "text":
                continue
            inline["%s=%s" % (key, value)] = inline.get("%s=%s" % (key, value), 0) + 1
    if inline:
        print("INLINE %s" % " ".join("%s:%d" % kv for kv in sorted(inline.items())),
              file=sys.stderr)

    every_role_matched = roles.report()
    resolver.report()
    print("PLAN %d operation(s)" % len(plan.ops), file=sys.stderr)

    # PREFLIGHT. officecli rolls a batch back as a unit, so ONE unknown style id throws away
    # all 445 operations and the only symptom is "N failed". Measured 2026-08-10 on the old
    # pipeline: two bad ids in a 7-op batch wrote nothing at all, and the existence-only
    # preflight of the day could not see it because the styles did exist -- in the template.
    # Checking the ids we are about to send, against the styles the document really has, turns
    # that into a message naming the style before anything is written.
    wanted = {op["props"]["style"] for op in plan.ops
              if op.get("type") in {"paragraph", "table"} and op.get("props", {}).get("style")}
    declared = {s["id"] for s in spec.get("styles", [])} | {s["name"] for s in spec.get("styles", [])}
    missing = sorted(s for s in wanted if s not in have and s not in declared)
    if missing:
        sys.exit("STOP: the plan references %d style(s) that neither the template nor the map "
                 "defines: %s\n  -> the batch would roll back as a unit and write nothing. Fix "
                 "`blockStyles` in the map, or add the style to the template."
                 % (len(missing), ", ".join(missing)))
    print("PREFLIGHT %d distinct style(s), all resolvable" % len(wanted), file=sys.stderr)

    if args.plan_only:
        json.dump(plan.ops, sys.stdout, ensure_ascii=False, indent=1)
        return 0 if every_role_matched else 1

    ops_file = args.out.with_suffix(".ops.json")
    ops_file.write_text(json.dumps(plan.ops, ensure_ascii=False), encoding="utf-8")
    # check=False: officecli exits 2 when a formula uses a LaTeX command its parser does not
    # know. The batch still commits (measured 2026-08-16: "3 succeeded, 0 failed" alongside
    # exit 2), so the run() default would STOP on a document that was written correctly apart
    # from one sizing hint. The "0 failed" assertion below is the real check, and every
    # dropped command is named rather than swallowed.
    result = run("officecli", "batch", str(args.out), "--input", str(ops_file), check=False)
    tail = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    print("WRITE %s" % tail, file=sys.stderr)
    dropped = sorted(set(re.findall(r"unrecognized_latex_command:\s*(\S+)",
                                    result.stdout + result.stderr)))
    if dropped:
        # NOT "dropped" -- measured 2026-08-17, that word was wrong and had been for as long
        # as the line existed. officecli reports `unrecognized_latex_command: \tag` and then
        # writes the command into the equation as LITERAL TEXT: the delivered file reads
        # `DSC(P, G) = (2|P ∩ G|)/(|P| + |G|) \tag2`. The old literal-LaTeX gate carried an
        # 18-name word list that did not include `\tag`, so a WARN claiming the command was
        # dropped sat beside a gate that could not see it staying. A message asserting what
        # the document contradicts is worse than no message.
        print("WARN officecli's formula parser does not know %s. It does NOT drop them -- it "
              "writes them into the equation as literal text, so the formula renders with the "
              "raw command visible. The literal-LaTeX gate fails on exactly this; fix the "
              "source or accept the loss deliberately." % ", ".join(dropped), file=sys.stderr)
    if result.returncode not in (0, 2) and "succeeded" not in tail:
        sys.exit("STOP: officecli batch failed (exit %d)\n%s"
                 % (result.returncode, (result.stderr or result.stdout)[:2000]))
    run("officecli", "save", str(args.out), check=False)
    run("officecli", "close", str(args.out), check=False)
    if "failed" in tail and not re.search(r"\b0 failed", tail):
        sys.exit("STOP: officecli rolled the batch back, so NOTHING was written. Read the "
                 "failure above: a style id the map declares that the template already "
                 "defines is the measured cause.")
    for note in sanitise(args.out):
        print("SANITISE %s" % note, file=sys.stderr)

    # The build owns its log. `$W/build.log` is where SKILL.md has always said it lives, so
    # a caller that tees as well simply writes the same bytes twice.
    work = args.out.with_name(args.out.stem + ".build")
    work.mkdir(parents=True, exist_ok=True)
    log_path = work / "build.log"
    log_path.write_text("".join(getattr(sys.stderr, "buf", [])), encoding="utf-8")

    if args.no_gates:
        print("GATES SKIPPED by --no-gates. Nothing has verified this document; do not "
              "deliver it on the strength of the lines above (invariants 4).", file=sys.stderr)
        return 0 if every_role_matched else 1

    gates = Path(__file__).resolve().parent / "gates.py"
    if not gates.is_file():
        print("WARN cannot find %s, so the delivery gates did not run. Report "
              "`gates: not run`, not a pass." % gates, file=sys.stderr)
        return 0 if every_role_matched else 1
    cmd = ["python3", str(gates), "--tpl", str(args.tpl), "--out", str(args.out),
           "--md", str(args.md), "--build-log", str(log_path)]
    if args.mapping:
        cmd += ["--map", str(args.mapping)]
    verdict = subprocess.run(cmd, capture_output=True, text=True)
    sys.stderr.stream.write(verdict.stdout) if isinstance(sys.stderr, _Tee) \
        else sys.stderr.write(verdict.stdout)
    (work / "gates.txt").write_text(verdict.stdout, encoding="utf-8")
    if verdict.returncode != 0:
        return 2
    return 0 if every_role_matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
