#!/usr/bin/env python3
"""Fault injection: does the map compiler still catch the defects it is there to catch?

    inject.py                        # check every mutation against the recorded expectations
    inject.py --list                 # what each mutation breaks, without running anything
    inject.py --record               # rewrite the expectations from what the compiler does now
    inject.py --only fingerprint_wrong --verbose
    inject.py --skills backup/ --record expectations.baseline.json   # then diff the two

Why this exists. A green fixture exercises almost none of `compile_map.py`: the gold
`pick.json` is correct, so every rejection branch -- the majority of the file -- is never
reached, and a refactor could delete half of them while `characterize.py` still reports three
identical maps. The only way to test a validator is to hand it invalid input.

The rule it protects is invariants 11's, written after a model retyped this compiler, dropped
four checks including every WARN, and reported `MAP OK` on a map that wrapped every heading in
a body style. A validator that looks fine and is missing checks is worse than no validator.

Two things are asserted per mutation, and they fail for different reasons:

  DECLARED   each mutation says whether the compiler is SUPPOSED to catch it. `waived`
             mutations are the interesting ones: `role_declares_font` is dropped silently by
             design (invariants 2 enforces "a role style never names a typeface" by WAIVING
             the property, not by rejecting the map), so `MAP OK` is the correct answer and
             scoring it as a miss would push someone to "fix" a working rule.
  SIGNATURE  the exact verdict line and rejection reasons, compared against
             `expectations.json`. This is what makes the harness useful during a refactor:
             not merely "still rejected" but "rejected for the same reason, in the same words".

A weak mutation reads exactly like a missing check. Measured 2026-08-17: two mutations were
first scored MISSED, and both were the mutation's fault -- one removed a `skipped` entry for a
cluster whose text is entirely inside table cells (`real=0`, so no reason is owed), the other
added a font that the compiler correctly waives. Before believing a MISS, check the cluster's
`real` column and the invariant the branch implements.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import (  # noqa: E402
    Fixture, add_skills_argument, ensure_ledger, evidence_of, map_of, rel, resolve_skills,
    run_compile, select_fixtures,
)

HERE = Path(__file__).resolve().parent
EXPECTATIONS = HERE.parent / "evals" / "expectations.json"


# --------------------------------------------------------------------------- pick helpers

def roles(pick: dict) -> list[dict]:
    return pick.setdefault("roles", [])


def fallback(pick: dict) -> dict:
    """The role with no text selector -- the one that takes everything left over."""
    for role in roles(pick):
        match = role.get("match") or {}
        if not match.get("pattern") and not match.get("section"):
            return role
    return roles(pick)[-1]


def patterned(pick: dict) -> dict:
    for role in roles(pick):
        if (role.get("match") or {}).get("pattern"):
            return role
    raise SystemExit("STOP: this fixture's gold pick has no role with a `pattern` -- the "
                     "selector mutations cannot be built from it.")


def with_cluster(pick: dict) -> dict:
    for role in roles(pick):
        if "cluster" in role:
            return role
    raise SystemExit("STOP: this fixture's gold pick has no role naming a cluster.")


def real_text_clusters(evidence: Path) -> list[int]:
    """Cluster numbers whose `real` column is > 0 -- the only ones that are owed a reason."""
    out = []
    for line in (evidence / "clusters.tsv").read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 4 and fields[0].isdigit() and fields[3].isdigit() and int(fields[3]) > 0:
            out.append(int(fields[0]))
    return out


# --------------------------------------------------------------------------- mutations

@dataclass
class Mutation:
    name: str
    defect: str
    apply: object                     # (pick, evidence) -> None, edits in place
    expect: str = "caught"            # caught | waived
    note: str = ""


def _why_missing(pick, ev):
    fallback(pick).pop("why", None)


def _why_names_no_cluster(pick, ev):
    fallback(pick)["why"] = "it looked right when I read the document"


def _two_fallbacks(pick, ev):
    role = patterned(pick)
    role["match"] = {k: v for k, v in (role.get("match") or {}).items()
                     if k not in ("pattern", "section")}


def _fallback_not_last(pick, ev):
    role = fallback(pick)
    items = roles(pick)
    items.remove(role)
    items.insert(0, role)


def _pattern_matches_everything(pick, ev):
    # `.` in a Lua pattern is any character, so this claims every block the role can see --
    # the SELECTIVITY check exists because such a selector reads as a huge success in the
    # dry-run's hit count.
    patterned(pick)["match"]["pattern"] = "."


def _pattern_has_backslash(pick, ev):
    # Lua patterns have no backslash escape: `\d` is a literal backslash followed by `d`, so
    # the selector silently matches nothing and the role goes dead without any error.
    patterned(pick)["match"]["pattern"] = "^\\d+%."


def _fingerprint_wrong(pick, ev):
    with_cluster(pick)["fingerprint"] = "dead"


def _cluster_does_not_exist(pick, ev):
    with_cluster(pick)["cluster"] = 9999


def _role_declares_font(pick, ev):
    fallback(pick)["font"] = "Comic Sans MS"


def _drop_reason_for_real_cluster(pick, ev):
    """Remove the `skipped` entry of a cluster that CARRIES REAL TEXT.

    Which entry matters. The first version of this mutation dropped `skipped[-1]`, which on
    the test fixture is a cluster whose eleven paragraphs are all inside table cells
    (`real=0`) -- no reason is owed for it, `MAP OK` was correct, and the mutation looked like
    a hole in the coverage check. Picking by the `real` column is the difference between
    testing the check and testing nothing.
    """
    claimed = {r["cluster"] for r in roles(pick) if "cluster" in r}
    real = [n for n in real_text_clusters(ev) if n not in claimed]
    pick["skipped"] = [s for s in pick.get("skipped", []) if s.get("cluster") not in real[:1]]


def _skipped_twice(pick, ev):
    entries = pick.get("skipped") or []
    if entries:
        entries.append(copy.deepcopy(entries[0]))


def _duplicate_style(pick, ev):
    items = [r for r in roles(pick) if r.get("style")]
    if len(items) >= 2:
        items[1]["style"] = items[0]["style"]


def _role_on_a_default_style(pick, ev):
    # Pointing a role at the template's own body style makes the role a no-op: every
    # paragraph already resolves to it, so the geometry the cluster measured is never applied.
    fallback(pick)["style"] = "Normal"


def _restyle_no_why(pick, ev):
    pick["restyle"] = [{"style": "heading 1", "size": "16pt"}]


def _restyle_unknown_style(pick, ev):
    pick["restyle"] = [{"style": "No Such Style Exists", "size": "16pt",
                        "why": "testing the branch that checks the template defines it"}]


def _restyle_empty(pick, ev):
    overrides = json.loads((ev / "style-overrides.json").read_text(encoding="utf-8"))
    names = [line.split("\t")[2].strip('"') for line in
             (ev / "styles.tsv").read_text(encoding="utf-8").splitlines()
             if len(line.split("\t")) >= 3]
    empty = next(name for name in names if name not in overrides)
    pick["restyle"] = [{"style": empty,
                        "why": "testing the branch that checks something is actually copied"}]


def _block_styles_not_an_object(pick, ev):
    pick["blockStyles"] = ["Header3", "Tpl Body"]


def _block_styles_unknown_style(pick, ev):
    pick["blockStyles"] = {"Header3": "No Such Style Exists"}


def _pick_is_not_json(pick, ev):
    return "{ this is not JSON,"          # handled specially by `run_one`


def _pick_missing(pick, ev):
    return None                            # ditto: the file is deleted instead of written


MUTATIONS: list[Mutation] = [
    Mutation("why_missing", "a role with no written reason", _why_missing),
    Mutation("why_names_no_cluster", "a `why` that never names the cluster it came from",
             _why_names_no_cluster),
    Mutation("two_fallbacks", "two roles with no text selector, so ordering decides silently",
             _two_fallbacks),
    Mutation("fallback_not_last", "the catch-all role placed above the specific ones",
             _fallback_not_last),
    Mutation("pattern_matches_everything", "a selector with no selectivity (`.`)",
             _pattern_matches_everything),
    Mutation("pattern_has_backslash", "a regex escape in a Lua pattern, which matches nothing",
             _pattern_has_backslash),
    Mutation("fingerprint_wrong", "a role whose cluster fingerprint no longer matches",
             _fingerprint_wrong),
    Mutation("cluster_does_not_exist", "a role pointing at a cluster the survey never found",
             _cluster_does_not_exist),
    Mutation("drop_reason_for_real_cluster",
             "a cluster carrying real text that is neither claimed nor explained",
             _drop_reason_for_real_cluster),
    Mutation("skipped_twice", "the same cluster listed twice in `skipped`", _skipped_twice),
    Mutation("duplicate_style", "two roles writing into the same style", _duplicate_style),
    Mutation("role_on_a_default_style", "a role pointed at the template's own body style",
             _role_on_a_default_style),
    Mutation("restyle_no_why", "a rewrite of a built-in style with no justification",
             _restyle_no_why),
    Mutation("restyle_unknown_style", "a restyle of a style this template does not define",
             _restyle_unknown_style),
    Mutation("restyle_empty", "a restyle that copies no property at all", _restyle_empty),
    Mutation("block_styles_not_an_object", "`blockStyles` given as a list", _block_styles_not_an_object),
    Mutation("block_styles_unknown_style", "`blockStyles` naming a style that does not exist",
             _block_styles_unknown_style),
    Mutation("pick_is_not_json", "step 5 written as something that is not JSON", _pick_is_not_json),
    Mutation("pick_missing", "step 5 not done at all", _pick_missing),
    Mutation("role_declares_font", "a role naming a typeface (invariants 2)", _role_declares_font,
             expect="waived",
             note="the compiler DROPS the font and says MAP OK -- enforcement by waiver, not "
                  "by rejection. The assertion is that the font does not reach the map."),
]


# --------------------------------------------------------------------------- running

REJECT_LINE = re.compile(r"^(PICK REJECT|MAP REJECT|STOP):?(.*)$", re.M)
VERDICT_LINE = re.compile(r"^MAP (?:OK|REJECT).*$", re.M)
ABSOLUTE = re.compile(r"/\S+/")


def signature(code: int, out: str) -> dict:
    """What is compared between runs: the verdict and the REASONS, minus machine-specific noise.

    Absolute paths are stripped because the workspace is a temporary directory whose name
    changes every run -- comparing them would report a difference on every invocation and
    train the reader to ignore the output.

    Each reason is cut at its first sentence, on `". "` and not on `"."`, so a message that
    names a file keeps the filename: `pick.json` truncated to `pick` reads like a different
    check.
    """
    verdict = VERDICT_LINE.search(out)
    reasons = []
    if verdict and verdict.group(0).startswith("MAP REJECT"):
        # `MAP REJECT` is followed by its reasons, two-space indented, one per line.
        tail = out[verdict.end():].splitlines()
        reasons = [ABSOLUTE.sub("<path>/", line.strip()).split(". ", 1)[0][:160]
                   for line in tail if line.startswith("  ") and line.strip()
                   and not line.strip().startswith("->")]
    else:
        for kind, rest in REJECT_LINE.findall(out):
            reasons.append(ABSOLUTE.sub("<path>/", (kind + rest).strip()).split(". ", 1)[0][:160])
    return {
        "exit": code,
        "verdict": verdict.group(0).strip() if verdict else ("REJECT" if code else "OK"),
        "reasons": sorted(set(reasons)),
    }


def run_one(skills, fixture: Fixture, mutation: Mutation, work: Path, verbose: bool) -> dict:
    template, evidence, _ = ensure_ledger(skills, fixture, work)
    pick = json.loads(fixture.pick.read_text(encoding="utf-8"))
    payload = mutation.apply(pick, evidence)

    target = evidence / "pick.json"
    if mutation.name == "pick_missing":
        target.unlink(missing_ok=True)
    elif isinstance(payload, str):
        target.write_text(payload, encoding="utf-8")
    else:
        target.write_text(json.dumps(pick, ensure_ascii=False, indent=2), encoding="utf-8")

    mapping = map_of(template)
    before = mapping.read_bytes() if mapping.is_file() else None
    mapping.unlink(missing_ok=True)

    result = run_compile(skills, template, fixture.content)
    sig = signature(result.code, result.out)
    sig["map_written"] = mapping.is_file()
    if mutation.expect == "waived" and mapping.is_file():
        # For a waived defect the map is SUPPOSED to be produced. What must be true is that
        # the waived property did not survive into it.
        sig["font_in_map"] = "Comic Sans MS" in mapping.read_text(encoding="utf-8")

    if verbose:
        print("\n----- %s -----\n%s" % (mutation.name, result.tail(30)))

    mapping.unlink(missing_ok=True)
    if before is not None:
        mapping.write_bytes(before)
    shutil.copy(fixture.pick, target)                  # leave the ledger as we found it
    return sig


def outcome(mutation: Mutation, sig: dict) -> str:
    """CAUGHT / WAIVED / MISSED, judged against what the mutation declared."""
    rejected = sig["exit"] != 0 and not sig["map_written"]
    if mutation.expect == "caught":
        return "CAUGHT" if rejected else "MISSED"
    if rejected:
        return "OVER-REJECTED"
    if sig.get("font_in_map"):
        return "MISSED"
    return "WAIVED"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    parser.add_argument("--fixture", default="test",
                        help="which template to inject into (default: test)")
    parser.add_argument("--only", action="append", metavar="NAME", help="repeatable")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--record", nargs="?", const=str(EXPECTATIONS), metavar="FILE",
                        help="write the expectations file instead of checking against it")
    parser.add_argument("--expectations", default=str(EXPECTATIONS))
    parser.add_argument("--work", type=Path, default=None)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    chosen = [m for m in MUTATIONS if not args.only or m.name in args.only]
    unknown = set(args.only or []) - {m.name for m in MUTATIONS}
    if unknown:
        raise SystemExit("STOP: unknown mutation(s): %s" % ", ".join(sorted(unknown)))

    if args.list:
        for mutation in chosen:
            print("%-30s %-8s %s" % (mutation.name, mutation.expect, mutation.defect))
            if mutation.note:
                print("%-30s          %s" % ("", mutation.note))
        return 0

    skills = resolve_skills(args.skills)
    fixture = select_fixtures([args.fixture])[0]
    work = args.work or HERE.parent / ".work" / ("inject-" + fixture.name)

    recorded = {}
    expectations_path = Path(args.expectations)
    if not args.record and expectations_path.is_file():
        recorded = json.loads(expectations_path.read_text(encoding="utf-8")).get("mutations", {})

    print("inject  skills=%s  fixture=%s  mutations=%d"
          % (skills.root, fixture.name, len(chosen)))
    results, missed, drifted = {}, 0, 0
    for mutation in chosen:
        sig = run_one(skills, fixture, mutation, work, args.verbose)
        verdict = outcome(mutation, sig)
        sig["outcome"] = verdict
        results[mutation.name] = sig
        drift = ""
        if verdict in ("MISSED", "OVER-REJECTED"):
            missed += 1
        if not args.record and mutation.name in recorded:
            want = recorded[mutation.name]
            keys = ("exit", "verdict", "reasons", "map_written", "outcome")
            changes = [k for k in keys if sig.get(k) != want.get(k)]
            if changes:
                drifted += 1
                drift = "  DRIFT in %s" % ", ".join(changes)
        elif not args.record:
            drift = "  (no recorded expectation)"
        print("  %-30s %-14s %s%s" % (mutation.name, verdict,
                                      (sig["reasons"][0][:70] if sig["reasons"] else sig["verdict"]),
                                      drift))
        if drift.startswith("  DRIFT") and args.verbose:
            print("        was: %s" % json.dumps(recorded[mutation.name], ensure_ascii=False)[:400])
            print("        now: %s" % json.dumps(sig, ensure_ascii=False)[:400])

    payload = {
        "harness": "inject",
        "fixture": fixture.name,
        "skills_root": rel(skills.root),
        "skills_sha": skills.fingerprint(),
        "mutations": results,
    }
    if args.record:
        Path(args.record).parent.mkdir(parents=True, exist_ok=True)
        Path(args.record).write_text(json.dumps(payload, ensure_ascii=False, indent=2,
                                                sort_keys=True), encoding="utf-8")
        print("recorded -> %s" % args.record)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    caught = sum(1 for s in results.values() if s["outcome"] == "CAUGHT")
    waived = sum(1 for s in results.values() if s["outcome"] == "WAIVED")
    print("inject: %d CAUGHT, %d WAIVED, %d MISSED/OVER-REJECTED, %d drifted"
          % (caught, waived, missed, drifted))
    return 1 if (missed or (drifted and not args.record)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
