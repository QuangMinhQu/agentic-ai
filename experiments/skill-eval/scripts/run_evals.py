#!/usr/bin/env python3
"""Run the deterministic regression suite for the two docx skills.

    run_evals.py                       # everything, on all three fixtures
    run_evals.py --stage build         # just the delivery side
    run_evals.py --fixture test        # one fixture
    run_evals.py --skills /path/to/backup --json base.json    # then diff against a later run

Four stages, in the order a failure is cheapest to diagnose:

  units      `test_units.py` -- the two silent data-loss bugs, at function level. Seconds.
  analysis   `characterize.py` -- steps 1-6 replayed on each fixture, map compared to the
             committed one. Catches "the compiler changed and the fixture maps were not
             recompiled", which otherwise surfaces as a GATE REJECT in somebody's build.
  validator  `inject.py` -- the rejection branches, which no green fixture reaches. Catches
             "a check quietly stopped firing".
  build      `build_docx.py` on each fixture with its real content and its map, then the
             delivery gates, compared against `evals/build-baseline.json`. Catches "the
             document still builds, and still gets the same verdict".

WHAT THIS IS NOT. It does not measure whether a MODEL can drive the skills. That is the
question `evals/evals.json` describes, and answering it needs an agent in the loop making the
step-5 judgement -- the only part of the pipeline that is not a deterministic command. This
suite holds the deterministic part still so that an A/B run measures the model rather than
drift in the tooling underneath it.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import (  # noqa: E402
    Fixture, Skills, add_skills_argument, rel, resolve_skills, run, select_fixtures,
    stage_template,
)

HERE = Path(__file__).resolve().parent
STAGES = ("units", "analysis", "validator", "build")

TALLY = re.compile(r"(\d+) OK, (\d+) WARN, (?:(\d+) SKIP, )?(\d+) FAIL")
GATE = re.compile(r"GATE (PASS|REJECT)")
FAILED_GATE = re.compile(r"^\s*FAIL (.+?)(?: --|$)", re.M)
BUILD_BASELINE = HERE.parent / "evals" / "build-baseline.json"


def stage_units(skills: Skills, fixtures: list[Fixture], work: Path, out: Path | None) -> dict:
    # Seconds, and first, because a failure here explains failures in every stage below it.
    result = run(["python3", HERE / "test_units.py", "--skills", skills.root], timeout=120)
    print(result.out.rstrip())
    return {"ok": result.ok, "output": result.out}


def stage_analysis(skills: Skills, fixtures: list[Fixture], work: Path, out: Path | None) -> dict:
    argv = ["python3", HERE / "characterize.py", "--skills", skills.root,
            "--work", work / "characterize"]
    for fixture in fixtures:
        argv += ["--fixture", fixture.name]
    if out:
        argv += ["--json", out]
    result = run(argv, timeout=3600)
    print(result.out.rstrip())
    return {"ok": result.ok, "output": result.out}


def stage_validator(skills: Skills, fixtures: list[Fixture], work: Path, out: Path | None) -> dict:
    # Injection runs on ONE fixture: the mutations are edits to a `pick.json`, and the
    # branches they reach are properties of the compiler, not of the template. Running the
    # same twenty mutations three times would triple the cost and test nothing new.
    fixture = fixtures[0]
    argv = ["python3", HERE / "inject.py", "--skills", skills.root,
            "--fixture", fixture.name, "--work", work / "inject"]
    if out:
        argv += ["--json", out]
    result = run(argv, timeout=3600)
    print(result.out.rstrip())
    return {"ok": result.ok, "output": result.out, "fixture": fixture.name}


def stage_build(skills: Skills, fixtures: list[Fixture], work: Path, out: Path | None,
                record: bool = False) -> dict:
    """Build each fixture's real content into its template, with its committed map.

    Judged against `evals/build-baseline.json`, not against "everything is green".

    Why a baseline and not a straight PASS requirement. `no_style_noidung.md` numbers two of
    its equations with `\\tag{1}` / `\\tag{2}`, and officecli's formula parser does not know
    that macro. `build_docx.py` strips only TeX that is purely cosmetic -- delimiter sizing,
    `\\displaystyle` -- and deliberately lets anything that might MEAN something reach the
    gate rather than deleting it silently; an equation number means something. So the literal
    LaTeX gate FAILs, and it is right to. Requiring three green builds would leave exactly two
    ways out, and both are worse than the failure: add `\\tag` to the cosmetic list, which
    throws the equation numbers away, or widen the gate, which is how a gate stops being one.

    Recording it instead keeps the suite honest in both directions -- a NEW failure still
    fails the stage, and the day `\\tag` gets real support, this baseline is what notices.
    """
    # Loaded even when recording. A record run that hid the previous values would let a
    # regression be written into the baseline as "intended" without anyone seeing what it
    # replaced -- which is the same move as fixing a gate instead of its cause, one file over.
    baseline = {}
    if BUILD_BASELINE.is_file():
        baseline = json.loads(BUILD_BASELINE.read_text(encoding="utf-8")).get("fixtures", {})

    results, failed = [], 0
    for fixture in fixtures:
        area = work / "build" / fixture.name
        if area.exists():
            shutil.rmtree(area)
        template = stage_template(fixture, area)
        # The map is bound to the template by `template_sha`, and staging copies the template
        # byte-for-byte, so the committed map stays valid against the copy.
        mapping = area / fixture.gold_map.name
        if fixture.gold_map.is_file():
            shutil.copy(fixture.gold_map, mapping)
        else:
            mapping = None

        argv = ["python3", skills.build_docx, "--md", fixture.content, "--tpl", template,
                "--out", area / "out.docx"]
        if mapping:
            argv += ["--map", mapping]
        result = run(argv, timeout=1800)
        gate = GATE.search(result.out)
        tally = TALLY.search(result.out)
        row = {
            "fixture": fixture.name,
            "exit": result.code,
            "gate": gate.group(1) if gate else None,
            "tally": ({"ok": int(tally.group(1)), "warn": int(tally.group(2)),
                       **({"skip": int(tally.group(3))} if int(tally.group(3) or 0) else {}),
                       "fail": int(tally.group(4))} if tally else None),
            "delivered": (area / "out.docx").is_file(),
            "failed_gates": sorted(set(FAILED_GATE.findall(result.out))),
        }

        want = baseline.get(fixture.name)
        if want is None:
            # No baseline at all: fall back to the strict reading, so a fixture that was
            # never recorded cannot pass by having no expectation to violate.
            row["expected"] = "GATE PASS (no baseline recorded)"
            row["matches_baseline"] = (row["gate"] == "PASS" and row["delivered"]
                                       and result.code == 0)
        else:
            row["expected"] = want.get("note") or ("GATE " + str(want.get("gate")))
            row["matches_baseline"] = all(
                row[key] == want.get(key) for key in ("gate", "tally", "delivered",
                                                      "failed_gates"))
            if not row["matches_baseline"]:
                row["drift"] = {key: {"was": want.get(key), "now": row[key]}
                                for key in ("gate", "tally", "delivered", "failed_gates")
                                if row[key] != want.get(key)}
        if not row["matches_baseline"]:
            failed += 1
            row["tail"] = result.tail(25)
        results.append(row)

        print("  %-10s %-8s %s   %s"
              % (fixture.name, row["gate"] or "no verdict",
                 ("%d OK, %d WARN, %d SKIP, %d FAIL" %
                  (row["tally"]["ok"], row["tally"]["warn"],
                   row["tally"].get("skip", 0), row["tally"]["fail"])) if row["tally"]
                 else "no tally line",
                 "as recorded" if row["matches_baseline"] else "<-- DIFFERS FROM BASELINE"))
        if row["failed_gates"]:
            print("             failing gate(s): %s" % "; ".join(row["failed_gates"]))
        if not row["matches_baseline"]:
            if row.get("drift"):
                print("             drift: %s" % json.dumps(row["drift"], ensure_ascii=False))
            print("        %s" % row["tail"].replace("\n", "\n        "))

    if record:
        BUILD_BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BUILD_BASELINE.write_text(json.dumps(
            {"harness": "build", "skills_root": rel(skills.root),
             "skills_sha": skills.fingerprint(),
             "fixtures": {r["fixture"]: {k: r[k] for k in
                                         ("gate", "tally", "delivered", "failed_gates")}
                          for r in results}},
            ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
        print("recorded -> %s" % BUILD_BASELINE)

    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"harness": "build", "fixtures": results},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
    print("build: %d/%d fixture(s) match their recorded outcome%s"
          % (len(results) - failed, len(results),
             " (differences above were just written into the baseline)"
             if record and failed else ""))
    # A record run reports the differences and then accepts them -- that is what recording
    # means. Without `--record-build`, any difference fails the stage.
    return {"ok": failed == 0 or record, "fixtures": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    parser.add_argument("--fixture", action="append", metavar="NAME")
    parser.add_argument("--stage", action="append", choices=STAGES,
                        help="repeatable; default is all three, in order")
    parser.add_argument("--work", type=Path, default=HERE.parent / ".work" / "run")
    parser.add_argument("--json", type=Path, help="write a machine-readable summary here")
    parser.add_argument("--keep", action="store_true", help="do not wipe --work first")
    parser.add_argument("--record-build", action="store_true",
                        help="rewrite evals/build-baseline.json from this run instead of "
                             "checking against it. Only after reading the diff: a recorded "
                             "baseline is a claim that every outcome in it is intended.")
    args = parser.parse_args()

    skills = resolve_skills(args.skills)
    fixtures = select_fixtures(args.fixture)
    stages = args.stage or list(STAGES)
    if args.work.exists() and not args.keep:
        shutil.rmtree(args.work)
    args.work.mkdir(parents=True, exist_ok=True)

    print("run_evals  skills=%s  fixtures=%s  stages=%s"
          % (skills.root, ", ".join(f.name for f in fixtures), ", ".join(stages)))
    summary = {"skills_root": rel(skills.root), "skills_sha": skills.fingerprint(),
               "fixtures": [f.name for f in fixtures], "stages": {}}
    failed = []
    for stage in stages:
        print("\n=== %s ===" % stage)
        started = time.time()
        out = args.work / ("%s.json" % stage)
        detail = (stage_build(skills, fixtures, args.work, out, record=args.record_build)
                  if stage == "build"
                  else {"units": stage_units, "analysis": stage_analysis,
                        "validator": stage_validator}[stage](skills, fixtures, args.work, out))
        detail["seconds"] = round(time.time() - started, 1)
        summary["stages"][stage] = {k: v for k, v in detail.items() if k != "output"}
        if not detail["ok"]:
            failed.append(stage)

    summary["failed_stages"] = failed
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nrun_evals: %s" % ("ALL STAGES PASS" if not failed
                               else "FAILED: " + ", ".join(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
