from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any


class FidelityError(RuntimeError):
    """An expected refusal with a stable machine status."""

    def __init__(self, message: str, status: str = "REJECT") -> None:
        super().__init__(message)
        self.status = status


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stable_hash(value: Any, length: int = 16) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:length]


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def command(args: list[str], *, check: bool = True, input_text: str | None = None,
            timeout: int = 300) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(args, input=input_text, capture_output=True, text=True,
                          timeout=timeout)
    if check and proc.returncode:
        detail = (proc.stderr or proc.stdout).strip()[:2000]
        raise FidelityError(f"command failed ({proc.returncode}): {' '.join(args)}\n{detail}")
    return proc


def json_envelope(proc: subprocess.CompletedProcess[str]) -> Any:
    raw = proc.stdout.strip()
    if not raw:
        raise FidelityError("command returned no JSON")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FidelityError(f"invalid JSON output: {exc}: {raw[:300]}") from exc
    if isinstance(value, dict) and value.get("success") is False:
        raise FidelityError(str(value.get("error") or value))
    data = value.get("data") if isinstance(value, dict) and "data" in value else value
    if isinstance(data, dict) and data.get("outputFile"):
        spill = Path(data["outputFile"])
        if not spill.is_file():
            raise FidelityError(f"OfficeCLI declared missing spill file: {spill}")
        try:
            return json.loads(spill.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return spill.read_text(encoding="utf-8")
    return data


def officecli_json(*args: str, timeout: int = 300) -> Any:
    proc = command(["officecli", *args, "--json"], timeout=timeout)
    return json_envelope(proc)


def xml_signature(xml: str) -> str:
    """Prefix-independent digest of an OOXML fragment.

    C14N keeps whatever namespace prefix the writer used, so the same element serialized as
    `w:rPr` and as `ns0:rPr` canonicalizes differently. Hashing the parsed tree by expanded
    name and sorted attributes compares the document instead of the serializer.
    """
    import xml.etree.ElementTree as ET

    def walk(node: "ET.Element") -> tuple:
        return (node.tag, tuple(sorted(node.attrib.items())),
                (node.text or "").strip(), tuple(walk(child) for child in node))

    return hashlib.sha256(repr(walk(ET.fromstring(xml))).encode("utf-8")).hexdigest()


def plain_text(node: Any) -> str:
    """Pandoc AST text without inventing markup."""
    pieces: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            kind = value.get("t")
            content = value.get("c")
            if kind == "Str" and isinstance(content, str):
                pieces.append(content)
            elif kind in {"Space", "SoftBreak", "LineBreak"}:
                pieces.append(" ")
            elif kind == "Code" and isinstance(content, list):
                pieces.append(str(content[-1]))
            elif kind == "Math" and isinstance(content, list):
                pieces.append(str(content[-1]))
            elif kind in {"RawInline", "RawBlock"}:
                return
            else:
                walk(content)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(node)
    return re.sub(r"\s+", " ", "".join(pieces)).strip()


def inline_census(node: Any) -> dict[str, int]:
    counts: dict[str, int] = {}

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            kind = value.get("t")
            if kind:
                counts[kind] = counts.get(kind, 0) + 1
            walk(value.get("c"))
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(node)
    return dict(sorted(counts.items()))


def normalize_color(value: Any) -> Any:
    if isinstance(value, str) and re.fullmatch(r"#?[0-9A-Fa-f]{6}", value):
        return "#" + value.lstrip("#").upper()
    return value


def as_bool_string(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def require_keys(value: dict[str, Any], keys: tuple[str, ...], artifact: str) -> None:
    missing = [key for key in keys if key not in value]
    if missing:
        raise FidelityError(f"{artifact} missing required keys: {', '.join(missing)}")
