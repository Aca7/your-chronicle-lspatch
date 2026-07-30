#!/usr/bin/env python3
"""Patch selected Korean values into the game's Chinese translation columns."""

from __future__ import annotations

import base64
import csv
import os
import shutil
import sys
from pathlib import Path

import UnityPy

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
INPUT_ROOT = WORKSPACE / "work/game-text-extracted-final"
DATA_ROOT = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data"
MANIFEST = INPUT_ROOT / "manifest.csv"
DRAFT = WORKSPACE / "work/translation/start_sample_ko.csv"
OUTPUT_ROOT = WORKSPACE / "work/translation/start-sample-patched-data"
KEY = os.environ.get("YC_EXTRACT_XOR_KEY", "").encode("utf-8")
SHARED_SOURCE_OVERRIDES = {
    "sharedassets0.assets": WORKSPACE / "work/translation/level-scene-patched/sharedassets0.assets-font-complete3",
}

sys.path.insert(0, str(TOOLS))
from build_multilang_translation_csv import language_groups, clean_header  # noqa: E402


def decode_value(value: str) -> str:
    raw = base64.b64decode(value.encode("ascii"), validate=True)
    if not KEY:
        raise RuntimeError("YC_EXTRACT_XOR_KEY is required")
    decoded = bytes(byte ^ KEY[index % len(KEY)] for index, byte in enumerate(raw))
    return decoded.decode("utf-8")


def encode_value(value: str) -> str:
    raw = value.encode("utf-8")
    xored = bytes(byte ^ KEY[index % len(KEY)] for index, byte in enumerate(raw))
    return base64.b64encode(xored).decode("ascii")


def rewrite_source(relative: str, edits: list[dict[str, str]]) -> str:
    source = INPUT_ROOT / relative
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        table = list(reader)
    headers = table[0]
    groups, _ = language_groups(headers)
    indices = {header: index for index, header in enumerate(headers)}
    for edit in edits:
        row_index = int(edit["row_number"]) - 1
        if row_index >= len(table):
            raise RuntimeError(f"row outside source: {relative}:{edit['row_number']}")
        group = groups.get(edit["field"])
        if not group or "zh" not in group:
            raise RuntimeError(f"no Chinese column for {relative}:{edit['field']}")
        table[row_index][indices[group["zh"]]] = edit["ko"]

    target = OUTPUT_ROOT / Path(relative).name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerows(table)
    return target.read_text(encoding="utf-8")


def source_path_for_manifest_row(row: dict[str, str]) -> Path:
    if row["source_kind"] == "data":
        return DATA_ROOT / row["source_file"]
    if row["source_kind"] == "shared":
        # Unity stores the shared asset in split0 while the remaining split
        # files are referenced by it.  The TextAsset path_id identifies the
        # object inside that first split.
        override = SHARED_SOURCE_OVERRIDES.get(row["source_file"])
        if override and override.exists():
            return override
        return DATA_ROOT / f'{row["source_file"]}.split0'
    raise RuntimeError(f'unsupported source kind: {row["source_kind"]}')


def main() -> None:
    if not KEY:
        raise SystemExit("YC_EXTRACT_XOR_KEY is required")
    if OUTPUT_ROOT.exists():
        shutil.rmtree(OUTPUT_ROOT)
    OUTPUT_ROOT.mkdir(parents=True)

    manifest = {}
    with MANIFEST.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            manifest[row["output"]] = row

    edits_by_source: dict[str, list[dict[str, str]]] = {}
    with DRAFT.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            edits_by_source.setdefault(row["source_file"], []).append(row)

    changed = []
    for relative, edits in sorted(edits_by_source.items()):
        output_key = relative
        manifest_row = manifest.get(output_key)
        if not manifest_row:
            raise RuntimeError(f"source not found in manifest: {relative}")
        rewritten = rewrite_source(relative, edits)
        source_file = manifest_row["source_file"]
        source_path = source_path_for_manifest_row(manifest_row)
        if not source_path.exists():
            raise RuntimeError(f"asset file not found: {source_path}")
        environment = UnityPy.load(str(source_path))
        path_id = int(manifest_row["path_id"])
        text_assets = [
            object_reader
            for object_reader in environment.objects
            if object_reader.type.name == "TextAsset" and object_reader.path_id == path_id
        ]
        if len(text_assets) != 1:
            raise RuntimeError(
                f"expected TextAsset path_id {path_id} in {source_path.name}, found {len(text_assets)}"
            )
        asset = text_assets[0].read()
        if manifest_row["decode_mode"] == "xor-base64":
            asset.m_Script = encode_value(rewritten)
        elif manifest_row["decode_mode"] == "plain":
            asset.m_Script = rewritten
        else:
            raise RuntimeError(
                f"unsupported decode mode {manifest_row['decode_mode']} for {relative}"
            )
        asset.save()
        target_dir = OUTPUT_ROOT / "data"
        target_dir.mkdir(parents=True, exist_ok=True)
        environment.save(out_path=str(target_dir))
        target_name = source_file if manifest_row["source_kind"] == "shared" else source_path.name
        target = target_dir / target_name
        saved = target_dir / source_path.name
        if not target.exists() and saved.exists() and saved != target:
            saved.rename(target)
        if not target.exists():
            raise RuntimeError(f"patched asset was not written: {target}")
        changed.append((relative, len(edits), target.stat().st_size))

    for source_file, count, size in changed:
        print(f"patched {source_file}: {count} fields, {size} bytes")
    print(f"patched files: {len(changed)}")


if __name__ == "__main__":
    main()
