#!/usr/bin/env python3
"""Parse Markdown with Pandoc and emit stable, reviewable content blocks."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from common import command, inline_census, json_envelope, plain_text, sha256, stable_hash, write_json


def heading_level(block: dict) -> int | None:
    if block.get("t") == "Header" and isinstance(block.get("c"), list):
        return int(block["c"][0])
    return None


def contexts(block: dict) -> dict:
    kind = block.get("t")
    result = {"list": None, "table": kind == "Table", "blockquote": kind == "BlockQuote"}
    if kind == "BulletList":
        result["list"] = {"type": "bullet", "items": len(block.get("c") or [])}
    elif kind == "OrderedList":
        content = block.get("c") or [None, []]
        result["list"] = {"type": "ordered", "items": len(content[1]) if len(content) > 1 else 0}
    return result


def asset_metadata(block: dict) -> dict:
    images: list[dict] = []
    equations: list[dict] = []

    def walk(value) -> None:
        if isinstance(value, dict):
            kind, content = value.get("t"), value.get("c")
            if kind == "Image" and isinstance(content, list) and len(content) >= 3:
                target = content[2]
                images.append({"src": target[0], "title": target[1],
                               "alt": plain_text(content[1])})
            elif kind == "Math" and isinstance(content, list) and len(content) >= 2:
                mode = content[0].get("t") if isinstance(content[0], dict) else str(content[0])
                equations.append({"mode": mode, "tex": content[1]})
            walk(content)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(block)
    return {"images": images, "equations": equations}


def extract(content: Path) -> dict:
    proc = command(["pandoc", "--from", "markdown", "--to", "json", str(content)])
    import json
    ast = json.loads(proc.stdout)
    occurrences: defaultdict[str, int] = defaultdict(int)
    blocks = []
    section_stack: list[dict] = []
    for order, block in enumerate(ast.get("blocks", []), 1):
        digest = stable_hash(block)
        occurrences[digest] += 1
        block_id = f"b-{digest}-{occurrences[digest]:02d}"
        level = heading_level(block)
        preview = plain_text(block)[:240]
        if level:
            section_stack = [item for item in section_stack if item["level"] < level]
        record = {
            "id": block_id,
            "kind": block.get("t", "Unknown"),
            "headingLevel": level,
            "plainText": preview,
            "sourceOrder": order,
            "parentContext": contexts(block),
            "sectionPath": [dict(item) for item in section_stack],
            "inlineFeatures": inline_census(block),
            "assets": asset_metadata(block),
            "ast": block
        }
        blocks.append(record)
        if level:
            section_stack.append({"level": level, "text": preview, "blockId": block_id})
    return {
        "schema": "content-blocks-v1",
        "content": {"path": str(content.resolve()), "sha256": sha256(content)},
        "pandocApiVersion": ast.get("pandoc-api-version"),
        "metadata": ast.get("meta", {}),
        "blockCount": len(blocks),
        "blocks": blocks
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--content", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = extract(args.content)
    write_json(args.out, result)
    kinds: dict[str, int] = {}
    for block in result["blocks"]:
        kinds[block["kind"]] = kinds.get(block["kind"], 0) + 1
    print(f"CONTENT BLOCKS wrote {args.out}: {result['blockCount']} blocks, kinds={kinds}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
