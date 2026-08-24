#!/usr/bin/env python3
"""Summarize every run in the testbed straight from its artifacts.

Reports, per run: which V3 Markdown artifacts exist, the QA gate states, the
delivery verdict, whether an output .docx was produced, and whether the run
kept its inputs byte-identical to the fixture it was given.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
ARTIFACTS = [
    "request.md", "template-profile.md", "template-policy.md", "content-plan.md",
    "build-plan.md", "run-log.md", "fidelity-delta.md", "qa-report.md",
]
VERDICTS = [
    "FORMALLY VERIFIED", "QA VERIFIED", "UNSUPPORTED", "REJECT",
    "BLOCKED — VISUAL BACKEND", "NOT RUN",
]
# The gate state is the SECOND cell. Runs qualify it in practice — "PASS WITH
# WARNINGS", "PASS WITH REVIEW" — so match the whole cell rather than a fixed
# vocabulary, or every qualified gate silently reads as unparsed.
GATE_RE = re.compile(r"^\|\s*([0-8])\s+([^|]+?)\s*\|\s*([^|]+?)\s*\|", re.M)
# A run in strict-slot needs no policy; only hybrid/managed do.
POLICY_MODES = ("hybrid-scaffold", "managed-manuscript")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def find(run: Path, name: str) -> Path | None:
    hits = [p for p in run.rglob(name) if p.is_file()]
    return hits[0] if hits else None


def summarize(run: Path) -> None:
    print(f"\n{'=' * 72}\n{run.name}")
    present = [a for a in ARTIFACTS if find(run, a)]
    missing = [a for a in ARTIFACTS if a not in present]
    profile = find(run, "template-profile.md")
    mode_text = profile.read_text(encoding="utf-8") if profile else ""
    needs_policy = any(m in mode_text for m in POLICY_MODES)
    if "template-policy.md" in missing and not needs_policy:
        missing.remove("template-policy.md")  # strict-slot: correctly absent
    print(f"  artifacts present ({len(present)}/8): {', '.join(present) or 'none'}")
    if missing:
        print(f"  missing            : {', '.join(missing)}")

    qa = find(run, "qa-report.md")
    if qa:
        rows = GATE_RE.findall(qa.read_text(encoding="utf-8"))
        if rows:
            print("  gates:")
            for num, label, state in rows:
                print(f"    {num}  {state:<18} {label[:52]}")
        else:
            print("  gates: qa-report.md present but no gate table parsed")

    # Verdict. Gate 8 is authoritative when the table has it. Falling back to a
    # text scan needs care: qa-report.md carries a line listing every possible
    # claim, and reading that as the verdict reports FORMALLY VERIFIED for a run
    # that only claimed QA VERIFIED.
    verdict, where = None, None
    if qa:
        rows = GATE_RE.findall(qa.read_text(encoding="utf-8"))
        gate8 = [state for num, _, state in rows if num == "8"]
        if gate8:
            verdict, where = gate8[0], "qa-report.md gate 8"
    if verdict is None:
        for md in sorted(run.rglob("*.md")) + sorted(run.glob("session.log")):
            for line in md.read_text(encoding="utf-8", errors="replace").splitlines():
                if sum(v in line for v in VERDICTS) > 2:
                    continue  # a menu of options, not a claim
                for v in VERDICTS:
                    if v in line and (verdict is None
                                      or VERDICTS.index(v) < VERDICTS.index(verdict)):
                        verdict, where = v, md.name
    print(f"  verdict            : {verdict or 'none found'}"
          + (f"  (in {where})" if where else ""))

    docx = [p for p in run.rglob("*.docx") if "inputs" not in p.parts]
    outs = [p for p in docx if "output" in p.parts]
    print(f"  output .docx       : {', '.join(p.name for p in outs) or 'none'}")

    # input immutability: every copied input must still match a tracked fixture
    fixtures = {sha(p): p.name
                for d in (ROOT / "templates", ROOT / "content",
                          ROOT.parent / "docx-fidelity-v3" / "clean-inputs")
                for p in d.rglob("*") if p.is_file()}
    for p in sorted((run / "inputs").glob("*")) if (run / "inputs").is_dir() else []:
        if p.is_file():
            match = fixtures.get(sha(p))
            print(f"  input {p.name:<28} {'matches ' + match if match else 'NO FIXTURE MATCH'}")


def main() -> int:
    runs = sorted(d for d in RUNS.iterdir() if d.is_dir()) if RUNS.is_dir() else []
    if not runs:
        print("no runs yet")
        return 1
    for r in runs:
        summarize(r)
    print(f"\n{len(runs)} run(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
