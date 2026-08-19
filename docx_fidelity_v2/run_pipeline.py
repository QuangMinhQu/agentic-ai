#!/usr/bin/env python3
"""Run the V2 artifacts end-to-end and record stage performance."""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from common import write_json

HERE = Path(__file__).resolve().parent


def stage(name: str, script: str, arguments: list[str], records: list[dict]) -> int:
    started = time.perf_counter()
    proc = subprocess.run([sys.executable, str(HERE / script), *arguments],
                          capture_output=True, text=True)
    elapsed = time.perf_counter() - started
    record = {"stage": name, "seconds": round(elapsed, 4), "returnCode": proc.returncode,
              "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-4000:]}
    records.append(record)
    print(f"[{name}] exit={proc.returncode} time={elapsed:.3f}s")
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.stderr:
        print(proc.stderr.rstrip(), file=sys.stderr)
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--content", type=Path,
                        help="omit with --self-reconstruction: the template's own content is extracted")
    parser.add_argument("--role-map", required=True, type=Path)
    parser.add_argument("--role-overlay", type=Path)
    parser.add_argument("--review", type=Path,
                        help="binding-review artifact; strict delivery requires one")
    parser.add_argument("--workdir", required=True, type=Path)
    parser.add_argument("--capabilities", type=Path)
    parser.add_argument("--confirm-bindings", action="store_true")
    parser.add_argument("--visual-review", choices=("unreviewed", "accepted", "rejected"),
                        default="unreviewed")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--qualification", type=Path)
    parser.add_argument("--allow-unqualified", action="store_true",
                        help="run experimental performance path; cannot produce delivery PASS")
    parser.add_argument("--self-reconstruction", action="store_true",
                        help="build a qualification candidate from the template's own content")
    args = parser.parse_args()
    if not args.content and not args.self_reconstruction:
        parser.error("--content is required unless --self-reconstruction is set")
    args.workdir.mkdir(parents=True, exist_ok=True)
    profile = args.workdir / "template.profile.v2.json"
    sequence = args.workdir / "template.self-sequence.json"
    blocks = args.workdir / "content.blocks.json"
    binding = args.workdir / "content.binding.json"
    plan = args.workdir / "officecli-plan.json"
    output = args.workdir / "out.docx"
    report = args.workdir / "fidelity-report.json"
    screenshot = args.workdir / "contact.png"
    records: list[dict] = []
    total_started = time.perf_counter()
    profile_args = ["--template", str(args.template.resolve()), "--role-map", str(args.role_map.resolve()),
                    "--out", str(profile)]
    if args.role_overlay:
        profile_args += ["--role-overlay", str(args.role_overlay.resolve())]
    if args.capabilities:
        profile_args += ["--capabilities", str(args.capabilities.resolve())]
    stage("profile", "extract_profile_v2.py", profile_args, records)
    content = args.content.resolve() if args.content else (args.workdir / "template-content.md")
    if args.self_reconstruction and not args.content:
        stage("self-content", "extract_self_content.py",
              ["--template", str(args.template.resolve()), "--profile", str(profile),
               "--out-content", str(content), "--out-sequence", str(sequence)], records)
    stage("content", "extract_content_blocks.py",
          ["--content", str(content), "--out", str(blocks)], records)
    bind_args = ["--blocks", str(blocks), "--profile", str(profile), "--out", str(binding)]
    if args.self_reconstruction and not args.content:
        bind_args += ["--sequence", str(sequence)]
    else:
        bind_args += ["--role-map", str(args.role_map.resolve())]
    if args.review:
        bind_args += ["--review", str(args.review.resolve())]
    if args.confirm_bindings:
        bind_args.append("--confirm")
    stage("binding", "bind_content_v2.py", bind_args, records)
    compile_args = ["--template", str(args.template.resolve()),
                          "--content", str(content), "--profile", str(profile),
                          "--blocks", str(blocks), "--binding", str(binding), "--out", str(plan)]
    if args.qualification:
        compile_args += ["--qualification", str(args.qualification.resolve())]
    if args.allow_unqualified:
        compile_args.append("--allow-unqualified")
    if args.self_reconstruction:
        compile_args.append("--self-reconstruction")
    compile_code = stage("compile", "compile_officecli_plan.py", compile_args, records)
    final_status = "READY"
    if compile_code == 0:
        execute_code = stage("execute", "execute_officecli_plan.py",
                             ["--plan", str(plan), "--out", str(output), "--force"], records)
        if execute_code == 0:
            verify_args = ["--plan", str(plan), "--output", str(output), "--report", str(report),
                           "--visual-review", args.visual_review]
            if args.render:
                verify_args += ["--screenshot", str(screenshot)]
            verify_code = stage("verify", "verify_fidelity_v2.py", verify_args, records)
            final_status = "PASS" if verify_code == 0 else "VERIFIED-NONPASS"
        else:
            final_status = "EXECUTION-REJECT"
    else:
        final_status = "UNSUPPORTED" if compile_code == 3 else "COMPILE-REJECT"
    total = time.perf_counter() - total_started
    performance = {
        "schema": "docx-fidelity-v2-performance-v1",
        "measuredAt": datetime.now(timezone.utc).isoformat(),
        "inputs": {"template": str(args.template.resolve()), "content": str(content),
                   "roleMap": str(args.role_map.resolve()),
                   "review": str(args.review.resolve()) if args.review else None},
        "status": final_status, "totalSeconds": round(total, 4), "stages": records,
        "artifacts": {"profile": str(profile), "blocks": str(blocks), "binding": str(binding),
                      "plan": str(plan), "output": str(output), "report": str(report),
                      "screenshot": str(screenshot) if args.render else None}
    }
    write_json(args.workdir / "performance.json", performance)
    print(f"PIPELINE status={final_status} total={total:.3f}s -> {args.workdir / 'performance.json'}")
    return 0 if final_status == "PASS" else (3 if final_status in {"UNSUPPORTED", "VERIFIED-NONPASS"} else 2)


if __name__ == "__main__":
    raise SystemExit(main())
