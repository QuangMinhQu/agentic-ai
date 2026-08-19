#!/usr/bin/env python3
"""Execute a READY plan as one atomic OfficeCLI batch on a copy of the template."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import FidelityError, command, json_envelope, load_json, sha256, stable_hash, write_json


# Fields the plan records for provenance that OfficeCLI's batch schema rejects. They are
# stripped on the way to the wire, never on the way into the plan.
PLAN_ONLY_FIELDS = ("provenance",)


def wire_operations(operations: list[dict]) -> tuple[list[dict], int]:
    stripped = sum(1 for op in operations if any(key in op for key in PLAN_ONLY_FIELDS))
    return [{key: value for key, value in op.items() if key not in PLAN_ONLY_FIELDS}
            for op in operations], stripped


def failures(value: Any) -> list[Any]:
    found: list[Any] = []
    if isinstance(value, dict):
        if value.get("success") is False or value.get("status") in {"failed", "error"}:
            found.append(value)
        for child in value.values():
            found.extend(failures(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(failures(child))
    return found


def batch_summary(value: Any) -> dict | None:
    if isinstance(value, dict):
        summary = value.get("summary")
        if isinstance(summary, dict) and "total" in summary:
            return summary
        for child in value.values():
            found = batch_summary(child)
            if found:
                return found
    elif isinstance(value, list):
        for child in value:
            found = batch_summary(child)
            if found:
                return found
    return None


def execute(plan_path: Path, output: Path, force: bool) -> tuple[dict, int]:
    plan = load_json(plan_path)
    receipt_path = output.with_suffix(".execution.json")
    if plan.get("compileStatus") != "READY":
        receipt = {"schema": "officecli-execution-v1", "status": "REFUSED",
                   "reason": f"plan compileStatus is {plan.get('compileStatus')}",
                   "planSha256": plan.get("planSha256")}
        write_json(receipt_path, receipt)
        return receipt, 3
    check = dict(plan)
    declared = check.pop("planSha256", None)
    actual = stable_hash(check, 64)
    if declared != actual:
        raise FidelityError(f"plan hash mismatch: declared {declared}, actual {actual}")
    template = Path(plan["inputs"]["template"]["path"])
    if sha256(template) != plan["inputs"]["template"]["sha256"]:
        raise FidelityError("template changed after plan compilation")
    if output.exists():
        if not force:
            raise FidelityError(f"output exists: {output}; use --force to replace this exact file")
        command(["officecli", "close", str(output)], check=False)
        output.unlink()
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(template, output)
    copied_sha = sha256(output)
    operations_path = output.with_suffix(".officecli-ops.json")
    operations, stripped = wire_operations(plan["operations"])
    write_json(operations_path, operations)
    proc = command(["officecli", "batch", str(output), "--input", str(operations_path), "--json"],
                   check=False, timeout=1200)
    parsed: Any = None
    parse_error = None
    try:
        parsed = json_envelope(proc)
    except Exception as exc:
        parse_error = str(exc)
    close_proc = command(["officecli", "close", str(output)], check=False, timeout=120)
    failed = failures(parsed) if parsed is not None else []
    summary = batch_summary(parsed)
    complete = bool(summary) and summary.get("failed") == 0 and summary.get("skipped") == 0 \
        and summary.get("succeeded") == summary.get("total")
    # OfficeCLI returns 2 when all operations succeeded but it emitted a diagnostic warning
    # (for example an equation parser warning). Atomicity is decided by the explicit summary;
    # warnings remain in the receipt for the verifier instead of masquerading as partial writes.
    status = "PASS" if (complete or (proc.returncode == 0 and not failed)) and output.is_file() else "REJECT"
    receipt = {
        "schema": "officecli-execution-v1", "status": status,
        "executedAt": datetime.now(timezone.utc).isoformat(),
        "plan": str(plan_path.resolve()), "planSha256": declared,
        "templateCopiedSha256": copied_sha, "output": str(output.resolve()),
        "outputSha256": sha256(output) if output.is_file() else None,
        "operationCount": len(plan["operations"]),
        "planOnlyFieldsStripped": stripped, "atomic": True,
        "returnCode": proc.returncode, "batchSummary": summary, "failedOperations": failed,
        "parseError": parse_error,
        "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-4000:],
        "closeReturnCode": close_proc.returncode,
        "operationsArtifact": str(operations_path.resolve())
    }
    write_json(receipt_path, receipt)
    return receipt, 0 if status == "PASS" else 2


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    try:
        receipt, code = execute(args.plan, args.out, args.force)
        print(f"EXECUTE {receipt['status']}: {receipt.get('operationCount', 0)} operations -> {args.out}")
        return code
    except FidelityError as exc:
        print(f"{exc.status}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
