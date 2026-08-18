#!/usr/bin/env python3
"""Characterization test: does the analysis pipeline still produce the map it produced before?

    characterize.py                       # compare against the maps committed beside the fixtures
    characterize.py --record snap/        # write a snapshot of what the pipeline produces NOW
    characterize.py --against snap/       # compare against that snapshot instead
    characterize.py --skills backup/ --record base/   # then --against base/ to prove a refactor

For each fixture it replays the whole analysis -- `survey.py`, then the gold `pick.json`, then
`compile_map.py --content <real corpus>` -- in an isolated workspace, and compares:

  map body     the map WITHOUT its stamp, byte-for-byte after canonical JSON
  clusters.tsv the clustering step 5 reads, byte-for-byte
  verdict      the `MAP OK: N styles, M roles` line, and the set of WARN texts
  stamp        not compared across runs (`tool_sha` changes by design on any compiler edit)
               but checked for internal consistency against the files it names

Why the committed maps are the default oracle. They are what the build actually loads, and
`compile_map.py` stamps `tool_sha` into every one of them -- so a compiler edit that is not
followed by recompiling all three fixtures leaves maps that fail their own stamp gate at build
time. Making that the default failure of this test means the recompile cannot be forgotten
silently; it is reported here, at the moment the compiler changed, rather than in a build weeks
later.

Exit code is 0 only when every selected fixture matches.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import (  # noqa: E402
    Fixture, Result, Skills, add_skills_argument, body_sha, evidence_of, map_body, map_of,
    rel, resolve_skills, run_compile, run_survey, select_fixtures, sha_text,
    stage_template, stamp_report,
)

VERDICT = re.compile(r"^MAP (OK|REJECT)\b.*$", re.M)
WARNS = re.compile(r"^  WARN (.*)$", re.M)


def comparable_body(mapping: Path) -> tuple[dict, str]:
    """The semantic map body; the wall-clock date is provenance, not build behaviour."""
    body = map_body(mapping)
    body.pop("generated", None)
    return body, sha_text(json.dumps(body, sort_keys=True, ensure_ascii=False))


def observe(skills: Skills, fixture: Fixture, work: Path) -> dict:
    """Replay the analysis for one fixture and record everything comparable about it."""
    local = stage_template(fixture, work)
    ev = evidence_of(local)

    survey: Result = run_survey(skills, local)
    if not survey.ok or not (ev / "clusters.tsv").is_file():
        return {"fixture": fixture.name, "stage": "survey", "ok": False,
                "detail": survey.tail(20)}

    # Step 5 is the one hand-written file. The gold copy IS the fixture; without it this
    # would be measuring whatever a model happened to write that day.
    shutil.copy(fixture.pick, ev / "pick.json")

    compiled: Result = run_compile(skills, local, fixture.content)
    mapping = map_of(local)
    if not mapping.is_file():
        return {"fixture": fixture.name, "stage": "compile", "ok": False,
                "detail": compiled.tail(20)}

    verdict = VERDICT.search(compiled.out)
    body, comparable_sha = comparable_body(mapping)
    return {
        "fixture": fixture.name,
        "stage": "complete",
        "ok": True,
        "exit": compiled.code,
        "verdict": verdict.group(0).strip() if verdict else "(no MAP OK/REJECT line)",
        "warns": sorted(WARNS.findall(compiled.out)),
        "body_sha": comparable_sha,
        "body": body,
        "clusters_sha": sha_text((ev / "clusters.tsv").read_text(encoding="utf-8")),
        "clusters": (ev / "clusters.tsv").read_text(encoding="utf-8"),
        "stamp": stamp_report(mapping, local, skills),
        "map_path": str(mapping),
    }


def oracle_from_repo(fixture: Fixture) -> dict | None:
    """The committed map + clusters.tsv, in the shape `observe` returns."""
    if not fixture.gold_map.is_file():
        return None
    clusters = fixture.gold_evidence / "clusters.tsv"
    body, comparable_sha = comparable_body(fixture.gold_map)
    return {
        "source": "committed fixture (%s)" % fixture.gold_map.relative_to(fixture.gold_map.parents[2]),
        "body_sha": comparable_sha,
        "body": body,
        "clusters_sha": sha_text(clusters.read_text(encoding="utf-8")) if clusters.is_file() else None,
        "clusters": clusters.read_text(encoding="utf-8") if clusters.is_file() else None,
    }


def oracle_from_snapshot(directory: Path, fixture: Fixture) -> dict | None:
    path = directory / ("%s.json" % fixture.name)
    if not path.is_file():
        return None
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["source"] = "snapshot %s" % path
    return saved


def compare(seen: dict, want: dict | None) -> list[str]:
    """Only real differences. Every one of these would change what the build does."""
    if want is None:
        return ["no oracle to compare against (record one with --record, or commit the map)"]
    problems = []
    if seen["body_sha"] != want["body_sha"]:
        problems.append("map body differs (%s vs %s): %s"
                        % (seen["body_sha"], want["body_sha"],
                           ", ".join(body_diff(seen["body"], want.get("body") or {})) or
                           "same keys, different values"))
    if want.get("clusters_sha") and seen["clusters_sha"] != want["clusters_sha"]:
        problems.append("clusters.tsv differs (%s vs %s): %s"
                        % (seen["clusters_sha"], want["clusters_sha"],
                           tsv_diff(seen["clusters"], want.get("clusters") or "")))
    if "verdict" in want and seen["verdict"] != want["verdict"]:
        problems.append("verdict %r, was %r" % (seen["verdict"], want["verdict"]))
    if "warns" in want and seen["warns"] != want["warns"]:
        gained = [w for w in seen["warns"] if w not in want["warns"]]
        lost = [w for w in want["warns"] if w not in seen["warns"]]
        problems.append("WARN set changed: +%d -%d%s%s"
                        % (len(gained), len(lost),
                           ("; gained: " + gained[0][:120]) if gained else "",
                           ("; lost: " + lost[0][:120]) if lost else ""))
    return problems


def body_diff(seen: dict, want: dict) -> list[str]:
    out = []
    for key in sorted(set(seen) | set(want)):
        if seen.get(key) != want.get(key):
            a, b = seen.get(key), want.get(key)
            if isinstance(a, list) and isinstance(b, list):
                out.append("%s (%d vs %d entries)" % (key, len(a), len(b)))
            else:
                out.append(key)
    return out


def tsv_diff(seen: str, want: str) -> str:
    a, b = seen.splitlines(), want.splitlines()
    if len(a) != len(b):
        return "%d rows vs %d" % (len(a), len(b))
    for i, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            return "first difference at row %d" % i
    return "same rows"


def stamp_problems(stamp: dict) -> list[str]:
    out = []
    if not stamp.get("present"):
        out.append("the fresh map carries NO stamp")
        return out
    if not stamp["body_sha_ok"]:
        out.append("body_sha does not match the map it stamps (%s vs recomputed %s)"
                   % (stamp["body_sha_stamped"], stamp["body_sha_recomputed"]))
    if not stamp["tool_sha_ok"]:
        out.append("tool_sha %s is not the installed compiler %s"
                   % (stamp["tool_sha_stamped"], stamp["tool_sha_installed"]))
    if not stamp["template_sha_ok"]:
        out.append("template_sha %s is not this template %s"
                   % (stamp["template_sha_stamped"], stamp["template_sha_actual"]))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    parser.add_argument("--fixture", action="append", metavar="NAME",
                        help="repeatable; default is all three")
    parser.add_argument("--work", type=Path, default=None,
                        help="workspace (default: a directory beside this script's output)")
    parser.add_argument("--record", type=Path, metavar="DIR",
                        help="write what the pipeline produces now, as the oracle for a later "
                             "--against run")
    parser.add_argument("--against", type=Path, metavar="DIR",
                        help="compare against a snapshot written by --record instead of "
                             "against the committed maps")
    parser.add_argument("--json", type=Path, help="write the full result here")
    args = parser.parse_args()

    skills = resolve_skills(args.skills)
    fixtures = select_fixtures(args.fixture)
    work = args.work or Path(__file__).resolve().parents[1] / ".work" / "characterize"
    if work.exists():
        shutil.rmtree(work)

    print("characterize  skills=%s  fixtures=%s" % (skills.root, ", ".join(f.name for f in fixtures)))
    if args.record:
        args.record.mkdir(parents=True, exist_ok=True)

    results, failed = [], 0
    for fixture in fixtures:
        seen = observe(skills, fixture, work / fixture.name)
        if not seen["ok"]:
            print("  %-10s FAIL at %s\n%s" % (fixture.name, seen["stage"], seen["detail"]))
            results.append(seen)
            failed += 1
            continue

        if args.record:
            (args.record / ("%s.json" % fixture.name)).write_text(
                json.dumps(seen, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

        want = (oracle_from_snapshot(args.against, fixture) if args.against
                else oracle_from_repo(fixture))
        problems = compare(seen, want) + stamp_problems(seen["stamp"])
        seen["problems"] = problems
        seen["oracle"] = (want or {}).get("source")
        results.append(seen)

        if problems:
            failed += 1
            print("  %-10s FAIL  %s" % (fixture.name, seen["verdict"]))
            for problem in problems:
                print("       - %s" % problem)
        else:
            print("  %-10s OK    %s | %d WARN | body %s | clusters %s"
                  % (fixture.name, seen["verdict"], len(seen["warns"]),
                     seen["body_sha"], seen["clusters_sha"]))

    payload = {
        "harness": "characterize",
        "skills_root": rel(skills.root),
        "skills_sha": skills.fingerprint(),
        "oracle": "snapshot %s" % args.against if args.against else "committed fixture maps",
        "fixtures": [{k: v for k, v in r.items() if k not in ("body", "clusters")}
                     for r in results],
        "failed": failed,
    }
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print("characterize: %d/%d fixture(s) reproduce their oracle"
          % (len(results) - failed, len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
