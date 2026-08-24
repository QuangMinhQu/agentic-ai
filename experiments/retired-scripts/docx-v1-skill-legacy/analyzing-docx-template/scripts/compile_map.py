#!/usr/bin/env python3
"""Compile pick.json into <template>.map.json -- compile, stamp, dry-run, validate.

Usage: compile_map.py --tpl TPL [--content CONTENT.md]
   or: compile_map.py TPL EVIDENCE_DIR CANDIDATE BUILD_DOCX_PY [CONTENT_MD]

The first form derives the evidence dir, the candidate path, `build_docx.py` and the map path
from the template, and promotes the candidate to `<template>.map.json` once it validates.

This is a script, not a block to transcribe, and the stamp records its own sha256. A
retyped compiler cannot produce that sha, so a map compiled by a paraphrased copy is
detectable downstream instead of merely discouraged. Earned 2026-08-10: a model retyped
the pasted block and silently dropped four checks, including every WARN; the run then
reported MAP OK on a map that destroyed the document's whole heading hierarchy.

The validators below are predicates over the CLAIM RECORD that build_docx.py emits --
which block index, of which type, each role actually claimed, in the template's own
round-trip and in real content. A scalar count cannot separate "matched what it was
written for" from "swallowed the document"; the record can, and a check added later reads
data that is already there rather than needing a new measurement pass.
"""
import json, sys, os, re, subprocess, hashlib, datetime, collections, tempfile, shutil, zipfile, unicodedata

from verdict import _declared as parse_style_declaration

PROMOTE = ""   # set by the --tpl form: where a map that survives validation is moved to


def _resolve():
    """Both call shapes: the positional one, and `--tpl` which derives the other four.

    The pasted block this replaces opened with
    `: "${TPL:?set TPL in step 1 and run the steps in one shell}"` -- and opencode gives each
    bash call a FRESH shell, so on 2026-08-13 `$TPL` was empty by the second command and the
    run never reached this script at all. Deriving the paths here removes the requirement
    that a variable survive between tool calls; the positional form still works unchanged for
    anyone who has the five paths in hand.
    """
    global PROMOTE
    argv = sys.argv[1:]
    if not argv or not argv[0].startswith("--"):
        if len(argv) < 4:
            sys.exit("usage: compile_map.py --tpl TPL [--content CONTENT.md]\n"
                     "   or: compile_map.py TPL EVIDENCE_DIR CANDIDATE BUILD_DOCX_PY "
                     "[CONTENT_MD]")
        return argv[0], argv[1], argv[2], argv[3], (argv[4] if len(argv) > 4 else "")

    import argparse
    ap = argparse.ArgumentParser(description="compile pick.json into <template>.map.json")
    ap.add_argument("--tpl", required=True)
    ap.add_argument("--content", default="",
                    help="a real content .md, if the task supplied one. Without it every "
                         "selector the template does not answer is reported UNVERIFIED.")
    ap.add_argument("--evidence", default="")
    ap.add_argument("--builder", default="",
                    help="build_docx.py -- the dry-run runs THE BUILD ITSELF in --roles-only "
                         "mode, never a copy of its matcher")
    a = ap.parse_args(argv)

    ev = a.evidence or os.path.splitext(a.tpl)[0] + ".evidence"
    builder = a.builder
    if not builder:
        here = os.path.dirname(os.path.abspath(__file__))
        builder = os.path.join(here, os.pardir, os.pardir,
                               "building-docx-from-template", "scripts", "build_docx.py")
        builder = os.path.normpath(builder)
    if not os.path.isfile(builder):
        sys.exit("STOP: cannot find build_docx.py (looked at %s). Pass --builder <path>."
                 % builder)
    if not os.path.isdir(ev):
        sys.exit("STOP: %s does not exist -- run survey.py --tpl %s first (steps 1-4)."
                 % (ev, a.tpl))
    preflight = os.path.join(ev, "preflight.json")
    if os.path.isfile(preflight):
        state = json.load(open(preflight, encoding="utf-8"))
        if state.get("status") not in (None, "ok"):
            sys.exit("PICK REFUSED: template preflight is %s, so compiling a semantic role "
                     "map would turn malformed or degenerate measurements into a trusted "
                     "contract. Repair/re-save the template and run survey.py again."
                     % state.get("status"))
    PROMOTE = os.path.splitext(a.tpl)[0] + ".map.json"
    return a.tpl, ev, os.path.join(ev, "map.candidate.json"), builder, a.content



# A role style may carry exactly what officecli will actually write onto a paragraph style --
# a fact about the writer, so it is MEASURED (see `probe_vocabulary`) rather than typed.
#
# It used to be typed, as `GEOM = [size align indent spaceBefore spaceAfter hangingIndent
# firstLineIndent rightIndent]` and `BOOL = [bold italic]`, under the comment "everything a
# cluster carries beyond these -- colour, font.*, size.cs, lineRule, lineSpacing -- is
# deliberately dropped: ... export noise or not expressible on a paragraph style". Measured
# 2026-08-16: officecli writes `lineSpacing` and `lineRule` on a style perfectly well, the
# template that sentence was written against sets `lineSpacing=1.3pt lineRule=atLeast` on
# every one of its clusters, and the delivered document therefore came out with default
# leading -- visibly looser author and affiliation blocks -- while `role styles match the map`
# passed, because the map had dropped the property too. A hand-typed vocabulary encodes a
# belief about the writer; a probe of the writer settles it.
#
# Two exclusions are POLICY and never reach the probe, because officecli would accept both:
#   font*        a role style never names a typeface (invariants 2); the template's own
#                `Normal` supplies it, and putting one here would introduce a face the
#                template never had.
#   identity     id/name/type/basedOn/next/linked and the gallery flags are the style's
#                bookkeeping, not the typography a cluster measured. `numId`/`ilvl` are
#                Word's numbering machinery -- a NEW role that seizes it renumbers the
#                document. A `restyle[]` may restore the measured numPr on the template's own
#                existing heading; the delivery gate rejects typed-prefix + numPr double
#                numbering. `outlineLvl` owns TOC membership; see STRUCTURAL.
IDENTITY = {"id", "name", "type", "basedOn", "next", "linked", "qFormat", "uiPriority",
            "semiHidden", "unhideWhenUsed", "locked", "customStyle", "numId", "ilvl",
            "numLevel",
            "outlineLvl"}


def probe_vocabulary(candidates):
    """Which of these measured properties officecli will actually put on a paragraph style.

    Asked by DOING it, not by reading `officecli help docx style`, because that help is
    provably incomplete in both directions. Measured 2026-08-16: `hangingIndent` is absent
    from the help and works; `indent` is absent from the help and is rejected outright
    (`UNSUPPORTED props: indent` -- it has to be spelled `leftIndent`); `lineSpacing` and
    `lineRule` are both documented `[add/set/get]` under a compiler comment claiming they were
    "not expressible on a paragraph style", which is how the template's 1.3pt leading got
    dropped from every role in the first place.

    So: make a scratch document, try each property with the value the template actually
    measured, and keep the ones that read back. A vocabulary that is probed cannot drift from
    the writer, cannot be widened by a doc fix, and needs no maintenance when officecli
    changes -- and the probe costs one temp file and one call per DISTINCT property name in
    the picked clusters, which is a dozen or so, not the whole schema.

    Returns (geom, bool, rejected) -- rejected maps a property to officecli's own refusal, so
    the map can carry the reason rather than an unexplained absence.
    """
    scratch = os.path.join(tempfile.mkdtemp(prefix="mapvocab-"), "probe.docx")
    geom, boolean, rejected = [], [], {}
    try:
        subprocess.run(["officecli", "create", scratch], capture_output=True, text=True)
        subprocess.run(["officecli", "add", scratch, "/styles", "--type", "style",
                        "--prop", "id=Probe", "--prop", "name=Probe",
                        "--prop", "type=paragraph"], capture_output=True, text=True)
        for key, value in candidates:
            wire = RENAME.get(key, key)
            got = subprocess.run(["officecli", "set", scratch, "/styles/Probe",
                                  "--prop", "%s=%s" % (wire, value)],
                                 capture_output=True, text=True)
            said = (got.stdout + got.stderr).strip()
            if got.returncode != 0 or "UNSUPPORTED" in said or "not supported" in said:
                rejected[key] = (said.splitlines() or ["refused"])[-1][:120]
                continue
            (boolean if value == "True" else geom).append(key)
    finally:
        subprocess.run(["officecli", "close", scratch], capture_output=True)
        shutil.rmtree(os.path.dirname(scratch), ignore_errors=True)
    return geom, boolean, rejected


# `indent` is the name the PARAGRAPH schema reports and `leftIndent` is the name the STYLE
# schema accepts for the same thing; officecli rejects `indent` on a style outright. The map
# keeps the measured spelling and the writer renames on the way out, so `measured` and the map
# stay comparable.
RENAME = {"indent": "leftIndent"}
# The cluster record spells a few properties the way the PARAGRAPH schema does. Only names
# that differ are listed; anything not here must match the style schema exactly, so a typo
# lands as "dropped and reported" rather than as a silently mis-set property.
CLUSTER_ALIAS = {"smallcaps": "smallCaps", "shd": "shading"}

# Blocks whose type already carries meaning Word models itself. Wrapping one in a
# custom-style Div replaces that meaning: a Header stops being a heading (no outline level,
# gone from the TOC), a Table's caption/keep-with rules go with it. A role may still claim
# them -- but only by naming the type, never as a side effect of a loose selector.
STRUCTURAL = {"Header", "Table"}
# Lua's letter classes are BYTE classes. On any corpus with diacritics they match the ASCII
# prefix of a multi-byte character and stop, so the selector silently covers part of the
# corpus. %d %s %p are ASCII concepts anyway and stay legal.
BYTE_CLASS = re.compile(r"%[aAuUlLwW]")


# A cluster record is `k=v` pairs joined by single spaces, and a value may itself contain
# spaces -- `font.cs=Times New Roman`. Splitting on whitespace turns that into the phantom
# keys `New` and `Roman`; they were harmless while the vocabulary was eight typed names that
# could not collide, but a vocabulary read from the schema must not be fed junk. Split on the
# ` key=` boundary instead, so a value keeps whatever spaces it had.
RECORD_ITEM = re.compile(r"(?:^|\s)([A-Za-z][A-Za-z0-9.]*)=")


def record_items(record):
    """`lineRule=atLeast font.cs=Times New Roman` -> [(lineRule, atLeast), (font.cs, ...)]."""
    found = list(RECORD_ITEM.finditer(record))
    return [(m.group(1),
             record[m.end():(found[i + 1].start() if i + 1 < len(found) else len(record))]
             .strip())
            for i, m in enumerate(found)]


def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else p.encode())
    return h.hexdigest()[:16]


class Ctx:
    """One compile run -- and the only thing a phase hands the next.

    What it replaces: 63 module-level names crossing the phase boundaries of a flat
    script. That is what made this file unreviewable, and what made splitting it risky --
    nothing said which phase produced a name or which later phase depended on it. Every
    field below is written by exactly one phase, and each phase opens by reading what it
    needs and closes by writing what it produced, so the answer is in two lines rather
    than in the reader's head.

    `__slots__` on purpose: a typo in `ctx.styels` is an AttributeError here, where a
    plain object would have accepted the write and left the real field untouched -- the
    silent-wrong-answer shape this whole pipeline keeps being bitten by.
    """

    __slots__ = (
        "tpl", "EV", "cand", "filt", "content", "doc", "picks", "skipped", "clusters",
        "candidates", "policy", "pick_raw", "clust_raw", "overrides", "GEOM", "BOOL",
        "REFUSED", "WAIVED", "tpl_names", "tpl_style_id", "styles", "roles", "warn",
        "cluster_texts", "head", "verdict", "body", "tpl_run", "con_run", "tpl_hits",
        "con_hits", "solo", "blind", "corpus_non_ascii", "bad", "is_fallback", "selects_own",
        "claimed", "real")

    def __init__(self):
        for name in self.__slots__:
            setattr(self, name, None)


def load_inputs(ctx):
    """Read the two files step 5 and step 4 left, and refuse early if either is unusable.

    Every rejection here names the step that was meant to write the file. A traceback
    reads as "the tool is broken", and a model that believes that goes off to re-measure
    the template instead of fixing a missing comma -- measured 2026-08-13.
    """
    EV = ctx.EV


    pickf, clustf = os.path.join(EV, "pick.json"), os.path.join(EV, "clusters.tsv")
    # Every way in here is a file a step before this one was supposed to write, and each absence
    # has its own fix. Measured 2026-08-13: a model wrote `pick.json` with a missing comma and
    # this script answered with a nine-line Python traceback ending in
    # `JSONDecodeError: Expecting ',' delimiter: line 82 column 64`. The information was there and
    # the shape was wrong: a stack trace reads as "the tool is broken", not "your file has a typo
    # on line 82", and the model went off to re-measure the template instead of fixing the comma.
    if not os.path.isfile(pickf):
        sys.exit("PICK REJECT: %s does not exist -- step 5 has not been done. Write it (the "
                 "schema is in references/map-compiler.md), then re-run this command." % pickf)
    if not os.path.isfile(clustf):
        sys.exit("STOP: %s does not exist -- run `survey.py --tpl <template.docx>` first; its "
                 "step 4 writes it." % clustf)
    pick_raw, clust_raw = open(pickf, "rb").read(), open(clustf, "rb").read()
    try:
        doc = json.loads(pick_raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        sys.exit("PICK REJECT: %s is not valid UTF-8 (%s). Rewrite the file." % (pickf, exc))
    except json.JSONDecodeError as exc:
        lines = pick_raw.decode("utf-8", "replace").splitlines()
        bad = lines[exc.lineno - 1] if 0 < exc.lineno <= len(lines) else ""
        sys.exit("PICK REJECT: %s is not valid JSON -- %s at line %d, column %d.\n"
                 "  %s\n  %s^\n"
                 "  -> fix that line and re-run. Nothing was compiled, and no map was written."
                 % (pickf, exc.msg, exc.lineno, exc.colno, bad.rstrip(),
                    " " * max(exc.colno - 1, 0)))
    picks = doc if isinstance(doc, list) else doc.get("roles", [])
    if not ctx.content:
        implicit = [p.get("id", "<unnamed>") for p in picks if "required" not in p]
        if implicit:
            sys.exit("PICK REJECT: analyse-only maps must state `required` explicitly for "
                     "every role; missing on: %s. With no content corpus, defaulting to true "
                     "turns an absent optional field into a future delivery failure, while "
                     "defaulting to false can hide a dead selector. Decide from the template's "
                     "document family: true means every valid document has the field; false "
                     "means it may be omitted and the build will WARN."
                     % ", ".join(implicit))
    # A skip entry names one cluster (`cluster: 7`) or several (`clusters: [7, 8, 9]`) that share
    # one reason. The group form exists because the rule being enforced is "no cluster is
    # silently unaccounted for", not "one paragraph of prose per cluster": measured 2026-08-11,
    # the Springer instruction template has 90 clusters carrying real text and 69 of them are
    # single paragraphs with their own ad-hoc indent -- a document formatted by hand, paragraph
    # by paragraph, with no style system below the front matter. Eighty copies of one sentence
    # would be noise pretending to be an audit. A group still names every cluster it covers, so
    # nothing goes unlisted, and a reason that cannot honestly cover its group is still a lie
    # whichever form it is written in.
    skipped = {}
    if not isinstance(doc, list):
        for s in doc.get("skipped", []):
            ids = s.get("clusters") if isinstance(s.get("clusters"), list) else [s.get("cluster")]
            for cid in ids:
                if cid is None:
                    continue
                if cid in skipped:
                    sys.exit("PICK REJECT: cluster #%s is listed in `skipped` twice.\n  -> return "
                             "to step 5 and keep one reason per cluster." % cid)
                skipped[cid] = s.get("why", "")

    # clusters.tsv: n \t paragraphs \t in_table \t real_text \t record   (written by step 4)
    clusters = {}
    for line in clust_raw.decode("utf-8").splitlines():
        f = line.split("\t")
        if len(f) >= 5:
            clusters[int(f[0])] = {"n": int(f[1]), "real": int(f[3]), "rec": f[4],
                                   "fp": f[5] if len(f) >= 6 else ""}

    # The vocabulary is probed against exactly the properties the PICKED clusters carry -- the
    # only ones that can reach a role style -- with the value the template measured, so a property
    # officecli accepts in general but refuses at this value is caught here rather than in the
    # build. `font*` never reaches the probe: invariants 2 settles it before officecli gets a say.
    candidates = {}
    restyle_candidates = {}
    for p in picks:
        g = clusters.get(p.get("cluster")) if "cluster" in p else None
        if g:
            for k, v in record_items(g["rec"]):
                candidates.setdefault(CLUSTER_ALIAS.get(k, k), v)
    # A `restyle` entry copies from `style-overrides.json` rather than from a cluster -- headings
    # are never clustered, because cluster.py only groups paragraphs on `Normal`. Its properties
    # have to reach the probe too, or the vocabulary would not contain them and the repair would
    # compile to an empty style.
    _ov_file = os.path.join(EV, "style-overrides.json")
    overrides = (json.load(open(_ov_file, encoding="utf-8"))
                  if os.path.isfile(_ov_file) else {})
    for _entry in (doc.get("restyle", []) if isinstance(doc, dict) else []):
        for _prop, _found in ((overrides.get(_entry.get("style", ""), {}).get("props")) or {}).items():
            _key = CLUSTER_ALIAS.get(_prop, _prop)
            candidates.setdefault(_key, _found["value"])
            restyle_candidates.setdefault(_key, _found["value"])
    # Fonts remain forbidden on NEW role styles.  A restyle edits an EXISTING template style,
    # however, and invariants 2 explicitly permits retaining the template author's own font
    # there.  Keep that distinction in data; the role-style loop below still drops all fonts.
    policy = {k: "invariants 2 -- a new role style never names a typeface" for k in candidates
              if k.startswith("font") and k not in restyle_candidates}
    policy.update({k: "the style's own bookkeeping, not typography the cluster measured"
                   for k in candidates if k in IDENTITY and
                   not (k in {"numId", "numLevel"} and k in restyle_candidates)})

    ctx.doc = doc
    ctx.picks = picks
    ctx.skipped = skipped
    ctx.clusters = clusters
    ctx.candidates = candidates
    ctx.policy = policy
    ctx.pick_raw = pick_raw
    ctx.clust_raw = clust_raw
    ctx.overrides = overrides


def probe_writer_vocabulary(ctx):
    """Ask officecli which measured properties it will actually put on a paragraph style.

    Probed rather than typed: a hand-written vocabulary encodes a belief about the writer,
    and that belief is what dropped the template's 1.3pt leading from every role.
    """
    candidates, policy = ctx.candidates, ctx.policy

    GEOM, BOOL, REFUSED = probe_vocabulary([(k, v) for k, v in candidates.items()
                                            if k not in policy])
    WAIVED = dict(policy)
    WAIVED.update({k: "officecli refused it on a style: %s" % why for k, why in REFUSED.items()})
    if candidates and not (GEOM or BOOL):
        sys.exit("STOP: officecli accepted none of the %d measured propert(ies) on a scratch "
                 "style, so nothing could be compiled. Is officecli on PATH and working?"
                 % len(candidates))

    ctx.GEOM, ctx.BOOL, ctx.REFUSED, ctx.WAIVED = GEOM, BOOL, REFUSED, WAIVED


def compile_styles_and_roles(ctx):
    """Turn each pick into a style definition plus a role, copying geometry, never retyping it.

    Hands on `cluster_texts` and `head` as well as data: both are closures over the evidence
    ledger that validation needs, and passing them keeps the ledger read in one place.
    """
    tpl = ctx.tpl
    EV = ctx.EV
    picks = ctx.picks
    clusters = ctx.clusters
    GEOM = ctx.GEOM
    BOOL = ctx.BOOL


    # ---- COMPILE: geometry is copied, never retyped ----------------------------
    tpl_names = set()
    # name -> the template's REAL styleId. A restyle must address the style Word actually has:
    # `w:name="heading 1"` lives at `styleId="Heading1"`, and deriving the id by stripping spaces
    # gives `heading1`, which officecli rejects and which would then be written into the document
    # as a dangling reference. styles.tsv carries the data path, so the id is read, never guessed.
    tpl_style_id = {}
    for line in open(os.path.join(EV, "styles.tsv"), encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if len(f) >= 3:
            tpl_names.add(f[2].strip('"'))
            tpl_style_id[f[2].strip('"')] = f[0].rsplit("/", 1)[-1]


    def cluster_texts():
        """cluster number -> the texts of the paragraphs in it.

        Recomputed from `paragraphs.tsv` with cluster.py's own grouping rule, because
        `clusters.tsv` keeps the record and the counts but not which paragraphs produced them.
        """
        source = os.path.join(EV, "paragraphs.tsv")
        if not os.path.isfile(source):
            return {}
        groups = collections.OrderedDict()
        for line in open(source, encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if len(f) < 4 or f[1] != "[Normal]":
                continue
            rec = " ".join(x for x in f[3:] if not x.endswith("="))
            if rec:
                groups.setdefault(rec, []).append(f[2].strip('"'))
        # Tie-broken by the record, exactly as cluster.py:61 does it. Until 2026-08-17 this sort
        # had only `-len(...)`, so two clusters with the same paragraph count ranked in dict order
        # here and in record order there -- and then `cluster_texts()[n]` was not cluster #n. The
        # symptom would have been claim text and `why` lines attributed to the wrong cluster
        # number, which is the one thing a human reviewing this map has to trust.
        ranked = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        return {n: texts for n, (_, texts) in enumerate(ranked, 1)}


    def head(text, n=24):
        """A comparable prefix. Both sides of the comparison are already truncated -- the TSV
        with `…`, the CLAIM line by the builder -- so only a short head is safe to compare, and
        NFC because officecli reports NFC while pandoc's markdown is inconsistently normalised."""
        return unicodedata.normalize("NFC", (text or "").strip().strip('"').rstrip("…"))[:n]


    def default_style_names(path):
        """The names of the document's DEFAULT paragraph style (`w:default="1"`).

        Read from the template rather than guessed, because the default is not always called
        `Normal` -- a localized or converted template can name it anything, and `Normal` can exist
        as an ordinary style beside it. Both the styleId and the display name are returned: a role
        may spell it either way.
        """
        found, sid_out = set(), None
        try:
            with zipfile.ZipFile(path) as archive:
                xml = archive.read("word/styles.xml").decode("utf-8", "replace")
        except (KeyError, OSError, zipfile.BadZipFile):
            return found, sid_out
        for m in re.finditer(r"<w:style\b[^>]*>.*?</w:style>", xml, re.S):
            block = m.group(0)
            if 'w:type="paragraph"' not in block or 'w:default="1"' not in block:
                continue
            sid = re.search(r'w:styleId="([^"]+)"', block)
            name = re.search(r'<w:name\s+w:val="([^"]+)"', block)
            found |= {g.group(1) for g in (sid, name) if g}
            sid_out = sid_out or (sid.group(1) if sid else None)
        return found, sid_out


    DEFAULT_STYLES, DEFAULT_ID = default_style_names(tpl)
    # Every role style inherits from the document's DEFAULT paragraph style, which is where the
    # template keeps its font and base size -- that inheritance is why a role style never declares
    # a font (invariants 2). The id was hard-coded to `Normal`, which is true of most templates and
    # not of all: a German Word file names it `Standard`. Measured 2026-08-17 on a template renamed
    # that way -- officecli accepted `basedOn=Normal` and wrote `<w:basedOn w:val="Standard-less"/>`
    # as a DANGLING reference, so every role style silently fell through to docDefaults (Calibri
    # here) instead of the template's own face. `gate_dangling` reads `w:pStyle` in document.xml and
    # never looks at `w:basedOn` in styles.xml, so nothing saw it. Read the id; fall back to
    # `Normal` only when the template declares no default at all.
    BASED_ON = DEFAULT_ID or "Normal"

    styles, roles, warn = [], [], []
    for p in picks:
        # A role pointing at the document's DEFAULT style cannot change anything: every paragraph
        # the build writes is already on it, so the role applies a style the paragraph has, throws
        # the cluster's geometry away, and the map does nothing at all. Measured 2026-08-16 on
        # Haiku 4.5, analysing style_format_template with no content corpus: it wrote two roles,
        # both `"style": "Normal"`, and the compiler answered MAP OK with `styles: []`. Every gate
        # downstream then passed on a document that had been flattened, because a map that creates
        # no style is indistinguishable from one whose styles all matched. This is not a judgement
        # about which roles are right -- it is the one style that is provably a no-op.
        if p["style"] in DEFAULT_STYLES:
            sys.exit("PICK REJECT: role %r points at %r, which is this template's DEFAULT "
                     "paragraph style -- every paragraph already has it, so the role would apply "
                     "nothing and cluster #%s's geometry would be discarded.\n"
                     "  -> return to step 5: give the role a NEW style name (`Tpl Reference`, "
                     "`Tpl Body`), which is what puts the measured geometry in the document. Only "
                     "name a style the template already defines when you mean that style's own "
                     "definition, and never the default one."
                     % (p["id"], p["style"], p.get("cluster", "?")))
        # A style the template ALREADY defines cannot be created, only reached. Emit no
        # styles[] entry: the role points straight at it and PREP leaves it alone.
        if p["style"] in tpl_names:
            if "cluster" in p:
                warn.append("role %r reuses the template's own style %r, so cluster #%s "
                            "contributes no geometry -- the template's definition wins"
                            % (p["id"], p["style"], p["cluster"]))
            roles.append({k: p[k] for k in ("id", "style", "match", "as", "required", "why")
                          if k in p})
            continue
        # Two roles may share ONE new style, provided only one of them measures it. Two roles
        # that are the same typography in two languages -- a Vietnamese and an English keyword
        # line, a figure and a table caption -- are one style and two claim records, and forcing
        # them apart would put two identical <w:style> elements in the delivered document.
        # Measured 2026-08-11 while curating style_format_template: the alternative was four
        # styles for two looks. The second role may not carry a `cluster`, because two
        # measurements of one style is the ambiguity this whole file exists to remove.
        already = next((x for x in styles if x["name"] == p["style"]), None)
        if already is not None:
            if "cluster" in p:
                g = clusters.get(p["cluster"])
                measured = ("cluster #%d, %d paragraphs: %s" % (p["cluster"], g["n"], g["rec"])
                            if g else None)
                if measured != already.get("measured"):
                    sys.exit("PICK REJECT: role %r reuses style %r, which role %r already "
                             "measured from a different cluster.\n  -> return to step 5: drop "
                             "the `cluster` from the second role if they are one style, or give "
                             "the second role its own style name if they are two."
                             % (p["id"], p["style"], already.get("_first_role", "an earlier role")))
            roles.append({k: p[k] for k in ("id", "style", "match", "as", "required", "why")
                          if k in p})
            continue

        s = {"id": re.sub(r"[^A-Za-z0-9]", "", p["style"]), "name": p["style"], "basedOn": BASED_ON,
             "_first_role": p["id"]}
        if "cluster" in p:
            g = clusters.get(p["cluster"])
            if not g:
                sys.exit("PICK REJECT: cluster #%s is not in clusters.tsv\n  -> return to step 4"
                         % p["cluster"])
            # A cluster NUMBER is a rank, and ranks move when the measurement changes. The
            # fingerprint printed beside it identifies the cluster by what it IS, so a `pick.json`
            # that carries one is checked rather than trusted. Measured 2026-08-16: widening the
            # survey by one property moved the figure-caption cluster from #15 to #14, and a
            # curated pick saying `"cluster": 15` compiled a body cluster's geometry into the
            # caption style. It was caught by an unrelated rule; nothing was looking for it.
            if p.get("fingerprint") and g.get("fp") and p["fingerprint"] != g["fp"]:
                owner = next((n for n, c in clusters.items()
                              if c.get("fp") == p["fingerprint"]), None)
                sys.exit("PICK REJECT: role %r names cluster #%s with fingerprint %r, but #%s now "
                         "fingerprints %r -- the clusters were renumbered since this pick was "
                         "written, so this role would take the WRONG geometry.\n  %s"
                         % (p["id"], p["cluster"], p["fingerprint"], p["cluster"], g["fp"],
                            "-> the cluster you meant is now #%d; update the pick." % owner
                            if owner else
                            "-> that fingerprint is in no cluster now: re-read the ranked list "
                            "from step 4 and pick again."))
            for k, v in record_items(g["rec"]):
                k = CLUSTER_ALIAS.get(k, k)
                # New role styles inherit the template's font and never seize its numbering.
                # Those two are legal only in `restyle[]`, which edits the template's own
                # existing style and is checked against its own paragraph majority.
                if k.startswith("font") or k in {"numId", "numLevel", "ilvl"}:
                    continue
                if k in GEOM:
                    # officecli refuses a negative indent -- `Invalid 'spacing' value '-0.2'` --
                    # and refuses it inside a batch, which rolls the WHOLE build back. OOXML
                    # allows it, so this is the writer's limit, not the format's, and the
                    # compiler is where a measurement becomes a contract the writer can keep.
                    # Clamping here (rather than in the build) keeps the map and the delivered
                    # document in agreement, so the role-styles gate still means something; the
                    # original number survives verbatim in `measured` below, so nothing is lost
                    # quietly. Measured 2026-08-11 on no_style_format_template, whose every body
                    # cluster carries indent=-0.2pt -- 4 twips, from hand-formatting.
                    if re.fullmatch(r"-\s*[0-9.]+\s*[a-z]*", v.strip()):
                        warn.append("cluster #%d declares %s=%s; officecli cannot write a "
                                    "negative length and rejects the whole batch, so it is "
                                    "clamped to 0. The measurement is kept verbatim in "
                                    "`measured`." % (p["cluster"], k, v))
                        v = "0pt"
                    s[k] = v
                elif k in BOOL and v == "True":
                    s[k] = True
            s["measured"] = "cluster #%d, %d paragraphs: %s" % (p["cluster"], g["n"], g["rec"])
            if not (set(GEOM) | set(BOOL)) & set(s):
                warn.append("cluster #%d contributed no usable geometry" % p["cluster"])
        styles.append(s)
        r = {"id": p["id"], "style": p["style"], "match": p["match"]}
        for k in ("as", "required", "why"):
            if k in p:
                r[k] = p[k]
        roles.append(r)

    ctx.tpl_names = tpl_names
    ctx.tpl_style_id = tpl_style_id
    ctx.styles = styles
    ctx.roles = roles
    ctx.warn = warn
    ctx.cluster_texts = cluster_texts
    ctx.head = head


def apply_restyle(ctx):
    """Repair a template style whose own definition contradicts what its paragraphs measure.
    """
    EV = ctx.EV
    doc = ctx.doc
    GEOM = ctx.GEOM
    BOOL = ctx.BOOL
    styles = ctx.styles
    warn = ctx.warn
    tpl_names = ctx.tpl_names
    tpl_style_id = ctx.tpl_style_id
    overrides = ctx.overrides


    verdict = json.load(open(os.path.join(EV, "verdict.json"), encoding="utf-8"))

    # ---- RESTYLE: repair a template style whose own definition is fiction ------
    #
    # A style the template already defines is normally left exactly as the template has it, on the
    # ground that "its own definition is the one the template's author chose". For a style the
    # verdict marks CONTRADICTED that ground is measurably false: `heading 1` declares 18pt and 9
    # of its own 11 paragraphs set 13pt, so what the author chose is 13pt and the 18pt is a
    # leftover they overrode everywhere. The map could not reach it -- roles only create styles --
    # so the delivered headings came out 38% larger than the template's, through GATE PASS, on
    # every build of such a template.
    #
    # A `restyle` entry corrects that ONE style, in the output's copy, to what the template's own
    # paragraphs measure. It is not a role: no selector, nothing matched, nothing claimed. It goes
    # through `pick.json` rather than happening automatically because rewriting a built-in style is
    # a decision, and a decision belongs in the file that records decisions, with a `why`, compiled
    # and stamped like every other one.
    #
    # `set`, never `add` -- measured: officecli updates an existing style in place, keeps
    # `outlineLvl` (so the heading stays in the outline and the TOC) and leaves numbering alone.
    # The "already exists" failure that motivated the leave-it-alone rule is a property of `add`.
    tploverrides = overrides
    restyled = doc.get("restyle", []) if isinstance(doc, dict) else []
    for entry in restyled:
        name = entry.get("style")
        if not name:
            sys.exit("PICK REJECT: a `restyle` entry has no `style`.\n  -> name the template style "
                     "to repair, e.g. {\"style\": \"heading 1\", \"why\": \"…\"}")
        if name not in tpl_names:
            sys.exit("PICK REJECT: restyle names %r, which this template does not define. "
                     "`restyle` repairs an EXISTING style; a new style is a role's job.\n"
                     "  -> check the spelling against styles.tsv (it is the w:name, not the "
                     "styleId), or write a role instead." % name)
        if not entry.get("why", "").strip():
            sys.exit("PICK REJECT: restyle of %r has no `why`. Rewriting a built-in style is the "
                     "one thing here that overrides the template's own file; say why in one "
                     "sentence." % name)
        have = tploverrides.get(name, {})
        props = have.get("props") or {}
        if not props:
            sys.exit("PICK REJECT: restyle of %r has nothing to copy -- no property is set by a "
                     "majority of its own paragraphs, so they disagree with each other and there "
                     "is no single truth to restore.\n  -> drop this entry; leave the "
                     "declaration alone." % name)
        # Two different defects produce the same delivered document, and both belong here:
        #   CONTRADICTION -- the style declares 18pt and 9/11 of its paragraphs set 13pt.
        #   OMISSION      -- the style declares nothing about bold and 14/14 of them set it.
        # `verdict.py`'s `contradicted` list only knows the first, because a paragraph setting a
        # property the style never declared is not disagreeing with anything. Measured 2026-08-16:
        # `heading 2` is "truthful" by that test and every one of its 14 paragraphs is bold and 11
        # are italic, so the delivered headings lost both. What matters is not which kind of gap it
        # is but whether the style already produces the value; anything it does produce is dropped
        # here, so a restyle can only ever move the output TOWARD the template.
        declared = {}
        decl_file = os.path.join(EV, "declared",
                                 name.replace(" ", "_").replace("/", "_") + ".txt")
        if os.path.isfile(decl_file):
            # Use the verdict's vocabulary and canonicalisation.  Until 2026-08-18 this
            # second parser still named only size/bold/italic/align after verdict.py had
            # learned spacing, indent, numbering, colour, keepNext and font; a restyle then
            # measured the missing properties but dropped them here as "already declared".
            declared = parse_style_declaration(
                open(decl_file, encoding="utf-8").read())
        props = {p: f for p, f in props.items()
                 if str(declared.get(p, "")).lower() != str(f["value"]).lower()}
        if not props:
            sys.exit("PICK REJECT: restyle of %r would change nothing -- every value its own "
                     "paragraphs agree on is already what the style declares.\n  -> drop this "
                     "entry." % name)
        s = {"id": tpl_style_id.get(name) or re.sub(r"[^A-Za-z0-9]", "", name),
             "name": name, "exists": True,
             "measured": "style-overrides: %d paragraph(s) on %r, majority values"
                         % (have.get("paragraphs", 0), name)}
        for prop, found in props.items():
            key = CLUSTER_ALIAS.get(prop, prop)
            if key in BOOL:
                if found["value"] == "True":
                    s[key] = True
            elif key in GEOM:
                s[key] = found["value"]
        styles.append(s)
        warn.append("restyle %r -> %s (its declaration is contradicted by %s)"
                    % (name, " ".join("%s=%s" % (k, v) for k, v in sorted(s.items())
                                      if k not in ("id", "name", "exists", "measured")),
                       ", ".join("%d/%d %s" % (f["n"], have.get("paragraphs", 0), p)
                                 for p, f in sorted(props.items()))))
    # Step 3 measured that this template keeps its look in direct formatting, so a map that
    # creates no style carries none of it: the build would apply role names that resolve to
    # nothing and deliver a flattened document. The verdict is the evidence and the empty
    # `styles[]` is the contradiction, so this is a check, not a preference about role count.
    # Measured 2026-08-16 on Haiku 4.5: `map_required=True` and `styles: []` compiled to MAP OK.
    if verdict.get("map_required") and not styles:
        sys.exit("PICK REJECT: step 3 measured this template as %s (map_required=true), so its "
                 "typography lives in direct formatting -- but not one role creates a style, so "
                 "the map would put none of it in the document.\n"
                 "  -> return to step 5: every role that carries typography needs a style name "
                 "the template does NOT already define, and a `cluster` to measure it from. A map "
                 "with no styles is a build that flattens." % verdict.get("label", "?"))
    # `_first_role` is bookkeeping for the shared-style check above; it must not reach the map,
    # where it would be one more key nothing validates.
    for s in styles:
        s.pop("_first_role", None)

    ctx.verdict = verdict


def assemble_body(ctx):
    """Assemble the map, stamp it, and write the candidate the dry-run is about to judge.

    The stamp is the whole anti-retyping mechanism: `tool_sha` is this file's own sha256,
    so a map produced by a paraphrased copy is detectable downstream.
    """
    tpl = ctx.tpl
    cand = ctx.cand
    content = ctx.content
    doc = ctx.doc
    styles = ctx.styles
    roles = ctx.roles
    tpl_style_id = ctx.tpl_style_id
    verdict = ctx.verdict
    GEOM = ctx.GEOM
    BOOL = ctx.BOOL
    WAIVED = ctx.WAIVED
    pick_raw = ctx.pick_raw
    clust_raw = ctx.clust_raw


    TODO = "TODO: one sentence on where this template keeps its look."
    body = {"template": os.path.basename(tpl),
            "generated": datetime.date.today().isoformat(),
            "verdict": verdict["label"],
            "definitions_truthful": verdict["definitions_truthful"],
            "map_required": verdict["map_required"],
            "note": doc.get("note", TODO) if isinstance(doc, dict) else TODO,
            "styles": styles, "roles": roles}
    # `blockStyles` maps a pandoc block KIND to a style the template already defines --
    # `{"Header3": "heading 3", "CodeBlock": "SourceCode"}`. It is the first of the build's three
    # style-resolution tiers and the build names it in every WARN it raises:
    #   WARN unrecognised block kind Header3 (2 block(s)) ... -> Declare one in the map's
    #   `blockStyles` to fix it.
    # Until 2026-08-17 the compiler had never heard of the key, so a `pick.json` carrying one was
    # silently dropped and the map's `body_sha` made hand-adding it impossible. The fix the build
    # recommended, and the build skill documented, could not be produced by the only thing allowed
    # to write a map. Measured that day on no_style_format_template: 2 Header3, 1 CodeBlock and 4
    # ListItem blocks fell back to the body style, each with a WARN pointing at a door that was
    # not there.
    #
    # Validated here rather than trusted: a name the template does not define is a `STOP` at build
    # time, which is a worse place to learn it.
    block_styles = doc.get("blockStyles") if isinstance(doc, dict) else None
    if block_styles:
        if not isinstance(block_styles, dict):
            sys.exit("PICK REJECT: `blockStyles` must be an object mapping a block kind to a "
                     "style name, e.g. {\"Header3\": \"heading 3\"}.")
        # The build resolves `blockStyles` against the template's **styleIds** while the rest of
        # `pick.json` is written in **w:name** -- `heading 2` is the name, `Heading2` the id, and
        # `styleId != w:name` is the first trap this skill warns about. Accept either spelling and
        # emit the id, so the map cannot compile clean and then STOP the build. Measured 2026-08-17:
        # `{"Header3": "heading 2"}` passed the compiler and killed the build with
        # `STOP: the map's blockStyles says Header3 -> 'heading 2', which this template does not
        # define` -- a true statement about ids and a false one about the template.
        by_id = {sid: sid for sid in tpl_style_id.values()}
        resolved = {}
        for kind, style_name in sorted(block_styles.items()):
            wire = tpl_style_id.get(style_name) or by_id.get(style_name)
            if not wire:
                sys.exit("PICK REJECT: blockStyles maps %r to %r, which this template defines "
                         "under neither that name nor that styleId.\n  -> `blockStyles` REACHES "
                         "an existing style; it cannot create one. Pick from styles.tsv, or write "
                         "a role if the style has to be new." % (kind, style_name))
            resolved[kind] = wire
        body["blockStyles"] = resolved
    # `template_sha` added 2026-08-17, and it is the reason this says v4. Until then the stamp
    # proved the map came from THIS compiler and had not been edited, but nothing tied it to the
    # template it describes: `inputs_sha` covers `pick.json` and `clusters.tsv` only. Edit
    # `template.docx` -- restyle a heading, add a section -- keep the filename, and the map beside
    # it still validated, because the build finds a map BY NAME. Every geometry in it was then
    # measured from a document that no longer exists, and the role styles it creates are a
    # specification of the old file. Truncated to 16 hex like its siblings: this detects an
    # accidental change, it is not a security boundary.
    body["compiled"] = {"tool": "map-compiler v4", "at": datetime.date.today().isoformat(),
                        "tool_sha": sha(open(os.path.abspath(__file__), "rb").read()),
                        "template_sha": sha(open(tpl, "rb").read()),
                        "inputs_sha": sha(pick_raw, clust_raw),
                        "body_sha": sha(json.dumps(body, sort_keys=True, ensure_ascii=False)),
                        # The vocabulary travels WITH the map, so the writer and the two style
                        # gates all read the list the compiler that produced this map actually
                        # used, rather than three copies drifting apart in two repositories.
                        "geom": GEOM, "bool": BOOL,
                        "cluster_alias": CLUSTER_ALIAS, "waived": WAIVED,
                        # Whether any corpus other than the template itself has ever answered
                        # these selectors. It travels in the MAP rather than only in
                        # `roles.json`, because the evidence ledger does not follow the map --
                        # a build is routinely handed `template.docx` + `template.map.json` and
                        # nothing else. The build is then the first real content the map has
                        # ever met, and it is the only place the verification can happen at all.
                        "verified_against_content": bool(content)}
    json.dump(body, open(cand, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    ctx.body = body


def run_dry_runs(ctx):
    """Run THE BUILD ITSELF in --roles-only mode, on both corpora, then once per isolated role.

    Never a copy of the build's matcher. When the two were separate implementations the
    Python port silently dropped `section` and `after`, and a restricted role became a
    greedy one.
    """
    EV, cand, filt, content, roles = ctx.EV, ctx.cand, ctx.filt, ctx.content, ctx.roles



    # ---- DRY-RUN: the build's own matcher, on two corpora ----------------------
    class Run:
        """What one dry-run measured: per role, the blocks it actually claimed."""

        def __init__(self, stderr):
            self.blocks = max([int(m.group(1))
                               for m in re.finditer(r"^BLOCKS (\d+)$", stderr, re.M)] or [0])
            self.n = {m.group(1): int(m.group(2))
                      for m in re.finditer(r"ROLE (\S+) -> .* : (\d+) block", stderr)}
            self.claims = collections.defaultdict(list)
            for m in re.finditer(r"^CLAIM (\S+) (\d+) (\S+) ?(.*)$", stderr, re.M):
                self.claims[m.group(1)].append(
                    (int(m.group(2)), m.group(3), m.group(4)))

        def types(self, rid):
            return collections.Counter(t for _, t, _ in self.claims.get(rid, []))


    def dry(md, mapfile, out=None):
        if not md or not os.path.exists(md):
            return None
        # THE BUILD'S OWN MATCHER, not a second implementation of it. Until 2026-08-10 this
        # ran a Lua filter while the build ran a Python port of it, and the port had silently
        # dropped the `section` and `after` selectors -- so a map the compiler validated as
        # restricted was greedy at build time, and nothing could see the difference. A dry-run
        # that does not share its code with the build validates the wrong thing.
        r = subprocess.run(["python3", filt, "--roles-only", "--md", md, "--map", mapfile],
                           capture_output=True, encoding="utf-8", errors="replace")
        if out:
            open(out, "w", encoding="utf-8").write(r.stderr)
        # A dry-run that DIED reports no ROLE lines, which parses as "every role matched zero"
        # -- and every check below then blames the map for the runner's failure. Measured
        # 2026-08-10: one unsupported pattern class killed the run and the compiler reported
        # three roles as `shadowed`, a diagnosis with no relation to what happened. A failed
        # measurement is not a measurement of zero.
        if r.returncode != 0 or not re.search(r"^BLOCKS \d+$", r.stderr, re.M):
            sys.exit("MAP REJECT: the dry-run itself failed on %s, so nothing below it was "
                     "measured. Fix this first -- every role count would otherwise read as 0 "
                     "and be blamed on the map.\n%s"
                     % (os.path.basename(md), (r.stderr or r.stdout).strip()[:1200]))
        return Run(r.stderr)


    ROUNDTRIP = os.path.join(EV, "roundtrip.md")
    tpl_run = dry(ROUNDTRIP, cand, os.path.join(EV, "dryrun-template.txt"))
    con_run = dry(content, cand, os.path.join(EV, "dryrun-content.txt"))
    tpl_run = tpl_run or Run("")
    tpl_hits = tpl_run.n
    con_hits = None if con_run is None else con_run.n

    # Isolation: the same corpora with one role enabled at a time. The filter refuses to
    # re-wrap a block an earlier role already claimed, so a role can read as dead when its
    # selector is fine and a role above it simply got there first. Comparing the two runs is
    # the only way to tell those apart, and it needs no rule that names either role.
    solo, blind = {}, {}
    one = os.path.join(EV, "map.solo.json")


    def alone(role):
        # `after` names an EARLIER role, and isolation removes the earlier roles -- so keeping
        # it would point at a role that is not in this map, which the matcher refuses (rightly:
        # in a real map that is a broken reference). Isolation asks "what would this selector
        # claim with nothing above it", and `after` is precisely an above-it constraint, so
        # dropping it is what the question means rather than a workaround.
        solo_role = dict(role)
        if (solo_role.get("match") or {}).get("after"):
            solo_role["match"] = {k: v for k, v in solo_role["match"].items() if k != "after"}
        json.dump({"roles": [solo_role]}, open(one, "w", encoding="utf-8"), ensure_ascii=False)
        return (dry(ROUNDTRIP, one) or Run(""), dry(content, one) if content else None)


    for r in roles:
        solo[r["id"]] = alone(r)
        # The same role with its text selector removed: how many blocks it would claim if the
        # pattern did nothing at all. The ratio between the two is what the pattern is worth.
        m = r.get("match") or {}
        if m.get("pattern") or m.get("section"):
            stripped = dict(r, match={k: v for k, v in m.items()
                                      if k not in ("pattern", "section")})
            blind[r["id"]] = alone(stripped)
    if os.path.exists(one):
        os.remove(one)

    corpus_bytes = b""
    for f in (ROUNDTRIP, content):
        if f and os.path.exists(f):
            corpus_bytes += open(f, "rb").read()
    corpus_non_ascii = any(b > 127 for b in corpus_bytes)

    ctx.tpl_run = tpl_run
    ctx.con_run = con_run
    ctx.tpl_hits = tpl_hits
    ctx.con_hits = con_hits
    ctx.solo = solo
    ctx.blind = blind
    ctx.corpus_non_ascii = corpus_non_ascii


def validate(ctx):
    """Every check, as a predicate over the CLAIM RECORD the dry-run produced.

    A scalar count cannot separate "matched what it was written for" from "swallowed the
    document"; the record can. Appends to `bad` (REJECT) or to `warn` -- a thin map can be
    right; what it cannot be is unexamined.
    """
    picks = ctx.picks
    clusters = ctx.clusters
    skipped = ctx.skipped
    styles = ctx.styles
    roles = ctx.roles
    warn = ctx.warn
    GEOM = ctx.GEOM
    BOOL = ctx.BOOL
    tpl_names = ctx.tpl_names
    tpl_run = ctx.tpl_run
    con_run = ctx.con_run
    tpl_hits = ctx.tpl_hits
    con_hits = ctx.con_hits
    solo = ctx.solo
    blind = ctx.blind
    corpus_non_ascii = ctx.corpus_non_ascii
    cluster_texts = ctx.cluster_texts
    head = ctx.head


    # ---- VALIDATE --------------------------------------------------------------
    bad = []
    ALLOWED = set(GEOM) | set(BOOL) | {"id", "name", "basedOn", "measured", "exists"}
    for i, s in enumerate(styles):
        for k in sorted(set(s) - ALLOWED):
            bad.append("styles[%d] %r declares %r, which the compiler cannot express."
                       "\n    -> the legal set is compiled.geom + compiled.bool" % (i, s.get("id"), k))
        # `exists: true` is a restyle and is SUPPOSED to name a style the template defines --
        # that is the whole point of it. Only a role style, which must be new, is rejected here.
        if s.get("name") in tpl_names and not s.get("exists"):
            bad.append("style %r redeclares %r, which the template already defines."
                       "\n    -> return to step 5: a role style is NEW. To reuse a template style, "
                       "point the role at it and declare no style; to REPAIR one whose own "
                       "paragraphs contradict it, add a `restyle` entry naming it."
                       % (s.get("id"), s.get("name")))
        fonts = sorted(k for k in s if k == "font" or k.startswith("font."))
        if fonts and not s.get("exists"):
            bad.append("style %r declares %s -- a NEW role style carries geometry and never "
                       "a font (invariants 2); an existing template style repaired by "
                       "restyle[] may keep the template author's own measured font"
                       % (s.get("id"), fonts))

    parent = {s["name"]: s.get("basedOn") for s in styles if s.get("name")}
    for nm, par in parent.items():
        if par and par not in set(parent) | tpl_names:
            bad.append("style %r is basedOn %r, which neither the map nor the template defines"
                       % (nm, par))
    for nm in parent:
        seen, cur = [nm], nm
        while parent.get(cur):
            cur = parent[cur]
            if cur in seen:
                bad.append("basedOn cycle: %s -> %s\n    -> return to step 5; a style chain must "
                           "terminate at a template style" % (" -> ".join(seen), cur))
                break
            seen.append(cur)

    for key, label in (("id", "style id"), ("name", "style name")):
        c = collections.Counter(s[key] for s in styles if s.get(key))
        bad += ["duplicate %s: %r" % (label, v) for v, n in sorted(c.items()) if n > 1]

    # A restyle is reached by the TEMPLATE's own style, not by a role: the build applies
    # `heading 1` to a markdown `#` through its default style map, and the restyle repairs that
    # style in place. Requiring a role to point at it would force the map to claim every heading
    # as a role, which strips headings out of the outline and the TOC (see STRUCTURAL).
    declared = {s["name"] for s in styles if s.get("name") and not s.get("exists")}
    used = {r["style"] for r in roles}
    for r in roles:
        if r["style"] not in declared | tpl_names:
            bad.append("role %r points at style %r, which nothing defines" % (r["id"], r["style"]))
    for nm in sorted(declared - used):
        bad.append("style %r is declared but no role reaches it -- gate 9 will reject the build."
                   "\n    -> return to step 5 and decide whether your ROLE list is wrong. Deleting "
                   "the style is correct ONLY if it is a pandoc-native style the build already "
                   "reaches." % nm)

    for r in roles:
        rid = r["id"]
        m = r.get("match") or {}
        pat = m.get("pattern")
        want = m.get("block", "*")

        # -- what the selector CLAIMED, per corpus ------------------------------
        for label, run in (("template", tpl_run), ("content", con_run)):
            if run is None:
                continue
            types = run.types(rid)
            stolen = sorted(set(types) & STRUCTURAL)
            if stolen and want not in STRUCTURAL:
                ex, sample = next((t, x) for _, t, x in run.claims[rid] if t in stolen)
                bad.append("role %r claimed %d %s block(s) in the %s corpus while match.block is "
                           "%r -- e.g. the %s %r.\n    -> wrapping one in a custom-style Div "
                           "replaces what its type meant: a Header leaves the outline and the "
                           "TOC, a Table's rows take the role's paragraph geometry. Name the "
                           "type in match.block if you meant it; otherwise narrow the selector."
                           % (rid, sum(types[t] for t in stolen), "/".join(stolen), label, want,
                              ex, sample[:48]))
            elif want == "*" and len(types) > 1:
                bad.append("role %r asked for any block type and claimed a mixture in the %s "
                           "corpus (%s).\n    -> return to step 5 and name the one type you meant "
                           "in match.block; a role that styles two kinds of block is two roles."
                           % (rid, label, ", ".join("%s=%d" % kv for kv in sorted(types.items()))))

        # -- shadowing: dead here, alive alone ----------------------------------
        for label, i in (("template", 0), ("content", 1)):
            run = (tpl_run, con_run)[i]
            srun = solo[rid][i]
            if run is None or srun is None:
                continue
            if run.n.get(rid, 0) == 0 and srun.n.get(rid, 0) > 0:
                thieves = sorted({o["id"] for o in roles if o["id"] != rid
                                  and {b for b, _, _ in run.claims[o["id"]]}
                                  & {b for b, _, _ in srun.claims[rid]}})
                bad.append("role %r claims %d block(s) of the %s corpus on its own but 0 in the "
                           "map -- %s got there first and the filter never re-wraps a claimed "
                           "block.\n    -> return to step 5: reorder the roles, or narrow the "
                           "role above it. This role is not dead, it is shadowed."
                           % (rid, srun.n[rid], label, ", ".join(repr(t) for t in thieves) or
                              "an earlier role"))

        # -- sample-text-bound: measured by contrast, not by spelling -----------
        # Runs for `section:` too, which is why it sits ABOVE the `pattern`-only guard below.
        # Until 2026-08-16 the whole of the rest of this loop was behind `if not pat: continue`,
        # so a role selecting only by `section:` was never contrast-tested at all -- and the
        # compiler's own rejection messages recommend `section:` as the way out of a REJECT
        # ("-> key on structural shape, or use `section:`"). The path of least resistance out of
        # a failing check led to the one selector nothing checked.
        #
        # `section:` remains exempt from the BARE-LITERAL branch further down, and that exemption
        # is right: a section name is legitimately a literal, which is what `section:` is for.
        # It is not exempt from the two-corpus contrast, because "names a section the template has
        # and no real document has" is a measurement, not a spelling.
        sel = pat or (m.get("section") and "section:" + m["section"])
        t = tpl_hits.get(rid, 0)
        if sel and con_hits is not None and t > 0 and con_hits.get(rid, 0) == 0:
            said = ("role %r selector %r answers the TEMPLATE (%d block(s)) and real "
                    "content never (0). The map bridges FUTURE content to the template; a "
                    "selector copied out of the template matches nothing else.\n    -> "
                    "return to step 5: key on structural shape, or use `section:`."
                    % (rid, sel, t))
            # `required: false` says "some content legitimately lacks this section", and a
            # section the content lacks is genuinely indistinguishable from a template-bound
            # selector by counting alone -- so this stays non-fatal for an optional role. It
            # does NOT stay silent. Measured 2026-08-16 on Opus 5: `figure-caption` and
            # `table-caption` were both optional, both claimed 5 and 1 blocks of the template
            # and **0** of a content file that has four figure captions and one table caption
            # (the selectors wanted `^%s*Hình %d`, the content writes `[Hình 1. …]`), and the
            # whole compile printed nothing at all about it. An exemption from a REJECT was
            # being read as an exemption from being mentioned.
            (warn if r.get("required") is False else bad).append(
                said if r.get("required") is not False else said.replace(
                    "\n    -> return to step 5:",
                    " This role is `required: false`, so it is not a REJECT -- but confirm the "
                    "content really lacks the section rather than the selector missing it, and "
                    "say which in the report.\n    -> if the selector is wrong:"))

        if not pat:
            continue

        # -- the pattern's own legality -----------------------------------------
        if "\\" in pat:
            bad.append("role %r pattern %r contains a backslash. `pattern` is a LUA pattern and "
                       "Lua has no backslash escapes: this matches a literal backslash and will "
                       "silently match nothing. Classes are %%d %%a %%s %%w." % (rid, pat))
            continue
        if corpus_non_ascii and BYTE_CLASS.search(pat):
            bad.append("role %r pattern %r uses a Lua LETTER class on a corpus that contains "
                       "non-ASCII text. %%a %%u %%l %%w are ASCII-only, so they do not match an "
                       "accented character at all -- '^DANH M%%a+' matches 'DANH MUC' "
                       "and never 'DANH MỤC'. The selector will cover part of the corpus and "
                       "drop the rest silently.\n    -> key on something ASCII-safe (%%d, "
                       "punctuation, a literal prefix) or use `section:`." % (rid, pat))
            continue

        # -- bare literal, with only one corpus to judge it by -------------------
        # The degraded stand-in for the contrast above when there is no content corpus. Pattern
        # only: `section:` is exempt because a section NAME is legitimately a literal string.
        if con_hits is None and not re.search(r"%[a-zA-Z]", pat) and t > 0:
            # No content corpus, so the exact test is unavailable and this is the degraded
            # stand-in. The contract must carry it as UNVERIFIED rather than as a pass.
            bad.append("role %r selector %r is a bare literal that the TEMPLATE's own text "
                       "answers (%d block(s)), and no content corpus was supplied to tell a "
                       "landmark from a copied string.\n    -> set CONTENT=<a real .md> and "
                       "re-run, or key on structural shape." % (rid, pat, t))

    # -- the fallback, and where it is allowed to sit --------------------------------
    # The filter walks roles in order and never re-wraps a claimed block, so a role that
    # selects nothing in particular takes every block the roles above it left and starves
    # every role below it. That is legitimate exactly once, for the body role, and only in
    # last position. This is the filter's own semantics, not a preference.
    def is_fallback(r):
        m = r.get("match") or {}
        return not (m.get("pattern") or m.get("section") or m.get("index"))


    # -- the rationale is a field, not a habit ---------------------------------------
    # `why` was documented as the most valuable field in the map and was optional in code.
    # Measured 2026-08-10: a model wrote `note` instead, the compiler dropped it without a
    # word, and the shipped map carried no rationale for any role -- so the contract had none
    # to print and no reader could check a naming decision against the measurement it came
    # from. Naming the cluster in it is what makes the two checkable against each other.
    cluster_of = {p["id"]: p["cluster"] for p in picks if "cluster" in p}
    for r in roles:
        rid, why = r["id"], (r.get("why") or "").strip()
        if not why:
            bad.append("role %r has no `why`. It is the one field a human reads to check a "
                       "naming decision against the measurement behind it.\n    -> return to "
                       "step 5: quote the cluster or section this role came from." % rid)
        elif rid in cluster_of and ("#%d" % cluster_of[rid]) not in why:
            bad.append("role %r is derived from cluster #%d but its `why` does not name it: %r"
                       "\n    -> return to step 5: quote the cluster the geometry was measured "
                       "from, so the two can be checked against each other."
                       % (rid, cluster_of[rid], why[:60]))

    fallbacks = [i for i, r in enumerate(roles) if is_fallback(r)]
    if len(fallbacks) > 1:
        bad.append("roles %s select nothing in particular -- each takes every block left over, "
                   "so only the first can ever match.\n    -> return to step 5: at most one role "
                   "may be the fallback."
                   % ", ".join(repr(roles[i]["id"]) for i in fallbacks))
    elif fallbacks and fallbacks[0] != len(roles) - 1:
        bad.append("role %r selects nothing in particular but %d role(s) follow it. It claims "
                   "every block they were written for, and they will read as dead.\n    -> return "
                   "to step 5: the fallback role goes last."
                   % (roles[fallbacks[0]]["id"], len(roles) - 1 - fallbacks[0]))

    # -- a landmark that behaves like a net ------------------------------------------
    # A role that carries a pattern claims to name a shape. Measure what the pattern is
    # actually worth: run the same role with the text selector removed and compare. A pattern
    # that excludes almost nothing is not naming a shape, whatever it looks like -- and unlike
    # a rule about counts or cluster sizes, this reads the same on a two-paragraph skeleton and
    # on a two-hundred-page corpus. SELECTIVITY is the one tuned number in this file.
    SELECTIVITY = 0.8
    for r in roles:
        rid = r["id"]
        if rid not in blind:
            continue
        for label, i in (("template", 0), ("content", 1)):
            with_pat, without = (solo[rid][i], blind[rid][i])
            if with_pat is None or without is None:
                continue
            a, b = with_pat.n.get(rid, 0), without.n.get(rid, 0)
            if b and a / b > SELECTIVITY and a > 1:
                bad.append("role %r claims %d of the %d %s block(s) its match.block already "
                           "selects (%.0f%%) -- the pattern excludes almost nothing, so it is a "
                           "fallback wearing a selector.\n    -> return to step 5: narrow it, or "
                           "make it the last role and drop the pattern if it really is the body "
                           "role." % (rid, a, b, label, 100.0 * a / b))
                break

    claimed = {p["cluster"] for p in picks if "cluster" in p}
    real = {n for n, c in clusters.items() if c["real"]}
    for n in sorted(real - claimed):
        if not skipped.get(n):
            bad.append("cluster #%d carries real text and is neither a role nor explained: %r"
                       "\n    -> return to step 5: write a role, or add {\"cluster\": %d, \"why\": "
                       "\"...\"} to skipped. \"The content file in front of me does not need it\" "
                       "is not a reason -- the map belongs to the template."
                       % (n, clusters[n]["rec"][:60], n))

    for r in roles:
        rid = r["id"]
        t, c = tpl_hits.get(rid, 0), (con_hits or {}).get(rid)
        if con_hits is None and t == 0:
            warn.append("role %r matched nothing in the template and no content was supplied -- "
                        "UNVERIFIABLE. A dead selector and a legitimate shape selector are "
                        "indistinguishable here; say so in the contract." % rid)
        elif con_hits is not None and t == 0 and c == 0:
            warn.append("role %r matched nothing in EITHER corpus -- dead selector, or a shape "
                        "neither document happens to carry%s"
                        % (rid, " (`required: false`, so not a REJECT -- but a role that never "
                                 "matches anything is not optional, it is inert)"
                           if r.get("required") is False else ""))
        # Drift: the same selector answering different KINDS of block in the two corpora is a
        # selector keying on something that is not the structure it was written for.
        if con_run is not None:
            a, b = set(tpl_run.types(rid)), set(con_run.types(rid))
            if a and b and a != b:
                warn.append("role %r claims %s in the template but %s in the content -- the "
                            "selector is not keying on one structure"
                            % (rid, "/".join(sorted(a)), "/".join(sorted(b))))

    # Does each role SELECT the paragraphs its geometry was MEASURED from?
    #
    # The role names a cluster (where the numbers come from) and a selector (what gets styled),
    # and nothing checked that the two point at the same paragraphs. This is the one mechanical
    # question available about a claim's correctness, and its answer is more useful than a
    # verdict: when a role's selector does not reach its own cluster in the template round-trip,
    # **the template corpus cannot validate that role at all** -- so `template=1` there means
    # nothing and only a content corpus can judge it.
    #
    # Measured 2026-08-16 on the curated map for style_format_template: `title` is measured from
    # cluster #12 (the title paragraphs) and its correct selector `{block: Header, level: 1,
    # index: 1}` claims `Mục lục` in the round-trip, because a direct-formatted template keeps its
    # title as a `Normal` paragraph and pandoc has no heading to give it. The role is right and
    # the template's answer is noise. Blanket "every selector is UNVERIFIED" hid that distinction;
    # this names the roles it applies to.
    by_cluster = cluster_texts()
    selects_own = {}
    for r in roles:
        src = next((p for p in picks if p["id"] == r["id"] and "cluster" in p), None)
        if not src or not by_cluster.get(src["cluster"]):
            continue
        want = {head(t) for t in by_cluster[src["cluster"]] if head(t)}
        got = {head(x) for _, _, x in tpl_run.claims.get(r["id"], []) if head(x)}
        selects_own[r["id"]] = (src["cluster"], bool(want & got))

    # Which SKIPPED clusters are a genuinely different look, and how different.
    #
    # `skipped` demands a reason per cluster and the reason is prose, so nothing could tell a
    # cluster merged for a good reason ("colour-only export noise") from a role quietly dropped.
    # The distance between two cluster records is measurable, though: ignore the axes step 4 names
    # as noise -- colour, font.*, the complex-script mirrors, line spacing -- and count how many
    # real typographic properties separate a skipped cluster from the NEAREST cluster that did
    # become a role. Two or more is a look nothing in the map styles.
    #
    # Measured 2026-08-17 on test_format_template: the curated 5-role map flags 3 clusters, the
    # 1-role map a model produced from the same template flags 6. It discriminates rather than
    # scolding, and it turns "11 deferred" into a per-cluster diff the reader can rule on. It is a
    # WARN because a thin map can be right; what it cannot be is unexamined.
    NOISE_AXES = re.compile(r"^(color|lineSpacing|lineRule|font\..*|.*\.cs)$")


    def look(record):
        return frozenset((k, v) for k, v in record_items(record) if not NOISE_AXES.match(k))


    role_clusters = {p["cluster"] for p in picks if "cluster" in p and p["cluster"] in clusters}
    for n in sorted(real):
        if n in role_clusters or n not in clusters:
            continue
        near = min(((m, look(clusters[n]["rec"]) ^ look(clusters[m]["rec"]))
                    for m in role_clusters), key=lambda x: len(x[1]), default=None)
        if near and len(near[1]) >= 2:
            warn.append("cluster #%d is skipped but differs from every role you wrote: %d "
                        "propert(ies) from the nearest (#%d) -- %s. Colour-only and export-noise "
                        "differences are already ignored here, so this is a look the map styles "
                        "nowhere. Confirm the skip reason still holds."
                        % (n, len(near[1]), near[0],
                           ", ".join(sorted({k for k, _ in near[1]})[:5])))

    ctx.bad = bad
    ctx.is_fallback = is_fallback
    ctx.selects_own = selects_own
    ctx.claimed = claimed
    ctx.real = real


def report(ctx):
    """Print what each role claimed, in words, then REJECT or promote the candidate.

    Counts cannot answer the question step 5 is asking -- did this selector claim the thing
    I meant? One line of the claimed text shows it at a glance.
    """
    EV = ctx.EV
    cand = ctx.cand
    content = ctx.content
    body = ctx.body
    styles = ctx.styles
    roles = ctx.roles
    warn = ctx.warn
    bad = ctx.bad
    skipped = ctx.skipped
    real = ctx.real
    claimed = ctx.claimed
    tpl_run = ctx.tpl_run
    con_run = ctx.con_run
    tpl_hits = ctx.tpl_hits
    con_hits = ctx.con_hits
    selects_own = ctx.selects_own
    is_fallback = ctx.is_fallback


    print("clusters with real text: %d | roles: %d | skipped with reason: %d"
          % (len(real), len(roles), len([n for n in skipped if skipped[n]])))
    for r in roles:
        rid = r["id"]
        tt = "+".join("%s:%d" % kv for kv in sorted(tpl_run.types(rid).items())) or "-"
        ct = "n/a" if con_run is None else (
            "+".join("%s:%d" % kv for kv in sorted(con_run.types(rid).items())) or "-")
        print("  ROLE %-16s template=%-3d %-14s content=%-4s %s"
              % (rid, tpl_hits.get(rid, 0), tt,
                 "n/a" if con_hits is None else con_hits.get(rid, 0), ct))
        # The FIRST BLOCK EACH ROLE CLAIMED, in words, in every corpus there is.
        #
        # Counts cannot answer the only question step 5 is actually asking -- did this selector
        # claim the thing I meant? Measured 2026-08-16 on Opus 5, analysing a direct-formatted
        # template with no content corpus: it wrote `title` as `{"block":"Para","index":1}` and
        # the dry-run answered `template=1 Para:1`, which reads like success. In the template's
        # round-trip the title IS a Para -- the template keeps it in direct formatting, so it was
        # never a heading -- but in any markdown content the title arrives as `# …`, a Header. The
        # role therefore skipped the real title and claimed the first paragraph, which is an
        # author line, and the delivered page set `TRẦN HOÀNG LONG: 11247401@ST.NEU.EDU.VN` in
        # centred bold ALL CAPS. Every gate passed: 19 OK, 1 WARN, 0 FAIL.
        #
        # One line of the claimed text would have shown it at a glance. The agent is asked for a
        # judgement and then handed a number; this hands it the thing it judged.
        for label, run in (("template", tpl_run), ("content", con_run)):
            if run is None:
                continue
            claimed = run.claims.get(rid) or []
            if claimed:
                block, kind, text = claimed[0]
                print("       %-8s #%-3s %-6s %s%s"
                      % (label, block, kind, (text or "(empty)")[:64],
                         "   (+%d more)" % (len(claimed) - 1) if len(claimed) > 1 else ""))
            else:
                print("       %-8s -- claimed nothing" % label)
        if selects_own.get(rid) and not selects_own[rid][1]:
            print("       NOTE     its selector does not reach cluster #%d, the paragraphs this "
                  "role's geometry was measured from -- so the template column cannot validate "
                  "this role. %s"
                  % (selects_own[rid][0],
                     "The content column is the only judge." if con_run is not None else
                     "Nothing here can judge it: supply a content .md."))
    for w in warn:
        print("  WARN " + w)
    if bad:
        print("MAP REJECT\n  " + "\n  ".join(bad))
        sys.exit(1)

    # The verdict, written down where step 7 can READ it. The contract used to re-derive a
    # per-role verdict from the same counts, which is one judgement computed in two places from
    # the poorer of the two inputs: it printed `ok` for the role that had wrapped every heading
    # in the document. A judgement belongs to whichever step can see the most, and every later
    # step quotes it. Written only on success, so a contract cannot be generated from a map the
    # compiler refused, and carrying body_sha so a stale one is detectable.
    json.dump({"map": os.path.basename(cand),
               "body_sha": body["compiled"]["body_sha"],
               "tool_sha": body["compiled"]["tool_sha"],
               "content_corpus": os.path.abspath(content) if content else None,
               "warn": warn,
               "roles": [{"id": r["id"], "style": r["style"], "why": r.get("why", ""),
                          "fallback": is_fallback(r),
                          # False = the selector does not reach its own cluster in the template
                          # round-trip, so the `template` counts below cannot validate this role.
                          "selects_own_cluster": (selects_own[r["id"]][1]
                                                  if r["id"] in selects_own else None),
                          "template": {"n": tpl_hits.get(r["id"], 0),
                                       "types": dict(tpl_run.types(r["id"]))},
                          "content": None if con_run is None else
                                     {"n": con_hits.get(r["id"], 0),
                                      "types": dict(con_run.types(r["id"]))}}
                         for r in roles]},
              open(os.path.join(EV, "roles.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("MAP OK: %d styles, %d roles" % (len(styles), len(roles)))

    # Promotion belongs to whatever validated the candidate. The block did it with `&& mv`, which
    # is one more thing for the caller to remember and therefore one more thing to skip: a
    # candidate left un-promoted looks exactly like a template with no map, and a template with
    # no map builds with zero roles and still passes every gate that does not involve one.
    if PROMOTE:
        os.replace(cand, PROMOTE)
        print("map -> %s" % PROMOTE)


def main():
    """The pipeline, in the order the steps happen, and nothing else.

    This list is the file's table of contents, and it cannot go stale: a phase that
    stops producing what the next one reads fails on that phase's first line.
    """
    ctx = Ctx()
    ctx.tpl, ctx.EV, ctx.cand, ctx.filt, ctx.content = _resolve()

    load_inputs(ctx)
    probe_writer_vocabulary(ctx)
    compile_styles_and_roles(ctx)
    apply_restyle(ctx)
    assemble_body(ctx)
    run_dry_runs(ctx)
    validate(ctx)
    report(ctx)


if __name__ == "__main__":
    main()
