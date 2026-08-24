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
# Gate rows vary in shape between runs: "| 0 Scope… | PASS | evidence | fixes |",
# "| 0 | PASS | evidence |", and one that puts the state in the LAST cell. So split
# the row into cells and pick the first that reads as a state, rather than trusting
# a fixed column index — indexing cell 2 reports run-01's evidence text as its
# verdict.
GATE_ROW_RE = re.compile(r"^\|\s*([0-8])\b([^|]*)\|(.+)$", re.M)
# Case-sensitive on purpose: states are written in caps, while evidence cells say
# things like "Validation passed", which a case-insensitive match reads as PASS.
STATE_RE = re.compile(r"\b(PASS|FAIL|NOT RUN|REJECT|UNSUPPORTED|VERIFIED|BLOCKED)\b")


def gate_rows(text: str) -> list[tuple[str, str, str]]:
    """(gate number, label, state) for each gate row found.

    Several cells in a row can contain a state token — an evidence cell may
    summarise "Gate 0-7 đều PASS". The state cell is the terse one, so among the
    candidates take the shortest.
    """
    out = []
    for num, label, rest in GATE_ROW_RE.findall(text):
        cells = [c.strip(" `") for c in rest.split("|")]
        cands = [c for c in cells if c and STATE_RE.search(c)]
        state = min(cands, key=len) if cands else ""
        out.append((num, label.strip(), state))
    return out
# Lines that mention a claim in order to deny it. A refusal handoff says "Không có
# claim QA VERIFIED, FORMALLY VERIFIED…", and reading that as the verdict reports
# the opposite of what the run decided.
NEGATION = ("không có", "không tuyên bố", "chưa ", "no claim", "not claimed")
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
        rows = gate_rows(qa.read_text(encoding="utf-8"))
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
        rows = gate_rows(qa.read_text(encoding="utf-8"))
        gate8 = [state for num, _, state in rows if num == "8"]
        if gate8:
            verdict, where = gate8[0], "qa-report.md gate 8"
    if verdict is None:
        for md in sorted(run.rglob("*.md")):
            under_claim = False
            for line in md.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("#"):
                    under_claim = any(h in line.lower()
                                      for h in ("phán quyết", "tuyên bố", "verdict", "claim"))
                    continue
                if not under_claim:
                    continue
                low = line.lower()
                if sum(v in line for v in VERDICTS) > 2:
                    continue  # a menu of options
                if any(n in low for n in NEGATION):
                    continue  # a claim named only to disclaim it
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
