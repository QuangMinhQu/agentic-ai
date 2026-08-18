#!/usr/bin/env python3
"""Rebuild a template's evidence ledger, so a fixture map can be regenerated from the template.

    build_ledger.py --tpl experiments/templates/foo.docx --work /tmp/foo

Writes `<work>/<stem>.evidence/` with everything steps 5, 6 and 7 read. Step 5 (`pick.json`)
is editorial and is NOT done here.

This is a DRIVER, not a second implementation. It shells out to the skill's own `survey.py`,
which is what the SKILL.md tells an agent to run, so a change to `survey.py`, `cluster.py`,
`verdict.py` or `vocabulary.py` shows up here on the next run without anyone touching this
file.

It did not used to be. Until 2026-08-17 this script carried its own copy of steps 1-4 --
its own style-distribution regex, its own pandoc round-trip, its own field list for the
paragraph query -- and reproducing a pipeline inside its own test harness is precisely the
failure invariants 11 names. The cost was not hypothetical: the newline-inside-a-TSV-record
bug that `survey.py` fixed on 2026-08-17, which silently dropped the template's title
paragraph out of every cluster, could not have been caught here, because this file wrote the
same broken TSV by hand. Its 70 lines of duplication are now 3 lines of subprocess.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skilleval import (  # noqa: E402
    add_skills_argument, evidence_of, resolve_skills, run_survey,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    add_skills_argument(parser)
    parser.add_argument("--tpl", required=True, type=Path)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--keep", action="store_true",
                        help="do not wipe --work first")
    parser.add_argument("--quiet", action="store_true",
                        help="suppress survey.py's own output; keep only the summary line")
    args = parser.parse_args()

    skills = resolve_skills(args.skills)
    if not args.tpl.is_file():
        raise SystemExit("STOP: %s does not exist." % args.tpl)

    if args.work.exists() and not args.keep:
        shutil.rmtree(args.work)
    args.work.mkdir(parents=True, exist_ok=True)
    local = args.work / args.tpl.name
    if not local.exists():
        shutil.copy(args.tpl, local)

    result = run_survey(skills, local)
    if not args.quiet:
        print(result.out.rstrip())
    evidence = evidence_of(local)
    clusters = evidence / "clusters.tsv"
    if not result.ok or not clusters.is_file():
        print("STOP: survey.py exited %d and left no clusters.tsv in %s"
              % (result.code, evidence), file=sys.stderr)
        if args.quiet:
            print(result.tail(20), file=sys.stderr)
        return 1

    # The `real` column: how many of a cluster's paragraphs carry text that is not table-cell
    # data. It is the column that decides which clusters step 5 owes a reason for, so it is
    # the one worth printing.
    carrying = 0
    for line in clusters.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 4 and fields[3].isdigit() and int(fields[3]) > 0:
            carrying += 1
    print("ledger -> %s  (%d cluster(s) carrying real text)" % (evidence, carrying))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
