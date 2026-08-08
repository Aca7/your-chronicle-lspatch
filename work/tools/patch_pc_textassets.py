#!/usr/bin/env python3
"""Apply the current Korean workbook to a PC Unity installation's TextAssets.

PC stores the translation tables directly in resources.assets and the two
sharedassets files. This tool edits those current files in place through a
fresh output directory; it never copies Android asset payloads or metadata.
"""

from __future__ import annotations

import argparse
import base64
import csv
import shutil
from collections import defaultdict
from pathlib import Path

import UnityPy

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
# Use the one committed final workbook. All PC translation patches must start
# from this file so intermediate translation branches cannot be selected.
DEFAULT_WORKBOOK = WORKSPACE / "work/translation/translation_workbook.final.csv"
ASSET_NAMES = ("resources.assets", "sharedassets0.assets", "sharedassets1.assets")
# The current 2.7.14 client ships backers at version 24, while the running
# client is selecting a newer cloud table. Equal versions use local data, so
# 25 is the minimum local version that prevents that overwrite. Preserve a
# newer official source value if one is supplied later.
BACKERS_MIN_VERSION = 25
# The release workbook predates the final terminology decision for this UI
# action. Keep the explicit current patch here so PC builds receive the same
# approved label as the latest mobile release.
SPECIAL_OVERRIDES = {
    ("[Translation]Other_Name", "Sneak", "name"): "잠입",
    # Party/status headers are patched by explicit PC scene component IDs.
    # Keep the shared translation table's full stat names for body text.
    ("[Translation]Status_Name", "maxHp", "name"): "HP",
}

# The Mac cemetery/backer view reads the English description slot even when
# the Korean name slot is selected. Keep the approved Korean description in
# both slots for that one data table.
DUPLICATE_KO_TO_EN = {
    ("backers", "UpgradeName"),
    ("backers", "UpgradeDescription"),
}

import sys

sys.path.insert(0, str(TOOLS))
from build_multilang_translation_csv import language_groups  # noqa: E402
from translate_csv_keyrouter import MARKUP_PATTERN  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_root", type=Path, help="current PC *_Data directory")
    parser.add_argument("output_root", type=Path, help="fresh output directory")
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument(
        "--translation-only",
        action="store_true",
        help="skip separate other/*.csv assets whose row layouts may differ by game version",
    )
    return parser.parse_args()


def target_name(source_file: str) -> str:
    stem = Path(source_file).stem
    if source_file.startswith("translation/"):
        return "[Translation]" + (stem.removeprefix("Translation_") if stem.startswith("Translation_") else stem)
    return stem


def decode_text_asset(name: str, script: str) -> tuple[str, bytes | None]:
    if not name.startswith("[Translation]"):
        return script, None
    encoded = base64.b64decode(script.encode("ascii"), validate=True)
    header = b"id,US na"
    if len(encoded) < len(header):
        raise RuntimeError(f"encoded TextAsset is too short: {name}")
    key = bytes(encoded[index] ^ value for index, value in enumerate(header))
    plain = bytes(value ^ key[index % len(key)] for index, value in enumerate(encoded))
    return plain.decode("utf-8-sig"), key


def encode_text_asset(plain: str, key: bytes | None, name: str) -> str:
    if key is None:
        return plain
    raw = plain.encode("utf-8")
    encoded = bytes(value ^ key[index % len(key)] for index, value in enumerate(raw))
    return base64.b64encode(encoded).decode("ascii")


def edit_row_index(table: list[list[str]], headers: list[str], edit: dict[str, str], source_file: str) -> int:
    # Backer rows can be inserted by the game between releases. Use their
    # stable id instead of a stale extracted row number.
    if source_file == "other/backers.csv" and "id" in headers:
        id_index = headers.index("id")
        matches = [index for index, row in enumerate(table[1:], 1) if len(row) > id_index and row[id_index] == edit["key"]]
        if len(matches) != 1:
            raise RuntimeError(f"expected one backer id {edit['key']!r}, found {len(matches)}")
        return matches[0]
    return int(edit["row_number"]) - 1


def patch_backers_version(table: list[list[str]], source_file: str) -> bool:
    if source_file != "other/backers.csv":
        return False
    if not table or not table[0] or not table[0][0].strip().isdigit():
        raise RuntimeError("backers TextAsset has no numeric version header")
    current = int(table[0][0])
    if current >= BACKERS_MIN_VERSION:
        return False
    table[0][0] = str(BACKERS_MIN_VERSION)
    return True


def rewrite_csv(text: str, edits: list[dict[str, str]], source_file: str) -> tuple[str, int]:
    from io import StringIO

    table = list(csv.reader(StringIO(text, newline="")))
    if not table:
        raise RuntimeError(f"empty TextAsset for {source_file}")
    headers = table[0]
    groups, _ = language_groups(headers)
    changed = 0
    version_changed = patch_backers_version(table, source_file)
    for edit in edits:
        value = edit.get("ko", "")
        if not value.strip():
            continue
        row_index = edit_row_index(table, headers, edit, source_file)
        if row_index < 0 or row_index >= len(table):
            raise RuntimeError(f"row outside PC TextAsset: {source_file}:{edit['row_number']}")
        group = groups.get(edit["field"])
        if not group:
            raise RuntimeError(f"field not found in PC TextAsset: {source_file}:{edit['field']}")
        target_header = next((group[language] for language in ("zh", "en", "ja") if language in group), None)
        if target_header is None or target_header not in headers:
            raise RuntimeError(f"no usable target language column: {source_file}:{edit['field']}")
        target_index = headers.index(target_header)
        original = table[row_index][target_index] if target_index < len(table[row_index]) else ""
        if MARKUP_PATTERN.search(original) and not MARKUP_PATTERN.search(value):
            raise RuntimeError(f"markup would be dropped: {source_file}:{edit['row_number']}:{edit['field']}")
        while len(table[row_index]) <= target_index:
            table[row_index].append("")
        override = SPECIAL_OVERRIDES.get((target_name(source_file), edit.get("key", ""), edit["field"]))
        value = override if override is not None else value
        table[row_index][target_index] = value
        if (target_name(source_file), edit["field"]) in DUPLICATE_KO_TO_EN:
            english_header = group.get("en")
            if english_header and english_header != target_header:
                table[row_index][headers.index(english_header)] = value
        changed += 1

    output = StringIO()
    csv.writer(output, lineterminator="\n").writerows(table)
    return output.getvalue(), changed + int(version_changed)


def main() -> None:
    args = parse_args()
    if not args.input_root.is_dir():
        raise SystemExit(f"PC data directory not found: {args.input_root}")
    if not args.workbook.is_file():
        raise SystemExit(f"workbook not found: {args.workbook}")
    if args.output_root.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_root}")

    edits_by_source: dict[str, list[dict[str, str]]] = defaultdict(list)
    with args.workbook.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if args.translation_only and not row["source_file"].startswith("translation/"):
                continue
            edits_by_source[row["source_file"]].append(row)

    environments: dict[str, UnityPy.Environment] = {}
    readers: dict[str, dict[str, object]] = {}
    source_text: dict[str, tuple[str, str, bytes | None, object]] = {}
    for asset_name in ASSET_NAMES:
        source = args.input_root / asset_name
        if not source.is_file():
            raise SystemExit(f"required PC asset not found: {source}")
        environment = UnityPy.load(str(source))
        environments[asset_name] = environment
        readers[asset_name] = {}
        for reader in environment.objects:
            if reader.type.name != "TextAsset":
                continue
            name = str(reader.peek_name())
            asset = reader.read()
            text, key = decode_text_asset(name, str(asset.m_Script))
            source_text[name] = (asset_name, text, key, reader)
            readers[asset_name][name] = reader

    changed_by_asset: dict[str, int] = defaultdict(int)
    for source_file, edits in sorted(edits_by_source.items()):
        name = target_name(source_file)
        if name not in source_text:
            raise RuntimeError(f"workbook source has no matching PC TextAsset: {source_file} -> {name}")
        asset_name, text, key, reader = source_text[name]
        rewritten, changed = rewrite_csv(text, edits, source_file)
        if changed == 0:
            continue
        asset = reader.read()
        asset.m_Script = encode_text_asset(rewritten, key, name)
        asset.save()
        changed_by_asset[asset_name] += changed

    args.output_root.mkdir(parents=True)
    for asset_name, environment in environments.items():
        generated = args.output_root / asset_name
        if changed_by_asset.get(asset_name, 0):
            environment.save(out_path=str(args.output_root))
            if not generated.exists():
                candidates = list(args.output_root.glob(f"{asset_name}*"))
                if len(candidates) != 1:
                    raise RuntimeError(f"could not locate generated {asset_name}: {candidates}")
                candidates[0].rename(generated)
        else:
            shutil.copy2(args.input_root / asset_name, generated)

        for sidecar in args.input_root.glob(f"{asset_name}.resS"):
            shutil.copy2(sidecar, args.output_root / sidecar.name)

    for asset_name in ASSET_NAMES:
        print(f"patched {asset_name}: {changed_by_asset.get(asset_name, 0)} fields")
    print(f"output: {args.output_root}")


if __name__ == "__main__":
    main()
