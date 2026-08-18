#!/usr/bin/env python3
"""Dependency-free structural validator for V2 artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import FidelityError, load_json, require_keys

REQUIRED = {
    "template-profile-v2": ("template", "support", "recipes", "roles", "inventory", "provenance"),
    "content-blocks-v1": ("content", "pandocApiVersion", "blocks"),
    "content-binding-v1": ("contentSha256", "profileSha256", "bindings", "coverage"),
    "officecli-plan-v1": ("mode", "compileStatus", "inputs", "operations", "expectedReadback", "planSha256"),
    "fidelity-report-v1": ("verdict", "gates", "visual", "summary")
}


def validate(path: Path) -> None:
    value = load_json(path)
    schema = value.get("schema")
    if schema not in REQUIRED:
        raise FidelityError(f"unknown artifact schema: {schema!r}")
    require_keys(value, REQUIRED[schema], schema)
    if schema == "content-blocks-v1":
        ids = [item.get("id") for item in value["blocks"]]
        if None in ids or len(ids) != len(set(ids)):
            raise FidelityError("content block IDs are missing or duplicated")
    if schema == "content-binding-v1":
        ids = [item.get("blockId") for item in value["bindings"]]
        if None in ids or len(ids) != len(set(ids)):
            raise FidelityError("binding block IDs are missing or duplicated")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifacts", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        for path in args.artifacts:
            validate(path)
            print(f"VALID {path}")
        return 0
    except FidelityError as exc:
        print(f"REJECT: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
