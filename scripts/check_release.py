#!/usr/bin/env python3
"""Check that this skill package contains required files and no local residue."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/style-guide.md",
    "references/lettering-guide.md",
    "references/evaluation.md",
    "scripts/build_title_reference_sheet.py",
    "scripts/composite_title_layer.py",
    "private-assets/reference-cutouts/asset-index.json",
)
FORBIDDEN_PARTS = {".DS_Store", "__pycache__"}
FORBIDDEN_SUFFIXES = {".pyc", ".skill"}
FORBIDDEN_PREFIXES = ("private-assets/source-cache/", "private-assets/scripts/")
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".gitignore"}
HOME_PATH_MARKER = "/User" + "s/"


def fail(message: str) -> None:
    raise SystemExit(f"Release check failed: {message}")


def check_required() -> None:
    missing = [path for path in REQUIRED if not (ROOT / path).is_file()]
    if missing:
        fail(f"missing required file(s): {', '.join(missing)}")


def check_files() -> None:
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT).as_posix()
        if any(part in FORBIDDEN_PARTS for part in path.parts):
            fail(f"forbidden local residue: {relative}")
        if path.is_file() and path.suffix in FORBIDDEN_SUFFIXES:
            fail(f"forbidden generated file: {relative}")
        if relative.startswith(FORBIDDEN_PREFIXES):
            fail(f"forbidden private source material: {relative}")
        if path.is_file() and (path.suffix in TEXT_SUFFIXES or path.name == ".gitignore"):
            if HOME_PATH_MARKER in path.read_text(encoding="utf-8"):
                fail(f"machine-specific path: {relative}")


def check_asset_index() -> None:
    index_path = ROOT / "private-assets/reference-cutouts/asset-index.json"
    try:
        records = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"invalid asset index: {error}")
    if not isinstance(records, list) or not records:
        fail("asset index must be a non-empty JSON list")
    seen_names: set[str] = set()
    cutout_root = ROOT / "private-assets/reference-cutouts"
    for record in records:
        if not isinstance(record, dict):
            fail("asset index contains a non-object record")
        name = record.get("name")
        asset_path = record.get("path")
        if not isinstance(name, str) or not name or name in seen_names:
            fail(f"duplicate or invalid asset name: {name!r}")
        seen_names.add(name)
        if not isinstance(asset_path, str) or not asset_path.startswith("private-assets/reference-cutouts/"):
            fail(f"asset path outside cutout directory: {asset_path!r}")
        resolved = ROOT / asset_path
        if not resolved.is_file() or cutout_root not in resolved.parents:
            fail(f"missing or unsafe asset path: {asset_path}")
        if not record.get("copyright_scope"):
            fail(f"asset is missing copyright_scope: {name}")


def main() -> None:
    check_required()
    check_files()
    check_asset_index()
    print("Release check passed!")


if __name__ == "__main__":
    main()
