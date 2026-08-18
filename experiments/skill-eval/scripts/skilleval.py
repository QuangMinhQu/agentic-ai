#!/usr/bin/env python3
"""Shared plumbing for the docx-skill regression harnesses.

One place that knows three things, so `characterize.py`, `inject.py`, `build_ledger.py` and
`run_evals.py` cannot disagree about any of them:

  1. WHERE THE SKILLS LIVE. Canonical root is `.claude/skills/`. It moved there on
     2026-08-17 and the eval manifest was still pointing at `.opencode/skills/`, whose
     SKILL.md files had been deleted from the working tree -- so every eval was scoring a
     package that no longer existed. `--skills` (or `$DOCX_SKILLS_ROOT`) overrides it, which
     is what lets a harness run the SAME fixtures against a backed-up copy of the scripts and
     compare: that is the only way to show a refactor changed nothing.

  2. WHAT THE FIXTURES ARE. Three templates, each with a gold `pick.json` and a real content
     corpus. `pick.json` is step 5, the one file a human writes; keeping the gold copy beside
     the template is what makes steps 1-4 and 6 replayable without a model in the loop.

  3. HOW THE PIPELINE IS INVOKED. `survey.py` then `compile_map.py`, as subprocesses, exactly
     as the SKILL.md tells an agent to invoke them. Nothing here reimplements a measurement --
     re-typing a pipeline into its own test is the failure invariants 11 was written about,
     and it is what the old `build_ledger.py` did.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SKILLS = ROOT / ".claude" / "skills"


# --------------------------------------------------------------------------- skills root

@dataclass(frozen=True)
class Skills:
    """The two skill bundles under test, resolved to real files."""

    root: Path

    @property
    def analyzing(self) -> Path:
        return self.root / "analyzing-docx-template"

    @property
    def building(self) -> Path:
        return self.root / "building-docx-from-template"

    @property
    def survey(self) -> Path:
        return self.analyzing / "scripts" / "survey.py"

    @property
    def compile_map(self) -> Path:
        return self.analyzing / "scripts" / "compile_map.py"

    @property
    def make_contract(self) -> Path:
        return self.analyzing / "scripts" / "make_contract.py"

    @property
    def build_docx(self) -> Path:
        return self.building / "scripts" / "build_docx.py"

    @property
    def gates(self) -> Path:
        return self.building / "scripts" / "gates.py"

    def check(self) -> None:
        missing = [str(p) for p in (self.survey, self.compile_map, self.make_contract,
                                    self.build_docx, self.gates) if not p.is_file()]
        if missing:
            raise SystemExit(
                "STOP: %s does not hold a usable pair of docx skills. Missing:\n  %s\n"
                "Pass --skills <dir> pointing at the directory that CONTAINS "
                "analyzing-docx-template/ and building-docx-from-template/."
                % (self.root, "\n  ".join(missing)))

    def fingerprint(self) -> dict[str, str]:
        """Which build of the scripts a result came from, so two runs can be told apart."""
        return {p.name: sha_file(p)
                for p in (self.survey, self.compile_map, self.make_contract,
                          self.build_docx, self.gates)}


def rel(path: Path | str) -> str:
    """Repo-relative when it can be, absolute otherwise.

    Used for anything written into a TRACKED file. `expectations.json` is committed and
    compared across machines; an absolute `/home/<someone>/...` in it turns every checkout
    into a spurious difference.
    """
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(Path(path).resolve())


def resolve_skills(argument: str | None = None) -> Skills:
    root = Path(argument or os.environ.get("DOCX_SKILLS_ROOT") or DEFAULT_SKILLS).resolve()
    skills = Skills(root)
    skills.check()
    return skills


def add_skills_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--skills", default=None, metavar="DIR",
                        help="directory holding analyzing-docx-template/ and "
                             "building-docx-from-template/ (default: %s, or $DOCX_SKILLS_ROOT)"
                             % DEFAULT_SKILLS.relative_to(ROOT))


# --------------------------------------------------------------------------- fixtures

@dataclass(frozen=True)
class Fixture:
    name: str
    template: Path
    pick: Path
    content: Path
    note: str

    @property
    def stem(self) -> str:
        return self.template.stem

    @property
    def gold_map(self) -> Path:
        """The map committed beside the template -- the oracle `characterize.py` compares to."""
        return self.template.with_suffix("").with_name(self.stem + ".map.json")

    @property
    def gold_evidence(self) -> Path:
        return self.template.with_suffix("").with_name(self.stem + ".evidence")


TEMPLATES = ROOT / "experiments" / "templates"
CONTENT = ROOT / "experiments" / "content"

FIXTURES: dict[str, Fixture] = {
    f.name: f for f in [
        Fixture("test", TEMPLATES / "test_format_template.docx",
                TEMPLATES / "test_format_template.pick.json",
                CONTENT / "test_noidung.md",
                "Vietnamese report template: cover, front matter, numbered body. "
                "Typography lives in direct formatting on Normal."),
        Fixture("style", TEMPLATES / "style_format_template.docx",
                TEMPLATES / "style_format_template.pick.json",
                CONTENT / "style_noidung.md",
                "The style-truthful template: its heading styles really do carry the "
                "geometry the body shows."),
        Fixture("no_style", TEMPLATES / "no_style_format_template.docx",
                TEMPLATES / "no_style_format_template.pick.json",
                CONTENT / "no_style_noidung.md",
                "The flattening stress test: 170-odd paragraphs on Normal, every role in "
                "direct run formatting."),
    ]
}


def select_fixtures(names: list[str] | None) -> list[Fixture]:
    if not names:
        chosen = list(FIXTURES.values())
    else:
        unknown = [n for n in names if n not in FIXTURES]
        if unknown:
            raise SystemExit("STOP: unknown fixture(s) %s. Known: %s"
                             % (", ".join(unknown), ", ".join(FIXTURES)))
        chosen = [FIXTURES[n] for n in names]
    missing = [str(p) for f in chosen for p in (f.template, f.pick, f.content)
               if not p.is_file()]
    if missing:
        raise SystemExit("STOP: fixture input(s) missing:\n  %s" % "\n  ".join(missing))
    return chosen


# --------------------------------------------------------------------------- hashing

def sha_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def map_body(mapping: Path | dict) -> dict:
    """A map without its stamp.

    The stamp is excluded from every comparison ON PURPOSE: `tool_sha` changes by design on
    any compiler edit, so comparing it makes every run report a difference and hides the real
    one. The stamp is checked separately, for internal consistency, by `stamp_report`.
    """
    spec = mapping if isinstance(mapping, dict) else json.loads(
        Path(mapping).read_text(encoding="utf-8"))
    return {k: v for k, v in spec.items() if k != "compiled"}


def body_sha(mapping: Path | dict) -> str:
    """Recomputed the way `compile_map.py` computes `body_sha`, so the two are comparable."""
    body = map_body(mapping)
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def stamp_report(mapping: Path, template: Path, skills: Skills) -> dict:
    """Is this map's stamp still true of the files it names?

    Three independent claims, checked separately because they fail for different reasons:
      body_sha      the map was edited after compilation (a hand edit)
      tool_sha      the map was stamped by some OTHER compiler (a retyped one, or a stale
                    map left behind after `compile_map.py` changed -- see the recompile rule)
      template_sha  the map describes a template that has since changed (added in v4)
    """
    spec = json.loads(mapping.read_text(encoding="utf-8"))
    stamp = spec.get("compiled") or {}
    got_body = body_sha(spec)
    return {
        "present": bool(stamp),
        "tool": stamp.get("tool"),
        "body_sha_ok": bool(stamp.get("body_sha")) and stamp["body_sha"] == got_body,
        "body_sha_stamped": stamp.get("body_sha"),
        "body_sha_recomputed": got_body,
        "tool_sha_ok": bool(stamp.get("tool_sha"))
                       and stamp["tool_sha"] == sha_file(skills.compile_map),
        "tool_sha_stamped": stamp.get("tool_sha"),
        "tool_sha_installed": sha_file(skills.compile_map),
        "template_sha_ok": bool(stamp.get("template_sha"))
                           and stamp["template_sha"] == sha_file(template),
        "template_sha_stamped": stamp.get("template_sha"),
        "template_sha_actual": sha_file(template),
    }


# --------------------------------------------------------------------------- running

@dataclass
class Result:
    argv: list[str]
    code: int
    out: str

    @property
    def ok(self) -> bool:
        return self.code == 0

    def tail(self, n: int = 12) -> str:
        return "\n".join(self.out.rstrip().splitlines()[-n:])


def run(argv: list[str], timeout: int = 900, cwd: Path | None = None) -> Result:
    """Run a pipeline step, merging stderr into stdout.

    Merged on purpose: `survey.py` says everything on stderr and `compile_map.py` says
    everything on stdout, and a harness that reads only one of them scores half a run.
    """
    proc = subprocess.run([str(a) for a in argv], capture_output=True, text=True,
                          timeout=timeout, cwd=None if cwd is None else str(cwd))
    return Result([str(a) for a in argv], proc.returncode,
                  (proc.stdout or "") + (proc.stderr or ""))


def stage_template(fixture: Fixture, work: Path) -> Path:
    """Copy the template into an isolated workspace.

    Isolated because both scripts write beside the template -- the evidence ledger, the
    candidate map, then the promoted `<stem>.map.json`. Run them in `experiments/templates/`
    and the harness overwrites the very fixtures it is checking against.
    """
    work.mkdir(parents=True, exist_ok=True)
    local = work / fixture.template.name
    shutil.copy(fixture.template, local)
    return local


def run_survey(skills: Skills, template: Path) -> Result:
    return run(["python3", skills.survey, "--tpl", template])


def run_compile(skills: Skills, template: Path, content: Path | None = None) -> Result:
    argv = ["python3", skills.compile_map, "--tpl", template]
    if content:
        argv += ["--content", content]
    return run(argv)


def evidence_of(template: Path) -> Path:
    return template.with_suffix("").with_name(template.stem + ".evidence")


def map_of(template: Path) -> Path:
    return template.with_suffix("").with_name(template.stem + ".map.json")


def ensure_ledger(skills: Skills, fixture: Fixture, work: Path,
                  reuse: bool = True) -> tuple[Path, Path, Result | None]:
    """Survey the template into `work`, or reuse a ledger already surveyed there.

    Reuse matters: a survey costs ~30s and a mutation run needs dozens of compiles against
    ONE ledger. Mutations change `pick.json`, which steps 1-4 never read, so re-surveying per
    mutation would measure nothing and cost everything.
    """
    local = work / fixture.template.name
    ev = evidence_of(local)
    if reuse and local.is_file() and (ev / "clusters.tsv").is_file():
        return local, ev, None
    local = stage_template(fixture, work)
    result = run_survey(skills, local)
    if not result.ok or not (ev / "clusters.tsv").is_file():
        raise SystemExit("STOP: survey.py failed on %s (exit %d)\n%s"
                         % (fixture.name, result.code, result.tail(20)))
    return local, ev, result
