#!/usr/bin/env python3
"""Mechanically compare the Vietnamese skill files against their English originals in git.

Checks, per file:
  - frozen tokens appear the same number of times as in the English original
  - every relative markdown link still resolves on disk
  - heading count and fenced-code-block count are unchanged
  - no leftover English rule prose (heuristic: long ASCII-only sentences)
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/minhquang/research/agentic-ai")
BASE = "feat/docx-fidelity-v2"  # English V3 originals: the branch point

FROZEN = [
    # verdict tokens
    "PROFILED", "QUALIFIED", "REPAIRABLE", "UNSUPPORTED", "REPAIRING",
    "QA VERIFIED", "FORMALLY VERIFIED", "REJECT", "NOT RUN",
    "BLOCKED — VISUAL BACKEND", "PASS", "FAIL",
    # authority modes
    "strict-slot", "hybrid-scaffold", "managed-manuscript",
    # artifact filenames
    "request.md", "template-profile.md", "template-policy.md", "content-plan.md",
    "build-plan.md", "run-log.md", "fidelity-delta.md", "qa-report.md",
    # yaml keys / enums
    "template_identity", "fields_and_bookmarks", "source_absences",
    "required_checks", "content_owned", "template_owned",
    "heading_bookmarks", "other_bookmarks",
    "append-before", "append-after", "fill-placeholder",
    "structural_readback", "visual_qa",
    # tooling
    "officecli", "OfficeCLI", "Pandoc", "LibreOffice", "python-docx",
    "paraId", "sectPr",
    # additional status tokens found in references
    "SUPPORTED", "SUPPORTED WITH REVIEW", "MATCHED", "VISUAL BACKEND BLOCKED",
    "no_screenshot_backend", "replace-from-input",
    # artifact status enums
    "PROPOSED", "APPROVED", "SUPERSEDED", "PLANNED", "EXECUTING", "EXECUTED",
    "REJECTED", "ACCEPTED", "DRAFT", "READY", "BLOCKED", "NONE",
]

# Deliberate token migrations. The English originals spelled one status three
# different ways (8x "BLOCKED — VISUAL BACKEND", 2x "VISUAL BACKEND BLOCKED",
# 1x a bare "BLOCKED"), which made a live agent answer with the wrong one. The
# Vietnamese version consolidates onto the canonical spelling, so the retired
# spellings are expected to be absent and their occurrences are credited to the
# canonical token instead.
MIGRATED = {
    "VISUAL BACKEND BLOCKED": "BLOCKED — VISUAL BACKEND",
}

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6} ", re.M)
FENCE_RE = re.compile(r"^```", re.M)
# a "still English" sentence: >=8 consecutive ASCII words, no Vietnamese diacritics
ENGLISH_RE = re.compile(r"(?:\b[A-Za-z][A-Za-z'-]*\b[ ,;]+){7,}\b[A-Za-z][A-Za-z'-]*\b")
VN_CHARS = "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"


def git_show(rel: str) -> str | None:
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


ARTIFACT_LANG_RE = re.compile(
    r"^## Ngôn ngữ của artifact$.*?(?=^## |\Z)", re.M | re.S)


def strip_added_sections(text: str) -> str:
    """Drop the artifact-language section the VI version adds.

    It enumerates the frozen tokens, so leaving it in lets a token dropped from
    a real rule be silently offset by its mention there.
    """
    return ARTIFACT_LANG_RE.sub("", text)


def check(rel: str) -> list[str]:
    path = ROOT / rel
    raw = path.read_text(encoding="utf-8")
    new = strip_added_sections(raw)
    old = git_show(rel)
    problems: list[str] = []

    if old is not None:
        # A frozen token appearing MORE often is fine (the VI version adds an
        # artifact-language section that lists them). Losing one is the defect.
        for tok in FROZEN:
            n_old, n_new = old.count(tok), new.count(tok)
            if tok in MIGRATED:
                continue  # retired spelling; its successor is counted below
            successor_of = [k for k, v in MIGRATED.items() if v == tok]
            n_old += sum(old.count(k) for k in successor_of)
            if n_new < n_old:
                problems.append(f"LOST token {tok!r}: {n_old} -> {n_new}")
        for label, rx in (("headings", HEADING_RE), ("code fences", FENCE_RE)):
            n_old, n_new = len(rx.findall(old)), len(rx.findall(new))
            if n_new < n_old:
                problems.append(f"LOST {label}: {n_old} -> {n_new}")

    # New Vietnamese references have no English predecessor on the frozen
    # migration branch.  Link resolution and the English-prose heuristic below
    # still validate them; there is no baseline token count to compare.

    for target in LINK_RE.findall(raw):
        if target.startswith(("http://", "https://", "#")):
            continue
        target = target.split("#", 1)[0]
        if not (path.parent / target).exists():
            problems.append(f"broken link -> {target}")

    for m in ENGLISH_RE.finditer(raw):
        line_no = raw[:m.start()].count("\n") + 1
        line = raw.splitlines()[line_no - 1]
        if any(c in VN_CHARS for c in line.lower()):
            continue  # mixed line: Vietnamese sentence quoting English terms
        if line.lstrip().startswith(("|", "`", "    ")):
            continue  # table row / code
        problems.append(f"line {line_no}: still English? {m.group(0)[:60]!r}")

    return problems


def main() -> int:
    files = sys.argv[1:]
    if not files:
        files = sorted(
            str(p.relative_to(ROOT))
            for skill in ("analyzing-docx-template", "building-docx-from-template")
            for p in (ROOT / ".claude/skills" / skill).rglob("*.md")
        )
    bad = 0
    for rel in files:
        problems = check(rel)
        if problems:
            bad += 1
            print(f"\n=== {rel}")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"ok  {rel}")
    print(f"\n{len(files)} file(s), {bad} with findings")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
