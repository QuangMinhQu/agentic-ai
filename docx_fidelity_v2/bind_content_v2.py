#!/usr/bin/env python3
"""Create per-build semantic bindings; template-specific selectors stay in instance data."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from common import FidelityError, load_json, sha256, write_json

LUA = {
    "d": r"\d", "D": r"\D", "s": r"\s", "S": r"\S", "a": "[A-Za-z]",
    "A": "[^A-Za-z]", "w": "[A-Za-z0-9]", "W": "[^A-Za-z0-9]", "u": "[A-Z]",
    "l": "[a-z]", "p": r"[^\w\s]", "%": "%", ".": r"\.", "[": r"\[",
    "]": r"\]", "(": r"\(", ")": r"\)", "+": r"\+", "*": r"\*",
    "?": r"\?", "^": r"\^", "$": r"\$", "-": "-"
}


def lua_regex(pattern: str) -> re.Pattern[str]:
    output: list[str] = []
    index = 0
    while index < len(pattern):
        char = pattern[index]
        if char == "%":
            if index + 1 >= len(pattern) or pattern[index + 1] not in LUA:
                raise FidelityError(f"unsupported Lua pattern escape in {pattern!r}")
            output.append(LUA[pattern[index + 1]])
            index += 2
            continue
        if char == "-" and output and output[-1] in {"*", "+", "?", ".", ")", "]"}:
            output.append("?")
        elif char == "|":
            output.append(r"\|")
        else:
            output.append(char)
        index += 1
    try:
        return re.compile("".join(output), re.IGNORECASE)
    except re.error as exc:
        raise FidelityError(f"invalid translated selector {pattern!r}: {exc}") from exc


def section_matches(block: dict, pattern: str) -> bool:
    matcher = lua_regex(pattern)
    return any(matcher.search(item.get("text", "")) for item in block.get("sectionPath", []))


def candidate(block: dict, match: dict, after_order: int) -> bool:
    if block["sourceOrder"] <= after_order:
        return False
    wanted = match.get("block")
    if wanted and block["kind"] != wanted:
        return False
    if "level" in match and block.get("headingLevel") != int(match["level"]):
        return False
    if match.get("pattern") and not lua_regex(match["pattern"]).search(block.get("plainText", "")):
        return False
    if match.get("section") and not section_matches(block, match["section"]):
        return False
    return True


def bind(blocks_doc: dict, profile: dict, role_map: dict | None, confirmed: bool) -> dict:
    blocks = blocks_doc["blocks"]
    by_id = {block["id"]: block for block in blocks}
    assigned: dict[str, dict] = {}
    role_claims: dict[str, list[str]] = {}
    issues: list[dict] = []
    roles_data = role_map.get("roles", []) if role_map else []
    for role in roles_data:
        role_id = role["id"]
        profile_role = profile.get("roles", {}).get(role_id)
        if not profile_role:
            issues.append({"type": "missing-profile-role", "role": role_id})
            continue
        match = role.get("match", {})
        after_order = 0
        if match.get("after"):
            prior = role_claims.get(match["after"], [])
            after_order = max((by_id[block_id]["sourceOrder"] for block_id in prior), default=0)
        matches = [block for block in blocks if block["id"] not in assigned
                   and candidate(block, match, after_order)]
        if match.get("index") is not None:
            wanted = int(match["index"])
            matches = matches[wanted - 1:wanted]
        role_claims[role_id] = []
        for block in matches:
            binding = {
                "blockId": block["id"], "kind": block["kind"], "role": role_id,
                "recipe": profile_role["recipe"], "sectionSlot": "main",
                "state": "bound", "verified": confirmed,
                "claimPreview": block.get("plainText", "")[:160],
                "verification": "operator-confirmed" if confirmed else "candidate-only"
            }
            assigned[block["id"]] = binding
            role_claims[role_id].append(block["id"])
        if role.get("required", True) and not matches:
            issues.append({"type": "required-role-unclaimed", "role": role_id})

    profile_roles = profile.get("roles", {})
    for block in blocks:
        if block["id"] in assigned:
            continue
        kind = block["kind"]
        role_name = recipe = None
        state, reason = "bound", None
        if kind == "Header":
            role_name = f"heading-{block.get('headingLevel')}"
        elif kind in {"Para", "Plain"}:
            role_name = "body"
        elif kind in {"BulletList", "OrderedList"}:
            role_name = "list"
        elif kind == "Table":
            # Table recipes are reusable exemplars. Select a candidate by measured column
            # count, then persist that explicit choice in this per-build binding artifact.
            ast = block.get("ast", {})
            colspecs = ast.get("c", [None, None, []])[2] if isinstance(ast.get("c"), list) else []
            columns = len(colspecs)
            candidates = [(recipe_id, recipe) for recipe_id, recipe in profile.get("recipes", {}).items()
                          if recipe.get("kind") == "table" and recipe.get("columns") == columns]
            if len(candidates) == 1:
                recipe = candidates[0][0]
                role_name = next((name for name, role in profile_roles.items()
                                  if role.get("recipe") == recipe and name.startswith("table-")), "table")
            else:
                role_name = "table"
        elif kind == "HorizontalRule":
            state, reason = "ignored", "horizontal rule is explicitly non-rendering in V2 scope"
        else:
            state, reason = "unsupported", f"no strict writer for Pandoc block kind {kind}"
        if recipe:
            pass
        elif role_name and role_name in profile_roles:
            recipe = profile_roles[role_name]["recipe"]
        elif state == "bound":
            state, reason = "unsupported", f"template profile has no explicit {role_name!r} recipe"
        assigned[block["id"]] = {
            "blockId": block["id"], "kind": kind, "role": role_name,
            "recipe": recipe, "sectionSlot": "main", "state": state,
            "verified": confirmed if state == "bound" else False,
            "claimPreview": block.get("plainText", "")[:160],
            "reason": reason,
            "verification": ("operator-confirmed" if confirmed and state == "bound"
                             else "explicit-refusal" if state == "unsupported"
                             else "explicit-ignore" if state == "ignored" else "candidate-only")
        }
        if state == "unsupported":
            issues.append({"type": "unsupported-block", "blockId": block["id"], "reason": reason})

    bindings = [assigned[block["id"]] for block in blocks]
    duplicates = [block_id for block_id in assigned if sum(1 for item in bindings if item["blockId"] == block_id) != 1]
    if duplicates:
        issues.append({"type": "duplicate-binding", "blocks": duplicates})
    return {
        "schema": "content-binding-v1",
        "contentSha256": blocks_doc["content"]["sha256"],
        "profileSha256": profile["template"]["sha256"],
        "bindings": bindings,
        "roleClaims": role_claims,
        "coverage": {
            "total": len(blocks), "bound": sum(item["state"] == "bound" for item in bindings),
            "ignored": sum(item["state"] == "ignored" for item in bindings),
            "unsupported": sum(item["state"] == "unsupported" for item in bindings),
            "verified": sum(item["verified"] for item in bindings)
        },
        "issues": issues
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--blocks", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--role-map", type=Path)
    parser.add_argument("--confirm", action="store_true",
                        help="mark candidates verified only after semantic review")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    blocks_doc, profile = load_json(args.blocks), load_json(args.profile)
    role_map = load_json(args.role_map) if args.role_map else None
    result = bind(blocks_doc, profile, role_map, args.confirm)
    write_json(args.out, result)
    coverage = result["coverage"]
    print(f"BINDING wrote {args.out}: {coverage}")
    for issue in result["issues"]:
        print("  ISSUE " + str(issue))
    return 0 if not result["issues"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
