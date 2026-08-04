#!/usr/bin/env python3
"""Apply the reviewed Korean workbook to all extracted Unity TextAssets."""

from __future__ import annotations

import base64
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

import UnityPy

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
INPUT_ROOT = Path(os.environ.get(
    "YC_TRANSLATION_INPUT_ROOT",
    str(WORKSPACE / "work/game-text-extracted-final"),
))
DATA_ROOT = Path(os.environ.get(
    "YC_DATA_ROOT",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data"),
))
MANIFEST = INPUT_ROOT / "manifest.csv"
DRAFT = Path(os.environ.get(
    "YC_TRANSLATION_DRAFT",
    str(WORKSPACE / "work/translation/translation_workbook.final.csv"),
))
OUTPUT_ROOT = Path(os.environ.get(
    "YC_FULL_TEXTASSETS_OUTPUT_ROOT",
    str(WORKSPACE / "work/translation/full-textassets-patched-data"),
))
FONT_SCENE_SHARED = Path(os.environ.get(
    "YC_FONT_SCENE_SHARED",
    str(WORKSPACE / "work/translation/level-scene-patched/sharedassets0.assets-font-complete3"),
))

sys.path.insert(0, str(TOOLS))
from build_multilang_translation_csv import language_groups  # noqa: E402
from translate_csv_keyrouter import MARKUP_PATTERN  # noqa: E402


def derive_xor_key(manifest_rows: list[dict[str, str]]) -> bytes:
    """Recover the repeating asset obfuscation key from an extracted asset."""

    for row in manifest_rows:
        if row["decode_mode"] != "xor-base64" or row["source_kind"] != "data":
            continue
        source = DATA_ROOT / row["source_file"]
        expected = (INPUT_ROOT / row["output"]).read_bytes()
        environment = UnityPy.load(str(source))
        reader = next(obj for obj in environment.objects if obj.type.name == "TextAsset" and obj.path_id == int(row["path_id"]))
        encoded = base64.b64decode(reader.read().m_Script.encode("ascii"))
        if len(encoded) != len(expected):
            continue
        stream = bytes(left ^ right for left, right in zip(encoded, expected))
        for width in range(1, min(128, len(stream)) + 1):
            if all(stream[index] == stream[index % width] for index in range(len(stream))):
                return stream[:width]
    raise RuntimeError("could not derive the TextAsset XOR key")


def encode_value(value: str, key: bytes) -> str:
    raw = value.encode("utf-8")
    xored = bytes(byte ^ key[index % len(key)] for index, byte in enumerate(raw))
    return base64.b64encode(xored).decode("ascii")


def choose_target_header(group: dict[str, str]) -> str:
    # Chinese is the active source slot for this build.  If it is absent, the
    # game falls back to the available English/Japanese slot, so patch that.
    for language in ("zh", "en", "ja"):
        if language in group:
            return group[language]
    raise RuntimeError(f"no usable language target in {group}")


def source_path_for_manifest_row(row: dict[str, str]) -> Path:
    if row["source_kind"] == "data":
        return DATA_ROOT / row["source_file"]
    if row["source_kind"] == "shared":
        if row["source_file"] == "sharedassets0.assets" and FONT_SCENE_SHARED.exists():
            return FONT_SCENE_SHARED
        return DATA_ROOT / f'{row["source_file"]}.split0'
    raise RuntimeError(f"unsupported source kind: {row['source_kind']}")


def rewrite_source(relative: str, edits: list[dict[str, str]]) -> str:
    source = INPUT_ROOT / relative
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        table = list(csv.reader(handle))
    headers = table[0]
    groups, _ = language_groups(headers)
    indices = {header: index for index, header in enumerate(headers)}
    for edit in edits:
        row_index = int(edit["row_number"]) - 1
        if row_index >= len(table):
            raise RuntimeError(f"row outside source: {relative}:{edit['row_number']}")
        group = groups.get(edit["field"])
        if not group:
            raise RuntimeError(f"no language group for {relative}:{edit['field']}")
        target_header = choose_target_header(group)
        target_index = indices[target_header]
        translated = edit["ko"]
        # Markup rows were regenerated with protected tags. Literal ``<< >>``
        # labels and formulas intentionally remain untouched here.
        if MARKUP_PATTERN.search(translated):
            value = translated
        else:
            original = table[row_index][target_index]
            if MARKUP_PATTERN.search(original):
                raise RuntimeError(
                    f"missing markup-preserving translation: {relative}:{edit['row_number']}:{edit['key']}"
                )
            value = translated
        table[row_index][target_index] = value

    from io import StringIO

    buffer = StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerows(table)
    return buffer.getvalue()


def main() -> None:
    with MANIFEST.open(encoding="utf-8-sig", newline="") as handle:
        manifest_rows = list(csv.DictReader(handle))
    manifest = {row["output"]: row for row in manifest_rows}
    key = (os.environ.get("YC_EXTRACT_XOR_KEY") or "").encode("utf-8") or derive_xor_key(manifest_rows)

    edits_by_source: dict[str, list[dict[str, str]]] = defaultdict(list)
    with DRAFT.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("ko", "").strip():
                edits_by_source[row["source_file"]].append(row)

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUTPUT_ROOT / "data").mkdir(parents=True, exist_ok=True)
    rewritten_by_relative: dict[str, tuple[dict[str, str], str, int]] = {}
    for relative, edits in sorted(edits_by_source.items()):
        manifest_row = manifest.get(relative)
        if not manifest_row:
            raise RuntimeError(f"source not found in manifest: {relative}")
        rewritten = rewrite_source(relative, edits)
        rewritten_by_relative[relative] = (manifest_row, rewritten, len(edits))

    # Several extracted TextAssets can live in the same split/shared asset.
    # Load and save that Unity asset once so edits from one CSV do not erase
    # edits made to another TextAsset in the same container.
    edits_by_asset: dict[tuple[str, str], list[tuple[str, dict[str, str], str, int]]] = defaultdict(list)
    for relative, (manifest_row, rewritten, count) in rewritten_by_relative.items():
        asset_key = (manifest_row["source_kind"], manifest_row["source_file"])
        edits_by_asset[asset_key].append((relative, manifest_row, rewritten, count))

    changed = []
    for (_source_kind, _source_file), asset_edits in sorted(edits_by_asset.items()):
        manifest_row = asset_edits[0][1]
        source_path = source_path_for_manifest_row(manifest_row)
        if not source_path.exists():
            raise RuntimeError(f"asset file not found: {source_path}")
        environment = UnityPy.load(str(source_path))
        for relative, manifest_row, rewritten, count in asset_edits:
            path_id = int(manifest_row["path_id"])
            text_assets = [obj for obj in environment.objects if obj.type.name == "TextAsset" and obj.path_id == path_id]
            if len(text_assets) != 1:
                raise RuntimeError(f"expected TextAsset path_id {path_id} in {source_path.name}, found {len(text_assets)}")
            asset = text_assets[0].read()
            if manifest_row["decode_mode"] == "xor-base64":
                asset.m_Script = encode_value(rewritten, key)
            elif manifest_row["decode_mode"] == "plain":
                asset.m_Script = rewritten
            else:
                raise RuntimeError(f"unsupported decode mode {manifest_row['decode_mode']}")
            asset.save()
        environment.save(out_path=str(OUTPUT_ROOT / "data"))
        target_name = manifest_row["source_file"] if manifest_row["source_kind"] == "shared" else source_path.name
        target = OUTPUT_ROOT / "data" / target_name
        if not target.exists():
            candidates = list((OUTPUT_ROOT / "data").glob(f"{source_path.name}*"))
            if len(candidates) == 1:
                candidates[0].rename(target)
        if not target.exists():
            raise RuntimeError(f"patched asset was not written: {target}")
        changed.append((", ".join(item[0] for item in asset_edits), sum(item[3] for item in asset_edits), target.stat().st_size))

    for relative, count, size in changed:
        print(f"patched {relative}: {count} fields, {size} bytes")
    print(f"patched source files: {len(changed)} xor_key_bytes={len(key)}")


if __name__ == "__main__":
    main()
