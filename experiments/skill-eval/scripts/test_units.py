#!/usr/bin/env python3
"""Unit regression tests for the three failures that no gate could see.

    python3 experiments/skill-eval/scripts/test_units.py

Seconds, no officecli, no fixtures. `characterize.py` and `inject.py` cover the first two end
to end, but both cost minutes and answer "the whole pipeline still agrees with itself" rather
than "this function still handles this input". A bug that took a template's title out of every
cluster deserves a test that names the input.

WHAT IS HERE, and what the three have in common -- every one of them produced a well-formed,
confidently-reported, wrong answer:

  1. a `<w:br/>` put a real newline inside a quoted TSV field, and both readers dropped the
     record in silence. The map stayed complete *with respect to the clusters it was shown*.
  2. a missing tie-break made `cluster_texts()[n]` not necessarily cluster #n, so claim text
     and `why` lines were attributed to the wrong cluster -- the one thing a human reviewing
     a map has to trust.
  3. a capability claim went stale in five places (six, counting `grade.py`) when the writer
     gained OMML, and stayed wrong for a day. Invariants 5 asks "which gate would see it?";
     for prose the answer was none, because no predicate read the sentences. The third group
     reads them.

Each group exercises its own detector against a known-broken input before using it. A check
that cannot be shown to fail has not been shown to do anything.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import ROOT, add_skills_argument, resolve_skills  # noqa: E402

FAILURES: list[str] = []


def check(name: str, got, want) -> None:
    if got == want:
        print("  PASS %s" % name)
    else:
        FAILURES.append(name)
        print("  FAIL %s\n       got:  %r\n       want: %r" % (name, got, want))


def load(path: Path):
    """Import a skill script by path, without it being on sys.path or importable by name."""
    spec = importlib.util.spec_from_file_location("skill_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------------------- the TSV bug

def test_one_record_per_line(survey) -> None:
    """A `<w:br/>` puts a REAL newline inside the quoted text column of `paragraphs.tsv`.

    Both consumers do `splitlines()` then `split("\\t")`, so one logical record becomes two
    physical lines and BOTH halves are skipped in silence -- the first has too few fields, the
    second has a property where the style name belongs. Measured on `format_template.docx`:
    the title paragraph was in the TSV and in no cluster at all.
    """
    join = survey._one_record_per_line

    # The shape that broke it: a quoted text column carrying a line break, followed by the
    # summary line officecli prints last.
    broken = ('/body/p[1]\t[Normal]\tsize=13pt\t"BÀI THU HOẠCH\n'
              'Lớp: Cao học K33"\n'
              '/body/p[2]\t[Normal]\tsize=13pt\t"Ordinary paragraph"\n'
              'total: 2 of 2 elements\n')
    fixed = join(broken)
    lines = fixed.splitlines()
    check("the split record is rejoined into one line", len(lines), 3)
    check("the break survives as a visible escape", "\\n" in lines[0], True)
    check("both halves of the text are kept",
          ("BÀI THU HOẠCH" in lines[0], "Cao học K33" in lines[0]), (True, True))
    check("the rejoined record has its 4 fields back", len(lines[0].split("\t")), 4)
    check("the second record is untouched", lines[1].startswith("/body/p[2]"), True)

    # The summary line has no leading slash AND no open quote, which is why the rule needs
    # both conditions: keying on the slash alone would still merge it into the record above.
    check("the `total:` summary stays on its own line", lines[2], "total: 2 of 2 elements")

    # A record with a balanced quote must never absorb the next line, whatever it starts with.
    intact = '/body/p[1]\t[Normal]\tsize=13pt\t"closed"\nnot a record line\n'
    check("a closed quote does not swallow the following line",
          len(join(intact).splitlines()), 2)

    # Three physical lines from two breaks in one paragraph.
    triple = '/body/p[1]\t[Normal]\tx\t"one\ntwo\nthree"\n'
    check("a paragraph with two breaks rejoins to one record",
          len(join(triple).splitlines()), 1)

    check("empty input does not crash", join(""), "")


# --------------------------------------------------------------------------- the tie-break

def test_cluster_ranking_is_tie_broken(analyzing: Path) -> None:
    """Two clusters of equal size must rank by first record, not by dict order.

    `cluster.py` sorts with a record-index tie-break; `compile_map.py`'s `cluster_texts()` did
    not, so `cluster_texts()[n]` was not necessarily cluster #n. The symptom is a claim's text
    and its `why` line attributed to the wrong cluster number -- precisely what a human
    reviewing a map has no way to double-check.

    `compile_map.py` cannot be imported: it calls `_resolve()` at module scope and exits when
    the arguments are absent. So this asserts on the SOURCE that both ranking sites sort on a
    TUPLE and not on size alone, and leaves the behavioural proof to `inject.py`, whose
    rejection messages name cluster numbers (`#7`, `#10`) that only come out right when the
    two orders agree.

    A source-pattern check is the weakest kind of test and passes vacuously when its pattern
    stops matching anything, so the detector is exercised against the broken form first. A
    check that cannot be shown to fail has not been shown to do anything.
    """
    # `(-len(...), <something else>)` -- the tuple is the tie-break. `-len(...)` alone is the
    # bug: equal-sized clusters then rank in whatever order the dict happens to hold.
    tie_broken = re.compile(r"key\s*=\s*lambda\s+\w+\s*:\s*\(\s*-len\([^)]*\)\s*,")
    size_only = re.compile(r"key\s*=\s*lambda\s+\w+\s*:\s*-len\([^)]*\)\s*\)")

    check("the detector accepts the correct form",
          bool(tie_broken.search("ranked = sorted(g.items(), key=lambda kv: (-len(kv[1]), kv[0]))")),
          True)
    check("the detector rejects the form the bug had",
          bool(tie_broken.search("ranked = sorted(g.items(), key=lambda kv: -len(kv[1]))")),
          False)
    check("the detector recognises the bug's shape as such",
          bool(size_only.search("ranked = sorted(g.items(), key=lambda kv: -len(kv[1]))")),
          True)

    for name in ("cluster.py", "compile_map.py"):
        text = (analyzing / "scripts" / name).read_text(encoding="utf-8")
        check("%s ranks clusters on a tuple, so equal sizes are tie-broken" % name,
              bool(tie_broken.search(text)), True)
        check("%s has no size-only cluster sort left in it" % name,
              bool(size_only.search(text)), False)


# --------------------------------------------------------------------------- format truth

def test_format_truth(verdict, gates) -> None:
    """The two bugs where a present XML element was mistaken for the rendered value."""
    declared = verdict._declared(
        "/styles/Heading1 (style) name=heading 1 size=12pt bold=true color=#000000 "
        "spaceBefore=12pt spaceAfter=6pt leftIndent=36pt hangingIndent=18pt "
        "keepNext=true numId=3 ilvl=0 font.ascii=Book Antiqua font.hAnsi=Book Antiqua")
    check("verdict reads spacing", (declared.get("spaceBefore"), declared.get("spaceAfter")),
          ("12pt", "6pt"))
    check("verdict canonicalises indent and numbering",
          (declared.get("indent"), declared.get("hangingIndent"),
           declared.get("numId"), declared.get("numLevel")),
          ("36pt", "18pt", "3", "0"))
    check("verdict reads colour, keepNext and a multi-word Latin font",
          (declared.get("color"), declared.get("keepNext"), declared.get("font.latin")),
          ("#000000", "true", "Book Antiqua"))
    check("verdict vocabulary is wider than the old four-property tuple",
          set(("size", "bold", "italic", "align", "spaceBefore", "indent", "numId",
               "color", "keepNext", "font.latin")).issubset(set(verdict.PROPS)), True)

    xml = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           '<w:strike/><w:strike w:val="1"/><w:strike w:val="true"/>'
           '<w:strike w:val="0"/><w:strike w:val="false"/><w:strike w:val="off"/>'
           '</w:document>')
    check("OOXML on/off count excludes w:val=0/false/off",
          gates._count_ooxml_on(xml, "strike"), 3)
    check("boolean readback compares False as false", gates._same("False", "False"), True)
    check("boolean readback does not treat the string False as truthy",
          gates._same("True", "False"), False)


def test_partial_fallback_gates(gates) -> None:
    """One styled heading level must not hide another level that fell back to body text."""
    old_cli, old_gate, old_warn = gates.cli, gates.gate, gates.warn
    calls, warnings = [], []
    try:
        gates.cli = lambda *args: "Style Distribution:\n  heading 1: 2\n"
        gates.gate = lambda name, passed, detail="": calls.append((name, passed, detail))
        gates.warn = warnings.append
        log = ("WARN unrecognised block kind Header3 (2 block(s)): formatting loss\n"
               "WARN unrecognised block kind ListItem (4 block(s)): formatting loss\n"
               "WARN unrecognised block kind CodeBlock (1 block(s)): formatting loss\n")
        gates.gate_headings(Path("unused.docx"), log)
        gates.gate_block_kind_coverage(log)
    finally:
        gates.cli, gates.gate, gates.warn = old_cli, old_gate, old_warn

    check("a partial Header3 fallback fails even when Heading1 is styled",
          calls[0][1] if calls else None, False)
    check("the heading failure names the lost level",
          bool(calls and "Header3" in calls[0][2]), True)
    check("non-heading fallbacks enter the gate warning tally",
          len(warnings), 1)
    check("the fallback warning names every affected non-heading kind",
          bool(warnings and all(k in warnings[0] for k in ("CodeBlock", "ListItem"))), True)


def test_role_presence_policy(build_docx, gates) -> None:
    """Optional absence is visible but deliverable; section landmarks ignore casing."""
    old_gate, old_warn = gates.gate, gates.warn
    calls, warnings = [], []
    try:
        gates.gate = lambda name, passed, detail="": calls.append((name, passed, detail))
        gates.warn = lambda name, detail="": warnings.append((name, detail))
        gates.gate_roles(
            "ROLE author -> Tpl Author : 0 block(s) (optional)\n"
            "ROLE reference -> Tpl Reference : 2 block(s)\n",
            {"roles": [{"id": "author"}, {"id": "reference"}]})
    finally:
        gates.gate, gates.warn = old_gate, old_warn

    check("an absent optional role does not fail the required-role gate",
          calls[0][1] if calls else None, True)
    check("an absent optional role emits a named delivery warning",
          warnings[0][0] if warnings else None, "optional template fields omitted")
    check("the omission warning names the absent field",
          bool(warnings and "author" in warnings[0][1]), True)

    spec = {"styles": [], "roles": [{
        "id": "reference", "style": "Tpl Reference", "required": False,
        "match": {"block": "Para", "section": "^Tài liệu tham khảo"}}]}
    roles = build_docx.Roles(spec)
    ast = [
        {"t": "Header", "c": [1, ["", [], []], [{"t": "Str", "c": "TÀI"},
                                                     {"t": "Space"},
                                                     {"t": "Str", "c": "LIỆU"},
                                                     {"t": "Space"},
                                                     {"t": "Str", "c": "THAM"},
                                                     {"t": "Space"},
                                                     {"t": "Str", "c": "KHẢO"}]]},
        {"t": "Para", "c": [{"t": "Str", "c": "[1]"}, {"t": "Space"},
                                {"t": "Str", "c": "Reference"}]},
    ]
    roles.assign(ast)
    check("section selectors match Unicode headings case-insensitively",
          len(roles.claims["reference"]), 1)


def test_grader_role_style_scope(grade) -> None:
    """A14 covers required role styles, not every shared style repaired by restyle[]."""
    spec = {
        "styles": [
            {"id": "ListParagraph", "name": "List Paragraph", "exists": True},
            {"id": "TplAuthor", "name": "Tpl Author"},
            {"id": "TplReference", "name": "Tpl Reference"},
        ],
        "roles": [
            {"id": "author", "style": "Tpl Author", "required": False},
            {"id": "reference", "style": "Tpl Reference", "required": True},
        ],
    }
    check("grader requires usage only for styles reached by required roles",
          grade.required_role_style_ids(spec), {"TplReference"})


# --------------------------------------------------------------------------- capability prose

# Live surfaces only. Globs and not a hand-listed set, so a NEW file under `.claude/` is
# covered the day it is written -- a fixed list would have to be remembered, and the whole
# point of this check is that nobody remembered the last time.
#
# What is deliberately outside them: `experiments/skill-eval/skill-snapshot/` (the bundle the
# recorded A/B iterations were run against), `iteration-*/` run logs, and the archived design
# notes. Those are DATA about a past state. Editing them to agree with today's runtime would
# falsify the record of what the model was actually shown.
LIVE_SURFACES = (
    ".claude/agents/*.md",
    ".claude/skills/*/SKILL.md",
    ".claude/skills/*/references/*.md",
    ".claude/skills/*/scripts/*.py",
    "experiments/skill-eval/scripts/*.py",
)

# A claim that used to be true, stated as if it still were. Each of these is a NEGATIVE
# capability assertion -- the shape that goes stale when a script gains an ability, because
# nothing about gaining it touches the sentence.
STALE_MATH = re.compile(
    r"cannot write (?:real )?OMML"
    r"|cannot write formulas at all"
    r"|refused maths-bearing"
    r"|6 of 6",
    re.I)

# A stale claim is allowed to appear -- the history is worth keeping -- but only next to the
# thing that retracts it. These are the phrases this repo actually uses to do that, including
# `Incident`, which is `invariants.md`'s own convention for "what follows is a past
# measurement, not a present rule".
RETRACTED = re.compile(
    r"used to|old claim|until 2026|was wrong|does not reproduce|do not cite"
    r"|reverses|no longer|outlived|Incident|stopped being true|said for six days"
    r"|this entry|the exact opposite",
    re.I)

# Where the CURRENT capability has to be stated, not merely not-contradicted. These are the
# five places the migration note counts, plus the grader that turned out to be the sixth.
MUST_STATE_MATH = (
    ".claude/agents/docx.md",
    ".claude/skills/building-docx-from-template/SKILL.md",
    ".claude/skills/building-docx-from-template/references/invariants.md",
    ".claude/skills/building-docx-from-template/scripts/gates.py",
    ".claude/skills/building-docx-from-template/scripts/build_docx.py",
    "experiments/skill-eval/scripts/grade.py",
)
CURRENT_MATH = re.compile(r"->\s*OMML|--type equation|real OMML", re.I)

# The paired limitation. A capability stated without its boundary is how `--allow-math-loss`
# got reached for by reflex, so the three prose surfaces must name the one construct that
# still has no path through.
MUST_STATE_TAG = (
    ".claude/agents/docx.md",
    ".claude/skills/building-docx-from-template/SKILL.md",
    ".claude/skills/building-docx-from-template/references/invariants.md",
)
TAG_LIMIT = re.compile(r"\\tag")

WINDOW = 6      # lines either side; `invariants.md` puts its retraction 5 lines above


def test_capability_claims(root: Path) -> None:
    """No live surface may assert a capability the runtime no longer has, or hide one it does.

    This is the check the math desync had no equivalent of. The claim "officecli cannot write
    OMML" lived in five places -- six, counting `grade.py` -- and when the writer gained
    `add --type equation` on 2026-08-16, changing the script was not the end of the job.
    Nothing noticed for a day, because invariants 5's question ("which gate would see it?")
    has no answer for prose: every gate kept passing, since no predicate ever read the
    sentences.

    So this reads the sentences. Three rules, and none of them is "the word OMML appears":

      1. a stale NEGATIVE claim may appear only within %d lines of something that retracts it
      2. the surfaces that own the claim must state the CURRENT capability
      3. and must name the limitation that goes with it, or the capability reads unbounded
    """ % WINDOW
    # Rule 1's detector, exercised both ways first. A pattern check that silently stops
    # matching is indistinguishable from a passing test.
    check("the stale-claim detector fires on a bare stale claim",
          bool(STALE_MATH.search("This pipeline cannot write OMML.")), True)
    check("the stale-claim detector ignores ordinary prose",
          bool(STALE_MATH.search("The writer emits structured equations.")), False)
    check("the retraction detector fires on a retraction",
          bool(RETRACTED.search("-- until 2026-08-16 this file said otherwise")), True)
    check("the retraction detector ignores ordinary prose",
          bool(RETRACTED.search("The writer emits structured equations.")), False)

    surfaces = sorted({p for pattern in LIVE_SURFACES for p in root.glob(pattern)})
    check("the live surface set is not empty", bool(surfaces), True)

    unretracted = []
    for path in surfaces:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, line in enumerate(lines):
            if not STALE_MATH.search(line):
                continue
            near = "\n".join(lines[max(0, i - WINDOW):i + WINDOW + 1])
            if not RETRACTED.search(near):
                unretracted.append("%s:%d  %s" % (path.relative_to(root), i + 1,
                                                  line.strip()[:80]))
    check("every stale maths claim on a live surface carries its retraction%s"
          % ("" if not unretracted else " -- " + "; ".join(unretracted)),
          unretracted, [])

    silent = [p for p in MUST_STATE_MATH
              if not CURRENT_MATH.search((root / p).read_text(encoding="utf-8",
                                                             errors="replace"))]
    check("every surface that owns the maths claim states the current capability%s"
          % ("" if not silent else " -- missing in " + ", ".join(silent)), silent, [])

    unbounded = [p for p in MUST_STATE_TAG
                 if not TAG_LIMIT.search((root / p).read_text(encoding="utf-8",
                                                              errors="replace"))]
    check("every surface that claims maths also names the \\tag limitation%s"
          % ("" if not unbounded else " -- missing in " + ", ".join(unbounded)), unbounded, [])


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    args = parser.parse_args()
    skills = resolve_skills(args.skills)

    print("test_units  skills=%s" % skills.root)
    print("\n_one_record_per_line (survey.py) -- newline inside a quoted TSV field")
    test_one_record_per_line(load(skills.survey))
    print("\ncluster ranking -- equal-sized clusters must not depend on dict order")
    test_cluster_ranking_is_tie_broken(skills.analyzing)

    print("\nformat truth -- full verdict vocabulary and OOXML boolean semantics")
    gates = load(skills.building / "scripts" / "gates.py")
    test_format_truth(load(skills.analyzing / "scripts" / "verdict.py"), gates)

    print("\nformatting fallback gates -- partial headings and non-heading losses")
    test_partial_fallback_gates(gates)

    print("\nrole presence policy -- optional omission and section case folding")
    test_role_presence_policy(load(skills.building / "scripts" / "build_docx.py"), gates)

    print("\ngrader scope -- restyled shared styles may legitimately be unused")
    test_grader_role_style_scope(load(ROOT / "experiments/skill-eval/scripts/grade.py"))

    print("\ncapability claims -- prose that outlived the runtime it describes")
    test_capability_claims(ROOT)

    print("\ntest_units: %s" % ("all checks pass" if not FAILURES
                                else "%d FAILED: %s" % (len(FAILURES), ", ".join(FAILURES))))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
