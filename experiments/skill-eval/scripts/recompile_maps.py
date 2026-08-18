#!/usr/bin/env python3
"""Re-stamp the fixture maps after `compile_map.py` changes -- and refuse if the map CHANGED.

    recompile_maps.py                       # which fixture maps are stale, and why
    recompile_maps.py --write               # re-stamp them, but only if every body is identical
    recompile_maps.py --write --allow-body-change   # …when the change to the body is intended

Why this exists. `compile_map.py` stamps its own sha256 into every map as `tool_sha`, and the
build REJECTS a map whose `tool_sha` is not the installed compiler's -- that is the mechanism
that makes a retyped compiler detectable instead of merely discouraged. The cost is that ANY
edit to the compiler, down to a comment, invalidates all three committed fixture maps at once.
Forgetting the recompile does not fail loudly at the moment of the edit; it fails later, in
somebody's build, as `GATE REJECT` on a map nobody touched.

The refusal is the point. A refactor that is supposed to change nothing but the stamp is
exactly the situation where re-stamping blind would bury the one thing worth knowing. So this
recompiles into an isolated workspace, compares the body WITHOUT the stamp against the map
already committed, and writes only when they match. `--allow-body-change` exists for the case
where the compiler was meant to produce a different map, and it prints what moved first.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import (  # noqa: E402
    Fixture, Skills, add_skills_argument, body_sha, ensure_ledger, map_body, map_of, rel,
    resolve_skills, run_compile, select_fixtures, sha_file,
)

HERE = Path(__file__).resolve().parent


def recompile(skills: Skills, fixture: Fixture, work: Path) -> dict:
    """Replay steps 1-6 for one fixture and report the fresh map against the committed one."""
    template, evidence, _ = ensure_ledger(skills, fixture, work / fixture.name)
    shutil.copy(fixture.pick, evidence / "pick.json")
    result = run_compile(skills, template, fixture.content)
    fresh = map_of(template)
    if not result.ok or not fresh.is_file():
        return {"fixture": fixture.name, "ok": False, "detail": result.tail(20)}

    committed = json.loads(fixture.gold_map.read_text(encoding="utf-8")) \
        if fixture.gold_map.is_file() else {}
    new = json.loads(fresh.read_text(encoding="utf-8"))
    old_stamp, new_stamp = committed.get("compiled") or {}, new.get("compiled") or {}
    return {
        "fixture": fixture.name,
        "ok": True,
        "fresh": fresh,
        "body_same": map_body(new) == map_body(committed),
        "body_sha": (body_sha(committed) if committed else None, body_sha(new)),
        "tool_sha": (old_stamp.get("tool_sha"), new_stamp.get("tool_sha")),
        "stale": old_stamp.get("tool_sha") != sha_file(skills.compile_map),
        "stamp_rest_same": ({k: v for k, v in old_stamp.items() if k != "tool_sha"}
                            == {k: v for k, v in new_stamp.items() if k != "tool_sha"}),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    parser.add_argument("--fixture", action="append", metavar="NAME")
    parser.add_argument("--write", action="store_true",
                        help="copy the re-stamped maps over the committed ones")
    parser.add_argument("--allow-body-change", action="store_true",
                        help="write even when the map body moved. Read the report first: this "
                             "is a claim that the compiler was MEANT to produce a different map")
    parser.add_argument("--work", type=Path, default=HERE.parent / ".work" / "recompile")
    args = parser.parse_args()

    skills = resolve_skills(args.skills)
    fixtures = select_fixtures(args.fixture)
    if args.work.exists():
        shutil.rmtree(args.work)

    print("recompile_maps  compiler=%s  sha=%s"
          % (rel(skills.compile_map), sha_file(skills.compile_map)))
    rows, failed, moved = [], 0, []
    for fixture in fixtures:
        row = recompile(skills, fixture, args.work)
        rows.append(row)
        if not row["ok"]:
            failed += 1
            print("  %-10s FAILED to compile\n%s" % (fixture.name, row["detail"]))
            continue
        if not row["body_same"]:
            moved.append(fixture.name)
        print("  %-10s %-22s body %s%s"
              % (fixture.name,
                 "stamp is stale" if row["stale"] else "stamp already current",
                 "UNCHANGED" if row["body_same"]
                 else "CHANGED %s -> %s" % row["body_sha"],
                 "" if row["stamp_rest_same"]
                 else "   (stamp fields other than tool_sha also changed)"))
        if row["stale"]:
            print("             tool_sha %s -> %s" % row["tool_sha"])

    if failed:
        print("recompile_maps: %d fixture(s) failed to compile; nothing written" % failed)
        return 1

    if moved and not args.allow_body_change:
        print("\nrecompile_maps: REFUSING to write -- the map body changed for %s.\n"
              "  A stamp-only refactor must leave the body identical, so this is either a real\n"
              "  behaviour change or a bug in it. Read the difference (characterize.py prints\n"
              "  which keys moved), and pass --allow-body-change only once you can say which."
              % ", ".join(moved))
        return 1

    if not args.write:
        stale = [r["fixture"] for r in rows if r["stale"]]
        print("\nrecompile_maps: %s. Re-run with --write to re-stamp."
              % ("%d map(s) stale: %s" % (len(stale), ", ".join(stale)) if stale
                 else "every committed map is already stamped by this compiler"))
        return 0

    for row in rows:
        target = next(f for f in fixtures if f.name == row["fixture"]).gold_map
        shutil.copy(row["fresh"], target)
        print("  wrote %s" % rel(target))
    print("recompile_maps: %d map(s) re-stamped%s" % (len(rows),
          "" if not moved else " (body changes accepted with --allow-body-change)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
